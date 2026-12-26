"""Generate docs/FEATURES.md from docs/ROADMAP.md and structured source docstrings.

Run with no arguments to write the file. Use --check in pre-commit to validate
the sources without writing anything.
"""

from __future__ import annotations

import argparse
import ast
import inspect
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROADMAP = ROOT / "docs" / "ROADMAP.md"
OUTPUT = ROOT / "docs" / "FEATURES.md"
SRC = ROOT / "src"

STATUSES = {"implemented", "in progress", "in review", "planned", "canceled"}
FIELDS = {
    "category",
    "title",
    "status",
    "summary",
    "how",
    "details",
    "dev",
    "canceled",
    "label",
    "related",
}
SECTIONS = {"Details", "Developer notes"}

FEATURE_RE = re.compile(r"^feature:\s*(\S+)\s*$", re.MULTILINE)
FIELD_RE = re.compile(r"^([a-z_]+):(?:[ \t]+(.*))?$")


@dataclass
class Entry:
    id: str
    category: str = ""
    title: str = ""
    summary: str = ""
    status: str | None = None
    canceled: str | None = None
    how: str = ""
    dev: str = ""
    label: str = "Details"
    related: list[str] = field(default_factory=list)
    source: str = ""
    section: bool = False
    stub: bool = False
    index: int = 0
    field_sources: dict[str, str] = field(default_factory=dict)


@dataclass
class Category:
    name: str
    description: str = ""


@dataclass
class Docs:
    categories: list[Category] = field(default_factory=list)
    entries: list[Entry] = field(default_factory=list)
    sections: list[Entry] = field(default_factory=list)


class DocsError(Exception):
    pass


def dedent_lines(lines: list[str]) -> str:
    if not lines:
        return ""
    indents = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
    indent = min(indents) if indents else 0
    return "\n".join(line[indent:] if len(line) >= indent else line for line in lines).strip("\n")


def parse_related(value: str) -> list[str]:
    items: list[str] = []
    for part in re.split(r"[\s,]+", value.strip()):
        if not part:
            continue
        if part not in items:
            items.append(part)
    return items


def parse_fields(lines: list[str], where: str) -> tuple[dict[str, str], dict[str, str]]:
    """Parse key: value fields and ## Section blocks from a list of lines."""
    values: dict[str, str] = {}
    sections: dict[str, str] = {}
    current_field: str | None = None
    field_lines: list[str] = []
    current_section: str | None = None
    section_lines: list[str] = []

    def close_field() -> None:
        nonlocal current_field, field_lines
        if current_field is not None:
            values[current_field] = dedent_lines(field_lines)
            current_field = None
            field_lines = []

    def close_section() -> None:
        nonlocal current_section, section_lines
        if current_section is not None:
            sections[current_section] = "\n".join(section_lines).strip("\n")
            current_section = None
            section_lines = []

    for line in lines:
        if line.startswith("## "):
            close_field()
            close_section()
            current_section = line[3:].strip()
            continue
        if current_section is not None:
            section_lines.append(line)
            continue
        match = FIELD_RE.match(line)
        if match:
            close_field()
            key, inline = match.group(1), match.group(2) or ""
            if key not in FIELDS:
                raise DocsError(f"{where}: unknown field '{key}'")
            if inline:
                values[key] = inline.strip()
            else:
                current_field = key
            continue
        if current_field is not None:
            field_lines.append(line)
        elif line.strip():
            raise DocsError(f"{where}: unexpected text outside a field or section: {line!r}")
    close_field()
    close_section()
    values = {key: value.replace("\\n", "\n") for key, value in values.items()}
    sections = {key: value.replace("\\n", "\n") for key, value in sections.items()}
    return values, sections


def parse_roadmap(path: Path) -> Docs:
    docs = Docs()
    lines = path.read_text(encoding="utf-8").splitlines()
    current: str | None = None
    buffer: list[str] = []

    def flush() -> None:
        nonlocal current, buffer
        if current is None:
            return
        if current == "@categories":
            for raw in buffer:
                m = re.match(r"^\d+\.\s+(.+)$", raw)
                if not m:
                    continue
                name, _, description = m.group(1).partition(" — ")
                docs.categories.append(Category(name.strip(), description.strip()))
            current = None
            buffer = []
            return

        rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        where = f"roadmap:{rel}#{current}"
        values, sections = parse_fields(buffer, where)
        how = sections.get(
            "Details", sections.get("How to use", values.get("details", values.get("how", "")))
        )
        dev = sections.get("Developer notes", values.get("dev", ""))
        related = parse_related(values.get("related", ""))
        field_sources: dict[str, str] = {}
        for key in ("category", "title", "summary", "status", "canceled", "label", "related"):
            if key in values:
                field_sources[key] = where
        if (
            "Details" in sections
            or "How to use" in sections
            or "details" in values
            or "how" in values
        ):
            field_sources["how"] = where
        if "Developer notes" in sections or "dev" in values:
            field_sources["dev"] = where

        if current.startswith("@"):
            docs.sections.append(
                Entry(
                    id=current,
                    category=values.get("category", ""),
                    title=values.get("title", ""),
                    summary=values.get("summary", ""),
                    how=how,
                    dev=dev,
                    label=values.get("label", "Details"),
                    related=related,
                    source=where,
                    section=True,
                    field_sources=field_sources,
                )
            )
        else:
            index = len(docs.entries)
            content_fields = {"title", "summary", "status", "canceled", "how", "dev"}
            has_content = bool(content_fields.intersection(field_sources.keys()))
            if not has_content:
                # Stub (optionally with category/order metadata): details may come from source docstrings.
                docs.entries.append(
                    Entry(
                        id=current,
                        category=values.get("category", ""),
                        title=values.get("title", ""),
                        summary=values.get("summary", ""),
                        canceled=values.get("canceled") or None,
                        how=how,
                        dev=dev,
                        label=values.get("label", "Details"),
                        related=related,
                        source=where,
                        stub=not field_sources,
                        index=index,
                        field_sources=field_sources,
                    )
                )
            else:
                if "category" not in values:
                    raise DocsError(f"{where}: missing category")
                if "title" not in values:
                    raise DocsError(f"{where}: missing title")
                docs.entries.append(
                    Entry(
                        id=current,
                        category=values["category"],
                        title=values["title"],
                        summary=values.get("summary", ""),
                        status=values.get("status"),
                        canceled=values.get("canceled") or None,
                        how=how,
                        dev=dev,
                        label=values.get("label", "Details"),
                        related=related,
                        source=where,
                        index=index,
                        field_sources=field_sources,
                    )
                )
        current = None
        buffer = []

    for line in lines:
        if line.startswith("## "):
            flush()
            current = line[3:].strip()
            continue
        if current is not None:
            buffer.append(line)
    flush()

    if not docs.categories:
        raise DocsError("roadmap has no @categories list")
    return docs


def parse_source_docstrings(docs: Docs) -> None:
    found: dict[str, Entry] = {}
    for path in sorted(SRC.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        source_text = path.read_text(encoding="utf-8")
        source_lines = source_text.splitlines()
        tree = ast.parse(source_text, filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(
                node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
            ):
                continue
            raw = ast.get_docstring(node, clean=False)
            if raw is None or "feature:" not in raw:
                continue
            doc = inspect.cleandoc(raw)
            matches = list(FEATURE_RE.finditer(doc))
            rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
            for index, match in enumerate(matches):
                end = matches[index + 1].start() if index + 1 < len(matches) else len(doc)
                block = doc[match.end() : end]
                feature_id = match.group(1)
                line_no = getattr(node, "lineno", 1)
                for i, line in enumerate(source_lines, 1):
                    if re.match(rf"\s*feature:\s*{re.escape(feature_id)}\s*$", line):
                        line_no = i
                        break
                where = f"{rel}:{line_no}"
                values, sections = parse_fields(block.splitlines(), where)
                if feature_id in found:
                    raise DocsError(f"duplicate source docstring for '{feature_id}' at {where}")

                field_sources: dict[str, str] = {}
                for key in ("category", "title", "summary", "status", "canceled", "label", "related"):
                    if key in values:
                        field_sources[key] = where
                if (
                    "Details" in sections
                    or "How to use" in sections
                    or "details" in values
                    or "how" in values
                ):
                    field_sources["how"] = where
                if "Developer notes" in sections:
                    field_sources["dev"] = where

                status = values.get("status")
                if status is not None and status not in STATUSES:
                    raise DocsError(f"{where}: invalid status {status!r} for '{feature_id}'")
                if "canceled" in values and not values["canceled"]:
                    raise DocsError(f"{where}: canceled reason cannot be empty for '{feature_id}'")

                found[feature_id] = Entry(
                    id=feature_id,
                    category=values.get("category", ""),
                    title=values.get("title", ""),
                    summary=values.get("summary", ""),
                    status=status,
                    canceled=values.get("canceled") or None,
                    how=sections.get("Details", sections.get("How to use", "")),
                    dev=sections.get("Developer notes", ""),
                    label=values.get("label", "Details"),
                    related=parse_related(values.get("related", "")),
                    source=where,
                    field_sources=field_sources,
                )

    category_names = {category.name for category in docs.categories}
    roadmap_lists = (docs.entries, docs.sections)
    for feature_id, source_entry in found.items():
        matches = [(lst, entry) for lst in roadmap_lists for entry in lst if entry.id == feature_id]
        if not matches:
            raise DocsError(
                f"'{feature_id}' has a source docstring at {source_entry.source} but no entry in docs/ROADMAP.md"
            )
        target_list, roadmap_entry = matches[0]
        if roadmap_entry.canceled and source_entry.status and source_entry.status != "canceled":
            raise DocsError(
                f"'{feature_id}' is canceled in roadmap but has a source docstring at {source_entry.source}"
            )

        merged = Entry(
            id=feature_id,
            category=roadmap_entry.category,
            title=roadmap_entry.title,
            summary=roadmap_entry.summary,
            status=roadmap_entry.status,
            canceled=roadmap_entry.canceled,
            how=roadmap_entry.how,
            dev=roadmap_entry.dev,
            label=roadmap_entry.label,
            related=list(roadmap_entry.related),
            source=roadmap_entry.source,
            section=roadmap_entry.section,
            index=roadmap_entry.index,
            field_sources=dict(roadmap_entry.field_sources),
        )

        for name in ("category", "title", "summary", "status", "canceled", "how", "dev", "label", "related"):
            if name not in source_entry.field_sources:
                continue
            old_source = merged.field_sources.get(name)
            new_source = source_entry.field_sources[name]
            if name == "related":
                combined: list[str] = []
                for rid in [*merged.related, *source_entry.related]:
                    if rid not in combined:
                        combined.append(rid)
                merged.related = combined
                if old_source and old_source != new_source:
                    merged.field_sources[name] = f"{old_source}; {new_source}"
                else:
                    merged.field_sources[name] = new_source
                continue
            if old_source and old_source != new_source:
                print(
                    f"warning: '{feature_id}' field '{name}' from {old_source} is replaced by docstring {new_source}; "
                    f"remove '{name}' from roadmap.md",
                    file=sys.stderr,
                )
            setattr(merged, name, getattr(source_entry, name))
            merged.field_sources[name] = new_source

        merged.source = source_entry.source
        target_list[target_list.index(roadmap_entry)] = merged

    for entry in docs.entries + docs.sections:
        if not entry.category:
            raise DocsError(f"'{entry.id}' is missing category (set in roadmap.md or docstring)")
        if entry.category not in category_names:
            raise DocsError(f"'{entry.id}' has unknown category {entry.category!r}")
        if not entry.title:
            raise DocsError(f"'{entry.id}' is missing title (set in roadmap.md or docstring)")
        if entry.status is not None and entry.status not in STATUSES:
            raise DocsError(f"'{entry.id}' has invalid status {entry.status!r}")
        has_details = bool(
            entry.summary or entry.how or entry.dev or entry.status or entry.canceled
        )
        if not has_details:
            raise DocsError(f"'{entry.id}' has no details (add roadmap body or a source docstring)")

    ids: set[str] = set()
    for entry in docs.entries + docs.sections:
        if entry.id in ids:
            raise DocsError(f"duplicate feature id '{entry.id}'")
        ids.add(entry.id)

    for entry in docs.entries + docs.sections:
        for related_id in entry.related:
            if related_id == entry.id:
                raise DocsError(f"'{entry.id}' cannot list itself in related")
            if related_id not in ids:
                raise DocsError(
                    f"'{entry.id}' has unknown related feature '{related_id}' (from {entry.field_sources.get('related', entry.source)})"
                )


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9 -]", "", title.lower()).replace(" ", "-")


STATUS_EMOJI = {
    "implemented": "✅",
    "in progress": "🚧",
    "in review": "👀",
    "planned": "📝",
    "canceled": "❌",
}


def status_emoji(status: str) -> str:
    return STATUS_EMOJI.get(status, "📝")


def entry_status(entry: Entry) -> str:
    return entry.status or ("canceled" if entry.canceled else "planned")


@dataclass
class StatusCounts:
    done: int = 0
    in_progress: int = 0
    planned: int = 0
    canceled: int = 0

    @property
    def total_bar(self) -> int:
        return self.done + self.in_progress + self.planned


def status_counts(entries: list[Entry]) -> StatusCounts:
    counts = StatusCounts()
    for entry in entries:
        status = entry_status(entry)
        if status == "implemented":
            counts.done += 1
        elif status in {"in progress", "in review"}:
            counts.in_progress += 1
        elif status == "canceled":
            counts.canceled += 1
        else:
            counts.planned += 1
    return counts


def render_progress_bar(counts: StatusCounts, width: int = 20) -> str:
    total = counts.total_bar
    if total == 0:
        return "▱" * width
    filled = int(counts.done * width / total + 0.5)
    return "▰" * filled + "▱" * (width - filled)


def render_status_progress(entries: list[Entry]) -> str:
    counts = status_counts(entries)
    bar = render_progress_bar(counts)
    parts = [
        f"{counts.done}/{counts.total_bar} done",
        f"{counts.in_progress} in progress",
        f"{counts.planned} planned",
    ]
    if counts.canceled:
        parts.append(f"{counts.canceled} canceled")
    return f'<p align="center">{bar}</p>\n<p align="center">{" · ".join(parts)}</p>'


def todo_counts(entry: Entry) -> tuple[int, int] | None:
    text = "\n".join(part for part in (entry.how, entry.dev) if part)
    if not text:
        return None
    done = 0
    total = 0
    for line in text.splitlines():
        match = re.match(r"^\s*[-*] \[([ xX])\]\s+", line)
        if not match:
            continue
        total += 1
        if match.group(1).lower() == "x":
            done += 1
    if total == 0:
        return None
    return done, total


def render_todo_progress(entry: Entry) -> str | None:
    counts = todo_counts(entry)
    if counts is None:
        return None
    done, total = counts
    bar_counts = StatusCounts(done=done, planned=total - done)
    bar = render_progress_bar(bar_counts, width=10)
    return f"**Tasks:** {bar}  {done}/{total} done"


def details(label: str, body: str, nested: tuple[str, str] | None = None) -> list[str]:
    lines = ["<details>", f"<summary>{label}</summary>", "", body]
    if nested and nested[1]:
        lines += [
            "",
            "<details>",
            f"<summary><b>{nested[0]}</b></summary>",
            "",
            nested[1],
            "</details>",
            "</details>",
        ]
    else:
        lines += ["</details>"]
    return lines


def render_sources(entry: Entry) -> str:
    if not entry.field_sources:
        return ""
    items = [f"- `{name}` ← `{src}`" for name, src in sorted(entry.field_sources.items())]
    return (
        "<details>\n<summary>Sources: <i>"
        + entry.id
        + "</i></summary>\n\n"
        + "\n".join(items)
        + "\n</details>"
    )


def render_related(entry: Entry, titles: dict[str, str]) -> str:
    if not entry.related:
        return ""
    links = [f"[{titles.get(rid, rid)}](#{rid})" for rid in entry.related]
    return "**Related:** " + ", ".join(links)


def render_entry(entry: Entry, titles: dict[str, str]) -> list[str]:
    status = entry_status(entry)
    summary = entry.summary
    if entry.canceled:
        summary = f"{summary} {entry.canceled}".strip()
    label = f"{status_emoji(status)} <b>{entry.title}</b>"
    if summary:
        label += f": {summary}"

    body_parts: list[str] = []
    todo = render_todo_progress(entry)
    if todo:
        body_parts.append(todo)
    if entry.how:
        body_parts.append(entry.how)
    related = render_related(entry, titles)
    if related:
        body_parts.append(related)
    if entry.dev:
        body_parts.append(
            f"<details>\n<summary><b>Developer notes</b></summary>\n\n{entry.dev}\n</details>"
        )
    sources = render_sources(entry)
    if sources:
        body_parts.append(sources)
    body = "\n\n".join(body_parts) if body_parts else "_No details yet._"

    return [f'<a id="{entry.id}"></a>', "<details>", f"<summary>{label}</summary>", "", body, "\n---\n</details>", ""]


def render_section(entry: Entry, titles: dict[str, str]) -> list[str]:
    body_parts: list[str] = []
    related = render_related(entry, titles)
    if related:
        body_parts.append(related)
    if entry.summary:
        body_parts.append(entry.summary)
    if entry.how:
        body_parts.append(entry.how)
    todo = render_todo_progress(entry)
    if todo:
        body_parts.append(todo)
    if entry.dev:
        body_parts.append(
            f"<details>\n<summary><b>Developer notes</b></summary>\n\n{entry.dev}\n</details>"
        )
    sources = render_sources(entry)
    if sources:
        body_parts.append(sources)
    body = "\n\n".join(body_parts) if body_parts else "_No details yet._"
    return [f'<a id="{entry.id}"></a>', "<details>", f"<summary><b>{entry.label}</b></summary>", "", body, "</details>", ""]


def render(docs: Docs) -> str:
    titles = {entry.id: entry.title for entry in docs.entries + docs.sections}
    lines = [
        "# Prospero — Feature Reference",
        "",
        "> Generated file. Edit `docs/ROADMAP.md` and the docstrings next to the source code instead.",
        "",
        "This is the full list of everything Prospero does, everything it is working on, and everything that is planned.",
        "",
        "Every feature is a collapsible entry:",
        "",
        "1. The collapsed line shows the status emoji, title, and a one-line summary.",
        "2. Open it for **Details** (what it does / how to use it).",
        "3. **Developer notes** are nested inside when there are implementation details.",
        "",
        "**Status legend**",
        "",
        "| Status         | Meaning                                                          |",
        "| -------------- | ---------------------------------------------------------------- |",
        "| ✅ Implemented | Works today and is part of the main branch.                      |",
        "| 🚧 In progress | Partly built, or built only on a development branch.             |",
        "| 👀 In review   | Built and being tested or polished before it is considered done. |",
        "| 📝 Planned     | Designed or wanted, but not built yet.                           |",
        "| ❌ Canceled    | Thought about, then decided against.                             |",
        "",
        "**Jump to a category**",
        "",
    ]
    lines += [f"- [{category.name}](#{slug(category.name)})" for category in docs.categories]
    lines += ["", render_status_progress(docs.entries), "", "---", ""]

    ordered = sorted(docs.entries, key=lambda entry: entry.index)
    sections_by_category: dict[str, list[Entry]] = {}
    for section in docs.sections:
        sections_by_category.setdefault(section.category, []).append(section)

    for category in docs.categories:
        lines.append(f"## {category.name}")
        category_entries = [entry for entry in ordered if entry.category == category.name]
        lines.append(render_status_progress(category_entries))
        lines.append("")
        if category.description:
            lines += [category.description, ""]
        for entry in category_entries:
            lines += render_entry(entry, titles)
        for section in sections_by_category.get(category.name, []):
            lines += render_section(section, titles)
        lines += ["---", ""]

    lines += ['<p align="center"><a href="#prospero--feature-reference">Back to top</a></p>', ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    _ = parser.add_argument(
        "--check", action="store_true", help="validate sources without writing output"
    )
    args = parser.parse_args()

    try:
        docs = parse_roadmap(ROADMAP)
        parse_source_docstrings(docs)
        output = render(docs)
    except DocsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.check:  # pyright: ignore[reportAny]
        print(f"OK: {len(docs.entries)} features, {len(docs.sections)} sections")
        return 0

    _ = OUTPUT.write_text(output, encoding="utf-8")
    print(f"wrote {OUTPUT.relative_to(ROOT)} ({len(docs.entries)} features)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
