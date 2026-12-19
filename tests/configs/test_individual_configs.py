"""Tests for the per-feature config file registry.

``config_dir`` and the registration table are faked so tests never touch the real
``~/.config/Prospero`` directory or leak registrations into each other.
"""

from pathlib import Path

import pytest

import configs.individual_configs as individual_configs


@pytest.fixture(autouse=True)
def config_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(individual_configs, "config_dir", lambda: tmp_path)
    monkeypatch.setattr(individual_configs, "_registered_files", {})
    return tmp_path


def test_creates_file_from_string(config_root: Path) -> None:
    path = individual_configs.register_config_file("feature.json", '{"enabled": true}')

    assert path == (config_root / "feature.json").resolve()
    assert path.read_text(encoding="UTF-8") == '{"enabled": true}'


def test_creates_file_from_default_path(config_root: Path, tmp_path: Path) -> None:
    default = tmp_path / "default.json"
    default.write_text("from a file", encoding="UTF-8")

    path = individual_configs.register_config_file("feature.json", default)

    assert path.read_text(encoding="UTF-8") == "from a file"


def test_does_not_overwrite_existing_file(config_root: Path) -> None:
    existing = config_root / "feature.json"
    existing.write_text("user content", encoding="UTF-8")

    path = individual_configs.register_config_file("feature.json", "default content")

    assert path == existing.resolve()
    assert path.read_text(encoding="UTF-8") == "user content"


def test_creates_parent_directories(config_root: Path) -> None:
    path = individual_configs.register_config_file("nested/dir/feature.json", "[]")

    assert path.exists()
    assert path.parent == (config_root / "nested" / "dir").resolve()


def test_rejects_path_outside_config_root() -> None:
    with pytest.raises(ValueError, match="should not point out of root dir"):
        individual_configs.register_config_file("../escaped.json", "[]")


def test_rejects_absolute_path(config_root: Path) -> None:
    outside = config_root.parent / "escaped.json"

    with pytest.raises(ValueError, match="should not point out of root dir"):
        individual_configs.register_config_file(str(outside), "[]")


def test_duplicate_registration_is_rejected() -> None:
    individual_configs.register_config_file("feature.json", "[]")

    with pytest.raises(ValueError, match="already registered"):
        individual_configs.register_config_file("feature.json", "[]")


def test_missing_default_path_raises(config_root: Path) -> None:
    with pytest.raises(FileNotFoundError):
        individual_configs.register_config_file("feature.json", config_root / "missing.json")


def test_get_config_file_returns_registered_path(config_root: Path) -> None:
    registered = individual_configs.register_config_file("feature.json", "[]")

    assert individual_configs.get_config_file("feature.json") == registered


def test_get_unknown_config_file_raises() -> None:
    with pytest.raises(ValueError, match="is not registered"):
        individual_configs.get_config_file("never-registered.json")
