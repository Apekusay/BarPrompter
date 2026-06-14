"""Floating themed toast HUD for background refine operations.

A borderless, non-activating NSPanel that appears top-right under the menu
bar. It shows a "running" state while a refine is in flight, then morphs in
place to a "complete" state that offers an inline Save button (no modal), or
to a "fault" state. Styled per active theme via themes.hud_palette().

The panel is a non-activating utility panel (NSWindowStyleMaskNonactivatingPanel),
so its buttons receive clicks without bringing the (icon-less, accessory) app
forward or stealing focus from the active window.

All AppKit work must run on the main thread. The refine/save flows call the
public methods from worker threads, so every one funnels through _on_main(),
which trampolines onto the main run loop via NSObject's
performSelectorOnMainThread. Button click handlers already run on the main
thread (they're UI events), so they call the internals directly.
"""

import warnings

import objc
from AppKit import (
    NSBackingStoreBuffered,
    NSButton,
    NSColor,
    NSFont,
    NSFontAttributeName,
    NSForegroundColorAttributeName,
    NSPanel,
    NSScreen,
    NSTextField,
    NSView,
    NSWindowStyleMaskBorderless,
    NSWindowStyleMaskNonactivatingPanel,
)
from Foundation import NSAttributedString, NSMakeRect, NSObject

from themes import hud_palette

# Setting a CALayer background from an NSColor.CGColor() makes PyObjC wrap a
# bare CGColorRef, which it flags with ObjCPointerWarning. The wrap is correct
# and harmless here; silence just this category so the app's stderr stays clean.
warnings.filterwarnings("ignore", category=objc.ObjCPointerWarning)


# Window level above normal windows but below the screen-saver. 25 is the
# documented value for NSStatusWindowLevel; hard-coded to avoid an import that
# varies across PyObjC versions.
_STATUS_WINDOW_LEVEL = 25

# Text alignment constants (NSTextAlignment): left / right.
_ALIGN_LEFT = 0
_ALIGN_RIGHT = 1

_HUD_W = 320
_HUD_H = 76
_MARGIN = 12          # gap from screen edges
_CORNER = 10.0


def _ns_color(hexstr):
    """'#rrggbb' -> NSColor (calibrated RGB)."""
    h = hexstr.lstrip("#")
    r = int(h[0:2], 16) / 255.0
    g = int(h[2:4], 16) / 255.0
    b = int(h[4:6], 16) / 255.0
    return NSColor.colorWithCalibratedRed_green_blue_alpha_(r, g, b, 1.0)


def _attr_title(text, color, font):
    """Build an attributed string so a borderless NSButton reads as themed text."""
    return NSAttributedString.alloc().initWithString_attributes_(
        text, {NSForegroundColorAttributeName: color, NSFontAttributeName: font}
    )


class _ButtonTarget(NSObject):
    """Target for the HUD's Save / Dismiss buttons. Holds Python callables set
    by the owning ToastHUD; the action selectors invoke them."""

    def init(self):
        self = objc.super(_ButtonTarget, self).init()
        if self is None:
            return None
        self._on_save = None
        self._on_dismiss = None
        return self

    def save_(self, sender):
        if self._on_save:
            self._on_save()

    def dismiss_(self, sender):
        if self._on_dismiss:
            self._on_dismiss()


class _Dispatcher(NSObject):
    """Trampoline: runs a Python callable on the main thread."""

    def runBlock_(self, block):
        block()


class ToastHUD:
    """Owns a single reusable non-activating NSPanel. Thread-safe entry points:
    show_running / show_done / show_saveable / show_fault / hide_now."""

    def __init__(self, theme="macse"):
        self._theme = theme
        self._panel = None
        self._label = None
        self._save_btn = None
        self._dismiss_btn = None
        self._target = None
        self._dispatcher = _Dispatcher.alloc().init()
        self._on_save = None  # callable set per show_saveable()
        # Monotonic token guarding auto-dismiss: a newer render bumps it, so a
        # stale scheduled hide for a superseded toast no-ops.
        self._gen = 0

    # ── public API (callable from any thread) ──────────────────────

    def set_theme(self, theme):
        self._theme = theme

    def show_running(self, text):
        self._on_main(lambda: self._render("◐  " + text, state="accent",
                                            saveable=False, auto_dismiss=False))

    def show_done(self, text, delay=2.5):
        self._on_main(lambda: self._render("◉  " + text, state="ok",
                                            saveable=False, auto_dismiss=True, delay=delay))

    def show_saveable(self, text, on_save, delay=8.0):
        """Completion state with an inline Save button. on_save() runs on the
        main thread when Save is clicked; it should be quick (spawn a worker)."""
        self._on_save = on_save
        self._on_main(lambda: self._render("◉  " + text, state="ok",
                                            saveable=True, auto_dismiss=True, delay=delay))

    def show_fault(self, text, delay=3.0):
        self._on_main(lambda: self._render("✕  " + text, state="fault",
                                            saveable=False, auto_dismiss=True, delay=delay))

    def hide_now(self):
        self._on_main(self._hide)

    # ── main-thread plumbing ───────────────────────────────────────

    def _on_main(self, fn):
        self._dispatcher.performSelectorOnMainThread_withObject_waitUntilDone_(
            "runBlock:", fn, False
        )

    def _build(self):
        screen = NSScreen.mainScreen().visibleFrame()
        x = screen.origin.x + screen.size.width - _HUD_W - _MARGIN
        y = screen.origin.y + screen.size.height - _HUD_H - _MARGIN
        rect = NSMakeRect(x, y, _HUD_W, _HUD_H)

        # Non-activating panel: buttons take clicks without activating the app
        # or stealing key focus from the frontmost window.
        style = NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
        panel = NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            rect, style, NSBackingStoreBuffered, False
        )
        panel.setLevel_(_STATUS_WINDOW_LEVEL)
        panel.setOpaque_(False)
        panel.setBackgroundColor_(NSColor.clearColor())
        panel.setHasShadow_(True)
        panel.setReleasedWhenClosed_(False)
        panel.setFloatingPanel_(True)
        panel.setBecomesKeyOnlyIfNeeded_(True)
        panel.setHidesOnDeactivate_(False)

        container = NSView.alloc().initWithFrame_(NSMakeRect(0, 0, _HUD_W, _HUD_H))
        container.setWantsLayer_(True)
        container.layer().setCornerRadius_(_CORNER)
        panel.setContentView_(container)

        label = NSTextField.alloc().initWithFrame_(NSMakeRect(18, 26, _HUD_W - 36, 24))
        label.setBezeled_(False)
        label.setDrawsBackground_(False)
        label.setEditable_(False)
        label.setSelectable_(False)
        container.addSubview_(label)

        target = _ButtonTarget.alloc().init()
        target._on_save = self._handle_save_click
        target._on_dismiss = self._hide

        save_btn = NSButton.alloc().initWithFrame_(NSMakeRect(16, 10, 200, 24))
        save_btn.setBordered_(False)
        save_btn.setAlignment_(_ALIGN_LEFT)
        save_btn.setTarget_(target)
        save_btn.setAction_("save:")
        save_btn.setHidden_(True)
        container.addSubview_(save_btn)

        dismiss_btn = NSButton.alloc().initWithFrame_(NSMakeRect(_HUD_W - 16 - 90, 10, 90, 24))
        dismiss_btn.setBordered_(False)
        dismiss_btn.setAlignment_(_ALIGN_RIGHT)
        dismiss_btn.setTarget_(target)
        dismiss_btn.setAction_("dismiss:")
        dismiss_btn.setHidden_(True)
        container.addSubview_(dismiss_btn)

        self._panel = panel
        self._label = label
        self._save_btn = save_btn
        self._dismiss_btn = dismiss_btn
        self._target = target

    def _render(self, message, state, saveable, auto_dismiss, delay=2.5):
        if self._panel is None:
            self._build()

        pal = hud_palette(self._theme)
        fg = _ns_color(pal["fg"])
        self._panel.contentView().layer().setBackgroundColor_(
            _ns_color(pal["bg"]).CGColor()
        )
        # macse is 1-bit: bg/fg never both contrast an accent, so every state
        # uses fg there (its accent/ok/fault are all the ink color anyway).
        color_key = {"accent": "accent", "ok": "ok", "fault": "fault"}.get(state, "fg")
        text_color = _ns_color(pal.get(color_key, pal["fg"]))
        font = NSFont.fontWithName_size_(pal["font"], 15) or NSFont.systemFontOfSize_(15)
        btn_font = NSFont.fontWithName_size_(pal["font"], 13) or NSFont.systemFontOfSize_(13)

        self._label.setStringValue_(message)
        self._label.setTextColor_(text_color)
        self._label.setFont_(font)

        if saveable:
            # Two-line layout: status on top, buttons below.
            self._label.setFrame_(NSMakeRect(18, 42, _HUD_W - 36, 22))
            self._save_btn.setAttributedTitle_(
                _attr_title("＋  Save to Archive", _ns_color(pal["accent"]), btn_font))
            self._dismiss_btn.setAttributedTitle_(
                _attr_title("Dismiss", fg, btn_font))
            self._save_btn.setHidden_(False)
            self._dismiss_btn.setHidden_(False)
        else:
            # Single line, vertically centered.
            self._label.setFrame_(NSMakeRect(18, (_HUD_H - 24) / 2, _HUD_W - 36, 24))
            self._save_btn.setHidden_(True)
            self._dismiss_btn.setHidden_(True)

        # Bump the generation so any in-flight auto-dismiss for a prior toast is
        # invalidated; a running state holds open until the next render.
        self._gen += 1
        gen = self._gen
        self._panel.orderFrontRegardless()

        if auto_dismiss:
            self._dispatcher.performSelector_withObject_afterDelay_(
                "runBlock:", (lambda g=gen: self._hide_if_current(g)), delay
            )

    def _handle_save_click(self):
        cb = self._on_save
        self._on_save = None  # one-shot; prevents double-save on rapid clicks
        if cb:
            cb()

    def _hide_if_current(self, gen):
        if gen == self._gen:
            self._hide()

    def _hide(self):
        self._gen += 1
        self._on_save = None
        if self._panel is not None:
            self._panel.orderOut_(None)
