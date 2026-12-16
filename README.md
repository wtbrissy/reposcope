# RepoScope

**Understand the codebase before you change it.**

[![CI](https://github.com/wtbrissy/reposcope/actions/workflows/ci.yml/badge.svg)](https://github.com/wtbrissy/reposcope/actions/workflows/ci.yml)

![Actual generated dashboard](docs/demo/screenshot.png)

**[Download the interactive or standalone demo and packages from Releases](https://github.com/wtbrissy/reposcope/releases/latest).**



RepoScope generates a static Python dependency graph, an interactive offline report, circular-dependency diagnostics and upstream change-impact paths. It never imports or executes the project being scanned.

## Quick start

```bash
pip install .
reposcope examples --html architecture.html --changed sample_app/validation.py
reposcope path/to/a/python/repo --json graph.json --html report.html
```

Open the generated HTML file. Click graph nodes, filter the module inventory, and inspect direct dependencies and transitive upstream impact. No API, CDN, or network access is required.

```mermaid
flowchart TD
  A[api.py] --> B[service.py]
  B --> C[repository.py]
  C --> D[validation.py]
```

When validation changes, the sample identifies repository, service, and API modules as potentially affected in increasing graph distance.

## Features

- Python AST-based analysis with conventional src layout and relative imports.
- Local dependencies, imported-by counts, fan-out and external import roots.
- Strongly connected components for circular dependencies.
- Reverse breadth-first change-impact analysis.
- Standalone HTML graph with a searchable inventory, offline.
- Explicit parse warnings.

Static edges do not prove runtime execution or breakage. Dynamic imports and nonstandard module resolution are not guaranteed to be detected. [Architecture and limitations](docs/ARCHITECTURE.md).

## v0.2: Architecture rules and change impact in CI

```bash
reposcope demo_code --policy demo_code/policy.json --changed warehouse.domain.validation --html report.html
reposcope demo_code --baseline baseline.json --fail-on-cycles --fail-on-warnings
```

JSON policy supports forbidden module-glob imports, cycle rejection and fan-out limits. Add `--exclude` glob arguments or `--max-modules` to bound scans. Violations exit 1; invalid inputs exit 2. Snapshot comparison reports new/removed modules and edges plus new/resolved cyclic components.

The offline demo is generated from an original warehouse application fixture; select graph nodes and search the module table. Rebuild with `python docs/demo/build.py`.

## Development

```bash
python -m unittest discover -s tests -v
```

MIT licensed; v0.2 · limited-scope open-source release.
