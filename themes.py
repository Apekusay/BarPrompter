"""
Theme registry — controls how every user-facing string and every visual surface
looks across LCARS, NES, BBS, Dark, and Light themes.

Three layers:
  THEMES        — string voicing per theme (notification titles, alerts, glyphs, dividers)
  CSS_THEMES    — CSS overrides per theme for the Console WebView
  WINDOW_TITLES — NSWindow title per theme

The Console always loads the same base HTML markup (whose default look is the LCARS
skin); per-theme CSS swaps colors, fonts, borders, and decorations. The body element
gets `class="theme-<name>"`.
"""


# ── Strings ────────────────────────────────────────────────────────────────

THEMES = {
    "lcars": {
        "name": "LCARS",
        "glyph_idle": "◣",
        "glyph_busy": "◐",
        "glyph_ok": "◉",
        "window_title": "LCARS // Prompt Archive",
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
        "window_title": "★ Prompt World",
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
        "window_title": "BBS :: Prompt Archive",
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
        "window_title": "Prompt Library",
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
        "window_title": "Prompt Library",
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
}


THEME_ORDER = ["lcars", "nes", "bbs", "dark", "light"]
DEFAULT_THEME = "lcars"


def t(theme_name, key, default=""):
    """Look up a string for the active theme, falling back to LCARS then default."""
    th = THEMES.get(theme_name) or THEMES[DEFAULT_THEME]
    return th.get(key) or THEMES[DEFAULT_THEME].get(key) or default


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
