"""
BarPrompter — Mac Menu Bar Prompt Refiner (LCARS edition)
Copy your rough prompt (Cmd+C), click ◣ in menu bar, hit Refine.
Refined prompt is silently copied to clipboard — paste with Cmd+V.

Requirements:
    pip install rumps pyperclip anthropic openai keyring pyobjc-framework-WebKit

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

from lcars_window import LCARSWindow
from themes import THEMES, THEME_ORDER, DEFAULT_THEME, t as _t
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

DEFAULT_CATEGORY = "General"

FAVORITES_DIR = Path.home() / "Library" / "Application Support" / "BarPrompter"
FAVORITES_PATH = FAVORITES_DIR / "favorites.json"
FAVORITES_CORRUPT_PATH = FAVORITES_DIR / "favorites.corrupt.json"
CLIPS_PATH = FAVORITES_DIR / "clips.json"
CLIPS_CORRUPT_PATH = FAVORITES_DIR / "clips.corrupt.json"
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

# ── LCARS labels ────────────────────────────────────────
LBL_EDIT_CLIPBOARD = "Open clipboard in editor"
LBL_REFINE = "Refine copied prompt"
LBL_SAVE_CLIP = "Commit clipboard to archive"
LBL_ARCHIVE = "Prompt Archive"
LBL_CLIPS = "Clips"
LBL_MANAGE_CLIPS = "Manage clips…"
LBL_OPEN_LIBRARY = "Open Library…"
LBL_CREATE_PROMPT = "Create new prompt…"
LBL_NEW_CATEGORY = "New category…"
LBL_MANAGE_CATEGORIES = "Manage categories…"
LBL_EDIT_ARCHIVE = "Edit archive (TextEdit)…"
LBL_RELOAD_ARCHIVE = "Re-sync archive"
LBL_HOTKEYS = "Hotkey setup…"
LBL_RESET_CREDS = "Reset access codes…"
LBL_HELP = "Operations briefing"
LBL_THEME = "Visual skin"
LBL_MODEL = "AI Model"


HOTKEY_INSTRUCTIONS_TEXT = (
    "Bind a system-wide hotkey to open the LCARS Library, refine the clipboard, "
    "or commit the clipboard to the archive — using Apple's built-in Shortcuts app.\n\n"
    "STEPS\n"
    "  1. Open the Shortcuts app (⌘Space → 'Shortcuts').\n"
    "  2. Click + to create a new shortcut.\n"
    "  3. Search for 'Run Shell Script' and drag it into the shortcut.\n"
    "  4. Paste ONE of the commands below into the shell script box.\n"
    "  5. Name the shortcut (e.g. 'Open LCARS Library').\n"
    "  6. Click the (i) info icon at the top → check 'Use as Quick Action'.\n"
    "  7. System Settings → Keyboard → Keyboard Shortcuts → Services → 'General' "
    "→ find your shortcut → click 'none' → press your hotkey (e.g. ⌃⌥⌘L).\n\n"
    "TRIGGER COMMANDS  (paste one into the shell script action)\n\n"
    "  Open the Library window:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/open-library\"\n\n"
    "  Refine the clipboard:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/refine\"\n\n"
    "  Commit the clipboard to the archive:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/save\"\n\n"
    "  Open the Library with the New Prompt editor pre-launched:\n"
    "    touch \"$HOME/Library/Application Support/BarPrompter/triggers/create-prompt\"\n\n"
    "HOW IT WORKS\n"
    "  BarPrompter watches the triggers/ folder every 500ms. Creating a file "
    "with one of the names above fires the action and the file is immediately "
    "deleted. Any tool that can run a shell command (Shortcuts, Raycast, Alfred, "
    "Karabiner, Hammerspoon) can act as the hotkey source.\n\n"
    "TEST FROM TERMINAL\n"
    "    touch ~/Library/Application\\ Support/BarPrompter/triggers/open-library"
)


def stardate(dt=None):
    """A whimsical stardate-ish string. Uses ISO date because real stardates are nonsense."""
    if dt is None:
        dt = datetime.now(timezone.utc)
    return dt.strftime("%Y.%j")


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
        for x in items:
            if not x.get("category"):
                x["category"] = DEFAULT_CATEGORY
        cats = data.get("categories")
        if not isinstance(cats, list) or not cats:
            cats = [DEFAULT_CATEGORY]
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
        rumps.notification("LCARS // Archive Fault", "Corrupted record quarantined", str(e))
        return [], [DEFAULT_CATEGORY]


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
        rumps.notification("LCARS // Clips Fault", "Corrupted clips quarantined", str(e))
        return []


def save_clips(items):
    FAVORITES_DIR.mkdir(parents=True, exist_ok=True)
    CLIPS_PATH.write_text(json.dumps({"clips": items}, indent=2))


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
        cat = out.strip().strip('"').strip("'").strip(".")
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
        self.menu = [
            rumps.MenuItem(LBL_OPEN_LIBRARY, callback=self.open_library),
            None,
            self._div_comm,
            rumps.MenuItem(LBL_EDIT_CLIPBOARD, callback=self.edit_clipboard),
            rumps.MenuItem(LBL_REFINE, callback=self.refine_prompt),
            None,
            self._div_archive,
            rumps.MenuItem(LBL_SAVE_CLIP, callback=self.save_clipboard),
            self._archive_menu,
            self._clips_menu,
            rumps.MenuItem(LBL_CREATE_PROMPT, callback=self.create_prompt),
            rumps.MenuItem(LBL_NEW_CATEGORY, callback=self.new_category),
            rumps.MenuItem(LBL_MANAGE_CATEGORIES, callback=self.manage_categories),
            rumps.MenuItem(LBL_EDIT_ARCHIVE, callback=self.manage_favorites),
            rumps.MenuItem(LBL_RELOAD_ARCHIVE, callback=self.reload_favorites),
            None,
            self._div_system,
            self._theme_menu,
            self._model_menu,
            rumps.MenuItem(LBL_HOTKEYS, callback=self.show_hotkeys),
            rumps.MenuItem(LBL_RESET_CREDS, callback=self.reset_credentials),
            rumps.MenuItem(LBL_HELP, callback=self.show_help),
            None,
            self._quit_item,
        ]
        self._build_theme_menu()
        self._build_model_menu()
        self._busy = False
        self._client = None
        self._client_provider = None
        self._favorites, self._categories = load_favorites()
        self._clips = load_clips()
        self._lcars = LCARSWindow(on_message=self._handle_lcars_message, initial_theme=self._theme)
        self._rebuild_archive_menu()
        self._rebuild_clips_menu()
        self._ensure_client()
        TRIGGERS_DIR.mkdir(parents=True, exist_ok=True)
        self._trigger_timer = rumps.Timer(self._poll_triggers, TRIGGER_POLL_SEC)
        self._trigger_timer.start()

    # ── Theme helpers ────────────────────────────────────
    def t(self, key, default=""):
        return _t(self._theme, key, default)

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
        if provider_key == self._provider:
            try:
                self._client = build_client(provider_key, creds)
                self._client_provider = provider_key
            except Exception as e:
                rumps.notification(self.t("notif_fault"), "Client init failed", str(e))
                return
        rumps.notification(
            self.t("notif_creds"),
            f"{PROVIDERS[provider_key]['name']} credentials saved",
            f"Stardate {stardate()}",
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
        self._lcars.set_theme(theme_key, window_title=self.t("window_title"))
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
        if action == "open-library":
            self.open_library(None)
        elif action == "refine":
            if not self._busy and self._ensure_client():
                threading.Thread(target=self._run, daemon=True).start()
        elif action == "save":
            self.save_clipboard(None)
        elif action == "create-prompt":
            self.create_prompt(None)

    def _persist(self):
        save_favorites(self._favorites, self._categories)
        self._rebuild_archive_menu()
        self._lcars.reload({
            "favorites": self._favorites,
            "categories": self._categories,
            "clips": self._clips,
            "theme": self._theme,
        })

    def _persist_clips(self):
        save_clips(self._clips)
        self._rebuild_clips_menu()
        self._lcars.reload({
            "favorites": self._favorites,
            "categories": self._categories,
            "clips": self._clips,
            "theme": self._theme,
        })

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
        creds = load_creds(self._provider)
        if not creds:
            creds = prompt_for_provider_credentials(self._provider, self._theme)
            if not creds:
                rumps.alert(
                    self.t("dlg_authz_title"),
                    self.t("dlg_authz_msg"),
                )
                return False
            save_creds(self._provider, creds)
        try:
            self._client = build_client(self._provider, creds)
            self._client_provider = self._provider
        except Exception as e:
            rumps.notification(self.t("notif_fault"), "Client init failed", str(e))
            return False
        return True

    def refine(self, text):
        return call_chat(
            self._provider, self._client, self._model,
            system=SYSTEM_PROMPT,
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
        self._lcars.show(theme=self._theme, payload={
            "favorites": self._favorites,
            "categories": self._categories,
            "clips": self._clips,
            "theme": self._theme,
        }, open_clips=True)

    def _save_favorite_async(self, body):
        if not self._ensure_client():
            return
        def _work():
            prev_busy = self._busy
            self._busy = True
            self._set_status("busy", reset=False)
            try:
                title = generate_title(self._provider, self._client, self._model, body)
                suggested = suggest_category(self._provider, self._client, self._model, body, self._categories)
                category = self._prompt_category(title, suggested)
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
                rumps.notification(
                    self.t("notif_archived"),
                    f"{category} ▸ {title}",
                    f"Stardate {stardate()} — {self.t('msg_committed')}",
                )
            except Exception as e:
                self._set_status("idle", reset=False)
                rumps.notification(self.t("notif_fault"), "Save failed", str(e))
            finally:
                self._busy = prev_busy
        threading.Thread(target=_work, daemon=True).start()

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
        text = (r.text or "").strip()
        return text or DEFAULT_CATEGORY

    @rumps.clicked(LBL_EDIT_CLIPBOARD)
    def edit_clipboard(self, _):
        current = pyperclip.paste()
        self._lcars.show(
            {
                "favorites": self._favorites,
                "categories": self._categories,
                "theme": self._theme,
            },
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

    @rumps.clicked(LBL_SAVE_CLIP)
    def save_clipboard(self, _):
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
        self._save_favorite_async(text)

    @rumps.clicked(LBL_EDIT_ARCHIVE)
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

    @rumps.clicked(LBL_RELOAD_ARCHIVE)
    def reload_favorites(self, _):
        self._favorites, self._categories = load_favorites()
        self._rebuild_archive_menu()
        self._lcars.reload({
            "favorites": self._favorites,
            "categories": self._categories,
            "theme": self._theme,
        })
        rumps.notification(
            self.t("notif_resync"),
            f"{len(self._favorites)} record(s) / {len(self._categories)} categories",
            f"Stardate {stardate()}",
        )

    @rumps.clicked(LBL_NEW_CATEGORY)
    def new_category(self, _):
        win = rumps.Window(
            title=self.t("dlg_new_cat_title"),
            message=self.t("dlg_new_cat_msg"),
            default_text="",
            ok=self.t("btn_create"),
            cancel=self.t("btn_cancel"),
            dimensions=(360, 24),
        )
        r = win.run()
        if not r.clicked:
            return
        name = (r.text or "").strip()
        if not name:
            return
        if name in self._categories:
            rumps.notification(self.t("notif_cat_added"), name, "Already exists")
            return
        self._categories.append(name)
        self._persist()
        rumps.notification(self.t("notif_cat_added"), name, f"Stardate {stardate()}")

    @rumps.clicked(LBL_MANAGE_CATEGORIES)
    def manage_categories(self, _):
        if not self._categories:
            rumps.alert(self.t("dlg_no_cat_title"), self.t("dlg_no_cat_msg"))
            return
        listing = "\n".join(f"  {i+1:02d} ▸ {c}" for i, c in enumerate(self._categories))
        win = rumps.Window(
            title=self.t("dlg_manage_cat_title"),
            message=(
                f"Categories on file:\n{listing}\n\n"
                "Commands (type one):\n"
                "  r N NEW_NAME    rename category #N\n"
                "  d N             delete category #N (prompts move to General)\n"
                "  + NEW_NAME      add a new category"
            ),
            default_text="",
            ok=self.t("btn_apply"),
            cancel=self.t("btn_done"),
            dimensions=(420, 60),
        )
        r = win.run()
        if not r.clicked or not r.text.strip():
            return
        try:
            self._apply_category_command(r.text.strip())
        except Exception as e:
            rumps.notification(self.t("notif_fault"), str(e), "Try again")

    def _apply_category_command(self, cmd):
        parts = cmd.split(maxsplit=2)
        op = parts[0].lower()
        if op == "+" and len(parts) >= 2:
            name = cmd[1:].strip()
            if name and name not in self._categories:
                self._categories.append(name)
                self._persist()
                rumps.notification(self.t("notif_cat_added"), name, "")
            return
        if op == "r" and len(parts) >= 3:
            idx = int(parts[1]) - 1
            new_name = parts[2].strip()
            if 0 <= idx < len(self._categories) and new_name:
                old = self._categories[idx]
                self._categories[idx] = new_name
                for x in self._favorites:
                    if x.get("category") == old:
                        x["category"] = new_name
                self._persist()
                rumps.notification(self.t("notif_cat_renamed"), f"{old} → {new_name}", "")
            return
        if op == "d" and len(parts) >= 2:
            idx = int(parts[1]) - 1
            if 0 <= idx < len(self._categories):
                old = self._categories.pop(idx)
                if DEFAULT_CATEGORY not in self._categories:
                    self._categories.insert(0, DEFAULT_CATEGORY)
                for x in self._favorites:
                    if x.get("category") == old:
                        x["category"] = DEFAULT_CATEGORY
                self._persist()
                rumps.notification(self.t("notif_cat_deleted"), old, f"Prompts moved to {DEFAULT_CATEGORY}")
            return
        raise ValueError(f"Unrecognized command: {cmd}")

    @rumps.clicked(LBL_OPEN_LIBRARY)
    def open_library(self, _):
        self._lcars.show({
            "favorites": self._favorites,
            "categories": self._categories,
            "theme": self._theme,
        })

    @rumps.clicked(LBL_CREATE_PROMPT)
    def create_prompt(self, _):
        self._lcars.show(
            {
                "favorites": self._favorites,
                "categories": self._categories,
                "theme": self._theme,
            },
            auto_create=True,
        )

    def _handle_lcars_message(self, msg):
        action = msg.get("action")
        if action == "ready":
            self._lcars.reload({
                "favorites": self._favorites,
                "categories": self._categories,
                "clips": self._clips,
                "theme": self._theme,
            })
            if getattr(self._lcars, "_fire_create_on_ready", False):
                self._lcars._fire_create_on_ready = False
                self._lcars.fire_create_now()
            queued_clip = getattr(self._lcars, "_fire_clip_on_ready", None)
            if queued_clip is not None:
                self._lcars._fire_clip_on_ready = None
                self._lcars.open_clipboard_editor(queued_clip)
            if getattr(self._lcars, "_fire_clips_on_ready", False):
                self._lcars._fire_clips_on_ready = False
                self._lcars._fire("if (window.openClipsView) window.openClipsView();")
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
        if action == "delete":
            target_id = msg.get("id")
            self._favorites = [x for x in self._favorites if x.get("id") != target_id]
            self._persist()
            return
        if action == "rename":
            target_id = msg.get("id")
            new_title = (msg.get("title") or "").strip()
            if not new_title:
                return
            for x in self._favorites:
                if x.get("id") == target_id:
                    x["title"] = new_title
                    break
            self._persist()
            return
        if action == "create":
            title = (msg.get("title") or "").strip()
            body = msg.get("body") or ""
            category = (msg.get("category") or "").strip() or DEFAULT_CATEGORY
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
                f"Stardate {stardate()}",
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
                f"Stardate {stardate()}",
            )
            return
        if action == "move":
            target_id = msg.get("id")
            new_cat = (msg.get("category") or "").strip() or DEFAULT_CATEGORY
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
            self._lcars.clip_busy_done("CLIPBOARD EDITOR — COPIED")
            return
        if action == "clip_refine":
            body = msg.get("body") or ""
            if not body.strip() or not self._ensure_client():
                self._lcars.clip_busy_done()
                return
            def _work_refine():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    refined = self.refine(body)
                    self._lcars.push_refinement(refined)
                    self._set_status("ok")
                except Exception as e:
                    self._lcars.clip_busy_done()
                    rumps.notification(self.t("notif_fault"), "Refinement failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_refine, daemon=True).start()
            return
        if action == "clip_save":
            body = msg.get("body") or ""
            if not body.strip():
                self._lcars.clip_busy_done()
                return
            self._lcars.close_clipboard_editor()
            self._save_favorite_async(body)
            return
        if action == "clip_save_clip":
            body = msg.get("body") or ""
            if not body.strip():
                self._lcars.clip_busy_done()
                return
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
                f"Stardate {stardate()}",
            )
            self._lcars.clip_busy_done()
            self._lcars.close_clipboard_editor()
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
        if action == "creator_improve":
            body = msg.get("body") or ""
            if not body.strip() or not self._ensure_client():
                self._lcars.creator_busy_done()
                return
            def _work_improve():
                prev_busy = self._busy
                self._busy = True
                self._set_status("busy", reset=False)
                try:
                    improved = self.refine(body)
                    self._lcars.push_creator_improvement(improved)
                    self._set_status("ok")
                except Exception as e:
                    self._lcars.creator_busy_done()
                    rumps.notification(self.t("notif_fault"), "Improvement failed", str(e))
                finally:
                    self._busy = prev_busy
            threading.Thread(target=_work_improve, daemon=True).start()
            return
        if action == "new_category":
            name = (msg.get("name") or "").strip()
            if name and name not in self._categories:
                self._categories.append(name)
                self._persist()
            return
        if action == "rename_category":
            old = (msg.get("old") or "").strip()
            new = (msg.get("new") or "").strip()
            if not old or not new or old == new:
                return
            if old in self._categories:
                self._categories[self._categories.index(old)] = new
            for x in self._favorites:
                if x.get("category") == old:
                    x["category"] = new
            self._persist()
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

    def _find_favorite(self, fav_id):
        for x in self._favorites:
            if x.get("id") == fav_id:
                return x
        return None

    @rumps.clicked(LBL_RESET_CREDS)
    def reset_credentials(self, _):
        self._reset_provider_credentials(self._provider)

    def _run(self):
        self._busy = True
        refined = None
        try:
            text = pyperclip.paste().strip()
            if not text:
                self._set_status("idle", reset=False)
                rumps.notification(
                    self.t("notif_empty"),
                    self.t("msg_empty_refine"),
                    self.t("msg_copy_first"),
                )
                return
            self._set_status("busy", reset=False)
            refined = self.refine(text)
            pyperclip.copy(refined)
            self._set_status("ok")
        except Exception as e:
            self._set_status("idle", reset=False)
            rumps.notification(self.t("notif_fault"), "Refinement failed", str(e))
        finally:
            self._busy = False
        if refined:
            response = rumps.alert(
                title=self.t("dlg_save_title"),
                message=self.t("dlg_save_msg"),
                ok=self.t("btn_commit"),
                cancel=self.t("btn_discard"),
            )
            if response == 1:
                self._save_favorite_async(refined)

    @rumps.clicked(LBL_HOTKEYS)
    def show_hotkeys(self, _):
        rumps.alert(
            f"{self.t('dlg_hotkeys_title')} — Stardate {stardate()}",
            HOTKEY_INSTRUCTIONS_TEXT,
            ok=self.t("btn_got_it"),
        )

    @rumps.clicked(LBL_HELP)
    def show_help(self, _):
        rumps.alert(
            f"{self.t('dlg_help_title')} — Stardate {stardate()}",
            "COMM OPS\n"
            "  • Copy a rough prompt (⌘C)\n"
            "  • Click ◣ → Refine copied prompt\n"
            "  • Paste the refined version (⌘V)\n\n"
            "PROMPT ARCHIVE\n"
            "  • After refining, you'll be asked to commit it\n"
            "  • Or 'Commit clipboard to archive' anytime\n"
            "  • Click any record in the Archive submenu to load it into the buffer\n"
            "  • 'Open LCARS Library…' for the full visual archive (search, copy, rename, delete)\n"
            "  • 'Edit archive' opens favorites.json — 'Re-sync archive' reloads after edits\n\n"
            "HOTKEYS (via macOS Shortcuts or any keybinder)\n"
            f"  Bind a hotkey to: touch {TRIGGERS_DIR}/open-library\n"
            f"  Or:               touch {TRIGGERS_DIR}/refine\n"
            f"  Or:               touch {TRIGGERS_DIR}/save\n\n"
            "STATUS GLYPHS\n"
            f"  {self.t('glyph_idle')}  standby\n"
            f"  {self.t('glyph_busy')}  transmitting\n"
            f"  {self.t('glyph_ok')}  acknowledged"
        )


if __name__ == "__main__":
    App().run()
