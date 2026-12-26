"""Global hotkey listener, including platform-specific key suppression.

feature: global-hotkey
title: Global hotkey
status: implemented
summary: Press `Alt + Space` from anywhere to open Prospero or select all query.

## Details

With Prospero running in the background, press `Alt + Space`. The window appears in front of whatever you are doing and the query box is focused, so you can start typing right away. Pressing `Esc` hides it.

On Linux the hotkey works on X11 out of the box. On Wayland, whether a global shortcut can be captured (and whether the key can be swallowed) depends on the compositor; if it does not work, bind a compositor shortcut that runs `prospero`.

## Developer notes

The hotkey is handled by `src/hotkey_listener.py` using `pynput`. On Windows it installs a low-level event filter that watches for the left Alt key held while Space is pressed, emits a Qt signal, and suppresses the key so Windows does not also act on it. On other platforms pynput does not support suppressing events (on X11) so the plain listener is used and the key also reaches the focused window. `src/main.py` connects that signal to show or hide the main window.
"""

from __future__ import annotations

from . import IS_LINUX, IS_WINDOWS, UnsupportedPlatformError

if IS_WINDOWS:
    from .windows.hotkeys import HotkeyListener
elif IS_LINUX:
    from .linux.hotkeys import HotkeyListener
else:
    raise UnsupportedPlatformError("global hotkeys")


__all__ = ["HotkeyListener"]
