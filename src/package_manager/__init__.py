"""Installs optional modules the application can use at runtime.

Only packages on the allowlist can be installed, only at a pinned version, and only when the wheel
matches the running interpreter. See ``_allowlist.py`` for the pins and ``_manager.py`` for the
flow.

Currently defines:
    - PackageManager: installs, tracks and removes modules.
    - PackageError: a module could not be resolved, installed or removed.
    - AllowedPackage, AllowedWheel: the allowlist entries.

feature: optional-dependency-manager
title: Optional dependency manager
status: implemented
summary: Install optional Python packages only when needed, with allowlist and hash checks.

## Details

Not exposed as a normal user-facing workflow yet. The backend can install allowlisted optional packages at pinned versions, report download progress, verify SHA-256, unpack into an app-managed modules directory, and make them importable.

## Developer notes

`src/package_manager/` contains the implementation: `PackageManager` (install/remove/track), allowlist/wheel selection (`_allowlist.py`), download via shared `NetworkClient`, SHA-256 verification and storage (`_storage.py`), and a custom import finder (`_finder.py`).
"""

from ._allowlist import (
    ALLOWLIST,
    AllowedPackage,
    AllowedWheel,
    PackageError,
    allowed_import_names,
    get_allowed,
    select_wheel,
)
from ._finder import ModuleFinder
from ._manager import PackageManager
from ._storage import InstalledPackage, modules_root

__all__ = [
    "ALLOWLIST",
    "AllowedPackage",
    "AllowedWheel",
    "InstalledPackage",
    "ModuleFinder",
    "PackageError",
    "PackageManager",
    "allowed_import_names",
    "get_allowed",
    "modules_root",
    "select_wheel",
]
