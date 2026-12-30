#!/usr/bin/env python3
"""Check the warehouse matches shared/expected.json, and dashboard files parse.

Run it before a talk, and before trusting any number on a dashboard.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED = json.loads((ROOT / "shared" / "expected.json").read_text())
Q3 = "month >= '2026-07-01' AND month < '2026-10-01'"
failures = 0


def report(ok: bool, name: str, detail: str) -> None:
    global failures
    failures += not ok
    print(f"  {'PASS' if ok else 'FAIL'}  {name}: {detail}")


def query(sql: str) -> list[list[str]]:
    cmd = [
        "docker",
        "compose",
        "exec",
        "-T",
        "warehouse",
        "psql",
        "-U",
        "lab_ro",
        "-d",
        "lab",
        "-At",
        "-c",
        sql,
    ]
    out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if out.returncode:
        sys.exit(f"Cannot query the warehouse. Is it running? Try: make up\n{out.stderr.strip()}")
    return [line.split("|") for line in out.stdout.splitlines()]


def same(name: str, got: float, want: float) -> None:
    report(got == want, name, f"{got:,}" + ("" if got == want else f", expected {want:,}"))


print("Data")
pct = "round(100 * sum(revenue) / sum(revenue_target), 1)"
revenue, attainment = query(f"SELECT round(sum(revenue)), {pct} FROM metrics.monthly_kpis WHERE {Q3}")[0]
same("Q3 2026 revenue", int(revenue), EXPECTED["revenue"])
same("Q3 2026 attainment %", float(attainment), EXPECTED["attainment_pct"])
for region, got in query(f"SELECT region, {pct} FROM metrics.monthly_kpis WHERE {Q3} GROUP BY 1 ORDER BY 2"):
    same(f"{region} attainment %", float(got), EXPECTED["attainment_pct_by_region"][region])
for quarter, got in query(
    "SELECT 'Q' || extract(quarter FROM order_date) || ' 2026', round(sum(revenue)) FROM metrics.daily_revenue "
    "WHERE region = 'EMEA' AND channel = 'partner' "
    "AND order_date >= '2026-04-01' AND order_date < '2026-10-01' GROUP BY 1 ORDER BY 1"
):
    same(f"EMEA partner revenue, {quarter}", int(got), EXPECTED["emea_partner_revenue"][quarter])
lag = int(
    query("SELECT coalesce(extract(epoch FROM now() - max(ts))::int, 99999) FROM ops.request_metrics")[0][0]
)
report(lag <= 30, "live service metrics", f"newest row {lag}s old")

print("Dashboards in Git")
files = sorted((ROOT / "dashboards" / "grafana").glob("*.json"))
for path in files:
    try:
        board = json.loads(path.read_text())
        report(
            bool(board.get("uid")),
            path.name,
            f"{len(board.get('panels', []))} panels, uid {board.get('uid')}",
        )
    except ValueError as err:
        report(False, path.name, str(err))
exports = sorted((ROOT / "dashboards" / "superset").glob("*/metadata.yaml"))
for path in exports:
    report(True, path.parent.name, "Superset export")
if not files and not exports:
    print("  None yet. Build one from a spec: see PROMPTS.md")

sys.exit(f"\n{failures} check(s) failed." if failures else 0)
