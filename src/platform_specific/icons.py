"""Icon loading that hides platform icon APIs from the rest of the UI.

feature: icon-loading
title: Icon loading
status: implemented
summary: Results show real icons loaded through a platform-aware icon system.

## Details

Icons are loaded automatically for results that provide an `IconLoadMethod`. How loading works depends on platform and method:

- **Windows** (`src/platform_specific/windows/icons.py`): uses Win32 shell APIs (`SHGetFileInfoW`) to fetch file icons as `QImage` (thread-safe). Supports real file icons, generic type icons, and packaged/UWP app icons via App User Model ID.
- **Linux** (`src/platform_specific/linux/icons.py`): resolves icon names through `QIcon.fromTheme()` (freedesktop icon theme lookup) and can load icon/image files from a path. The app provider resolves `.desktop` `Icon=` names to usable icon sources.
- **Common methods** (`src/data_objects.py` `LoadMethod` / `IconLoadMethod`): `win32api`, `win32api_generic`, `win32api_windows_app`, `load_file`, `linux_find`, `q_file_icon_provider`, `from_q_mime_type`, `default`, `loading`. Results pass an `IconLoadMethod` (with optional file path / app id / icon name); the UI/icon widget handles loading state and fallback.

This is automatic for built-in app results and recent-file results (recent files use MIME-type icon lookup when possible).

## Developer notes

`src/platform_specific/icons.py` is the facade that selects the platform implementation. `IconLoadMethod` is a lightweight cached descriptor in `src/data_objects.py`. `src/shared_ui_elements/icon.py` renders icon state (loading/default/loaded) and caching.

feature: segoe-icon-support
title: Nerd font icon support
status: planned
summary: Add a Nerd Font icon source for results and UI elements.

## Details

Planned. This would allow using Nerd Font glyphs as icons in addition to platform/file icons.

## Developer notes

Would add a Nerd Font load method to `IconLoadMethod`/`LoadMethod` and render glyphs in the icon system.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from data_objects import IconLoadMethod, LoadMethod

from . import IS_LINUX, IS_WINDOWS, UnsupportedPlatformError

if TYPE_CHECKING:
    from PySide6.QtGui import QIcon, QImage

if IS_WINDOWS:
    from .windows.icons import fetch_windows_app_icon
    from .windows.icons import load_icon as _load_icon
elif IS_LINUX:
    from .linux.icons import load_icon as _load_icon

    def fetch_windows_app_icon(app_user_model_id: str, size: int = 32) -> "QImage":
        """Windows-only: resolve a UWP app icon by its App User Model ID."""
        _ = app_user_model_id, size
        raise NotImplementedError("fetch_windows_app_icon is only available on Windows")
else:
    raise UnsupportedPlatformError("icon loading")


def qicon_to_qimage(ic: "QIcon", size: int) -> QImage | None:
    # This function is lazy imported in `.linux.icons`.
    from PySide6.QtCore import QSize, Qt
    from PySide6.QtGui import QImage, QPainter

    si = QSize(0, 0)
    for si in sorted(ic.availableSizes(), key=lambda x: x.width()):
        if si.width() < size:
            continue
        break
    if si == QSize(0, 0):
        return None
    img = QImage(si, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    with QPainter(img) as p:
        ic.paint(p, img.rect())
    return img


def load_icon(icon_load_method: IconLoadMethod, size: int = 32) -> "QImage | None":
    if (
        icon_load_method.load_method is LoadMethod.q_file_icon_provider
        and icon_load_method.q_icon_provider_type
    ):
        from PySide6.QtWidgets import QFileIconProvider

        ic = QFileIconProvider().icon(
            QFileIconProvider.IconType(icon_load_method.q_icon_provider_type)
        )
        return qicon_to_qimage(ic, size)

    elif icon_load_method.load_method is LoadMethod.from_q_mime_type and icon_load_method.file_path:
        from PySide6.QtCore import QMimeDatabase
        from PySide6.QtGui import QIcon

        mime = QMimeDatabase().mimeTypeForFile(str(icon_load_method.file_path))
        ic = QIcon.fromTheme(mime.iconName(), QIcon.fromTheme(mime.genericIconName()))
        return qicon_to_qimage(ic, size)
    else:
        return _load_icon(icon_load_method=icon_load_method, size=size)


__all__ = [
    "IconLoadMethod",
    "fetch_windows_app_icon",
    "load_icon",
]

# ``Path`` is re-exported for callers that annotate alongside the backend signatures.
_ = Path
