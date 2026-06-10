# BarPrompter — Mac Menu Bar Prompt Refiner

A lightweight Mac menu bar app that refines your rough prompts using Claude (Anthropic). Works system-wide — any app, any window, not just your browser. Type garbage, get back a clear, actionable prompt instantly.

## How it works

1. Type your rough prompt anywhere (Claude Desktop, VS Code, Notion, Slack, anywhere)
2. Select it and copy — `⌘C`
3. Click **✦** in the menu bar
4. Click **"Refine copied prompt"**
5. Watch the icon change: **✦ → ⟳ → ✓**
6. Paste the refined prompt — `⌘V`
7. Want it even sharper? Click **"Refine again"** for another pass!

---

## Setup

**1. Install dependencies**
```bash
pip install rumps pyperclip anthropic keyring pyobjc-framework-WebKit
```

**2. Run the app — it'll prompt you for credentials on first launch**

BarPrompter stores your Bedrock proxy URL and bearer token securely in the **macOS Keychain** (service name: `BarPrompter`). On first launch, two dialogs will pop up to collect them; subsequent launches load silently.

To update credentials later, click the **✦** menu and choose **"Reset credentials…"**.

Optional: override the model with the `BARPROMPTER_MODEL` env var.

**3. Run the app**
```bash
cd /path/to/BarPrompter
python3 prompt_refiner.py
```

A **✦** icon appears in your menu bar (top right). That's it.

> **Note:** On first run, macOS may ask for **Notifications** permission — allow it so the app can alert you of errors.

---

## Visual indicator

The menu bar icon tells you what's happening at a glance:

| Icon | Meaning |
|------|---------|
| ✦ | Ready |
| ⟳ | Refining your prompt… |
| ✓ | Done — paste with ⌘V |

---

## Refine again

Not happy with the first result? Click **"Refine again"** to run another pass on the refined prompt. Each pass makes it sharper and more precise.

Simple prompts usually peak at pass 2. Complex prompts (technical specs, creative briefs) can improve through 3-4 passes.

---

## Favorites — your prompt library

BarPrompter doubles as a memory of your best prompts.

**Save:**
- After every refine, you'll be asked **"Save to favorites?"** — click Save to keep it.
- Or use **"Save current clipboard"** anytime to save whatever's currently on the clipboard.

When you save, Claude generates a short title (5–8 words) so the entry is easy to recognize later. Titling falls back to the first line of the body if the API call fails.

**Browse and copy:**
- Click **✦ → Favorites ▸** for a submenu of saved prompts (newest first).
- Click any item to copy its body to the clipboard. ✓ flashes, then ⌘V to paste.

**LCARS Library window:**
- **"Open LCARS Library…"** opens a full-color LCARS interface (orange elbow, color sidebar, panel cards) showing every saved prompt with **COPY / RENAME / EXPAND / DELETE** controls and a live filter box. Inspired by the Star Trek: TNG bridge ops display.

**Edit raw JSON:**
- **"Edit archive (TextEdit)…"** opens `favorites.json` in TextEdit. Save the file, then click **"Re-sync archive"** to pick up the changes (no need to relaunch the app).

**Storage location:** `~/Library/Application Support/BarPrompter/favorites.json` — plain JSON, easy to back up or sync. If the file ever becomes malformed, BarPrompter quarantines it as `favorites.corrupt.json` and starts fresh rather than crashing.

---

## Why BarPrompter?

Unlike browser extensions that only work inside Chrome or Safari, BarPrompter works **everywhere on your Mac** — any app, any window, any context. It lives quietly in your menu bar and is always one click away.

---

## Cost

Using Claude Sonnet 4.6 at $3/M input + $15/M output tokens:
- Each refinement ≈ 200 tokens total
- 100 refinements/day ≈ $0.05/day
- Negligible for personal use

If you're signed in via `ant auth login` on a Claude subscription, refinements are covered by your plan.

---

## Run at login (optional)

To have BarPrompter start automatically when you log in:

**1. Find your Python path:**
```bash
which python3
```

**2. Create the launch agent** (replace both placeholders below):
```bash
mkdir -p ~/Library/LaunchAgents

cat > ~/Library/LaunchAgents/com.barprompter.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.barprompter</string>
    <key>ProgramArguments</key>
    <array>
        <string>/YOUR/PYTHON/PATH</string>
        <string>/YOUR/PATH/TO/prompt_refiner.py</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
</dict>
</plist>
EOF
```

Replace:
- `/YOUR/PYTHON/PATH` with the output of `which python3`
- `/YOUR/PATH/TO/prompt_refiner.py` with the full path to your file

> **No env vars needed** — credentials live in the Keychain, which is accessible to your user session at login.

**3. Load it:**
```bash
launchctl load ~/Library/LaunchAgents/com.barprompter.plist
```

> **Note:** On first login launch, macOS will ask for **Local folder access** and **Input Monitoring** permissions — allow both.

---

## Requirements

- macOS
- Python 3.x
- Anthropic API key, or Bedrock proxy credentials

---

## Issues & contributions

Found a bug or want to improve BarPrompter? Open an issue or submit a pull request on [GitHub](https://github.com/Apekusay/BarPrompter).

---

## License

MIT — free to use, modify, and share. Credit appreciated!

## Screenshots

![Menu bar](screenshots/menu_bar.jpg)
![Before and after](screenshots/before_after.jpg)
