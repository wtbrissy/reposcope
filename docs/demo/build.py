"""Generate an offline interactive architecture report from the sample code."""
from pathlib import Path
import json
from reposcope import analyze, impact
from reposcope.policy import check_policy
from reposcope.report import render

root=Path(__file__).resolve().parents[2]
report=analyze(root/"demo_code")
report["impact"]=impact(report,"warehouse.domain.validation")
report["policy"]=check_policy(report,json.loads((root/"demo_code/policy.json").read_text()))
(root/"docs/demo/index.html").write_text(render(report), encoding="utf-8")
(root/"docs/demo/graph.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
