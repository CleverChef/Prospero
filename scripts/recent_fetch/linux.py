"""Turn the freedesktop ``recently-used.xbel`` file into Prospero recent-file JSON.

Run directly (``python scripts/recent_fetch/linux.py``) or through the ``pyp`` mode of
``src/providers/application_provider/_recent_fetch.py``, which executes this file and reads
its stdout. The output is a JSON list of objects with ``app``, ``name`` and ``command``
fields, matching ``RecentFileInfo``.
"""

import json
import os
import shlex
import urllib.parse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from xml.etree import ElementTree

_XDG_DATA_HOME = Path(os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share"))
RECENT_FILE_PATH = _XDG_DATA_HOME / "recently-used.xbel"
"Default location of the shared recently-used list on freedesktop systems."

_FILE_FIELD_CODES = frozenset("fFuU")
"Desktop ``Exec`` field codes replaced with the document path."


@dataclass
class RecentAppDetails:
    name: str
    exec: str
    modified: datetime | None
    count: int


@dataclass
class RecentDetails:
    apps: list[RecentAppDetails]
    href: str | None
    added: str | None
    modified: str | None
    visited: str | None
    owner: str | None
    mime_type: str | None
    groups: list[str]


def _unquote(value: str | None) -> str | None:
    return urllib.parse.unquote(value) if value is not None else None


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def _parse_count(value: str | None) -> int:
    try:
        return int(value) if value is not None else 0
    except ValueError:
        return 0


def _local_path(href: str) -> Path | None:
    """Return a local path for an XBEL href, or ``None`` for non-file URLs."""
    parsed = urllib.parse.urlparse(href)
    if parsed.scheme not in ("", "file"):
        return None
    path = urllib.parse.unquote(parsed.path)
    return Path(path) if path else None


def get_recent_details(path: Path | None = None) -> list[RecentDetails]:
    """Parse the XBEL file at ``path`` (or the default location) into recent details."""
    try:
        xml = (path or RECENT_FILE_PATH).read_bytes()
    except OSError:
        return []
    try:
        root = ElementTree.fromstring(xml)
    except ElementTree.ParseError:
        return []

    recents: list[RecentDetails] = []
    for bookmark in root.findall("bookmark"):
        raw_href = bookmark.get("href")
        href = _local_path(raw_href) if raw_href else None
        if href is None:
            continue

        info = bookmark.find("info")
        metadata = info.find("metadata") if info is not None else None
        if metadata is None:
            continue

        mime_el = metadata.find(".//{*}mime-type")
        groups = [el.text for el in metadata.findall(".//{*}group") if el.text]

        apps: list[RecentAppDetails] = []
        for app_el in metadata.findall(".//{*}application"):
            name = _unquote(app_el.get("name")) or ""
            exec_line = _unquote(app_el.get("exec")) or ""
            if not name or not exec_line:
                continue
            apps.append(
                RecentAppDetails(
                    name=name,
                    exec=exec_line,
                    modified=_parse_datetime(app_el.get("modified")),
                    count=_parse_count(app_el.get("count")),
                )
            )

        recents.append(
            RecentDetails(
                apps=apps,
                href=str(href),
                added=bookmark.get("added"),
                modified=bookmark.get("modified"),
                visited=bookmark.get("visited"),
                owner=_unquote(metadata.get("owner")),
                mime_type=_unquote(mime_el.get("type")) if mime_el is not None else None,
                groups=groups,
            )
        )

    return recents


def _replace_field_codes(value: str, path: Path, app_name: str) -> str:
    """Expand desktop ``Exec`` field codes found inside one argument."""
    out: list[str] = []
    i = 0
    while i < len(value):
        char = value[i]
        if char != "%" or i + 1 >= len(value):
            out.append(char)
            i += 1
            continue

        code = value[i + 1]
        if code == "%":
            out.append("%")
            i += 2
        elif code in _FILE_FIELD_CODES:
            out.append(str(path))
            i += 2
        elif code == "c":
            out.append(app_name)
            i += 2
        elif code in {"i", "k"}:
            i += 2
        else:
            out.append(char)
            i += 1
    return "".join(out)


def _expand_exec(exec_line: str, path: Path, app_name: str) -> str:
    """Turn a desktop ``Exec`` line into a shell command for one document."""
    line = exec_line.strip()
    # A few apps store the whole command wrapped in quotes. Desktop Exec quoting is
    # per-argument, so a single wrapping pair is not valid; remove it before splitting.
    if (
        len(line) >= 2
        and line[0] == line[-1]
        and line[0] in {"'", '"'}
        and any(f"%{code}" in line for code in _FILE_FIELD_CODES)
    ):
        line = line[1:-1]

    try:
        parts = shlex.split(line)
    except ValueError:
        parts = line.split()

    expanded: list[str] = []
    for part in parts:
        if part in {"%f", "%F", "%u", "%U"}:
            expanded.append(str(path))
            continue
        if part in {"%i", "%k"}:
            continue
        value = _replace_field_codes(part, path, app_name)
        if value:
            expanded.append(value)

    return shlex.join(expanded)


def get_recent_files(path: Path | None = None) -> list[dict[str, str]]:
    """Return Prospero recent-file entries for the XBEL file at ``path``."""
    files: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()

    for recent in get_recent_details(path):
        if recent.href is None:
            continue
        file_path = Path(recent.href)
        if not file_path.exists():
            continue

        for app in recent.apps:
            key = (app.name, str(file_path))
            if key in seen:
                continue
            seen.add(key)

            command = _expand_exec(app.exec, file_path, app.name)
            if not command:
                continue
            files.append(
                {
                    "app": app.name,
                    "name": file_path.name or str(file_path),
                    "file": str(file_path),
                    "command": command,
                }
            )

    return files


def main() -> None:
    print(json.dumps(get_recent_files()))


if __name__ == "__main__":
    main()
