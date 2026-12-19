"""Read an app's recently used files from user-configured methods.

The list of methods lives in ``recent_fetch_methods.json`` inside Prospero's config
directory. It is created with a default on first import::

    [
        {"app": null, "mode": "pyp", "command": "/path/to/recent_script.py"}
    ]

Each entry describes one source of recent files. ``app`` is the app id or path the entry
belongs to, or ``null`` when the method returns recent files for every app. ``mode`` and
``command`` are interpreted as:

* ``shell``: run ``command`` and parse its stdout as JSON. A string command goes through
  the shell; a list is executed directly.
* ``pys``: evaluate ``command`` as a Python expression whose value is JSON text.
* ``pyp``: execute the Python file at ``command`` and parse its stdout as JSON. A file
  consisting of a single expression may also return JSON text directly.

Every method must produce JSON shaped like a list of :class:`RecentFileInfo` objects,
using the fields ``app`` (which app the file belongs to), ``name`` (the label shown in the
UI), ``file`` (the file path), and ``command`` (how to open the file).

Results are cached per method. :func:`get_recents` reuses both the parsed method list and
the per-method results unless it is called with ``use_cache=False``.

.. warning::
    ``shell`` and the Python modes execute content from the config file. Only keep
    trusted commands and scripts in ``recent_fetch_methods.json``.
"""

import ast
import io
import json
import logging
import subprocess
import sys
from collections.abc import Callable
from contextlib import redirect_stdout
from pathlib import Path
from threading import Thread
from typing import Literal, override

from pydantic import BaseModel, PrivateAttr, TypeAdapter, ValidationError

from configs.individual_configs import register_config_file
from platform_specific import IS_LINUX
from platform_specific.paths import data_dir, write_text_atomic
from utils.process import run

logger = logging.getLogger(__name__)

_platform = "linux" if IS_LINUX else "windows"  # assuming only two platforms are supported.


def _bundled_script_path(platform: str) -> Path:
    """Shipped built-in fetch script in source mode and inside a frozen build."""
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    else:
        base = Path(__file__).resolve().parents[3]
    return base / "scripts" / "recent_fetch" / f"{platform}.py"


def _installed_script_path(platform: str) -> Path:
    """Writable copy of the built-in fetch script, stable across app updates."""
    return data_dir() / "scripts" / "recent_fetch" / f"{platform}.py"


def _ensure_script_installed(platform: str) -> Path | None:
    """Keep a current copy of the built-in script in the data dir."""
    target = _installed_script_path(platform)
    source = _bundled_script_path(platform)
    if not source.exists():
        if target.exists():
            return target
        logger.debug("Built-in recent fetch script not found: %s", source)
        return None

    try:
        content = source.read_text(encoding="UTF-8")
    except (OSError, UnicodeError) as e:
        logger.warning("Failed to read recent fetch script %s: %s", source, e)
        return target if target.exists() else None

    try:
        if target.exists() and target.read_text(encoding="UTF-8") == content:
            return target
    except (OSError, UnicodeError):
        pass

    try:
        write_text_atomic(target, content)
    except OSError as e:
        logger.warning("Failed to install recent fetch script %s: %s", target, e)
        return target if target.exists() else None
    return target


_config: Path | None = None


def _get_config_path() -> Path:
    """Create/install the recent-fetch config on first use and return its path."""
    global _config
    if _config is not None:
        return _config

    default_methods: list[dict[str, str | None]] = []
    installed_script = _ensure_script_installed(_platform)
    if installed_script is not None:
        default_methods.append({"app": None, "mode": "pyp", "command": str(installed_script)})

    _config = register_config_file("recent_fetch_methods.json", json.dumps(default_methods, indent=4))
    return _config


class _RecentMethod(BaseModel):
    app: str | None = None
    "App-id or path of app. None to fetch for all apps."
    mode: Literal["shell", "pys", "pyp"]
    "shell: run command. pys: evaluate inline Python. pyp: execute a Python file. The result must be JSON text."
    command: list[str] | str
    "Shell command, inline Python expression, or path to a Python file."

    _cache: list["RecentFileInfo"] | None = PrivateAttr(default=None)
    "Parsed result of this method, filled on the first successful execution."


_RecentMethodList = TypeAdapter(list[_RecentMethod])


class RecentFileInfo(BaseModel):
    app: str
    "App id or path"
    name: str
    "Name of the file (on UI)"
    file: str
    "Path of the file."
    command: str
    "How the file should be opened."


_RecentFileInfoList = TypeAdapter(list[RecentFileInfo])

_recent_methods_cache: list[_RecentMethod] | None = None


def _load_config(use_cache: bool = True) -> list[_RecentMethod]:
    global _recent_methods_cache
    if use_cache and _recent_methods_cache is not None:
        return _recent_methods_cache
    config = _get_config_path()
    try:
        text = config.read_text(encoding="UTF-8")
        res = _RecentMethodList.validate_json(text) if text.strip() else []
    except (OSError, ValidationError) as e:
        logger.warning(f"Failed to load recent fetch methods from {config}: {e}")
        res = []
    _recent_methods_cache = res
    return res


def get_recents(use_cache: bool = True) -> list[RecentFileInfo]:
    """Fetch and return recent-file entries from all configured methods.

    Args:
        use_cache (bool): Reuse the parsed config and per-method results when possible.

    Returns:
        list[RecentFileInfo]: Recent-file entries returned by configured methods.
    """
    methods = _load_config(use_cache)

    recents: list[RecentFileInfo] = []
    for method in methods:
        # if method.app is None:
        #     res = _execute_method(method, use_cache) or []
        #
        #     res = [r for r in res if r.app == app]
        #     recents.extend(res)
        #
        # elif method.app == app:
        #     res = _execute_method(method, use_cache) or []
        #
        #     recents.extend(res)
        recents.extend(_execute_method(method, use_cache) or [])

    return recents


def _execute_method(method: _RecentMethod, use_cache: bool = True) -> list[RecentFileInfo] | None:
    """Run one method and validate its JSON output. Returns ``None`` on any failure."""
    if use_cache and method._cache is not None:
        return method._cache

    res: str | None
    if method.mode == "shell":
        res = _fetch_data_from_shell(method.command)

    elif method.mode == "pys" and isinstance(method.command, str):
        res = _evaluate_python(method.command)

    elif method.mode == "pyp" and isinstance(method.command, str):
        path = Path(method.command).expanduser()
        if not path.exists():
            bundled = _bundled_script_path(_platform)
            if path.resolve() == _installed_script_path(_platform).resolve() and bundled.exists():
                path = bundled
            else:
                logger.warning(f"Failed to execute method: {method}. File: {path} does not exist.")
                return None
        res = _run_python_script(path)

    else:
        logger.warning(f"Failed to execute method due to invalid mode or command: {method}.")
        return None

    if res is None or not res.strip():
        return None
    try:
        method._cache = _RecentFileInfoList.validate_json(res)
    except ValidationError as e:
        logger.warning(f"Recent fetch method returned invalid JSON: {method}: {e}")
        method._cache = None
    return method._cache


def _run_python_script(path: Path) -> str | None:
    """Execute a Python file and return its JSON output.

    Multi-statement scripts print their result to stdout. A file that is a single
    expression may also evaluate to the JSON text directly, which keeps the earlier
    expression-file contract working.
    """
    try:
        source = path.read_text(encoding="UTF-8")
    except OSError as e:
        logger.warning(f"Failed to read recent fetch method file {path}: {e}")
        return None

    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as e:
        logger.warning(f"Failed to parse recent fetch method file {path}: {e}")
        return None

    namespace: dict[str, object] = {"__name__": "__main__", "__file__": str(path)}
    output = io.StringIO()
    try:
        with redirect_stdout(output):
            if len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr):
                value = eval(
                    compile(ast.Expression(tree.body[0].value), str(path), "eval"),
                    namespace,
                )
                if isinstance(value, str):
                    return value
            else:
                exec(compile(tree, str(path), "exec"), namespace)
    except (Exception, SystemExit) as e:
        logger.warning(f"Failed executing recent fetch script {path}: {e}")
        return None

    result = output.getvalue()
    return result if result.strip() else None


def _evaluate_python(expression: str) -> str | None:
    """Evaluate ``expression`` and return its value when it is JSON text."""
    try:
        result = eval(expression)  # pyright: ignore[reportAny]
    except Exception as e:
        logger.warning(f"Failed evaluating recent fetch method: {e}")
        return None
    if not isinstance(result, str):
        logger.warning(
            f"Python recent fetch method must produce JSON text, got {type(result).__name__}."
        )
        return None
    return result


def _fetch_data_from_shell(command: str | list[str]) -> str | None:
    try:
        res = run(
            command, shell=isinstance(command, str), capture_output=True, text=True, check=False
        )
    except (OSError, subprocess.SubprocessError) as e:
        logger.warning(f"Failed to execute {command}: {e}")
        return None
    if res.returncode != 0:
        logger.warning(f"Command {command} exited {res.returncode}: {res.stderr.strip()}")  # pyright: ignore[reportAny]
        return None
    return res.stdout  # pyright: ignore[reportAny]


class RecentInfoFetcher(Thread):
    def __init__(self, callback: Callable[[list[RecentFileInfo]], None]) -> None:
        super().__init__()
        self._callback: Callable[[list[RecentFileInfo]], None] = callback
        self.fetching: bool = False

    @override
    def run(self) -> None:
        """Retrieves details of recent file info and calls given callback."""
        self.fetching = True
        res = get_recents()
        self.fetching = False
        self._callback(res)

        logger.info("Recent file info fetching finished")
