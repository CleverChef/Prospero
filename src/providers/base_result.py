"""feature: running-a-result
title: Running a result
status: implemented
summary: Each result knows what to do when it is chosen, and can offer more than one action.

## Details

Press `Enter` on a result to run its main action. For example, a calculator result copies the answer, and an application result launches the app. Some results also support an "expand" action for seeing more options in the future.

## Developer notes

Results extend `BaseResult` in `src/providers/base_result.py`. The actions are `ExecutionAction.Trigger` (the main action) and `ExecutionAction.Expand` (extra options). A result can also ask the window to close after it runs, or show a suggestion in the query box.

feature: one-dataclass-for-results-and-choices
title: One dataclass for results and choices
status: implemented
summary: Search results and fuzzy-matching choices are the same object, so there is less duplication.

## Details

No user-facing action; it is an internal cleanup that makes results and matching behave consistently.

## Developer notes

`BaseResult` doubles as a fuzzy choice: providers fill `search_targets` with every string worth searching (name, description, path), and the matcher writes `score` plus `matched` — one `(target_index, score, positions)` entry per successful target, best first. `text` remains the displayed label.

"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import TYPE_CHECKING, override

# TODO: This module will be imported on cli mode too. which imports unwanted PySide6
from data_objects import IconLoadMethod, LoadMethod

if TYPE_CHECKING:
    from shared_ui_elements import BaseResultBoxWidget


class ExecutionAction(Enum):
    Trigger = auto()
    "The main trigger from KeyPress Enter or Mouse DoubleClick."
    Expand = auto()
    "More options trigger which tells the ResultBox to show more options/contexts."


@dataclass
class ResultAttributes:
    highlight_request: None = None
    "If need to highlight anything in query."
    suggestion_request: None | str = None
    "If anything is there to show as query suggestion."
    coloring_request: None = None
    "If need to colorized anything in query."
    close_after_enter: bool = False


@dataclass(kw_only=True)
class BaseResult(ABC):
    text: str
    search_targets: tuple[str, ...] = ()
    matched: tuple[tuple[int, int, Sequence[int]], ...] = ()
    "tuple[tuple[matched target index, score, highlight indexes]], best first"
    score: int = 0
    description: str | None = None
    attributes: ResultAttributes = field(default_factory=ResultAttributes)
    text_target_index: int | None = None
    "Index of the text in search_targets if it is added."
    description_target_index: int | None = None
    "Index of the description in search_targets if it is added."
    icon_load_method: IconLoadMethod = IconLoadMethod(LoadMethod.default)
    result_widget_factory: Callable[[str, "BaseResult"], "BaseResultBoxWidget"] | None = None

    def positions_for(self, target_index: int) -> Sequence[int]:
        for index, _score, positions in self.matched:
            if index == target_index:
                return positions
        return ()

    def highlighted(self, start: str = "**", end: str = "**") -> str:
        """Return the best matched target with matched chars wrapped.

        Falls back to `text` when there is no valid match.
        """
        if not self.matched:
            return self.text
        target_index, _score, positions = self.matched[0]
        if target_index < 0 or target_index >= len(self.search_targets):
            return self.text
        target = self.search_targets[target_index]
        pos = set(positions)
        out: list[str] = []
        for i, ch in enumerate(target):
            if i in pos:
                out.append(f"{start}{ch}{end}")
            else:
                out.append(ch)
        return "".join(out)

    @abstractmethod
    def execute(self, action: ExecutionAction) -> None:
        raise NotImplementedError

    @override
    def __hash__(self) -> int:
        # TODO: replace with a stable unique id; text+description hash can clash.
        return hash(self.text + (self.description or ""))


__all__ = ["ExecutionAction", "ResultAttributes", "BaseResult"]
