"""Tests for the Linux desktop entry discovery backend."""

from data_objects import LoadMethod
from providers.application_provider.linux.apps import build_app_list


def _write_desktop(path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_build_app_list_parses_exec_and_launch(tmp_path, monkeypatch):
    apps_dir = tmp_path / "applications"
    apps_dir.mkdir(parents=True)
    desk = apps_dir / "test.desktop"
    desk.write_text(
        """[Desktop Entry]
Name=Test App
Type=Application
Exec=/usr/bin/testapp %u
Icon=test
"""
    )
    hicolor = tmp_path / "icons" / "hicolor" / "64x64" / "apps"
    hicolor.mkdir(parents=True)
    (hicolor / "test.png").write_bytes(b"PNG")

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "no-sys-data"))

    apps = build_app_list()
    assert apps
    app = apps[0]
    assert app.app_name == "Test App"
    assert app.launch is not None
    assert app.launch.args == [
        "setsid",
        "-f",
        "systemd-run",
        "--user",
        "--scope",
        "--",
        "/usr/bin/testapp",
    ]
    assert app.launch.shell is False
    assert app.icon is not None
    assert app.icon.load_method == LoadMethod.linux_find
    assert app.icon.linux_find == "test"


def test_build_app_list_includes_desktop_actions(tmp_path, monkeypatch):
    apps_dir = tmp_path / "applications"
    _write_desktop(
        apps_dir / "firefox.desktop",
        """[Desktop Entry]
Name=Firefox
Type=Application
Exec=firefox %u
Icon=firefox
Actions=new-window;new-private-window;

[Desktop Action new-window]
Name=New Window
Exec=firefox --new-window %u

[Desktop Action new-private-window]
Name=New Private Window
Exec=firefox --private-window %u
Icon=firefox-private
""",
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "no-sys-data"))

    apps = build_app_list()

    assert [app.app_name for app in apps] == [
        "Firefox",
        "Firefox: New Window",
        "Firefox: New Private Window",
    ]
    assert apps[0].launch.args[-1] == "firefox"
    assert apps[1].launch.args[-2:] == ["firefox", "--new-window"]
    assert apps[2].launch.args[-2:] == ["firefox", "--private-window"]

    # Action without its own icon inherits the parent icon.
    assert apps[1].icon is not None
    assert apps[1].icon.linux_find == "firefox"
    # Action with its own icon keeps it.
    assert apps[2].icon is not None
    assert apps[2].icon.linux_find == "firefox-private"


def test_build_app_list_skips_invalid_actions(tmp_path, monkeypatch):
    apps_dir = tmp_path / "applications"
    _write_desktop(
        apps_dir / "app.desktop",
        """[Desktop Entry]
Name=App
Type=Application
Exec=app
Actions=missing;noexec;ok;

[Desktop Action noexec]
Name=No Exec

[Desktop Action ok]
Name=Ok
Exec=app --ok
""",
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "no-sys-data"))

    apps = build_app_list()

    assert [app.app_name for app in apps] == ["App", "App: Ok"]


def test_build_app_list_ignores_empty_action_ids(tmp_path, monkeypatch):
    apps_dir = tmp_path / "applications"
    _write_desktop(
        apps_dir / "app.desktop",
        """[Desktop Entry]
Name=App
Type=Application
Exec=app
Actions= ; ;open;

[Desktop Action open]
Name=Open
Exec=app --open
""",
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("XDG_DATA_DIRS", str(tmp_path / "no-sys-data"))

    apps = build_app_list()

    assert [app.app_name for app in apps] == ["App", "App: Open"]


def test_build_app_list_dedupes_by_desktop_id_not_basename(tmp_path, monkeypatch):
    data_home = tmp_path / "home"
    data_dir = tmp_path / "system"
    _write_desktop(
        data_home / "applications" / "sub" / "foo.desktop",
        """[Desktop Entry]
Name=Sub Foo
Type=Application
Exec=sub-foo
""",
    )
    _write_desktop(
        data_home / "applications" / "foo.desktop",
        """[Desktop Entry]
Name=Root Foo
Type=Application
Exec=root-foo
""",
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(data_home))
    monkeypatch.setenv("XDG_DATA_DIRS", str(data_dir))

    apps = build_app_list()

    # Same basename in different subdirs => different desktop IDs, both kept.
    assert sorted(app.app_name for app in apps) == ["Root Foo", "Sub Foo"]


def test_build_app_list_same_desktop_id_higher_precedence_wins(tmp_path, monkeypatch):
    data_home = tmp_path / "home"
    data_dir = tmp_path / "system"
    _write_desktop(
        data_home / "applications" / "firefox.desktop",
        """[Desktop Entry]
Name=Firefox User
Type=Application
Exec=firefox-user
""",
    )
    _write_desktop(
        data_dir / "applications" / "firefox.desktop",
        """[Desktop Entry]
Name=Firefox System
Type=Application
Exec=firefox-system
""",
    )

    monkeypatch.setenv("XDG_DATA_HOME", str(data_home))
    monkeypatch.setenv("XDG_DATA_DIRS", str(data_dir))

    apps = build_app_list()

    assert [app.app_name for app in apps] == ["Firefox User"]
    assert apps[0].launch.args[-1] == "firefox-user"
