"""Registry for small per-feature config files kept beside the main TOML config.

Most settings live in the single TOML file managed by :mod:`configs._configs`. A feature
that wants a file of its own (for example the recent-file fetch methods) registers a name
here once, usually at module import::

    CONFIG = register_config_file("feature.json", "[]")

The first registration writes the default content if the file is missing, creating parent
directories as needed, and returns the absolute path. Later calls with the same name raise
``ValueError`` so a feature cannot silently overwrite another feature's registration, and
paths that escape the config directory are rejected.

feature: per-feature-config-files
title: Per-feature config files
status: implemented
summary: Some features keep a small config file of their own next to the main `Prospero.toml`.

## Details

Feature configs live in the same config directory (`~/.config/Prospero` on Linux, `%USERPROFILE%\\.config\\Prospero` on Windows). Prospero creates each file with defaults the first time the feature runs and never overwrites your edits. They are plain JSON today. See [Recent files](#recent-files-implemented) for `recent_fetch_methods.json`.

## Developer notes

`src/configs/individual_configs.py` provides `register_config_file(name, default)`. It creates the file atomically through `platform_specific.paths.write_text_atomic` (including parent directories), rejects names that would escape the config directory, and returns the absolute `Path`. Registering the same name twice raises `ValueError`, so register once at module import and use `get_config_file(name)` for lookups elsewhere.
"""

from pathlib import Path

from platform_specific.paths import config_dir, write_text_atomic

_registered_files: dict[str, Path] = {}

__all__ = ["register_config_file", "get_config_file"]


def _generate_default(file: Path, default: Path | str) -> None:
    """Create ``file`` from ``default`` when it does not exist yet."""
    if file.exists():
        return
    if isinstance(default, Path):
        if not default.exists():
            raise FileNotFoundError(f'Provided default config path: "{default}" does not exist.')
        content = default.read_text(encoding="UTF-8")
    else:
        content = default
    write_text_atomic(file, content)


def register_config_file(file_name: str, default_content: Path | str) -> Path:
    """Registers a config file which will live in prospero configs dir.

    Will create a file with default values if no file is found.

    Args:
        file_name (str): The config file name. Can be separated with '/' to add in subdir.
        default_content (Path | str): Can be Path of default file or str of content.

    Returns:
        The absolute path of the registered file.

    Raises:
        ValueError: If ``file_name`` points outside the config directory or is already
            registered.
        FileNotFoundError: If ``default_content`` is a path that does not exist.
    """
    base = config_dir().resolve()
    file = (base / file_name).resolve()
    if not file.is_relative_to(base):
        raise ValueError(f"{file_name} should not point out of root dir.")
    if file_name in _registered_files:
        raise ValueError(f'Config file "{file_name}" is already registered.')
    _generate_default(file, default_content)
    _registered_files[file_name] = file
    return file


def get_config_file(file_name: str) -> Path:
    """Return the path of a file previously passed to :func:`register_config_file`.

    Raises:
        ValueError: If no file with this name has been registered.
    """
    if file_name not in _registered_files:
        raise ValueError(f'Config file "{file_name}" is not registered.')
    return _registered_files[file_name]
