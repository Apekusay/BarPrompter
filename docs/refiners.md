# BarPrompter — Refiners

A **refiner** is a named system prompt that controls *how* your rough text gets rewritten. Instead of one fixed "make this clearer" instruction, BarPrompter keeps a set of refiners — each a persona with its own rewrite goal — and you pick which one to apply. This doc covers the data model, the menu and Console surfaces, the shipped seed set, and where the logic lives in source.

## Contents

- [Mental model](#mental-model)
- [Data model](#data-model)
- [Files on disk](#files-on-disk)
- [The default refiner](#the-default-refiner)
- [Shipped seed refiners](#shipped-seed-refiners)
- [Menu bar submenu](#menu-bar-submenu)
- [Custom refine](#custom-refine)
- [Console: the Refiners view](#console-the-refiners-view)
- [The builder panel](#the-builder-panel)
- [Invariants](#invariants)
- [Manual JSON editing](#manual-json-editing)
- [Corruption recovery](#corruption-recovery)
- [Behind the scenes](#behind-the-scenes)

---

## Mental model

A refine is a single round-trip to your active model: your copied text goes in as the **user** message, a refiner's `body` goes in as the **system** message, and the model's reply lands back on your clipboard. Before refiners existed there was one hard-coded system prompt. Now that prompt is just the **default** refiner, and you can add as many specialists as you like — "make this concise," "turn this into documentation," "draft a PRD," and so on.

A refiner is **two fields**:

| Field | Role |
|---|---|
| **Role** | The name. Shown as the menu leaf label and the Console list title. |
| **Body** | The verbatim system prompt sent to the model. |

There's no templating or composition — the `body` is sent exactly as written. The model still only sees your clipboard text as input; the `body` shapes the rewrite.

---

## Data model

Refiners live in `~/Library/Application Support/BarPrompter/refiners.json`:

```json
{
  "refiners": [
    {
      "id": "a1b2c3…",
      "role": "General Refiner",
      "body": "You are a prompt engineer. The user gives you a rough prompt…",
      "default": true,
      "created_at": "2026-06-11T16:40:00+00:00",
      "updated_at": "2026-06-11T16:40:00+00:00"
    }
  ]
}
```

| Key | Meaning |
|---|---|
| `id` | Stable hex UUID; used by the Console to target edit/delete/set-default. |
| `role` | Display name (menu leaf + list title). Must be non-empty. |
| `body` | The system prompt. Must be non-empty. |
| `default` | Exactly one refiner has `true` (see [Invariants](#invariants)). |
| `created_at` / `updated_at` | ISO-8601 UTC timestamps. |

---

## Files on disk

| Path | Purpose |
|---|---|
| `…/BarPrompter/refiners.json` | The refiner set |
| `…/BarPrompter/refiners.corrupt.json` | Quarantined copy if the JSON fails to parse on load |

The file is written **lazily** — on first run nothing is on disk; the seed set lives in memory and is written the first time you change anything (add / edit / delete / set-default). This matches `favorites.json` and `clips.json`.

---

## The default refiner

One refiner is always the default, marked with a **✓** in the menu and a **DEFAULT** badge in the Console. The default is what runs for every refine entry point *except* picking a specific leaf from the submenu:

- the **bare refine hotkey** (Hotkey Manager → `Refine copied prompt`)
- the **`refine` trigger file**
- the Console **Clipboard Editor → REFINE** button
- the Creator panel **REFINE** button
- the per-prompt inline **Edit panel → REFINE** button

Picking a leaf under **Refine copied prompt ▸** runs *that* refiner regardless of which is default.

---

## Shipped seed refiners

A fresh install (and a corrupt-file reseed) writes three refiners, with **General Refiner** as the default:

| Role | What its body asks the model to produce |
|---|---|
| **General Refiner** | The original behavior — rewrite the rough prompt to be clear, specific, and actionable; reply with only the refined prompt. |
| **Documentation** | Reshape the prompt into one that produces technical docs — overview, prerequisites, step-by-step usage, a full parameter/API reference, a worked example, and edge cases; plain language, code fenced. |
| **PRD/ERD** | Reshape the prompt into one that produces a Product Requirements Document and/or an Entity-Relationship Diagram — problem/goals, personas, scope, functional + non-functional requirements, user stories with acceptance criteria, metrics; and for the ERD, entities/attributes/keys/cardinality as a Mermaid `erDiagram`. |

> The Documentation and PRD/ERD bodies are **meta-prompts**: they rewrite your copied text into a *better prompt* for that deliverable, not the deliverable itself. Edit the bodies in the Console if you'd rather they produce the artifact directly.

The seed set is defined in `prompt_refiner.py` (`SEED_REFINERS`), so it ships with the code — new installs get all three without needing a bundled JSON file.

---

## Menu bar submenu

**Refine copied prompt ▸** is a submenu with one leaf per refiner, the default prefixed with **✓**, followed by a divider, a **Custom…** entry, and **Manage refiners…**:

```
Refine copied prompt ▸
   ✓ General Refiner
     Documentation
     PRD/ERD
   ──────────────
   Custom…
   Manage refiners…
```

Clicking a leaf reads the clipboard, refines it with that refiner, and writes the result back to the clipboard — paste with `⌘V`. A themed toast (top-right) tracks the call: *Refining…* while it runs, then *Refined — paste with ⌘V* with an inline **＋ Save to Archive** button. Guards: empty clipboard → fault toast, no call; a refine already running → "Transmission in progress" notification, no second call; missing credentials → the provider credential prompt.

**Custom…** is a one-off escape hatch (see [Custom refine](#custom-refine)).

**Manage refiners…** opens the Console straight to the Refiners view.

---

## Custom refine

**Refine copied prompt ▸ Custom…** lets you refine with a throwaway instruction without creating a saved refiner first. It pops a native text dialog; what you type becomes the system prompt for a single refine of the clipboard. From there it's an ordinary refine — same toast (*Refining · Custom…* → *Refined — paste with ⌘V*), same inline Save, same busy/empty/credential guards.

It differs from a saved refiner in three ways:

- **Verbatim.** Your text is sent as the system prompt *exactly as typed* — no "Reply with ONLY the refined prompt" guard is appended. If you want paste-ready output, say so in your instruction.
- **One-shot.** The box is always blank; nothing is remembered between uses.
- **Ephemeral.** Nothing is written to `refiners.json` — there's no save-as-refiner step. To make an instruction reusable, create a refiner the normal way.

Under the hood it reuses the same `_run(refiner=…)` path as a menu leaf, handing it a synthetic `{"role": "Custom", "body": <your text>}` — which is why the HUD label reads *Custom* and the body flows straight through as the system message. It **is** bindable as a hotkey target (**Refine: Custom prompt…**), which simply re-opens the dialog; it is **not** exposed as a trigger file (the `refine` trigger intentionally uses the default refiner).

---

## Console: the Refiners view

The sidebar **⌬ REFINERS** button (below **✂ CLIPS**) opens a list of every refiner, sorted default-first then alphabetically. Each row shows the role, a **✓ DEFAULT** badge on the default, and per-row controls:

| Button | Effect |
|---|---|
| **(row click)** | Expands the row to show the full body. |
| **CLONE** | Duplicates the refiner as "… (COPY)"; the copy is never the default. |
| **EDIT** | Opens the builder pre-filled with that refiner. |
| **SET DEFAULT** | Makes this refiner the default (hidden on the one that already is). |
| **DELETE** | Removes it (with a confirm). Blocked if it's the last refiner. |

A **＋ NEW REFINER** button at the top opens the builder empty.

---

## The builder panel

A two-field editor (cloned from the prompt Creator):

| Field | Notes |
|---|---|
| **ROLE** | The menu/list name. |
| **BODY** | The system prompt. |

**COMMIT** saves (create or update), **CLEAR** blanks the fields, **CANCEL** returns to the list. Both fields are required; empty values are rejected client-side.

---

## Invariants

Enforced in `_normalize_refiners()` on every load and save:

- **Exactly one default.** If none is flagged, the first wins; if several are, only the first is kept.
- **Never empty.** If the list would become empty, a single **General Refiner** (the original `SYSTEM_PROMPT`) is reseeded. This is the only place the single-refiner fallback applies — deleting every refiner in the UI restores *one* General, not the full three-item seed set, since intentionally clearing the list shouldn't silently repopulate it.
- **No blank roles.** Entries with an empty `role` are dropped.

---

## Manual JSON editing

There's no "edit in TextEdit" menu entry for refiners (unlike the archive), but the file is plain JSON — edit `refiners.json` directly while the app is stopped, then relaunch. On load the file is normalized (single default, no blank roles), so minor inconsistencies self-heal. Keep at least one entry with a non-empty `role` and `body`.

---

## Corruption recovery

If `refiners.json` fails to parse on startup, it's renamed to `refiners.corrupt.json`, a fault notification fires, and the in-memory set reseeds to the full three-item shipped set. Salvage anything you want from the `.corrupt` copy and paste it back into a fresh `refiners.json`.

---

## Behind the scenes

Source map in `prompt_refiner.py`:

| Concern | Symbol |
|---|---|
| Seed set (shipped defaults) | `SEED_REFINERS`, `_seed_refiners()` |
| Single-refiner fallback | `SEED_REFINER_ROLE`, `SYSTEM_PROMPT`, `_seed_refiner()` |
| Load / save / normalize | `load_refiners`, `save_refiners`, `_normalize_refiners` |
| Active-set state + persistence | `self._refiners`, `_default_refiner`, `_persist_refiners` |
| The refine call | `refine(text, refiner=…)`, `_run(refiner=…)` |
| Custom refine (one-off) | `refine_custom` (synthetic `{"role": "Custom", "body": …}` → `_run`) |
| Menu submenu | `_rebuild_refine_menu`, `_make_refine_callback` |
| Console payload | `_library_payload` (adds `refiners`) |
| Bridge handlers | `refiner_save`, `refiner_delete`, `refiner_set_default` in `_handle_console_message` |
| Open the view | `manage_refiners` → `show(open_refiners=True)` |

In `console_window.py`: the **⌬ REFINERS** sidebar button, `openRefinersView` / `renderRefiners`, the `refiner-builder` panel and `startRefiner` / `commitRefiner` / `refinerSetDefault` / `refinerDelete`, and the `REFINERS` global populated by `consoleLoad`.

See also: [menu.md](menu.md) for the full menu map, [library.md](library.md) for the prompt archive, [providers.md](providers.md) for model selection.
