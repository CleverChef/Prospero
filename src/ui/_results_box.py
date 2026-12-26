"""feature: custom-result-widgets
title: Custom result widgets
status: implemented
summary: A provider can show its results with its own widget instead of the default row.

## Details

This is automatic per provider. For example, the updater shows a custom widget with a progress display.

## Developer notes

`BaseResult` has a `result_widget_factory`. When present, the window builds that widget instead of the default `ResultBox`. Widgets should be updatable so the same one can be reused when results change.

"""

from typing import override

from PySide6.QtCore import QSize
from PySide6.QtWidgets import QScrollArea


class ResultsBox(QScrollArea):
    @override
    def minimumSizeHint(self, /) -> QSize:
        return QSize(0, 0)
