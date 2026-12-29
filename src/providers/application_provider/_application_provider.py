r"""App provider for the application launcher.

feature: launch-applications
title: Launch applications
status: implemented
summary: Find and open applications: Start Menu shortcuts and Microsoft Store / UWP apps on Windows, and `.desktop` entries on Linux.

## Details

Start typing an app's name, pick it from the results, and press `Enter`. On Windows both classic desktop shortcuts (`.lnk` files) and packaged apps are supported. On Linux the entries are read from the XDG data directories (`~/.local/share/applications`, `/usr/share/applications`, …).

## Developer notes

`src/providers/application_provider/` builds a list of `AppResult`s. On Windows desktop apps are launched with `start "" "<path>"` and UWP apps with `start shell:appsFolder\<app_id>`. On Linux `_linux.py` parses `[Desktop Entry]` sections, strips the `Exec` field codes and launches the resulting argv directly with the current `AppDetail.exec_command`. `_get_app_details._build_full_app_list()` dispatches to the right implementation.

feature: app-icons
title: App icons
status: implemented
summary: Each app result shows the program's real icon.

## Details

Just look at the result. While the icon is loading, a spinner is shown, and a default icon appears if one cannot be found.

## Developer notes

On Windows icons are extracted with the Windows shell API in `src/platform_specific/windows/icons.py`. On Linux `_linux.py` resolves the freedesktop `Icon=` name to a real file (theme directories, then `/usr/share/pixmaps`) and it is loaded by `src/platform_specific/linux/icons.py`. `src/platform_specific/icons.py` is the platform facade; both feed `src/shared_ui_elements/icon.py`.

feature: search-shortcuts-by-path
title: Search shortcuts by path
status: implemented
summary: Also match on the shortcut's path, not just its name.

## Details

Typing part of an app's path can match it. This works automatically because app paths are included in the searchable fields.

## Developer notes

`AppProvider._update_app_details()` adds the app id/path (`d.app_id` for UWP, `d.path` otherwise) to `search_targets`, so fuzzy matching considers it alongside name/description.

feature: deduplicate-apps
title: Deduplicate apps
status: implemented
summary: Hide duplicate entries that point to the same program.

## Details

Automatic. Duplicate application entries are filtered during app discovery.

## Developer notes

On Windows, `src/providers/application_provider/windows/apps.py` parses `.lnk` files and skips entries whose dedupe key (target/arguments/start-in/description identity) was already seen. On Linux, `src/providers/application_provider/linux/apps.py` dedupes by desktop ID across XDG data dirs (user entries take precedence).
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Collection
from dataclasses import dataclass
from functools import partial
from pathlib import Path
from typing import override

from data_objects import IconLoadMethod, LoadMethod
from fuzzy_finder import BaseChoice, IncrementalMatcher

from .._base_provider import BaseProvider
from .._loading_request import LoadingRequest
from ..base_result import BaseResult, ExecutionAction, ResultAttributes
from ._get_app_details import AppDetail, AppDetailsFetcher
from ._recent_fetch import RecentFileInfo, RecentInfoFetcher
from ._types import Launch

logger = logging.getLogger(__name__)


@dataclass(kw_only=True)
class AppResult(BaseResult, BaseChoice):
    launch: Launch
    "Launch to be called to execute."
    description: str | None = None

    @override
    def execute(self, action: ExecutionAction) -> None:
        if action is ExecutionAction.Trigger:
            logger.debug(f"Launching: {self.launch}")
            self.launch()

    @override
    def __hash__(self) -> int:
         return hash(self.text + str(self.launch.args))


class AppProvider(BaseProvider):
    def __init__(self) -> None:
        super().__init__("Application Provider")
        self._call_after_fetching: Callable[[], None] | None = None
        "A callback that will be called after the details are fetched."
        self._loading_request: LoadingRequest = LoadingRequest(score=100)
        "The loading request that will be given to UI from this provider."
        self._loading_request_sent: bool = False
        "Whether the LoadingRequest instance is sent to UI or not."

        self.app_details: list[AppResult] = []
        self.recent_info: list[AppResult] = []
        self._app_id_app_name_map: dict[str, str] = {}

        self.matcher: IncrementalMatcher[AppResult] = IncrementalMatcher([], 5)
        self.app_details_fetcher: AppDetailsFetcher = AppDetailsFetcher(self._update_app_details)
        self.app_details_fetcher.start()
        self.recent_info_fetcher: RecentInfoFetcher = RecentInfoFetcher(self._update_recents)
        # self.recent_info_fetcher.start()

    def _update_app_details(self, details: list[AppDetail]) -> None:
        # build choices
        choices: list[AppResult] = []
        for d in details:
            name = d.app_name or ""
            search_targets = (name,)
            if d.description:
                # if d.description is available, set that as description (index 1)
                search_targets += (d.description,)
            search_targets += (str(d.app_id if d.type == "uwp" else d.path),)
            res = AppResult(
                text=name,
                search_targets=search_targets,
                text_target_index=0,
                description_target_index=1,
                launch=d.launch,
                description=search_targets[1],
                icon_load_method=d.icon or IconLoadMethod(LoadMethod.default),
                attributes=ResultAttributes(suggestion_request=name),
            )
            choices.append(res)

            # save app_id to use with recent files
            if d.app_id:
                self._app_id_app_name_map[d.app_id] = name
            elif d.path is not None:
                self._app_id_app_name_map[d.path.stem] = name

            # build recent files TODO: remove after windows recent fetch method is changed
            rlist = d.recent_files
            if rlist:
                for r in rlist:
                    name = (d.app_name or "") + " Recent: " + getattr(r, "name", "")
                    search_targets = (name,)
                    if d.description:
                        # if d.description is available, set that as description (index 1)
                        search_targets += (d.description,)
                    search_targets += (str(d.app_id if d.type == "uwp" else d.path),)
                    res = AppResult(
                        text=name,
                        search_targets=search_targets,
                        text_target_index=0,
                        description_target_index=1,
                        launch=r.launch,
                        description=search_targets[1],
                        icon_load_method=IconLoadMethod(
                            LoadMethod.win32api, getattr(r, "path", None)
                        ),
                        attributes=ResultAttributes(suggestion_request=d.app_name or ""),
                    )
                    choices.append(res)

        # update choices
        self.app_details = choices
        self._update_choices()

        # below is called from separate thread.
        # self.recent_info_fetcher.start()

        # start info fetcher after app details are fetched. so it's easy to get app names to map with recent files
        self.recent_info_fetcher.run()  # this will not block the main thread

    def _update_recents(self, recent_infos: list[RecentFileInfo]) -> None:
        # build choices
        choices: list[AppResult] = []

        for inf in recent_infos:
            appres = self._app_id_app_name_map.get(inf.app)
            app = inf.app if appres is None else appres
            t = f"{app} -> {inf.name}"
            ico = IconLoadMethod(load_method=LoadMethod.from_q_mime_type, file_path=Path(inf.file))
            choices.append(
                AppResult(
                    text=t,
                    description=inf.command,
                    search_targets=(t, inf.command, inf.file),
                    text_target_index=0,
                    description_target_index=1,
                    launch=Launch(inf.command),
                    icon_load_method=ico,
                )
            )

        # update them
        self.recent_info = choices
        self._update_choices()

    def _update_choices(self) -> None:
        self.matcher.update_choices(self.app_details + self.recent_info)
        if self._call_after_fetching is not None:
            self._call_after_fetching()

    @staticmethod
    def _rank_score(result: AppResult) -> int:
        """Provider-specific ranking: prefer name matches over description/path."""
        best = -(10**9)
        for target_index, raw_score, _positions in result.matched:
            adjusted = raw_score
            target = result.search_targets[target_index] if target_index < len(result.search_targets) else ""
            if target_index == result.text_target_index:
                adjusted += 10
                adjusted += max(0, 12 - len(target) // 3)
            elif target_index == result.description_target_index:
                # Description/command secondary target: neutral.
                adjusted += 0
            else:
                # Path/app-id/file path: useful but lower priority than name.
                adjusted -= 4
            if adjusted > best:
                best = adjusted
        return best

    @override
    def search(self, query: str) -> Collection[AppResult]:
        results = list(self.matcher.search(query))
        for result in results:
            result.score = self._rank_score(result)
        results.sort(key=lambda r: (-r.score, r.text))
        return results

    @override
    def search_async(
        self, query: str, callback: Callable[[Collection[BaseResult] | LoadingRequest], None]
    ) -> None:
        if self.app_details_fetcher.fetching or self.recent_info_fetcher.fetching:
            if not self._loading_request_sent:
                callback(self._loading_request)
                self._loading_request_sent = True

            def _wrapper(arg: Collection[BaseResult] | LoadingRequest) -> None:
                if not self.app_details_fetcher.fetching and not self.recent_info_fetcher.fetching:
                    self._loading_request.remove()
                    self._loading_request_sent = False
                callback(arg)

            self._call_after_fetching = partial(super().search_async, query, _wrapper)

        elif not self.app_details_fetcher.fetching or not self.recent_info_fetcher.fetching:
            # if apps or recents fetched already
            return super().search_async(query, callback)

    @override
    def disable_hook(self) -> None:
        if self.app_details_fetcher.is_alive():
            self.app_details_fetcher.join()
        return super().disable_hook()
