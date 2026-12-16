"""Architecture policy checks and deterministic graph comparisons."""
from __future__ import annotations
from fnmatch import fnmatchcase


def check_policy(report, policy):
    if not isinstance(policy, dict):
        raise ValueError("Policy must be an object")
    rules = policy.get("forbidden_imports", [])
    if not isinstance(rules, list):
        raise ValueError("forbidden_imports must be a list")
    for rule in rules:
        if not isinstance(rule, dict) or not all(isinstance(rule.get(k), str) and rule[k] for k in ("source", "target")):
            raise ValueError("Each forbidden import rule needs source and target glob strings")
    if not isinstance(policy.get("no_cycles", False), bool):
        raise ValueError("no_cycles must be boolean")
    violations = []
    for edge in report["edges"]:
        for rule in rules:
            if fnmatchcase(edge["source"], rule["source"]) and fnmatchcase(edge["target"], rule["target"]):
                violations.append({"rule": "forbidden_import", **edge,
                                   "reason": rule.get("reason", "Architecture boundary")})
    if policy.get("no_cycles"):
        for component in report["cycles"]:
            violations.append({"rule": "cycle", "modules": component})
    max_fan_out = policy.get("max_fan_out")
    if max_fan_out is not None:
        if not isinstance(max_fan_out, int) or max_fan_out < 0:
            raise ValueError("max_fan_out must be a non-negative integer")
        for node in report["modules"]:
            if node["fan_out"] > max_fan_out:
                violations.append({"rule": "fan_out", "module": node["module"],
                                   "actual": node["fan_out"], "limit": max_fan_out})
    return {"passed": not violations, "violations": violations}


def compare(baseline, current):
    old_nodes = {n["module"] for n in baseline["modules"]}
    new_nodes = {n["module"] for n in current["modules"]}
    old_edges = {(e["source"], e["target"]) for e in baseline["edges"]}
    new_edges = {(e["source"], e["target"]) for e in current["edges"]}
    old_cycles = {tuple(sorted(c)) for c in baseline["cycles"]}
    new_cycles = {tuple(sorted(c)) for c in current["cycles"]}
    def edges(items):
        return [{"source": a, "target": b} for a,b in sorted(items)]
    return {"added_modules": sorted(new_nodes-old_nodes), "removed_modules": sorted(old_nodes-new_nodes),
            "added_edges": edges(new_edges-old_edges), "removed_edges": edges(old_edges-new_edges),
            "new_cycles": [list(c) for c in sorted(new_cycles-old_cycles)],
            "resolved_cycles": [list(c) for c in sorted(old_cycles-new_cycles)]}
