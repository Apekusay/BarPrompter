# MacSE Skin — Technical Documentation

## 1. Overview

**MacSE** is a visual skin (theme) for BarPrompter's Console window and menu-bar
surfaces, styled to look like the **System 6/7 Finder** of a Classic Macintosh.
It renders the entire interface in strict **1-bit black and white** — the only
two colors are `#000` (black) and `#fff` (white) — with a dithered gray desktop,
striped Mac title bars, period-correct fonts (Chicago, Geneva, Monaco), and
selection-by-inversion. It is the sixth built-in skin and is selectable anywhere
the other skins are.

A **skin** in BarPrompter is the combination of (a) every user-facing *string*
(menu labels, dialog text, notifications) and (b) the *CSS* that repaints the
Console WebView. Switching skins changes both at once.

---

## 2. Prerequisites

Before using or modifying the MacSE skin you need:

| Requirement | Detail |
|---|---|
| **macOS** | The app is a menu-bar process built on PyObjC / AppKit / WebKit. |
| **Python 3.x** with the app's venv | `/Users/cclayton/dev/ExternalGH/BarPrompter/.venv/bin/python` |
| **Running BarPrompter install** | Managed by launchd at `~/Library/LaunchAgents/com.barprompter.plist` |
| **Internet access (first paint only)** | The **Chicago** font is fetched once from `https://fonts.cdnfonts.com/css/chicago`. Geneva and Monaco are local macOS system fonts and need no download. |
| **Knowledge assumptions** | Basic CSS (selectors, custom properties, `linear-gradient`), and familiarity with how BarPrompter's three skin tables relate (see §5). |

**Term definitions:**

- **Skin / theme** — used interchangeably; a named look-and-feel.
- **Console** — the full-window prompt browser (a Cocoa `NSWindow` hosting a `WKWebView`).
- **1-bit** — one bit per pixel: a color is either fully black or fully white, no grays except via dithering.
- **Dither** — simulating a shade (here, 50% gray) with a fine checkerboard of pure black and white pixels.

---

## 3. Getting Started / Setup

The skin ships built-in — no installation step is required to *use* it. To
**activate** it:

1. Open the Console (menu bar → **Open Console**, or `touch "$HOME/Library/Application Support/BarPrompter/triggers/open-console"`).
2. In the top-left sidebar, use the **skin dropdown** and choose **MacSE**.
3. The Console repaints instantly; the choice is persisted to `settings.json` and restored on next launch.

To set it as the boot default **without** the UI, edit the settings file and
restart:

1. Open `~/Library/Application Support/BarPrompter/settings.json`.
2. Set the theme key:
   ```json
   { "theme": "macse" }
   ```
3. Restart the app (see §7 for the exact launchd sequence).

To **modify** the skin (developer setup):

1. Edit `themes.py` — the strings live in `THEMES["macse"]`, the CSS in `CSS_THEMES["macse"]`.
2. Save, then **kill-and-restart the app** via launchd (mandatory — see §7). Source edits do not take effect in the running process otherwise.
3. Confirm `/tmp/barprompter.err.log` is empty after restart.

---

## 4. Usage Instructions

### Switching to MacSE at runtime

1. Open the Console.
2. Click the skin `<select>` (top-left, inside the `b1` sidebar block).
3. Pick **MacSE**. Behind the scenes this calls `changeTheme("macse")` in the WebView, which:
   - sets `document.body.className = "theme-macse"` (flips every scoped CSS rule), and
   - posts `{action: "theme_changed", theme: "macse"}` back to Python, which persists it and refreshes the menu-bar glyphs/labels.

### Switching from the menu bar

1. Click the menu-bar glyph (MacSE idle glyph is **❖**).
2. Open the **Visual skin** submenu.
3. Select **MacSE** (the active skin is marked).

### Reading the menu-bar state glyph

The single menu-bar character reflects app state under MacSE:

- **❖** — idle / standby
- **▥** — busy / refining
- **✓** — done / acknowledged

---

## 5. Complete Reference

A skin is **three coupled tables** in `themes.py` plus **two registration
points** in `console_window.py`. Below is every field MacSE defines or touches.

### 5.1 Registration (required, structural)

| Item | Type | Required | Description | Value for MacSE |
|---|---|---|---|---|
| `THEME_ORDER` entry | `list[str]` in `themes.py` | Yes | Controls menu order and boot fallback. | `"macse"` appended last |
| Skin `<select>` `<option>` | HTML in `console_window.py` | Yes | The in-Console dropdown choice. | `<option value="macse">MacSE</option>` |
| `applyTheme` `known` array | JS array in `console_window.py` | Yes | Whitelist; unknown names fall back to `lcars`. | `"macse"` added |
| `DEFAULT_THEME` | `str` | No | Boot default if settings absent, and the fallback target for `t()`. | `"macse"` (MacSE is the default theme) |

> **Important:** all three of `THEME_ORDER`, the `<option>`, and the `known`
> array must list `"macse"` or the skin will be partially wired (e.g., reachable
> from the menu but not the dropdown, or silently coerced to LCARS).

### 5.2 String table — `THEMES["macse"]`

All values are `str`. The lookup helper `t(theme, key, default="")` falls back to
the default theme (`DEFAULT_THEME`) for any **missing or empty** key. MacSE is
now `DEFAULT_THEME`, so a missing MacSE key resolves to MacSE itself — i.e. to
the empty default — rather than borrowing another skin's phrasing. Fill every
key you care about. Key groups:

| Key group | Count | Required | Description | MacSE values (examples) |
|---|---|---|---|---|
| `name` | 1 | Yes | Display name in menus. | `MacSE` |
| `glyph_idle` / `glyph_busy` / `glyph_ok` | 3 | Yes | Menu-bar state glyphs. Keep ≤ 2 chars. | `❖` / `▥` / `✓` |
| `window_title` | 1 | Yes | NSWindow title fallback. | `Prompt Archive` |
| `date_label` | 1 | Yes (may be `""`) | Prefix before the `YY.MM.DD` stamp. **Read raw, not via `t()`**, so `""` stays empty. | `Modified` |
| `div_comm` / `div_archive` / `div_system` | 3 | Recommended | Menu section-divider labels. Keep short. | `— File —` / `— Archive —` / `— Special —` |
| `quit` | 1 | Recommended | Quit menu-item text. | `Shut Down` |
| `notif_*` | 14 | Recommended | Notification titles. | e.g. `notif_fault` → `Sorry, a System Error Occurred` |
| `msg_*` | 6 | Recommended | Notification subtitles/messages. | e.g. `msg_busy` → `The application is busy…` |
| `dlg_*` | ~16 | Recommended | Dialog titles + bodies (paired, e.g. `dlg_save_title` + `dlg_save_msg`). | e.g. `dlg_help_title` → `About BarPrompter` |
| `btn_*` | 11 | Recommended | Button labels. | e.g. `btn_discard` → `Don't Save`, `btn_engage` → `OK` |

> **Default value rule:** `t()` falls back to `DEFAULT_THEME` for a missing key.
> Since MacSE *is* `DEFAULT_THEME`, a missing MacSE key has no other skin to
> borrow from and resolves to the empty default — so fill every key you need.

> **Separate from this table:** the refine **toast HUD** colors/font live in
> `HUD_PALETTES["macse"]` (a `{bg, fg, accent, ok, fault, font}` dict), not in
> `THEMES`. MacSE's is 1-bit: `bg` white, everything else black ink, `font`
> `Geneva`. See [skins.md → Toast HUD palette](skins.md#toast-hud-palette-hud_palettes).

### 5.3 CSS table — `CSS_THEMES["macse"]`

A raw CSS string **appended** after the base stylesheet. **Every rule must be
scoped to `body.theme-macse`.** Key declarations:

| Token / selector | Type | Description | Value |
|---|---|---|---|
| `--ink` | CSS custom property | Foreground color | `#000` |
| `--paper` | CSS custom property | Background color | `#fff` |
| `--chicago` | CSS custom property | Chrome/title/button font stack | `'Chicago', 'ChicagoFLF', 'Geneva', …` |
| `--geneva` | CSS custom property | Label/list font stack | `'Geneva', 'Helvetica Neue', …` |
| `--mono` | CSS custom property | Prompt-body font stack | `'Monaco', 'JetBrains Mono', 'Menlo', monospace` |
| `--font` | CSS custom property | Overrides the base default font | `var(--chicago)` |
| `@import` | At-rule | Fetches Chicago web font | `url('https://fonts.cdnfonts.com/css/chicago')` |
| `body.theme-macse` background | Property | 50%-gray desktop dither | two 45° `linear-gradient`s at `background-size: 2px 2px`, second offset `1px 1px` |
| `.panel-head` / `.creator-head` / `.modal-head` | Selectors | Striped Mac title bar | `repeating-linear-gradient(to bottom, #000 0, #000 1px, #fff 1px, #fff 3px)` |
| `::before` on title rows | Pseudo-element | Square close box | `11×11px`, `1px solid #000`, white fill |
| `.pill` / `.copy-mini` / `.hk-tab` | Selectors | Rounded-rect push buttons | `border-radius: 9px`, invert on `:hover` |
| Primary `.pill` (first in footer, modal footer) | Selector | Default-button ring | `box-shadow: 0 0 0 1px #fff, 0 0 0 3px #000` |
| `body.theme-macse *` resets | Universal | Force flat, period look | `border-radius: 0`, `text-transform: none`, `text-shadow: none`, `letter-spacing: 0` |
| `-webkit-font-smoothing` | Property | Crisp bitmap rendering | `none` |
| `@keyframes macse-flash` | At-rule | Copy-confirmation flash | quick invert via `steps(2)` |

> **Scope rule:** an unscoped rule (e.g. just `.pill { … }`) would leak into
> **every** skin. The base stylesheet in `console_window.py` is the only place
> cross-skin structural CSS belongs.

---

## 6. Example

**Goal:** make MacSE the active skin from a clean state and verify it renders.

1. Set the persisted theme. Edit `~/Library/Application Support/BarPrompter/settings.json`
   so the `theme` key reads `macse`:
   ```json
   {
     "theme": "macse",
     "provider": "bedrock",
     "model": "claude-sonnet-4-5-20250929"
   }
   ```

2. Restart the app and open the Console:
   ```bash
   launchctl unload ~/Library/LaunchAgents/com.barprompter.plist
   sleep 1
   rm -f /tmp/barprompter.err.log
   launchctl load ~/Library/LaunchAgents/com.barprompter.plist
   sleep 3
   launchctl list | grep barprompter
   touch "$HOME/Library/Application Support/BarPrompter/triggers/open-console"
   ```

3. **Expected output:**
   - `launchctl list | grep barprompter` prints a line like `4413   0   com.barprompter` (a PID, exit code `0`).
   - `/tmp/barprompter.err.log` is empty (no import/attribute errors).
   - The Console opens as a **white window on a 50%-gray dithered desktop**, with a **striped title bar and a square close box**, the header reading `PROMPT ARCHIVE` in **Chicago** with a `Modified YY.MM.DD` date badge, folder rows in **Geneva**, and prompt bodies in **Monaco**. Hovering a folder or button **inverts it to white-on-black**.
   - The menu-bar glyph is **❖**.

---

## 7. Error Handling & Troubleshooting

| Symptom | Cause | Solution |
|---|---|---|
| Skin not in the dropdown, but is in the menu (or vice-versa) | Missing one of the three registration points | Confirm `"macse"` is in `THEME_ORDER` (`themes.py`), the `<option>` (`console_window.py`), **and** the `applyTheme` `known` array. |
| Picking MacSE shows LCARS instead | `"macse"` absent from the `known` array → coerced to `lcars` | Add `"macse"` to `const known = [...]` in `console_window.py`. |
| A string renders empty / blank where you expected text | That key is missing or empty in `THEMES["macse"]`. Since MacSE *is* `DEFAULT_THEME`, `t()` has no other skin to borrow from and resolves to the empty default. | Add the missing key to `THEMES["macse"]`. Note `date_label` is read **raw**, not via `t()`. |
| Text renders in Helvetica/Geneva, not Chicago | Chicago web font (cdnfonts) failed to load — offline, or the CDN is unreachable | Expected graceful fallback (`--chicago` stack degrades to Geneva → Helvetica Neue). Restore network and reload to get true Chicago; the skin remains 1-bit and legible regardless. |
| Edits to `themes.py` / `console_window.py` have no effect | The launchd process is still running old source | **Kill-and-restart is mandatory.** Run the `launchctl unload … load` sequence in §6 step 2. |
| App fails to start after an edit; menu glyph missing | Python import/attribute error (e.g. a CSS string syntax slip, unterminated raw string) | Read `/tmp/barprompter.err.log` verbatim — it names the failing line. Fix, then restart. A non-empty err log after restart means the change failed. |
| `osascript … not allowed assistive access (-25211)` when scripting the window | AppleScript lacks Accessibility permission | Not a skin bug. Bring the window forward manually, or grant the terminal Accessibility access in System Settings → Privacy. |
| Some control still looks LCARS-colored (orange/rounded) | A selector wasn't overridden in `CSS_THEMES["macse"]`, so base LCARS CSS shows through | Add a `body.theme-macse <selector> { … }` rule. The modals and inline rename editor are the easiest to miss. |

---

## 8. Edge Cases & Limitations

- **Online dependency for one font.** Only **Chicago** is remote; **Geneva** and **Monaco** are local macOS fonts. With no network on first paint, Chicago silently falls back. The skin never depends on color, so degradation is cosmetic only.
- **No accent color = inversion is the only highlight.** Because the palette is exactly two colors, every selected/hover/active state is rendered by swapping to black-on-white. There is no third state to express "selected **and** hovered" differently — they look identical by design.
- **Dither is resolution-dependent.** The 50%-gray desktop is a `2px` checkerboard. On non-Retina displays or at heavy browser zoom it can shimmer (moiré). This is faithful to the era but is a rendering artifact, not a bug.
- **`-webkit-font-smoothing: none` is WebKit-specific.** The Console is a `WKWebView`, so this is fine in-app; the same CSS viewed in a non-WebKit browser would antialias and look softer.
- **Glyph width.** Menu-bar glyphs are kept to single characters (`❖`, `▥`, `✓`) to avoid menu-bar layout wobble; substituting wider/emoji glyphs may shift the bar.
- **Strings fall back, CSS does not.** A missing string key falls back to `DEFAULT_THEME` — and since MacSE *is* the default, that just yields the empty default rather than another skin's phrasing. A missing CSS override, by contrast, degrades to the **LCARS-derived base visuals** (orange, rounded), which breaks the 1-bit illusion. When extending the skin, every new Console element needs a `body.theme-macse` rule.
- **Skin switching is in-place, not a reload.** Switching to/from MacSE only swaps the `body` class and re-reads string tables — no WebView rebuild. Any state that lives purely in the DOM (an open modal, an in-progress inline edit) persists across the switch and simply repaints.
- **Scope discipline is load-bearing.** Any MacSE rule accidentally left unscoped (without `body.theme-macse`) will bleed into LCARS/NES/BBS/Dark/Light. There is no automated guard; correctness depends on the scoping convention.

---

## See also

- [`skins.md`](skins.md) — the skin system overview and how to add a skin
- [`library.md`](library.md) — how the Console WebView is structured (what your CSS targets)
- [`../USAGE.md`](../USAGE.md) — end-user reference
