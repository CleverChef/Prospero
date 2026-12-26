import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate_features as gf  # noqa: E402, I001


ROADMAP = """\
# Roadmap

## @categories
1. Example — Example category.

## planned-one
category: Example
title: Planned one
summary: A planned feature.

## canceled-one
category: Example
title: Canceled one
summary: A canceled feature.
canceled: Not worth the maintenance.
dev: Kept for reference.
"""

SOURCE = '''\
"""feature: planned-one
status: implemented

## Details

Use it.

## Developer notes

Internal detail.
"""
'''


def write_sources(tmp_path: Path, source: str = SOURCE, roadmap: str = ROADMAP) -> tuple[Path, Path]:
    roadmap_path = tmp_path / "ROADMAP.md"
    roadmap_path.write_text(roadmap, encoding="utf-8")
    src = tmp_path / "src"
    src.mkdir()
    (src / "feature.py").write_text(source, encoding="utf-8")
    return roadmap_path, src


def test_real_sources_parse() -> None:
    docs = gf.parse_roadmap(gf.ROADMAP)
    gf.parse_source_docstrings(docs)
    assert len(docs.entries) == 98
    assert len(docs.sections) == 3


def test_source_complements_roadmap_without_warnings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    roadmap_path, src = write_sources(tmp_path)
    monkeypatch.setattr(gf, "SRC", src)
    docs = gf.parse_roadmap(roadmap_path)
    gf.parse_source_docstrings(docs)

    entry = next(entry for entry in docs.entries if entry.id == "planned-one")
    assert entry.category == "Example"
    assert entry.title == "Planned one"
    assert entry.summary == "A planned feature."
    assert entry.status == "implemented"
    assert entry.field_sources["category"] != entry.field_sources["status"]
    assert "Use it." in gf.render(docs)
    assert capsys.readouterr().err == ""


def test_source_override_warns_about_redundant_roadmap_field(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    roadmap_path, src = write_sources(
        tmp_path, source=SOURCE.replace("status: implemented", "status: implemented\nsummary: Now implemented.")
    )
    monkeypatch.setattr(gf, "SRC", src)
    docs = gf.parse_roadmap(roadmap_path)
    gf.parse_source_docstrings(docs)

    entry = next(entry for entry in docs.entries if entry.id == "planned-one")
    assert entry.summary == "Now implemented."
    err = capsys.readouterr().err
    assert "field 'summary'" in err
    assert "remove 'summary' from roadmap.md" in err


def test_roadmap_defaults_to_planned_and_canceled_reason(tmp_path: Path) -> None:
    docs = gf.parse_roadmap(write_sources(tmp_path)[0])
    planned = next(entry for entry in docs.entries if entry.id == "planned-one")
    canceled = next(entry for entry in docs.entries if entry.id == "canceled-one")

    assert planned.status is None
    assert canceled.canceled == "Not worth the maintenance."
    rendered = gf.render(docs)
    assert "📝 <b>Planned one</b>: A planned feature." in rendered
    assert "❌ <b>Canceled one</b>: A canceled feature. Not worth the maintenance." in rendered


def test_canceled_source_conflict_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roadmap_path, src = write_sources(tmp_path)
    monkeypatch.setattr(gf, "SRC", src)
    docs = gf.parse_roadmap(roadmap_path)
    (src / "canceled.py").write_text(
        SOURCE.replace("planned-one", "canceled-one").replace("status: implemented", "status: planned"),
        encoding="utf-8",
    )
    with pytest.raises(gf.DocsError, match="canceled in roadmap"):
        gf.parse_source_docstrings(docs)


def test_unknown_category_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roadmap_path, src = write_sources(tmp_path)
    monkeypatch.setattr(gf, "SRC", src)
    docs = gf.parse_roadmap(roadmap_path)
    (src / "feature.py").write_text(SOURCE.replace("status: implemented", "category: Missing\nstatus: implemented"), encoding="utf-8")
    with pytest.raises(gf.DocsError, match="unknown category"):
        gf.parse_source_docstrings(docs)


ORDER_ROADMAP = """\
# Roadmap

## @categories
1. Example

## zeta
category: Example

## alpha
category: Example
"""

ORDER_SOURCE = '''\
"""feature: zeta
title: Zeta
status: implemented
summary: Second in the file.

## Details

Use Zeta.

feature: alpha
title: Alpha
status: implemented
summary: First in the file.

## Details

Use Alpha.
"""
'''


def test_roadmap_file_order_is_authoritative(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roadmap_path = tmp_path / "ROADMAP.md"
    roadmap_path.write_text(ORDER_ROADMAP, encoding="utf-8")
    src = tmp_path / "src"
    src.mkdir()
    (src / "features.py").write_text(ORDER_SOURCE, encoding="utf-8")
    monkeypatch.setattr(gf, "SRC", src)

    docs = gf.parse_roadmap(roadmap_path)
    gf.parse_source_docstrings(docs)
    rendered = gf.render(docs)

    assert rendered.index("✅ <b>Zeta</b>: Second in the file.") < rendered.index("✅ <b>Alpha</b>: First in the file.")


def test_source_without_roadmap_entry_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    roadmap_path = tmp_path / "ROADMAP.md"
    roadmap_path.write_text("## @categories\n1. Example\n", encoding="utf-8")
    src = tmp_path / "src"
    src.mkdir()
    (src / "orphan.py").write_text(SOURCE, encoding="utf-8")
    monkeypatch.setattr(gf, "SRC", src)

    docs = gf.parse_roadmap(roadmap_path)
    with pytest.raises(gf.DocsError, match="no entry in docs/ROADMAP.md"):
        gf.parse_source_docstrings(docs)


def test_related_links_and_anchor() -> None:
    docs = gf.Docs(
        categories=[gf.Category("Commands & Power")],
        entries=[
            gf.Entry(
                id="quit",
                category="Commands & Power",
                title="Quit",
                summary="Close Prospero.",
                status="implemented",
                source="roadmap:ROADMAP.md#quit",
                index=0,
                field_sources={"category": "roadmap:ROADMAP.md#quit", "title": "src/a.py:1"},
            ),
            gf.Entry(
                id="restart",
                category="Commands & Power",
                title="Restart",
                summary="Restart computer.",
                status="implemented",
                related=["quit"],
                source="roadmap:ROADMAP.md#restart",
                index=1,
                field_sources={"category": "roadmap:ROADMAP.md#restart", "title": "src/b.py:1", "related": "src/b.py:1"},
            ),
        ],
    )
    out = gf.render(docs)
    assert '<a id="restart"></a>' in out
    assert "**Related:** [Quit](#quit)" in out


def test_related_unknown_id_fails(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    roadmap = tmp_path / "ROADMAP.md"
    roadmap.write_text(
        """## @categories
1. Commands & Power

## quit
category: Commands & Power
title: Quit
status: implemented
summary: Close it.
related: missing
""",
        encoding="utf-8",
    )
    docs = gf.parse_roadmap(roadmap)
    old_root, old_roadmap, old_src = gf.ROOT, gf.ROADMAP, gf.SRC
    gf.ROOT, gf.ROADMAP, gf.SRC = tmp_path, roadmap, src
    try:
        with pytest.raises(gf.DocsError, match="unknown related feature"):
            gf.parse_source_docstrings(docs)
    finally:
        gf.ROOT, gf.ROADMAP, gf.SRC = old_root, old_roadmap, old_src


def test_related_merges_roadmap_and_docstring(tmp_path: Path) -> None:
    src = tmp_path / "src"
    roadmap = tmp_path / "ROADMAP.md"
    write_sources(
        tmp_path,
        source="""\"\"\"feature: alpha
title: Alpha
status: implemented
summary: A.
related: beta
\"\"\"
""",
        roadmap="""## @categories
1. Commands & Power

## alpha
category: Commands & Power
related: gamma

## beta
category: Commands & Power
title: Beta
status: implemented
summary: B.

## gamma
category: Commands & Power
title: Gamma
status: implemented
summary: G.
""",
    )
    old_root, old_roadmap, old_src = gf.ROOT, gf.ROADMAP, gf.SRC
    gf.ROOT, gf.ROADMAP, gf.SRC = tmp_path, roadmap, src
    try:
        docs = gf.parse_roadmap(roadmap)
        gf.parse_source_docstrings(docs)
    finally:
        gf.ROOT, gf.ROADMAP, gf.SRC = old_root, old_roadmap, old_src
    alpha = next(entry for entry in docs.entries if entry.id == "alpha")
    assert alpha.related == ["gamma", "beta"]
    assert alpha.field_sources["related"] == "roadmap:ROADMAP.md#alpha; src/feature.py:1"


def test_render_status_progress_counts_review_as_in_progress() -> None:
    entries = [
        gf.Entry(id="a", title="A", category="C", status="implemented", source="x", index=0),
        gf.Entry(id="b", title="B", category="C", status="in review", source="x", index=1),
        gf.Entry(id="c", title="C2", category="C", status="planned", source="x", index=2),
        gf.Entry(id="d", title="D", category="C", status="canceled", source="x", index=3),
    ]
    line = gf.render_status_progress(entries)
    assert '<p align="center">▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱</p>' in line
    assert '<p align="center">1/3 done · 1 in progress · 1 planned · 1 canceled</p>' in line
    assert "🟥" not in line
    assert "🟩" not in line
    assert "🟨" not in line
    assert "⬜" not in line


def test_render_todo_progress_above_dev_notes() -> None:
    entry = gf.Entry(
        id="x",
        title="X",
        category="C",
        status="in progress",
        summary="S",
        how="Do thing.\n- [x] done\n- [ ] todo",
        dev="Notes",
        source="x",
        index=0,
        field_sources={"title": "x"},
    )
    out = "\n".join(gf.render_entry(entry, {"x": "X"}))
    assert "**Tasks:** ▰▰▰▰▰▱▱▱▱▱  1/2 done" in out
    assert '<p align="center">' not in out
    assert out.index("**Tasks:**") < out.index("<summary><b>Developer notes</b></summary>")
