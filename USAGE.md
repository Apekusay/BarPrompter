# BarPrompter — User Guide

Full reference for every feature. For a 30-second overview, see [README.md](README.md).

## Contents

- [Installation](#installation)
- [First launch](#first-launch)
- [Refining prompts](#refining-prompts)
  - [Refiners](#refiners)
- [Providers & models](#providers--models)
- [The prompt archive](#the-prompt-archive)
- [Console window](#console-window)
- [Categories](#categories)
- [Themes](#themes)
- [Hotkeys](#hotkeys)
- [Run at login](#run-at-login)
- [File layout](#file-layout)
- [Troubleshooting](#troubleshooting)

---

## Installation

```bash
pip install rumps pyperclip anthropic openai keyring pyobjc-framework-WebKit truststore
```

| Package | Purpose |
|---|---|
| `rumps` | Menu bar app framework |
| `pyperclip` | Clipboard read/write |
| `anthropic` | Claude API + Bedrock proxy support |
| `openai` | DeepSeek + generic OpenAI-compatible providers |
| `keyring` | macOS Keychain access for credentials |
| `pyobjc-framework-WebKit` | Console window (HTML/CSS UI) |
| `truststore` | Use the macOS system trust store for TLS — needed for Bedrock proxies that present an internal CA chain |

`openai` is only loaded if you actually pick an OpenAI-compatible provider, so it's safe to skip if you only ever use Anthropic. `truststore` is loaded at startup if present and silently skipped if not — install it only if your Bedrock proxy uses an internal CA.

Run with:
```bash
cd /path/to/BarPrompter
python3 prompt_refiner.py
```

A small glyph appears in your menu bar (top right). Glyph shape depends on your theme.

---

## First launch

The app starts with no credentials. On first launch it immediately prompts for the active provider's credentials (a sequence of dialogs, one per credential field). Hitting Cancel on any of them aborts — the app then stays idle, and the credential prompt fires again the next time you trigger a feature that needs the model.

Credentials are stored in the macOS Keychain under service `BarPrompter`, namespaced per provider (e.g. `bedrock.base_url`, `anthropic.api_key`). You can audit or delete them via Keychain Access.app.

If you previously used an older single-provider build, your old `bedrock_base_url` / `bedrock_auth_token` Keychain entries are migrated to the new namespaced keys automatically on first launch — nothing to do.

---

## Refining prompts

A "refine" is a single round-trip to your selected model: your copied text is the input, and a **refiner** — a named system prompt — controls how it's rewritten. The model replies with **only** the refined text, which lands back on your clipboard.

### One-shot refine

1. Copy any text (`⌘C`)
2. Menu bar → **Refine copied prompt ▸** → pick a refiner (the **✓** one is the default)
3. A themed **toast** appears top-right and shows *Refining…*, then morphs to *Refined — paste with ⌘V* (the busy glyph flips back to idle in parallel)
4. `⌘V` — the refined prompt is on your clipboard

### Refiners

**Refine copied prompt** is a submenu — one entry per refiner. A refiner is just a Role (the name you see) and a Body (the system prompt sent to the model). BarPrompter ships with three:

- **General Refiner** (default) — clear, specific, actionable rewrite
- **Documentation** — reshapes your text into a prompt for technical docs
- **PRD/ERD** — reshapes it into a prompt for a Product Requirements Doc and/or an Entity-Relationship Diagram

Manage them from the same submenu's **Manage refiners…** entry (or the **⌬ REFINERS** button in the Console sidebar): add your own, clone or edit bodies, or change which one is the default. The default is what the refine **hotkey**, the `refine` **trigger file**, and the Console **REFINE** buttons use.

For a throwaway instruction you don't want to save, use **Refine copied prompt ▸ Custom…**: type the instruction in the dialog and it's used **verbatim** as the system prompt for that one refine. It's one-shot (always blank) and never persisted — for anything reusable, make a refiner.

For the full reference — data model, seed set, invariants — see [docs/refiners.md](docs/refiners.md).

> To iterate, refine again on the result that's already on your clipboard: open the submenu and pick a refiner a second time. Each pass tightens the prompt — simple asks usually peak at pass 2, complex briefs often improve through 3–4.

### Saving a refine

When a refine completes, the toast offers an inline **＋ Save to Archive** button (alongside **Dismiss**). Click it and the app files the result with no dialog: it calls the model twice more — once for a 5–8 word title, once for a category — and commits, auto-accepting the suggested category. The toast reports *Archiving…* then *Archived ▸ {category}*. If you don't click, the toast auto-dismisses and nothing is saved.

If a title or category call fails, the app falls back to the first line of the body and the **General** bucket — refining itself never blocks on these auxiliary calls.

> To confirm or edit the category before committing, save through the Console instead (a prompt's **SAVE TO LIBRARY** shows the editable category dialog). The toast's Save is the no-friction path.

---

## Providers & models

The **AI Model** menu lists every provider and its models. Active provider is marked **●**, active model **✓**. Click any model to switch — credentials for that provider are prompted on first use only.

### Bedrock Proxy (Anthropic)

For users behind an internal Anthropic-on-Bedrock proxy. Requires:
- **Base URL** (e.g. `https://bedrock-proxy.internal.example.com`)
- **Bearer token**

Models: Sonnet 4.5, Opus 4.8, Haiku 4.5 — `claude-sonnet-4-5-20250929`, `claude-opus-4-8`, `claude-haiku-4-5-20251001` (plain alias IDs the proxy resolves; no `anthropic.` prefix or `-v1:0` suffix).

### Anthropic API (direct)

Standard `api.anthropic.com` endpoint. Requires only:
- **API key** (`sk-ant-…`)

Models: `claude-opus-4-5`, `claude-sonnet-4-5`, `claude-haiku-4-5`.

### DeepSeek

DeepSeek's hosted API at `api.deepseek.com`. Requires:
- **API key**

Models: `deepseek-chat`, `deepseek-reasoner`. Significantly cheaper than Claude.

### Generic OpenAI-compatible

Catch-all for anything that speaks the OpenAI Chat Completions wire format. Works with:

- **OpenAI** — base URL `https://api.openai.com/v1`, your `sk-…` key
- **Ollama** — base URL `http://localhost:11434/v1`, any non-empty key (e.g. `ollama`)
- **LM Studio** — base URL `http://localhost:1234/v1`, key `lm-studio`
- **OpenRouter, Together, Groq, Fireworks, Mistral, …** — base URL + key from the provider

Default models in the menu are GPT-4o / 4.1 variants. To use a different model name, pick the closest entry and the provider you talk to determines what's actually accepted — model strings are passed through verbatim.

### Resetting / rotating credentials

Each provider's submenu ends with **"Reset … credentials…"**. That re-prompts for the fields and overwrites the Keychain entries. The top-level **Reset access codes…** menu item resets the *currently active* provider only.

---

## The prompt archive

Anything saved goes into `favorites.json` as a list of `{id, title, body, category, created_at}`. Three entry points:

### Menu bar submenu

**Prompts ▸** lists categories, then prompts within each, newest first. Clicking a prompt copies its body to the clipboard and flashes the done glyph.

### Save flows

- **Refine → ＋ Save to Archive** — the inline button on the refine completion toast; auto-titles and auto-accepts the suggested category, no dialog
- **Quick Save ▸ Prompt** — saves the clipboard as a prompt with an auto-generated title and auto-accepted category, no dialog (falls back to **General** if the category call fails)
- **Quick Save ▸ Clip** — saves the clipboard verbatim as a clip (no title, no category, no LLM)
- **Create new prompt…** — opens a dialog to type a fresh prompt body, then runs the same titling/categorizing flow

### Editing

- **Edit archive (TextEdit)…** opens `favorites.json` in TextEdit. Save the file, then click **Re-sync archive** to pick up the changes — no app restart needed.
- The Console window has inline **CLONE** / **EDIT** / **DELETE** controls per entry.

If `favorites.json` ever becomes malformed, BarPrompter renames it to `favorites.corrupt.json` and starts fresh rather than crashing. You can recover by copy-pasting the readable parts back into a new `favorites.json` and clicking **Re-sync archive**.

---

## Console window

**Open Console** opens the Console — a full-color WebKit window that, under its default LCARS skin, is styled after the Star Trek: TNG bridge interface — orange elbow, color-banded sidebar, panel cards. Each panel has:

- **LOAD** — push the body to clipboard
- **CLONE** — duplicate the prompt (titled "… (COPY)") in the same category
- **EDIT** — edit title and body in place (with an inline **REFINE** button that runs the body through the default refiner)
- **MOVE** — change the prompt's category
- **DELETE** — remove from archive
- **Filter box** — live substring filter across titles and bodies

The window also re-renders when you change theme — every skin restyles the same Console.

---

## Clips

A **clip** is a text snippet with no title and no category — saved in `clips.json` next to `favorites.json`. Use clips for "I just want to stash this somewhere" without going through the prompt save flow.

- **Save**: **Menu bar → Quick Save ▸ Clip** stashes the current clipboard instantly; **Menu bar → Open Clipboard As ▸ Clip** to review/edit the text first, then click **SAVE CLIP**; or the **＋ NEW CLIP** button in the Console clips view to type one directly.
- **Browse**: **Menu bar → Clips ▸** (click an item to copy), or the **✂ CLIPS** button in the Console sidebar.
- **Load / Clone / Edit / Promote / Delete**: from the Console's clips view. **PROMOTE** runs the auto-title + auto-categorize flow and turns the clip into a full prompt.

See [docs/library.md](docs/library.md#clips--frictionless-snippets) for the data model.

---

## Categories

Categories are free-text tags. Defaults to **General** if you skip the picker.

**Menu bar → Manage categories…** opens the Console's category manager, where you can:

- **Add** an empty category (so it shows up in suggestion dropdowns even before any prompt uses it)
- **Rename** a category — every prompt with the old name is updated
- **Delete** a category — its prompts move to **General**

The model gets a list of your existing categories every time it's asked to suggest one, so it'll prefer reusing a category over inventing a new one. The refine toast's Save auto-accepts that suggestion; to override it before committing, save through the Console's **SAVE TO LIBRARY**, which shows the editable category dialog.

---

## Themes

**Visual skin** menu. Seven themes:

| Theme | Vibe | Glyph (idle) |
|---|---|---|
| **MacSE** | 1-bit B&W Classic Mac Finder (default) | ❖ |
| **TANDY** | Tandy DeskMate EGA GUI shell | ▒ |
| **LCARS** | Star Trek: TNG bridge ops | ◣ |
| **NES** | 8-bit pixel / CRT | ★ |
| **BBS** | Green phosphor terminal | ▓ |
| **Dark** | Modern minimal dark | ● |
| **Light** | Modern minimal light | ○ |

Switching themes updates: menu bar glyphs (idle/busy/done), every menu label that has a thematic equivalent, dialog titles and button labels, the Console window CSS, and both the window title bar and the Console's in-window header (each skin has its own title — e.g. *The Macintosh™ Prompter*, *Prompt Lair BBS*).

The theme choice persists across launches in `settings.json`.

---

## Hotkeys

BarPrompter has two hotkey paths: a built-in **Hotkey Manager** (recommended) and a **trigger-file** watcher for users wiring up external tools like Raycast or Karabiner.

### Hotkey Manager (in-app)

**Menu bar → Hotkeys → Hotkey Manager…** opens the manager inside the Console. It has three tabs:

| Tab | Targets |
|---|---|
| **MENU** | Refine copied prompt, Refine: Custom prompt…, Quick Save: Prompt, Quick Save: Clip, Open Console, Create new prompt, Ask a quick question, Open Clipboard As: Prompt, Open Clipboard As: Clip, Manage categories, Manage clips, Re-sync archive |
| **PROMPTS** | Every saved prompt — pressing the combo copies the body to the clipboard |
| **CLIPS** | Every saved clip — pressing the combo copies the body to the clipboard |

To bind a combo:
1. Pick a target in the left list.
2. Click the **CAPTURE** box and press your combo (must include at least one modifier — ⌘/⌥/⌃/⇧).
3. The combo appears in the box; if it collides with another binding or a common system shortcut, you'll see a warning.
4. Press **SAVE**.

To remove a binding, select the target and press **UNBIND**. **UNBIND ALL** clears every binding at once.

The **HOTKEYS: ON / OFF** button at the top of the manager (also surfaced as **Menu bar → Hotkeys → Hotkeys: ON / Hotkeys: OFF**) suspends every binding without losing the config — handy in meetings or while playing games where your combos conflict.

Bindings persist at `~/Library/Application Support/BarPrompter/hotkeys.json`. Annotated combos appear next to their menu items so you don't have to memorize them.

Under the hood, BarPrompter registers each combo via Carbon `RegisterEventHotKey`, the same API used by Alfred and Hammerspoon — no Accessibility or Input Monitoring permission required.

### Trigger files (external)

For external tools, BarPrompter also watches a folder every 500ms for "trigger files." Any tool that can `touch` a file can drive BarPrompter.

### Available triggers

| Trigger file | Action |
|---|---|
| `triggers/refine` | Run **Refine copied prompt** |
| `triggers/save` | Run **Quick Save ▸ Prompt** |
| `triggers/save-clip` | Run **Quick Save ▸ Clip** |
| `triggers/open-console` | Open the Console window |
| `triggers/create-prompt` | Open the **Create new prompt…** dialog |

Trigger files are deleted as soon as they're processed.

### Wiring up shortcuts

**Raycast** (Script Command): create a shell script command:
```bash
#!/bin/bash
touch "$HOME/Library/Application Support/BarPrompter/triggers/refine"
```
Assign a hotkey in Raycast preferences.

**Karabiner-Elements**: bind a complex modification to `shell_command`:
```json
{
  "shell_command": "touch \"$HOME/Library/Application Support/BarPrompter/triggers/refine\""
}
```

**BetterTouchTool**: action **Execute Shell Script / Task**, with the same `touch` command.

**Hammerspoon**: in `init.lua`,
```lua
hs.hotkey.bind({"cmd","alt"}, "R", function()
  os.execute("touch ~/Library/Application\\ Support/BarPrompter/triggers/refine")
end)
```

The same pattern works for any of the four trigger files. The full text is also available inside the app under **Hotkey setup…**.

---

## Run at login

Create `~/Library/LaunchAgents/com.barprompter.plist`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.barprompter</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/python3</string>
        <string>/path/to/BarPrompter/prompt_refiner.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/barprompter.out.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/barprompter.err.log</string>
</dict>
</plist>
```

- Replace the python path with `which python3`
- Replace the script path with the absolute path to `prompt_refiner.py`
- If you use a venv, point at `<venv>/bin/python` directly — venvs aren't activated for launchd processes

Load it:
```bash
launchctl load ~/Library/LaunchAgents/com.barprompter.plist
```

To restart after edits:
```bash
launchctl unload ~/Library/LaunchAgents/com.barprompter.plist
launchctl load ~/Library/LaunchAgents/com.barprompter.plist
```

Stderr lands in `/tmp/barprompter.err.log` — your first stop when something silently breaks.

> On first login launch, macOS may ask for **Notifications** and (depending on your hotkey tools) **Input Monitoring** — allow both.

---

## File layout

| Path | Purpose |
|---|---|
| `~/Library/Application Support/BarPrompter/favorites.json` | The prompt archive (titles, bodies, categories) |
| `~/Library/Application Support/BarPrompter/refiners.json` | Named refiners (role + system-prompt body); see [docs/refiners.md](docs/refiners.md) |
| `~/Library/Application Support/BarPrompter/settings.json` | Active theme, provider, model |
| `~/Library/Application Support/BarPrompter/triggers/` | Watched folder for hotkey trigger files |
| `~/Library/Application Support/BarPrompter/favorites.corrupt.json` | Quarantined favorites if JSON parse fails |
| Keychain → `BarPrompter` service | All provider credentials |

All app state is plain text or Keychain — easy to back up, sync (with caution for `favorites.json`), and inspect.

---

## Troubleshooting

**Menu bar glyph never appears.**
Check `/tmp/barprompter.err.log` if running under launchd, or stderr in your terminal otherwise. Most common cause: missing dependency (`rumps`, `pyobjc-framework-WebKit`).

**"Client init failed" notification on switching provider.**
The OpenAI-compatible providers raise this if `pip install openai` hasn't been run. Install it and switch provider again.

**Refine never returns / busy glyph stuck.**
Wrong credentials or unreachable provider endpoint. Open the provider's submenu → **Reset … credentials…** to re-enter. For Bedrock proxies, double-check the bearer token isn't expired.

**Refine toast never appears.**
The toast is a floating panel in the top-right corner. If it doesn't show, check `/tmp/barprompter.err.log` for an AppKit error from `hud.py`. The toast is independent of macOS Notification Center permissions — error *notifications* still need that permission, but the toast doesn't.

**Triggers not firing.**
The triggers folder is created on first launch. If you `touch` a file before BarPrompter has run once, the folder won't exist. Run the app, then try again. Files are deleted ~500ms after creation; if a file persists, the app isn't running or its trigger watcher crashed (check stderr).

**Console window is blank.**
Most often a missing `pyobjc-framework-WebKit`. Install it and reopen the window.

**`favorites.json` was renamed to `favorites.corrupt.json`.**
JSON parse failure on startup. Open both files in a text editor, copy salvageable entries from the corrupt file into a new `favorites.json` matching the original schema, then **Re-sync archive**.

**I want to wipe everything and start over.**
```bash
rm -rf ~/Library/Application\ Support/BarPrompter/
# Then in Keychain Access, search "BarPrompter" and delete all matching items.
```

---

## See also

- [README.md](README.md) — overview and quick start
- [CLAUDE.md](CLAUDE.md) — conventions for AI-assisted code edits
