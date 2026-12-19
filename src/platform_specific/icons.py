"""Icon loading that hides the Windows shell APIs from the rest of the UI."""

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
