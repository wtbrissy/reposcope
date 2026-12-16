"""Static import graph: source files only, never execute the inspected project."""
from __future__ import annotations

import ast
import tokenize
from collections import defaultdict, deque
from pathlib import Path

EXCLUDED = {".git", ".venv", "venv", "node_modules", "__pycache__", "build", "dist", ".tox", ".mypy_cache"}


def _module(path: Path, root: Path):
    parts = list(path.relative_to(root).with_suffix("").parts)
    if len(parts) > 1 and parts[0] == "src":
        parts = parts[1:]
    if parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts) if parts else "__root__"


def _resolve(name, modules):
    """Match the most specific known local module, including an imported symbol's parent."""
    while name:
        if name in modules:
            return name
        name = name.rpartition(".")[0]
    return None


def _components(graph):
    """Iterative Kosaraju strongly connected components."""
    visited, order = set(), []
    for start in sorted(graph):
        if start in visited:
            continue
        stack = [(start, False)]
        while stack:
            node, exiting = stack.pop()
            if exiting:
                order.append(node)
                continue
            if node in visited:
                continue
            visited.add(node)
            stack.append((node, True))
            stack.extend((neighbor, False) for neighbor in sorted(graph[node], reverse=True) if neighbor not in visited)
    reverse = defaultdict(set)
    for node, neighbors in graph.items():
        for neighbor in neighbors:
            reverse[neighbor].add(node)
    visited, components = set(), []
    for start in reversed(order):
        if start in visited:
            continue
        component, stack = [], [start]
        visited.add(start)
        while stack:
            node = stack.pop()
            component.append(node)
            for neighbor in reverse[node]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        if len(component) > 1 or component[0] in graph[component[0]]:
            components.append(sorted(component))
    return sorted(components)


def analyze(directory, exclude=(), max_modules=10000):
    root = Path(directory).resolve()
    if not root.is_dir():
        raise ValueError("Directory does not exist")
    if max_modules < 1:
        raise ValueError('max_modules must be positive')
    from fnmatch import fnmatchcase
    paths = []
    for path in sorted(root.rglob("*.py")):
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            continue
        if EXCLUDED & set(path.relative_to(root).parts) or any(
                fnmatchcase(path.relative_to(root).as_posix(), pattern) for pattern in exclude):
            continue
        paths.append(path)
        if len(paths) > max_modules:
            raise ValueError(f'Module scan exceeds limit of {max_modules}')
    modules = {}
    warnings = []
    for path in paths:
        name = _module(path, root)
        if name in modules:
            warnings.append({"path": path.relative_to(root).as_posix(), "warning": "duplicate module name; skipped"})
            continue
        modules[name] = path
    graph = {name: set() for name in modules}
    external = {name: set() for name in modules}
    nodes = []
    for name, path in modules.items():
        relative = path.relative_to(root).as_posix()
        try:
            if path.stat().st_size > 2_000_000:
                raise ValueError("source file exceeds 2 MB")
            with tokenize.open(path) as source:
                text = source.read()
            tree = ast.parse(text, filename=relative)
        except (OSError, SyntaxError, UnicodeError, ValueError) as exc:
            warnings.append({"path": relative, "warning": str(exc)})
            nodes.append({"module": name, "path": relative, "lines": 0, "functions": 0, "classes": 0})
            continue
        package = name if path.name == "__init__.py" else name.rpartition(".")[0]
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                prefix = node.module or ""
                if node.level:
                    parts = package.split(".") if package else []
                    remove = node.level - 1
                    if not parts or remove >= len(parts):
                        warnings.append({"path": relative, "warning": f"unresolved relative import at line {node.lineno}"})
                        continue
                    base = ".".join(parts[:len(parts)-remove])
                    prefix = ".".join(filter(None, (base, prefix)))
                for alias in node.names:
                    candidate = ".".join(filter(None, (prefix, alias.name)))
                    imports.append(candidate if _resolve(candidate, modules) else prefix)
        for imported in imports:
            if not imported:
                continue
            resolved = _resolve(imported, modules)
            if resolved and resolved != name:
                graph[name].add(resolved)
            elif not resolved:
                external[name].add(imported.split(".")[0])
        nodes.append({"module": name, "path": relative, "lines": len(text.splitlines()),
                      "functions": sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree)),
                      "classes": sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))})
    incoming = defaultdict(int)
    edges = [{"source": name, "target": dep} for name in sorted(graph) for dep in sorted(graph[name])]
    for edge in edges:
        incoming[edge["target"]] += 1
    for node in nodes:
        name = node["module"]
        node["fan_out"] = len(graph[name])
        node["fan_in"] = incoming[name]
        node["external_imports"] = sorted(external[name])
    cycles = _components(graph)
    return {"modules": sorted(nodes, key=lambda x: x["module"]), "edges": edges, "cycles": cycles, "warnings": warnings,
            "summary": {"modules": len(nodes), "edges": len(edges), "cyclic_components": len(cycles),
                        "warnings": len(warnings)}}


def impact(report, changed):
    names = {node["module"] for node in report["modules"]}
    mapping = {node["path"]: node["module"] for node in report["modules"]}
    target = mapping.get(changed, changed)
    if target not in names:
        raise ValueError(f"Unknown module or path: {changed}")
    reverse = defaultdict(set)
    for edge in report["edges"]:
        reverse[edge["target"]].add(edge["source"])
    visited = {target}
    queue = deque([(target, 0)])
    upstream = []
    while queue:
        current, distance = queue.popleft()
        for neighbor in sorted(reverse[current]):
            if neighbor not in visited:
                visited.add(neighbor)
                upstream.append({"module": neighbor, "distance": distance + 1})
                queue.append((neighbor, distance + 1))
    return {"changed": target, "affected": upstream}
