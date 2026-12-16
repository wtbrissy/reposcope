# Architecture

File discovery → AST parser → import resolution → directed module graph → strongly connected components and reverse breadth-first traversal → architecture policy + graph diff → JSON and offline HTML.

Edges point from importing to imported module; the report visualizes that direction. Fan-in and fan-out describe direct local module edges. Reverse traversal reports minimal graph distance, not confirmed runtime effects. Architecture contracts contain module-glob forbidden imports, optional cycle gates and fan-out limits. Snapshot comparison reports module/edge additions/removals and cycle changes.

The scanner never imports or executes inspected files. Conventional src layout and relative imports are supported; runtime plugin discovery, dynamic imports, unconventional namespace packages and conditional execution may be incomplete. Scan limits and exclusions are configurable. Parse warnings are explicit; use `--fail-on-warnings` when completeness is required.

HTML displays up to 100 highly connected modules and keeps all modules in the searchable inventory. The local demo scans a small synthetic warehouse application, not an externally measured production repository.
