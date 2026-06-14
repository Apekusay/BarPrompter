"""
Theme registry — controls how every user-facing string and every visual surface
looks across MacSE, TANDY, LCARS, NES, BBS, Dark, and Light themes.

Three layers:
  THEMES        — string voicing per theme (notification titles, alerts, glyphs,
                  dividers, and the per-theme `window_title`)
  CSS_THEMES    — CSS overrides per theme for the Console WebView
  HUD_PALETTES  — colors + a macOS-resolvable font for the native refine toast HUD

The Console always loads the same base HTML markup (whose default look is the LCARS
skin); per-theme CSS swaps colors, fonts, borders, and decorations. The body element
gets `class="theme-<name>"`. The `window_title` string is both the NSWindow title and
the in-Console header (the "PROMPT ARCHIVE" slot).
"""


# ── Strings ────────────────────────────────────────────────────────────────

THEMES = {
    "lcars": {
        "name": "LCARS",
        "glyph_idle": "◣",
        "glyph_busy": "◐",
        "glyph_ok": "◉",
        "window_title": "P-LCARS <<ACCESS GRANTED>>",
        "date_label": "STARDATE",

        # Section dividers (menu bar)
        "div_comm": "── COMM OPS ──",
        "div_archive": "── PROMPT ARCHIVE ──",
        "div_system": "── SYSTEM ──",

        # Quit label
        "quit": "Disengage",

        # Notification titles
        "notif_complete": "LCARS // Transmission Complete",
        "notif_archived": "LCARS // Archived",
        "notif_updated": "LCARS // Record Updated",
        "notif_created": "LCARS // Record Created",
        "notif_resync": "LCARS // Re-sync Complete",
        "notif_creds": "LCARS // Access Codes Updated",
        "notif_fault": "LCARS // Archive Fault",
        "notif_busy": "LCARS // Channel Busy",
        "notif_empty": "LCARS // Empty Buffer",
        "notif_ed_open": "LCARS // Archive Editor",
        "notif_cat_added": "LCARS // Category Created",
        "notif_cat_renamed": "LCARS // Renamed",
        "notif_cat_deleted": "LCARS // Deleted",
        "notif_theme": "LCARS // Theme Changed",

        # Notification subtitles / messages
        "msg_paste": "Buffer ready — paste with ⌘V",
        "msg_committed": "record committed",
        "msg_busy": "Stand by…",
        "msg_empty_save": "No prompt to commit",
        "msg_empty_refine": "No prompt detected",
        "msg_copy_first": "Copy something first (⌘C)",

        # Dialog titles
        "dlg_url": "LCARS // Subspace Endpoint",
        "dlg_token": "LCARS // Access Token",
        "dlg_url_msg": "Enter your Bedrock proxy base URL (e.g. https://...):",
        "dlg_token_msg": "Paste your bearer token (sealed in macOS Keychain):",
        "dlg_authz_title": "LCARS // Authorization Required",
        "dlg_authz_msg": "No access codes on file. Use 'Reset access codes…' from the menu.",
        "dlg_save_title": "LCARS // Commit to Archive?",
        "dlg_save_msg": "Add this refined prompt to your Prompt Archive?",
        "dlg_categorize_prefix": "LCARS // Categorize",
        "dlg_categorize_msg": "Edit if needed, or type a new category name:",
        "dlg_new_cat_title": "LCARS // New Category",
        "dlg_new_cat_msg": "Name the new category:",
        "dlg_manage_cat_title": "LCARS // Manage Categories",
        "dlg_no_cat_title": "LCARS // No Categories",
        "dlg_no_cat_msg": "Create one with 'New category…' first.",
        "dlg_help_title": "LCARS // Operations Briefing",
        "dlg_hotkeys_title": "LCARS // Hotkey Setup",
        "dlg_edit_clip_title": "LCARS // Edit Buffer",
        "dlg_edit_clip_msg": "Modify the buffer contents. Commit re-seals it to the clipboard.",
        "msg_clip_saved": "Buffer rewritten",

        # Button labels
        "btn_engage": "Engage",
        "btn_abort": "Abort",
        "btn_authorize": "Authorize",
        "btn_commit": "Commit",
        "btn_discard": "Discard",
        "btn_create": "Create",
        "btn_cancel": "Cancel",
        "btn_skip_save": "Skip Save",
        "btn_apply": "Apply",
        "btn_done": "Done",
        "btn_got_it": "Got it",
    },

    "nes": {
        "name": "NES",
        "glyph_idle": "★",
        "glyph_busy": "◆",
        "glyph_ok": "✚",
        "window_title": "★Super Promptio World★",
        "date_label": "STAGE DATE",

        "div_comm": "═ WORLD 1-1 ═",
        "div_archive": "═ ITEM BLOCK ═",
        "div_system": "═ START MENU ═",

        "quit": "Game Over",

        "notif_complete": "★ 1UP — Prompt grabbed!",
        "notif_archived": "★ Saved to your Item Block",
        "notif_updated": "★ Power-Up applied",
        "notif_created": "★ New Item collected",
        "notif_resync": "★ World refreshed",
        "notif_creds": "★ Warp Pipe set",
        "notif_fault": "✗ Game Over — error",
        "notif_busy": "◆ Loading…",
        "notif_empty": "? Nothing in your pocket",
        "notif_ed_open": "★ Edit Mode",
        "notif_cat_added": "★ New World unlocked",
        "notif_cat_renamed": "★ World renamed",
        "notif_cat_deleted": "★ World cleared",
        "notif_theme": "★ Power-Up: Theme",

        "msg_paste": "Press ⌘V to use it",
        "msg_committed": "saved to your inventory",
        "msg_busy": "One sec, Mario's busy…",
        "msg_empty_save": "Nothing to grab",
        "msg_empty_refine": "Need a prompt first",
        "msg_copy_first": "Copy text first (⌘C)",

        "dlg_url": "★ Warp Pipe URL",
        "dlg_token": "★ Star Token",
        "dlg_url_msg": "Enter your Bedrock proxy base URL:",
        "dlg_token_msg": "Paste your bearer token (kept safe in Keychain):",
        "dlg_authz_title": "? Need a Token",
        "dlg_authz_msg": "No token set. Use 'Reset access codes…' from the menu.",
        "dlg_save_title": "★ Save this power-up?",
        "dlg_save_msg": "Add this refined prompt to your inventory?",
        "dlg_categorize_prefix": "★ Pick a World",
        "dlg_categorize_msg": "Pick an existing world or name a new one:",
        "dlg_new_cat_title": "★ New World",
        "dlg_new_cat_msg": "Name the new world:",
        "dlg_manage_cat_title": "★ Manage Worlds",
        "dlg_no_cat_title": "? No Worlds Yet",
        "dlg_no_cat_msg": "Create one with 'New category…' first.",
        "dlg_help_title": "★ Player's Guide",
        "dlg_hotkeys_title": "★ Hotkey Setup",
        "dlg_edit_clip_title": "★ Edit Your Stash",
        "dlg_edit_clip_msg": "Tweak the text below. Hit Grab it to copy back to clipboard.",
        "msg_clip_saved": "Stash updated!",

        "btn_engage": "Go!",
        "btn_abort": "Back",
        "btn_authorize": "Save",
        "btn_commit": "Grab it",
        "btn_discard": "Toss",
        "btn_create": "Make",
        "btn_cancel": "Back",
        "btn_skip_save": "Skip",
        "btn_apply": "Go!",
        "btn_done": "Done",
        "btn_got_it": "OK",
    },

    "bbs": {
        "name": "BBS",
        "glyph_idle": "▓",
        "glyph_busy": "▒",
        "glyph_ok": "█",
        "window_title": "Prompt Lair BBS",
        "date_label": "SYS DATE:",

        "div_comm": "══ MAIN MENU ══",
        "div_archive": "══ FILE AREA ══",
        "div_system": "══ SYSOP ══",

        "quit": "[Q] Logoff",

        "notif_complete": "[SYS] :: XFER COMPLETE",
        "notif_archived": "[SYS] :: FILE UPLOADED",
        "notif_updated": "[SYS] :: FILE UPDATED",
        "notif_created": "[SYS] :: FILE CREATED",
        "notif_resync": "[SYS] :: AREAS RESCANNED",
        "notif_creds": "[SYS] :: NODE AUTH OK",
        "notif_fault": "[ERR] :: TRANSMISSION FAILED",
        "notif_busy": "[BUSY] :: MODEM CONNECTED",
        "notif_empty": "[NUL] :: NO BUFFER DATA",
        "notif_ed_open": "[SYS] :: EDITING FILE",
        "notif_cat_added": "[SYS] :: NEW AREA",
        "notif_cat_renamed": "[SYS] :: AREA RENAMED",
        "notif_cat_deleted": "[SYS] :: AREA DELETED",
        "notif_theme": "[SYS] :: ANSI MODE SET",

        "msg_paste": "Press ⌘V to dump buffer",
        "msg_committed": "uploaded to file area",
        "msg_busy": "Hold the line…",
        "msg_empty_save": "Buffer empty — nothing to upload",
        "msg_empty_refine": "Buffer empty — copy text first",
        "msg_copy_first": "Hit ⌘C first",

        "dlg_url": "[CFG] :: Subspace Node",
        "dlg_token": "[CFG] :: Access Code",
        "dlg_url_msg": "Enter Bedrock proxy URL:",
        "dlg_token_msg": "Enter bearer token (stored in Keychain):",
        "dlg_authz_title": "[ERR] :: NO AUTH",
        "dlg_authz_msg": "No access code set. Use 'Reset access codes…' from menu.",
        "dlg_save_title": "[?] Upload to file area?",
        "dlg_save_msg": "Add this refined prompt to your file area?",
        "dlg_categorize_prefix": "[CAT] Select Area",
        "dlg_categorize_msg": "Pick existing area or type new name:",
        "dlg_new_cat_title": "[NEW] New Area",
        "dlg_new_cat_msg": "Name the new area:",
        "dlg_manage_cat_title": "[CFG] Manage Areas",
        "dlg_no_cat_title": "[NUL] No Areas",
        "dlg_no_cat_msg": "Create one with 'New category…' first.",
        "dlg_help_title": "[HELP] Operator Guide",
        "dlg_hotkeys_title": "[HOTKEY] Setup",
        "dlg_edit_clip_title": "[EDIT] Buffer Contents",
        "dlg_edit_clip_msg": "Edit buffer below. Upload writes it back to clipboard.",
        "msg_clip_saved": "Buffer rewritten",

        "btn_engage": "[Y] OK",
        "btn_abort": "[N] No",
        "btn_authorize": "[Y] Save",
        "btn_commit": "[Y] Upload",
        "btn_discard": "[N] Drop",
        "btn_create": "[Y] Add",
        "btn_cancel": "[N] Cancel",
        "btn_skip_save": "[N] Skip",
        "btn_apply": "[Y] Apply",
        "btn_done": "[Q] Done",
        "btn_got_it": "[Y] OK",
    },

    "dark": {
        "name": "Dark",
        "glyph_idle": "●",
        "glyph_busy": "◐",
        "glyph_ok": "✓",
        "window_title": "Barprompter v42",
        "date_label": "",

        "div_comm": "── Actions ──",
        "div_archive": "── Library ──",
        "div_system": "── System ──",

        "quit": "Quit BarPrompter",

        "notif_complete": "BarPrompter — Copied",
        "notif_archived": "BarPrompter — Saved",
        "notif_updated": "BarPrompter — Updated",
        "notif_created": "BarPrompter — Created",
        "notif_resync": "BarPrompter — Reloaded",
        "notif_creds": "BarPrompter — Credentials saved",
        "notif_fault": "BarPrompter — Error",
        "notif_busy": "BarPrompter — Busy",
        "notif_empty": "BarPrompter — Empty clipboard",
        "notif_ed_open": "BarPrompter — Editor opened",
        "notif_cat_added": "BarPrompter — Category added",
        "notif_cat_renamed": "BarPrompter — Category renamed",
        "notif_cat_deleted": "BarPrompter — Category deleted",
        "notif_theme": "BarPrompter — Theme changed",

        "msg_paste": "Paste with ⌘V",
        "msg_committed": "saved to library",
        "msg_busy": "Working…",
        "msg_empty_save": "Nothing to save",
        "msg_empty_refine": "Nothing to refine",
        "msg_copy_first": "Copy a prompt first (⌘C)",

        "dlg_url": "Bedrock Proxy URL",
        "dlg_token": "Bearer Token",
        "dlg_url_msg": "Enter your Bedrock proxy base URL:",
        "dlg_token_msg": "Paste your bearer token (stored in Keychain):",
        "dlg_authz_title": "Authorization Required",
        "dlg_authz_msg": "No credentials saved. Use 'Reset access codes…' from the menu.",
        "dlg_save_title": "Save to Library?",
        "dlg_save_msg": "Add this refined prompt to your library?",
        "dlg_categorize_prefix": "Categorize",
        "dlg_categorize_msg": "Pick an existing category or type a new one:",
        "dlg_new_cat_title": "New Category",
        "dlg_new_cat_msg": "Name the new category:",
        "dlg_manage_cat_title": "Manage Categories",
        "dlg_no_cat_title": "No Categories",
        "dlg_no_cat_msg": "Create one with 'New category…' first.",
        "dlg_help_title": "How to use",
        "dlg_hotkeys_title": "Hotkey Setup",
        "dlg_edit_clip_title": "Edit Clipboard",
        "dlg_edit_clip_msg": "Edit the text below. Saving copies it back to your clipboard.",
        "msg_clip_saved": "Clipboard updated",

        "btn_engage": "OK",
        "btn_abort": "Cancel",
        "btn_authorize": "Save",
        "btn_commit": "Save",
        "btn_discard": "Discard",
        "btn_create": "Create",
        "btn_cancel": "Cancel",
        "btn_skip_save": "Skip",
        "btn_apply": "Apply",
        "btn_done": "Done",
        "btn_got_it": "OK",
    },

    "light": {
        "name": "Light",
        "glyph_idle": "○",
        "glyph_busy": "◑",
        "glyph_ok": "✓",
        "window_title": "Barprompter v42",
        "date_label": "",

        "div_comm": "── Actions ──",
        "div_archive": "── Library ──",
        "div_system": "── System ──",

        "quit": "Quit BarPrompter",

        # Same as dark — light/dark differ only in CSS
        "notif_complete": "BarPrompter — Copied",
        "notif_archived": "BarPrompter — Saved",
        "notif_updated": "BarPrompter — Updated",
        "notif_created": "BarPrompter — Created",
        "notif_resync": "BarPrompter — Reloaded",
        "notif_creds": "BarPrompter — Credentials saved",
        "notif_fault": "BarPrompter — Error",
        "notif_busy": "BarPrompter — Busy",
        "notif_empty": "BarPrompter — Empty clipboard",
        "notif_ed_open": "BarPrompter — Editor opened",
        "notif_cat_added": "BarPrompter — Category added",
        "notif_cat_renamed": "BarPrompter — Category renamed",
        "notif_cat_deleted": "BarPrompter — Category deleted",
        "notif_theme": "BarPrompter — Theme changed",

        "msg_paste": "Paste with ⌘V",
        "msg_committed": "saved to library",
        "msg_busy": "Working…",
        "msg_empty_save": "Nothing to save",
        "msg_empty_refine": "Nothing to refine",
        "msg_copy_first": "Copy a prompt first (⌘C)",

        "dlg_url": "Bedrock Proxy URL",
        "dlg_token": "Bearer Token",
        "dlg_url_msg": "Enter your Bedrock proxy base URL:",
        "dlg_token_msg": "Paste your bearer token (stored in Keychain):",
        "dlg_authz_title": "Authorization Required",
        "dlg_authz_msg": "No credentials saved. Use 'Reset access codes…' from the menu.",
        "dlg_save_title": "Save to Library?",
        "dlg_save_msg": "Add this refined prompt to your library?",
        "dlg_categorize_prefix": "Categorize",
        "dlg_categorize_msg": "Pick an existing category or type a new one:",
        "dlg_new_cat_title": "New Category",
        "dlg_new_cat_msg": "Name the new category:",
        "dlg_manage_cat_title": "Manage Categories",
        "dlg_no_cat_title": "No Categories",
        "dlg_no_cat_msg": "Create one with 'New category…' first.",
        "dlg_help_title": "How to use",
        "dlg_hotkeys_title": "Hotkey Setup",
        "dlg_edit_clip_title": "Edit Clipboard",
        "dlg_edit_clip_msg": "Edit the text below. Saving copies it back to your clipboard.",
        "msg_clip_saved": "Clipboard updated",

        "btn_engage": "OK",
        "btn_abort": "Cancel",
        "btn_authorize": "Save",
        "btn_commit": "Save",
        "btn_discard": "Discard",
        "btn_create": "Create",
        "btn_cancel": "Cancel",
        "btn_skip_save": "Skip",
        "btn_apply": "Apply",
        "btn_done": "Done",
        "btn_got_it": "OK",
    },

    "macse": {
        "name": "MacSE",
        "glyph_idle": "❖",
        "glyph_busy": "▥",
        "glyph_ok": "✓",
        "window_title": "The Macintosh™ Prompter",
        "date_label": "Modified",

        # Section dividers (menu bar) — classic Mac menu separators
        "div_comm": "— File —",
        "div_archive": "— Archive —",
        "div_system": "— Special —",

        "quit": "Shut Down",

        "notif_complete": "BarPrompter",
        "notif_archived": "Filed Away",
        "notif_updated": "Item Updated",
        "notif_created": "New Item",
        "notif_resync": "Disk Rescanned",
        "notif_creds": "Chooser Updated",
        "notif_fault": "Sorry, a System Error Occurred",
        "notif_busy": "Please Wait…",
        "notif_empty": "Clipboard Empty",
        "notif_ed_open": "Editing Item",
        "notif_cat_added": "New Folder",
        "notif_cat_renamed": "Folder Renamed",
        "notif_cat_deleted": "Folder Discarded",
        "notif_theme": "Control Panel",

        "msg_paste": "Ready — paste with ⌘V",
        "msg_committed": "filed in your archive",
        "msg_busy": "The application is busy…",
        "msg_empty_save": "Nothing to file",
        "msg_empty_refine": "Nothing on the Clipboard",
        "msg_copy_first": "Copy something first (⌘C)",

        "dlg_url": "Chooser — Server Address",
        "dlg_token": "Chooser — Password",
        "dlg_url_msg": "Enter your Bedrock proxy base URL (e.g. https://…):",
        "dlg_token_msg": "Enter your bearer token (kept in the Keychain):",
        "dlg_authz_title": "No Password on File",
        "dlg_authz_msg": "Use “Reset access codes…” from the menu to sign in.",
        "dlg_save_title": "Save to Archive?",
        "dlg_save_msg": "Add this refined prompt to your Prompt Archive?",
        "dlg_categorize_prefix": "Filing",
        "dlg_categorize_msg": "Pick a folder, or type a new folder name:",
        "dlg_new_cat_title": "New Folder",
        "dlg_new_cat_msg": "Name the new folder:",
        "dlg_manage_cat_title": "Folders",
        "dlg_no_cat_title": "No Folders",
        "dlg_no_cat_msg": "Create one with “New category…” first.",
        "dlg_help_title": "About BarPrompter",
        "dlg_hotkeys_title": "Keyboard Shortcuts",
        "dlg_edit_clip_title": "Clipboard",
        "dlg_edit_clip_msg": "Edit the contents below. Saving copies it back to the Clipboard.",
        "msg_clip_saved": "Clipboard updated",

        "btn_engage": "OK",
        "btn_abort": "Cancel",
        "btn_authorize": "Save",
        "btn_commit": "Save",
        "btn_discard": "Don’t Save",
        "btn_create": "New",
        "btn_cancel": "Cancel",
        "btn_skip_save": "Don’t Save",
        "btn_apply": "OK",
        "btn_done": "OK",
        "btn_got_it": "OK",
    },

    "tandy": {
        "name": "TANDY",
        # CP437 box / arrow glyphs, in keeping with the EGA text-mode look
        "glyph_idle": "▒",
        "glyph_busy": "▓",
        "glyph_ok": "█",
        "window_title": "Personal DeskMate",
        "date_label": "DATE",

        # Section dividers (menu bar) — DeskMate F-key menu labels
        "div_comm": "── File F2 ──",
        "div_archive": "── Directory F3 ──",
        "div_system": "── Desktop F7 ──",

        "quit": "Exit  Esc",

        "notif_complete": "DeskMate — Copy Complete",
        "notif_archived": "DeskMate — File Saved",
        "notif_updated": "DeskMate — File Updated",
        "notif_created": "DeskMate — File Created",
        "notif_resync": "DeskMate — Directory Rescanned",
        "notif_creds": "DeskMate — Setup Saved",
        "notif_fault": "DeskMate — Disk Error",
        "notif_busy": "DeskMate — Working…",
        "notif_empty": "DeskMate — Buffer Empty",
        "notif_ed_open": "DeskMate — Editing File",
        "notif_cat_added": "DeskMate — Directory Created",
        "notif_cat_renamed": "DeskMate — Renamed",
        "notif_cat_deleted": "DeskMate — Deleted",
        "notif_theme": "DeskMate — View Changed",

        "msg_paste": "Ready — paste with ⌘V",
        "msg_committed": "saved to directory",
        "msg_busy": "Update screen Ctrl+U…",
        "msg_empty_save": "Nothing to save",
        "msg_empty_refine": "No text in buffer",
        "msg_copy_first": "Copy something first (⌘C)",

        "dlg_url": "Setup — Server Address",
        "dlg_token": "Setup — Password",
        "dlg_url_msg": "Enter your Bedrock proxy base URL (e.g. https://…):",
        "dlg_token_msg": "Enter your bearer token (kept in the Keychain):",
        "dlg_authz_title": "No Password on File",
        "dlg_authz_msg": "Use “Reset access codes…” from the menu to sign in.",
        "dlg_save_title": "Save to Directory?",
        "dlg_save_msg": "Add this refined prompt to your directory?",
        "dlg_categorize_prefix": "Copy to",
        "dlg_categorize_msg": "Pick a directory, or type a new directory name:",
        "dlg_new_cat_title": "New Directory",
        "dlg_new_cat_msg": "Name the new directory:",
        "dlg_manage_cat_title": "Directory",
        "dlg_no_cat_title": "No Directories",
        "dlg_no_cat_msg": "Create one with “New category…” first.",
        "dlg_help_title": "About DeskMate",
        "dlg_hotkeys_title": "Keyboard Shortcuts",
        "dlg_edit_clip_title": "Text Editor — Buffer",
        "dlg_edit_clip_msg": "Edit the contents below. Saving copies it back to the clipboard.",
        "msg_clip_saved": "Buffer updated",

        "btn_engage": "OK",
        "btn_abort": "Cancel",
        "btn_authorize": "Save",
        "btn_commit": "Save",
        "btn_discard": "Don’t Save",
        "btn_create": "Create",
        "btn_cancel": "Cancel",
        "btn_skip_save": "Don’t Save",
        "btn_apply": "OK",
        "btn_done": "OK",
        "btn_got_it": "OK",
    },
}


THEME_ORDER = ["macse", "tandy", "lcars", "nes", "bbs", "dark", "light"]
DEFAULT_THEME = "macse"


def t(theme_name, key, default=""):
    """Look up a string for the active theme, falling back to the default theme (DEFAULT_THEME) then default."""
    th = THEMES.get(theme_name) or THEMES[DEFAULT_THEME]
    return th.get(key) or THEMES[DEFAULT_THEME].get(key) or default


# ── HUD toast palette per theme ─────────────────────────────────────
# The floating refine HUD (hud.py) is a native NSPanel, so it can't read
# the WebView CSS. These are hand-picked to match each skin's signature:
# bg/fg are the panel base, accent tints the "running" state, ok the
# "complete" state, fault errors. Fonts are macOS-resolvable family names
# (the WebView's bundled webfonts aren't available to AppKit, so we fall
# back to the closest system face per skin).
HUD_PALETTES = {
    "lcars":  {"bg": "#000000", "fg": "#f5f6fa", "accent": "#ff9933", "ok": "#99ccff", "fault": "#cc6666", "font": "Helvetica Neue"},
    "nes":    {"bg": "#0058f8", "fg": "#fcfcfc", "accent": "#ffa800", "ok": "#00a800", "fault": "#e40000", "font": "Courier New"},
    "bbs":    {"bg": "#000000", "fg": "#AAAAAA", "accent": "#55FFFF", "ok": "#55FF55", "fault": "#FF5555", "font": "Menlo"},
    "dark":   {"bg": "#1a1d24", "fg": "#e6e9ef", "accent": "#7aa2ff", "ok": "#7aa2ff", "fault": "#ff6b6b", "font": "Menlo"},
    "light":  {"bg": "#ffffff", "fg": "#1a1d24", "accent": "#4a6cf7", "ok": "#1f9d55", "fault": "#d64545", "font": "Helvetica Neue"},
    "macse":  {"bg": "#ffffff", "fg": "#000000", "accent": "#000000", "ok": "#000000", "fault": "#000000", "font": "Geneva"},
    "tandy":  {"bg": "#00007B", "fg": "#BDBD00", "accent": "#BDBD00", "ok": "#BDBDBD", "fault": "#7B0000", "font": "Courier New"},
}


def hud_palette(theme_name):
    """Return the HUD color/font dict for the active theme (falls back to default)."""
    return HUD_PALETTES.get(theme_name) or HUD_PALETTES[DEFAULT_THEME]


# ── CSS overrides per theme (appended after the base stylesheet) ────

CSS_THEMES = {}

# LCARS-specific overrides. The BASE stylesheet in console_window.py is theme-agnostic
# structure (layout, colors, the default chrome — which reads as LCARS until a skin
# overrides it). Per-skin font sizes / spacings live here, scoped to body.theme-lcars
# so other themes are untouched. Mirrors the pattern used by CSS_THEMES["nes"], etc.
CSS_THEMES["lcars"] = r"""
body.theme-lcars .elbow-tl { font-size: 1.05rem; letter-spacing: 0.12em; }
body.theme-lcars .elbow-bl { font-size: 0.95rem; letter-spacing: 0.10em; }

body.theme-lcars .block { font-size: 0.95rem; letter-spacing: 0.10em; padding: 10px 14px; }
body.theme-lcars .stat { font-size: 0.95rem; letter-spacing: 0.08em; padding: 12px 14px; }
body.theme-lcars .stat-num { font-size: 2rem; }

body.theme-lcars .cat-chip { font-size: 0.95rem; letter-spacing: 0.08em; padding: 8px 14px; }
body.theme-lcars .cat-chip-count { font-size: 0.85rem; padding: 1px 8px; }
body.theme-lcars .cat-btn { font-size: 0.9rem; letter-spacing: 0.08em; padding: 9px 14px; }

body.theme-lcars .title { font-size: 2rem; letter-spacing: 0.12em; }
body.theme-lcars .subtitle { font-size: 1rem; letter-spacing: 0.14em; }

body.theme-lcars .search-row input { font-size: 1.1rem; letter-spacing: 0.06em; padding: 10px 18px; }
body.theme-lcars #theme-select { font-size: 0.95rem; padding: 6px 12px; }

body.theme-lcars .panel-head { font-size: 1.15rem; letter-spacing: 0.06em; }
body.theme-lcars .panel-idx { font-size: 0.95rem; padding: 4px 12px; }
body.theme-lcars .panel-cat { font-size: 0.9rem; padding: 4px 12px; }
body.theme-lcars .panel-stardate { font-size: 0.9rem; padding: 4px 12px; }
body.theme-lcars .panel-title { font-size: 1.25rem; letter-spacing: 0.04em; }
body.theme-lcars .panel-head .panel-actions .pill {
  font-size: 0.9rem; padding: 9px 14px; min-height: 34px; letter-spacing: 0.08em;
}
body.theme-lcars .panel-body { font-size: 1rem; line-height: 1.6; }
body.theme-lcars .pill { font-size: 0.9rem; letter-spacing: 0.06em; padding: 9px 18px; min-height: 34px; }

@keyframes lcars-seg-cycle {
  0%, 100% { background: var(--orange); }
  25%      { background: var(--lavender); }
  50%      { background: var(--blue-ice); }
  75%      { background: var(--tan); }
}
body.theme-lcars .bar-top .seg,
body.theme-lcars .bar-bottom .seg {
  animation: lcars-seg-cycle 16s ease-in-out infinite;
}
body.theme-lcars .bar-top .seg-a,
body.theme-lcars .bar-bottom .seg-a { animation-delay: 0s; }
body.theme-lcars .bar-top .seg-b,
body.theme-lcars .bar-bottom .seg-b { animation-delay: -4s; }
body.theme-lcars .bar-top .seg-c,
body.theme-lcars .bar-bottom .seg-c { animation-delay: -8s; }
body.theme-lcars .bar-top .seg-d,
body.theme-lcars .bar-bottom .seg-d { animation-delay: -12s; }
"""

CSS_THEMES["nes"] = r"""
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&family=Nunito:wght@400;600;700&display=swap');

body.theme-nes {
  --black: #0058f8;
  --orange: #e40000;
  --gold: #ffa800;
  --tan: #5c94fc;
  --peach: #e40000;
  --lavender: #00a800;
  --violet: #00a800;
  --purple: #007800;
  --blue-ice: #fcfcfc;
  --tomato: #e40000;
  --white: #fcfcfc;
  --gray: #4278d4;
  --font: "Nunito", "Segoe UI", sans-serif;
  background: #5c94fc !important;
}
body.theme-nes .frame { padding: 8px; }
body.theme-nes .top-bar, body.theme-nes .bottom-bar { display: none; }
body.theme-nes .body { margin-top: 0; }

body.theme-nes .sidebar {
  background: #0058f8;
  border: 4px solid #ffa800;
  border-radius: 0;
  padding: 8px;
  width: 200px;
}
body.theme-nes .block, body.theme-nes .stat, body.theme-nes .bottom-spacer {
  border-radius: 0;
  background: #fcfcfc;
  color: #0058f8;
  border: 2px solid #ffa800;
  text-align: center;
  font-family: "Press Start 2P", monospace;
  font-size: 1.1rem;
  padding: 8px;
  letter-spacing: 0;
}
body.theme-nes .block.b1 { background: #e40000; color: #fff; }
body.theme-nes .block.b3 { background: #ffa800; color: #000; }
body.theme-nes .block.b5 { background: #00a800; color: #fff; }
body.theme-nes .stat-num {
  font-family: "Press Start 2P", monospace;
  color: #ffa800;
  font-size: 1.4rem;
}
body.theme-nes .cat-chip {
  border-radius: 0;
  background: #fcfcfc;
  color: #0058f8;
  border: 2px solid #ffa800;
  font-family: "Press Start 2P", monospace;
  font-size: 1rem;
  padding: 6px 8px;
  text-align: left;
}
body.theme-nes .cat-chip.active { background: #ffa800; color: #000; }
body.theme-nes .cat-chip-count {
  background: #e40000; color: #fff;
  font-family: "Press Start 2P", monospace;
  font-size: 1rem;
}
body.theme-nes .cat-btn {
  border-radius: 0;
  background: #00a800; color: #fff;
  font-family: "Press Start 2P", monospace;
  font-size: 1rem;
  border: 2px solid #007800;
  padding: 8px;
  text-align: center;
}
body.theme-nes .cat-btn:hover { background: #ffa800; color: #000; }
body.theme-nes .cat-btn--alt { background: #e40000; border-color: #800000; }
body.theme-nes .cat-btn--hotkey { background: #ffa800; color: #000; border-color: #c88000; }

body.theme-nes .header-row { border-bottom: 4px solid #ffa800; }
body.theme-nes .title {
  font-family: "Press Start 2P", monospace;
  color: #fcfcfc;
  font-size: 1.2rem;
  text-shadow: 3px 3px 0 #000;
}
body.theme-nes .subtitle {
  font-family: "Press Start 2P", monospace;
  font-size: 0.6rem;
  color: #ffa800;
}

body.theme-nes .search-row input {
  border-radius: 0;
  background: #fcfcfc;
  color: #0058f8;
  border: 4px solid #ffa800;
  font-family: "Nunito", sans-serif;
  font-weight: 700;
}
body.theme-nes .search-row input::placeholder { color: #4278d4; }

body.theme-nes .panel {
  border: 4px solid #ffa800;
  border-radius: 0;
  background: #fcfcfc;
}
body.theme-nes .panel-head {
  background: #e40000;
  color: #fcfcfc;
  border-radius: 0;
  font-family: "Press Start 2P", monospace;
  font-size: 0.7rem;
  text-shadow: 2px 2px 0 #000;
}
body.theme-nes .panel-idx {
  background: #ffa800; color: #000;
  font-family: "Press Start 2P", monospace;
  font-size: 0.55rem;
}
body.theme-nes .panel-cat {
  background: #00a800; color: #fff;
  font-family: "Press Start 2P", monospace;
  font-size: 0.55rem;
}
body.theme-nes .panel-stardate {
  background: #0058f8; color: #ffa800;
  font-family: "Press Start 2P", monospace;
  font-size: 0.55rem;
}
body.theme-nes .panel-body {
  background: #fcfcfc;
  color: #1a1a2e;
  border-top: 2px solid #ffa800;
  font-family: "JetBrains Mono", monospace;
}
body.theme-nes .panel-foot {
  background: #5c94fc;
  border-top: 4px solid #ffa800;
}
body.theme-nes .pill {
  border-radius: 0;
  font-family: "Press Start 2P", monospace;
  font-size: 0.55rem;
  background: #ffa800; color: #000;
  border: 2px solid #c88000;
  padding: 6px 10px;
}
body.theme-nes .pill:hover { background: #fcfcfc; }
body.theme-nes .pill--violet { background: #e40000; color: #fff; border-color: #800000; }
body.theme-nes .pill--blue { background: #00a800; color: #fff; border-color: #007800; }
body.theme-nes .pill--alert { background: #000; color: #e40000; border-color: #e40000; }
body.theme-nes .pill--gold { background: #ffa800; color: #000; }

body.theme-nes .creator { border: 4px solid #ffa800; border-radius: 0; background: #fcfcfc; }
body.theme-nes .creator-head {
  background: #ffa800; color: #000; border-radius: 0;
  font-family: "Press Start 2P", monospace; font-size: 0.7rem;
}
body.theme-nes .creator-body label {
  font-family: "Press Start 2P", monospace; font-size: 0.55rem;
  color: #e40000;
}
body.theme-nes .creator-body input,
body.theme-nes .creator-body textarea {
  border: 3px solid #ffa800; border-radius: 0;
  background: #fcfcfc; color: #1a1a2e;
}

body.theme-nes .panel-edit { background: #5c94fc; border-top: 3px solid #ffa800; }
body.theme-nes .panel-edit label { color: #ffa800; font-family: "Press Start 2P", monospace; font-size: 0.5rem; }
body.theme-nes .panel-edit input,
body.theme-nes .panel-edit textarea { border: 3px solid #ffa800; border-radius: 0; background: #fcfcfc; color: #1a1a2e; }

body.theme-nes .modal { border: 4px solid #ffa800; border-radius: 0; background: #5c94fc; }
body.theme-nes .modal-head {
  background: #e40000; color: #fff; border-radius: 0;
  font-family: "Press Start 2P", monospace; font-size: 0.75rem;
}
body.theme-nes .modal-body { color: #fcfcfc; }
body.theme-nes .modal-body h3 { color: #ffa800; font-family: "Press Start 2P", monospace; font-size: 0.65rem; }
body.theme-nes .modal-body kbd { background: #ffa800; color: #000; font-family: "Press Start 2P", monospace; }
body.theme-nes .modal-body code,
body.theme-nes .modal-body pre {
  background: rgba(0,0,0,0.4); color: #fcfcfc;
  border-left: 3px solid #ffa800;
}
body.theme-nes .copy-mini { border-radius: 0; font-family: "Press Start 2P", monospace; font-size: 0.5rem; }
"""

CSS_THEMES["bbs"] = r"""
@import url('https://fonts.googleapis.com/css2?family=VT323&display=swap');

body.theme-bbs {
  --font: 'VT323', 'Courier New', monospace;
  background: #000 !important;
  color: #AAAAAA !important;
}
body.theme-bbs * { font-family: 'VT323', monospace !important; letter-spacing: 0; }
body.theme-bbs { -webkit-font-smoothing: none; }

body.theme-bbs .frame { padding: 12px; }
body.theme-bbs .top-bar, body.theme-bbs .bottom-bar { display: none; }
body.theme-bbs .body { margin-top: 0; }

body.theme-bbs .sidebar {
  background: #000;
  border: 1px solid #5555FF;
  border-radius: 0;
  padding: 8px;
  width: 220px;
}
body.theme-bbs .block, body.theme-bbs .stat, body.theme-bbs .bottom-spacer {
  border-radius: 0;
  background: transparent;
  color: #FFFF55;
  border: 1px solid #5555FF;
  text-align: left;
  padding: 4px 8px;
  font-size: 1rem;
}
body.theme-bbs .block::before { content: "[ "; color: #55FFFF; }
body.theme-bbs .block::after { content: " ]"; color: #55FFFF; }
body.theme-bbs .stat { color: #55FFFF; }
body.theme-bbs .stat-num { color: #FFFF55; font-size: 2rem; }
body.theme-bbs .cat-chip {
  border-radius: 0; background: transparent; color: #55FFFF;
  border: 1px solid #5555FF; font-size: 1rem;
  text-align: left; padding: 2px 8px;
  text-transform: none; letter-spacing: 0;
  font-weight: normal;
}
body.theme-bbs .cat-chip:hover { color: #FFFF55; border-color: #FFFF55; }
body.theme-bbs .cat-chip.active { color: #000; background: #FFFF55; }
body.theme-bbs .cat-chip-count { background: #5555FF; color: #fff; border-radius: 0; font-size: 0.85rem; }
body.theme-bbs .cat-btn { border-radius: 0; background: transparent; border: 1px solid #55FF55; color: #55FF55; font-size: 1rem; text-transform: none; }
body.theme-bbs .cat-btn:hover { background: #55FF55; color: #000; }
body.theme-bbs .cat-btn--alt { border-color: #FF55FF; color: #FF55FF; }
body.theme-bbs .cat-btn--alt:hover { background: #FF55FF; color: #000; }
body.theme-bbs .cat-btn--hotkey { border-color: #55FFFF; color: #55FFFF; }
body.theme-bbs .cat-btn--hotkey:hover { background: #55FFFF; color: #000; }

body.theme-bbs .header-row { border-bottom: 1px solid #5555FF; }
body.theme-bbs .title { color: #FFFF55; font-size: 1.8rem; text-transform: none; letter-spacing: 0; }
body.theme-bbs .title::before { content: "▓▒░ "; color: #55FFFF; }
body.theme-bbs .title::after { content: " ░▒▓"; color: #55FFFF; }
body.theme-bbs .subtitle { color: #55FFFF; font-size: 1.1rem; }

body.theme-bbs .search-row input {
  border-radius: 0; background: #000; color: #55FF55;
  border: 1px solid #5555FF; font-size: 1.1rem; letter-spacing: 0;
}
body.theme-bbs .search-row input::placeholder { color: #5555FF; }

body.theme-bbs .panel {
  border: 1px solid #5555FF; border-radius: 0;
  background: #000;
}
body.theme-bbs .panel-head {
  background: transparent; color: #FFFF55;
  border-radius: 0; border-bottom: 1px solid #5555FF;
  text-transform: none; letter-spacing: 0;
  font-size: 1.15rem;
}
body.theme-bbs .panel-idx { background: #5555FF; color: #fff; border-radius: 0; font-size: 1rem; }
body.theme-bbs .panel-cat { background: transparent; color: #55FF55; border: 1px solid #55FF55; border-radius: 0; font-size: 0.9rem; }
body.theme-bbs .panel-stardate { background: transparent; color: #FF55FF; border: 1px solid #FF55FF; border-radius: 0; font-size: 0.9rem; }
body.theme-bbs .panel-body {
  background: #000; color: #AAAAAA;
  border-top: 1px solid #5555FF; font-family: 'VT323', monospace;
  font-size: 1.05rem;
}
body.theme-bbs .panel-foot { background: #000; border-top: 1px solid #5555FF; }
body.theme-bbs .pill {
  border-radius: 0; font-size: 1rem; padding: 2px 12px;
  background: transparent; color: #FFFF55;
  border: 1px solid #FFFF55; text-transform: none; letter-spacing: 0;
}
body.theme-bbs .panel-head .panel-actions .pill { border-radius: 0; }
body.theme-bbs .pill:hover { background: #FFFF55; color: #000; transform: none; }
body.theme-bbs .pill--violet { color: #FF55FF; border-color: #FF55FF; }
body.theme-bbs .pill--violet:hover { background: #FF55FF; color: #000; }
body.theme-bbs .pill--blue { color: #55FFFF; border-color: #55FFFF; }
body.theme-bbs .pill--blue:hover { background: #55FFFF; color: #000; }
body.theme-bbs .pill--alert { color: #FF5555; border-color: #FF5555; }
body.theme-bbs .pill--alert:hover { background: #FF5555; color: #000; }
body.theme-bbs .pill--gold { color: #FFFF55; border-color: #FFFF55; }

body.theme-bbs .creator { border: 1px solid #FFFF55; border-radius: 0; background: #000; }
body.theme-bbs .creator-head { background: transparent; color: #FFFF55; border-bottom: 1px solid #FFFF55; border-radius: 0; }
body.theme-bbs .creator-body label { color: #55FF55; }
body.theme-bbs .creator-body input,
body.theme-bbs .creator-body textarea { border: 1px solid #5555FF; border-radius: 0; background: #000; color: #55FF55; }

body.theme-bbs .panel-edit { background: #000; border-top: 1px solid #FFFF55; }
body.theme-bbs .panel-edit label { color: #FFFF55; }
body.theme-bbs .panel-edit input,
body.theme-bbs .panel-edit textarea { border: 1px solid #5555FF; border-radius: 0; background: #000; color: #55FF55; }

body.theme-bbs .modal { background: #000; border: 1px solid #5555FF; border-radius: 0; }
body.theme-bbs .modal-head { background: #5555FF; color: #fff; border-radius: 0; }
body.theme-bbs .modal-body { color: #AAAAAA; }
body.theme-bbs .modal-body h3 { color: #FFFF55; border-left: 2px solid #55FFFF; }
body.theme-bbs .modal-body kbd { background: #FFFF55; color: #000; border-radius: 0; }
body.theme-bbs .modal-body code,
body.theme-bbs .modal-body pre { background: transparent; color: #55FFFF; border-left: 2px solid #5555FF; }

/* CRT scanlines */
body.theme-bbs::before {
  content: "";
  position: fixed; inset: 0;
  background: repeating-linear-gradient(0deg,
    rgba(0,0,0,0) 0px, rgba(0,0,0,0) 2px,
    rgba(0,0,0,0.15) 2px, rgba(0,0,0,0.15) 3px);
  pointer-events: none;
  z-index: 9999;
}
"""

CSS_THEMES["dark"] = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

body.theme-dark {
  --font: "Inter", system-ui, sans-serif;
  background: #0f1115 !important;
  color: #e6e9ef !important;
}
body.theme-dark * { letter-spacing: 0; }
body.theme-dark .frame { padding: 12px; }
body.theme-dark .top-bar, body.theme-dark .bottom-bar { display: none; }
body.theme-dark .body { margin-top: 0; gap: 12px; }

body.theme-dark .sidebar {
  width: 200px; padding: 12px;
  background: #1a1d24; border-radius: 8px;
}
body.theme-dark .block, body.theme-dark .stat, body.theme-dark .bottom-spacer {
  border-radius: 6px; background: #232730; color: #aab1bd;
  text-align: left; font-size: 0.78rem; font-weight: 500;
  padding: 8px 10px; letter-spacing: 0; min-height: auto;
}
body.theme-dark .stat-num { color: #7aa2ff; font-size: 1.6rem; font-weight: 700; }
body.theme-dark .cat-chip {
  border-radius: 6px; background: #232730; color: #e6e9ef;
  font-size: 0.8rem; padding: 7px 10px; text-align: left;
  text-transform: none; letter-spacing: 0; font-weight: 500;
}
body.theme-dark .cat-chip:hover { background: #2d323d; }
body.theme-dark .cat-chip.active { background: #7aa2ff; color: #0f1115; }
body.theme-dark .cat-chip-count { background: rgba(0,0,0,0.4); color: #aab1bd; font-weight: 600; }
body.theme-dark .cat-chip.active .cat-chip-count { background: rgba(0,0,0,0.3); color: #fff; }
body.theme-dark .cat-btn {
  border-radius: 6px; background: #2d323d; color: #e6e9ef;
  font-size: 0.78rem; text-transform: none; letter-spacing: 0;
}
body.theme-dark .cat-btn:hover { background: #3a4150; }
body.theme-dark .cat-btn--alt { background: #2d323d; }
body.theme-dark .cat-btn--hotkey { background: #2d323d; }

body.theme-dark .header-row { border-bottom: 1px solid #2d323d; padding-bottom: 12px; }
body.theme-dark .title { color: #e6e9ef; font-size: 1.4rem; text-transform: none; letter-spacing: 0; font-weight: 700; }
body.theme-dark .subtitle { color: #7a8290; font-size: 0.85rem; }

body.theme-dark .search-row input {
  border-radius: 6px; background: #1a1d24; color: #e6e9ef;
  border: 1px solid #2d323d; font-weight: 500;
}
body.theme-dark .search-row input:focus { border-color: #7aa2ff; }
body.theme-dark .search-row input::placeholder { color: #6c7280; text-transform: none; }

body.theme-dark .panel { border: 1px solid #2d323d; border-radius: 8px; background: #1a1d24; }
body.theme-dark .panel-head {
  background: #232730; color: #e6e9ef;
  border-radius: 8px 8px 0 0; text-transform: none; letter-spacing: 0;
  font-weight: 600;
}
body.theme-dark .panel-idx { background: #0f1115; color: #7aa2ff; font-weight: 700; }
body.theme-dark .panel-cat { background: #2d323d; color: #b5c2ff; }
body.theme-dark .panel-stardate { background: #2d323d; color: #9aa3b2; }
body.theme-dark .panel-body { background: #1a1d24; color: #d4d8df; border-top: 1px solid #2d323d; font-family: "JetBrains Mono", monospace; }
body.theme-dark .panel-foot { background: #1a1d24; border-top: 1px solid #2d323d; }
body.theme-dark .pill {
  border-radius: 6px; background: #2d323d; color: #e6e9ef;
  text-transform: none; font-weight: 500; letter-spacing: 0;
}
body.theme-dark .pill:hover { background: #3a4150; transform: none; }
body.theme-dark .pill--violet { background: #6c5ce7; color: #fff; }
body.theme-dark .pill--blue { background: #2d3a5e; color: #b5c2ff; }
body.theme-dark .pill--alert { background: #5e2d2d; color: #ffb5b5; }
body.theme-dark .pill--gold { background: #5e4a2d; color: #ffd9a8; }

body.theme-dark .creator { border: 1px solid #7aa2ff; border-radius: 8px; background: #1a1d24; }
body.theme-dark .creator-head { background: #2d3a5e; color: #b5c2ff; border-radius: 8px 8px 0 0; text-transform: none; letter-spacing: 0; }
body.theme-dark .creator-body label { color: #7aa2ff; text-transform: none; letter-spacing: 0; font-weight: 600; }
body.theme-dark .creator-body input,
body.theme-dark .creator-body textarea { border: 1px solid #2d323d; border-radius: 6px; background: #0f1115; color: #e6e9ef; }
body.theme-dark .creator-body input:focus,
body.theme-dark .creator-body textarea:focus { border-color: #7aa2ff; }

body.theme-dark .panel-edit { background: #1a1d24; border-top: 1px solid #2d3a5e; }
body.theme-dark .panel-edit label { color: #7aa2ff; }
body.theme-dark .panel-edit input,
body.theme-dark .panel-edit textarea { border: 1px solid #2d323d; border-radius: 6px; background: #0f1115; color: #e6e9ef; }

body.theme-dark .modal { background: #1a1d24; border: 1px solid #2d323d; border-radius: 10px; }
body.theme-dark .modal-head { background: #232730; color: #e6e9ef; border-radius: 10px 10px 0 0; text-transform: none; letter-spacing: 0; }
body.theme-dark .modal-body { color: #d4d8df; }
body.theme-dark .modal-body h3 { color: #7aa2ff; border-left: 3px solid #7aa2ff; text-transform: none; }
body.theme-dark .modal-body kbd { background: #2d3a5e; color: #b5c2ff; }
body.theme-dark .modal-body code,
body.theme-dark .modal-body pre { background: #0f1115; color: #b5c2ff; border-left: 3px solid #7aa2ff; }
"""

CSS_THEMES["light"] = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

body.theme-light {
  --font: "Inter", system-ui, sans-serif;
  background: #f7f8fa !important;
  color: #1a1d24 !important;
}
body.theme-light * { letter-spacing: 0; }
body.theme-light .frame { padding: 12px; }
body.theme-light .top-bar, body.theme-light .bottom-bar { display: none; }
body.theme-light .body { margin-top: 0; gap: 12px; }

body.theme-light .sidebar { width: 200px; padding: 12px; background: #fff; border-radius: 8px; border: 1px solid #e3e6ec; }
body.theme-light .block, body.theme-light .stat, body.theme-light .bottom-spacer {
  border-radius: 6px; background: #f0f2f6; color: #5b6271;
  text-align: left; font-size: 0.78rem; font-weight: 500;
  padding: 8px 10px; letter-spacing: 0; min-height: auto;
}
body.theme-light .stat-num { color: #4a6cf7; font-size: 1.6rem; font-weight: 700; }
body.theme-light .cat-chip {
  border-radius: 6px; background: #f0f2f6; color: #1a1d24;
  font-size: 0.8rem; padding: 7px 10px; text-align: left;
  text-transform: none; letter-spacing: 0; font-weight: 500;
}
body.theme-light .cat-chip:hover { background: #e3e6ec; }
body.theme-light .cat-chip.active { background: #4a6cf7; color: #fff; }
body.theme-light .cat-chip-count { background: rgba(0,0,0,0.08); color: #5b6271; font-weight: 600; }
body.theme-light .cat-chip.active .cat-chip-count { background: rgba(255,255,255,0.25); color: #fff; }
body.theme-light .cat-btn {
  border-radius: 6px; background: #e3e6ec; color: #1a1d24;
  font-size: 0.78rem; text-transform: none; letter-spacing: 0;
}
body.theme-light .cat-btn:hover { background: #d4d8e0; }

body.theme-light .header-row { border-bottom: 1px solid #e3e6ec; padding-bottom: 12px; }
body.theme-light .title { color: #1a1d24; font-size: 1.4rem; text-transform: none; letter-spacing: 0; font-weight: 700; }
body.theme-light .subtitle { color: #5b6271; font-size: 0.85rem; }

body.theme-light .search-row input {
  border-radius: 6px; background: #fff; color: #1a1d24;
  border: 1px solid #e3e6ec; font-weight: 500;
}
body.theme-light .search-row input:focus { border-color: #4a6cf7; }
body.theme-light .search-row input::placeholder { color: #9aa3b2; text-transform: none; }

body.theme-light .panel { border: 1px solid #e3e6ec; border-radius: 8px; background: #fff; }
body.theme-light .panel-head {
  background: #f0f2f6; color: #1a1d24;
  border-radius: 8px 8px 0 0; text-transform: none; letter-spacing: 0;
  font-weight: 600;
}
body.theme-light .panel-idx { background: #1a1d24; color: #fff; font-weight: 700; }
body.theme-light .panel-cat { background: #e0e7ff; color: #2d3a8e; }
body.theme-light .panel-stardate { background: #f0f2f6; color: #5b6271; }
body.theme-light .panel-body { background: #fbfbfd; color: #1a1d24; border-top: 1px solid #e3e6ec; font-family: "JetBrains Mono", monospace; }
body.theme-light .panel-foot { background: #fbfbfd; border-top: 1px solid #e3e6ec; }
body.theme-light .pill {
  border-radius: 6px; background: #e3e6ec; color: #1a1d24;
  text-transform: none; font-weight: 500; letter-spacing: 0;
}
body.theme-light .pill:hover { background: #d4d8e0; transform: none; }
body.theme-light .pill--violet { background: #6c5ce7; color: #fff; }
body.theme-light .pill--blue { background: #4a6cf7; color: #fff; }
body.theme-light .pill--alert { background: #fee2e2; color: #b91c1c; }
body.theme-light .pill--gold { background: #fef3c7; color: #92400e; }

body.theme-light .creator { border: 1px solid #4a6cf7; border-radius: 8px; background: #fff; }
body.theme-light .creator-head { background: #e0e7ff; color: #2d3a8e; border-radius: 8px 8px 0 0; text-transform: none; letter-spacing: 0; }
body.theme-light .creator-body label { color: #4a6cf7; text-transform: none; letter-spacing: 0; font-weight: 600; }
body.theme-light .creator-body input,
body.theme-light .creator-body textarea { border: 1px solid #e3e6ec; border-radius: 6px; background: #fff; color: #1a1d24; }
body.theme-light .creator-body input:focus,
body.theme-light .creator-body textarea:focus { border-color: #4a6cf7; }

body.theme-light .panel-edit { background: #fbfbfd; border-top: 1px solid #4a6cf7; }
body.theme-light .panel-edit label { color: #4a6cf7; }
body.theme-light .panel-edit input,
body.theme-light .panel-edit textarea { border: 1px solid #e3e6ec; border-radius: 6px; background: #fff; color: #1a1d24; }

body.theme-light .modal { background: #fff; border: 1px solid #e3e6ec; border-radius: 10px; }
body.theme-light .modal-head { background: #f0f2f6; color: #1a1d24; border-radius: 10px 10px 0 0; text-transform: none; letter-spacing: 0; }
body.theme-light .modal-body { color: #1a1d24; }
body.theme-light .modal-body h3 { color: #4a6cf7; border-left: 3px solid #4a6cf7; text-transform: none; }
body.theme-light .modal-body kbd { background: #e0e7ff; color: #2d3a8e; }
body.theme-light .modal-body code,
body.theme-light .modal-body pre { background: #f0f2f6; color: #2d3a8e; border-left: 3px solid #4a6cf7; }
"""

# MacSE — System 6/7 Finder. 1-bit black & white: the only colors are #000 and
# #fff. Desktop is the classic 50%-gray dither; every surface is a little Mac
# window — striped title bar, white title tile, square close box, hard 1px black
# borders, square corners. Chicago for chrome/buttons (web font), Geneva for
# labels, Monaco for prompt bodies (both ship with macOS). Selection inverts to
# black-on-white, exactly like the Finder; the primary button in each footer
# wears the classic default-button ring.
CSS_THEMES["macse"] = r"""
@import url('https://fonts.cdnfonts.com/css/chicago');

body.theme-macse {
  --ink: #000;
  --paper: #fff;
  --chicago: 'Chicago', 'ChicagoFLF', 'Geneva', 'Helvetica Neue', sans-serif;
  --geneva: 'Geneva', 'Helvetica Neue', 'Lucida Grande', sans-serif;
  --mono: 'Monaco', 'JetBrains Mono', 'Menlo', monospace;
  --font: var(--chicago);
  color: var(--ink) !important;
  -webkit-font-smoothing: none;
  /* 50% gray desktop dither — a 2px black/white checkerboard reads as gray */
  background-color: #fff !important;
  background-image:
    linear-gradient(45deg, #000 25%, transparent 25%, transparent 75%, #000 75%),
    linear-gradient(45deg, #000 25%, transparent 25%, transparent 75%, #000 75%) !important;
  background-size: 2px 2px !important;
  background-position: 0 0, 1px 1px !important;
}
body.theme-macse * {
  letter-spacing: 0 !important;
  text-transform: none !important;
  border-radius: 0 !important;
  text-shadow: none !important;
}

/* Hide the LCARS elbows / segment bars, like the other non-LCARS skins. */
body.theme-macse .top-bar, body.theme-macse .bottom-bar { display: none; }
body.theme-macse .frame { padding: 10px; background: transparent; }
body.theme-macse .body { margin-top: 0; gap: 10px; }

/* ── Striped title bar (reusable) ─────────────────────────────────────────
   6 horizontal black lines, a centered white title tile, and a square close
   box on the left — the signature Classic Mac window head. */
body.theme-macse .panel-head,
body.theme-macse .creator-head,
body.theme-macse .modal-head {
  background: var(--paper)
    repeating-linear-gradient(to bottom,
      #000 0, #000 1px, #fff 1px, #fff 3px) !important;
  background-clip: padding-box !important;
  color: var(--ink) !important;
  font-family: var(--chicago) !important;
  border-bottom: 1px solid #000 !important;
  position: relative;
}
/* square close box at the left of every title bar */
body.theme-macse .panel-row--meta::before,
body.theme-macse .creator-head::before,
body.theme-macse .modal-head::before {
  content: "";
  flex: 0 0 auto;
  width: 11px; height: 11px;
  border: 1px solid #000;
  background: #fff;
  box-shadow: 0 0 0 2px #fff;   /* knock the stripes back around the box */
  margin-right: 4px;
}

/* ── SIDEBAR: a Finder "folders" window ─────────────────────────────────── */
body.theme-macse .sidebar {
  width: 188px;
  background: var(--paper);
  border: 1px solid #000;
  padding: 8px;
  gap: 6px;
}
body.theme-macse .block,
body.theme-macse .stat,
body.theme-macse .bottom-spacer {
  background: var(--paper);
  color: var(--ink);
  border: 1px solid #000;
  font-family: var(--chicago);
  font-size: 0.78rem;
  font-weight: 400;
  text-align: left;
  justify-content: flex-start;
  padding: 6px 9px;
  min-height: auto;
}
body.theme-macse .block { gap: 8px; }
body.theme-macse .bottom-spacer:hover,
body.theme-macse .block.b3:hover { background: #000; color: #fff; }
body.theme-macse .stat--split { gap: 0; padding: 0; }
body.theme-macse .stat--split .stat-col {
  border-right: 1px solid #000;
  padding: 6px 2px;
  font-size: 0.6rem;
  font-family: var(--geneva);
}
body.theme-macse .stat--split .stat-col:last-child { border-right: none; }
body.theme-macse .stat-num {
  color: var(--ink);
  font-family: var(--chicago);
  font-size: 1.3rem;
  font-weight: 400;
}

body.theme-macse #theme-select {
  background: var(--paper);
  color: var(--ink);
  border: 1px solid #000;
  font-family: var(--chicago);
  font-size: 0.66rem;
  padding: 2px 4px;
}
body.theme-macse #theme-select:hover { border-color: #000; background: #000; color: #fff; }

/* Folder rows */
body.theme-macse .cat-chip {
  background: var(--paper);
  color: var(--ink);
  border: 1px solid #000;
  font-family: var(--geneva);
  font-size: 0.78rem;
  font-weight: 400;
  text-align: left;
  padding: 4px 8px;
}
body.theme-macse .cat-chip:hover { background: #000; color: #fff; }
body.theme-macse .cat-chip.active { background: #000; color: #fff; }
body.theme-macse .cat-chip-count {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000;
  font-family: var(--geneva); font-size: 0.62rem;
}
body.theme-macse .cat-chip:hover .cat-chip-count,
body.theme-macse .cat-chip.active .cat-chip-count { background: #fff; color: #000; }
body.theme-macse .cat-list::-webkit-scrollbar-thumb { background: #000; }

body.theme-macse .cat-btn,
body.theme-macse .cat-btn--alt,
body.theme-macse .cat-btn--hotkey,
body.theme-macse .cat-btn--refiners {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000;
  font-family: var(--chicago); font-size: 0.74rem; font-weight: 400;
  text-align: left;
}
body.theme-macse .cat-btn:hover,
body.theme-macse .cat-btn--active { background: #000; color: #fff; }
body.theme-macse .cat-btn--active .cat-chip-count { background: #fff; color: #000; }

/* ── HEADER ──────────────────────────────────────────────────────────────
   A menu-bar–style white strip under the desktop. */
body.theme-macse .header-row {
  border-bottom: 1px solid #000;
  background: var(--paper);
  padding: 6px 10px;
}
body.theme-macse .title {
  color: var(--ink);
  font-family: var(--chicago);
  font-size: 1.2rem;
  font-weight: 400;
}
body.theme-macse .subtitle {
  color: var(--ink);
  font-family: var(--geneva);
  font-size: 0.74rem;
}

/* ── SEARCH FIELD ────────────────────────────────────────────────────────── */
body.theme-macse .search-row input {
  background: var(--paper);
  color: var(--ink);
  border: 1px solid #000;
  font-family: var(--geneva);
  font-size: 0.9rem;
  padding: 5px 10px;
}
body.theme-macse .search-row input:focus { border-color: #000; box-shadow: inset 0 0 0 1px #000; }
body.theme-macse .search-row input::placeholder { color: #777; }

/* ── PROMPT CARDS: little document windows ───────────────────────────────── */
body.theme-macse .panel {
  border: 1px solid #000;
  background: var(--paper);
}
body.theme-macse .panel.active,
body.theme-macse .panel.editing { border-color: #000; background: var(--paper); }
body.theme-macse .panel-head {
  font-size: 0.95rem;
  padding: 6px 10px;
}
body.theme-macse .panel.expanded .panel-head { background: var(--paper)
  repeating-linear-gradient(to bottom, #000 0, #000 1px, #fff 1px, #fff 3px) !important; }
/* meta widgets float as white tiles over the title-bar stripes */
body.theme-macse .panel-idx,
body.theme-macse .panel-cat,
body.theme-macse .panel-stardate {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000;
  font-family: var(--geneva); font-weight: 400;
  font-size: 0.66rem;
  padding: 1px 7px;
}
body.theme-macse .panel-title {
  background: var(--paper); color: var(--ink);
  font-family: var(--chicago); font-size: 0.95rem;
  padding: 1px 8px;
  border: 1px solid #000;
  flex: 0 1 auto;
}
body.theme-macse .expand-chevron {
  background: var(--paper); border: 1px solid #000;
  width: 16px; height: 16px; line-height: 14px; text-align: center;
}
body.theme-macse .panel-body {
  background: var(--paper);
  color: var(--ink);
  border-top: 1px solid #000;
  font-family: var(--mono);
  font-size: 0.82rem;
}
body.theme-macse .panel-foot {
  background: var(--paper);
  border-top: 1px solid #000;
}
body.theme-macse .panel-row--actions { padding-left: 0; }

/* ── BUTTONS: classic rounded-rect push buttons ──────────────────────────── */
body.theme-macse .pill,
body.theme-macse .copy-mini,
body.theme-macse .hk-tab {
  background: var(--paper) !important;
  color: var(--ink) !important;
  border: 1px solid #000 !important;
  border-radius: 9px !important;
  font-family: var(--chicago) !important;
  font-weight: 400 !important;
  font-size: 0.74rem !important;
  text-transform: none !important;
}
body.theme-macse .pill:hover,
body.theme-macse .copy-mini:hover,
body.theme-macse .hk-tab:hover,
body.theme-macse .hk-tab.hk-tab--active,
body.theme-macse .copy-mini.flash {
  background: #000 !important;
  color: #fff !important;
  transform: none !important;
}
/* the primary action in each footer wears the default-button ring */
body.theme-macse .creator-foot .pill:first-child,
body.theme-macse .panel-edit-foot .pill:first-child,
body.theme-macse .modal-foot .pill {
  box-shadow: 0 0 0 1px #fff, 0 0 0 3px #000;
}

/* ── INLINE EDITORS / CREATOR / MANAGERS ─────────────────────────────────── */
body.theme-macse .creator { border: 1px solid #000; background: var(--paper); }
body.theme-macse .creator-head { font-family: var(--chicago); font-size: 0.95rem; padding: 6px 10px; }
body.theme-macse .creator-sd {
  background: var(--paper); color: var(--ink); border: 1px solid #000;
  font-family: var(--geneva); font-size: 0.66rem;
}
body.theme-macse .creator-body label,
body.theme-macse .panel-edit label {
  color: var(--ink); font-family: var(--chicago); font-size: 0.7rem;
}
body.theme-macse .creator-body input,
body.theme-macse .creator-body textarea,
body.theme-macse .panel-edit input,
body.theme-macse .panel-edit textarea,
body.theme-macse .cat-add-row input,
body.theme-macse .cat-row-edit,
body.theme-macse .hk-list-pane input {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000;
  font-family: var(--geneva);
}
body.theme-macse .creator-body textarea,
body.theme-macse .panel-edit textarea { font-family: var(--mono); }
body.theme-macse .panel-edit { background: var(--paper); border-top: 1px solid #000; }

/* category manager rows */
body.theme-macse .cat-row { background: var(--paper); border: 1px solid #000; }
body.theme-macse .cat-row.editing,
body.theme-macse .cat-row.confirming { border-color: #000; background: var(--paper); }
body.theme-macse .cat-row-name { color: var(--ink); font-family: var(--geneva); }
body.theme-macse .cat-row-count { background: var(--paper); color: var(--ink); border: 1px solid #000; }
body.theme-macse .cat-row-confirm { color: var(--ink); }
body.theme-macse .cat-add-row { border-top: 1px solid #000; }

/* ── HOTKEY MANAGER ──────────────────────────────────────────────────────── */
body.theme-macse .hk-edit-pane { background: var(--paper); border: 1px solid #000; }
body.theme-macse .hk-row { background: var(--paper); border: 1px solid #000; font-family: var(--geneva); }
body.theme-macse .hk-row:hover,
body.theme-macse .hk-row--selected { background: #000; color: #fff; border-color: #000; }
body.theme-macse .hk-row-combo,
body.theme-macse .hk-current-combo { color: inherit; font-family: var(--chicago); }
body.theme-macse .hk-row-unbound,
body.theme-macse .hk-tip,
body.theme-macse .hk-empty { color: #555; }
body.theme-macse .hk-target-label,
body.theme-macse .hk-current-label { color: var(--ink); font-family: var(--chicago); }
body.theme-macse .hk-warn { color: var(--ink); font-weight: 700; }
body.theme-macse .hk-capture {
  background: var(--paper); color: var(--ink);
  border: 1px dashed #000; font-family: var(--chicago);
}
body.theme-macse .hk-capture:focus { border-style: solid; border-color: #000; color: var(--ink); }
body.theme-macse #hk-toggle.hk-toggle--off { background: #000 !important; color: #fff !important; }

/* ── MODALS (Help, Hotkey setup, Expand) ─────────────────────────────────── */
body.theme-macse .modal-backdrop { background: rgba(0,0,0,0.45); }
body.theme-macse .modal { background: var(--paper); border: 2px solid #000; }
body.theme-macse .modal-head { font-family: var(--chicago); font-size: 1rem; padding: 6px 12px; }
body.theme-macse .modal-body { color: var(--ink); font-family: var(--geneva); }
body.theme-macse .modal-body h3 {
  color: var(--ink); font-family: var(--chicago);
  border-left: 4px solid #000; padding-left: 8px;
}
body.theme-macse .modal-body li::marker { color: #000; }
body.theme-macse .modal-foot { background: var(--paper); border-top: 1px solid #000; }
body.theme-macse .modal-body kbd {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000; font-family: var(--chicago);
  box-shadow: 1px 1px 0 #000;
}
body.theme-macse .modal-body code,
body.theme-macse .modal-body pre {
  background: var(--paper); color: var(--ink);
  border: 1px solid #000; border-left: 1px solid #000;
  font-family: var(--mono);
}
body.theme-macse .copy-row pre { border-right: none; }

body.theme-macse .refiner-default-badge {
  background: #000; color: #fff; border: 1px solid #000;
  font-family: var(--chicago); font-weight: 400;
}
body.theme-macse .empty { color: #555; font-family: var(--geneva); }

/* Scrollbars — white thumb, black border, on a gray-dither track */
body.theme-macse .list::-webkit-scrollbar-track,
body.theme-macse .cat-rows::-webkit-scrollbar-track,
body.theme-macse .hk-list::-webkit-scrollbar-track {
  background:
    linear-gradient(45deg, #000 25%, transparent 25%, transparent 75%, #000 75%) 0 0/2px 2px,
    #fff;
}
body.theme-macse .list::-webkit-scrollbar-thumb,
body.theme-macse .cat-rows::-webkit-scrollbar-thumb,
body.theme-macse .hk-list::-webkit-scrollbar-thumb {
  background: #fff; border: 1px solid #000;
}

/* Flash-on-copy: a quick invert instead of LCARS' gold glow */
@keyframes macse-flash { 0% { background: #000; } 100% { background: var(--paper); } }
body.theme-macse .panel.flash { animation: macse-flash 0.35s steps(2) 1; }
"""

# TANDY — Tandy 1000 DeskMate 3.x (the EGA-era GUI shell, ~1989–1990). The whole
# look is six reprogrammed-DAC colors and one bitmap font: a teal desktop, navy
# panels/title-bars/buttons, light-gray dialog interiors, maroon list/body text
# that doubles as the inverse-video selection bar, and mustard-yellow for every
# border, title-bar label, and button caption. There is no pure white — the
# brightest value tops out at #BDBDBD. Everything is flat single-line boxes
# (no bevels, no rounding); VT323 stands in for the IBM/EGA ROM bitmap font.
# Colors pixel-sampled from DeskMate 3.05 screenshots.
CSS_THEMES["tandy"] = r"""
@import url('https://fonts.googleapis.com/css2?family=VT323&display=swap');

body.theme-tandy {
  --teal:   #007B7B;   /* desktop background            */
  --navy:   #00007B;   /* title bars, panels, buttons   */
  --gray:   #BDBDBD;   /* dialog/list interiors, light text */
  --maroon: #7B0000;   /* body/list text + selection bar */
  --yellow: #BDBD00;   /* borders, title text, captions  */
  --blue2:  #0000BD;   /* brighter blue edge/accent      */
  --font: 'VT323', 'Courier New', monospace;
  background: var(--teal) !important;
  color: var(--maroon) !important;
  -webkit-font-smoothing: none;
}
body.theme-tandy * {
  font-family: 'VT323', 'Courier New', monospace !important;
  letter-spacing: 0 !important;
  text-transform: none !important;
  border-radius: 0 !important;
  text-shadow: none !important;
}

/* Hide the LCARS elbows / segment bars, like the other non-LCARS skins. */
body.theme-tandy .top-bar, body.theme-tandy .bottom-bar { display: none; }
body.theme-tandy .frame { padding: 10px; background: transparent; }
body.theme-tandy .body { margin-top: 0; gap: 10px; }

/* ── SIDEBAR: a navy DeskMate "menu" panel with a yellow box border ───────── */
body.theme-tandy .sidebar {
  width: 200px;
  background: var(--navy);
  border: 2px solid var(--yellow);
  padding: 8px;
  gap: 6px;
}
body.theme-tandy .block,
body.theme-tandy .stat,
body.theme-tandy .bottom-spacer {
  background: var(--navy);
  color: var(--yellow);
  border: 1px solid var(--yellow);
  font-size: 1.05rem;
  font-weight: 400;
  text-align: left;
  justify-content: flex-start;
  padding: 4px 8px;
  min-height: auto;
}
body.theme-tandy .block { gap: 8px; }
body.theme-tandy .bottom-spacer:hover,
body.theme-tandy .block.b3:hover { background: var(--maroon); color: var(--gray); border-color: var(--maroon); }
body.theme-tandy .stat--split { gap: 0; padding: 0; }
body.theme-tandy .stat--split .stat-col {
  border-right: 1px solid var(--yellow);
  padding: 5px 2px;
  font-size: 0.95rem;
}
body.theme-tandy .stat--split .stat-col:last-child { border-right: none; }
body.theme-tandy .stat-num { color: var(--gray); font-size: 1.7rem; font-weight: 400; }

body.theme-tandy #theme-select {
  background: var(--gray);
  color: var(--navy);
  border: 1px solid var(--yellow);
  font-size: 0.95rem;
  padding: 2px 4px;
}
body.theme-tandy #theme-select:hover { background: var(--yellow); color: var(--navy); }

/* Directory rows */
body.theme-tandy .cat-chip {
  background: var(--navy);
  color: var(--yellow);
  border: 1px solid var(--yellow);
  font-size: 1.05rem;
  font-weight: 400;
  text-align: left;
  padding: 3px 8px;
}
body.theme-tandy .cat-chip:hover { background: var(--maroon); color: var(--gray); border-color: var(--maroon); }
body.theme-tandy .cat-chip.active { background: var(--maroon); color: var(--gray); border-color: var(--maroon); }
body.theme-tandy .cat-chip-count {
  background: var(--gray); color: var(--navy);
  border: 1px solid var(--yellow);
  font-size: 0.9rem;
}
body.theme-tandy .cat-chip:hover .cat-chip-count,
body.theme-tandy .cat-chip.active .cat-chip-count { background: var(--yellow); color: var(--navy); border-color: var(--gray); }
body.theme-tandy .cat-list::-webkit-scrollbar-thumb { background: var(--yellow); border: 1px solid var(--navy); }

body.theme-tandy .cat-btn,
body.theme-tandy .cat-btn--alt,
body.theme-tandy .cat-btn--hotkey,
body.theme-tandy .cat-btn--refiners,
body.theme-tandy .cat-btn--clips {
  background: var(--navy); color: var(--yellow);
  border: 1px solid var(--yellow);
  font-size: 1rem; font-weight: 400;
  text-align: left;
}
body.theme-tandy .cat-btn:hover,
body.theme-tandy .cat-btn--active { background: var(--maroon); color: var(--gray); border-color: var(--maroon); }
body.theme-tandy .cat-btn--active .cat-chip-count { background: var(--yellow); color: var(--navy); }

/* ── HEADER: a top menu-bar strip, navy with yellow labels ───────────────── */
body.theme-tandy .header-row {
  border-bottom: 2px solid var(--yellow);
  background: var(--navy);
  padding: 6px 10px;
}
body.theme-tandy .title { color: var(--yellow); font-size: 1.7rem; font-weight: 400; }
body.theme-tandy .subtitle { color: var(--gray); font-size: 1.05rem; }

/* ── SEARCH FIELD: a light-gray dialog input ─────────────────────────────── */
body.theme-tandy .search-row input {
  background: var(--gray);
  color: var(--maroon);
  border: 1px solid var(--yellow);
  font-size: 1.15rem;
  padding: 4px 10px;
}
body.theme-tandy .search-row input:focus { border-color: var(--blue2); box-shadow: inset 0 0 0 1px var(--blue2); }
body.theme-tandy .search-row input::placeholder { color: #5b5b5b; }

/* ── PROMPT CARDS: gray document windows with navy title bars ────────────── */
body.theme-tandy .panel {
  border: 2px solid var(--yellow);
  background: var(--gray);
}
body.theme-tandy .panel.active,
body.theme-tandy .panel.editing { border-color: var(--blue2); }
body.theme-tandy .panel-head {
  background: var(--navy);
  color: var(--yellow);
  border-bottom: 1px solid var(--yellow);
  font-size: 1.15rem;
  padding: 4px 10px;
}
/* meta widgets sit on the navy title bar as yellow-bordered tiles */
body.theme-tandy .panel-idx,
body.theme-tandy .panel-cat,
body.theme-tandy .panel-stardate {
  background: var(--navy); color: var(--yellow);
  border: 1px solid var(--yellow);
  font-weight: 400;
  font-size: 0.9rem;
  padding: 0 7px;
}
body.theme-tandy .panel-title {
  background: transparent; color: var(--yellow);
  font-size: 1.15rem;
  padding: 0 6px;
  flex: 0 1 auto;
}
body.theme-tandy .expand-chevron {
  background: var(--navy); color: var(--yellow); border: 1px solid var(--yellow);
  width: 18px; height: 18px; line-height: 16px; text-align: center;
}
body.theme-tandy .panel-body {
  background: var(--gray);
  color: var(--maroon);
  border-top: 1px solid var(--yellow);
  font-size: 1.05rem;
}
body.theme-tandy .panel-foot {
  background: var(--gray);
  border-top: 1px solid var(--yellow);
}

/* ── BUTTONS: flat navy boxes, yellow border + yellow caption ────────────── */
body.theme-tandy .pill,
body.theme-tandy .copy-mini,
body.theme-tandy .hk-tab {
  background: var(--navy) !important;
  color: var(--yellow) !important;
  border: 1px solid var(--yellow) !important;
  font-weight: 400 !important;
  font-size: 1rem !important;
}
body.theme-tandy .pill:hover,
body.theme-tandy .copy-mini:hover,
body.theme-tandy .hk-tab:hover,
body.theme-tandy .hk-tab.hk-tab--active,
body.theme-tandy .copy-mini.flash {
  background: var(--maroon) !important;
  color: var(--gray) !important;
  border-color: var(--maroon) !important;
  transform: none !important;
}
body.theme-tandy .pill--violet { background: var(--maroon) !important; color: var(--gray) !important; border-color: var(--yellow) !important; }
body.theme-tandy .pill--blue { background: var(--blue2) !important; color: var(--yellow) !important; border-color: var(--yellow) !important; }
body.theme-tandy .pill--alert { background: var(--maroon) !important; color: var(--yellow) !important; border-color: var(--yellow) !important; }
body.theme-tandy .pill--gold { background: var(--yellow) !important; color: var(--navy) !important; border-color: var(--navy) !important; }
body.theme-tandy .pill--gold:hover { background: var(--maroon) !important; color: var(--gray) !important; border-color: var(--maroon) !important; }
/* the primary action in each footer gets a doubled yellow ring */
body.theme-tandy .creator-foot .pill:first-child,
body.theme-tandy .panel-edit-foot .pill:first-child,
body.theme-tandy .modal-foot .pill {
  box-shadow: 0 0 0 1px var(--navy), 0 0 0 2px var(--yellow);
}

/* ── INLINE EDITORS / CREATOR / MANAGERS ─────────────────────────────────── */
body.theme-tandy .creator { border: 2px solid var(--yellow); background: var(--gray); }
body.theme-tandy .creator-head {
  background: var(--navy); color: var(--yellow);
  border-bottom: 1px solid var(--yellow);
  font-size: 1.15rem; padding: 4px 10px;
}
body.theme-tandy .creator-sd {
  background: var(--navy); color: var(--yellow); border: 1px solid var(--yellow);
  font-size: 0.9rem;
}
body.theme-tandy .creator-body label,
body.theme-tandy .panel-edit label {
  color: var(--maroon); font-weight: 400; font-size: 1rem;
}
body.theme-tandy .creator-body input,
body.theme-tandy .creator-body textarea,
body.theme-tandy .panel-edit input,
body.theme-tandy .panel-edit textarea,
body.theme-tandy .cat-add-row input,
body.theme-tandy .cat-row-edit,
body.theme-tandy .hk-list-pane input,
body.theme-tandy .qa-model {
  background: #fff; color: var(--maroon);
  border: 1px solid var(--yellow);
  font-size: 1.05rem;
}
body.theme-tandy .creator-body input:focus,
body.theme-tandy .creator-body textarea:focus,
body.theme-tandy .panel-edit input:focus,
body.theme-tandy .panel-edit textarea:focus { border-color: var(--blue2); }
body.theme-tandy .panel-edit { background: var(--gray); border-top: 1px solid var(--yellow); }
body.theme-tandy .refiners-bar { background: var(--gray); }

/* directory manager rows */
body.theme-tandy .cat-row { background: var(--gray); border: 1px solid var(--yellow); }
body.theme-tandy .cat-row.editing,
body.theme-tandy .cat-row.confirming { border-color: var(--blue2); }
body.theme-tandy .cat-row-name { color: var(--maroon); }
body.theme-tandy .cat-row-count { background: var(--navy); color: var(--yellow); border: 1px solid var(--yellow); }
body.theme-tandy .cat-row-confirm { color: var(--maroon); }
body.theme-tandy .cat-add-row { border-top: 1px solid var(--yellow); }

/* ── HOTKEY MANAGER ──────────────────────────────────────────────────────── */
body.theme-tandy .hk-edit-pane { background: var(--gray); border: 1px solid var(--yellow); }
body.theme-tandy .hk-row { background: var(--gray); border: 1px solid var(--yellow); color: var(--maroon); }
body.theme-tandy .hk-row:hover,
body.theme-tandy .hk-row--selected { background: var(--maroon); color: var(--gray); border-color: var(--maroon); }
body.theme-tandy .hk-row-combo,
body.theme-tandy .hk-current-combo { color: inherit; }
body.theme-tandy .hk-row-unbound,
body.theme-tandy .hk-tip,
body.theme-tandy .hk-empty { color: #5b5b5b; }
body.theme-tandy .hk-target-label,
body.theme-tandy .hk-current-label { color: var(--maroon); }
body.theme-tandy .hk-warn { color: var(--maroon); font-weight: 700; }
body.theme-tandy .hk-capture {
  background: #fff; color: var(--maroon);
  border: 1px dashed var(--yellow);
}
body.theme-tandy .hk-capture:focus { border-style: solid; border-color: var(--blue2); }
body.theme-tandy #hk-toggle.hk-toggle--off { background: var(--maroon) !important; color: var(--gray) !important; }

/* ── MODALS (Help, Hotkey setup, Expand) ─────────────────────────────────── */
body.theme-tandy .modal-backdrop { background: rgba(0,0,123,0.55); }
body.theme-tandy .modal { background: var(--gray); border: 2px solid var(--yellow); }
body.theme-tandy .modal-head {
  background: var(--navy); color: var(--yellow);
  border-bottom: 1px solid var(--yellow);
  font-size: 1.25rem; padding: 5px 12px;
}
body.theme-tandy .modal-body { color: var(--maroon); }
body.theme-tandy .modal-body h3 {
  color: var(--maroon);
  border-left: 4px solid var(--yellow); padding-left: 8px;
}
body.theme-tandy .modal-body li::marker { color: var(--maroon); }
body.theme-tandy .modal-foot { background: var(--gray); border-top: 1px solid var(--yellow); }
body.theme-tandy .modal-body kbd {
  background: var(--navy); color: var(--yellow);
  border: 1px solid var(--yellow);
  box-shadow: 1px 1px 0 var(--navy);
}
body.theme-tandy .modal-body code,
body.theme-tandy .modal-body pre {
  background: #fff; color: var(--maroon);
  border: 1px solid var(--yellow);
}
body.theme-tandy .copy-row pre { border-right: none; }

body.theme-tandy .refiner-default-badge {
  background: var(--maroon); color: var(--gray); border: 1px solid var(--yellow);
  font-weight: 400;
}
body.theme-tandy .empty { color: var(--gray); }

/* Scrollbars — yellow thumb, navy track */
body.theme-tandy .list::-webkit-scrollbar-track,
body.theme-tandy .cat-rows::-webkit-scrollbar-track,
body.theme-tandy .hk-list::-webkit-scrollbar-track { background: var(--navy); }
body.theme-tandy .list::-webkit-scrollbar-thumb,
body.theme-tandy .cat-rows::-webkit-scrollbar-thumb,
body.theme-tandy .hk-list::-webkit-scrollbar-thumb { background: var(--yellow); border: 1px solid var(--navy); }

/* Flash-on-copy: a quick inverse-video blink */
@keyframes tandy-flash { 0% { background: var(--maroon); } 100% { background: var(--gray); } }
body.theme-tandy .panel.flash { animation: tandy-flash 0.35s steps(2) 1; }
"""
