"""Start-at-login registration, with the same API on every supported platform.

feature: auto-start-on-login
title: Auto start on login
status: implemented
summary: Ask the desktop to launch Prospero when you sign in.

## Details

Type `Add Prospero to Scheduled Tasks` and press Enter. To undo it, use `Remove Prospero from Scheduled Tasks`.
On Windows this is handled by registering a logon task.
On Linux it is handled by writing an XDG autostart entry to `~/.config/autostart/Prospero.desktop`.

## Developer notes

On Windows this is handled by `src/platform_specific/windows/startup.py`, which registers a logon task. On Linux it is handled by `src/platform_specific/linux/startup.py`, which writes an XDG autostart entry to `~/.config/autostart/Prospero.desktop`. `src/platform_specific/startup.py` picks the right module for the platform, and the commands live in the command provider. Both startup entries pass `--hidden`, so Prospero starts in the tray and shows its window only when the hotkey or tray icon is used.

feature: scheduled-startup-tasks
title: Scheduled startup tasks
status: implemented
summary: Add or remove Prospero from startup.

## Details

Type `Add Prospero to Scheduled Tasks` or `Remove Prospero from Scheduled Tasks` and press Enter.

## Developer notes

Uses `src/platform_specific/windows/startup.py` on Windows and `src/platform_specific/linux/startup.py` (XDG autostart) on Linux. `src/platform_specific/startup.py` selects the one for the platform. Both pass `--hidden` so startup does not spawn a window.
"""

from __future__ import annotations

from collections.abc import Callable

from . import IS_LINUX, IS_WINDOWS, UnsupportedPlatformError

if IS_WINDOWS:
    from .windows.startup import add_task, query_task, remove_task, start_listener
elif IS_LINUX:
    from .linux.startup import add_task, query_task, remove_task

    def start_listener(auth_key: str, port: str) -> None:
        """Windows-only: the elevated start-at-login helper process."""
        _ = auth_key, port
        raise NotImplementedError("The elevated startup helper is only used on Windows")
else:
    raise UnsupportedPlatformError("start-at-login integration")


__all__ = ["add_task", "query_task", "remove_task", "start_listener"]

# Keep the callback types visible to type checkers without importing backends twice.
StartupCallback = Callable[[bool], None]
QueryCallback = Callable[[tuple[bool, str]], None]
