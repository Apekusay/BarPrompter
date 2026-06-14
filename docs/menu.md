# BarPrompter — Menu Reference

Every menu item, what it does, and where the work happens. Labels shown here are the **functional names** — the actual displayed text changes per-theme (e.g. LCARS may render `Refine copied prompt` as-is, while the BBS skin draws different chrome around it). Functionality is identical across themes.

The menu is organized into three sections by disabled-divider labels: **COMM**, **ARCHIVE**, and **SYSTEM**.

---

## Status glyph (the menu bar icon itself)

The clickable glyph in the menu bar is a state indicator, not a button label.

| State | Meaning |
|---|---|
| `glyph_idle` (e.g. `◣`) | Standby — ready for a refine |
| `glyph_busy` | A refine, title, or category call is in flight |
| `glyph_ok` | Last operation succeeded; reverts to idle after ~2.5s |

Glyphs are theme-defined; each of the seven skins (MacSE, TANDY, LCARS, NES, BBS, Dark, Light) ships distinct icons.

For a refine, a themed **toast HUD** (a floating panel, top-right) complements the glyph with explicit text — *Refining…*, *Refined — paste with ⌘V* (plus an inline Save button), or a fault message — and auto-dismisses. Its colors and font come from a per-theme palette (`themes.HUD_PALETTES`); see [skins.md](skins.md).

---

## COMM section

### Open Clipboard As ▸  *(submenu)*

Opens the Console with the current clipboard loaded into an editing surface — for when you want to *review or modify* before saving (unlike **Quick Save**, which is automatic). Two leaves pick the surface:

| Leaf | Opens |
|---|---|
| **Prompt** | The **New Prompt editor** (Creator) with the clipboard pre-filled in the body. You type a **title**, pick a **category**, and **COMMIT** — the full, considered prompt surface. **IMPROVE** runs the body through the refine pipeline; **CLEAR** / **CANCEL** as usual. |
| **Clip** | The body-only **Clipboard Editor** panel. |

#### Clipboard Editor (the Clip leaf) — footer actions

| Button | Effect |
|---|---|
| **COPY TO CLIPBOARD** | Writes the (edited) text back to the clipboard. Header flashes "COPIED" and a notification fires. |
| **REFINE** | Sends the panel contents to the active model with the standard refine system prompt; the result replaces the textarea on return. Buttons disable while busy; header shows "REFINING…". |
| **SAVE CLIP** | Persists the textarea contents as a *clip* (a `{id, body, created_at}` snippet — no title, no category) in `clips.json`. No LLM call, no dialog. |
| **SAVE TO LIBRARY** | Closes the editor and hands off to the standard prompt save flow (auto-title + auto-categorize + commit dialog). |
| **CLOSE** | Dismisses the panel without changing the clipboard. |

Single surface for the common loop "tweak this clipboard text → maybe refine it → maybe save it → paste it." No round-trip through native dialogs; the same WebView handles everything. If the Console isn't open yet, it opens with the chosen surface pre-launched.

Both leaves are bindable as global hotkeys (Hotkey Manager → MENU tab → **Open Clipboard As: Prompt** / **Open Clipboard As: Clip**).

Implementation: the **Prompt** leaf reuses the `creator` panel (now accepting a pre-fill body via `startCreate(prefillBody)`); the **Clip** leaf opens the `clip-editor` sibling panel, with bridge actions `clip_write` / `clip_refine` / `clip_save` / `clip_save_clip`. Refine runs on a worker thread and pushes the result back via `applyRefinement`. The Console clips view also has a standalone `clip-builder` panel (＋ NEW CLIP → `clip_create`) for typing a clip from scratch.

### Refine copied prompt ▸  *(submenu)*

A submenu with one leaf per **refiner** (a named system prompt), the default prefixed with **✓**, then a divider, a **Custom…** entry, and **Manage refiners…**. Clicking a leaf reads the clipboard, sends it to the active model with *that refiner's* body as the system message, and writes the result back to the clipboard.

A themed toast (top-right floating panel) tracks the call: *Refining · {refiner}…* while it runs, then morphs in place to *Refined — paste with ⌘V*.

- If the clipboard is empty → fault toast, no model call.
- If a refine is already running → notification "Transmission in progress," no second call.
- If credentials for the active provider aren't on file → walks you through the provider's credential prompts (see [providers.md](providers.md)). Cancelling aborts the refine.
- The completion toast carries an inline **＋ Save to Archive** button. Clicking it kicks off the auto-title + auto-categorize flow (toast shows *Archiving…* → *Archived ▸ {category}*); if untouched the toast auto-dismisses and nothing is saved.

**Custom…** pops a native dialog for a one-off instruction and refines the clipboard with it — used **verbatim** as the system prompt (no reply-only guard appended), one-shot (always blank), and never saved. Same toast and guards as a normal refine. Bindable as a global hotkey (Hotkey Manager → MENU tab → **Refine: Custom prompt…**), which re-opens the dialog; not exposed as a trigger file. Full reference: [refiners.md → Custom refine](refiners.md#custom-refine).

**Manage refiners…** opens the Console straight to the Refiners view (sidebar **⌬ REFINERS**), where you create / edit / delete refiners and set the default. The **default** refiner is the one used by the refine hotkey, the `refine` trigger file, and the Console **REFINE** / **IMPROVE** buttons. Full reference: [refiners.md](refiners.md).

### Quick Save ▸  *(submenu)*

Automatic, no-dialog saves of the current clipboard. Two leaves:

| Leaf | Effect |
|---|---|
| **Prompt** | Saves the clipboard verbatim as a new prompt in `favorites.json`. Auto-generates a 5–8 word title and **auto-accepts the model's suggested category — no dialog**. If the category call fails or returns empty it falls back to **General**. Two LLM calls (title + category); needs provider credentials. |
| **Clip** | Saves the clipboard verbatim as a *clip* (`{id, body, created_at}` — no title, no category) in `clips.json`. No LLM call, no dialog — instant. |

"Quick" means *automatic* — Prompt still does the title/category work behind the scenes, it just doesn't interrupt you. If the auto-picked category is wrong, fix it later via **MOVE** in the Console.

Useful for snapshotting prompts you wrote yourself, found online, or pasted from another tool. Both leaves are bindable as global hotkeys (Hotkey Manager → MENU tab → **Quick Save: Prompt** / **Quick Save: Clip**) and via trigger files (`save` / `save-clip`).

> Contrast with the Clipboard Editor's **SAVE TO LIBRARY** button, which *does* show the editable category dialog. Quick Save is the no-friction path; the editor is the considered one.

---

## ARCHIVE section

The archive is the prompt library — a flat list of `{id, title, body, category, created_at}` records persisted to `~/Library/Application Support/BarPrompter/favorites.json`. See [library.md](library.md) for the data model.

### Prompts ▸  *(submenu)*

Read-only browse view of every saved prompt, grouped by category. Each category sub-submenu is labeled `Category [NN]` (count, zero-padded). Items inside are listed newest-first as `NN ▸ Title`.

**Clicking any item copies its body to the clipboard** and flashes the "ok" glyph. The submenu closes immediately.

The archive menu rebuilds on every change (save / rename / move / delete / category edit / re-sync).

### Clips ▸  *(submenu)*

Quick-access list of every saved clip (small text snippets — no title, no category). Items are listed newest-first as `NN ▸ <first 60 chars of body>` (single-line, ellipsized). Stored in `~/Library/Application Support/BarPrompter/clips.json`.

**Clicking any item copies its body to the clipboard.** Below the items: **Manage clips…** opens the Console with the **CLIPS** view active.

Clips are saved by **Quick Save ▸ Clip**, the **SAVE CLIP** button in the Clipboard Editor (see [Open Clipboard As](#open-clipboard-as--submenu)), or the **＋ NEW CLIP** button in the Console clips view. They never get auto-titled or auto-categorized — promote a clip to a full prompt from the Console window's clip view if you want that.

### Open Console

Opens the full WebKit archive window. See [library.md § The Console window](library.md#the-console-window) for layout and the LOAD / CLONE / EDIT / RENAME / MOVE / DELETE actions inside.

The window is a single shared instance — re-opening doesn't spawn a new window, it just brings the existing one to front and re-syncs.

This entry is pinned to the very top of the menu (above the COMM divider) since it's the primary way into the app.

### Create new prompt…

Opens the Console window and immediately fires its **New Prompt** editor modal. Type a title, body, and pick a category — saves directly without an LLM round-trip (no auto-title, no auto-categorize).

The form has four buttons in the foot row:

| Button | Effect |
|---|---|
| **COMMIT** | Validates title + body, sends `create` to the host, closes the form. |
| **IMPROVE** | Sends the body through the same refine pipeline used for clipboard refines; the result replaces the body field. Buttons disable while busy; label shows "IMPROVING…". |
| **CLEAR** | Empties title, category, and body fields and refocuses title. |
| **CANCEL** | Dismisses without saving. |

Equivalent to opening the library and clicking the "+ NEW PROMPT" pill, but skips a click.

### Ask a quick question…

Opens the Console straight to the **Quick Q&A** view — a one-shot "ask the model a question and read the answer in-app" surface, separate from the refine/archive flow. Type a question, pick a provider/model from the view's own `<select>`, and the answer renders inline.

- Uses the `QUICK_QUESTION_PROMPT` system prompt ("a helpful, concise assistant… answer directly, no preamble"), **not** a refiner — the result is an answer, not a rewritten prompt, and is **not** copied to the clipboard or saved anywhere.
- The view's model picker can target **any** provider/model for this single question **without** changing your global **AI Model** selection; a separate client is built/cached per provider for these one-offs.
- If a refine or other call is already in flight, the question is rejected with a "Busy" message rather than queued.

Reachable both from this menu item and the **❓ QUICK Q&A** button in the Console sidebar. Implementation: `ask_quick_question` → `show(open_quick_question=True)`; the `quick_question` bridge action runs `call_chat` on a worker thread and pushes the answer back via `push_quick_answer`.

### Manage categories…

Opens the Console straight to its **Manage Categories** view, where categories are edited with real UI rather than a text-command dialog:

| Action | Effect |
|---|---|
| **Add** | Type a name in the add row — creates an empty category that appears in the **Prompts** submenu and the Console sidebar even with zero prompts in it |
| **Rename** | Inline rename — every prompt with the old name is updated |
| **Delete** | Removes the category; every prompt in it moves to **General** |

The same view is reachable from the Console sidebar's **⚙ MANAGE CATEGORIES** button.

### Edit archive (TextEdit)…

> **Location:** lives under the **Advanced ▸** submenu in the SYSTEM section (alongside **Re-sync archive** and **Reset access codes…**), not as a top-level item.

Opens `favorites.json` in TextEdit. Edit by hand, save the file, then run **Re-sync archive** to load the changes.

If the file doesn't exist yet, it's written first so TextEdit has something to open. See [library.md § Manual JSON editing](library.md#manual-json-editing) for the schema and rules of thumb.

### Re-sync archive

> **Location:** lives under the **Advanced ▸** submenu in the SYSTEM section, not as a top-level item.

Re-reads `favorites.json` and refreshes:

- The **Prompts** submenu
- Any open Console window

No app restart needed. If the file **fails to parse**, the corrupt copy is quarantined to `favorites.corrupt.json` and an empty archive is loaded — but note a valid-JSON file with the wrong top-level key (`items` instead of `favorites`) reads as empty *without* quarantine. See [library.md § Corruption recovery](library.md#corruption-recovery).

---

## SYSTEM section

### Visual skin ▸  *(submenu)*

Lists every theme defined in `themes.py`. The active theme is marked with **✓**.

Switching a theme:

- Updates the menu bar glyph and divider labels.
- Updates every dialog button label (Commit / Cancel / Got it / etc.).
- Pushes the new theme to the Console window if it's open (live, no reload needed).
- Persists to `settings.json`.

See [skins.md](skins.md) for what a theme actually controls.

### AI Model ▸  *(submenu)*

Two-level submenu: provider → model.

**Top level** — one entry per provider (Bedrock Proxy, Anthropic API, DeepSeek, Generic OpenAI-compatible). The active provider is marked with **●**.

**Per-provider sub-submenu** contains:

- One entry per model in that provider's list. The active model is marked with **✓**.
- A separator.
- **Reset \<Provider\> credentials…** — re-prompts the provider's credential fields and overwrites the Keychain entries.

Clicking a model:

- Switches the active provider + model.
- Invalidates the cached client if the provider changed (next refine builds a fresh one).
- Persists to `settings.json`.
- Fires a notification confirming the switch.

If you click a model belonging to a provider you've never authenticated, **the credential prompt fires the next time you refine, not on the model click itself.**

See [providers.md](providers.md) for the credential model and what each provider needs.

### Hotkeys ▸  *(submenu)*

The SYSTEM section groups the two hotkey controls under a **Hotkeys ▸** submenu:

- **Hotkey Manager…** (below)
- **Hotkeys: ON / Hotkeys: OFF** (below)

#### Hotkey Manager…

Opens the Console window on the in-app **Hotkey Manager** panel — assign global key combos to menu commands, prompts, or clips. Press-to-record capture; collision detection against existing bindings and common macOS shortcuts. Bindings persist in `hotkeys.json` and are registered with the OS via Carbon `RegisterEventHotKey` (no Accessibility permission needed).

See [USAGE.md → Hotkeys](../USAGE.md#hotkeys) for the full walk-through.

#### Hotkeys: ON / Hotkeys: OFF

Toggle that suspends every registered hotkey without losing the config. The label flips to reflect the current state. Persists across launches. (Second entry in the **Hotkeys ▸** submenu.)

### Trigger-file fallback

For users wiring up Raycast / Karabiner / Hammerspoon / Alfred, BarPrompter also watches `~/Library/Application Support/BarPrompter/triggers/` every 500ms. Creating a file with one of these names fires the action and the file is immediately deleted:

| Trigger filename | Action |
|---|---|
| `refine` | Refine the clipboard with the **default** refiner |
| `save` | Same as **Quick Save ▸ Prompt** |
| `save-clip` | Same as **Quick Save ▸ Clip** |
| `open-console` | Same as **Open Console** |
| `create-prompt` | Same as **Create new prompt…** |

Test from terminal: `touch ~/Library/Application\ Support/BarPrompter/triggers/open-console`.

### Advanced ▸  *(submenu)*

The SYSTEM section also groups three power-user items under an **Advanced ▸** submenu:

- **Edit archive (TextEdit)…** (described in the ARCHIVE section above)
- **Re-sync archive** (described in the ARCHIVE section above)
- **Reset access codes…** (below)

#### Reset access codes…

Re-runs the credential prompt for the **currently active provider only**. Equivalent to **AI Model → \<active provider\> → Reset … credentials…** but one click closer.

If the prompt is cancelled, nothing changes.

### Operations briefing

Opens the Console and pops the **Operations Briefing** help modal — a scrollable walkthrough of the 30-second loop, refiners, prompts vs. clips, the Console itself, hotkeys, and the status glyphs. The hotkeys section is live: it lists your current bindings (or says none are bound). The same modal is reachable from the **❔ HELP** button at the bottom of the Console sidebar. This doc is the deeper version.

---

## Quit

Standard `rumps.quit_application` — exits the menu bar process. To prevent it from auto-relaunching, also unload the launchd agent (see [`../CLAUDE.md`](../CLAUDE.md)).

---

## Behind the scenes — handler map

For anyone reading the source, here's where each menu item's logic lives in `prompt_refiner.py`:

| Menu item | Method | Notes |
|---|---|---|
| Open Clipboard As ▸ Prompt | `open_clipboard_as_prompt` → `show(auto_create, create_text=…)` | Creator pre-filled with clipboard body |
| Open Clipboard As ▸ Clip | `open_clipboard_as_clip` → `show(auto_edit_clip, clip_text=…)` | Body-only Clipboard Editor |
| Refine copied prompt ▸ \<refiner\> | `_make_refine_callback` → `_run(refiner=…)` | Closure per refiner; threaded; sets busy/ok glyph and drives the toast HUD (running → saveable). Inline **Save** → `_save_favorite_async(auto=True, hud=True)`. Bare hotkey/trigger → `refine_prompt` → `_run` with the default |
| Refine copied prompt ▸ Custom… | `refine_custom` → `_run(refiner={"role":"Custom","body":…})` | Native `rumps.Window` for the instruction; verbatim system prompt; one-shot, not persisted |
| Refine copied prompt ▸ Manage refiners… | `manage_refiners` | Opens Console with `open_refiners=True` |
| Quick Save ▸ Prompt | `save_clipboard` → `_save_favorite_async(auto=True)` | Threaded title/category; no dialog |
| Quick Save ▸ Clip | `save_clipboard_clip` → `_save_clip` | Verbatim to `clips.json`; no LLM |
| Prompts ▸ \<item\> | `_make_copy_callback` | Closure per item |
| Clips ▸ \<item\> | `_make_clip_copy_callback` | Closure per clip; copies body to clipboard |
| Clips ▸ Manage clips… | `manage_clips` | Opens Library with `open_clips=True` |
| Open Console | `open_console` → `ConsoleWindow.show` | Reuses existing window |
| Create new prompt… | `create_prompt` | Opens the Console with `auto_create=True` |
| Ask a quick question… | `ask_quick_question` → `show(open_quick_question=True)` | Quick Q&A view; `quick_question` bridge → `call_chat` on a worker, `push_quick_answer` back. Per-question provider/model override |
| Manage categories… | `manage_categories` | Opens Console with `open_categories=True`; add/rename/delete via `new_category` / `rename_category` / `delete_category` bridge actions |
| Edit archive (TextEdit)… | `manage_favorites` | Shells `open -e` |
| Re-sync archive | `reload_favorites` | Re-reads file, rebuilds menus |
| Visual skin → \<theme\> | `_make_theme_callback` → `_set_theme` | Persists, repaints |
| AI Model → \<provider\> → \<model\> | `_make_model_callback` → `_set_model` | Invalidates client on provider change |
| AI Model → \<provider\> → Reset… | `_make_reset_provider_callback` → `_reset_provider_credentials` | Per-provider Keychain rewrite |
| Hotkey Manager… | `show_hotkeys` | Opens Console with `open_hotkeys=True` |
| Reset access codes… | `reset_credentials` → `_reset_provider_credentials` | Active provider only |
| Operations briefing | `show_help` | Opens Console with `open_help=True` |
| Quit | `rumps.quit_application` | — |

---

## See also

- [library.md](library.md) — what the archive is and how saves work
- [providers.md](providers.md) — credential storage, provider switching
- [skins.md](skins.md) — what "Visual skin" actually changes
- [../USAGE.md](../USAGE.md) — end-user reference (overlap with this doc, written narratively)
