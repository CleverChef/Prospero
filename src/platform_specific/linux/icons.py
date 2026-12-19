"""Linux/other-platform icon loading.

It is deliberately thread-safe: ``QImage`` can be created off the GUI thread, unlike ``QPixmap``.
"""

from PySide6.QtGui import QIcon, QImage

from data_objects import IconLoadMethod, LoadMethod

fallback_dirs = [  # TODO: add fallback_dirs from config
    "/usr/share/pixmaps/",
    "~/.local/share/pixmaps/",
]
QIcon.setFallbackSearchPaths(fallback_dirs)


def load_icon(icon_load_method: IconLoadMethod, size: int = 32) -> QImage | None:
    """Resolve an :class:`IconLoadMethod` on Linux."""
    method, path = icon_load_method.load_method, icon_load_method.file_path

    if method is LoadMethod.linux_find and (lf := icon_load_method.linux_find) is not None:
        from ..icons import qicon_to_qimage

        ic = QIcon.fromTheme(lf)
        return qicon_to_qimage(ic, size)

    if method in {LoadMethod.default, LoadMethod.loading} or path is None:
        return None

    if method is LoadMethod.load_file:
        image = QImage(str(path))
        return None if image.isNull() else image

    return None


__all__ = ["load_icon"]
