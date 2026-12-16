import argparse
import json
import sys
from pathlib import Path

from .core import analyze, impact
from .policy import check_policy, compare
from .report import render


def main(argv=None):
    p = argparse.ArgumentParser(prog="reposcope")
    p.add_argument("directory", type=Path)
    p.add_argument("--json", type=Path, default=Path("reposcope.json"))
    p.add_argument("--html", type=Path)
    p.add_argument("--changed", help="Module name or relative Python path")
    p.add_argument("--baseline", type=Path, help="Previous JSON scan")
    p.add_argument("--policy", type=Path, help="JSON architecture contract")
    p.add_argument("--exclude", action="append", default=[], help="Relative path glob; repeatable")
    p.add_argument("--max-modules", type=int, default=10000)
    p.add_argument("--fail-on-cycles", action="store_true")
    p.add_argument("--fail-on-warnings", action="store_true")
    args = p.parse_args(argv)
    try:
        report = analyze(args.directory, args.exclude, args.max_modules)
        if args.changed:
            report["impact"] = impact(report, args.changed)
        if args.baseline:
            report["comparison"] = compare(json.loads(args.baseline.read_text(encoding="utf-8")), report)
        if args.policy:
            report["policy"] = check_policy(report, json.loads(args.policy.read_text(encoding="utf-8")))
        args.json.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.html:
            args.html.write_text(render(report), encoding="utf-8")
        print(json.dumps(report["summary"], indent=2))
        if args.changed:
            print(json.dumps(report["impact"], indent=2))
        if args.policy:
            print(json.dumps(report["policy"], indent=2))
        if args.fail_on_cycles and report["cycles"] or args.fail_on_warnings and report["warnings"] or not report.get("policy", {"passed": True})["passed"]:
            return 1
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"reposcope: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
