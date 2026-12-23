"""Discover launchable applications on freedesktop systems (Linux/BSD).

Reads ``.desktop`` entries (and their desktop actions) from the XDG data directories and
builds :class:`AppDetail` objects. This is the Linux counterpart of the Windows Start Menu
/ UWP scan.
"""

from __future__ import annotations

import configparser
import logging
import os
import re
import shlex
from pathlib import Path
from typing import TypeVar

from data_objects import IconLoadMethod, LoadMethod

from .._types import AppDetail, Launch

logger = logging.getLogger(__name__)

supports_recent_files: bool = False
"Recent-document integration is not implemented for freedesktop systems."

_APPLICATIONS = "applications"
_ICON_EXTENSIONS = (".png", ".svg", ".xpm")
_FIELD_CODE_RE = re.compile(r"%[a-zA-Z]")
_ALLOWED_TYPES = {"Application", "Link"}

T = TypeVar("T")


def _data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))


def _data_dirs() -> list[Path]:
    raw = os.environ.get("XDG_DATA_DIRS") or "/usr/local/share:/usr/share"
    return [Path(p) for p in raw.split(":") if p]


def _desktop_files() -> list[Path]:
    """``.desktop`` files, XDG precedence: user dir first, first desktop ID wins."""
    seen: set[str] = set()
    files: list[Path] = []
    for base in [_data_home(), *_data_dirs()]:
        app_dir = base / _APPLICATIONS
        if not app_dir.is_dir():
            continue
        try:
            entries = sorted(app_dir.glob("**/*.desktop"))
        except OSError:
            continue
        for path in entries:
            try:
                desktop_id = path.relative_to(app_dir).as_posix().replace("/", "-")
            except ValueError:
                desktop_id = path.name
            if desktop_id in seen:
                continue
            seen.add(desktop_id)
            files.append(path)
    return files


def _read_parser(path: Path) -> configparser.ConfigParser | None:
    """Parse a desktop entry file, or None when unreadable."""
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        _ = parser.read(path, encoding="utf-8")
    except (configparser.Error, OSError, UnicodeDecodeError) as e:
        logger.debug("Skipping unreadable desktop file %s: %s", path, e)
        return None
    return parser


def _get(entry: configparser.SectionProxy, key: str, default: str | T = "") -> str | T:
    """Case-insensitive lookup of a non-empty value."""
    for k, value in entry.items():
        if k.lower() == key.lower():
            stripped = value.strip()
            if stripped:
                return stripped
    return default


def _clean_exec(exec_line: str) -> list[str]:
    """Turn a desktop ``Exec`` value into an argv list with field codes stripped."""
    try:
        parts = shlex.split(exec_line)
    except ValueError as e:
        logger.debug("Could not split Exec %r: %s", exec_line, e)
        return []

    cleaned: list[str] = []
    for part in parts:
        part = part.replace("%%", "\x00")
        part = _FIELD_CODE_RE.sub("", part)
        part = part.replace("\x00", "%")
        if part:
            cleaned.append(part)
    return cleaned


def _parse_actions(entry: configparser.SectionProxy) -> list[str]:
    """Return desktop action IDs from an ``Actions`` key."""
    raw = _get(entry, "Actions", "").strip()
    if not raw:
        return []
    if ";" in raw:
        return [action for part in raw.split(";") if (action := part.strip())]
    return [raw]


def _build_app(
    entry: configparser.SectionProxy,
    path: Path,
    *,
    main_entry: bool,
    fallback_icon: IconLoadMethod | None = None,
    name_prefix: str = "",
) -> AppDetail | None:
    """Build an ``AppDetail`` from a desktop entry section, or ``None`` when not launchable."""
    if main_entry:
        entry_type = _get(entry, "Type", "Application")
        if entry_type not in _ALLOWED_TYPES:
            return None
        if _get(entry, "NoDisplay").lower() in {"true", "1"}:
            return None
        if _get(entry, "Hidden").lower() in {"true", "1"}:
            return None
    if _get(entry, "Terminal").lower() in {"true", "1"}:
        # Launching a terminal app without a terminal would just fail silently.
        # TODO: Run default or specified in config shell to execute it.
        return None

    argv = _clean_exec(_get(entry, "Exec"))
    if not argv:
        return None
    launch = Launch(["setsid", "-f", "systemd-run", "--user", "--scope", "--", *argv])

    name = _get(entry, "Name") or path.stem
    if name_prefix:
        name = f"{name_prefix}: {name}"
    comment = _get(entry, "Comment", default=None)
    icon_name = _get(entry, "Icon")
    icon = (
        IconLoadMethod(LoadMethod.linux_find, linux_find=icon_name) if icon_name else fallback_icon
    )

    return AppDetail(
        app_name=name,
        description=comment,
        type="desktop",
        path=path,
        icon=icon,
        launch=launch,
    )


def build_app_list() -> list[AppDetail]:
    """Build app details from XDG ``.desktop`` entries, including desktop actions."""
    details: list[AppDetail] = []

    for path in _desktop_files():
        parser = _read_parser(path)
        if parser is None or "Desktop Entry" not in parser:
            continue

        entry = parser["Desktop Entry"]
        detail = _build_app(entry, path, main_entry=True)
        if detail is None:
            continue
        details.append(detail)

        for action in _parse_actions(entry):
            section_name = f"Desktop Action {action}"
            if section_name not in parser:
                continue
            action_detail = _build_app(
                parser[section_name],
                path,
                main_entry=False,
                fallback_icon=detail.icon,
                name_prefix=detail.app_name,
            )
            if action_detail is not None:
                details.append(action_detail)

    logger.debug("Discovered %d desktop entries", len(details))
    return details


def add_recent_files(details: list[AppDetail]) -> list[AppDetail]:
    """No-op: recent files are not provided by the Linux app backend."""
    return details


__all__ = ["build_app_list", "add_recent_files", "supports_recent_files"]
