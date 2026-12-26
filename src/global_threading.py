"""Shared thread pool used for background provider work.

`THREAD_POOL` is used by `BaseProvider.search_async()` so providers run without
blocking the UI.
"""

from multiprocessing.pool import ThreadPool

THREAD_POOL = ThreadPool()
