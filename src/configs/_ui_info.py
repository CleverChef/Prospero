"""feature: config-inheritance-and-dependencies
title: Config inheritance and dependencies
status: planned
summary: Let settings inherit values and show or hide based on other settings.

## Details

Planned as part of the settings window.

## Developer notes

The config UI metadata already supports a `show` condition and `changed` hooks. Deeper inheritance and dependency rules are still open questions.
"""

from collections.abc import Callable
from dataclasses import dataclass
from dataclasses import field as dc_field

from ._validators import TValidator


@dataclass(frozen=True)
class UIInfo:
    show: Callable[[], bool] = dc_field(default=lambda: True, kw_only=True)
    "A callable which will be called on update to determine if the widget should show or not."
    changed: list[Callable[[], None]] = dc_field(default_factory=list, kw_only=True)
    "List of callables to be called as soon as the value is changed."


@dataclass(frozen=True)
class CheckBox(UIInfo):
    default: bool


@dataclass(frozen=True)
class ComboBox(UIInfo):
    values: list[str]
    default_idx: int  # default index or default value?

    @property
    def default_value(self) -> str:
        return self.values[self.default_idx]


@dataclass(frozen=True)
class LineEdit(UIInfo):
    default: str
    validator: TValidator | None


@dataclass(frozen=True)
class SpinBox(UIInfo):
    default: int | float


@dataclass(frozen=True)
class ColorEdit(UIInfo):
    default: str


@dataclass(frozen=True)
class Category(UIInfo):
    compact: bool = False


@dataclass(frozen=True)
class FilePath(UIInfo):
    pass


@dataclass(frozen=True)
class DirPath(UIInfo):
    pass
