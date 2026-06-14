# BarPrompter — project rules for Claude

## Always kill-and-restart after changes

After **any** edit to `prompt_refiner.py`, `console_window.py`, `themes.py`, or any other Python source in this project, immediately kill and restart the running app via launchd. Do not wait to be asked.

```bash
launchctl unload ~/Library/LaunchAgents/com.barprompter.plist 2>&1
sleep 1
rm -f /tmp/barprompter.err.log
launchctl load ~/Library/LaunchAgents/com.barprompter.plist
sleep 3
launchctl list | grep barprompter
cat /tmp/barprompter.err.log 2>/dev/null | tail -20
```

Why: the app runs as a persistent menu-bar process under launchd. Source edits don't take effect until the process is restarted, and silent failures (import errors, attribute errors) only surface in the stderr log — the user can't see them otherwise. Verifying the restart succeeded (PID present, stderr empty) is part of the change.

If the stderr log is non-empty after restart, the change failed — fix it before reporting done.

## Useful paths

- Source: `/Users/cclayton/dev/ExternalGH/BarPrompter/`
- Venv:   `/Users/cclayton/dev/ExternalGH/BarPrompter/.venv/bin/python`
- Plist:  `~/Library/LaunchAgents/com.barprompter.plist`
- Data:   `~/Library/Application Support/BarPrompter/` (favorites.json, settings.json, triggers/)
- Logs:   `/tmp/barprompter.out.log`, `/tmp/barprompter.err.log`
