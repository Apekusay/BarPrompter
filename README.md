# BarPrompter — Mac Menu Bar Prompt Library

A lightweight Mac menu bar app that **refines your rough prompts** using your choice of LLM, and doubles as a **personal prompt library** with categories, hotkeys, and a full-screen browser Console (skinnable — the default look is a 1-bit Classic Mac Finder). Works system-wide — any app, any window.

Type a rough prompt anywhere, copy it, and one click later you've got a clean, actionable prompt back on your clipboard.

---

## Quick start

```bash
pip install rumps pyperclip anthropic openai keyring pyobjc-framework-WebKit
python3 prompt_refiner.py
```

A small glyph (e.g. **❖**) appears in your menu bar. On first launch, BarPrompter immediately prompts for the active provider's credentials; Cancel dismisses the prompt and the app stays idle until you trigger a refine and retry.

> macOS may ask for **Notifications** permission on first launch — allow it so error toasts can reach you.

---

## How a refine works

1. Copy your rough prompt (`⌘C`) — from any app
2. Click the menu bar glyph → **"Refine copied prompt ▸"** and pick a **refiner** (the **✓** one is the default)
3. A themed **toast** appears top-right: *Refining…* while the model works, then *Refined — paste with ⌘V* when done
4. Paste (`⌘V`) — the refined prompt is on your clipboard

The completion toast carries an inline **＋ Save to Archive** button. Click it to file the refine in your **Prompt Archive** with an auto-generated title and category — no dialog. Ignore it and the toast auto-dismisses.

A **refiner** is a named system prompt that controls *how* your text is rewritten — "make it concise," "turn it into documentation," "draft a PRD," etc. BarPrompter ships with **General Refiner** (the default), **Documentation**, and **PRD/ERD**, and you can add your own. For a throwaway instruction, **Refine copied prompt ▸ Custom…** takes a one-off prompt (used verbatim, never saved). See [`docs/refiners.md`](docs/refiners.md).

---

## Picking a model

BarPrompter supports four provider backends. Pick one from the **AI Model** submenu — credentials are prompted on first use and stored per-provider in the macOS Keychain.

| Provider | Models | Credentials needed |
|---|---|---|
| **Bedrock Proxy (Anthropic)** | Claude Sonnet 4.5, Opus 4.8, Haiku 4.5 | Proxy base URL + bearer token |
| **Anthropic API (direct)** | Claude Opus/Sonnet/Haiku 4.5 | `sk-ant-…` API key |
| **DeepSeek** | `deepseek-chat`, `deepseek-reasoner` | DeepSeek API key |
| **Generic OpenAI-compatible** | gpt-4o / gpt-4.1 (and any compatible endpoint) | Base URL + API key |

Switching providers is one click — the active provider is marked with **●** and the active model with **✓**. Each provider has its own **"Reset … credentials…"** entry inside its submenu.

See [`USAGE.md`](USAGE.md#providers--models) for the full provider matrix, including how to point the generic OpenAI client at a local Ollama or LM Studio.

---

## The prompt library

Every saved prompt lives under `~/Library/Application Support/BarPrompter/favorites.json` and is browsable three ways:

- **Menu bar → Prompts ▸** — fast keyboard-driven submenus, grouped by category
- **Open Console** — the full-screen Console (Classic Mac Finder under the default MacSE skin) with filter, load, clone, edit, rename, move, delete
- **Edit archive (TextEdit)…** — raw JSON, then **Re-sync archive** to reload without restarting

You can also create prompts from scratch (**Create new prompt…**) and manage categories (**Manage categories…**, which opens the Console's category manager to add, rename, or delete them).

**Clips** are a separate, friction-free snippet store: **Quick Save ▸ Clip** (or **SAVE CLIP** in the Clipboard Editor) stashes a text blob with no title or category. Browse them via **Menu bar → Clips ▸** or the **✂ CLIPS** button in the Console sidebar. Promote any clip to a full prompt later if you change your mind.

---

## Visual themes

Seven themes ship in the box, all switchable from the **Visual skin** menu:

- **MacSE** — 1-bit black & white Classic Mac Finder (default)
- **TANDY** — Tandy DeskMate EGA GUI shell
- **LCARS** — Star Trek: TNG bridge ops
- **NES** — 8-bit pixel CRT
- **BBS** — green-on-black phosphor terminal
- **Dark** — modern minimal dark
- **Light** — modern minimal light

Themes change every label, glyph, divider, and dialog button — not just the colors.

---

## Hotkeys (system-wide)

BarPrompter has a built-in **Hotkey Manager**: assign global key combos to any menu command, any saved prompt, or any clip. Press the combo from any app and BarPrompter fires — refine your clipboard, paste a prompt, open the library, anything you can do from the menu.

- **Menu bar → Hotkeys → Hotkey Manager…** — pick a target, press your combo, save.
- **Press-to-record capture** — no typing "cmd+shift+R", just press the keys.
- **Collision detection** — warns if the combo already binds another action or is a common system shortcut.
- **Menu bar → Hotkeys → Hotkeys: ON / OFF** — single toggle to suspend everything (e.g. during a meeting where the combos conflict).

Bindings persist in `~/Library/Application Support/BarPrompter/hotkeys.json`.

**Trigger-file fallback** still works for power users with Raycast/Karabiner/Hammerspoon setups:

```bash
touch ~/Library/Application\ Support/BarPrompter/triggers/refine
touch ~/Library/Application\ Support/BarPrompter/triggers/save        # Quick Save → Prompt
touch ~/Library/Application\ Support/BarPrompter/triggers/save-clip   # Quick Save → Clip
touch ~/Library/Application\ Support/BarPrompter/triggers/open-console
touch ~/Library/Application\ Support/BarPrompter/triggers/create-prompt
```

See [`USAGE.md`](USAGE.md#hotkeys) for the full reference.

---

## Run at login

To start BarPrompter automatically at login, drop a launch agent at `~/Library/LaunchAgents/com.barprompter.plist`. See [`USAGE.md`](USAGE.md#run-at-login) for the full plist template and `launchctl` commands.

---

## Documentation

- **[USAGE.md](USAGE.md)** — end-user reference: setup, every menu item, file layout, troubleshooting
- **[docs/menu.md](docs/menu.md)** — every menu bar option and submenu, what each one does
- **[docs/refiners.md](docs/refiners.md)** — named refiners: data model, the Refine submenu, the Console Refiners view, seed set
- **[docs/skins.md](docs/skins.md)** — the visual theme system: how skins are structured, how to add one
- **[docs/macse-skin.md](docs/macse-skin.md)** — deep dive on the MacSE (Classic Mac) skin: reference, examples, troubleshooting
- **[docs/library.md](docs/library.md)** — the prompt library: data model, save flow, Console window, JSON editing
- **[docs/providers.md](docs/providers.md)** — multi-provider model selection: Bedrock, Anthropic, DeepSeek, OpenAI-compatible
- **[CLAUDE.md](CLAUDE.md)** — project conventions for AI-assisted edits

---

## Cost

Refines are tiny (~200 tokens). At Anthropic Sonnet 4.5 rates ($3/M in, $15/M out), 100 refines/day costs about $0.05. DeepSeek is roughly an order of magnitude cheaper. Local models via the OpenAI-compatible provider are free.

---

## Requirements

- macOS
- Python 3.x
- At least one provider's credentials (Bedrock proxy, Anthropic API, DeepSeek, or any OpenAI-compatible endpoint)

---

## Issues & contributions

Bugs, feature requests, PRs welcome at [github.com/Apekusay/BarPrompter](https://github.com/Apekusay/BarPrompter).

## License

MIT — free to use, modify, and share. Credit appreciated.

## Screenshots

![Menu bar](screenshots/menu_bar.jpg)
![Before and after](screenshots/before_after.jpg)
