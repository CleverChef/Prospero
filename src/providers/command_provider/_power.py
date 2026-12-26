"""Platform-dispatched power actions.

feature: quit
title: Quit
status: implemented
summary: Close Prospero.

## Details

Trigger the `Quit` result (or `q`).

## Developer notes

Registered in `src/providers/command_provider/command_provider.py`. Calls `sys.exit()`.

feature: shut-down
title: Shut down
status: implemented
summary: Shut down the computer.

## Details

Trigger the `Power: Shutdown` result. On Windows this respects fast startup / hybrid shutdown; on Linux it uses `systemd`/`logind`.

## Developer notes

Uses `shutdown_respect_hybrid` in `src/providers/command_provider/_shutdown.py`. On Windows it reads the `HiberbootEnabled` registry value to decide between a hybrid and a full shutdown (an earlier version was slow; that was fixed by improving how the shutdown is issued). On Linux it runs `systemctl poweroff`, falling back to `loginctl poweroff`.

feature: restart
title: Restart
status: implemented
summary: Restart the computer.

## Details

Trigger the `Power: Restart` result.

## Developer notes

Runs `shutdown /r /t 0` on Windows and `systemctl reboot` (or `loginctl reboot`) on Linux, via `src/providers/command_provider/_shutdown.py`.

feature: hibernate
title: Hibernate
status: implemented
summary: Hibernate the computer.

## Details

Trigger the `Power: Hibernate` result.

## Developer notes

Runs `shutdown /h` on Windows and `systemctl hibernate` on Linux. On Linux the machine must have a configured swap/resume device. A planned improvement is to hide this command when hibernation is disabled in Windows.

feature: sleep
title: Sleep
status: implemented
summary: Put the computer to sleep.

## Details

Trigger the `Power: Sleep` result.

## Developer notes

Runs `rundll32 powrprof.dll,SetSuspendState` on Windows and `systemctl suspend` on Linux, via `src/providers/command_provider/_shutdown.py`.

feature: lock
title: Lock
status: implemented
summary: Lock the current user session.

## Details

Trigger the `Power: Lock` result.

## Developer notes

Runs `rundll32 user32.dll,LockWorkStation` on Windows. On Linux it tries `loginctl lock-session`, then `xdg-screensaver lock`.

feature: goodbye-message-on-shutdown
title: Goodbye message on shutdown
status: planned
summary: Show a short message when a shutdown command runs.

## Details

Planned.

## Developer notes

A small UI addition around the shutdown command.

feature: logout
title: Logout
status: planned
summary: Log the user out.

## Details

Planned; not implemented.

## Developer notes

Would be another power option in the command provider.

"""

from __future__ import annotations

from platform_specific import IS_LINUX, IS_WINDOWS, UnsupportedPlatformError

if IS_WINDOWS:
    from .windows.power import hibernate, lock, restart, shutdown, sleep
elif IS_LINUX:
    from .linux.power import hibernate, lock, restart, shutdown, sleep
else:
    raise UnsupportedPlatformError("power")

__all__ = ["hibernate", "lock", "restart", "shutdown", "sleep"]
