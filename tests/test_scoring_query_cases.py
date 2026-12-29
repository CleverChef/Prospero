from dataclasses import dataclass

from fuzzy_finder import BaseChoice, IncrementalMatcher


@dataclass
class Choice(BaseChoice):
    name: str
    search_targets: tuple[str, ...]
    score: int = 0
    matched: tuple[tuple[int, int, list[int]], ...] = ()

    def __repr__(self) -> str:
        return f"Choice({self.name!r}, score={self.score})"


def _app(name: str, description: str = "", app_id: str = "") -> Choice:
    targets = (name,)
    if description:
        targets += (description,)
    if app_id:
        targets += (app_id,)
    return Choice(name=name, search_targets=targets)


def _rank(query: str, choices: list[Choice]) -> list[Choice]:
    m = IncrementalMatcher(list(choices), limit=20)
    return m.search(query)


def test_human_like_app_queries_rank_expected_top_hit() -> None:
    apps = [
        _app("Firefox", "Web Browser", "/usr/share/applications/firefox.desktop"),
        _app("Visual Studio Code", "Code Editing. Redefined.", "/usr/share/applications/code.desktop"),
        _app("Files", "Access and organize files", "org.gnome.Nautilus.desktop"),
        _app("VLC media player", "Read, capture, broadcast your multimedia streams", "/usr/share/applications/vlc.desktop"),
        _app("mpv Media Player", "Play movies and songs", "/usr/share/applications/mpv.desktop"),
        _app("Telegram Desktop", "Official desktop version of Telegram messaging app", "org.telegram.desktop"),
        _app("Discord", "All-in-one voice and text chat for gamers", "/usr/share/applications/discord.desktop"),
        _app("System Monitor", "View current processes and monitor system state", "gnome-system-monitor.desktop"),
        _app("Settings", "GNOME Settings", "org.gnome.Settings.desktop"),
        _app("Calculator", "Perform arithmetic, scientific or financial calculations", "org.gnome.Calculator.desktop"),
    ]

    cases = [
        ("fire", "Firefox"),
        ("fx", "Firefox"),
        ("ff", "Firefox"),
        ("vsc", "Visual Studio Code"),
        ("code", "Visual Studio Code"),
        ("vlc", "VLC media player"),
        ("mmp", "mpv Media Player"),  # initials: mpv + media + player
        ("mpv", "mpv Media Player"),
        ("tg", "Telegram Desktop"),
        ("tele", "Telegram Desktop"),
        ("disc", "Discord"),
        ("files", "Files"),
        ("nautilus", "Files"),  # app id / desktop id
        ("org.gnome.Nautilus", "Files"),  # app id
        ("sysmon", "System Monitor"),
        ("calc", "Calculator"),
        ("settings", "Settings"),
    ]

    for query, expected in cases:
        results = _rank(query, apps)
        assert results, f"{query!r} returned no results"
        assert results[0].name == expected, (
            f"{query!r}: expected {expected!r}, got {[r.name for r in results[:3]]}"
        )


def test_description_and_path_queries_match() -> None:
    apps = [
        _app("Firefox", "Web Browser", "/usr/share/applications/firefox.desktop"),
        _app("Visual Studio Code", "Code Editing. Redefined.", "/usr/share/applications/code.desktop"),
    ]
    assert _rank("web browser", apps)[0].name == "Firefox"
    assert _rank("firefox.desktop", apps)[0].name == "Firefox"


def test_recent_style_targets_match_path_and_label() -> None:
    recents = [
        Choice(name="VS Code -> report.pdf", search_targets=("VS Code -> report.pdf", "code /home/me/Downloads/report.pdf", "/home/me/Downloads/report.pdf")),
        Choice(name="Firefox -> notes.txt", search_targets=("Firefox -> notes.txt", "firefox /home/me/notes.txt", "/home/me/notes.txt")),
    ]
    assert _rank("report", recents)[0].name == "VS Code -> report.pdf"
    assert _rank("downloads", recents)[0].name == "VS Code -> report.pdf"
    assert _rank("notes.txt", recents)[0].name == "Firefox -> notes.txt"


def test_negative_queries_do_not_match_everything() -> None:
    apps = [
        _app("Firefox", "Web Browser", "/usr/share/applications/firefox.desktop"),
        _app("Settings", "GNOME Settings", "org.gnome.Settings.desktop"),
    ]
    assert _rank("zzzzq", apps) == []

def test_ff_finds_firefox_when_many_ff_matches_exist() -> None:
    # Regression: small matcher limit must not hide Firefox for the human "ff" query.
    apps = [
        _app("FFmpeg"),
        _app("ffmpeg"),
        _app("Flameshot"),
        _app("Font Manager"),
        _app("Font Viewer"),
        _app("Firefox", "Web Browser", "/usr/share/applications/firefox.desktop"),
    ]
    m = IncrementalMatcher(apps, limit=5)
    results = m.search("ff")
    assert any(r.name == "Firefox" for r in results)
