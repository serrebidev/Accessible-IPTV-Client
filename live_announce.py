"""Make the screen reader speak a static text control's current label.

NVDA ignores EVENT_SYSTEM_ALERT unless the object's role is Alert, so the alert
alone left player status and subtitle cues silent there. A live-region change is
read as plain text. The alert stays for readers that rely on it. Either way only a
control inside the foreground window is read.

On macOS, post an AppKit announcement for VoiceOver. wx.Accessible's
notification API implements MSAA and cannot deliver a VoiceOver announcement.
"""

import ctypes
from functools import lru_cache
import logging
import sys

import wx

LOG = logging.getLogger(__name__)
EVENT_OBJECT_LIVEREGIONCHANGED = 0x8019
OBJID_CLIENT = -4
_SYSTEM_FRAMEWORKS = "/System/Library/Frameworks"
_SYSTEM_LIBRARIES = "/usr/lib"


class _MacAccessibility:
    def __init__(self) -> None:
        # Use the system frameworks directly so the bundled app needs no
        # additional Python dependency. Load them only on the macOS path.
        appkit = ctypes.CDLL(f"{_SYSTEM_FRAMEWORKS}/AppKit.framework/AppKit")
        cf = ctypes.CDLL(f"{_SYSTEM_FRAMEWORKS}/CoreFoundation.framework/CoreFoundation")
        objc = ctypes.CDLL(f"{_SYSTEM_LIBRARIES}/libobjc.A.dylib")
        pointer = ctypes.c_void_p
        self.app = pointer.in_dll(appkit, "NSApp")
        objc.sel_registerName.argtypes = [ctypes.c_char_p]
        objc.sel_registerName.restype = pointer
        self._active_selector = objc.sel_registerName(b"isActive")
        self._application_is_active = ctypes.CFUNCTYPE(ctypes.c_bool, pointer, pointer)(
            ("objc_msgSend", objc))
        self.notification = pointer.in_dll(appkit, "NSAccessibilityAnnouncementRequestedNotification")
        self.announcement_key = pointer.in_dll(appkit, "NSAccessibilityAnnouncementKey")
        self.priority_key = pointer.in_dll(appkit, "NSAccessibilityPriorityKey")
        self.key_callbacks = ctypes.byref(ctypes.c_byte.in_dll(cf, "kCFTypeDictionaryKeyCallBacks"))
        self.value_callbacks = ctypes.byref(ctypes.c_byte.in_dll(cf, "kCFTypeDictionaryValueCallBacks"))

        self.post = appkit.NSAccessibilityPostNotificationWithUserInfo
        self.post.argtypes = [pointer, pointer, pointer]
        self.post.restype = None
        self.string = cf.CFStringCreateWithBytes
        self.string.argtypes = [pointer, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32, ctypes.c_bool]
        self.string.restype = pointer
        self.number = cf.CFNumberCreate
        self.number.argtypes = [pointer, ctypes.c_long, pointer]
        self.number.restype = pointer
        self.dictionary = cf.CFDictionaryCreate
        self.dictionary.argtypes = [pointer, ctypes.POINTER(pointer), ctypes.POINTER(pointer),
                                    ctypes.c_long, pointer, pointer]
        self.dictionary.restype = pointer
        self.release = cf.CFRelease
        self.release.argtypes = [pointer]
        self.release.restype = None

    def is_active(self) -> bool:
        # wx.GetActiveWindow() always returns None on Cocoa. AppKit can
        # report activation even when a native dialog owns the key window.
        return bool(self.app.value and self._application_is_active(self.app, self._active_selector))

    def announce(self, text: str) -> None:
        if not self.app.value:
            return
        encoded = text.encode("utf-8")
        # System constants kCFStringEncodingUTF8, kCFNumberIntType and
        # NSAccessibilityPriorityMedium, respectively.
        text_value = self.string(None, encoded, len(encoded), 0x08000100, False)
        priority = info = None
        try:
            priority = self.number(None, 9, ctypes.byref(ctypes.c_int(50)))
            if text_value and priority:
                pointers = ctypes.c_void_p * 2
                keys = pointers(self.announcement_key.value, self.priority_key.value)
                values = pointers(text_value, priority)
                info = self.dictionary(None, keys, values, len(keys), self.key_callbacks, self.value_callbacks)
                if info:
                    self.post(self.app, self.notification, info)
        finally:
            for value in (info, priority, text_value):
                if value:
                    self.release(value)


@lru_cache(maxsize=1)
def _mac_accessibility() -> _MacAccessibility:
    return _MacAccessibility()


def _announce_mac(text: str) -> None:
    if text and wx.IsMainThread():
        try:
            accessibility = _mac_accessibility()
            if accessibility.is_active():
                accessibility.announce(text)
        except (OSError, ValueError, AttributeError):
            LOG.debug("Could not post a VoiceOver announcement", exc_info=True)


def notify(ctrl: wx.Window) -> None:
    if sys.platform == "darwin":
        if wx.IsMainThread():
            window = wx.GetTopLevelParent(ctrl)
            if window is not None and window.IsActive():
                _announce_mac(ctrl.GetLabel())
        return
    try:
        wx.Accessible.NotifyEvent(wx.ACC_EVENT_SYSTEM_ALERT, ctrl, wx.OBJID_CLIENT, 0)
    except Exception:
        LOG.debug("Could not raise alert event", exc_info=True)
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.NotifyWinEvent(
                EVENT_OBJECT_LIVEREGIONCHANGED, ctrl.GetHandle(), OBJID_CLIENT, 0)
        except Exception:
            LOG.debug("Could not raise live region event", exc_info=True)


def speak(text: str) -> None:
    """Read ``text`` from whichever window of this app is in front (a dialog too)."""
    if sys.platform == "darwin":
        _announce_mac(text)
        return
    win = wx.GetActiveWindow()
    if win is None or not text:
        return
    label = getattr(win, "_live_announcer", None)
    if label is None:
        # Not straight on the top-level window: a second child stops wx from
        # sizing its single panel to fill the window.
        kids = [child for child in win.GetChildren() if not child.IsTopLevel()]
        label = wx.StaticText(kids[0] if kids else win, label="")
        label.Hide()
        win._live_announcer = label
    label.SetLabel(text)
    notify(label)
