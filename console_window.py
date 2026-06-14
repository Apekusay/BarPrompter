"""
Console window — a real Cocoa NSWindow + WKWebView that renders the prompt
archive. The window itself is skin-agnostic; its default look is the LCARS
skin, and any of the seven skins can repaint it via a body class swap.

Bridge:
  JS → Python:  window.webkit.messageHandlers.console.postMessage({action, id})
  Python → JS:  webview.evaluateJavaScript_completionHandler_(js, None)
"""

import json

from themes import CSS_THEMES, DEFAULT_THEME, THEMES

import objc
from AppKit import (
    NSAlert,
    NSAlertFirstButtonReturn,
    NSApp,
    NSBackingStoreBuffered,
    NSColor,
    NSScreen,
    NSTextField,
    NSWindow,
    NSWindowStyleMaskTitled,
    NSWindowStyleMaskClosable,
    NSWindowStyleMaskMiniaturizable,
    NSWindowStyleMaskResizable,
    NSWindowController,
)
from Foundation import NSMakeRect, NSObject, NSURL
from WebKit import (
    WKWebView,
    WKWebViewConfiguration,
    WKUserContentController,
)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>LCARS // Prompt Archive</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Antonio:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
__THEME_CSS__
:root {
  --black: #000;
  --orange: #ff9933;
  --gold: #ffcc66;
  --tan: #ffcc99;
  --peach: #ff9966;
  --lavender: #cc99cc;
  --violet: #cc99ff;
  --purple: #8b72aa;
  --blue-ice: #99ccff;
  --tomato: #ff5555;
  --white: #f5f6fa;
  --gray: #3f403f;
  --gap: 6px;
  --bar: 32px;
  --side: 175px;
  --elbow: 40px;
  --font: 'Antonio', 'Helvetica Neue', sans-serif;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { height: 100%; }
body {
  font-family: var(--font);
  background: var(--black);
  color: var(--white);
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}
.frame {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: var(--gap);
}

/* ── TOP BAR ── */
.top-bar {
  display: flex;
  gap: var(--gap);
  height: calc(var(--bar) * 2 + var(--gap));
}
.elbow-tl {
  width: var(--side);
  background: var(--orange);
  border-radius: var(--elbow) 0 0 0;
  flex-shrink: 0;
  padding: 8px 16px;
  display: flex;
  align-items: flex-end;
  justify-content: flex-end;
  color: var(--black);
  font-weight: 700;
  font-size: 0.85rem;
  letter-spacing: 0.08em;
}
.bar-top {
  flex: 1;
  display: flex;
  gap: var(--gap);
  align-items: stretch;
}
.bar-top .seg { flex: 1; }
.bar-top .cap { width: 60px; border-radius: 0 20px 20px 0; }
.bar-bottom .seg { flex: 1; }
.bar-bottom .cap { width: 60px; border-radius: 0 20px 20px 0; }
.header-left { display: flex; align-items: center; gap: 16px; }
.header-newprompt { flex-shrink: 0; }
.seg-a { background: var(--orange); }
.seg-b { background: var(--lavender); }
.seg-c { background: var(--blue-ice); }
.seg-d { background: var(--tan); }
.cap   { background: var(--peach); }

/* ── BODY ── */
.body {
  display: flex;
  gap: var(--gap);
  flex: 1;
  margin-top: var(--gap);
  min-height: 0;
}

/* ── SIDEBAR ── */
.sidebar {
  width: var(--side);
  display: flex;
  flex-direction: column;
  gap: var(--gap);
  flex-shrink: 0;
}
.block {
  border-radius: 0 10px 10px 0;
  min-height: 28px;
  padding: 6px 12px;
  color: var(--black);
  font-weight: 700;
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  text-align: right;
  display: flex;
  align-items: center;
  justify-content: flex-end;
}
.b1 { background: var(--orange); flex: 0 0 auto; min-height: 32px; justify-content: space-between; gap: 8px; }
.b2 { background: var(--lavender); flex: 0.6; }
.b3 { background: var(--tan); flex: 0 0 auto; min-height: 64px; }
.b4 { background: var(--blue-ice); flex: 0.6; }
.b5 { background: var(--gold); flex: 1.4; }
.b6 { background: var(--peach); flex: 0.6; }
.bottom-spacer {
  flex: 0.4;
  background: var(--purple);
  border-radius: 0 10px 10px 0;
  border: none;
  cursor: pointer;
  color: var(--white);
  font-family: var(--font);
  font-weight: 700;
  font-size: 0.72rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 6px;
  padding: 6px 12px;
  text-align: right;
  transition: background 0.12s, color 0.12s;
}
.bottom-spacer:hover { background: var(--violet); color: var(--black); }

.cat-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 0 0 auto;
  overflow-y: auto;
  padding-right: 2px;
}
.cat-list::-webkit-scrollbar { width: 6px; }
.cat-list::-webkit-scrollbar-thumb { background: var(--orange); border-radius: 3px; }
.cat-chip {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: var(--blue-ice);
  color: var(--black);
  padding: 5px 10px;
  border-radius: 0 10px 10px 0;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  cursor: pointer;
  border: none;
  text-align: right;
  transition: background 0.12s;
}
.cat-chip:hover { background: var(--white); }
.cat-chip.active { background: var(--gold); }
.cat-chip-count {
  font-size: 0.65rem;
  background: var(--black);
  color: var(--gold);
  padding: 0 6px;
  border-radius: 6px;
  margin-right: 6px;
  font-weight: 600;
}

.cat-actions { display: flex; flex-direction: column; gap: 4px; margin-top: 4px; }
.cat-btn {
  background: var(--violet);
  color: var(--black);
  border: none;
  padding: 6px 10px;
  border-radius: 0 10px 10px 0;
  font-family: var(--font);
  font-weight: 700;
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  cursor: pointer;
  text-align: right;
}
.cat-btn:hover { background: var(--lavender); }
.cat-btn--alt { background: var(--peach); }
.cat-btn--alt:hover { background: var(--gold); }
.cat-btn--hotkey { background: var(--blue-ice); }
.cat-btn--hotkey:hover { background: var(--white); }
.cat-btn--clips { min-height: 64px; }
.cat-btn--refiners { background: var(--peach); }
.cat-btn--refiners:hover { background: var(--gold); }
.cat-btn--active { background: var(--gold); }

/* ── REFINERS VIEW ── */
.refiners-bar {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 12px;
}
.refiner-default-badge {
  background: var(--gold);
  color: var(--black);
  font-weight: 700;
  font-size: 0.62rem;
  letter-spacing: 0.06em;
  padding: 2px 8px;
  border-radius: 8px;
  margin-left: 8px;
}

/* ── HOTKEY MODAL ── */
.modal-backdrop {
  display: none;
  position: fixed; inset: 0;
  background: rgba(0,0,0,0.78);
  z-index: 100;
  align-items: center;
  justify-content: center;
  padding: 24px;
}
.modal-backdrop.open { display: flex; }
.modal {
  background: var(--black);
  border: 2px solid var(--orange);
  border-radius: 0 24px 24px 0;
  width: min(820px, 95%);
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.modal-head {
  background: var(--orange);
  color: var(--black);
  padding: 10px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  font-size: 1.05rem;
}
.modal-body {
  padding: 16px 22px;
  overflow-y: auto;
  color: var(--white);
  line-height: 1.55;
}
.modal-body h3 {
  color: var(--gold);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  font-size: 0.9rem;
  margin: 18px 0 6px;
  border-left: 3px solid var(--lavender);
  padding-left: 8px;
}
.modal-body h3:first-child { margin-top: 0; }
.modal-body ol, .modal-body ul {
  margin: 6px 0 10px 22px;
  font-size: 0.9rem;
}
.modal-body li { margin-bottom: 4px; }
.modal-body li::marker { color: var(--orange); }
.modal-body p { font-size: 0.9rem; margin-bottom: 8px; }
.modal-body code, .modal-body pre {
  font-family: 'JetBrains Mono', 'Menlo', monospace;
  font-size: 0.78rem;
  color: var(--blue-ice);
  background: rgba(85, 102, 255, 0.12);
  padding: 0.1em 0.4em;
  border-radius: 3px;
}
.modal-body pre {
  display: block;
  padding: 10px 14px;
  margin: 6px 0 10px;
  overflow-x: auto;
  white-space: pre;
  border-left: 3px solid var(--orange);
}
.modal-body kbd {
  display: inline-block;
  padding: 1px 6px;
  font-family: var(--font);
  font-size: 0.75rem;
  font-weight: 700;
  color: var(--black);
  background: var(--gold);
  border-radius: 4px;
  margin: 0 1px;
}
.modal-foot {
  display: flex;
  justify-content: flex-end;
  gap: var(--gap);
  padding: 10px 18px;
  background: var(--black);
  border-top: 2px solid var(--orange);
}
.copy-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 4px 0 12px;
}
.copy-row pre { flex: 1; margin: 0; }
.copy-mini {
  background: var(--tan);
  color: var(--black);
  border: none;
  padding: 4px 12px;
  border-radius: 12px;
  font-family: var(--font);
  font-weight: 700;
  font-size: 0.7rem;
  letter-spacing: 0.05em;
  cursor: pointer;
  text-transform: uppercase;
}
.copy-mini:hover { background: var(--gold); }
.copy-mini.flash { background: var(--gold); }

.panel-cat {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--black);
  background: var(--blue-ice);
  padding: 3px 10px;
  border-radius: 9px;
  letter-spacing: 0.05em;
  flex-shrink: 0;
}

.stat {
  background: var(--purple);
  color: var(--white);
  padding: 8px 12px;
  border-radius: 0 10px 10px 0;
  font-size: 0.75rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}
.stat-num { color: var(--gold); font-size: 1.5rem; font-weight: 700; }
.stat--split { display: flex; gap: 10px; }
.stat--split .stat-col { flex: 1; text-align: center; line-height: 1.1; }

/* ── MAIN ── */
.main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overflow: hidden;
}
.header-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid var(--orange);
}
.title {
  font-size: 1.6rem;
  font-weight: 700;
  color: var(--orange);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.subtitle {
  color: var(--blue-ice);
  font-size: 0.85rem;
  letter-spacing: 0.1em;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

#theme-select {
  background: var(--purple);
  color: var(--white);
  border: 2px solid var(--black);
  border-radius: 8px;
  padding: 3px 6px;
  font-family: var(--font);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  cursor: pointer;
  outline: none;
}
#theme-select:hover { border-color: var(--gold); }

.search-row {
  display: flex;
  gap: var(--gap);
  align-items: center;
}
.search-row input {
  flex: 1;
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 16px 16px 0;
  padding: 8px 16px;
  font-family: var(--font);
  font-size: 0.95rem;
  outline: none;
  letter-spacing: 0.04em;
}
.search-row input::placeholder { color: var(--blue-ice); opacity: 0.6; }
.search-row input:focus { border-color: var(--gold); }

.list {
  flex: 1;
  overflow-y: auto;
  padding-right: 4px;
  padding-bottom: 8px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.list::-webkit-scrollbar { width: 8px; }
.list::-webkit-scrollbar-track { background: var(--gray); border-radius: 4px; }
.list::-webkit-scrollbar-thumb { background: var(--orange); border-radius: 4px; }

.empty {
  color: var(--blue-ice);
  text-align: center;
  padding: 4rem 2rem;
  font-size: 0.95rem;
  letter-spacing: 0.05em;
}

/* ── CREATOR PANEL ── */
.creator {
  display: none;
  border: 2px solid var(--gold);
  border-radius: 0 18px 18px 0;
  background: rgba(255, 204, 102, 0.06);
  overflow: hidden;
}
.creator.open { display: block; }
.creator-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 14px 6px 12px;
  background: var(--gold);
  color: var(--black);
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  font-size: 0.95rem;
}
.creator-sd {
  font-size: 0.7rem;
  font-weight: 500;
  background: var(--black);
  color: var(--gold);
  padding: 1px 8px;
  border-radius: 8px;
  letter-spacing: 0.05em;
}
.creator-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px 14px;
}
.creator-body label {
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  color: var(--gold);
  text-transform: uppercase;
}
.creator-body input,
.creator-body textarea {
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 6px 12px;
  font-family: var(--font);
  font-size: 0.95rem;
  outline: none;
  letter-spacing: 0.02em;
  width: 100%;
}
.creator-body textarea {
  font-family: 'JetBrains Mono', 'Menlo', monospace;
  font-size: 0.82rem;
  line-height: 1.45;
  min-height: 200px;
  resize: vertical;
}
.creator-body input:focus,
.creator-body textarea:focus { border-color: var(--gold); }
.creator-body select.qa-model {
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 6px 12px;
  font-family: var(--font);
  font-size: 0.9rem;
  outline: none;
  letter-spacing: 0.02em;
  width: 100%;
  cursor: pointer;
}
.creator-body select.qa-model:focus { border-color: var(--gold); }
#qa-input { min-height: 0; height: 4.4em; }
.creator-foot {
  display: flex;
  gap: var(--gap);
  margin-top: 4px;
}

/* ── CATEGORY MANAGER ── */
.cat-rows {
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 320px;
  overflow-y: auto;
  padding-right: 4px;
}
.cat-rows::-webkit-scrollbar { width: 8px; }
.cat-rows::-webkit-scrollbar-thumb { background: var(--orange); border-radius: 4px; }
.cat-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  background: rgba(255, 153, 51, 0.08);
  border: 1px solid var(--orange);
  border-radius: 0 12px 12px 0;
}
.cat-row.editing { border-color: var(--gold); background: rgba(255, 204, 102, 0.10); }
.cat-row.confirming { border-color: var(--tomato); background: rgba(255, 85, 85, 0.10); }
.cat-row-name {
  flex: 1;
  min-width: 0;
  color: var(--white);
  font-size: 0.9rem;
  letter-spacing: 0.04em;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.cat-row-count {
  background: var(--black);
  color: var(--gold);
  padding: 2px 8px;
  border-radius: 8px;
  font-size: 0.7rem;
  font-weight: 600;
  flex-shrink: 0;
}
.cat-row-actions { display: flex; gap: 6px; flex-shrink: 0; }
.cat-row-actions .pill { padding: 4px 10px; font-size: 0.7rem; min-height: 24px; }
.cat-row-edit {
  flex: 1;
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--gold);
  border-radius: 0 10px 10px 0;
  padding: 4px 10px;
  font-family: var(--font);
  font-size: 0.9rem;
  outline: none;
}
.cat-row-confirm {
  flex: 1;
  color: var(--tomato);
  font-size: 0.78rem;
  letter-spacing: 0.04em;
  font-weight: 600;
}
.cat-add-row {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-top: 8px;
  padding-top: 12px;
  border-top: 1px solid var(--orange);
}
.cat-add-row input {
  flex: 1;
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 6px 12px;
  font-family: var(--font);
  font-size: 0.9rem;
  outline: none;
}
.cat-add-row input:focus { border-color: var(--gold); }

/* ── HOTKEY MANAGER ── */
.hk-tabs {
  display: flex;
  gap: 6px;
  margin-bottom: 4px;
}
.hk-tab {
  flex: 1;
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 6px 10px;
  font-family: var(--font);
  font-size: 0.85rem;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  cursor: pointer;
}
.hk-tab.hk-tab--active {
  background: var(--gold);
  color: var(--black);
  border-color: var(--gold);
}
.hk-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  align-items: start;
}
.hk-list-pane { display: flex; flex-direction: column; gap: 6px; }
.hk-list-pane input {
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 5px 10px;
  font-family: var(--font);
  font-size: 0.85rem;
  outline: none;
}
.hk-list {
  max-height: 360px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding-right: 4px;
}
.hk-list::-webkit-scrollbar { width: 8px; }
.hk-list::-webkit-scrollbar-thumb { background: var(--orange); border-radius: 4px; }
.hk-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  background: rgba(255, 153, 51, 0.08);
  border: 1px solid var(--orange);
  border-radius: 0 12px 12px 0;
  cursor: pointer;
  font-size: 0.85rem;
}
.hk-row:hover { background: rgba(255, 204, 102, 0.14); }
.hk-row--selected { border-color: var(--gold); background: rgba(255, 204, 102, 0.18); }
.hk-row-label { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.hk-row-combo { color: var(--gold); font-weight: 700; letter-spacing: 0.05em; }
.hk-row-unbound { color: var(--blue-ice); opacity: 0.6; }
.hk-empty {
  color: var(--blue-ice);
  text-align: center;
  padding: 1.5rem 0.5rem;
  font-size: 0.85rem;
}
.hk-edit-pane {
  display: flex;
  flex-direction: column;
  gap: 8px;
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 10px 12px;
  background: rgba(255, 153, 51, 0.04);
}
.hk-target, .hk-current {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.78rem;
  letter-spacing: 0.05em;
}
.hk-target-label, .hk-current-label {
  color: var(--gold);
  text-transform: uppercase;
}
.hk-target-name {
  color: var(--white);
  font-weight: 600;
  text-align: right;
  max-width: 70%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.hk-current-combo { color: var(--gold); font-weight: 700; }
.hk-capture {
  border: 2px dashed var(--gold);
  background: var(--black);
  color: var(--gold);
  padding: 18px 12px;
  text-align: center;
  font-size: 1.4rem;
  letter-spacing: 0.08em;
  font-weight: 700;
  cursor: text;
  outline: none;
}
.hk-capture:focus {
  border-style: solid;
  border-color: var(--blue-ice);
  color: var(--blue-ice);
}
.hk-warn {
  min-height: 1.4em;
  color: var(--tomato);
  font-size: 0.78rem;
  letter-spacing: 0.04em;
}
.hk-tip {
  color: var(--blue-ice);
  font-size: 0.72rem;
  letter-spacing: 0.04em;
  opacity: 0.8;
}
.hk-bottom-foot { justify-content: space-between; }
#hk-toggle.hk-toggle--off { background: var(--tomato); color: var(--white); }

/* ── PANEL CARD ── */
.panel {
  border: 2px solid var(--orange);
  border-radius: 0 18px 0 0;
  overflow: hidden;
  background: rgba(255, 153, 51, 0.04);
  flex-shrink: 0;
}
.panel.active { border-color: var(--gold); }
.panel-head {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px 14px;
  background: var(--orange);
  color: var(--black);
  font-weight: 700;
  font-size: 1.05rem;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  cursor: pointer;
  user-select: none;
}
.panel-row {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}
.panel-row--meta { gap: 10px; }
.panel-row--actions { justify-content: flex-start; padding-left: 88px; }
.panel-idx {
  background: var(--black);
  color: var(--gold);
  padding: 3px 11px;
  border-radius: 9px;
  font-size: 0.85rem;
  letter-spacing: 0.06em;
  flex-shrink: 0;
}
.panel-title {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  font-size: 1.1rem;
}
.panel-stardate {
  font-size: 0.78rem;
  font-weight: 500;
  color: var(--black);
  background: var(--gold);
  padding: 3px 10px;
  border-radius: 9px;
  letter-spacing: 0.05em;
  flex-shrink: 0;
}
.panel-body {
  padding: 0 18px;
  font-family: 'JetBrains Mono', 'Menlo', monospace;
  font-size: 0.92rem;
  color: var(--white);
  line-height: 1.55;
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 0;
  overflow: hidden;
  border-top: 0 solid var(--gray);
  background: rgba(0, 0, 0, 0.3);
  transition: max-height 0.25s ease, padding 0.2s ease, border-top-width 0.2s ease;
}
.panel.expanded .panel-body {
  padding: 14px 18px;
  max-height: none;
  overflow-y: visible;
  border-top-width: 1px;
}
.panel-head { transition: background 0.15s ease; }
.panel.expanded .panel-head { background: var(--gold); }
.panel-actions {
  display: flex;
  gap: 6px;
  align-items: center;
  flex-shrink: 0;
}
.panel-head .panel-actions .pill {
  padding: 6px 14px;
  font-size: 0.82rem;
  min-height: 30px;
  border-radius: 15px;
}
.panel-head .expand-chevron {
  display: inline-block;
  transition: transform 0.2s ease;
  font-size: 1rem;
  margin-left: 4px;
  flex-shrink: 0;
}
.panel.expanded .expand-chevron { transform: rotate(90deg); }
.panel.editing { border-color: var(--gold); background: rgba(255, 204, 102, 0.06); }
.panel.editing .panel-body { display: none; }
.panel.editing .panel-foot { display: none; }
.panel-edit {
  display: none;
  flex-direction: column;
  gap: 8px;
  padding: 12px 14px;
  border-top: 1px solid var(--gold);
  background: var(--black);
}
.panel.editing .panel-edit { display: flex; }
.panel-edit label {
  font-size: 0.7rem;
  letter-spacing: 0.06em;
  color: var(--gold);
  text-transform: uppercase;
}
.panel-edit input,
.panel-edit textarea {
  background: var(--gray);
  color: var(--white);
  border: 2px solid var(--orange);
  border-radius: 0 12px 12px 0;
  padding: 6px 12px;
  font-family: var(--font);
  font-size: 0.95rem;
  outline: none;
  letter-spacing: 0.02em;
  width: 100%;
}
.panel-edit textarea {
  font-family: 'JetBrains Mono', 'Menlo', monospace;
  font-size: 0.82rem;
  line-height: 1.45;
  min-height: 200px;
  resize: vertical;
}
.panel-edit input:focus,
.panel-edit textarea:focus { border-color: var(--gold); }
.panel-edit-foot {
  display: flex;
  gap: var(--gap);
  margin-top: 4px;
}
.panel-foot {
  display: flex;
  gap: 8px;
  padding: 14px 14px 16px;
  border-top: 1px solid var(--orange);
  background: var(--black);
  flex-wrap: wrap;
  align-items: center;
  min-height: 56px;
}

.pill {
  font-family: var(--font);
  font-size: 0.78rem;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 8px 16px;
  border: none;
  border-radius: 16px;
  cursor: pointer;
  color: var(--black);
  background: var(--tan);
  transition: background 0.12s, transform 0.08s;
  flex-shrink: 0;
  line-height: 1.3;
  min-height: 30px;
}
.pill:hover { background: var(--gold); transform: scale(1.04); }
.pill--violet { background: var(--violet); }
.pill--violet:hover { background: var(--lavender); }
.pill--blue   { background: var(--blue-ice); }
.pill--blue:hover { background: var(--white); }
.pill--alert  { background: var(--tomato); color: var(--white); }
.pill--alert:hover { background: #ff7777; }
.pill--gold   { background: var(--gold); }
.pill--gold:hover { background: var(--white); }
.pill--clone  { background: var(--peach); }
.pill--clone:hover { background: var(--gold); }

/* ── BOTTOM BAR ── */
.bottom-bar {
  display: flex;
  gap: var(--gap);
  height: calc(var(--bar) + var(--gap));
  margin-top: var(--gap);
}
.elbow-bl {
  width: var(--side);
  background: var(--violet);
  border-radius: 0 0 0 var(--elbow);
  flex-shrink: 0;
  padding: 6px 16px;
  display: flex;
  align-items: flex-start;
  justify-content: flex-end;
  color: var(--black);
  font-weight: 700;
  font-size: 0.75rem;
  letter-spacing: 0.06em;
}
.bar-bottom {
  flex: 1;
  display: flex;
  gap: var(--gap);
}

/* flash effect when copying */
@keyframes flash {
  0%   { box-shadow: 0 0 0 0 rgba(255, 204, 102, 0.7); }
  100% { box-shadow: 0 0 0 16px rgba(255, 204, 102, 0); }
}
.panel.flash { animation: flash 0.6s ease-out; }
</style>
</head>
<body>
<div class="frame">
  <div class="top-bar">
    <div class="elbow-tl">SYS-LCARS 47</div>
    <div class="bar-top">
      <span class="seg seg-a"></span>
      <span class="seg seg-b"></span>
      <span class="seg seg-c"></span>
      <span class="seg seg-d"></span>
      <span class="cap"></span>
    </div>
  </div>

  <div class="body">
    <aside class="sidebar">
      <div class="block b1">
        <select id="theme-select" onchange="changeTheme(this.value)" title="Visual skin">
          <option value="macse">MacSE</option>
          <option value="tandy">TANDY</option>
          <option value="lcars">LCARS</option>
          <option value="nes">NES</option>
          <option value="bbs">BBS</option>
          <option value="dark">Dark</option>
          <option value="light">Light</option>
        </select>
        <span>CONSOLE</span>
      </div>
      <button class="cat-btn cat-btn--alt" id="qa-btn" onclick="openQuickQuestion()">❓ QUICK Q&amp;A</button>
      <div class="stat stat--split">
        <span class="stat-col"><span class="stat-num" id="count-prompts">0</span><br>PRO</span>
        <span class="stat-col"><span class="stat-num" id="count-refiners">0</span><br>REF</span>
        <span class="stat-col"><span class="stat-num" id="count-clips">0</span><br>CLP</span>
      </div>
      <button class="cat-btn cat-btn--clips" id="clips-btn" onclick="openClipsView()">✂ CLIPS <span class="cat-chip-count" id="clips-count">00</span></button>
      <button class="cat-btn cat-btn--refiners" id="refiners-btn" onclick="openRefinersView()">⌬ REFINERS <span class="cat-chip-count" id="refiners-count">00</span></button>
      <div class="block b3" style="cursor:pointer" onclick="setCat('__all__')">ALL PROMPTS ▸</div>
      <div id="cat-list" class="cat-list"></div>
      <div class="cat-actions">
        <button class="cat-btn cat-btn--alt" onclick="manageCats()">⚙ MANAGE CATEGORIES</button>
        <button class="cat-btn cat-btn--hotkey" onclick="showHotkeys()">⌘ HOTKEYS</button>
      </div>
      <button class="bottom-spacer" id="help-btn" onclick="showHelp()" title="How BarPrompter works">❔ HELP</button>
    </aside>

    <main class="main">
      <div class="header-row">
        <div class="header-left">
          <div class="title" id="archive-title">PROMPT ARCHIVE</div>
          <button class="pill pill--gold header-newprompt" onclick="startCreate()">＋ NEW PROMPT</button>
        </div>
        <div class="header-right">
          <div class="subtitle" id="stardate">STARDATE __PLACEHOLDER__</div>
          <!-- #stardate is populated by JS (refreshDateBadges) once the theme's date label is known -->

        </div>
      </div>

      <div class="search-row">
        <input id="search" placeholder="FILTER ARCHIVE…" autocomplete="off" />
      </div>

      <div class="creator" id="creator">
        <div class="creator-head">
          <span>NEW RECORD</span>
          <span class="creator-sd"><span id="creator-sd">—</span></span>
        </div>
        <div class="creator-body">
          <label>TITLE</label>
          <input id="creator-title" type="text" placeholder="A short, descriptive title…" />
          <label>CATEGORY</label>
          <input id="creator-category" type="text" list="creator-cat-list" placeholder="Pick existing or type a new one" />
          <datalist id="creator-cat-list"></datalist>
          <label>BODY</label>
          <textarea id="creator-body" placeholder="Paste or write the prompt body…"></textarea>
          <div class="creator-foot">
            <button class="pill" id="creator-commit" onclick="commitCreate()">COMMIT</button>
            <button class="pill pill--blue" id="creator-improve" onclick="improveCreate()">REFINE</button>
            <button class="pill pill--violet" id="creator-clear" onclick="clearCreate()">CLEAR</button>
            <button class="pill pill--alert" id="creator-cancel" onclick="cancelCreate()">CANCEL</button>
          </div>
        </div>
      </div>

      <div class="creator cat-manager" id="cat-manager">
        <div class="creator-head">
          <span>CATEGORIES</span>
          <span class="creator-sd"><span id="cat-count">0</span> ON FILE</span>
        </div>
        <div class="creator-body">
          <div class="cat-rows" id="cat-rows"></div>
          <div class="cat-add-row">
            <input id="cat-add-input" type="text" placeholder="New category name…" />
            <button class="pill pill--gold" onclick="catAdd()">＋ ADD</button>
          </div>
          <div class="creator-foot">
            <button class="pill pill--alert" onclick="catManagerClose()">DONE</button>
          </div>
        </div>
      </div>

      <div class="creator hotkey-manager" id="hotkey-manager">
        <div class="creator-head">
          <span>HOTKEY MANAGER</span>
          <span class="creator-sd">
            <button class="pill pill--blue" id="hk-toggle" onclick="hkToggleEnabled()">HOTKEYS: ON</button>
          </span>
        </div>
        <div class="creator-body">
          <div class="hk-tabs">
            <button class="hk-tab hk-tab--active" data-hk-tab="menu" onclick="hkSwitchTab('menu')">MENU</button>
            <button class="hk-tab" data-hk-tab="prompt" onclick="hkSwitchTab('prompt')">PROMPTS</button>
            <button class="hk-tab" data-hk-tab="clip" onclick="hkSwitchTab('clip')">CLIPS</button>
          </div>
          <div class="hk-grid">
            <div class="hk-list-pane">
              <input id="hk-search" type="text" placeholder="FILTER…" />
              <div id="hk-list" class="hk-list"></div>
            </div>
            <div class="hk-edit-pane">
              <div class="hk-target">
                <span class="hk-target-label">SELECTED</span>
                <span class="hk-target-name" id="hk-target-name">—</span>
              </div>
              <div class="hk-current">
                <span class="hk-current-label">CURRENT</span>
                <span class="hk-current-combo" id="hk-current-combo">—</span>
              </div>
              <div class="hk-capture" id="hk-capture" tabindex="0">
                Click here, then press a key combo
              </div>
              <div class="hk-warn" id="hk-warn"></div>
              <div class="hk-tip">Try ⌘⌥⇧ + a letter — those are rarely taken by macOS or other apps.</div>
              <div class="creator-foot">
                <button class="pill" id="hk-save-btn" onclick="hkSaveBinding()" disabled>SAVE</button>
                <button class="pill pill--violet" onclick="hkClearCapture()">CLEAR</button>
                <button class="pill pill--alert" id="hk-unbind-btn" onclick="hkUnbindCurrent()">UNBIND</button>
              </div>
            </div>
          </div>
          <div class="creator-foot hk-bottom-foot">
            <button class="pill pill--alert" onclick="hkUnbindAll()">UNBIND ALL</button>
            <button class="pill pill--gold" onclick="hkClose()">DONE</button>
          </div>
        </div>
      </div>

      <div class="creator clip-editor" id="clip-editor">
        <div class="creator-head">
          <span id="clip-editor-status">CLIPBOARD EDITOR</span>
          <span class="creator-sd">BUFFER</span>
        </div>
        <div class="creator-body">
          <label>BODY (live clipboard buffer)</label>
          <textarea id="clip-editor-body" placeholder="Clipboard contents…"></textarea>
          <div class="creator-foot">
            <button class="pill" id="clip-btn-copy" onclick="clipCopy()">COPY TO CLIPBOARD</button>
            <button class="pill pill--gold" id="clip-btn-refine" onclick="clipRefine()">REFINE</button>
            <button class="pill pill--blue" id="clip-btn-saveclip" onclick="clipSaveClip()">SAVE CLIP</button>
            <button class="pill pill--violet" id="clip-btn-save" onclick="clipSave()">SAVE TO LIBRARY</button>
            <button class="pill pill--alert" onclick="clipClose()">CLOSE</button>
          </div>
        </div>
      </div>

      <div class="creator quick-qa" id="quick-qa">
        <div class="creator-head">
          <span>QUICK QUESTION</span>
          <span class="creator-sd"><span id="qa-status">READY</span></span>
        </div>
        <div class="creator-body">
          <label>MODEL</label>
          <select id="qa-model" class="qa-model"></select>
          <label>QUESTION</label>
          <textarea id="qa-input" placeholder="Ask the model anything… (⌘↵ to send)"></textarea>
          <label>ANSWER</label>
          <textarea id="qa-answer" placeholder="The answer will appear here…" readonly></textarea>
          <div class="creator-foot">
            <button class="pill pill--gold" id="qa-ask" onclick="qaAsk()">ASK</button>
            <button class="pill pill--blue" id="qa-copy" onclick="qaCopy()">COPY ANSWER</button>
            <button class="pill pill--violet" id="qa-save-prompt" onclick="qaSaveAsPrompt()">SAVE AS PROMPT</button>
            <button class="pill" id="qa-save-clip" onclick="qaSaveAsClip()">SAVE AS CLIP</button>
            <button class="pill pill--alert" onclick="qaClose()">CLOSE</button>
          </div>
        </div>
      </div>

      <div class="creator refiner-builder" id="refiner-builder">
        <div class="creator-head">
          <span id="refiner-builder-head">NEW REFINER</span>
          <span class="creator-sd">PERSONA</span>
        </div>
        <div class="creator-body">
          <label>ROLE (shown as the menu name)</label>
          <input id="refiner-role" type="text" placeholder="e.g. Concise Rewriter" />
          <label>BODY (the system prompt sent to the model)</label>
          <textarea id="refiner-body" placeholder="You are a ruthless copy editor. Rewrite the prompt to be concise. Reply with ONLY the rewrite…"></textarea>
          <div class="creator-foot">
            <button class="pill" id="refiner-commit" onclick="commitRefiner()">COMMIT</button>
            <button class="pill pill--violet" id="refiner-clear" onclick="clearRefiner()">CLEAR</button>
            <button class="pill pill--alert" id="refiner-cancel" onclick="cancelRefiner()">CANCEL</button>
          </div>
        </div>
      </div>

      <div class="creator clip-builder" id="clip-builder">
        <div class="creator-head">
          <span>NEW CLIP</span>
          <span class="creator-sd">BUFFER</span>
        </div>
        <div class="creator-body">
          <label>BODY (stored verbatim — no model, no title)</label>
          <textarea id="clip-builder-body" placeholder="Paste or type the snippet you want to keep…"></textarea>
          <div class="creator-foot">
            <button class="pill" id="clip-builder-commit" onclick="commitClip()">COMMIT</button>
            <button class="pill pill--violet" id="clip-builder-clear" onclick="clearClip()">CLEAR</button>
            <button class="pill pill--alert" id="clip-builder-cancel" onclick="cancelClip()">CANCEL</button>
          </div>
        </div>
      </div>

      <div class="list" id="list"></div>
    </main>
  </div>

  <div class="modal-backdrop" id="hotkey-modal" onclick="if(event.target===this) closeHotkeys()">
    <div class="modal">
      <div class="modal-head">
        <span>⌘ HOTKEY SETUP — <span id="modal-stardate">—</span></span>
        <button class="copy-mini" onclick="closeHotkeys()">CLOSE</button>
      </div>
      <div class="modal-body">
        <p>Bind a system-wide hotkey to fire any BarPrompter action — using Apple's built-in <strong>Shortcuts</strong> app. Zero extra software.</p>

        <h3>Setup</h3>
        <ol>
          <li>Open <strong>Shortcuts.app</strong> (<kbd>⌘</kbd> + <kbd>Space</kbd> → "Shortcuts").</li>
          <li>Click <strong>+</strong> to create a new shortcut.</li>
          <li>Search for <strong>"Run Shell Script"</strong> and drag it into the canvas.</li>
          <li>Paste one of the trigger commands below into the shell script box.</li>
          <li>Name the shortcut (e.g. "Open BarPrompter Console").</li>
          <li>Click the <strong>(i)</strong> info icon at the top of the editor → check <strong>"Use as Quick Action"</strong>.</li>
          <li>Open <strong>System Settings → Keyboard → Keyboard Shortcuts → Services → General</strong>, find your shortcut, click "none", and press your hotkey (e.g. <kbd>⌃</kbd>+<kbd>⌥</kbd>+<kbd>⌘</kbd>+<kbd>L</kbd>).</li>
        </ol>

        <h3>Trigger commands</h3>
        <p>Paste exactly one into the shell script action:</p>

        <div class="copy-row">
          <pre id="cmd-open">touch "$HOME/Library/Application Support/BarPrompter/triggers/open-console"</pre>
          <button class="copy-mini" onclick="copyCmd('cmd-open', this)">COPY</button>
        </div>
        <p style="margin-top:-8px;color:var(--blue-ice);font-size:0.8rem;">↑ Open the Console window</p>

        <div class="copy-row">
          <pre id="cmd-refine">touch "$HOME/Library/Application Support/BarPrompter/triggers/refine"</pre>
          <button class="copy-mini" onclick="copyCmd('cmd-refine', this)">COPY</button>
        </div>
        <p style="margin-top:-8px;color:var(--blue-ice);font-size:0.8rem;">↑ Refine the clipboard (silent — paste with ⌘V after)</p>

        <div class="copy-row">
          <pre id="cmd-save">touch "$HOME/Library/Application Support/BarPrompter/triggers/save"</pre>
          <button class="copy-mini" onclick="copyCmd('cmd-save', this)">COPY</button>
        </div>
        <p style="margin-top:-8px;color:var(--blue-ice);font-size:0.8rem;">↑ Commit the clipboard to the archive</p>

        <div class="copy-row">
          <pre id="cmd-create">touch "$HOME/Library/Application Support/BarPrompter/triggers/create-prompt"</pre>
          <button class="copy-mini" onclick="copyCmd('cmd-create', this)">COPY</button>
        </div>
        <p style="margin-top:-8px;color:var(--blue-ice);font-size:0.8rem;">↑ Open the Library with the New Prompt editor pre-launched</p>

        <h3>How it works</h3>
        <p>BarPrompter polls the <code>triggers/</code> folder every 500ms. Creating a file with one of the names above fires the action; the file is deleted immediately. Any tool that runs a shell command can act as the source — Shortcuts, Raycast, Alfred, Karabiner, Hammerspoon.</p>

        <h3>Test from terminal</h3>
        <pre>touch ~/Library/Application\ Support/BarPrompter/triggers/open-console</pre>
      </div>
      <div class="modal-foot">
        <button class="pill" onclick="closeHotkeys()">DONE</button>
      </div>
    </div>
  </div>

  <div class="modal-backdrop" id="help-modal" onclick="if(event.target===this) closeHelp()">
    <div class="modal">
      <div class="modal-head">
        <span><span id="help-title">❔ OPERATIONS BRIEFING</span> — <span id="help-stardate">—</span></span>
        <button class="copy-mini" onclick="closeHelp()">CLOSE</button>
      </div>
      <div class="modal-body">
        <p>BarPrompter lives in your menu bar (the <strong>◣</strong> icon). It refines rough prompts with an LLM and keeps a searchable archive of the ones worth reusing. Everything below is also reachable from that menu.</p>

        <h3>The 30-second loop</h3>
        <ol>
          <li>Copy any rough prompt (<kbd>⌘C</kbd>).</li>
          <li>Menu bar <strong>◣ → Refine copied prompt → </strong>pick a refiner.</li>
          <li>Paste the polished version (<kbd>⌘V</kbd>).</li>
          <li>When asked, commit it to the archive — or skip it.</li>
        </ol>

        <h3>Refiners</h3>
        <p>A refiner is a saved persona (a system prompt) that rewrites your text. You can keep several — a concise rewriter, a PRD author, a doc writer — and mark one as the <strong>default</strong> that bare hotkeys and triggers use.</p>
        <ul>
          <li>Manage them in the <strong>⌬ REFINERS</strong> view (left sidebar): create, clone, edit, set default, delete.</li>
          <li>The menu's <strong>Refine copied prompt</strong> submenu lists every refiner by name.</li>
        </ul>

        <h3>Saving — prompts vs. clips</h3>
        <ul>
          <li><strong>Prompts</strong> are titled, categorized archive records. <strong>Quick Save → Prompt</strong> auto-titles and files one with no dialog; <strong>＋ NEW PROMPT</strong> here opens the full editor (with a <strong>REFINE</strong> button that runs the default refiner).</li>
          <li><strong>Clips</strong> (<strong>✂ CLIPS</strong>) are verbatim clipboard stashes — no title, no LLM. Promote a clip to a full prompt anytime.</li>
        </ul>

        <h3>Working in this Console</h3>
        <ul>
          <li><strong>Filter archive…</strong> searches titles and bodies live.</li>
          <li>The sidebar lists categories with counts; click one to filter, or <strong>ALL PROMPTS</strong> to clear.</li>
          <li>Each record: <strong>LOAD</strong> (copy to clipboard), <strong>CLONE</strong>, <strong>EDIT</strong> (title &amp; body), <strong>MOVE</strong> (change category), <strong>DELETE</strong>.</li>
          <li><strong>⚙ MANAGE CATEGORIES</strong> to add, rename, or delete categories (deleting moves its prompts to General).</li>
          <li>The skin dropdown (top-left) repaints everything — LCARS, NES, BBS, Dark, Light.</li>
        </ul>

        <h3>Hotkeys &amp; automation</h3>
        <p>Open <strong>⌘ HOTKEYS</strong> to bind any menu action, prompt, or clip to a system-wide key combo. Under the hood, BarPrompter watches a <code>triggers/</code> folder — so Shortcuts, Raycast, Alfred, Karabiner, or a plain <code>touch</code> can fire actions too. The Hotkey Manager has the full setup walkthrough.</p>
        <div id="help-hotkeys"></div>

        <h3>Status glyphs</h3>
        <p>The menu bar icon reflects state: <strong id="help-glyph-idle">◣</strong> standby · <strong id="help-glyph-busy">◢</strong> transmitting · <strong id="help-glyph-ok">◤</strong> acknowledged.</p>
      </div>
      <div class="modal-foot">
        <button class="pill" onclick="closeHelp()">DONE</button>
      </div>
    </div>
  </div>

  <div class="bottom-bar">
    <div class="elbow-bl">LCARS</div>
    <div class="bar-bottom">
      <span class="seg seg-c"></span>
      <span class="seg seg-b"></span>
      <span class="seg seg-a"></span>
      <span class="seg seg-d"></span>
      <span class="cap"></span>
    </div>
  </div>
</div>

<script>
let REFINERS = [];
let FAVORITES = [];
let CATEGORIES = [];
let CLIPS = [];
let HOTKEYS = {};            // action_id -> {mods, key}
let HOTKEYS_ENABLED = true;
let MENU_TARGETS = [];       // [{id, label}]
let HK_TAB = "menu";
let HK_FILTER = "";
let HK_SELECTED = null;      // action_id
let HK_PENDING = null;       // {mods, key} captured but not yet saved
let FILTER = "";
let ACTIVE_CAT = "__all__";
const MAX_VISIBLE_CATS = 6;   // scroll the sidebar category list past this many
let GLYPHS = {idle: "◣", busy: "◢", ok: "◤"};
let HELP_TITLE = "OPERATIONS BRIEFING";
let ARCHIVE_TITLE = "PROMPT ARCHIVE";  // per-theme; mirrors the native window title
let PROVIDERS = [];          // [{key, name, models:[...]}]
let ACTIVE_PROVIDER = null;  // provider key of the global default
let ACTIVE_MODEL = null;     // model id of the global default
let DATE_LABEL = "STARDATE";  // per-theme; "" means show the date with no prefix

// "<label> YY.MM.DD" for an ISO date, or just the date when the theme has no label.
function dateBadge(iso) {
  const d = formatStardate(iso);
  return DATE_LABEL ? DATE_LABEL + " " + d : d;
}
function todayBadge() {
  const d = todayStardate();
  return DATE_LABEL ? DATE_LABEL + " " + d : d;
}
// Refresh the always-visible header date badge with today's date + theme label.
function refreshDateBadges() {
  const sd = document.getElementById("stardate");
  if (sd) sd.textContent = todayBadge();
  const at = document.getElementById("archive-title");
  if (at) at.textContent = ARCHIVE_TITLE;
}

function send(action, payload) {
  try {
    window.webkit.messageHandlers.console.postMessage(Object.assign({action}, payload || {}));
  } catch (e) { console.error("bridge fail", e); }
}

function escapeHtml(s) {
  return (s || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function pad2(n) { return String(n).padStart(2, "0"); }

function formatStardate(iso) {
  if (!iso) return "—";
  try {
    const d = new Date(iso);
    return pad2(d.getUTCFullYear() % 100) + "." + pad2(d.getUTCMonth() + 1) + "." + pad2(d.getUTCDate());
  } catch { return "—"; }
}

function renderCategories() {
  const wrap = document.getElementById("cat-list");
  const counts = {};
  FAVORITES.forEach(x => {
    const c = x.category || "General";
    counts[c] = (counts[c] || 0) + 1;
  });
  const allCats = CATEGORIES.slice();
  Object.keys(counts).forEach(c => { if (!allCats.includes(c)) allCats.push(c); });

  wrap.innerHTML = allCats.map(c => {
    const n = counts[c] || 0;
    const active = (ACTIVE_CAT === c) ? "active" : "";
    return `<button class="cat-chip ${active}" onclick="setCat('${escapeAttr(c)}')">
              <span class="cat-chip-count">${String(n).padStart(2, "0")}</span>
              <span>${escapeHtml(c)}</span>
            </button>`;
  }).join("");

  // Begin scrolling once more than MAX_VISIBLE_CATS categories exist. Chip
  // height varies per skin, so measure the rendered rows rather than hardcoding
  // a pixel max-height.
  const chips = wrap.querySelectorAll(".cat-chip");
  if (chips.length > MAX_VISIBLE_CATS) {
    const gap = parseFloat(getComputedStyle(wrap).rowGap) || 4;
    let h = 0;
    for (let i = 0; i < MAX_VISIBLE_CATS; i++) h += chips[i].offsetHeight;
    h += gap * (MAX_VISIBLE_CATS - 1);
    wrap.style.maxHeight = h + "px";
  } else {
    wrap.style.maxHeight = "";
  }

  // mark "ALL" highlight (the b3 block)
  document.querySelectorAll(".sidebar .b3").forEach(el => {
    el.style.background = (ACTIVE_CAT === "__all__") ? "var(--gold)" : "var(--tan)";
  });
}

function escapeAttr(s) {
  return (s || "").replace(/'/g, "\\'").replace(/"/g, "&quot;");
}

function render() {
  renderCategories();
  const clipsCount = document.getElementById("clips-count");
  if (clipsCount) clipsCount.textContent = String(CLIPS.length).padStart(2, "0");
  const refinersCount = document.getElementById("refiners-count");
  if (refinersCount) refinersCount.textContent = String(REFINERS.length).padStart(2, "0");
  const clipsBtn = document.getElementById("clips-btn");
  if (clipsBtn) clipsBtn.classList.toggle("cat-btn--active", ACTIVE_CAT === "__clips__");
  const refinersBtn = document.getElementById("refiners-btn");
  if (refinersBtn) refinersBtn.classList.toggle("cat-btn--active", ACTIVE_CAT === "__refiners__");
  if (ACTIVE_CAT === "__clips__") { renderClips(); return; }
  if (ACTIVE_CAT === "__refiners__") { renderRefiners(); return; }
  const list = document.getElementById("list");
  let pool = FAVORITES.slice();
  if (ACTIVE_CAT !== "__all__") {
    pool = pool.filter(x => (x.category || "General") === ACTIVE_CAT);
  }
  pool.sort((a, b) => (b.created_at || "").localeCompare(a.created_at || ""));
  const f = FILTER.toLowerCase();
  const filtered = !f ? pool : pool.filter(x =>
    (x.title || "").toLowerCase().includes(f) ||
    (x.body || "").toLowerCase().includes(f)
  );
  const cp = document.getElementById("count-prompts");
  if (cp) cp.textContent = String(FAVORITES.length).padStart(2, "0");
  const cr = document.getElementById("count-refiners");
  if (cr) cr.textContent = String(REFINERS.length).padStart(2, "0");
  const cc = document.getElementById("count-clips");
  if (cc) cc.textContent = String(CLIPS.length).padStart(2, "0");

  if (!filtered.length) {
    list.innerHTML = '<div class="empty">' +
      (FAVORITES.length
        ? (ACTIVE_CAT !== "__all__"
            ? "NO RECORDS IN " + escapeHtml(ACTIVE_CAT).toUpperCase()
            : "NO MATCHING RECORDS")
        : "ARCHIVE EMPTY — COMMIT A PROMPT TO BEGIN") +
      "</div>";
    return;
  }

  list.innerHTML = filtered.map((item, i) => {
    const idx = String(i + 1).padStart(2, "0");
    const title = escapeHtml(item.title || "(untitled)");
    const body = escapeHtml(item.body || "");
    const cat = escapeHtml(item.category || "General");
    const rawTitle = (item.title || "").replace(/"/g, "&quot;");
    return `
      <div class="panel" data-id="${item.id}">
        <div class="panel-head" onclick="toggle('${item.id}')">
          <div class="panel-row panel-row--meta">
            <span class="panel-idx">${idx}</span>
            <span class="panel-cat">${cat}</span>
            <span class="panel-title">${title}</span>
            <span class="panel-stardate">${dateBadge(item.created_at)}</span>
            <span class="expand-chevron">▸</span>
          </div>
          <div class="panel-row panel-row--actions" onclick="event.stopPropagation()">
            <span class="panel-actions">
              <button class="pill" onclick="copyItem('${item.id}', event)">LOAD</button>
              <button class="pill pill--clone" onclick="cloneItem('${item.id}', event)">CLONE</button>
              <button class="pill pill--gold" onclick="startEdit('${item.id}', event)">EDIT</button>
              <button class="pill pill--blue" onclick="moveItem('${item.id}', event)">MOVE</button>
              <button class="pill pill--alert" onclick="del('${item.id}', event)">DELETE</button>
            </span>
          </div>
        </div>
        <div class="panel-body">${body}</div>
        <div class="panel-edit" onclick="event.stopPropagation()">
          <label for="edit-title-${item.id}">TITLE</label>
          <input id="edit-title-${item.id}" type="text" value="${rawTitle}" />
          <label for="edit-body-${item.id}">BODY</label>
          <textarea id="edit-body-${item.id}">${body}</textarea>
          <div class="panel-edit-foot">
            <button class="pill" id="edit-save-${item.id}" onclick="commitEdit('${item.id}', event)">SAVE</button>
            <button class="pill pill--blue" id="edit-refine-${item.id}" onclick="refineEdit('${item.id}', event)">REFINE</button>
            <button class="pill pill--alert" id="edit-cancel-${item.id}" onclick="cancelEdit('${item.id}', event)">CANCEL</button>
          </div>
        </div>
      </div>`;
  }).join("");
}

function setCat(c) {
  ACTIVE_CAT = c;
  setSection("list");
  render();
}

window.openClipsView = function() {
  ACTIVE_CAT = "__clips__";
  setSection("list");
  render();
}

function renderClips() {
  const list = document.getElementById("list");
  const cp = document.getElementById("count-prompts");
  if (cp) cp.textContent = String(FAVORITES.length).padStart(2, "0");
  const cr = document.getElementById("count-refiners");
  if (cr) cr.textContent = String(REFINERS.length).padStart(2, "0");
  const cc = document.getElementById("count-clips");
  if (cc) cc.textContent = String(CLIPS.length).padStart(2, "0");
  let pool = CLIPS.slice();
  pool.sort((a, b) => (b.created_at || "").localeCompare(a.created_at || ""));
  const f = FILTER.toLowerCase();
  const filtered = !f ? pool : pool.filter(x => (x.body || "").toLowerCase().includes(f));
  const header = `<div class="refiners-bar">
      <button class="pill pill--gold" onclick="startClip()">＋ NEW CLIP</button>
    </div>`;
  if (!filtered.length) {
    list.innerHTML = header + '<div class="empty">' +
      (CLIPS.length ? "NO MATCHING CLIPS" : "NO CLIPS — ADD ONE OR SAVE FROM THE CLIPBOARD EDITOR") +
      "</div>";
    return;
  }
  list.innerHTML = header + filtered.map((clip, i) => {
    const idx = String(i + 1).padStart(2, "0");
    const body = escapeHtml(clip.body || "");
    return `
      <div class="panel panel--clip" data-clip-id="${clip.id}">
        <div class="panel-head">
          <div class="panel-row panel-row--meta">
            <span class="panel-idx">${idx}</span>
            <span class="panel-cat">CLIP</span>
            <span class="panel-stardate">${dateBadge(clip.created_at)}</span>
          </div>
          <div class="panel-row panel-row--actions">
            <span class="panel-actions">
              <button class="pill" onclick="clipCopyItem('${clip.id}')">LOAD</button>
              <button class="pill pill--clone" onclick="clipClone('${clip.id}')">CLONE</button>
              <button class="pill pill--gold" onclick="clipStartEdit('${clip.id}')">EDIT</button>
              <button class="pill pill--violet" onclick="clipPromote('${clip.id}')">PROMOTE</button>
              <button class="pill pill--alert" onclick="clipDelete('${clip.id}')">DELETE</button>
            </span>
          </div>
        </div>
        <div class="panel-body" style="padding: 14px 18px; max-height: none; border-top-width: 1px;">${body}</div>
        <div class="panel-edit" onclick="event.stopPropagation()">
          <label for="clip-edit-body-${clip.id}">BODY</label>
          <textarea id="clip-edit-body-${clip.id}">${body}</textarea>
          <div class="panel-edit-foot">
            <button class="pill" onclick="clipCommitEdit('${clip.id}')">SAVE</button>
            <button class="pill pill--alert" onclick="clipCancelEdit('${clip.id}')">CANCEL</button>
          </div>
        </div>
      </div>`;
  }).join("");
}

function clipCopyItem(id) {
  const clip = CLIPS.find(x => x.id === id);
  if (clip) send("clip_copy", {id, body: clip.body || ""});
}

function clipDelete(id) {
  if (!confirm("Delete this clip?")) return;
  send("clip_delete", {id});
}

function clipPromote(id) {
  send("clip_promote", {id});
}

function clipClone(id) {
  send("clip_clone", {id});
}

function clipStartEdit(id) {
  const p = document.querySelector(`.panel[data-clip-id="${id}"]`);
  if (p) p.classList.add("editing");
}

function clipCancelEdit(id) {
  const p = document.querySelector(`.panel[data-clip-id="${id}"]`);
  if (p) p.classList.remove("editing");
}

function clipCommitEdit(id) {
  const ta = document.getElementById(`clip-edit-body-${id}`);
  if (!ta) return;
  const body = ta.value;
  if (!body.trim()) { alert("Body cannot be empty."); return; }
  send("clip_edit", {id, body});
  const p = document.querySelector(`.panel[data-clip-id="${id}"]`);
  if (p) p.classList.remove("editing");
}

// ── NEW CLIP (body-only creator, mirrors the refiner builder) ──
window.startClip = function() {
  setSection("clip-builder");
  const ta = document.getElementById("clip-builder-body");
  ta.value = "";
  ta.focus();
  document.getElementById("clip-builder").scrollIntoView({behavior: "smooth", block: "start"});
}

function clearClip() {
  const ta = document.getElementById("clip-builder-body");
  ta.value = "";
  ta.focus();
}

function cancelClip() {
  openClipsView();
}

function commitClip() {
  const ta = document.getElementById("clip-builder-body");
  const body = ta.value;
  if (!body.trim()) { alert("Body cannot be empty."); return; }
  send("clip_create", {body});
  openClipsView();
}

// ── REFINERS ──
window.openRefinersView = function() {
  ACTIVE_CAT = "__refiners__";
  setSection("list");
  render();
}

function renderRefiners() {
  const list = document.getElementById("list");
  let pool = REFINERS.slice();
  pool.sort((a, b) => {
    if (!!b.default !== !!a.default) return b.default ? 1 : -1;
    return (a.role || "").toLowerCase().localeCompare((b.role || "").toLowerCase());
  });
  const f = FILTER.toLowerCase();
  const filtered = !f ? pool : pool.filter(x =>
    (x.role || "").toLowerCase().includes(f) ||
    (x.body || "").toLowerCase().includes(f)
  );
  const header = `<div class="refiners-bar">
      <button class="pill pill--gold" onclick="startRefiner()">＋ NEW REFINER</button>
    </div>`;
  if (!filtered.length) {
    list.innerHTML = header + '<div class="empty">' +
      (REFINERS.length ? "NO MATCHING REFINERS" : "NO REFINERS — CREATE ONE TO BEGIN") +
      "</div>";
    return;
  }
  list.innerHTML = header + filtered.map((r, i) => {
    const idx = String(i + 1).padStart(2, "0");
    const role = escapeHtml(r.role || "(untitled)");
    const body = escapeHtml(r.body || "");
    const isDefault = !!r.default;
    const badge = isDefault ? '<span class="refiner-default-badge">✓ DEFAULT</span>' : "";
    const setDefaultBtn = isDefault ? "" :
      `<button class="pill pill--blue" onclick="refinerSetDefault('${r.id}')">SET DEFAULT</button>`;
    return `
      <div class="panel panel--refiner" data-refiner-id="${r.id}">
        <div class="panel-head" onclick="toggleRefiner('${r.id}')">
          <div class="panel-row panel-row--meta">
            <span class="panel-idx">${idx}</span>
            <span class="panel-cat">REFINER</span>
            <span class="panel-title">${role}</span>
            ${badge}
            <span class="expand-chevron">▸</span>
          </div>
          <div class="panel-row panel-row--actions" onclick="event.stopPropagation()">
            <span class="panel-actions">
              <button class="pill pill--clone" onclick="refinerClone('${r.id}')">CLONE</button>
              <button class="pill pill--gold" onclick="startRefiner('${r.id}')">EDIT</button>
              ${setDefaultBtn}
              <button class="pill pill--alert" onclick="refinerDelete('${r.id}')">DELETE</button>
            </span>
          </div>
        </div>
        <div class="panel-body">${body}</div>
      </div>`;
  }).join("");
}

function toggleRefiner(id) {
  const p = document.querySelector(`.panel[data-refiner-id="${id}"]`);
  if (p) p.classList.toggle("expanded");
}

function refinerDelete(id) {
  const r = REFINERS.find(x => x.id === id);
  if (REFINERS.length <= 1) { alert("Can't delete the last refiner."); return; }
  if (!confirm("Delete refiner \"" + ((r && r.role) || "") + "\"?")) return;
  send("refiner_delete", {id});
}

function refinerSetDefault(id) {
  send("refiner_set_default", {id});
}

function refinerClone(id) {
  send("refiner_clone", {id});
}

window.startRefiner = function(id) {
  setSection("refiner-builder");
  const existing = id ? REFINERS.find(x => x.id === id) : null;
  document.getElementById("refiner-builder").dataset.editId = existing ? existing.id : "";
  document.getElementById("refiner-builder-head").textContent = existing ? "EDIT REFINER" : "NEW REFINER";
  document.getElementById("refiner-role").value = existing ? (existing.role || "") : "";
  document.getElementById("refiner-body").value = existing ? (existing.body || "") : "";
  document.getElementById("refiner-role").focus();
  document.getElementById("refiner-builder").scrollIntoView({behavior: "smooth", block: "start"});
}

function cancelRefiner() {
  openRefinersView();
}

function clearRefiner() {
  document.getElementById("refiner-role").value = "";
  document.getElementById("refiner-body").value = "";
  document.getElementById("refiner-role").focus();
}

function commitRefiner() {
  const id = document.getElementById("refiner-builder").dataset.editId || "";
  const role = document.getElementById("refiner-role").value.trim();
  const body = document.getElementById("refiner-body").value;
  if (!role) { alert("Role cannot be empty."); return; }
  if (!body.trim()) { alert("Body cannot be empty."); return; }
  send("refiner_save", {id, role, body});
  openRefinersView();
}

// Mutually-exclusive sections: only one of creator/clip-editor/cat-manager/list visible at a time.
function setSection(name) {
  ["creator", "clip-editor", "clip-builder", "cat-manager", "hotkey-manager", "refiner-builder", "quick-qa"].forEach(id => {
    const el = document.getElementById(id);
    if (el && id !== name) el.classList.remove("open");
  });
  if (name && name !== "list") {
    const el = document.getElementById(name);
    if (el) el.classList.add("open");
  }
  const list = document.getElementById("list");
  if (list) list.style.display = (name && name !== "list") ? "none" : "";
}

function manageCats()  { openCatManager(false); }

window.openCatManager = openCatManager;
function openCatManager(focusAdd) {
  setSection("cat-manager");
  renderCatRows();
  document.getElementById("cat-add-input").value = "";
  document.getElementById("cat-manager").scrollIntoView({behavior: "smooth", block: "start"});
  if (focusAdd) {
    setTimeout(() => document.getElementById("cat-add-input").focus(), 100);
  }
}

function catManagerClose() {
  setSection("list");
}

function renderCatRows() {
  const wrap = document.getElementById("cat-rows");
  document.getElementById("cat-count").textContent = String(CATEGORIES.length);
  const counts = {};
  FAVORITES.forEach(x => {
    const c = x.category || "General";
    counts[c] = (counts[c] || 0) + 1;
  });
  if (!CATEGORIES.length) {
    wrap.innerHTML = '<div class="empty" style="padding:1rem 0">NO CATEGORIES — ADD ONE BELOW</div>';
    return;
  }
  wrap.innerHTML = CATEGORIES.map((c, i) => {
    const n = counts[c] || 0;
    const safe = escapeHtml(c);
    const attr = escapeAttr(c);
    return `
      <div class="cat-row" data-cat="${attr}" data-idx="${i}">
        <span class="cat-row-name">${safe}</span>
        <span class="cat-row-count">${n}</span>
        <span class="cat-row-actions">
          <button class="pill pill--violet" onclick="catStartRename(${i})">RENAME</button>
          <button class="pill pill--alert" onclick="catStartDelete(${i})">DELETE</button>
        </span>
      </div>`;
  }).join("");
}

function catStartRename(idx) {
  const old = CATEGORIES[idx];
  const row = document.querySelector(`.cat-row[data-idx="${idx}"]`);
  if (!row) return;
  row.classList.add("editing");
  row.classList.remove("confirming");
  row.innerHTML = `
    <input class="cat-row-edit" type="text" value="${escapeAttr(old)}" />
    <span class="cat-row-actions">
      <button class="pill pill--gold" onclick="catCommitRename(${idx}, '${escapeAttr(old)}')">SAVE</button>
      <button class="pill" onclick="renderCatRows()">CANCEL</button>
    </span>`;
  const inp = row.querySelector("input");
  inp.focus();
  inp.setSelectionRange(0, inp.value.length);
  inp.addEventListener("keydown", (e) => {
    if (e.key === "Enter") catCommitRename(idx, old);
    if (e.key === "Escape") renderCatRows();
  });
}

function catCommitRename(idx, oldName) {
  const row = document.querySelector(`.cat-row[data-idx="${idx}"]`);
  if (!row) return;
  const inp = row.querySelector("input");
  const next = (inp.value || "").trim();
  if (!next) { alert("Name cannot be empty."); return; }
  if (next === oldName) { renderCatRows(); return; }
  if (CATEGORIES.includes(next)) { alert("That name already exists."); return; }
  send("rename_category", {old: oldName, new: next});
}

function catStartDelete(idx) {
  const old = CATEGORIES[idx];
  const counts = {};
  FAVORITES.forEach(x => {
    const c = x.category || "General";
    counts[c] = (counts[c] || 0) + 1;
  });
  const n = counts[old] || 0;
  const row = document.querySelector(`.cat-row[data-idx="${idx}"]`);
  if (!row) return;
  row.classList.add("confirming");
  row.classList.remove("editing");
  const moveMsg = n > 0 ? `${n} prompt(s) will move to General` : "no prompts affected";
  row.innerHTML = `
    <span class="cat-row-confirm">DELETE "${escapeHtml(old)}"? ${moveMsg}.</span>
    <span class="cat-row-actions">
      <button class="pill pill--alert" onclick="catCommitDelete('${escapeAttr(old)}')">YES, DELETE</button>
      <button class="pill" onclick="renderCatRows()">CANCEL</button>
    </span>`;
}

function catCommitDelete(name) {
  send("delete_category", {name});
}

function catAdd() {
  const inp = document.getElementById("cat-add-input");
  const name = (inp.value || "").trim();
  if (!name) { inp.focus(); return; }
  if (CATEGORIES.includes(name)) { alert("That category already exists."); return; }
  send("new_category", {name});
  inp.value = "";
  inp.focus();
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && document.activeElement && document.activeElement.id === "cat-add-input") {
    catAdd();
  }
});

function startEdit(id, ev) {
  if (ev) ev.stopPropagation();
  const p = document.querySelector(`.panel[data-id="${id}"]`);
  if (!p) return;
  p.classList.add("editing");
  p.classList.remove("expanded");
  const ta = document.getElementById(`edit-body-${id}`);
  if (ta) {
    ta.focus();
    ta.setSelectionRange(ta.value.length, ta.value.length);
  }
}

function cancelEdit(id, ev) {
  if (ev) ev.stopPropagation();
  const p = document.querySelector(`.panel[data-id="${id}"]`);
  if (!p) return;
  // restore original values from FAVORITES
  const item = FAVORITES.find(x => x.id === id);
  if (item) {
    const t = document.getElementById(`edit-title-${id}`);
    const b = document.getElementById(`edit-body-${id}`);
    if (t) t.value = item.title || "";
    if (b) b.value = item.body || "";
  }
  p.classList.remove("editing");
}

function commitEdit(id, ev) {
  if (ev) ev.stopPropagation();
  const t = document.getElementById(`edit-title-${id}`);
  const b = document.getElementById(`edit-body-${id}`);
  if (!t || !b) return;
  const title = t.value.trim();
  const body = b.value;
  if (!title) { alert("Title cannot be empty."); return; }
  if (!body.trim()) { alert("Body cannot be empty."); return; }
  send("edit", {id, title, body});
}

let EDIT_REFINE_ID = null;

function setEditBusy(id, busy) {
  ["edit-save-", "edit-refine-", "edit-cancel-"].forEach(prefix => {
    const el = document.getElementById(prefix + id);
    if (el) el.disabled = busy;
  });
  const btn = document.getElementById("edit-refine-" + id);
  if (btn) btn.textContent = busy ? "REFINING…" : "REFINE";
}

function refineEdit(id, ev) {
  if (ev) ev.stopPropagation();
  const b = document.getElementById(`edit-body-${id}`);
  if (!b) return;
  const body = b.value;
  if (!body.trim()) { alert("Body is empty — nothing to refine."); return; }
  EDIT_REFINE_ID = id;
  setEditBusy(id, true);
  send("edit_refine", {body});
}

window.applyEditRefinement = function(text) {
  const id = EDIT_REFINE_ID;
  if (id == null) return;
  if (typeof text === "string") {
    const b = document.getElementById(`edit-body-${id}`);
    if (b) b.value = text;
  }
  setEditBusy(id, false);
  EDIT_REFINE_ID = null;
}

window.editBusyDone = function() {
  const id = EDIT_REFINE_ID;
  if (id == null) return;
  setEditBusy(id, false);
  EDIT_REFINE_ID = null;
}

function todayStardate() {
  const d = new Date();
  return pad2(d.getUTCFullYear() % 100) + "." + pad2(d.getUTCMonth() + 1) + "." + pad2(d.getUTCDate());
}

window.startCreate = function(prefillBody) {
  setSection("creator");
  const c = document.getElementById("creator");
  document.getElementById("creator-sd").textContent = todayBadge();
  // Pre-fill category with the current filter, if any
  const catInput = document.getElementById("creator-category");
  catInput.value = (ACTIVE_CAT && ACTIVE_CAT !== "__all__") ? ACTIVE_CAT : "";
  // Refresh datalist of existing categories
  const dl = document.getElementById("creator-cat-list");
  dl.innerHTML = (CATEGORIES || []).map(c => `<option value="${escapeAttr(c)}">`).join("");
  document.getElementById("creator-title").value = "";
  document.getElementById("creator-body").value = (typeof prefillBody === "string") ? prefillBody : "";
  document.getElementById("creator-title").focus();
  c.scrollIntoView({behavior: "smooth", block: "start"});
}

function cancelCreate() {
  setSection("list");
}

function commitCreate() {
  const title = document.getElementById("creator-title").value.trim();
  const body = document.getElementById("creator-body").value;
  const category = document.getElementById("creator-category").value.trim() || "General";
  if (!title) { alert("Title cannot be empty."); return; }
  if (!body.trim()) { alert("Body cannot be empty."); return; }
  send("create", {title, body, category});
  setSection("list");
}

function clearCreate() {
  document.getElementById("creator-title").value = "";
  document.getElementById("creator-category").value = "";
  document.getElementById("creator-body").value = "";
  document.getElementById("creator-title").focus();
}

function setCreatorBusy(busy) {
  ["creator-commit", "creator-improve", "creator-clear", "creator-cancel"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.disabled = busy;
  });
  const btn = document.getElementById("creator-improve");
  if (btn) btn.textContent = busy ? "REFINING…" : "REFINE";
}

function improveCreate() {
  const body = document.getElementById("creator-body").value;
  if (!body.trim()) { alert("Body is empty — nothing to improve."); return; }
  setCreatorBusy(true);
  send("creator_improve", {body});
}

window.applyCreatorImprovement = function(text) {
  if (typeof text === "string") {
    document.getElementById("creator-body").value = text;
  }
  setCreatorBusy(false);
}

window.creatorBusyDone = function() {
  setCreatorBusy(false);
}

window.startClipboardEditor = function(text) {
  setSection("clip-editor");
  const ta = document.getElementById("clip-editor-body");
  ta.value = (typeof text === "string") ? text : "";
  setClipBusy(false, "CLIPBOARD EDITOR");
  document.getElementById("clip-editor").scrollIntoView({behavior: "smooth", block: "start"});
  ta.focus();
}

function clipClose() {
  setSection("list");
}

function clipCopy() {
  const ta = document.getElementById("clip-editor-body");
  send("clip_write", {body: ta.value});
}

function clipRefine() {
  const ta = document.getElementById("clip-editor-body");
  const text = ta.value;
  if (!text.trim()) { alert("Nothing to refine."); return; }
  setClipBusy(true, "REFINING…");
  send("clip_refine", {body: text});
}

function clipSave() {
  const ta = document.getElementById("clip-editor-body");
  const text = ta.value;
  if (!text.trim()) { alert("Nothing to save."); return; }
  setClipBusy(true, "SAVING…");
  send("clip_save", {body: text});
}

function clipSaveClip() {
  const ta = document.getElementById("clip-editor-body");
  const text = ta.value;
  if (!text.trim()) { alert("Nothing to save."); return; }
  setClipBusy(true, "SAVING CLIP…");
  send("clip_save_clip", {body: text});
}

function setClipBusy(busy, statusText) {
  const ids = ["clip-btn-copy", "clip-btn-refine", "clip-btn-save", "clip-btn-saveclip"];
  ids.forEach(id => {
    const b = document.getElementById(id);
    if (b) b.disabled = !!busy;
    if (b) b.style.opacity = busy ? "0.55" : "1";
  });
  if (statusText) document.getElementById("clip-editor-status").textContent = statusText;
}

window.applyRefinement = function(text) {
  const ta = document.getElementById("clip-editor-body");
  if (ta) ta.value = (typeof text === "string") ? text : "";
  setClipBusy(false, "CLIPBOARD EDITOR — REFINED");
}

window.clipBusyDone = function(statusText) {
  setClipBusy(false, statusText || "CLIPBOARD EDITOR");
}

window.openQuickQuestion = function() {
  setSection("quick-qa");
  populateQaModels();
  document.getElementById("qa-input").value = "";
  document.getElementById("qa-answer").value = "";
  setQABusy(false);
  const panel = document.getElementById("quick-qa");
  panel.scrollIntoView({behavior: "smooth", block: "start"});
  document.getElementById("qa-input").focus();
}

function populateQaModels() {
  const sel = document.getElementById("qa-model");
  if (!sel) return;
  // Rebuild each open so the list reflects the latest providers. Defaults to
  // the global active model; the choice is one-off and resets on next open.
  sel.innerHTML = "";
  (PROVIDERS || []).forEach(p => {
    const group = document.createElement("optgroup");
    group.label = p.name;
    (p.models || []).forEach(m => {
      const opt = document.createElement("option");
      opt.value = m;
      opt.dataset.provider = p.key;
      opt.textContent = m;
      if (p.key === ACTIVE_PROVIDER && m === ACTIVE_MODEL) opt.selected = true;
      group.appendChild(opt);
    });
    sel.appendChild(group);
  });
}

function qaClose() {
  setSection("list");
}

function qaAsk() {
  const text = document.getElementById("qa-input").value;
  if (!text.trim()) { document.getElementById("qa-input").focus(); return; }
  const sel = document.getElementById("qa-model");
  const opt = sel && sel.options[sel.selectedIndex];
  const model = opt ? opt.value : null;
  const provider = opt ? opt.dataset.provider : null;
  document.getElementById("qa-answer").value = "";
  setQABusy(true);
  send("quick_question", {text, provider, model});
}

window.applyQuickAnswer = function(text) {
  const ta = document.getElementById("qa-answer");
  if (ta) ta.value = (typeof text === "string") ? text : "";
  setQABusy(false);
}

function setQABusy(busy) {
  ["qa-ask", "qa-copy", "qa-save-prompt", "qa-save-clip", "qa-model"].forEach(id => {
    const b = document.getElementById(id);
    if (b) { b.disabled = !!busy; b.style.opacity = busy ? "0.55" : "1"; }
  });
  const ask = document.getElementById("qa-ask");
  if (ask) ask.textContent = busy ? "ASKING…" : "ASK";
  const status = document.getElementById("qa-status");
  if (status) status.textContent = busy ? "ASKING…" : "READY";
}

function qaCopy() {
  const text = document.getElementById("qa-answer").value;
  if (!text.trim()) return;
  send("quick_copy", {body: text});
}

function qaSaveAsPrompt() {
  const text = document.getElementById("qa-answer").value;
  if (!text.trim()) return;
  // Hand off to the New Prompt creator pre-filled with the answer so the user
  // sets a title/category (create requires a non-empty title).
  startCreate(text);
}

function qaSaveAsClip() {
  const text = document.getElementById("qa-answer").value;
  if (!text.trim()) return;
  send("quick_save_clip", {body: text});
}

window.clipCloseFromHost = function() {
  clipClose();
}

function moveItem(id, ev) {
  if (ev) ev.stopPropagation();
  const item = FAVORITES.find(x => x.id === id);
  const cur = item ? (item.category || "General") : "General";
  const list = CATEGORIES.length ? CATEGORIES.join(", ") : "General";
  const next = prompt("Move to category (existing: " + list + "):", cur);
  if (next && next.trim()) send("move", {id, category: next.trim()});
}

function toggle(id) {
  const p = document.querySelector(`.panel[data-id="${id}"]`);
  if (p) p.classList.toggle("expanded");
}

function copyItem(id, ev) {
  if (ev) ev.stopPropagation();
  const p = document.querySelector(`.panel[data-id="${id}"]`);
  if (p) { p.classList.remove("flash"); void p.offsetWidth; p.classList.add("flash"); }
  send("copy", {id});
}

function cloneItem(id, ev) {
  if (ev) ev.stopPropagation();
  send("clone", {id});
}

function del(id, ev) {
  if (ev) ev.stopPropagation();
  const item = FAVORITES.find(x => x.id === id);
  if (!confirm("Delete \"" + (item ? item.title : id) + "\"?")) return;
  send("delete", {id});
}

document.getElementById("search").addEventListener("input", (e) => {
  FILTER = e.target.value;
  render();
});

document.getElementById("qa-input").addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
    e.preventDefault();
    qaAsk();
  }
});

window.showHelp = function() {
  const sd = document.getElementById("help-stardate");
  if (sd) sd.textContent = todayBadge();
  const ht = document.getElementById("help-title");
  if (ht) ht.textContent = HELP_TITLE;
  const gi = document.getElementById("help-glyph-idle");
  const gb = document.getElementById("help-glyph-busy");
  const go = document.getElementById("help-glyph-ok");
  if (gi) gi.textContent = GLYPHS.idle || "◣";
  if (gb) gb.textContent = GLYPHS.busy || "◢";
  if (go) go.textContent = GLYPHS.ok || "◤";
  renderHelpHotkeys();
  document.getElementById("help-modal").classList.add("open");
};

function renderHelpHotkeys() {
  const wrap = document.getElementById("help-hotkeys");
  if (!wrap) return;
  const entries = Object.keys(HOTKEYS)
    .map(aid => ({aid, b: HOTKEYS[aid]}))
    .filter(x => x.b && x.b.mods && x.b.key)
    .map(x => ({label: hkLabelForAction(x.aid), combo: hkComboFmt(x.b.mods, x.b.key)}))
    .sort((a, b) => a.label.toLowerCase().localeCompare(b.label.toLowerCase()));
  if (!HOTKEYS_ENABLED) {
    wrap.innerHTML = '<p style="color:var(--blue-ice);">Hotkeys are currently <strong>OFF</strong>' +
      (entries.length ? ' — ' + entries.length + ' binding(s) saved but inactive.' : '.') +
      ' Toggle them on in the Hotkey Manager.</p>';
    return;
  }
  if (!entries.length) {
    wrap.innerHTML = '<p style="color:var(--blue-ice);">No hotkeys are bound yet. Open <strong>⌘ HOTKEYS</strong> to set one up.</p>';
    return;
  }
  wrap.innerHTML = '<p>Currently bound:</p><ul>' +
    entries.map(e => '<li><kbd>' + escapeHtml(e.combo) + '</kbd> — ' + escapeHtml(e.label) + '</li>').join("") +
    '</ul>';
}

function closeHelp() {
  document.getElementById("help-modal").classList.remove("open");
}

function showHotkeys() { openHotkeyManager(); }

function closeHotkeys() {
  document.getElementById("hotkey-modal").classList.remove("open");
}

// ── Hotkey manager ─────────────────────────────────────
const HK_RESERVED = [
  // {mods, key, why}
  {mods:["cmd"], key:"Q", why:"Quit"},
  {mods:["cmd"], key:"W", why:"Close window"},
  {mods:["cmd"], key:"C", why:"Copy"},
  {mods:["cmd"], key:"V", why:"Paste"},
  {mods:["cmd"], key:"X", why:"Cut"},
  {mods:["cmd"], key:"A", why:"Select all"},
  {mods:["cmd"], key:"Z", why:"Undo"},
  {mods:["cmd"], key:"S", why:"Save"},
  {mods:["cmd"], key:"N", why:"New window"},
  {mods:["cmd"], key:"T", why:"New tab"},
  {mods:["cmd"], key:"SPACE", why:"Spotlight"},
  {mods:["cmd"], key:"TAB", why:"App switcher"},
];

function hkComboFmt(mods, key) {
  if (!mods || !key) return "—";
  let out = "";
  const ml = (mods || []).map(m => m.toLowerCase());
  if (ml.includes("ctrl") || ml.includes("control")) out += "⌃";
  if (ml.includes("alt") || ml.includes("opt")) out += "⌥";
  if (ml.includes("shift")) out += "⇧";
  if (ml.includes("cmd")) out += "⌘";
  return out + (key || "").toUpperCase();
}

function hkComboKey(mods, key) {
  const ml = (mods || []).map(m => m.toLowerCase()).filter(m =>
    ["cmd","alt","opt","ctrl","control","shift"].includes(m)
  );
  const norm = ml.map(m => (m==="opt"?"alt":(m==="control"?"ctrl":m)));
  norm.sort();
  return norm.join("+") + ":" + (key || "").toUpperCase();
}

function hkFindCollision(mods, key, exceptAction) {
  const target = hkComboKey(mods, key);
  for (const aid in HOTKEYS) {
    if (aid === exceptAction) continue;
    const b = HOTKEYS[aid];
    if (hkComboKey(b.mods, b.key) === target) return aid;
  }
  return null;
}

function hkFindReserved(mods, key) {
  const target = hkComboKey(mods, key);
  for (const r of HK_RESERVED) {
    if (hkComboKey(r.mods, r.key) === target) return r.why;
  }
  return null;
}

function hkLabelForAction(aid) {
  if (aid.startsWith("menu:")) {
    const t = MENU_TARGETS.find(x => x.id === aid);
    return t ? t.label : aid;
  }
  if (aid.startsWith("prompt:")) {
    const id = aid.slice(7);
    const f = FAVORITES.find(x => x.id === id);
    return f ? (f.title || "(untitled)") : "(missing prompt)";
  }
  if (aid.startsWith("clip:")) {
    const id = aid.slice(5);
    const c = CLIPS.find(x => x.id === id);
    if (!c) return "(missing clip)";
    const body = (c.body || "").replace(/\s+/g, " ").trim();
    return body.length > 60 ? body.slice(0,59) + "…" : (body || "(empty)");
  }
  return aid;
}

window.openHotkeyManager = function() {
  setSection("hotkey-manager");
  const msd = document.getElementById("modal-stardate");
  if (msd) msd.textContent = todayBadge();
  hkSwitchTab(HK_TAB || "menu");
  hkUpdateToggleBtn();
  hkRenderEditPane();
  setTimeout(() => {
    const cap = document.getElementById("hk-capture");
    if (cap) cap.focus();
  }, 30);
};

function hkClose() {
  HK_SELECTED = null;
  HK_PENDING = null;
  setSection("list");
}

function hkSwitchTab(tab) {
  HK_TAB = tab;
  document.querySelectorAll(".hk-tab").forEach(el => {
    el.classList.toggle("hk-tab--active", el.dataset.hkTab === tab);
  });
  hkRenderList();
}

function hkRefreshIfOpen() {
  const el = document.getElementById("hotkey-manager");
  if (el && el.classList.contains("open")) {
    hkRenderList();
    hkUpdateToggleBtn();
    hkRenderEditPane();
  }
}

function hkAllTargetsForTab() {
  if (HK_TAB === "menu") return MENU_TARGETS.map(t => ({id: t.id, label: t.label}));
  if (HK_TAB === "prompt") return FAVORITES.map(f => ({id: "prompt:" + f.id, label: f.title || "(untitled)"}));
  if (HK_TAB === "clip") return CLIPS.map(c => {
    const body = (c.body || "").replace(/\s+/g, " ").trim();
    const lbl = body.length > 60 ? body.slice(0,59) + "…" : (body || "(empty)");
    return {id: "clip:" + c.id, label: lbl};
  });
  return [];
}

function hkRenderList() {
  const list = document.getElementById("hk-list");
  if (!list) return;
  const items = hkAllTargetsForTab();
  const f = HK_FILTER.trim().toLowerCase();
  const filtered = f ? items.filter(x => x.label.toLowerCase().includes(f)) : items;
  if (!filtered.length) {
    list.innerHTML = '<div class="hk-empty">No targets.</div>';
    return;
  }
  list.innerHTML = filtered.map(it => {
    const b = HOTKEYS[it.id];
    const combo = b ? hkComboFmt(b.mods, b.key) : "";
    const sel = it.id === HK_SELECTED ? " hk-row--selected" : "";
    const bound = combo ? '<span class="hk-row-combo">' + escapeHtml(combo) + '</span>' : '<span class="hk-row-unbound">—</span>';
    return '<div class="hk-row' + sel + '" data-hkid="' + escapeHtml(it.id) + '">' +
           '<span class="hk-row-label">' + escapeHtml(it.label) + '</span>' +
           bound + '</div>';
  }).join("");
}

function hkSelect(action_id) {
  HK_SELECTED = action_id;
  HK_PENDING = null;
  hkRenderList();
  hkRenderEditPane();
  setTimeout(() => {
    const cap = document.getElementById("hk-capture");
    if (cap) cap.focus();
  }, 30);
}

function hkRenderEditPane() {
  const nameEl = document.getElementById("hk-target-name");
  const curEl = document.getElementById("hk-current-combo");
  const cap = document.getElementById("hk-capture");
  const warn = document.getElementById("hk-warn");
  const saveBtn = document.getElementById("hk-save-btn");
  const unbindBtn = document.getElementById("hk-unbind-btn");
  if (!nameEl) return;
  if (!HK_SELECTED) {
    nameEl.textContent = "—";
    curEl.textContent = "—";
    cap.textContent = "Pick a target on the left.";
    warn.textContent = "";
    saveBtn.disabled = true;
    unbindBtn.disabled = true;
    return;
  }
  nameEl.textContent = hkLabelForAction(HK_SELECTED);
  const cur = HOTKEYS[HK_SELECTED];
  curEl.textContent = cur ? hkComboFmt(cur.mods, cur.key) : "—";
  unbindBtn.disabled = !cur;
  if (HK_PENDING) {
    cap.textContent = hkComboFmt(HK_PENDING.mods, HK_PENDING.key);
    const collisionAid = hkFindCollision(HK_PENDING.mods, HK_PENDING.key, HK_SELECTED);
    const reservedWhy = hkFindReserved(HK_PENDING.mods, HK_PENDING.key);
    let msg = "";
    let block = false;
    if (collisionAid) {
      msg = "⚠ Already bound to: " + hkLabelForAction(collisionAid);
      block = true;
    } else if (reservedWhy) {
      msg = "⚠ This combo is commonly used by macOS for: " + reservedWhy + ". Save anyway, or pick something less common.";
    }
    warn.textContent = msg;
    saveBtn.disabled = block;
  } else {
    cap.textContent = "Click here, then press a key combo";
    warn.textContent = "";
    saveBtn.disabled = true;
  }
}

function hkOnCaptureKeydown(e) {
  if (!HK_SELECTED) return;
  // Bare modifier presses don't commit
  const code = e.code || "";
  e.preventDefault();
  e.stopPropagation();
  if (e.key === "Escape") {
    HK_PENDING = null;
    hkRenderEditPane();
    return;
  }
  const mods = [];
  if (e.metaKey) mods.push("cmd");
  if (e.altKey) mods.push("alt");
  if (e.ctrlKey) mods.push("ctrl");
  if (e.shiftKey) mods.push("shift");
  let key = null;
  if (code.startsWith("Key")) key = code.slice(3);
  else if (code.startsWith("Digit")) key = code.slice(5);
  else if (code === "Space") key = "SPACE";
  else if (code === "Tab") key = "TAB";
  else if (code === "Enter") key = "RETURN";
  else if (code.startsWith("F") && /^F\d{1,2}$/.test(code)) key = code;
  if (!key) return;          // modifier-only or unsupported key
  if (!mods.length) return;  // require at least one modifier
  HK_PENDING = {mods, key};
  hkRenderEditPane();
}

function hkClearCapture() {
  HK_PENDING = null;
  hkRenderEditPane();
}

function hkSaveBinding() {
  if (!HK_SELECTED || !HK_PENDING) return;
  const pending = HK_PENDING;
  send("hotkey_set", {action_id: HK_SELECTED, mods: pending.mods, key: pending.key});
  // Optimistically reflect the binding in the UI — Python reload will confirm.
  HOTKEYS[HK_SELECTED] = {mods: pending.mods, key: pending.key};
  HK_PENDING = null;
  hkRenderList();
  hkRenderEditPane();
}

function hkUnbindCurrent() {
  if (!HK_SELECTED) return;
  if (!HOTKEYS[HK_SELECTED]) return;
  send("hotkey_unbind", {action_id: HK_SELECTED});
}

function hkUnbindAll() {
  if (!confirm("Unbind every hotkey?")) return;
  send("hotkey_unbind_all", {});
}

function hkToggleEnabled() {
  send("hotkey_set_enabled", {enabled: !HOTKEYS_ENABLED});
}

function hkUpdateToggleBtn() {
  const btn = document.getElementById("hk-toggle");
  if (!btn) return;
  btn.textContent = "HOTKEYS: " + (HOTKEYS_ENABLED ? "ON" : "OFF");
  btn.classList.toggle("hk-toggle--off", !HOTKEYS_ENABLED);
}

document.addEventListener("DOMContentLoaded", () => {
  const cap = document.getElementById("hk-capture");
  if (cap) cap.addEventListener("keydown", hkOnCaptureKeydown);
  const f = document.getElementById("hk-search");
  if (f) f.addEventListener("input", (e) => { HK_FILTER = e.target.value; hkRenderList(); });
  const list = document.getElementById("hk-list");
  if (list) list.addEventListener("click", (e) => {
    const row = e.target.closest("[data-hkid]");
    if (row) hkSelect(row.dataset.hkid);
  });
});

function copyCmd(id, btn) {
  const el = document.getElementById(id);
  if (!el) return;
  navigator.clipboard.writeText(el.textContent).then(() => {
    const orig = btn.textContent;
    btn.classList.add("flash");
    btn.textContent = "COPIED";
    setTimeout(() => { btn.classList.remove("flash"); btn.textContent = orig; }, 900);
  }).catch(() => {
    // fallback: select text
    const r = document.createRange();
    r.selectNodeContents(el);
    const sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(r);
  });
}

document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") { closeHotkeys(); closeHelp(); }
});

window.consoleLoad = function(payload) {
  // Backward compat: if a bare array arrives, treat as favorites
  if (Array.isArray(payload)) {
    FAVORITES = payload;
    CATEGORIES = [];
    CLIPS = [];
  } else if (payload && typeof payload === "object") {
    FAVORITES = payload.favorites || [];
    CATEGORIES = payload.categories || [];
    CLIPS = payload.clips || [];
    REFINERS = payload.refiners || [];
    HOTKEYS = payload.hotkeys || {};
    if (typeof payload.hotkeys_enabled === "boolean") HOTKEYS_ENABLED = payload.hotkeys_enabled;
    if (Array.isArray(payload.menu_targets)) MENU_TARGETS = payload.menu_targets;
    if (payload.glyphs && typeof payload.glyphs === "object") GLYPHS = payload.glyphs;
    if (typeof payload.help_title === "string" && payload.help_title) HELP_TITLE = payload.help_title;
    if (typeof payload.date_label === "string") DATE_LABEL = payload.date_label;
    if (typeof payload.archive_title === "string" && payload.archive_title) ARCHIVE_TITLE = payload.archive_title;
    if (Array.isArray(payload.providers)) PROVIDERS = payload.providers;
    if (typeof payload.active_provider === "string") ACTIVE_PROVIDER = payload.active_provider;
    if (typeof payload.active_model === "string") ACTIVE_MODEL = payload.active_model;
    if (payload.theme) {
      applyTheme(payload.theme);
    }
  }
  refreshDateBadges();
  render();
  if (window.hkRefreshIfOpen) hkRefreshIfOpen();
  const cm = document.getElementById("cat-manager");
  if (cm && cm.classList.contains("open")) renderCatRows();
  const hm = document.getElementById("help-modal");
  if (hm && hm.classList.contains("open")) renderHelpHotkeys();
};

function applyTheme(name) {
  const known = ["lcars","nes","bbs","dark","light","macse","tandy"];
  if (!known.includes(name)) name = "lcars";
  document.body.className = "theme-" + name;
  const sel = document.getElementById("theme-select");
  if (sel && sel.value !== name) sel.value = name;
}

function changeTheme(name) {
  applyTheme(name);
  send("theme_changed", {theme: name});
}

window.applyTheme = applyTheme;

function setArchiveTitle(title) {
  if (typeof title === "string" && title) ARCHIVE_TITLE = title;
  const at = document.getElementById("archive-title");
  if (at) at.textContent = ARCHIVE_TITLE;
}
window.setArchiveTitle = setArchiveTitle;

// initial
render();
send("ready");
</script>
</body>
</html>
"""


class _Bridge(NSObject):
    """Receives messages from JS via WKScriptMessageHandler."""

    def initWithCallback_(self, cb):
        self = objc.super(_Bridge, self).init()
        if self is None:
            return None
        self._cb = cb
        return self

    def userContentController_didReceiveScriptMessage_(self, controller, message):
        try:
            self._cb(dict(message.body()))
        except Exception as e:
            print(f"[console bridge] callback failed: {e}")


class _UIDelegate(NSObject):
    """WKWebView's WKUIDelegate. Without this, JS alert()/confirm()/prompt()
    are silent no-ops in a WKWebView — they only render if the host supplies
    these panel callbacks. Implemented with native NSAlert so the in-page
    confirm() guarding DELETE/RENAME etc. actually returns a value."""

    def webView_runJavaScriptAlertPanelWithMessage_initiatedByFrame_completionHandler_(
        self, webview, message, frame, handler
    ):
        alert = NSAlert.alloc().init()
        alert.setMessageText_(message or "")
        alert.addButtonWithTitle_("OK")
        alert.runModal()
        handler()

    def webView_runJavaScriptConfirmPanelWithMessage_initiatedByFrame_completionHandler_(
        self, webview, message, frame, handler
    ):
        alert = NSAlert.alloc().init()
        alert.setMessageText_(message or "")
        alert.addButtonWithTitle_("OK")
        alert.addButtonWithTitle_("Cancel")
        ok = alert.runModal() == NSAlertFirstButtonReturn
        handler(bool(ok))

    def webView_runJavaScriptTextInputPanelWithPrompt_defaultText_initiatedByFrame_completionHandler_(
        self, webview, prompt, default_text, frame, handler
    ):
        alert = NSAlert.alloc().init()
        alert.setMessageText_(prompt or "")
        alert.addButtonWithTitle_("OK")
        alert.addButtonWithTitle_("Cancel")
        field = NSTextField.alloc().initWithFrame_(NSMakeRect(0, 0, 300, 24))
        field.setStringValue_(default_text or "")
        alert.setAccessoryView_(field)
        if alert.runModal() == NSAlertFirstButtonReturn:
            handler(field.stringValue())
        else:
            handler(None)


class ConsoleWindow:
    """Owns the NSWindow + WKWebView. Singleton-friendly: call .show() to
    create-or-bring-forward, .reload(favorites) to push new data."""

    def __init__(self, on_message, initial_theme=DEFAULT_THEME):
        """on_message(payload: dict) — called for every JS bridge message."""
        self._window = None
        self._webview = None
        self._bridge = None
        self._ui_delegate = None
        self._on_message = on_message
        self._pending_data = None
        self._fire_create_on_ready = None  # str (prefill body) or None
        self._fire_clip_on_ready = None  # str or None
        self._fire_clips_on_ready = False
        self._fire_hotkeys_on_ready = False
        self._fire_refiners_on_ready = False
        self._fire_categories_on_ready = False
        self._fire_help_on_ready = False
        self._fire_quick_question_on_ready = False
        self._initial_theme = initial_theme

    def show(self, payload, auto_create=False, create_text=None, auto_edit_clip=False, clip_text=None, open_clips=False, open_hotkeys=False, open_refiners=False, open_categories=False, open_help=False, open_quick_question=False):
        first_build = self._window is None
        if first_build:
            self._build()
        self._pending_data = payload
        self._push_data()
        self._window.makeKeyAndOrderFront_(None)
        NSApp.activateIgnoringOtherApps_(True)
        if auto_create:
            if first_build:
                # Carry the prefill body across the first-build ready delay.
                # Use a sentinel so an empty-string prefill still fires.
                self._fire_create_on_ready = create_text if create_text is not None else ""
            else:
                self.fire_create_now(create_text or "")
        if auto_edit_clip:
            if first_build:
                self._fire_clip_on_ready = clip_text or ""
            else:
                self.open_clipboard_editor(clip_text or "")
        if open_clips:
            if first_build:
                self._fire_clips_on_ready = True
            else:
                self._fire("if (window.openClipsView) window.openClipsView();")
        if open_hotkeys:
            if first_build:
                self._fire_hotkeys_on_ready = True
            else:
                self._fire("if (window.openHotkeyManager) window.openHotkeyManager();")
        if open_refiners:
            if first_build:
                self._fire_refiners_on_ready = True
            else:
                self._fire("if (window.openRefinersView) window.openRefinersView();")
        if open_categories:
            if first_build:
                self._fire_categories_on_ready = True
            else:
                self._fire("if (window.openCatManager) window.openCatManager();")
        if open_help:
            if first_build:
                self._fire_help_on_ready = True
            else:
                self._fire("if (window.showHelp) window.showHelp();")
        if open_quick_question:
            if first_build:
                self._fire_quick_question_on_ready = True
            else:
                self._fire("if (window.openQuickQuestion) window.openQuickQuestion();")

    def open_clipboard_editor(self, text):
        self._fire(f"if (window.startClipboardEditor) window.startClipboardEditor({json.dumps(text)});")

    def push_refinement(self, text):
        self._fire(f"if (window.applyRefinement) window.applyRefinement({json.dumps(text)});")

    def push_quick_answer(self, text):
        self._fire(f"if (window.applyQuickAnswer) window.applyQuickAnswer({json.dumps(text)});")

    def clip_busy_done(self, status_text=None):
        if status_text is None:
            self._fire("if (window.clipBusyDone) window.clipBusyDone();")
        else:
            self._fire(f"if (window.clipBusyDone) window.clipBusyDone({json.dumps(status_text)});")

    def close_clipboard_editor(self):
        self._fire("if (window.clipCloseFromHost) window.clipCloseFromHost();")

    def push_creator_improvement(self, text):
        self._fire(f"if (window.applyCreatorImprovement) window.applyCreatorImprovement({json.dumps(text)});")

    def creator_busy_done(self):
        self._fire("if (window.creatorBusyDone) window.creatorBusyDone();")

    def push_edit_refinement(self, text):
        self._fire(f"if (window.applyEditRefinement) window.applyEditRefinement({json.dumps(text)});")

    def edit_busy_done(self):
        self._fire("if (window.editBusyDone) window.editBusyDone();")

    def set_theme(self, name, window_title=None):
        """Push a theme change into the live WebView (no rebuild needed)."""
        if self._window is not None and window_title:
            self._window.setTitle_(window_title)
        if self._webview is None:
            return
        self._fire(f"if (window.applyTheme) window.applyTheme({json.dumps(name)});")
        if window_title:
            self._fire(
                f"if (window.setArchiveTitle) window.setArchiveTitle({json.dumps(window_title)});"
            )

    def fire_create_now(self, prefill=""):
        """Open the New Prompt creator, optionally pre-filling the body. Called
        directly, or from the bridge once the WebView reports ready and a queued
        open-create request was set."""
        self._fire(f"if (window.startCreate) window.startCreate({json.dumps(prefill)});")

    def _fire(self, js):
        if self._webview is not None:
            self._webview.evaluateJavaScript_completionHandler_(js, None)

    def reload(self, payload):
        self._pending_data = payload
        if self._webview is not None:
            self._push_data()

    def _build(self):
        screen_frame = NSScreen.mainScreen().visibleFrame()
        w, h = 1000, 820
        x = screen_frame.origin.x + (screen_frame.size.width - w) / 2
        y = screen_frame.origin.y + (screen_frame.size.height - h) / 2
        rect = NSMakeRect(x, y, w, h)

        style = (
            NSWindowStyleMaskTitled
            | NSWindowStyleMaskClosable
            | NSWindowStyleMaskMiniaturizable
            | NSWindowStyleMaskResizable
        )
        window = NSWindow.alloc().initWithContentRect_styleMask_backing_defer_(
            rect, style, NSBackingStoreBuffered, False
        )
        title = THEMES.get(self._initial_theme, {}).get("window_title", "LCARS // Prompt Archive")
        window.setTitle_(title)
        window.setBackgroundColor_(NSColor.blackColor())
        window.setReleasedWhenClosed_(False)

        config = WKWebViewConfiguration.alloc().init()
        ucc = WKUserContentController.alloc().init()
        bridge = _Bridge.alloc().initWithCallback_(self._on_message)
        ucc.addScriptMessageHandler_name_(bridge, "console")
        config.setUserContentController_(ucc)

        webview = WKWebView.alloc().initWithFrame_configuration_(
            window.contentView().bounds(), config
        )
        ui_delegate = _UIDelegate.alloc().init()
        webview.setUIDelegate_(ui_delegate)
        webview.setAutoresizingMask_(0x12)  # width+height resizable
        # Make WebView background transparent so window black shows through edges
        try:
            webview.setValue_forKey_(False, "drawsBackground")
        except Exception:
            pass
        window.contentView().addSubview_(webview)

        from datetime import datetime, timezone
        sd = datetime.now(timezone.utc).strftime("%y.%m.%d")
        css = "\n".join(CSS_THEMES.values())
        html = HTML_TEMPLATE.replace("__PLACEHOLDER__", sd).replace("__THEME_CSS__", css)
        # Apply initial body class on the inline <body> tag
        html = html.replace('<body>', f'<body class="theme-{self._initial_theme}">', 1)
        webview.loadHTMLString_baseURL_(html, NSURL.URLWithString_("about:blank"))

        self._window = window
        self._webview = webview
        self._bridge = bridge  # retain so it isn't deallocated
        self._ui_delegate = ui_delegate  # retain so it isn't deallocated

    def _push_data(self):
        if self._webview is None or self._pending_data is None:
            return
        payload = json.dumps(self._pending_data)
        js = f"if (window.consoleLoad) {{ window.consoleLoad({payload}); }}"
        self._webview.evaluateJavaScript_completionHandler_(js, None)
