#!/usr/bin/env python3
"""Check that every dashboard comes from a spec, and changes with it.

  1. Every spec has all its sections, filled in.
  2. Every dashboard has a spec with the same name, and the matching uid or slug.
  3. A dashboard that changed since the base branch has a spec that changed too.

Run by `make check-specs`, and on every pull request. Set BASE_REF to compare
with something other than origin/main. Standard library only.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECTIONS = ["Purpose", "Data", "Layout", "Design rules", "Acceptance", "Decisions"]
problems: list[str] = []


def git(*args: str) -> str | None:
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return out.stdout if out.returncode == 0 else None


def check_spec(path: Path) -> None:
    text = path.read_text()
    where = path.relative_to(ROOT)
    parts = re.split(r"^## (.+)$", text, flags=re.M)
    bodies = dict(zip((p.strip() for p in parts[1::2]), parts[2::2], strict=True))
    for section in SECTIONS:
        if not bodies.get(section, "").strip():
            problems.append(f"{where}: the {section} section is missing or empty")
    if "- [" not in bodies.get("Acceptance", ""):
        problems.append(f"{where}: Acceptance has no checks")
    # Template text looks like [Who, and when]. Skip links and checkboxes.
    for left in re.findall(r"(?<!`)\[[^\]\n]{3,}\](?!\()", text):
        problems.append(f"{where}: still has template text: {left}")


def check_dashboards() -> set[str]:
    names = set()
    for path in sorted((ROOT / "dashboards" / "grafana").rglob("*.json")):
        names.add(path.stem)
        try:
            uid = json.loads(path.read_text()).get("uid")
        except ValueError as err:
            problems.append(f"{path.relative_to(ROOT)}: not valid JSON: {err}")
            continue
        if uid != path.stem:
            problems.append(f"{path.relative_to(ROOT)}: uid is {uid!r}, and should be {path.stem!r}")
    for folder in sorted(p for p in (ROOT / "dashboards" / "superset").iterdir() if p.is_dir()):
        names.add(folder.name)
        found = "".join(p.read_text() for p in (folder / "dashboards").glob("*.yaml"))
        if not re.search(rf"^slug: ['\"]?{re.escape(folder.name)}['\"]?$", found, flags=re.M):
            problems.append(f"{folder.relative_to(ROOT)}: slug should be {folder.name!r}")
    for name in sorted(names):
        if not (ROOT / "specs" / f"{name}.md").exists():
            problems.append(f"dashboard {name!r} has no spec. Write specs/{name}.md first")
    return names


def check_changes() -> str:
    ref = os.environ.get("BASE_REF", "origin/main")
    base = (git("merge-base", ref, "HEAD") or "").strip()
    if not base:
        if os.environ.get("CI"):
            problems.append(f"cannot compare with {ref}, so spec changes were not checked")
        return f"not compared: {ref} not found"
    changed = set((git("diff", "--name-only", base) or "").splitlines())
    changed |= set((git("ls-files", "--others", "--exclude-standard") or "").splitlines())
    for name in sorted(
        {m[1] for f in changed if (m := re.match(r"dashboards/(?:grafana|superset)/([^/]+?)(?:\.json$|/)", f))}
    ):
        if f"specs/{name}.md" not in changed:
            problems.append(f"dashboard {name!r} changed, but specs/{name}.md did not. Record why under Decisions")
    return f"compared with {ref}"


specs = sorted(p for p in (ROOT / "specs").glob("*.md") if p.name != "TEMPLATE.md")
for spec in specs:
    check_spec(spec)
dashboards = check_dashboards()
compared = check_changes()

print(f"{len(specs)} specs, {len(dashboards)} dashboards, {compared}")
for problem in problems:
    print(f"  FAIL  {problem}")
if problems:
    sys.exit(1)
print("  PASS  every dashboard matches its spec")
