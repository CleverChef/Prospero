# Feature doc guide

This project generates `docs/FEATURES.md`.

The generator (`scripts/generate_features.py`) merges two sources:

- `docs/ROADMAP.md`: owns **order** and **category** for every feature, and holds full details only for features with no relevant code home.
- Source docstrings (`feature:` blocks): own the **status and details** for features that have a clear code home.

When the same field is defined in both places, the docstring value wins and the generator prints a warning telling you to remove that field from `docs/ROADMAP.md`.

## Where to put a feature

| Situation                                                               | Put this in `docs/ROADMAP.md`                                             | Put this in code                                     |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------- | ---------------------------------------------------- |
| Feature has a clear code home in this repo                              | Stub: `## <id>` + `category:` (in the right position)                     | Full `feature:` docstring near the owning code       |
| No code home yet / design only / work is on another branch              | Full entry (`category`, `title`, `summary`, how/dev, optional `canceled`) | Nothing                                              |
| Category-level note (`@command_line`, `@known_issues`, `@future_ideas`) | Section entry (`## @...`, `category`, `title`, `label`, details/dev)      | Optional; supported if there is a real owning module |

The position of `## <id>` in `docs/ROADMAP.md` is the position in the generated `FEATURES.md`.

## ROADMAP stub

Use a stub when the details live in a source docstring:

```md
## feature-id
category: Category Name
```

Keep the stub in the correct place in the file. The category must match a name in the `## @categories` list.

## ROADMAP-only entry

Use a full entry only when there is no relevant code to attach a docstring to:

```md
## feature-id
category: Category Name
title: Human title
summary: One-line summary.
details:
  What it does / how to use it / user-facing behavior.
dev:
  Implementation notes.
```

Optional:

- `status: implemented | in progress | in review | planned | canceled` (omit for normal planned entries)
- `canceled: <reason>` (marks the feature canceled)
- `related: other-feature-id, another-feature-id` (links to related features)
- `## Details` / `## Developer notes` section blocks instead of `details:` / `dev:` fields (`how:` is also accepted)

## Source docstring format

Put the block inside a module, class, or function docstring near the code that owns the feature:

```py
"""feature: feature-id
title: Human title
status: implemented
summary: One-line summary.

## Details

User-facing behavior and examples.

## Developer notes

Implementation details, key files, and constraints.
"""
```

Rules:

- `feature:` must match an existing `## <id>` in `docs/ROADMAP.md`.
- `status` is required for source docstrings: `implemented`, `in progress`, `in review`, `planned`, or `canceled`.
- `title` and `summary` are required unless the roadmap already provides them (prefer defining them in one place).
- Omit `category` from docstrings when the roadmap already owns it; the generator warns on duplicates.
- `related` is an optional comma/space-separated list of feature ids; each id must exist. `related` is merged from roadmap and docstring (deduped, roadmap first) so conceptual relations can live in `docs/ROADMAP.md` and implementation relations in docstrings.
- `canceled` needs a reason. A roadmap-canceled feature cannot be overridden by a non-canceled docstring.
- Multiple `feature:` blocks may live in one docstring when features are closely related.

## Generated output

Each feature becomes a collapsible entry:

1. Collapsed line: status emoji + bold title + summary.
2. Body: **Details** (what it does / how to use it).
3. **Related** links (when present) to other feature entries.
4. Nested **Developer notes** (when present).
5. Nested **Sources** (per-field provenance, for traceability).

Each entry also has a stable HTML anchor (`id="<feature-id>"`) for linking.

Status emojis:

- ✅: implemented
- 🚧: in progress
- 👀: in review
- 📝: planned
- ❌: canceled

## Commands

```sh
uv run python scripts/generate_features.py          # regenerate docs/FEATURES.md
uv run python scripts/generate_features.py --check  # validate sources
uv run pytest tests/test_generate_features.py -q    # generator tests
```

The pre-commit hook runs the generator for changes to `src/**/*.py`, `docs/ROADMAP.md`, or `scripts/generate_features.py`.

## Common mistakes

- Editing `docs/FEATURES.md` directly.
- Adding a source docstring without a matching ROADMAP entry.
- Duplicating fields in roadmap and docstring (remove the roadmap copy; the warning names the field).
- Using an unknown category name.
- Forgetting to regenerate after changing a feature docstring or roadmap entry.
