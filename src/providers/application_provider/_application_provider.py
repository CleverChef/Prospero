"""App provider for the application launcher."""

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

    @override
    def search(self, query: str) -> Collection[AppResult]:
        return self.matcher.search(query)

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
