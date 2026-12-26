"""feature: maximum-results
title: Maximum results
status: planned
summary: Control how many results a provider returns.

## Details

Planned. The config field `general.results_box.maximum_results` exists (default `5`), but the limit is not wired into provider result handling yet.

## Developer notes

Config field is defined in `src/configs/categories/general_category.py`; result limiting still needs to be applied where providers/results are collected.
"""

from typing import Annotated

from pydantic import Field

from config_models import BaseCategory, ConfigValue

from .._ui_info import Category, SpinBox


class ResultsBox(BaseCategory):
    maximum_results: Annotated[ConfigValue[int], SpinBox(5)] = Field(default=ConfigValue(value=5))


class GeneralCategory(BaseCategory):
    results_box: Annotated[ResultsBox, Category()] = Field(default_factory=ResultsBox)
