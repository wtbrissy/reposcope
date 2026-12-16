# Architecture

File discovery → AST parser → import resolution → directed module graph → strongly connected components and reverse breadth-first traversal → JSON and offline HTML.

Edges point from importing to imported module. Fan-in counts other scanned modules directly importing a module; fan-out counts direct local module dependencies. Cyclic components are computed using an iterative graph traversal. Change impact traverses reverse edges and reports shortest graph distance, not confirmed runtime effects.

The scanner never imports or executes inspected files. Resolution uses the project relative path or a conventional src layout; external imports, dynamic imports, unusual namespace package layouts, runtime plugin discovery and conditional execution may be incomplete. HTML displays up to 100 highly connected modules in the graph while keeping all modules in the searchable inventory.
