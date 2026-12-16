import argparse
import json
import sys
from pathlib import Path

from .core import analyze, impact
from .report import render


def main(argv=None):
    p = argparse.ArgumentParser(prog="reposcope")
    p.add_argument("directory", type=Path)
    p.add_argument("--json", type=Path, default=Path("reposcope.json"))
    p.add_argument("--html", type=Path)
    p.add_argument("--changed", help="Module name or relative Python path")
    args = p.parse_args(argv)
    try:
        report = analyze(args.directory)
        if args.changed:
            report["impact"] = impact(report, args.changed)
        args.json.write_text(json.dumps(report, indent=2), encoding="utf-8")
        if args.html:
            args.html.write_text(render(report), encoding="utf-8")
        print(json.dumps(report["summary"], indent=2))
        if args.changed:
            print(json.dumps(report["impact"], indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"reposcope: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
