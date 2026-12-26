"""feature: basic-arithmetic
title: Basic arithmetic
status: implemented
summary: Add, subtract, multiply, divide, and use parentheses.

## Details

```
2 + 2
10 * 5
(3 + 4) * 2
2 ** 10        (or 2 ^ 10)
17 % 5
12 / 4
12 x 4         (x also means multiply)
```

Supported operators: `+`, `-`, `*` or `x` (multiply), `/`, `**` or `^` (power), `%` (modulo).

## Developer notes

Evaluation lives under `src/providers/calculator_provider/`. Numbers are represented by a `Value` object that carries a unit and supports arithmetic with other values and plain numbers.

feature: readable-numbers
title: Readable numbers
status: implemented
summary: Underscores inside numbers are ignored, so you can group digits.

## Details

```
1_000_000 + 5
```

The result is the same as typing `1000000 + 5`.

## Developer notes

The number patterns in the calculator strip `_` characters before evaluation.

feature: scientific-notation
title: Scientific notation
status: implemented
summary: Numbers with exponents are understood.

## Details

```
1e3 + 2e2
```

## Developer notes

Handled by the calculator's number patterns. A known gap is that a unit cannot yet be attached to a scientific number — see [Known Issues](#known-issues).

feature: different-number-bases
title: Different number bases
status: implemented
summary: Binary, octal, and hexadecimal numbers are accepted, including with decimal points.

## Details

```
0b1010    (binary)
0o17      (octal)
0x1f      (hex)
```
The `0` prefix is optional.

## Developer notes

Base prefixes are parsed by the calculator. Custom bases beyond these three are still planned.

feature: multiple-calculations
title: Multiple calculations
status: implemented
summary: Run several expressions at once by separating them with a semicolon.

## Details

```
2 + 2 ; 3 * 3 ; 10 / 2
```

Each expression is evaluated, and you get all of the answers.

## Developer notes

The `;` split and per-part evaluation are handled in `src/providers/calculator_provider/`. This also understands simple variable assignment.

feature: unit-conversion
title: Unit conversion
status: implemented
summary: Convert between units of the same kind.

## Details

```
10 km to miles
24 hours to days
5 kg in lb
```

Supported kinds include length, mass, volume, data, and time. Temperature units are recognized as well.

## Developer notes

Unit definitions and factors live in `src/providers/calculator_provider/nl_calc/unit_relations.py`. Conversion checks that the two units share a dimension before converting.

feature: copy-the-answer
title: Copy the answer
status: implemented
summary: Running a calculator result copies it to the clipboard.

## Details

Type an expression and press `Enter`. The answer is copied and can be pasted anywhere with `Ctrl + V`.

## Developer notes

`CalcResult.execute()` copies its text. It uses `pyperclip` if available and falls back to the Qt clipboard.

feature: custom-number-bases
title: Custom number bases
status: planned
summary: Support bases beyond binary, octal, and hexadecimal, up to base 36 and possibly higher.

## Details

Planned syntax such as `36:[0-9a-z]`. Not available yet.

## Developer notes

Would extend the base parsing in the calculator. Case sensitivity is an open question for bases above 36.

feature: comparing-values
title: Comparing values
status: planned
summary: Ask whether one value is bigger than another and get an explanation.

## Details

Planned. For example, `1 km > 1 cm` would answer "Yes" and explain the difference.

## Developer notes

Would extend the operator handling in the calculator's value system.

feature: friendlier-output
title: Friendlier output
status: planned
summary: Make answers read more like everyday language.

## Details

Planned. For example, `24 + 3 hours to days` could show `1 day 3 hours` instead of a single decimal number.

## Developer notes

Depends on the richer `Value` design that keeps calculation details, so the output formatter knows what units are involved.

feature: last-answer-token
title: Last-answer token
status: implemented
summary: Calculator placeholder tokens expose the current and previous calculation results.

## Details

Use `{provider.calc.result}` for the current calculation result and `{provider.calc.last_result}` for the previous one in the query-box placeholder. When there is no current calculation, the current-result token is empty.

## Developer notes

`CalcProvider` registers both tokens via `register_query_placeholder_token()` in `src/providers/calculator_provider/calculator_provider.py` and updates them during `search()`. Tokens are unregistered in `disable_hook()`.

feature: multi-command
title: Multi-command
status: planned
summary: Run several commands from one query.

## Details

Planned. Like the calculator's `;`, but for actions.

## Developer notes

Would extend the `;` handling to non-calculator results.

feature: roman-numerals
title: Roman numerals
status: planned
summary: Support Roman numeral input and output.

## Details

Planned, not available yet.

## Developer notes

Would be added as a number annotation in the calculator.


"""

import logging
from collections.abc import Collection
from typing import override

from query_placeholder_tokens import (
    register_query_placeholder_token,
    unregister_query_placeholder_token,
)

from .._base_provider import BaseProvider
from ..base_result import BaseResult, ExecutionAction
from .nl_calc.arithmetic_split_method import ArithmeticEvalError, evaluator

logger = logging.getLogger(__name__)


class CalcResult(BaseResult):
    @override
    def execute(self, action: ExecutionAction) -> None:
        if action is not ExecutionAction.Trigger:
            return

        try:
            import pyperclip  # if pyperclip is available, use it.
        except ImportError:
            pyperclip = None  # pyright: ignore[reportAssignmentType]

        if pyperclip is not None:
            try:
                pyperclip.copy(self.text)
                return
            except pyperclip.PyperclipException:
                # Installed, but no backend (xclip/xsel/wl-copy missing) on this system.
                logger.debug("pyperclip has no usable clipboard backend; falling back to Qt")

        # Importing PySide6 here so it will not be imported when launching in cli mode.
        from PySide6.QtGui import QGuiApplication

        if QGuiApplication.instance() is None:
            logger.warning("No clipboard available; result was not copied")
            return
        QGuiApplication.clipboard().setText(self.text)


class CalcProvider(BaseProvider):
    def __init__(self) -> None:
        super().__init__("Calculation Provider")
        self._last_result: str = ""
        self._current_result: str = ""

        @register_query_placeholder_token("provider.calc.result")
        def result() -> str:
            return self._current_result

        @register_query_placeholder_token("provider.calc.last_result")
        def last_result() -> str:
            return self._last_result

    @override
    def search(self, query: str) -> Collection[CalcResult]:
        try:
            if query.strip():
                res = evaluator(query)
                res_txt = str(res)
                self._last_result = self._current_result = res_txt
                return [CalcResult(text=res_txt, score=1000)]
            else:
                self._current_result = ""
                return []
        except ArithmeticEvalError:
            self._current_result = ""
            return []

    @override
    def disable_hook(self) -> None:
        unregister_query_placeholder_token("provider.calc.result")
        unregister_query_placeholder_token("provider.calc.last_result")
        return super().disable_hook()
