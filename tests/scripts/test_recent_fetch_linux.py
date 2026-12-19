"""Tests for the shipped freedesktop recent-files script.

The script has no side effects at import time, but it is loaded from its file because it is
shipped as data rather than as part of the ``src`` package.
"""

from __future__ import annotations

import importlib.util
import json
import shlex
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import quoteattr

import pytest

_SCRIPT_PATH = Path(__file__).parents[2] / "scripts" / "recent_fetch" / "linux.py"


def _load_script() -> Any:
    spec = importlib.util.spec_from_file_location("recent_fetch_linux_under_test", _SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


linux = _load_script()


def _application(
    name: str,
    exec_line: str,
    *,
    modified: str | None = "2026-01-02T03:04:05Z",
    count: str | None = "1",
) -> str:
    attributes = [f"name={quoteattr(name)}", f"exec={quoteattr(exec_line)}"]
    if modified is not None:
        attributes.append(f"modified={quoteattr(modified)}")
    if count is not None:
        attributes.append(f"count={quoteattr(count)}")
    return f"<bookmark:application {' '.join(attributes)}/>"


def _bookmark(
    href: str | None,
    *applications: str,
    mime_type: str | None = "text/plain",
    groups: tuple[str, ...] = ("Docs",),
) -> str:
    href_attr = f" href={quoteattr(href)}" if href is not None else ""
    mime_attr = f"<mime:mime-type type={quoteattr(mime_type)}/>" if mime_type is not None else ""
    group_xml = ""
    if groups:
        group_xml = (
            "<bookmark:groups>"
            + "".join(f"<bookmark:group>{group}</bookmark:group>" for group in groups)
            + "</bookmark:groups>"
        )
    return (
        f'<bookmark{href_attr} added="2026-01-01T00:00:00Z" '
        f'modified="2026-01-02T00:00:00Z" visited="2026-01-02T00:00:00Z">'
        '<info><metadata owner="http://freedesktop.org">'
        f"{mime_attr}{group_xml}<bookmark:applications>"
        f"{''.join(applications)}"
        "</bookmark:applications></metadata></info></bookmark>"
    )


def _xbel(*bookmarks: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<xbel version="1.0" '
        'xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks" '
        'xmlns:mime="http://www.freedesktop.org/standards/shared-mime-info">'
        f"{''.join(bookmarks)}</xbel>"
    )


def _write_xbel(tmp_path: Path, *bookmarks: str) -> Path:
    path = tmp_path / "recently-used.xbel"
    path.write_text(_xbel(*bookmarks), encoding="UTF-8")
    return path


def _document(tmp_path: Path, name: str = "My File.txt") -> Path:
    path = tmp_path / name
    path.write_text("content", encoding="UTF-8")
    return path


def test_reads_file_and_expands_u_code(tmp_path: Path) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(document.as_uri(), _application("org.example.App", "example %u")),
    )

    files = linux.get_recent_files(xbel)

    assert files == [
        {
            "app": "org.example.App",
            "name": "My File.txt",
            "command": shlex.join(["example", str(document)]),
        }
    ]


def test_quoted_executable_with_spaces(tmp_path: Path) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(
            document.as_uri(),
            _application("org.example.App", '"/opt/My App/bin" %f'),
        ),
    )

    files = linux.get_recent_files(xbel)

    assert shlex.split(files[0]["command"]) == ["/opt/My App/bin", str(document)]


def test_expands_all_document_field_codes_and_removes_icon_and_desktop_file_codes(
    tmp_path: Path,
) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(
            document.as_uri(),
            _application("com.example.App", "app %U %F %i %k %c %%"),
        ),
    )

    files = linux.get_recent_files(xbel)

    assert shlex.split(files[0]["command"]) == [
        "app",
        str(document),
        str(document),
        "com.example.App",
        "%",
    ]


def test_whole_command_wrapped_in_quotes_is_unwrapped(tmp_path: Path) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(document.as_uri(), _application("baobab", "'baobab %u'")),
    )

    files = linux.get_recent_files(xbel)

    assert shlex.split(files[0]["command"]) == ["baobab", str(document)]


def test_percent_encoding_in_href_is_decoded(tmp_path: Path) -> None:
    document = _document(tmp_path, "100% done.txt")
    xbel = _write_xbel(
        tmp_path,
        _bookmark(document.as_uri(), _application("org.example.App", "app %u")),
    )

    files = linux.get_recent_files(xbel)

    assert shlex.split(files[0]["command"]) == ["app", str(document)]
    assert files[0]["name"] == "100% done.txt"


def test_skips_missing_documents(tmp_path: Path) -> None:
    missing = tmp_path / "gone.txt"
    xbel = _write_xbel(
        tmp_path,
        _bookmark(missing.as_uri(), _application("org.example.App", "app %u")),
    )

    assert linux.get_recent_files(xbel) == []


def test_skips_non_file_urls(tmp_path: Path) -> None:
    xbel = _write_xbel(
        tmp_path,
        _bookmark("trash:///gone.txt", _application("org.example.App", "app %u")),
    )

    assert linux.get_recent_files(xbel) == []


def test_skips_bookmarks_without_href(tmp_path: Path) -> None:
    xbel = _write_xbel(
        tmp_path,
        _bookmark(None, _application("org.example.App", "app %u")),
    )

    assert linux.get_recent_files(xbel) == []


def test_missing_xbel_returns_empty(tmp_path: Path) -> None:
    assert linux.get_recent_files(tmp_path / "missing.xbel") == []


def test_invalid_xml_returns_empty(tmp_path: Path) -> None:
    path = tmp_path / "broken.xbel"
    path.write_text("<xbel><bookmark>", encoding="UTF-8")

    assert linux.get_recent_files(path) == []


def test_incomplete_application_entries_are_tolerated(tmp_path: Path) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(
            document.as_uri(),
            _application("org.example.App", "app %u", modified=None, count=None),
            '<bookmark:application exec="no-name %u"/>',
            '<bookmark:application name="no-exec"/>',
        ),
    )

    files = linux.get_recent_files(xbel)

    assert [entry["app"] for entry in files] == ["org.example.App"]


def test_duplicate_application_entries_are_deduplicated(tmp_path: Path) -> None:
    document = _document(tmp_path)
    app = _application("org.example.App", "app %u")
    xbel = _write_xbel(tmp_path, _bookmark(document.as_uri(), app, app))

    files = linux.get_recent_files(xbel)

    assert len(files) == 1


def test_get_recent_details_parses_metadata(tmp_path: Path) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(
            document.as_uri(),
            _application("org.example.App", "app %u", count="7"),
            mime_type="text/plain",
            groups=("Docs", "Work"),
        ),
    )

    details = linux.get_recent_details(xbel)

    assert len(details) == 1
    recent = details[0]
    assert recent.href == str(document)
    assert recent.owner == "http://freedesktop.org"
    assert recent.mime_type == "text/plain"
    assert recent.groups == ["Docs", "Work"]
    assert recent.apps[0].name == "org.example.App"
    assert recent.apps[0].exec == "app %u"
    assert recent.apps[0].modified == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    assert recent.apps[0].count == 7


def test_root_document_uses_its_path_as_the_name(tmp_path: Path) -> None:
    xbel = _write_xbel(
        tmp_path,
        _bookmark("file:///", _application("org.example.App", "app %u")),
    )

    files = linux.get_recent_files(xbel)

    assert files[0]["name"] == "/"


def test_main_prints_the_json_list(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    document = _document(tmp_path)
    xbel = _write_xbel(
        tmp_path,
        _bookmark(document.as_uri(), _application("org.example.App", "app %u")),
    )
    monkeypatch.setattr(linux, "RECENT_FILE_PATH", xbel)

    linux.main()

    assert json.loads(capsys.readouterr().out) == linux.get_recent_files(xbel)
