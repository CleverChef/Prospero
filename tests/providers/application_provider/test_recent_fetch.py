"""Tests for the config-driven recent file fetching.

``_recent_fetch`` is imported from its file on purpose: the application provider package
``__init__`` pulls in the platform backends, and those are not needed to test this module.
The module is imported once into a temporary config directory so importing it never writes
to the real user config.
"""

from __future__ import annotations

import importlib.util
import json
import shlex
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

import configs.individual_configs as individual_configs
import platform_specific.paths as paths

_MODULE_PATH = (
    Path(__file__).parents[3] / "src" / "providers" / "application_provider" / "_recent_fetch.py"
)


def _payload(app: str = "/bin/app", name: str = "Document") -> list[dict[str, str]]:
    return [{"app": app, "name": name, "command": "open %app"}]


@pytest.fixture(scope="module")
def recent_fetch(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Any]:
    """Import the module once with config/data dirs redirected into a temp directory."""
    root = tmp_path_factory.mktemp("recent-fetch")
    patch = pytest.MonkeyPatch()
    patch.setattr(individual_configs, "config_dir", lambda: root)
    patch.setattr(paths, "data_dir", lambda: root)
    patch.setattr(individual_configs, "_registered_files", {})

    spec = importlib.util.spec_from_file_location("_recent_fetch_under_test", _MODULE_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    finally:
        patch.undo()
    yield module


@pytest.fixture
def rf(recent_fetch: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    config = tmp_path / "recent_fetch_methods.json"
    config.write_text("[]", encoding="UTF-8")
    monkeypatch.setattr(recent_fetch, "_config", config)
    monkeypatch.setattr(recent_fetch, "_recent_methods_cache", None)
    return recent_fetch


def _configure(rf: Any, methods: list[dict[str, Any]]) -> None:
    rf._config.write_text(json.dumps(methods), encoding="UTF-8")
    rf._recent_methods_cache = None


def _pys_method(payload: list[dict[str, str]], app: str | None = None) -> dict[str, Any]:
    """A ``pys`` method whose expression produces JSON text (``json`` is in scope)."""
    return {"app": app, "mode": "pys", "command": f"json.dumps({payload!r})"}


def _script(path: Path, payload: list[dict[str, str]]) -> Path:
    """A ``pyp`` script that prints the payload as JSON."""
    path.write_text(
        f"import json\nprint(json.dumps({payload!r}))\n",
        encoding="UTF-8",
    )
    return path


# --- shipped script resolution ----------------------------------------------------


def test_bundled_script_path_in_source_mode(rf: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delattr(sys, "frozen", raising=False)

    bundled = rf._bundled_script_path("linux")

    assert bundled == _MODULE_PATH.parents[3] / "scripts" / "recent_fetch" / "linux.py"
    assert bundled.exists()


def test_bundled_script_path_in_frozen_mode(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)

    assert rf._bundled_script_path("linux") == tmp_path / "scripts/recent_fetch/linux.py"


def test_ensure_script_installed_refreshes_changed_copy(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_root = tmp_path / "data"
    bundled = _script(tmp_path / "bundled.py", _payload("/bin/a", "Bundled"))
    monkeypatch.setattr(rf, "data_dir", lambda: data_root)
    monkeypatch.setattr(rf, "_bundled_script_path", lambda platform: bundled)

    installed = rf._ensure_script_installed("linux")

    assert installed == data_root / "scripts/recent_fetch/linux.py"
    assert installed.read_text(encoding="UTF-8") == bundled.read_text(encoding="UTF-8")

    # The data-dir copy is managed by Prospero, so app updates replace stale contents.
    installed.write_text("old bundled version", encoding="UTF-8")
    assert rf._ensure_script_installed("linux") == installed
    assert installed.read_text(encoding="UTF-8") == bundled.read_text(encoding="UTF-8")


def test_ensure_script_installed_returns_none_without_bundled_script(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rf, "data_dir", lambda: tmp_path / "data")
    monkeypatch.setattr(rf, "_bundled_script_path", lambda platform: tmp_path / "missing.py")

    assert rf._ensure_script_installed("linux") is None


def test_pyp_falls_back_to_bundled_script_when_installed_copy_is_missing(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_root = tmp_path / "data"
    bundled = _script(tmp_path / "bundled.py", _payload("/bin/a", "Bundled"))
    monkeypatch.setattr(rf, "data_dir", lambda: data_root)
    monkeypatch.setattr(rf, "_bundled_script_path", lambda platform: bundled)

    installed = data_root / "scripts/recent_fetch/linux.py"
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(installed)}])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["Bundled"]



# --- config loading ---------------------------------------------------------------


def test_empty_config_file_is_an_empty_list(rf: Any) -> None:
    rf._config.write_text("", encoding="UTF-8")
    rf._recent_methods_cache = None

    assert rf.get_recents("/bin/app") == []


def test_missing_config_file_is_an_empty_list(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rf, "_config", tmp_path / "does-not-exist.json")
    monkeypatch.setattr(rf, "_recent_methods_cache", None)

    assert rf.get_recents("/bin/app") == []


def test_invalid_config_json_is_an_empty_list(rf: Any) -> None:
    rf._config.write_text("{not json", encoding="UTF-8")
    rf._recent_methods_cache = None

    assert rf.get_recents("/bin/app") == []


def test_invalid_method_entry_is_an_empty_list(rf: Any) -> None:
    _configure(rf, [{"mode": "shell"}])  # command/app are missing

    assert rf.get_recents("/bin/app") == []


# --- pys / pyp methods ------------------------------------------------------------


def test_pys_method_filters_by_app(rf: Any) -> None:
    _configure(
        rf,
        [
            _pys_method(
                _payload("/bin/a", "A doc") + _payload("/bin/b", "B doc"),
            )
        ],
    )

    assert [r.name for r in rf.get_recents("/bin/a")] == ["A doc"]
    assert [r.name for r in rf.get_recents("/bin/b")] == ["B doc"]
    assert rf.get_recents("/bin/c") == []


def test_app_specific_method_is_only_run_for_that_app(rf: Any) -> None:
    _configure(rf, [_pys_method(_payload("/bin/a", "A doc"), app="/bin/a")])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["A doc"]
    assert rf.get_recents("/bin/b") == []


def test_pyp_script_prints_json(rf: Any, tmp_path: Path) -> None:
    script = tmp_path / "recents.py"
    script.write_text(
        f"import json\nprint(json.dumps({_payload('/bin/a', 'From file')!r}))\n",
        encoding="UTF-8",
    )
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(script)}])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["From file"]


def test_pyp_single_expression_file_returns_json_text(rf: Any, tmp_path: Path) -> None:
    script = tmp_path / "expression.py"
    payload = _payload("/bin/a", "From expression")
    # A quoted JSON string literal, so the single expression evaluates to JSON text.
    script.write_text(json.dumps(json.dumps(payload)), encoding="UTF-8")
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(script)}])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["From expression"]


def test_pyp_missing_script_returns_empty(rf: Any, tmp_path: Path) -> None:
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(tmp_path / "missing.py")}])

    assert rf.get_recents("/bin/app") == []


def test_pyp_script_without_output_returns_empty(rf: Any, tmp_path: Path) -> None:
    script = tmp_path / "statements.py"
    script.write_text("documents = []\n", encoding="UTF-8")
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(script)}])

    assert rf.get_recents("/bin/app") == []


def test_pyp_executes_the_shipped_linux_script(
    rf: Any, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = tmp_path / "document.txt"
    document.write_text("content", encoding="UTF-8")
    data_home = tmp_path / "data"
    data_home.mkdir()
    xbel = f"""<?xml version="1.0" encoding="UTF-8"?>
<xbel version="1.0" xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks" xmlns:mime="http://www.freedesktop.org/standards/shared-mime-info">
  <bookmark href="{document.as_uri()}" added="2026-01-01T00:00:00Z" modified="2026-01-02T00:00:00Z">
    <info><metadata owner="http://freedesktop.org">
      <mime:mime-type type="text/plain"/>
      <bookmark:applications>
        <bookmark:application name="org.example.App" exec="app %u" modified="2026-01-02T00:00:00Z" count="1"/>
      </bookmark:applications>
    </metadata></info>
  </bookmark>
</xbel>
"""
    (data_home / "recently-used.xbel").write_text(xbel, encoding="UTF-8")
    monkeypatch.setenv("XDG_DATA_HOME", str(data_home))
    script = _MODULE_PATH.parents[3] / "scripts" / "recent_fetch" / "linux.py"

    output = rf._run_python_script(script)

    assert output is not None
    assert json.loads(output) == [
        {
            "app": "org.example.App",
            "name": "document.txt",
            "command": shlex.join(["app", str(document)]),
        }
    ]


def test_python_method_must_produce_json_text(rf: Any) -> None:
    _configure(rf, [{"app": None, "mode": "pys", "command": "['not', 'json', 'text']"}])

    assert rf.get_recents("/bin/app") == []


def test_python_method_with_invalid_json_returns_empty(rf: Any) -> None:
    _configure(rf, [{"app": None, "mode": "pys", "command": "repr('not json')"}])

    assert rf.get_recents("/bin/app") == []


def test_python_method_with_invalid_command_type_returns_empty(rf: Any) -> None:
    _configure(rf, [{"app": None, "mode": "pys", "command": ["not", "a", "string"]}])

    assert rf.get_recents("/bin/app") == []


# --- shell methods ----------------------------------------------------------------


def test_shell_method_parses_stdout(rf: Any) -> None:
    script = f"import json; print(json.dumps({_payload('/bin/a', 'Shell doc')!r}))"
    _configure(rf, [{"app": None, "mode": "shell", "command": [sys.executable, "-c", script]}])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["Shell doc"]


def test_shell_method_failure_returns_empty(rf: Any) -> None:
    _configure(
        rf,
        [{"app": None, "mode": "shell", "command": [sys.executable, "-c", "raise SystemExit(3)"]}],
    )

    assert rf.get_recents("/bin/app") == []


def test_shell_method_empty_output_returns_empty(rf: Any) -> None:
    _configure(rf, [{"app": None, "mode": "shell", "command": [sys.executable, "-c", "pass"]}])

    assert rf.get_recents("/bin/app") == []


def test_shell_method_with_start_failure_returns_empty(rf: Any) -> None:
    _configure(rf, [{"app": None, "mode": "shell", "command": ["/definitely/not/a/program"]}])

    assert rf.get_recents("/bin/app") == []


# --- caching ----------------------------------------------------------------------


def test_method_results_are_cached(rf: Any) -> None:
    _configure(rf, [_pys_method(_payload("/bin/a", "Cached doc"))])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["Cached doc"]

    methods = rf._load_config()
    assert methods[0]._cache is not None


def test_get_recents_reuses_parsed_config_until_asked_to_reload(rf: Any) -> None:
    _configure(rf, [_pys_method(_payload("/bin/a", "First"))])
    assert [r.name for r in rf.get_recents("/bin/a")] == ["First"]

    # Change the file on disk without telling the module; the cached method list wins.
    rf._config.write_text(json.dumps([_pys_method(_payload("/bin/a", "Second"))]), encoding="UTF-8")

    assert [r.name for r in rf.get_recents("/bin/a")] == ["First"]
    assert [r.name for r in rf.get_recents("/bin/a", use_cache=False)] == ["Second"]


def test_use_cache_false_reexecutes_the_method(rf: Any, tmp_path: Path) -> None:
    calls = tmp_path / "calls.txt"
    script = tmp_path / "count.py"
    script.write_text(
        "import json\n"
        f"open({str(calls)!r}, 'a').write('x')\n"
        f"print(json.dumps({_payload('/bin/a', 'Counted')!r}))\n",
        encoding="UTF-8",
    )
    _configure(rf, [{"app": None, "mode": "pyp", "command": str(script)}])

    assert [r.name for r in rf.get_recents("/bin/a")] == ["Counted"]
    assert [r.name for r in rf.get_recents("/bin/a")] == ["Counted"]
    assert calls.read_text(encoding="UTF-8") == "x"
    assert [r.name for r in rf.get_recents("/bin/a", use_cache=False)] == ["Counted"]
    assert calls.read_text(encoding="UTF-8") == "xx"
