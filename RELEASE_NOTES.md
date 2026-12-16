# reposcope 0.2.0

## v0.2: Architecture rules and change impact in CI

```bash
reposcope demo_code --policy demo_code/policy.json --changed warehouse.domain.validation --html report.html
reposcope demo_code --baseline baseline.json --fail-on-cycles --fail-on-warnings
```

JSON policy supports forbidden module-glob imports, cycle rejection and fan-out limits. Add `--exclude` glob arguments or `--max-modules` to bound scans. Violations exit 1; invalid inputs exit 2. Snapshot comparison reports new/removed modules and edges plus new/resolved cyclic components.

The offline demo is generated from an original warehouse application fixture; select graph nodes and search the module table. Rebuild with `python docs/demo/build.py`.


Release scope: local, single-operator workflows. Browser demo checks, package builds and cross-version unit tests run in CI. Not a certification of enterprise deployments, security or production performance. See README and architecture documentation for limitations.
