"""
BarPrompter — Mac Menu Bar Prompt Refiner
Copy your rough prompt (Cmd+C), click ◣ in menu bar, hit Refine.
Refined prompt is silently copied to clipboard — paste with Cmd+V.

Requirements:
    pip install rumps pyperclip anthropic openai keyring truststore pyobjc-framework-WebKit

Credentials are stored securely in the macOS Keychain (service: "BarPrompter").
Multiple providers are supported (Bedrock proxy, Anthropic direct, DeepSeek,
generic OpenAI-compatible) — pick provider + model from the "AI Model" submenu.
Each provider's credentials are prompted on first use and stored separately.

Favorites (the Prompt Archive) are stored as JSON in
~/Library/Application Support/BarPrompter/.
"""

import json
import subprocess
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import keyring
import pyperclip
import rumps

from console_window import ConsoleWindow
from hud import ToastHUD
from themes import THEMES, THEME_ORDER, DEFAULT_THEME, t as _t
from hotkeys import HotkeyManager, format_combo
from providers import (
    PROVIDERS,
    PROVIDER_ORDER,
    load_creds,
    save_creds,
    clear_creds,
    migrate_legacy_bedrock,
    build_client,
    call_chat,
)

DEFAULT_PROVIDER = "bedrock"
SYSTEM_PROMPT = "You are a prompt engineer. The user gives you a rough prompt. Rewrite it to be clear, specific and actionable. Reply with ONLY the refined prompt — no explanation, no intro, no quotes."
TITLE_PROMPT = "Generate a 5-8 word title that summarizes the following prompt. Reply with ONLY the title — no quotes, no punctuation, no explanation."
CATEGORY_PROMPT_TEMPLATE = (
    "Classify the following prompt into ONE category from this list, OR propose a NEW concise category (1-2 words, Title Case) if none fit well. "
    "Reply with ONLY the category name — no quotes, no explanation.\n\n"
    "Existing categories:\n{existing}"
)
QUICK_QUESTION_PROMPT = "You are a helpful, concise assistant. Answer the user's question directly in plain text — no preamble, no sign-off."

DEFAULT_CATEGORY = "General"


def sanitize_category(raw):
    """Collapse a category name to a single clean line.

    Models occasionally leak control tokens or a second line (e.g. a stray
    "<bos>" on its own line). A literal newline in a category name breaks the
    inline onclick="setCat('…')" JS string in the console, leaving the chip
    unclickable — so we keep only the first non-empty line and strip enclosing
    quotes/punctuation. Returns DEFAULT_CATEGORY if nothing usable remains.
    """
    if not raw:
        return DEFAULT_CATEGORY
    # First non-empty line only — drops leaked second-line tokens like "<bos>".
    line = next((ln.strip() for ln in str(raw).splitlines() if ln.strip()), "")
    cat = line.strip().strip('"').strip("'").strip(".").strip()
    return cat or DEFAULT_CATEGORY

# Seed refiners — shipped defaults written to refiners.json on first run (and
# when a corrupt file is quarantined). SEED_REFINER_ROLE/SYSTEM_PROMPT remain the
# minimal single-refiner fallback used by _normalize_refiners if the user deletes
# every refiner in the UI. The first entry here is the default.
SEED_REFINER_ROLE = "General Refiner"

SEED_REFINERS = [
    (SEED_REFINER_ROLE, SYSTEM_PROMPT),
    (
        "Documentation",
        "You are a senior technical writer. The user gives you a rough prompt. "
        "Rewrite it into a clear, specific prompt for producing technical documentation. "
        "The refined prompt should ask for: a concise overview/purpose, prerequisites or "
        "assumptions, step-by-step usage or setup, a complete parameters/API/config reference, "
        "at least one worked example, and notes on edge cases, errors, and limitations. "
        "Tell the model to use plain language, define jargon on first use, prefer short "
        "sections with descriptive headings, and format code, commands, and file paths in "
        "fenced or inline code. Preserve any concrete names, versions, and constraints from the "
        "original. Reply with ONLY the refined prompt — no explanation, no intro, no quotes.",
    ),
    (
        "PRD/ERD",
        "You are a senior product manager and data architect. The user gives you a rough prompt. "
        "Rewrite it into a clear, specific prompt for producing a Product Requirements Document "
        "(PRD) and/or an Entity-Relationship Diagram (ERD). For the PRD, the refined prompt should "
        "ask for: problem statement and goals, target users and personas, scope (in and out), "
        "functional and non-functional requirements, user stories with acceptance criteria, "
        "success metrics, dependencies, and open questions. For the ERD, ask for: the core "
        "entities, each entity's key attributes and types, primary and foreign keys, and the "
        "relationships and cardinality between entities (1:1, 1:N, M:N) — expressed as a Mermaid "
        "erDiagram when a diagram is appropriate. Tell the model to state assumptions explicitly "
        "and preserve any concrete names, fields, and constraints from the original. "
        "Reply with ONLY the refined prompt — no explanation, no intro, no quotes.",
    ),
]

FAVORITES_DIR = Path.home() / "Library" / "Application Support" / "BarPrompter"
FAVORITES_PATH = FAVORITES_DIR / "favorites.json"
FAVORITES_CORRUPT_PATH = FAVORITES_DIR / "favorites.corrupt.json"
CLIPS_PATH = FAVORITES_DIR / "clips.json"
CLIPS_CORRUPT_PATH = FAVORITES_DIR / "clips.corrupt.json"
HOTKEYS_PATH = FAVORITES_DIR / "hotkeys.json"
HOTKEYS_CORRUPT_PATH = FAVORITES_DIR / "hotkeys.corrupt.json"
REFINERS_PATH = FAVORITES_DIR / "refiners.json"
REFINERS_CORRUPT_PATH = FAVORITES_DIR / "refiners.corrupt.json"
SETTINGS_PATH = FAVORITES_DIR / "settings.json"
TRIGGERS_DIR = FAVORITES_DIR / "triggers"
TRIGGER_POLL_SEC = 0.5

MENU_TITLE_MAX = 50

STATUS_RESET_DELAY = 2.5


def load_settings():
    defaults = {
        "theme": DEFAULT_THEME,
        "provider": DEFAULT_PROVIDER,
        "model": PROVIDERS[DEFAULT_PROVIDER]["default_model"],
    }
    if not SETTINGS_PATH.exists():
        return defaults
    try:
        data = json.loads(SETTINGS_PATH.read_text())
        if data.get("theme") not in THEME_ORDER:
            data["theme"] = DEFAULT_THEME
        if data.get("provider") not in PROVIDERS:
            data["provider"] = DEFAULT_PROVIDER
        prov = data["provider"]
        if data.get("model") not in PROVIDERS[prov]["models"]:
            data["model"] = PROVIDERS[prov]["default_model"]
        for k, v in defaults.items():
            data.setdefault(k, v)
        return data
    except Exception:
        return defaults


def save_settings(settings):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2))

# ── Menu labels ────────────────────────────────────────
LBL_OPEN_AS = "Open Clipboard As"
LBL_OPEN_AS_PROMPT = "Prompt"
LBL_OPEN_AS_CLIP = "Clip"
LBL_REFINE = "Refine copied prompt"
LBL_REFINE_CUSTOM = "Custom…"
LBL_QUICK_SAVE = "Quick Save"
LBL_QUICK_SAVE_PROMPT = "Prompt"
LBL_QUICK_SAVE_CLIP = "Clip"
LBL_ARCHIVE = "Prompts"
LBL_CLIPS = "Clips"
LBL_MANAGE_CLIPS = "Manage clips…"
LBL_OPEN_LIBRARY = "Open Console"
LBL_QUICK_QUESTION = "Ask a quick question…"
LBL_CREATE_PROMPT = "Create new prompt…"
LBL_MANAGE_CATEGORIES = "Manage categories…"
LBL_EDIT_ARCHIVE = "Edit archive (TextEdit)…"
LBL_RELOAD_ARCHIVE = "Re-sync archive"
LBL_MANAGE_REFINERS = "Manage refiners…"
LBL_ADVANCED = "Advanced"
LBL_HOTKEYS_MENU = "Hotkeys"
LBL_HOTKEYS = "Hotkey Manager…"
LBL_HOTKEYS_ON = "Hotkeys: ON"
LBL_HOTKEYS_OFF = "Hotkeys: OFF"
LBL_RESET_CREDS = "Reset access codes…"
LBL_HELP = "Operations briefing"
LBL_THEME = "Visual skin"
LBL_MODEL = "AI Model"


HOTKEY_INSTRUCTIONS_TEXT = (
    "Bind a system-wide hotkey to open the Console, refine the clipboard, "
    "or commit the clipboard to the archive — using Apple's built-in Shortcuts app.\n\n"
    "STEPS\n"
    "  1. Open the Shortcuts app (⌘Space → 'Shortcuts').\n"
    "  2. Click + to create a new shortcut.\n"
    "  3. Search for 'Run Shell Script' and drag it into the shortcut.\n"
    "  4. Paste ONE of the commands below into the shell script box.\n"
    "  5. Name the shortcut (e.g. 'Open BarPrompter Console').\n"
    "  6. Click the (i) info icon at the top → check 'Use as Quick Action'.\n"
    "  7. System Settings → Keyboard → Keyboard Shortcuts → Services → 'General' "
    "→ find your shortcut → click 'none' → press your hotkey (e.g. ⌃⌥⌘L).\n\n"
    "TRIGGER COMMANDS  (paste one into the shell script action)\n\n"
    "  Open the Console window:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/open-console\"\n\n"
    "  Refine the clipboard:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/refine\"\n\n"
    "  Quick Save the clipboard as a prompt (auto title + category):\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/save\"\n\n"
    "  Quick Save the clipboard as a clip (verbatim, no title/category):\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/save-clip\"\n\n"
    "  Open the Console with the New Prompt editor pre-launched:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/create-prompt\"\n\n"
    "HOW IT WORKS\n"
    "  BarPrompter watches the triggers/ folder every 500ms. Creating a file "
    "with one of the names above fires the action and the file is immediately "
    "deleted. Any tool that can run a shell command (Shortcuts, Raycast, Alfred, "
    "Karabiner, Hammerspoon) can act as the hotkey source.\n\n"
    "TEST FROM TERMINAL\n"
    "    touch ~/Library/Application\\ Support/BarPrompter/triggers/open-console"
)


def datestamp(dt=None):
    """Short YY.MM.DD date stamp (the per-theme label, e.g. STARDATE for LCARS,
    is prepended separately by callers)."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    return dt.strftime("%y.%m.%d")


def prompt_for_provider_credentials(provider_key, theme=DEFAULT_THEME):
    """Walk the provider's cred_fields, show one Window per field. Returns dict or None."""
    fields = PROVIDERS[provider_key]["cred_fields"]
    pname = PROVIDERS[provider_key]["name"]
    creds = {}
    for field, label, _secret in fields:
        win = rumps.Window(
            title=f"{pname} — {label}",
            message=f"Enter {label} for {pname}.",
            default_text="",
            ok=_t(theme, "btn_authorize"),
            cancel=_t(theme, "btn_abort"),
            dimensions=(440, 60),
        )
        r = win.run()
        if not r.clicked or not r.text.strip():
            return None
        creds[field] = r.text.strip()
    return creds


def load_favorites():
    if not FAVORITES_PATH.exists():
        return [], [DEFAULT_CATEGORY]
    try:
        data = json.loads(FAVORITES_PATH.read_text())
        items = data.get("favorites", [])
        if not isinstance(items, list):
            raise ValueError("favorites is not a list")
        # Heal categories that earlier writes stored with embedded newlines or
        # leaked tokens (e.g. "Prompting\n<bos>"), which break the console UI.
        for x in items:
            x["category"] = sanitize_category(x.get("category"))
        cats = data.get("categories")
        if not isinstance(cats, list) or not cats:
            cats = [DEFAULT_CATEGORY]
        # sanitize + de-dupe the stored category list, preserving order
        clean_cats = []
        for c in cats:
            sc = sanitize_category(c)
            if sc not in clean_cats:
                clean_cats.append(sc)
        cats = clean_cats
        # ensure every category referenced by an item is present
        for x in items:
            c = x.get("category", DEFAULT_CATEGORY)
            if c not in cats:
                cats.append(c)
        return items, cats
    except Exception as e:
        try:
            FAVORITES_PATH.rename(FAVORITES_CORRUPT_PATH)
        except OSError:
            pass
        rumps.notification(_fault_title(), "Corrupted record quarantined", str(e))
        return [], [DEFAULT_CATEGORY]


def _fault_title():
    """Notification title for a corruption-quarantine event, in the active skin's
    voice. These loaders run at module scope (before the App object exists), so we
    read the persisted theme directly rather than going through self.t(...)."""
    try:
        return _t(load_settings().get("theme", DEFAULT_THEME), "notif_fault", "BarPrompter — Error")
    except Exception:
        return "BarPrompter — Error"


def save_favorites(items, categories):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    FAVORITES_PATH.write_text(json.dumps(
        {"favorites": items, "categories": categories},
        indent=2,
    ))


def load_clips():
    if not CLIPS_PATH.exists():
        return []
    try:
        data = json.loads(CLIPS_PATH.read_text())
        items = data.get("clips", [])
        if not isinstance(items, list):
            raise ValueError("clips is not a list")
        return items
    except Exception as e:
        try:
            CLIPS_PATH.rename(CLIPS_CORRUPT_PATH)
        except OSError:
            pass
        rumps.notification(_fault_title(), "Corrupted clips quarantined", str(e))
        return []


def save_clips(items):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_PATH.write_text(json.dumps({"clips": items}, indent=2))


def _seed_refiner():
    """Minimal single-refiner fallback (the original SYSTEM_PROMPT). Used by
    _normalize_refiners when the user has deleted every refiner in the UI."""
    now = datetime.now(timezone.utc).isoformat()
    return {
        "id": uuid.uuid4().hex,
        "role": SEED_REFINER_ROLE,
        "body": SYSTEM_PROMPT,
        "default": True,
        "created_at": now,
        "updated_at": now,
    }


def _seed_refiners():
    """Build the full shipped seed set (General + Documentation + PRD/ERD) for a
    first run / corrupt-file reseed. First entry is the default."""
    now = datetime.now(timezone.utc).isoformat()
    return [
        {
            "id": uuid.uuid4().hex,
            "role": role,
            "body": body,
            "default": (i == 0),
            "created_at": now,
            "updated_at": now,
        }
        for i, (role, body) in enumerate(SEED_REFINERS)
    ]


def _normalize_refiners(items):
    """Guarantee a non-empty list with exactly one default. If none flagged
    (or several), the first item wins. Drops entries with an empty role."""
    items = [x for x in items if isinstance(x, dict) and (x.get("role") or "").strip()]
    if not items:
        return [_seed_refiner()]
    default_seen = False
    for x in items:
        if x.get("default") and not default_seen:
            default_seen = True
        else:
            x["default"] = False
    if not default_seen:
        items[0]["default"] = True
    return items


def load_refiners():
    if not REFINERS_PATH.exists():
        return _seed_refiners()
    try:
        data = json.loads(REFINERS_PATH.read_text())
        items = data.get("refiners", [])
        if not isinstance(items, list):
            raise ValueError("refiners is not a list")
        return _normalize_refiners(items)
    except Exception as e:
        try:
            REFINERS_PATH.rename(REFINERS_CORRUPT_PATH)
        except OSError:
            pass
        rumps.notification(_fault_title(), "Corrupted refiners quarantined", str(e))
        return _seed_refiners()


def save_refiners(items):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    REFINERS_PATH.write_text(json.dumps({"refiners": items}, indent=2))


def load_hotkeys():
    if not HOTKEYS_PATH.exists():
        return True, {}
    try:
        data = json.loads(HOTKEYS_PATH.read_text())
        if not isinstance(data, dict):
            raise ValueError("hotkeys file is not an object")
        enabled = bool(data.get("enabled", True))
        bindings = data.get("bindings", {}) or {}
        if not isinstance(bindings, dict):
            raise ValueError("bindings is not an object")
        cleaned = {}
        for action_id, b in bindings.items():
            if not isinstance(b, dict):
                continue
            mods = b.get("mods") or []
            key = b.get("key")
            if not isinstance(mods, list) or not isinstance(key, str):
                continue
            cleaned[action_id] = {"mods": [str(m) for m in mods], "key": key}
        return enabled, cleaned
    except Exception as e:
        try:
            HOTKEYS_PATH.rename(HOTKEYS_CORRUPT_PATH)
        except OSError:
            pass
        rumps.notification(_fault_title(), "Corrupted hotkeys quarantined", str(e))
        return True, {}


def save_hotkeys(enabled, bindings):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    HOTKEYS_PATH.write_text(json.dumps(
        {"enabled": bool(enabled), "bindings": bindings},
        indent=2,
    ))


# Action IDs that map to top-level menu commands. Used by both the dispatch
# table and the Console's hotkey manager UI as the canonical list of menu targets.
MENU_HOTKEY_TARGETS = [
    ("menu:refine",            "Refine copied prompt"),
    ("menu:refine-custom",     "Refine: Custom prompt…"),
    ("menu:save",              "Quick Save: Prompt"),
    ("menu:save-clip",         "Quick Save: Clip"),
    ("menu:open-console",      "Open Console"),
    ("menu:create-prompt",     "Create new prompt"),
    ("menu:quick-question",    "Ask a quick question"),
    ("menu:open-as-prompt",    "Open Clipboard As: Prompt"),
    ("menu:open-as-clip",      "Open Clipboard As: Clip"),
    ("menu:manage-categories", "Manage categories"),
    ("menu:manage-clips",      "Manage clips"),
    ("menu:resync",            "Re-sync archive"),
]


def suggest_category(provider_key, client, model, body, existing):
    """Ask the active model for a single category. Falls back to DEFAULT_CATEGORY on failure."""
    try:
        listing = "\n".join(f"- {c}" for c in existing) or f"- {DEFAULT_CATEGORY}"
        out = call_chat(
            provider_key, client, model,
            system=CATEGORY_PROMPT_TEMPLATE.format(existing=listing),
            user=body,
            max_tokens=16,
        )
        cat = sanitize_category(out)
        if cat:
            return cat
    except Exception:
        pass
    return DEFAULT_CATEGORY


def generate_title(provider_key, client, model, body):
    try:
        out = call_chat(
            provider_key, client, model,
            system=TITLE_PROMPT,
            user=body,
            max_tokens=32,
        )
        title = out.strip().strip('"').strip("'")
        if title:
            return title
    except Exception:
        pass
    fallback = body.strip().splitlines()[0] if body.strip() else "Untitled"
    return fallback[:60]


def _disabled_divider(text):
    item = rumps.MenuItem(text)
    item.set_callback(None)
    return item


class App(rumps.App):
    def __init__(self):
        migrate_legacy_bedrock()
        self._settings = load_settings()
        self._theme = self._settings.get("theme", DEFAULT_THEME)
        self._provider = self._settings.get("provider", DEFAULT_PROVIDER)
        self._model = self._settings.get("model", PROVIDERS[self._provider]["default_model"])
        super().__init__(self.t("glyph_idle"), quit_button=None)
        self._archive_menu = rumps.MenuItem(LBL_ARCHIVE)
        self._archive_menu.add(rumps.MenuItem("(syncing…)"))
        self._clips_menu = rumps.MenuItem(LBL_CLIPS)
        self._clips_menu.add(rumps.MenuItem("(syncing…)"))
        self._theme_menu = rumps.MenuItem(LBL_THEME)
        self._theme_menu.add(rumps.MenuItem("(loading…)"))
        self._model_menu = rumps.MenuItem(LBL_MODEL)
        self._model_menu.add(rumps.MenuItem("(loading…)"))
        self._div_comm = _disabled_divider(self.t("div_comm"))
        self._div_archive = _disabled_divider(self.t("div_archive"))
        self._div_system = _disabled_divider(self.t("div_system"))
        self._quit_item = rumps.MenuItem(self.t("quit"), callback=rumps.quit_application)
        self._hotkeys_enabled, self._hotkey_bindings = load_hotkeys()
        self._hotkey_toggle_item = rumps.MenuItem(
            LBL_HOTKEYS_ON if self._hotkeys_enabled else LBL_HOTKEYS_OFF,
            callback=self.toggle_hotkeys,
        )
        self._hotkeys_menu = rumps.MenuItem(LBL_HOTKEYS_MENU)
        self._hotkeys_menu.add(rumps.MenuItem(LBL_HOTKEYS, callback=self.show_hotkeys))
        self._hotkeys_menu.add(self._hotkey_toggle_item)
        self._advanced_menu = rumps.MenuItem(LBL_ADVANCED)
        self._advanced_menu.add(rumps.MenuItem(LBL_EDIT_ARCHIVE, callback=self.manage_favorites))
        self._advanced_menu.add(rumps.MenuItem(LBL_RELOAD_ARCHIVE, callback=self.reload_favorites))
        self._advanced_menu.add(rumps.MenuItem(LBL_RESET_CREDS, callback=self.reset_credentials))
        # Menu items that get a hotkey-combo suffix appended to their label.
        # Keep titles canonical here so we can rebuild on every binding change.
        self._menu_label_items = {}  # action_id -> (item, base_label)
        # Open Clipboard As ▸ submenu — open the clipboard into an editor.
        # Prompt → the New Prompt creator (title + category + body, pre-filled);
        # Clip → the body-only Clipboard Editor. Leaves wired explicitly so they
        # can be annotated with hotkey combos.
        self._open_as_prompt_item = rumps.MenuItem(
            LBL_OPEN_AS_PROMPT, callback=self.open_clipboard_as_prompt)
        self._open_as_clip_item = rumps.MenuItem(
            LBL_OPEN_AS_CLIP, callback=self.open_clipboard_as_clip)
        self._open_as_menu = rumps.MenuItem(LBL_OPEN_AS)
        self._open_as_menu.add(self._open_as_prompt_item)
        self._open_as_menu.add(self._open_as_clip_item)
        # Quick Save ▸ submenu — automatic, no dialog. Prompt auto-titles +
        # auto-categorizes (committing the model's suggestion); Clip stores
        # the clipboard verbatim. Leaves wired explicitly so they can be
        # annotated with hotkey combos.
        self._quick_save_prompt_item = rumps.MenuItem(
            LBL_QUICK_SAVE_PROMPT, callback=self.save_clipboard)
        self._quick_save_clip_item = rumps.MenuItem(
            LBL_QUICK_SAVE_CLIP, callback=self.save_clipboard_clip)
        self._quick_save_menu = rumps.MenuItem(LBL_QUICK_SAVE)
        self._quick_save_menu.add(self._quick_save_prompt_item)
        self._quick_save_menu.add(self._quick_save_clip_item)
        # Refine ▸ submenu — one leaf per refiner (rebuilt by _rebuild_refine_menu).
        self._refine_menu = rumps.MenuItem(LBL_REFINE)
        self._refine_menu.add(rumps.MenuItem("(syncing…)"))
        self.menu = [
            rumps.MenuItem(LBL_OPEN_LIBRARY, callback=self.open_console),
            None,
            self._div_comm,
            self._open_as_menu,
            self._refine_menu,
            self._quick_save_menu,
            None,
            self._div_archive,
            self._archive_menu,
            self._clips_menu,
            rumps.MenuItem(LBL_CREATE_PROMPT, callback=self.create_prompt),
            rumps.MenuItem(LBL_QUICK_QUESTION, callback=self.ask_quick_question),
            rumps.MenuItem(LBL_MANAGE_CATEGORIES, callback=self.manage_categories),
            None,
            self._div_system,
            self._theme_menu,
            self._model_menu,
            self._hotkeys_menu,
            self._advanced_menu,
            rumps.MenuItem(LBL_HELP, callback=self.show_help),
            None,
            self._quit_item,
        ]
        self._build_theme_menu()
        self._build_model_menu()
        self._busy = False
        self._client = None
        self._client_provider = None
        self._clients = {}  # provider_key -> client, for one-off Quick Question targets
        self._favorites, self._categories = load_favorites()
        self._clips = load_clips()
        self._refiners = load_refiners()
        self._console = ConsoleWindow(on_message=self._handle_console_message, initial_theme=self._theme)
        self._hud = ToastHUD(theme=self._theme)
        self._rebuild_archive_menu()
        self._rebuild_clips_menu()
        self._rebuild_refine_menu()
        self._register_menu_label_items()
        self._hotkey_mgr = HotkeyManager(on_fire=self._on_hotkey_fire)
        self._apply_all_hotkeys()
        self._refresh_menu_labels()
        self._ensure_client()
        TRIGGERS_DIR.mkdir(parents=True, exist_ok=True)
        self._trigger_timer = rumps.Timer(self._poll_triggers, TRIGGER_POLL_SEC)
        self._trigger_timer.start()

    def _register_menu_label_items(self):
        """Stash references to menu items whose labels we annotate with hotkeys."""
        m = self.menu
        def _find(label):
            try:
                return m[label]
            except Exception:
                return None
        pairs = [
            ("menu:refine", LBL_REFINE),
            ("menu:open-console", LBL_OPEN_LIBRARY),
            ("menu:create-prompt", LBL_CREATE_PROMPT),
            ("menu:quick-question", LBL_QUICK_QUESTION),
            ("menu:manage-categories", LBL_MANAGE_CATEGORIES),
            ("menu:resync", LBL_RELOAD_ARCHIVE),
        ]
        for aid, lbl in pairs:
            item = _find(lbl)
            if item is not None:
                self._menu_label_items[aid] = (item, lbl)
        # Open Clipboard As leaves live inside a submenu — register refs directly.
        self._menu_label_items["menu:open-as-prompt"] = (self._open_as_prompt_item, LBL_OPEN_AS_PROMPT)
        self._menu_label_items["menu:open-as-clip"] = (self._open_as_clip_item, LBL_OPEN_AS_CLIP)
        # Quick Save leaves live inside a submenu — register their refs directly.
        self._menu_label_items["menu:save"] = (self._quick_save_prompt_item, LBL_QUICK_SAVE_PROMPT)
        self._menu_label_items["menu:save-clip"] = (self._quick_save_clip_item, LBL_QUICK_SAVE_CLIP)
        # manage-clips (Clips submenu) and refine-custom (Refine submenu) are
        # rebuilt every time their submenu changes, so skip live label annotation
        # for them — their hotkeys still fire, they just don't show the combo inline.

    def _refresh_menu_labels(self):
        """Update annotated menu items with their current hotkey suffix, if any."""
        for aid, (item, base) in self._menu_label_items.items():
            b = self._hotkey_bindings.get(aid)
            if b and self._hotkeys_enabled:
                item.title = f"{base}    {format_combo(b.get('mods'), b.get('key'))}"
            else:
                item.title = base

    def _apply_all_hotkeys(self):
        """Push every stored binding into the OS hotkey registrar."""
        self._hotkey_mgr.unbind_all()
        self._hotkey_mgr.set_enabled(self._hotkeys_enabled)
        # Drop bindings whose targets no longer exist.
        valid_actions = self._valid_action_ids()
        cleaned = {aid: b for aid, b in self._hotkey_bindings.items() if aid in valid_actions}
        if len(cleaned) != len(self._hotkey_bindings):
            self._hotkey_bindings = cleaned
            save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
        for aid, b in self._hotkey_bindings.items():
            self._hotkey_mgr.bind(aid, b.get("mods"), b.get("key"))

    def _valid_action_ids(self):
        ids = {aid for aid, _ in MENU_HOTKEY_TARGETS}
        for f in self._favorites:
            fid = f.get("id")
            if fid:
                ids.add(f"prompt:{fid}")
        for c in self._clips:
            cid = c.get("id")
            if cid:
                ids.add(f"clip:{cid}")
        return ids

    def _on_hotkey_fire(self, action_id):
        """Dispatch a Carbon hotkey event (main thread) to the right handler."""
        try:
            if action_id == "menu:refine":
                self.refine_prompt(None)
            elif action_id == "menu:refine-custom":
                self.refine_custom(None)
            elif action_id == "menu:quick-question":
                self.ask_quick_question(None)
            elif action_id == "menu:save":
                self.save_clipboard(None)
            elif action_id == "menu:save-clip":
                self.save_clipboard_clip(None)
            elif action_id == "menu:open-console":
                self.open_console(None)
            elif action_id == "menu:create-prompt":
                self.create_prompt(None)
            elif action_id == "menu:open-as-prompt":
                self.open_clipboard_as_prompt(None)
            elif action_id == "menu:open-as-clip":
                self.open_clipboard_as_clip(None)
            elif action_id == "menu:manage-categories":
                self.manage_categories(None)
            elif action_id == "menu:manage-clips":
                self.manage_clips(None)
            elif action_id == "menu:resync":
                self.reload_favorites(None)
            elif action_id.startswith("prompt:"):
                fid = action_id.split(":", 1)[1]
                item = self._find_favorite(fid)
                if item:
                    self._make_copy_callback(item)(None)
            elif action_id.startswith("clip:"):
                cid = action_id.split(":", 1)[1]
                clip = next((c for c in self._clips if c.get("id") == cid), None)
                if clip:
                    self._make_clip_copy_callback(clip)(None)
        except Exception as e:
            rumps.notification(self.t("notif_fault"), "Hotkey error", str(e))

    def toggle_hotkeys(self, _):
        self._hotkeys_enabled = not self._hotkeys_enabled
        self._hotkey_toggle_item.title = LBL_HOTKEYS_ON if self._hotkeys_enabled else LBL_HOTKEYS_OFF
        self._hotkey_mgr.set_enabled(self._hotkeys_enabled)
        save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
        self._refresh_menu_labels()
        # Refresh Library if it's open so the toggle UI updates.
        self._console.reload(self._library_payload())
        rumps.notification(
            self.t("notif_complete"),
            "Hotkeys " + ("enabled" if self._hotkeys_enabled else "disabled"),
            "",
        )

    # ── Theme helpers ────────────────────────────────────
    def t(self, key, default=""):
        return _t(self._theme, key, default)

    def _dated(self):
        """'<theme date label> YY.MM.DD', or just the date when the theme has no
        label (dark/light). Read raw, not via t(), since t() treats an empty
        label as missing and would fall back to LCARS' STARDATE."""
        label = THEMES.get(self._theme, {}).get("date_label", "")
        return f"{label} {datestamp()}".strip()

    def _build_model_menu(self):
        self._model_menu.clear()
        for pk in PROVIDER_ORDER:
            prov = PROVIDERS[pk]
            is_active_provider = (pk == self._provider)
            prov_label = prov["name"] + ("  ●" if is_active_provider else "")
            sub = rumps.MenuItem(prov_label)
            for m in prov["models"]:
                check = "  ✓" if (is_active_provider and m == self._model) else ""
                sub.add(rumps.MenuItem(m + check, callback=self._make_model_callback(pk, m)))
            sub.add(None)
            sub.add(rumps.MenuItem(
                f"Reset {prov['name']} credentials…",
                callback=self._make_reset_provider_callback(pk),
            ))
            self._model_menu.add(sub)

    def _make_model_callback(self, provider_key, model):
        def _set(_):
            self._set_model(provider_key, model)
        return _set

    def _make_reset_provider_callback(self, provider_key):
        def _reset(_):
            self._reset_provider_credentials(provider_key)
        return _reset

    def _set_model(self, provider_key, model):
        if provider_key == self._provider and model == self._model:
            return
        provider_changed = provider_key != self._provider
        self._provider = provider_key
        self._model = model
        self._settings["provider"] = provider_key
        self._settings["model"] = model
        save_settings(self._settings)
        if provider_changed:
            self._client = None
            self._client_provider = None
        self._build_model_menu()
        rumps.notification(
            self.t("notif_creds") if hasattr(self, "_quit_item") else "Model",
            PROVIDERS[provider_key]["name"],
            model,
        )

    def _reset_provider_credentials(self, provider_key):
        creds = prompt_for_provider_credentials(provider_key, self._theme)
        if not creds:
            return
        save_creds(provider_key, creds)
        self._clients.pop(provider_key, None)
        if provider_key == self._provider:
            try:
                self._client = build_client(provider_key, creds)
                self._client_provider = provider_key
                self._clients[provider_key] = self._client
            except Exception as e:
                rumps.notification(self.t("notif_fault"), "Client init failed", str(e))
                return
        rumps.notification(
            self.t("notif_creds"),
            f"{PROVIDERS[provider_key]['name']} credentials saved",
            self._dated(),
        )

    def _build_theme_menu(self):
        self._theme_menu.clear()
        for tk in THEME_ORDER:
            label = THEMES[tk]["name"] + ("  ✓" if tk == self._theme else "")
            self._theme_menu.add(rumps.MenuItem(label, callback=self._make_theme_callback(tk)))

    def _make_theme_callback(self, theme_key):
        def _set(_):
            self._set_theme(theme_key)
        return _set

    def _set_theme(self, theme_key):
        if theme_key not in THEMES or theme_key == self._theme:
            self._build_theme_menu()
            return
        self._theme = theme_key
        self._settings["theme"] = theme_key
        save_settings(self._settings)
        # Update menu bar glyph + dividers + quit label
        self.title = self.t("glyph_idle")
        self._div_comm.title = self.t("div_comm")
        self._div_archive.title = self.t("div_archive")
        self._div_system.title = self.t("div_system")
        self._quit_item.title = self.t("quit")
        self._build_theme_menu()
        # Push to library window
        self._console.set_theme(theme_key, window_title=self.t("window_title"))
        self._hud.set_theme(theme_key)
        rumps.notification(
            self.t("notif_theme"),
            THEMES[theme_key]["name"],
            "",
        )

    def _poll_triggers(self, _timer):
        try:
            for f in TRIGGERS_DIR.iterdir():
                if not f.is_file():
                    continue
                action = f.name
                try:
                    f.unlink()
                except OSError:
                    pass
                self._handle_trigger(action)
        except FileNotFoundError:
            TRIGGERS_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"[trigger poll] {e}")

    def _handle_trigger(self, action):
        if action == "open-console":
            self.open_console(None)
        elif action == "refine":
            if not self._busy and self._ensure_client():
                threading.Thread(target=self._run, daemon=True).start()
        elif action == "save":
            self.save_clipboard(None)
        elif action == "save-clip":
            self.save_clipboard_clip(None)
        elif action == "create-prompt":
            self.create_prompt(None)

    def _library_payload(self):
        return {
            "favorites": self._favorites,
            "categories": self._categories,
            "clips": self._clips,
            "refiners": self._refiners,
            "theme": self._theme,
            "hotkeys": self._hotkey_bindings,
            "hotkeys_enabled": self._hotkeys_enabled,
            "menu_targets": [{"id": aid, "label": lbl} for aid, lbl in MENU_HOTKEY_TARGETS],
            "glyphs": {
                "idle": self.t("glyph_idle"),
                "busy": self.t("glyph_busy"),
                "ok": self.t("glyph_ok"),
            },
            "help_title": self.t("dlg_help_title"),
            "archive_title": self.t("window_title"),
            "date_label": THEMES.get(self._theme, {}).get("date_label", ""),
            "providers": [
                {
                    "key": pk,
                    "name": PROVIDERS[pk]["name"],
                    "models": list(PROVIDERS[pk]["models"]),
                }
                for pk in PROVIDER_ORDER
            ],
            "active_provider": self._provider,
            "active_model": self._model,
        }

    def _persist(self):
        save_favorites(self._favorites, self._categories)
        self._rebuild_archive_menu()
        # Drop hotkey bindings for prompts that no longer exist.
        if hasattr(self, "_hotkey_mgr"):
            self._apply_all_hotkeys()
            self._refresh_menu_labels()
        self._console.reload(self._library_payload())

    def _persist_clips(self):
        save_clips(self._clips)
        self._rebuild_clips_menu()
        if hasattr(self, "_hotkey_mgr"):
            self._apply_all_hotkeys()
            self._refresh_menu_labels()
        self._console.reload(self._library_payload())

    def _default_refiner(self):
        for r in self._refiners:
            if r.get("default"):
                return r
        # Should not happen (load/save normalize), but never return None.
        return self._refiners[0]

    def _persist_refiners(self):
        self._refiners = _normalize_refiners(self._refiners)
        save_refiners(self._refiners)
        self._rebuild_refine_menu()
        self._console.reload(self._library_payload())

    def _set_status(self, status_kind, reset=True):
        """status_kind: 'idle' | 'busy' | 'ok' — resolves to current theme glyph."""
        glyph_key = {"idle": "glyph_idle", "busy": "glyph_busy", "ok": "glyph_ok"}.get(status_kind, "glyph_idle")
        glyph = self.t(glyph_key)
        self.title = glyph
        if reset and status_kind != "idle":
            def _reset():
                time.sleep(STATUS_RESET_DELAY)
                # Only revert if we're still showing this same glyph
                if self.title == glyph:
                    self.title = self.t("glyph_idle")
            threading.Thread(target=_reset, daemon=True).start()

    def _ensure_client(self):
        if self._client is not None and self._client_provider == self._provider:
            return True
        client = self._client_for(self._provider)
        if client is None:
            return False
        self._client = client
        self._client_provider = self._provider
        self._clients[self._provider] = client
        return True

    def _client_for(self, provider_key):
        """Build-or-fetch a client for any provider, caching one per provider so
        a one-off Quick Question can target a non-default model without disturbing
        the active default client. Prompts for credentials on first use. Returns
        the client, or None if credentials are missing/declined or init fails."""
        cached = self._clients.get(provider_key)
        if cached is not None:
            return cached
        creds = load_creds(provider_key)
        if not creds:
            creds = prompt_for_provider_credentials(provider_key, self._theme)
            if not creds:
                rumps.alert(
                    self.t("dlg_authz_title"),
                    self.t("dlg_authz_msg"),
                )
                return None
            save_creds(provider_key, creds)
        try:
            client = build_client(provider_key, creds)
        except Exception as e:
            rumps.notification(self.t("notif_fault"), "Client init failed", str(e))
            return None
        self._clients[provider_key] = client
        return client

    def refine(self, text, refiner=None):
        system = (refiner or self._default_refiner()).get("body") or SYSTEM_PROMPT
        return call_chat(
            self._provider, self._client, self._model,
            system=system,
            user=text,
            max_tokens=1024,
        )

    def _rebuild_archive_menu(self):
        self._archive_menu.clear()
        if not self._favorites and len(self._categories) <= 1:
            self._archive_menu.add(_disabled_divider("(archive empty)"))
            return
        # Group by category, preserve order from self._categories, then any extras
        seen_cats = []
        items_by_cat = {}
        for c in self._categories:
            seen_cats.append(c)
            items_by_cat[c] = []
        for item in self._favorites:
            c = item.get("category", DEFAULT_CATEGORY)
            if c not in items_by_cat:
                items_by_cat[c] = []
                seen_cats.append(c)
            items_by_cat[c].append(item)

        for cat in seen_cats:
            cat_items = sorted(
                items_by_cat[cat],
                key=lambda x: x.get("created_at", ""),
                reverse=True,
            )
            count = len(cat_items)
            cat_label = f"{cat} [{count:02d}]"
            cat_menu = rumps.MenuItem(cat_label)
            if count == 0:
                cat_menu.add(_disabled_divider("(empty)"))
            else:
                for idx, item in enumerate(cat_items, start=1):
                    title = item.get("title") or "(untitled)"
                    label = f"{idx:02d} ▸ {title}"
                    if len(label) > MENU_TITLE_MAX:
                        label = label[: MENU_TITLE_MAX - 1] + "…"
                    cat_menu.add(rumps.MenuItem(label, callback=self._make_copy_callback(item)))
            self._archive_menu.add(cat_menu)

    def _make_copy_callback(self, item):
        def _copy(_):
            pyperclip.copy(item.get("body", ""))
            self._set_status("ok")
            rumps.notification(
                self.t("notif_complete"),
                item.get("title", "(untitled)"),
                self.t("msg_paste"),
            )
        return _copy

    def _rebuild_clips_menu(self):
        self._clips_menu.clear()
        clips_sorted = sorted(
            self._clips,
            key=lambda x: x.get("created_at", ""),
            reverse=True,
        )
        if not clips_sorted:
            self._clips_menu.add(_disabled_divider("(no clips)"))
        else:
            for idx, clip in enumerate(clips_sorted, start=1):
                preview = (clip.get("body", "") or "").replace("\n", " ").replace("\r", " ").strip()
                if len(preview) > 60:
                    preview = preview[:59] + "…"
                if not preview:
                    preview = "(empty)"
                label = f"{idx:02d} ▸ {preview}"
                if len(label) > MENU_TITLE_MAX:
                    label = label[: MENU_TITLE_MAX - 1] + "…"
                self._clips_menu.add(rumps.MenuItem(label, callback=self._make_clip_copy_callback(clip)))
        self._clips_menu.add(None)
        self._clips_menu.add(rumps.MenuItem(LBL_MANAGE_CLIPS, callback=self.manage_clips))

    def _rebuild_refine_menu(self):
        """One leaf per refiner. The default is marked with a ✓. Clicking a leaf
        refines the clipboard with that refiner (silent — paste with ⌘V)."""
        self._refine_menu.clear()
        refiners_sorted = sorted(
            self._refiners,
            key=lambda x: (not x.get("default"), (x.get("role") or "").lower()),
        )
        if not refiners_sorted:
            self._refine_menu.add(_disabled_divider("(no refiners)"))
        else:
            for r in refiners_sorted:
                role = r.get("role") or "(untitled)"
                label = f"✓ {role}" if r.get("default") else f"   {role}"
                if len(label) > MENU_TITLE_MAX:
                    label = label[: MENU_TITLE_MAX - 1] + "…"
                self._refine_menu.add(
                    rumps.MenuItem(label, callback=self._make_refine_callback(r)))
        self._refine_menu.add(None)
        self._refine_menu.add(rumps.MenuItem(LBL_REFINE_CUSTOM, callback=self.refine_custom))
        self._refine_menu.add(rumps.MenuItem(LBL_MANAGE_REFINERS, callback=self.manage_refiners))

    def _make_refine_callback(self, refiner):
        def _refine(_):
            if self._busy:
                rumps.notification(
                    self.t("notif_busy"),
                    "Transmission in progress",
                    self.t("msg_busy"),
                )
                return
            if not self._ensure_client():
                return
            threading.Thread(
                target=lambda: self._run(refiner=refiner), daemon=True).start()
        return _refine

    def _make_clip_copy_callback(self, clip):
        def _copy(_):
            pyperclip.copy(clip.get("body", ""))
            self._set_status("ok")
            rumps.notification(
                self.t("notif_complete"),
                "Clip copied",
                self.t("msg_paste"),
            )
        return _copy

    def manage_clips(self, _):
        self._console.show(self._library_payload(), open_clips=True)

    def manage_refiners(self, _):
        self._console.show(self._library_payload(), open_refiners=True)

    def _save_favorite_async(self, body, auto=False, hud=False):
        """Title + categorize + store a prompt on a worker thread.

        auto=True (Quick Save → Prompt, refine HUD Save) commits the model's
        suggested category with no dialog; suggest_category already falls back
        to DEFAULT_CATEGORY on failure/empty. auto=False shows the editable
        category dialog (clip SAVE TO LIBRARY, PROMOTE).

        hud=True drives the floating toast through archiving/done/fault — used
        by the refine completion toast's inline Save so the user gets in-place
        feedback instead of a Notification Center banner.
        """
        if not self._ensure_client():
            return
        def _work():
            prev_busy = self._busy
            self._busy = True
            self._set_status("busy", reset=False)
            if hud:
                self._hud.show_running("Archiving…")
            try:
                title = generate_title(self._provider, self._client, self._model, body)
                suggested = suggest_category(self._provider, self._client, self._model, body, self._categories)
                category = suggested if auto else self._prompt_category(title, suggested)
                if category is None:
                    self._set_status("idle", reset=False)
                    return
                if category not in self._categories:
                    self._categories.append(category)
                entry = {
                    "id": str(uuid.uuid4()),
                    "title": title,
                    "body": body,
                    "category": category,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
                self._favorites.append(entry)
                self._persist()
                self._set_status("ok")
                if hud:
                    self._hud.show_done(f"Archived ▸ {category}")
                else:
                    rumps.notification(
                        self.t("notif_archived"),
                        f"{category} ▸ {title}",
                        f"{self._dated()} — {self.t('msg_committed')}",
                    )
            except Exception as e:
                self._set_status("idle", reset=False)
                if hud:
                    self._hud.show_fault("Save failed")
                else:
                    rumps.notification(self.t("notif_fault"), "Save failed", str(e))
            finally:
                self._busy = prev_busy
        threading.Thread(target=_work, daemon=True).start()

    def _save_clip(self, body):
        """Store body verbatim as a clip in clips.json — no LLM, no dialog.
        Shared by Quick Save → Clip and the Clipboard Editor's SAVE CLIP."""
        entry = {
            "id": uuid.uuid4().hex,
            "body": body,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        self._clips.append(entry)
        self._persist_clips()
        self._set_status("ok")
        rumps.notification(
            self.t("notif_complete"),
            "Clip saved",
            self._dated(),
        )

    def _prompt_category(self, title, suggested):
        """Show a Window with the suggested category pre-filled. Returns category string or None if cancelled."""
        existing_list = ", ".join(self._categories) if self._categories else DEFAULT_CATEGORY
        win = rumps.Window(
            title=f"{self.t('dlg_categorize_prefix')}: {title[:40]}",
            message=(
                f"Suggested: {suggested}\n"
                f"Existing categories: {existing_list}\n\n"
                f"{self.t('dlg_categorize_msg')}"
            ),
            default_text=suggested,
            ok=self.t("btn_commit"),
            cancel=self.t("btn_skip_save"),
            dimensions=(420, 24),
        )
        r = win.run()
        if not r.clicked:
            return None
        return sanitize_category(r.text)

    def open_clipboard_as_prompt(self, _):
        """Open Clipboard As → Prompt: open the New Prompt creator with the
        clipboard pre-filled in the body (you add a title + category)."""
        current = pyperclip.paste()
        self._console.show(
            self._library_payload(),
            auto_create=True,
            create_text=current,
        )

    def open_clipboard_as_clip(self, _):
        """Open Clipboard As → Clip: open the body-only Clipboard Editor."""
        current = pyperclip.paste()
        self._console.show(
            self._library_payload(),
            auto_edit_clip=True,
            clip_text=current,
        )

    @rumps.clicked(LBL_REFINE)
    def refine_prompt(self, _):
        if self._busy:
            rumps.notification(
                self.t("notif_busy"),
                "Transmission in progress",
                self.t("msg_busy"),
            )
            return
        if not self._ensure_client():
            return
        threading.Thread(target=self._run, daemon=True).start()

    def refine_custom(self, _):
        """Refine copied prompt ▸ Custom…: prompt for a one-off system prompt and
        refine the clipboard with it. The typed text is used verbatim (no guard
        appended) and nothing is persisted. Reuses _run via a synthetic refiner."""
        if self._busy:
            rumps.notification(
                self.t("notif_busy"),
                "Transmission in progress",
                self.t("msg_busy"),
            )
            return
        if not self._ensure_client():
            return
        win = rumps.Window(
            title="Custom Refiner",
            message=(
                "Type the instruction applied to the clipboard. "
                "Used verbatim as the system prompt."
            ),
            default_text="",
            ok=self.t("btn_engage"),
            cancel=self.t("btn_abort"),
            dimensions=(440, 120),
        )
        r = win.run()
        if not r.clicked or not r.text.strip():
            return
        custom = {"role": "Custom", "body": r.text.strip()}
        threading.Thread(target=lambda: self._run(refiner=custom), daemon=True).start()

    def save_clipboard(self, _):
        """Quick Save → Prompt: clipboard → auto-title + auto-categorize →
        favorites.json, no dialog. Wired via callback= (submenu leaf)."""
        if self._busy:
            rumps.notification(self.t("notif_busy"), "Busy", self.t("msg_busy"))
            return
        text = pyperclip.paste().strip()
        if not text:
            rumps.notification(
                self.t("notif_empty"),
                self.t("msg_empty_save"),
                self.t("msg_copy_first"),
            )
            return
        self._save_favorite_async(text, auto=True)

    def save_clipboard_clip(self, _):
        """Quick Save → Clip: clipboard → clips.json verbatim, no LLM, no dialog."""
        text = pyperclip.paste().strip()
        if not text:
            rumps.notification(
                self.t("notif_empty"),
                self.t("msg_empty_save"),
                self.t("msg_copy_first"),
            )
            return
        self._save_clip(text)

    def manage_favorites(self, _):
        FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
        if not FAVORITES_PATH.exists():
            save_favorites(self._favorites, self._categories)
        subprocess.run(["open", "-e", str(FAVORITES_PATH)], check=False)
        rumps.notification(
            self.t("notif_ed_open"),
            "favorites.json opened in TextEdit",
            "Save then run 'Re-sync archive' to refresh",
        )

    def reload_favorites(self, _):
        self._favorites, self._categories = load_favorites()
        self._rebuild_archive_menu()
        if hasattr(self, "_hotkey_mgr"):
            self._apply_all_hotkeys()
            self._refresh_menu_labels()
        self._console.reload(self._library_payload())
        rumps.notification(
            self.t("notif_resync"),
            f"{len(self._favorites)} record(s) / {len(self._categories)} categories",
            self._dated(),
        )

    @rumps.clicked(LBL_MANAGE_CATEGORIES)
    def manage_categories(self, _):
        self._console.show(self._library_payload(), open_categories=True)

    @rumps.clicked(LBL_OPEN_LIBRARY)
    def open_console(self, _):
        self._console.show(self._library_payload())

    @rumps.clicked(LBL_CREATE_PROMPT)
    def create_prompt(self, _):
        self._console.show(self._library_payload(), auto_create=True)

    @rumps.clicked(LBL_QUICK_QUESTION)
    def ask_quick_question(self, _):
        self._console.show(self._library_payload(), open_quick_question=True)

    def _handle_console_message(self, msg):
        action = msg.get("action")
        if action == "ready":
            self._console.reload(self._library_payload())
            queued_create = getattr(self._console, "_fire_create_on_ready", None)
            if queued_create is not None:
                self._console._fire_create_on_ready = None
                self._console.fire_create_now(queued_create)
            queued_clip = getattr(self._console, "_fire_clip_on_ready", None)
            if queued_clip is not None:
                self._console._fire_clip_on_ready = None
                self._console.open_clipboard_editor(queued_clip)
            if getattr(self._console, "_fire_clips_on_ready", False):
                self._console._fire_clips_on_ready = False
                self._console._fire("if (window.openClipsView) window.openClipsView();")
            if getattr(self._console, "_fire_hotkeys_on_ready", False):
                self._console._fire_hotkeys_on_ready = False
                self._console._fire("if (window.openHotkeyManager) window.openHotkeyManager();")
            if getattr(self._console, "_fire_refiners_on_ready", False):
                self._console._fire_refiners_on_ready = False
                self._console._fire("if (window.openRefinersView) window.openRefinersView();")
            if getattr(self._console, "_fire_categories_on_ready", False):
                self._console._fire_categories_on_ready = False
                self._console._fire("if (window.openCatManager) window.openCatManager();")
            if getattr(self._console, "_fire_help_on_ready", False):
                self._console._fire_help_on_ready = False
                self._console._fire("if (window.showHelp) window.showHelp();")
            if getattr(self._console, "_fire_quick_question_on_ready", False):
                self._console._fire_quick_question_on_ready = False
                self._console._fire("if (window.openQuickQuestion) window.openQuickQuestion();")
            return
        if action == "theme_changed":
            new_theme = msg.get("theme")
            if new_theme and new_theme != self._theme:
                self._set_theme(new_theme)
            return
        if action == "copy":
            item = self._find_favorite(msg.get("id"))
            if item:
                pyperclip.copy(item.get("body", ""))
                self._set_status("ok")
                rumps.notification(
                    self.t("notif_complete"),
                    item.get("title", "(untitled)"),
                    self.t("msg_paste"),
                )
            return
        if action == "clone":
            item = self._find_favorite(msg.get("id"))
            if item:
                now = datetime.now(timezone.utc).isoformat()
                clone = {
                    "id": str(uuid.uuid4()),
                    "title": f"{item.get('title', '(untitled)')} (COPY)",
                    "body": item.get("body", ""),
                    "category": item.get("category", DEFAULT_CATEGORY),
                    "created_at": now,
                }
                idx = self._favorites.index(item)
                self._favorites.insert(idx + 1, clone)
                self._persist()
                rumps.notification(
                    self.t("notif_created"),
                    clone["title"],
                    self._dated(),
                )
            return
        if action == "delete":
            target_id = msg.get("id")
            self._favorites = [x for x in self._favorites if x.get("id") != target_id]
            self._persist()
            return
        if action == "create":
            title = (msg.get("title") or "").strip()
            body = msg.get("body") or ""
            category = sanitize_category(msg.get("category"))
            if not title or not body.strip():
                return
            if category not in self._categories:
                self._categories.append(category)
            entry = {
                "id": str(uuid.uuid4()),
                "title": title,
                "body": body,
                "category": category,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._favorites.append(entry)
            self._persist()
            rumps.notification(
                self.t("notif_created"),
                f"{category} ▸ {title}",
                self._dated(),
            )
            return
        if action == "edit":
            target_id = msg.get("id")
            new_title = (msg.get("title") or "").strip()
            new_body = msg.get("body") or ""
            if not new_title or not new_body.strip():
                return
            for x in self._favorites:
                if x.get("id") == target_id:
                    x["title"] = new_title
                    x["body"] = new_body
                    x["updated_at"] = datetime.now(timezone.utc).isoformat()
                    break
            self._persist()
            rumps.notification(
                self.t("notif_updated"),
                new_title,
                self._dated(),
            )
            return
        if action == "move":
            target_id = msg.get("id")
            new_cat = sanitize_category(msg.get("category"))
            if new_cat not in self._categories:
                self._categories.append(new_cat)
            for x in self._favorites:
                if x.get("id") == target_id:
                    x["category"] = new_cat
                    break
            self._persist()
            return
        if action == "clip_write":
            body = msg.get("body") or ""
            pyperclip.copy(body)
            self._set_status("ok")
            rumps.notification(
                self.t("notif_complete"),
                self.t("msg_clip_saved"),
                self.t("msg_paste"),
            )
            self._console.clip_busy_done("CLIPBOARD EDITOR — COPIED")
            return
        if action == "clip_refine":
            body = msg.get("body") or ""
            if not body.strip() or not self._ensure_client():
                self._console.clip_busy_done()
                return
            def _work_refine():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    refined = self.refine(body)
                    self._console.push_refinement(refined)
                    self._set_status("ok")
                except Exception as e:
                    self._console.clip_busy_done()
                    rumps.notification(self.t("notif_fault"), "Refinement failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_refine, daemon=True).start()
            return
        if action == "clip_save":
            body = msg.get("body") or ""
            if not body.strip():
                self._console.clip_busy_done()
                return
            self._console.close_clipboard_editor()
            self._save_favorite_async(body)
            return
        if action == "clip_save_clip":
            body = msg.get("body") or ""
            if not body.strip():
                self._console.clip_busy_done()
                return
            self._save_clip(body)
            self._console.clip_busy_done()
            self._console.close_clipboard_editor()
            return
        if action == "quick_question":
            text = (msg.get("text") or "").strip()
            if not text:
                self._console.push_quick_answer("")
                return
            if self._busy:
                self._console.push_quick_answer(
                    "Busy with another request — try again in a moment."
                )
                return
            # Resolve the requested provider/model, falling back to the active
            # default. A one-off question can target any model without changing
            # the global default selection.
            provider = msg.get("provider")
            model = msg.get("model")
            if provider not in PROVIDERS:
                provider, model = self._provider, self._model
            elif model not in PROVIDERS[provider]["models"]:
                model = PROVIDERS[provider]["default_model"]
            # Build/fetch the client on the main thread (credential prompts use AppKit).
            client = self._client_for(provider)
            if client is None:
                self._console.push_quick_answer(
                    "No model client available. Set up provider credentials and retry."
                )
                return
            def _work_question():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    answer = call_chat(
                        provider, client, model,
                        system=QUICK_QUESTION_PROMPT,
                        user=text,
                        max_tokens=1024,
                    )
                    self._console.push_quick_answer(answer)
                    self._set_status("ok")
                except Exception as e:
                    self._console.push_quick_answer(f"Error: {e}")
                    self._set_status("idle", reset=False)
                    rumps.notification(self.t("notif_fault"), "Question failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_question, daemon=True).start()
            return
        if action == "quick_copy":
            body = msg.get("body") or ""
            if not body.strip():
                return
            pyperclip.copy(body)
            self._set_status("ok")
            rumps.notification(
                self.t("notif_complete"),
                "Answer copied",
                self.t("msg_paste"),
            )
            return
        if action == "quick_save_clip":
            body = msg.get("body") or ""
            if not body.strip():
                return
            self._save_clip(body)
            return
        if action == "clip_copy":
            target_id = msg.get("id")
            clip = next((c for c in self._clips if c.get("id") == target_id), None)
            body = (clip or {}).get("body", "") if clip else (msg.get("body") or "")
            pyperclip.copy(body)
            self._set_status("ok")
            rumps.notification(
                self.t("notif_complete"),
                "Clip copied",
                self.t("msg_paste"),
            )
            return
        if action == "clip_delete":
            target_id = msg.get("id")
            self._clips = [c for c in self._clips if c.get("id") != target_id]
            self._persist_clips()
            return
        if action == "clip_edit":
            target_id = msg.get("id")
            new_body = msg.get("body") or ""
            if not new_body.strip():
                return
            for c in self._clips:
                if c.get("id") == target_id:
                    c["body"] = new_body
                    c["updated_at"] = datetime.now(timezone.utc).isoformat()
                    break
            self._persist_clips()
            return
        if action == "clip_promote":
            target_id = msg.get("id")
            clip = next((c for c in self._clips if c.get("id") == target_id), None)
            if not clip:
                return
            body = clip.get("body", "")
            if not body.strip():
                return
            self._clips = [c for c in self._clips if c.get("id") != target_id]
            self._persist_clips()
            self._save_favorite_async(body)
            return
        if action == "clip_clone":
            target_id = msg.get("id")
            clip = next((c for c in self._clips if c.get("id") == target_id), None)
            if clip:
                clone = {
                    "id": uuid.uuid4().hex,
                    "body": clip.get("body", ""),
                    "created_at": datetime.now(timezone.utc).isoformat(),
                }
                idx = self._clips.index(clip)
                self._clips.insert(idx + 1, clone)
                self._persist_clips()
            return
        if action == "clip_create":
            body = msg.get("body") or ""
            if not body.strip():
                return
            self._save_clip(body)
            return
        if action == "creator_improve":
            body = msg.get("body") or ""
            if not body.strip() or not self._ensure_client():
                self._console.creator_busy_done()
                return
            def _work_improve():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    improved = self.refine(body)
                    self._console.push_creator_improvement(improved)
                    self._set_status("ok")
                except Exception as e:
                    self._console.creator_busy_done()
                    rumps.notification(self.t("notif_fault"), "Improvement failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_improve, daemon=True).start()
            return
        if action == "edit_refine":
            body = msg.get("body") or ""
            if not body.strip() or not self._ensure_client():
                self._console.edit_busy_done()
                return
            def _work_edit_refine():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    refined = self.refine(body)
                    self._console.push_edit_refinement(refined)
                    self._set_status("ok")
                except Exception as e:
                    self._console.edit_busy_done()
                    rumps.notification(self.t("notif_fault"), "Refinement failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_edit_refine, daemon=True).start()
            return
        if action == "new_category":
            name = sanitize_category(msg.get("name"))
            if name and name not in self._categories:
                self._categories.append(name)
                self._persist()
            return
        if action == "rename_category":
            old = (msg.get("old") or "").strip()
            new = sanitize_category(msg.get("new"))
            if not old or not new or old == new:
                return
            if old in self._categories:
                self._categories[self._categories.index(old)] = new
            for x in self._favorites:
                if x.get("category") == old:
                    x["category"] = new
            self._persist()
            return
        if action == "refiner_save":
            rid = (msg.get("id") or "").strip()
            role = (msg.get("role") or "").strip()
            body = (msg.get("body") or "").strip()
            if not role or not body:
                return
            now = datetime.now(timezone.utc).isoformat()
            existing = next((r for r in self._refiners if r.get("id") == rid), None) if rid else None
            if existing:
                existing["role"] = role
                existing["body"] = body
                existing["updated_at"] = now
            else:
                self._refiners.append({
                    "id": uuid.uuid4().hex,
                    "role": role,
                    "body": body,
                    "default": not self._refiners,
                    "created_at": now,
                    "updated_at": now,
                })
            self._persist_refiners()
            return
        if action == "refiner_delete":
            rid = (msg.get("id") or "").strip()
            self._refiners = [r for r in self._refiners if r.get("id") != rid]
            # _normalize_refiners (in _persist) reseeds if empty and re-elects a
            # default if the deleted refiner held the flag.
            self._persist_refiners()
            return
        if action == "refiner_clone":
            rid = (msg.get("id") or "").strip()
            src = next((r for r in self._refiners if r.get("id") == rid), None)
            if src:
                now = datetime.now(timezone.utc).isoformat()
                clone = {
                    "id": uuid.uuid4().hex,
                    "role": f"{src.get('role', '(untitled)')} (COPY)",
                    "body": src.get("body", ""),
                    "default": False,
                    "created_at": now,
                    "updated_at": now,
                }
                idx = self._refiners.index(src)
                self._refiners.insert(idx + 1, clone)
                self._persist_refiners()
            return
        if action == "refiner_set_default":
            rid = (msg.get("id") or "").strip()
            if any(r.get("id") == rid for r in self._refiners):
                for r in self._refiners:
                    r["default"] = (r.get("id") == rid)
                self._persist_refiners()
            return
        if action == "hotkey_set":
            aid = msg.get("action_id") or ""
            mods = list(msg.get("mods") or [])
            key = msg.get("key") or ""
            ok = self._hotkey_set(aid, mods, key)
            self._console.reload(self._library_payload())
            if ok:
                rumps.notification(self.t("notif_complete"), "Hotkey bound", f"{format_combo(mods, key)}")
            return
        if action == "hotkey_unbind":
            aid = msg.get("action_id") or ""
            self._hotkey_unbind(aid)
            self._console.reload(self._library_payload())
            return
        if action == "hotkey_set_enabled":
            self._hotkeys_enabled = bool(msg.get("enabled", True))
            self._hotkey_toggle_item.title = LBL_HOTKEYS_ON if self._hotkeys_enabled else LBL_HOTKEYS_OFF
            self._hotkey_mgr.set_enabled(self._hotkeys_enabled)
            save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
            self._refresh_menu_labels()
            self._console.reload(self._library_payload())
            return
        if action == "hotkey_unbind_all":
            self._hotkey_mgr.unbind_all()
            self._hotkey_bindings = {}
            save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
            self._refresh_menu_labels()
            self._console.reload(self._library_payload())
            return
        if action == "delete_category":
            name = (msg.get("name") or "").strip()
            if not name or name not in self._categories:
                return
            self._categories.remove(name)
            if DEFAULT_CATEGORY not in self._categories:
                self._categories.insert(0, DEFAULT_CATEGORY)
            for x in self._favorites:
                if x.get("category") == name:
                    x["category"] = DEFAULT_CATEGORY
            self._persist()
            return

    def _hotkey_set(self, action_id, mods, key):
        if not action_id or not isinstance(mods, list) or not isinstance(key, str):
            return False
        # Reject duplicate (mods,key) — collisions are warned in JS, but we
        # still defend at the Python boundary in case a stale UI state slips
        # through.
        canon_mods = sorted(m.lower() for m in mods)
        canon_key = key.upper()
        for aid, b in self._hotkey_bindings.items():
            if aid == action_id:
                continue
            if sorted(m.lower() for m in (b.get("mods") or [])) == canon_mods and (b.get("key") or "").upper() == canon_key:
                rumps.notification(self.t("notif_fault"), "Hotkey conflict", f"Already bound: {format_combo(mods, key)}")
                return False
        ok = self._hotkey_mgr.bind(action_id, mods, key)
        if not ok:
            rumps.notification(self.t("notif_fault"), "Hotkey rejected", f"OS refused {format_combo(mods, key)}")
            return False
        self._hotkey_bindings[action_id] = {"mods": list(mods), "key": key}
        save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
        self._refresh_menu_labels()
        return True

    def _hotkey_unbind(self, action_id):
        if action_id in self._hotkey_bindings:
            self._hotkey_mgr.unbind(action_id)
            self._hotkey_bindings.pop(action_id, None)
            save_hotkeys(self._hotkeys_enabled, self._hotkey_bindings)
            self._refresh_menu_labels()

    def _find_favorite(self, fav_id):
        for x in self._favorites:
            if x.get("id") == fav_id:
                return x
        return None

    def reset_credentials(self, _):
        self._reset_provider_credentials(self._provider)

    def _run(self, refiner=None):
        self._busy = True
        refined = None
        try:
            text = pyperclip.paste().strip()
            if not text:
                self._set_status("idle", reset=False)
                self._hud.show_fault(self.t("msg_empty_refine"))
                return
            self._set_status("busy", reset=False)
            role = (refiner or self._default_refiner()).get("role") or ""
            self._hud.show_running(f"Refining{(' · ' + role) if role else ''}…")
            refined = self.refine(text, refiner=refiner)
            pyperclip.copy(refined)
            self._set_status("ok")
            # Completion toast offers an inline Save (auto-categorized, no
            # modal). The button click spawns the save worker; if untouched the
            # toast just auto-dismisses.
            self._hud.show_saveable(
                "Refined — paste with ⌘V",
                on_save=lambda: self._save_favorite_async(refined, auto=True, hud=True),
            )
        except Exception as e:
            self._set_status("idle", reset=False)
            self._hud.show_fault("Refinement failed")
            rumps.notification(self.t("notif_fault"), "Refinement failed", str(e))
        finally:
            self._busy = False

    def show_hotkeys(self, _):
        self._console.show(self._library_payload(), open_hotkeys=True)

    @rumps.clicked(LBL_HELP)
    def show_help(self, _):
        self._console.show(self._library_payload(), open_help=True)


if __name__ == "__main__":
    App().run()
