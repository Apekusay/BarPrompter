# BarPrompter — Skin System

BarPrompter ships seven visual "skins" (themes) that change every user-facing surface — menu bar glyphs, every menu label and dialog string, and the full Console WebView. This doc explains how a skin is structured, how to switch one, and how to add your own.

## Contents

- [The seven built-in skins](#the-seven-built-in-skins)
- [Architecture](#architecture)
- [Where strings come from: `THEMES`](#where-strings-come-from-themes)
- [Per-skin styling: `CSS_THEMES`](#per-skin-styling-css_themes)
- [Window & header titles: `window_title`](#window--header-titles-window_title)
- [Toast HUD palette: `HUD_PALETTES`](#toast-hud-palette-hud_palettes)
- [How a theme switch flows](#how-a-theme-switch-flows)
- [Adding a new skin](#adding-a-new-skin)
- [Style notes per skin](#style-notes-per-skin)

---

## The seven built-in skins

Listed in menu order (`THEME_ORDER`):

| Key | Name | Vibe | Idle / Busy / Done glyph | Window / header title |
|---|---|---|---|---|
| `macse` | MacSE | 1-bit B&W Classic Mac Finder | ❖ / ▥ / ✓ | The Macintosh™ Prompter |
| `tandy` | TANDY | Tandy DeskMate EGA GUI shell | ▒ / ▓ / █ | Personal DeskMate |
| `lcars` | LCARS | Star Trek: TNG bridge ops console | ◣ / ◐ / ◉ | P-LCARS <<ACCESS GRANTED>> |
| `nes` | NES | 8-bit Mario-era pixel CRT | ★ / ◆ / ✚ | ★Super Promptio World★ |
| `bbs` | BBS | Green-on-black phosphor terminal | ▓ / ▒ / █ | Prompt Lair BBS |
| `dark` | Dark | Modern minimal dark | ● / ◐ / ✓ | Barprompter v42 |
| `light` | Light | Modern minimal light | ○ / ◑ / ✓ | Barprompter v42 |

**MacSE** is the default skin (`DEFAULT_THEME`), but **LCARS is the structural *base*** — every skin, MacSE included, is implemented as a delta on top of the same base markup, whose un-overridden chrome reads as LCARS. "Default skin" (what you see on first launch) and "base look" (what the shared markup falls back to) are two different things.

> **Important — where the LCARS look lives.** The HTML template's inline `<style>` block (in `console_window.py`) is **theme-agnostic structural CSS**: layout, the default chrome (elbows, side blocks, segment bars — which read as LCARS until a skin overrides them), default proportions. It is not "the LCARS theme." Every theme uses it, including LCARS. Anything that should change *only when the LCARS skin is active* (font sizes, padding, color tweaks specific to LCARS) belongs in `CSS_THEMES["lcars"]` scoped to `body.theme-lcars`, exactly like every other theme. Editing the base stylesheet to "make LCARS bigger" leaks into NES/BBS/Dark/Light unless they happen to override the same selector — don't rely on that. **Per-skin tweak → `CSS_THEMES["<skin>"]`. Cross-skin structural change → base stylesheet.**

Switch from the menu bar: **Visual skin ▸ <theme name>**. The choice is persisted to `~/Library/Application Support/BarPrompter/settings.json` and restored on next launch.

---

## Architecture

A skin in BarPrompter is **three coupled tables** in `themes.py`:

```
themes.py
├─ THEMES          — every user-facing string, per theme (incl. window_title)
├─ CSS_THEMES      — additional CSS appended to the base stylesheet
└─ HUD_PALETTES    — colors + font for the native refine toast HUD
```

Plus three helper APIs:

- `t(theme_name, key, default="")` — string lookup with fallback to the default theme (`DEFAULT_THEME`, currently MacSE), then `default`. Used everywhere in `prompt_refiner.py` as `self.t("notif_complete")` etc.
- `hud_palette(theme_name)` — returns the toast HUD's `{bg, fg, accent, ok, fault, font}` dict for a theme (falls back to the default theme). Used by `hud.py`.
- `THEME_ORDER` / `DEFAULT_THEME` — controls menu order and the boot-time default/fallback (`DEFAULT_THEME` is `macse`).

The Console always renders the **same base HTML markup**. The body element receives a `class="theme-<name>"` (set in `console_window.py`), and the per-theme CSS uses that class as a scope to override colors, fonts, borders, and ornaments.

```html
<body class="theme-bbs">  <!-- shared base markup, BBS visuals -->
```

This separation matters: **strings are per-theme, structure is shared**. If LCARS adds a new menu label or notification, you don't have to add new HTML for the BBS skin — only an entry in the `THEMES["bbs"]` dict and (if it's a visual element) a CSS rule.

---

## Where strings come from: `THEMES`

Each entry in `THEMES` is a flat dict of keys grouped logically:

### Menu bar glyphs (3 keys)
- `glyph_idle`, `glyph_busy`, `glyph_ok`

These are the menu bar icon characters for the three states. Single Unicode glyphs work best — emoji can render at unpredictable widths.

### Window title (1 key)
- `window_title` — drives both the native NSWindow title bar **and** the in-Console
  header (the top-left title slot). See [Window & header titles](#window--header-titles-window_title).

### Date label (1 key)
- `date_label` — prefix shown before the `YY.MM.DD` date stamp on cards, the
  header, and notifications (LCARS → `STARDATE`, NES → `STAGE DATE`, BBS →
  `SYS DATE:`). Set it to `""` (as Dark and Light do) to show the bare date
  with no prefix. **Read raw, not through `t()`** — `t()` treats an empty
  string as "missing" and would fall back to the default theme's `date_label`,
  so an empty label only stays empty because the code reads
  `THEMES[name]["date_label"]` directly.

### Section dividers (3 keys)
- `div_comm`, `div_archive`, `div_system`

These are the disabled menu items that act as visual section headers in the menu bar dropdown. Keep them short — a long divider visibly stretches the menu width.

### Quit label (1 key)
- `quit` — text on the quit menu item ("Disengage", "Game Over", "[Q] Logoff", …).

### Notification titles (14 keys, prefix `notif_`)

Every `rumps.notification(...)` call uses one of these:

```
notif_complete   notif_archived    notif_updated     notif_created
notif_resync     notif_creds       notif_fault       notif_busy
notif_empty      notif_ed_open     notif_cat_added   notif_cat_renamed
notif_cat_deleted  notif_theme
```

### Notification subtitles / messages (6 keys, prefix `msg_`)

```
msg_paste        msg_committed     msg_busy
msg_empty_save   msg_empty_refine  msg_copy_first
```

### Dialog titles & messages (~16 keys, prefix `dlg_`)

Every `rumps.alert` / `rumps.Window` reads its title and body from these. Keys come in pairs (`dlg_save_title` + `dlg_save_msg`).

### Button labels (10 keys, prefix `btn_`)

```
btn_engage       btn_abort       btn_authorize    btn_commit
btn_discard      btn_create      btn_cancel       btn_skip_save
btn_apply        btn_done        btn_got_it
```

If a key is missing for a theme, `t()` falls back to the default theme (`DEFAULT_THEME`). This means **you don't strictly need to fill every key** — but partial themes will leak the default theme's phrasing, which usually breaks the vibe.

---

## Per-skin styling: `CSS_THEMES`

`CSS_THEMES[name]` is a string of CSS that gets **appended** after the base stylesheet (the inline `<style>` block of `console_window.py`'s HTML). Every rule must be scoped to `body.theme-<name>` so it only applies when that skin is active.

**This includes `CSS_THEMES["lcars"]`.** The base stylesheet is *structural* (layout, the default chrome, proportions) — it's not "the LCARS theme," even though its defaults read as LCARS. LCARS-only tweaks (font sizes, padding, color shifts that should not affect NES/BBS/Dark/Light) belong in `CSS_THEMES["lcars"]` scoped to `body.theme-lcars`, exactly like every other skin. The base only changes when the change is meant to apply *to every skin*.

Rule of thumb:

| Wanted change | Where it goes |
|---|---|
| "Make the LCARS card titles bigger." | `CSS_THEMES["lcars"]` → `body.theme-lcars .panel-title { ... }` |
| "Move the panel-head to two rows on every skin." | Base `<style>` block in `console_window.py` |
| "Bump search input padding only when BBS is active." | `CSS_THEMES["bbs"]` → `body.theme-bbs .search-row input { ... }` |

The skinned surfaces are:

| Selector | What it controls |
|---|---|
| `body.theme-X` | Top-level background, text color, font variable |
| `.frame`, `.body`, `.top-bar`, `.bottom-bar` | Outer LCARS chrome (often hidden in non-LCARS themes) |
| `.sidebar`, `.block`, `.stat`, `.bottom-spacer` | The colored sidebar with its info blocks |
| `.cat-chip`, `.cat-chip-count`, `.cat-btn`, `.cat-btn--alt`, `.cat-btn--hotkey` | Category list items and action buttons |
| `.header-row`, `.title`, `.subtitle` | Top header area |
| `.search-row input` | Filter box |
| `.panel`, `.panel-head`, `.panel-idx`, `.panel-cat`, `.panel-stardate`, `.panel-body`, `.panel-foot` | Per-prompt cards (also reused by the clips view — no separate skin rules needed) |
| `.pill`, `.pill--violet`, `.pill--blue`, `.pill--alert`, `.pill--gold` | Action buttons on cards (COPY/RENAME/EXPAND/DELETE) |
| `.creator`, `.creator-head`, `.creator-body` | Inline "create new prompt" pane |
| `.panel-edit` | Inline rename UI |
| `.modal`, `.modal-head`, `.modal-body` | Modals (help, hotkey setup, expand) |

A handful of conventions hold across the existing themes:

- **CSS custom properties** at the body level (e.g. `--font`, `--orange`) make it easy to retheme with a single declaration block; LCARS uses variable names freely so non-LCARS skins remap them by overwriting the variables.
- **`border-radius: 0`** is set in NES and BBS to flatten LCARS's signature rounded corners.
- **Font swaps** are done via `@import url(...)` at the top of the CSS string and a `font-family: ...` rule on `body.theme-X` (NES uses Press Start 2P + Nunito; BBS uses VT323; Dark/Light use Inter).
- **Effects** like the BBS scanline overlay (`body.theme-bbs::before` with a `repeating-linear-gradient`) live entirely in the CSS string — no Python changes needed.

---

## Window & header titles: `window_title`

Each theme's `THEMES[name]["window_title"]` drives **two** surfaces at once:

1. **The native NSWindow title** — the text macOS draws in the Console window's title bar.
2. **The in-Console header** — the big title in the top-left of the Console's main pane (the slot that used to read a static "PROMPT ARCHIVE").

Both are kept in sync by the same string, so a skin only declares its title in one place. There is **no separate `WINDOW_TITLES` table** — `window_title` in `THEMES` is the single canonical source.

How it reaches each surface:

- **Native title** — `App._set_theme()` calls `console.set_theme(theme_key, window_title=self.t("window_title"))`, which calls `NSWindow.setTitle_(...)`.
- **In-Console header** — `_library_payload()` sends `archive_title` (= `self.t("window_title")`) into the WebView; the JS stores it in `ARCHIVE_TITLE` and writes it into the `#archive-title` element via `refreshDateBadges()`. On a *live* skin switch (window already open), `set_theme()` additionally fires `window.setArchiveTitle(...)` so the header updates instantly without a full payload reload.

Keep titles reasonably short — the in-Console header shares its row with the `＋ NEW PROMPT` button at a fixed ~1000px window width, so very long titles can crowd it.

---

## Toast HUD palette: `HUD_PALETTES`

The refine **toast HUD** (`hud.py`) is a native `NSPanel`, not part of the Console WebView — so it can't read `CSS_THEMES`. Its look comes from `HUD_PALETTES[name]`, a small dict per skin:

| Key | Used for |
|---|---|
| `bg` | Panel background (`#rrggbb`) |
| `fg` | Status text + the **Dismiss** button |
| `accent` | "Running" state text and the **＋ Save to Archive** button |
| `ok` | "Complete" / "Archived" state text |
| `fault` | Error state text |
| `font` | A **macOS-resolvable** family name (e.g. `Geneva`, `Menlo`) — the WebView's bundled webfonts aren't available to AppKit, so pick the closest system face |

`hud_palette(name)` looks these up with a fallback to the default theme. The palettes are hand-picked to echo each skin's signature (LCARS orange, NES blue-on-gold, MacSE 1-bit black-on-white — where `accent`/`ok`/`fault` are all the ink color since the skin is monochrome).

When adding a skin, add a `HUD_PALETTES["<name>"]` entry too; if you forget, the HUD falls back to the default theme's palette (it won't crash, but it won't match your skin).

---

## How a theme switch flows

When the user picks **Visual skin → NES**:

1. `App._set_theme("nes")` runs in `prompt_refiner.py`.
2. `self._theme = "nes"` is set, and `settings["theme"]` is persisted via `save_settings`.
3. **Menu bar refresh** — every cached menu label is re-pulled through `self.t(...)`:
   - Glyph (`self.title`) gets `glyph_idle`
   - Each divider's title gets the new `div_*` strings
   - Quit item title is updated
   - Theme submenu rebuilt with the new active marker
4. **Library WebView refresh** — if open, the window's body class is swapped (`document.body.className = "theme-nes"`), which immediately flips every CSS rule scoped to `body.theme-nes`. The native window title (`setTitle_`) and the in-Console header (`setArchiveTitle`) are both updated to the new theme's `window_title`.
5. **Toast HUD** — `self._hud.set_theme("nes")` updates the cached theme key; the next toast renders with the NES palette.
6. A `notif_theme`-titled notification fires.

Because steps 3–5 only re-read string tables and toggle a CSS class / cached key, **the switch is fast and free of layout flicker** — no template reload, no WebView recreation.

---

## Adding a new skin

Adding a skin called e.g. `vaporwave` is roughly:

1. **Add the strings** to `themes.py`:

   ```python
   THEMES["vaporwave"] = {
       "name": "Vaporwave",
       "glyph_idle": "▽",
       "glyph_busy": "◇",
       "glyph_ok": "▼",
       "window_title": "▽ AESTHETIC ARCHIVE ▽",
       "date_label": "DATESTREAM",  # or "" for a bare YY.MM.DD with no prefix
       # ... fill in div_*, quit, notif_*, msg_*, dlg_*, btn_* ...
   }
   ```

   Anything you skip falls back to the default theme's phrasing.

2. **Add the CSS** to `themes.py`:

   ```python
   CSS_THEMES["vaporwave"] = r"""
   body.theme-vaporwave {
     --font: "Major Mono Display", monospace;
     background: linear-gradient(135deg, #ff71ce, #01cdfe) !important;
   }
   body.theme-vaporwave .panel { ... }
   /* ...etc... */
   """
   ```

   Every rule must be scoped to `body.theme-vaporwave`.

3. **Register the skin** in `THEME_ORDER`:

   ```python
   THEME_ORDER = ["macse", "tandy", "lcars", "nes", "bbs", "dark", "light", "vaporwave"]
   ```

   Order in this list = order in the **Visual skin** menu.

4. **Add the HUD palette** to `themes.py`:

   ```python
   HUD_PALETTES["vaporwave"] = {
       "bg": "#2b1055", "fg": "#ff71ce", "accent": "#01cdfe",
       "ok": "#05ffa1", "fault": "#ff3860", "font": "Avenir Next",
   }
   ```

   `font` must be a macOS-resolvable family (not a webfont). Skip this and the refine toast falls back to the default theme's palette.

5. **Restart the app.** The new skin appears in the menu, ready to pick. No `prompt_refiner.py` changes are needed — every consumer reads strings through `t()`, styles through the body class swap, and HUD colors through `hud_palette()`.

### Tips for new skins

- **Start by copying the closest existing skin's CSS**, then change colors. The base markup has a lot of nested elements; building from scratch is harder than reskinning.
- **Use a single accent color + a neutral background**, then layer 1-2 highlight colors. Even LCARS only uses ~6 distinct colors.
- **Test the modals and the rename inline editor** — they're easy to forget and look ugly with default CSS leaking through.
- **Keep glyphs ≤ 2 characters** to avoid menu bar layout wobble.

---

## Style notes per skin

### LCARS

The reference theme. Every other skin is built by overriding a subset of these styles. Defining characteristics: rounded right-angle "elbow" corners, color-banded sidebar blocks (`b1`–`b5`), Antonio/Helvetica display type, and the orange/peach/lavender palette.

The top-bar and bottom-bar segments slowly cycle through the four LCARS panel colors (orange → lavender → blue-ice → tan) via a `lcars-seg-cycle` keyframe animation in `CSS_THEMES["lcars"]`. Each segment is offset by 4s so they don't all flip in unison. The animation is LCARS-only — other skins hide the bars entirely.

### NES

Aggressively flat — `border-radius: 0` everywhere, blocky 4px borders, Press Start 2P pixel font for headers, blue/red/green/yellow Mario palette. The trick is mapping LCARS's 5+ accent colors onto NES's 4-color limit and accepting some collisions (red and orange merge, several violets become green).

Sidebar fonts (blocks, stats, cat-chips, cat-btns) run at ~1rem in Press Start 2P — about 2× the LCARS sidebar's effective size — to keep the pixel font legible at the chunky chrome scale.

### BBS

`VT323` everywhere, `letter-spacing: 0`, `font-smoothing: none` for crisp pixels. Two signature decorations: the `::before` pseudo-element scanline overlay (a `repeating-linear-gradient` at z-index 9999), and ANSI-style bracket characters (`▓▒░ … ░▒▓`) injected via `::before` / `::after` content properties. Color palette is the classic 16-color BBS set: bright green for ok, yellow for emphasis, magenta for alerts, cyan for sub-headings.

### Dark

A modern flat dark UI. Inter font, 8px rounded corners, three-tier neutral backgrounds (`#0f1115` / `#1a1d24` / `#232730`), `#7aa2ff` accent. The goal is "looks like a normal Mac app" — minimal personality, maximal readability.

### Light

Mirror of Dark with inverted neutrals — `#fff` / `#f7f8fa` / `#f0f2f6` — and a slightly higher-saturation accent (`#4a6cf7`). Strings are identical to Dark; only CSS differs.

### MacSE

A System 6/7 Finder in strict **1-bit black & white** — the only two colors are `#000` and `#fff`, so the whole skin reads as authentic Classic Mac. Defining moves:

- **Desktop dither.** The `body` background is the iconic 50%-gray checkerboard, faked with two 45° `linear-gradient`s at `background-size: 2px 2px` offset by 1px. Every panel sits on it as a white window.
- **Striped title bars.** `.panel-head` / `.creator-head` / `.modal-head` share a `repeating-linear-gradient` of 1px black lines (the classic 6-line title bar), with a square **close box** injected via `::before` on the left and meta widgets floating as white tiles over the stripes.
- **Three real Mac fonts.** **Chicago** (web font via `@import url('https://fonts.cdnfonts.com/css/chicago')`) for chrome, titles, and buttons; **Geneva** for labels and folder rows; **Monaco** for prompt bodies. Geneva and Monaco ship with macOS, so only Chicago is fetched.
- **Selection by inversion.** Hover / active / selected states swap to black-on-white (`background:#000; color:#fff`), exactly like the Finder — there is no accent color to highlight with.
- **Default-button ring.** The primary action in each footer (the first `.pill`, plus modal footer buttons) wears the classic double-outline default-button ring via `box-shadow: 0 0 0 1px #fff, 0 0 0 3px #000`.
- `border-radius: 0` and `text-transform: none` are forced globally; buttons use a 9px radius to read as the era's rounded-rect push buttons. `-webkit-font-smoothing: none` keeps the bitmap fonts crisp.

The strings lean into the period UI vocabulary — folders instead of categories, the **Chooser**, "Shut Down" for quit, "Sorry, a System Error Occurred" for faults.

### TANDY

Emulates **Tandy DeskMate** — the EGA-era GUI shell shipped with the Tandy 1000 (~1990). Built on a flat 6-color palette pixel-sampled from DeskMate 3.05 screenshots: teal desktop (`#007B7B`), navy chrome (`#00007B`), gray dialog interiors (`#BDBDBD`), maroon text/selection (`#7B0000`), yellow borders/captions (`#BDBD00`), and a brighter blue accent (`#0000BD`). There is no pure white anywhere — that's what sells the period look.

Defining moves:

- **Flat single-line boxes.** `border-radius: 0` and `text-shadow: none` forced globally; every surface is a flat rectangle with a 1–2px solid border (no bevels, no rounding) — the DeskMate dialog idiom.
- **Navy menu sidebar** with a yellow box border; its blocks/stats are navy tiles with yellow text and yellow hairline borders, inverting to maroon-on-gray on hover (the DeskMate selection bar).
- **Gray-bodied panels with navy title bars** — prompt cards read as DeskMate windows: a navy/yellow title strip over a gray interior with maroon body text.
- **VT323 web font** stands in for the IBM/EGA ROM bitmap font; `-webkit-font-smoothing: none` keeps the glyphs crisp and blocky.
- A `tandy-flash` keyframe provides the brief highlight pulse on action.

Strings lean into the DOS/DeskMate vocabulary — `── File F2 ──` style dividers, `Exit  Esc` for quit, `DATE` date label, and `▒▓█` shade-block glyphs.

---

## See also

- [`macse-skin.md`](macse-skin.md) — deep dive on the MacSE (Classic Mac) skin: full reference, examples, troubleshooting
- [`library.md`](library.md) — how the Console WebView is structured (what your CSS is targeting)
- [`providers.md`](providers.md) — model/provider configuration
- [`../USAGE.md`](../USAGE.md) — end-user reference
