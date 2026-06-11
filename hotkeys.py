"""
Carbon-based global hotkey manager for BarPrompter.

Wraps RegisterEventHotKey via ctypes — no Accessibility/Input Monitoring
permission needed, and works while another app is frontmost.

Usage:
    mgr = HotkeyManager(on_fire=lambda action_id: ...)
    mgr.bind("menu:refine", mods=["cmd", "alt"], key="R")
    mgr.set_enabled(False)  # unregister all without losing config
    mgr.unbind("menu:refine")
    mgr.unbind_all()

`on_fire(action_id)` runs on the main thread (Carbon delivers events on the
main run loop), so calling rumps/AppKit code from it is safe.
"""

import ctypes
import ctypes.util
from ctypes import (
    CFUNCTYPE,
    POINTER,
    Structure,
    byref,
    c_int32,
    c_uint16,
    c_uint32,
    c_void_p,
    cast,
    sizeof,
)

_carbon = ctypes.CDLL("/System/Library/Frameworks/Carbon.framework/Carbon")

# ── Carbon constants ────────────────────────────────────
def _fourcc(s: str) -> int:
    return (ord(s[0]) << 24) | (ord(s[1]) << 16) | (ord(s[2]) << 8) | ord(s[3])

K_EVENT_CLASS_KEYBOARD = _fourcc("keyb")
K_EVENT_HOT_KEY_PRESSED = 5
K_EVENT_PARAM_DIRECT_OBJECT = _fourcc("----")
K_TYPE_EVENT_HOT_KEY_ID = _fourcc("hkid")

CMD_KEY = 1 << 8        # 256
SHIFT_KEY = 1 << 9      # 512
OPTION_KEY = 1 << 11    # 2048
CONTROL_KEY = 1 << 12   # 4096

MOD_FLAGS = {
    "cmd": CMD_KEY,
    "shift": SHIFT_KEY,
    "alt": OPTION_KEY,
    "opt": OPTION_KEY,
    "ctrl": CONTROL_KEY,
    "control": CONTROL_KEY,
}

# Mac virtual keycodes — letters and digits cover the realistic hotkey space.
# Layout-independent: these are *physical* keys (kVK_ANSI_*), not characters.
KEYCODES = {
    "A": 0, "S": 1, "D": 2, "F": 3, "H": 4, "G": 5, "Z": 6, "X": 7, "C": 8,
    "V": 9, "B": 11, "Q": 12, "W": 13, "E": 14, "R": 15, "Y": 16, "T": 17,
    "1": 18, "2": 19, "3": 20, "4": 21, "6": 22, "5": 23, "9": 25, "7": 26,
    "8": 28, "0": 29, "O": 31, "U": 32, "I": 34, "P": 35, "L": 37, "J": 38,
    "K": 40, "N": 45, "M": 46,
    "SPACE": 49, "TAB": 48, "RETURN": 36, "ESC": 53,
    "F1": 122, "F2": 120, "F3": 99, "F4": 118, "F5": 96, "F6": 97,
    "F7": 98, "F8": 100, "F9": 101, "F10": 109, "F11": 103, "F12": 111,
}

# ── ctypes structs ──────────────────────────────────────
class EventHotKeyID(Structure):
    _fields_ = [("signature", c_uint32), ("id", c_uint32)]


class EventTypeSpec(Structure):
    _fields_ = [("eventClass", c_uint32), ("eventKind", c_uint32)]


# Function pointer type for the event handler callback.
_EventHandlerProc = CFUNCTYPE(c_int32, c_void_p, c_void_p, c_void_p)

# ── ctypes function signatures ──────────────────────────
_carbon.GetApplicationEventTarget.restype = c_void_p
_carbon.GetApplicationEventTarget.argtypes = []

_carbon.RegisterEventHotKey.restype = c_int32
_carbon.RegisterEventHotKey.argtypes = [
    c_uint32, c_uint32, EventHotKeyID, c_void_p, c_uint32, POINTER(c_void_p),
]

_carbon.UnregisterEventHotKey.restype = c_int32
_carbon.UnregisterEventHotKey.argtypes = [c_void_p]

_carbon.InstallEventHandler.restype = c_int32
_carbon.InstallEventHandler.argtypes = [
    c_void_p, c_void_p, ctypes.c_uint32, POINTER(EventTypeSpec),
    c_void_p, POINTER(c_void_p),
]

_carbon.GetEventParameter.restype = c_int32
_carbon.GetEventParameter.argtypes = [
    c_void_p, c_uint32, c_uint32, POINTER(c_uint32),
    ctypes.c_uint32, POINTER(ctypes.c_uint32), c_void_p,
]


SIGNATURE = _fourcc("BPmt")  # arbitrary 4-char tag for our hotkey IDs


def _mods_to_flags(mods) -> int:
    flags = 0
    for m in mods or []:
        f = MOD_FLAGS.get(m.lower())
        if f:
            flags |= f
    return flags


def _key_to_code(key: str):
    if key is None:
        return None
    return KEYCODES.get(key.upper())


class HotkeyManager:
    """
    Register global hotkeys via Carbon. Callback fires on the main thread.

    `on_fire(action_id)` is called every time a registered combo is pressed
    while the manager is enabled.
    """

    def __init__(self, on_fire):
        self._on_fire = on_fire
        self._enabled = True
        self._next_id = 1
        # action_id -> (hotkey_ref, hot_id_int, mods, key)
        self._refs = {}
        self._handler_ref = c_void_p()
        self._install_handler()

    def _install_handler(self):
        spec = EventTypeSpec(
            eventClass=K_EVENT_CLASS_KEYBOARD,
            eventKind=K_EVENT_HOT_KEY_PRESSED,
        )
        self._proc = _EventHandlerProc(self._handle_event)
        target = _carbon.GetApplicationEventTarget()
        err = _carbon.InstallEventHandler(
            target,
            cast(self._proc, c_void_p),
            1,
            byref(spec),
            None,
            byref(self._handler_ref),
        )
        if err != 0:
            raise RuntimeError(f"InstallEventHandler failed: {err}")

    def _handle_event(self, _call_ref, event_ref, _user_data):
        hk_id = EventHotKeyID()
        actual_type = c_uint32(0)
        actual_size = ctypes.c_uint32(0)
        err = _carbon.GetEventParameter(
            event_ref,
            K_EVENT_PARAM_DIRECT_OBJECT,
            K_TYPE_EVENT_HOT_KEY_ID,
            byref(actual_type),
            sizeof(EventHotKeyID),
            byref(actual_size),
            byref(hk_id),
        )
        if err != 0:
            return 0
        if not self._enabled:
            return 0
        for action_id, (_ref, hid, _m, _k) in self._refs.items():
            if hid == hk_id.id:
                try:
                    self._on_fire(action_id)
                except Exception:
                    pass
                break
        return 0

    # ── public API ──────────────────────────────────────
    def bind(self, action_id: str, mods, key: str) -> bool:
        """
        Register `action_id` to a combo. Returns True on success.
        Replaces any existing binding for the same action_id.
        """
        self.unbind(action_id)
        flags = _mods_to_flags(mods)
        kc = _key_to_code(key)
        if kc is None or flags == 0:
            return False
        hid = self._next_id
        self._next_id += 1
        ehk = EventHotKeyID(signature=SIGNATURE, id=hid)
        ref = c_void_p()
        if not self._enabled:
            # Save the desired binding without registering with Carbon yet.
            self._refs[action_id] = (None, hid, list(mods), key)
            return True
        target = _carbon.GetApplicationEventTarget()
        err = _carbon.RegisterEventHotKey(
            kc, flags, ehk, target, 0, byref(ref),
        )
        if err != 0:
            return False
        self._refs[action_id] = (ref, hid, list(mods), key)
        return True

    def unbind(self, action_id: str) -> None:
        entry = self._refs.pop(action_id, None)
        if not entry:
            return
        ref, _hid, _m, _k = entry
        if ref is not None:
            _carbon.UnregisterEventHotKey(ref)

    def unbind_all(self) -> None:
        for action_id in list(self._refs.keys()):
            self.unbind(action_id)

    def set_enabled(self, enabled: bool) -> None:
        if enabled == self._enabled:
            return
        if not enabled:
            # Unregister Carbon refs but keep the binding map.
            for action_id, (ref, hid, mods, key) in list(self._refs.items()):
                if ref is not None:
                    _carbon.UnregisterEventHotKey(ref)
                self._refs[action_id] = (None, hid, mods, key)
            self._enabled = False
        else:
            self._enabled = True
            target = _carbon.GetApplicationEventTarget()
            for action_id, (_ref, hid, mods, key) in list(self._refs.items()):
                kc = _key_to_code(key)
                flags = _mods_to_flags(mods)
                if kc is None or flags == 0:
                    continue
                ehk = EventHotKeyID(signature=SIGNATURE, id=hid)
                ref = c_void_p()
                err = _carbon.RegisterEventHotKey(
                    kc, flags, ehk, target, 0, byref(ref),
                )
                if err == 0:
                    self._refs[action_id] = (ref, hid, mods, key)

    def is_enabled(self) -> bool:
        return self._enabled

    def list_bindings(self):
        """Return dict of action_id -> {mods, key} for callers that want to inspect state."""
        return {
            aid: {"mods": list(mods), "key": key}
            for aid, (_ref, _hid, mods, key) in self._refs.items()
        }


def format_combo(mods, key: str) -> str:
    """Render a binding for display: '⌘⌥⇧R'."""
    out = []
    for m in (mods or []):
        ml = m.lower()
        if ml == "ctrl" or ml == "control":
            out.append("⌃")
        elif ml == "alt" or ml == "opt":
            out.append("⌥")
        elif ml == "shift":
            out.append("⇧")
        elif ml == "cmd":
            out.append("⌘")
    out.append((key or "").upper())
    return "".join(out)
