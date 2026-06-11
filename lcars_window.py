"""
LCARS Library window — a real Cocoa NSWindow + WKWebView that renders
the prompt archive as an LCARS panel.

Bridge:
  JS → Python:  window.webkit.messageHandlers.lcars.postMessage({action, id})
  Python → JS:  webview.evaluateJavaScript_completionHandler_(js, None)
"""

import json

from themes import CSS_THEMES, DEFAULT_THEME, THEMES

import objc
from AppKit import (
    NSApp,
    NSBackingStoreBuffered,
    NSColor,
    NSScreen,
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
.b1 { background: var(--orange); flex: 1.4; }
.b2 { background: var(--lavender); flex: 0.6; }
.b3 { background: var(--tan); flex: 1.0; }
.b4 { background: var(--blue-ice); flex: 0.6; }
.b5 { background: var(--gold); flex: 1.4; }
.b6 { background: var(--peach); flex: 0.6; }
.bottom-spacer { flex: 0.4; background: var(--purple); border-radius: 0 10px 10px 0; }

.cat-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 0 0 auto;
  max-height: 40vh;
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
  border: 2px solid var(--orange);
  border-radius: 0 14px 14px 0;
  padding: 4px 10px;
  font-family: var(--font);
  font-size: 0.78rem;
  letter-spacing: 0.06em;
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
      <div class="block b1">ARCHIVE</div>
      <div class="stat"><span><span class="stat-num" id="count">0</span><br>RECORDS</span></div>
      <div class="block b3" style="cursor:pointer" onclick="setCat('__all__')">ALL ▸</div>
      <div id="cat-list" class="cat-list"></div>
      <div class="cat-actions">
        <button class="cat-btn" id="clips-btn" onclick="openClipsView()">✂ CLIPS <span class="cat-chip-count" id="clips-count">00</span></button>
        <button class="cat-btn cat-btn--alt" onclick="manageCats()">⚙ MANAGE CATEGORIES</button>
        <button class="cat-btn cat-btn--hotkey" onclick="showHotkeys()">⌘ HOTKEYS</button>
      </div>
      <div class="bottom-spacer"></div>
    </aside>

    <main class="main">
      <div class="header-row">
        <div class="header-left">
          <div class="title">PROMPT ARCHIVE</div>
          <button class="pill pill--gold header-newprompt" onclick="startCreate()">＋ NEW PROMPT</button>
        </div>
        <div class="header-right">
          <select id="theme-select" onchange="changeTheme(this.value)" title="Visual skin">
            <option value="lcars">LCARS</option>
            <option value="nes">NES</option>
            <option value="bbs">BBS</option>
            <option value="dark">Dark</option>
            <option value="light">Light</option>
          </select>
          <div class="subtitle" id="stardate">STARDATE __PLACEHOLDER__</div>
        </div>
      </div>

      <div class="search-row">
        <input id="search" placeholder="FILTER ARCHIVE…" autocomplete="off" />
      </div>

      <div class="creator" id="creator">
        <div class="creator-head">
          <span>NEW RECORD</span>
          <span class="creator-sd">SD <span id="creator-sd">—</span></span>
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
            <button class="pill pill--blue" id="creator-improve" onclick="improveCreate()">IMPROVE</button>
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

      <div class="list" id="list"></div>
    </main>
  </div>

  <div class="modal-backdrop" id="hotkey-modal" onclick="if(event.target===this) closeHotkeys()">
    <div class="modal">
      <div class="modal-head">
        <span>⌘ HOTKEY SETUP — STARDATE <span id="modal-stardate">—</span></span>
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
          <li>Name the shortcut (e.g. "Open LCARS Library").</li>
          <li>Click the <strong>(i)</strong> info icon at the top of the editor → check <strong>"Use as Quick Action"</strong>.</li>
          <li>Open <strong>System Settings → Keyboard → Keyboard Shortcuts → Services → General</strong>, find your shortcut, click "none", and press your hotkey (e.g. <kbd>⌃</kbd>+<kbd>⌥</kbd>+<kbd>⌘</kbd>+<kbd>L</kbd>).</li>
        </ol>

        <h3>Trigger commands</h3>
        <p>Paste exactly one into the shell script action:</p>

        <div class="copy-row">
          <pre id="cmd-open">touch "$HOME/Library/Application Support/BarPrompter/triggers/open-library"</pre>
          <button class="copy-mini" onclick="copyCmd('cmd-open', this)">COPY</button>
        </div>
        <p style="margin-top:-8px;color:var(--blue-ice);font-size:0.8rem;">↑ Open the LCARS Library window</p>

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
        <pre>touch ~/Library/Application\ Support/BarPrompter/triggers/open-library</pre>
      </div>
      <div class="modal-foot">
        <button class="pill" onclick="closeHotkeys()">DONE</button>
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
let FAVORITES = [];
let CATEGORIES = [];
let CLIPS = [];
let FILTER = "";
let ACTIVE_CAT = "__all__";

function send(action, payload) {
  try {
    window.webkit.messageHandlers.lcars.postMessage(Object.assign({action}, payload || {}));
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

function formatStardate(iso) {
  if (!iso) return "—";
  try {
    const d = new Date(iso);
    const year = d.getUTCFullYear();
    const start = new Date(Date.UTC(year, 0, 0));
    const diff = (d - start) / 86400000;
    return year + "." + String(Math.floor(diff)).padStart(3, "0");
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
  const clipsBtn = document.getElementById("clips-btn");
  if (clipsBtn) clipsBtn.classList.toggle("cat-btn--active", ACTIVE_CAT === "__clips__");
  if (ACTIVE_CAT === "__clips__") { renderClips(); return; }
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
  document.getElementById("count").textContent = String(FAVORITES.length).padStart(2, "0");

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
    const date = formatStardate(item.created_at);
    const rawTitle = (item.title || "").replace(/"/g, "&quot;");
    return `
      <div class="panel" data-id="${item.id}">
        <div class="panel-head" onclick="toggle('${item.id}')">
          <div class="panel-row panel-row--meta">
            <span class="panel-idx">${idx}</span>
            <span class="panel-cat">${cat}</span>
            <span class="panel-title">${title}</span>
            <span class="panel-stardate">SD ${date}</span>
            <span class="expand-chevron">▸</span>
          </div>
          <div class="panel-row panel-row--actions" onclick="event.stopPropagation()">
            <span class="panel-actions">
              <button class="pill" onclick="copyItem('${item.id}', event)">COPY</button>
              <button class="pill pill--gold" onclick="startEdit('${item.id}', event)">EDIT</button>
              <button class="pill pill--violet" onclick="rename('${item.id}', event)">RENAME</button>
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
            <button class="pill" onclick="commitEdit('${item.id}', event)">SAVE</button>
            <button class="pill pill--alert" onclick="cancelEdit('${item.id}', event)">CANCEL</button>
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
  document.getElementById("count").textContent = String(CLIPS.length).padStart(2, "0");
  let pool = CLIPS.slice();
  pool.sort((a, b) => (b.created_at || "").localeCompare(a.created_at || ""));
  const f = FILTER.toLowerCase();
  const filtered = !f ? pool : pool.filter(x => (x.body || "").toLowerCase().includes(f));
  if (!filtered.length) {
    list.innerHTML = '<div class="empty">' +
      (CLIPS.length ? "NO MATCHING CLIPS" : "NO CLIPS — SAVE ONE FROM THE CLIPBOARD EDITOR") +
      "</div>";
    return;
  }
  list.innerHTML = filtered.map((clip, i) => {
    const idx = String(i + 1).padStart(2, "0");
    const body = escapeHtml(clip.body || "");
    const date = formatStardate(clip.created_at);
    return `
      <div class="panel panel--clip" data-clip-id="${clip.id}">
        <div class="panel-head">
          <div class="panel-row panel-row--meta">
            <span class="panel-idx">${idx}</span>
            <span class="panel-cat">CLIP</span>
            <span class="panel-stardate">SD ${date}</span>
          </div>
          <div class="panel-row panel-row--actions">
            <span class="panel-actions">
              <button class="pill" onclick="clipCopyItem('${clip.id}')">COPY</button>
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

// Mutually-exclusive sections: only one of creator/clip-editor/cat-manager/list visible at a time.
function setSection(name) {
  ["creator", "clip-editor", "cat-manager"].forEach(id => {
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

function newCategory() { openCatManager(true); }
function manageCats()  { openCatManager(false); }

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

function todayStardate() {
  const d = new Date();
  const start = new Date(Date.UTC(d.getUTCFullYear(), 0, 0));
  const diff = (d - start) / 86400000;
  return d.getUTCFullYear() + "." + String(Math.floor(diff)).padStart(3, "0");
}

window.startCreate = function() {
  setSection("creator");
  const c = document.getElementById("creator");
  document.getElementById("creator-sd").textContent = todayStardate();
  // Pre-fill category with the current filter, if any
  const catInput = document.getElementById("creator-category");
  catInput.value = (ACTIVE_CAT && ACTIVE_CAT !== "__all__") ? ACTIVE_CAT : "";
  // Refresh datalist of existing categories
  const dl = document.getElementById("creator-cat-list");
  dl.innerHTML = (CATEGORIES || []).map(c => `<option value="${escapeAttr(c)}">`).join("");
  document.getElementById("creator-title").value = "";
  document.getElementById("creator-body").value = "";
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
  if (btn) btn.textContent = busy ? "IMPROVING…" : "IMPROVE";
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

function rename(id, ev) {
  if (ev) ev.stopPropagation();
  const item = FAVORITES.find(x => x.id === id);
  const next = prompt("New title:", item ? item.title : "");
  if (next && next.trim()) send("rename", {id, title: next.trim()});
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

function showHotkeys() {
  const m = document.getElementById("hotkey-modal");
  document.getElementById("modal-stardate").textContent =
    document.getElementById("stardate").textContent.replace(/^STARDATE\s*/, "");
  m.classList.add("open");
}

function closeHotkeys() {
  document.getElementById("hotkey-modal").classList.remove("open");
}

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
  if (e.key === "Escape") closeHotkeys();
});

window.lcarsLoad = function(payload) {
  // Backward compat: if a bare array arrives, treat as favorites
  if (Array.isArray(payload)) {
    FAVORITES = payload;
    CATEGORIES = [];
    CLIPS = [];
  } else if (payload && typeof payload === "object") {
    FAVORITES = payload.favorites || [];
    CATEGORIES = payload.categories || [];
    CLIPS = payload.clips || [];
    if (payload.theme) {
      applyTheme(payload.theme);
    }
  }
  render();
  const cm = document.getElementById("cat-manager");
  if (cm && cm.classList.contains("open")) renderCatRows();
};

function applyTheme(name) {
  const known = ["lcars","nes","bbs","dark","light"];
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
            print(f"[lcars bridge] callback failed: {e}")


class LCARSWindow:
    """Owns the NSWindow + WKWebView. Singleton-friendly: call .show() to
    create-or-bring-forward, .reload(favorites) to push new data."""

    def __init__(self, on_message, initial_theme=DEFAULT_THEME):
        """on_message(payload: dict) — called for every JS bridge message."""
        self._window = None
        self._webview = None
        self._bridge = None
        self._on_message = on_message
        self._pending_data = None
        self._fire_create_on_ready = False
        self._fire_clip_on_ready = None  # str or None
        self._fire_clips_on_ready = False
        self._initial_theme = initial_theme

    def show(self, payload, auto_create=False, auto_edit_clip=False, clip_text=None, open_clips=False):
        first_build = self._window is None
        if first_build:
            self._build()
        self._pending_data = payload
        self._push_data()
        self._window.makeKeyAndOrderFront_(None)
        NSApp.activateIgnoringOtherApps_(True)
        if auto_create:
            if first_build:
                self._fire_create_on_ready = True
            else:
                self._fire("if (window.startCreate) window.startCreate();")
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

    def open_clipboard_editor(self, text):
        self._fire(f"if (window.startClipboardEditor) window.startClipboardEditor({json.dumps(text)});")

    def push_refinement(self, text):
        self._fire(f"if (window.applyRefinement) window.applyRefinement({json.dumps(text)});")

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

    def set_theme(self, name, window_title=None):
        """Push a theme change into the live WebView (no rebuild needed)."""
        if self._window is not None and window_title:
            self._window.setTitle_(window_title)
        if self._webview is None:
            return
        self._fire(f"if (window.applyTheme) window.applyTheme({json.dumps(name)});")

    def fire_create_now(self):
        """Called from the bridge once the WebView reports ready and a queued
        open-create request was set."""
        self._fire("if (window.startCreate) window.startCreate();")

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
        ucc.addScriptMessageHandler_name_(bridge, "lcars")
        config.setUserContentController_(ucc)

        webview = WKWebView.alloc().initWithFrame_configuration_(
            window.contentView().bounds(), config
        )
        webview.setAutoresizingMask_(0x12)  # width+height resizable
        # Make WebView background transparent so window black shows through edges
        try:
            webview.setValue_forKey_(False, "drawsBackground")
        except Exception:
            pass
        window.contentView().addSubview_(webview)

        from datetime import datetime, timezone
        sd = datetime.now(timezone.utc).strftime("%Y.%j")
        css = "\n".join(CSS_THEMES.values())
        html = HTML_TEMPLATE.replace("__PLACEHOLDER__", sd).replace("__THEME_CSS__", css)
        # Apply initial body class on the inline <body> tag
        html = html.replace('<body>', f'<body class="theme-{self._initial_theme}">', 1)
        webview.loadHTMLString_baseURL_(html, NSURL.URLWithString_("about:blank"))

        self._window = window
        self._webview = webview
        self._bridge = bridge  # retain so it isn't deallocated

    def _push_data(self):
        if self._webview is None or self._pending_data is None:
            return
        payload = json.dumps(self._pending_data)
        js = f"if (window.lcarsLoad) {{ window.lcarsLoad({payload}); }}"
        self._webview.evaluateJavaScript_completionHandler_(js, None)
