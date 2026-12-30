#!/usr/bin/env python3
"""Move a Superset dashboard between Superset and Git.

  superset_assets.py export quarterly-revenue-review   Superset -> dashboards/superset/
  superset_assets.py import quarterly-revenue-review   dashboards/superset/ -> Superset
  superset_assets.py delete quarterly-revenue-review   remove it from Superset only

Import replaces a dashboard that already exists. The name is the dashboard's
URL slug, or its title in that form. Standard library only.
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path

BASE = os.environ.get("SUPERSET_URL", f"http://localhost:{os.environ.get('SUPERSET_PORT', '8088')}")
ROOT = Path(__file__).resolve().parent.parent / "dashboards" / "superset"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


class Superset:
    def __init__(self) -> None:
        self.token = ""
        body = {
            "username": "admin",
            "password": os.environ.get("SUPERSET_ADMIN_PASSWORD", "admin"),
            "provider": "db",
        }
        self.token = json.loads(self.call("POST", "/api/v1/security/login", json.dumps(body).encode()))[
            "access_token"
        ]

    def call(
        self, method: str, path: str, data: bytes | None = None, kind: str = "application/json"
    ) -> bytes:
        req = urllib.request.Request(BASE + path, data=data, method=method, headers={"Content-Type": kind})
        if self.token:
            req.add_header("Authorization", f"Bearer {self.token}")
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                return res.read()
        except urllib.error.HTTPError as err:
            sys.exit(f"{method} {path} failed: {err.code} {err.read().decode(errors='replace')[:600]}")
        except urllib.error.URLError as err:
            sys.exit(f"Cannot reach Superset at {BASE}: {err.reason}. Is it running? Try: make up")

    def dashboards(self, name: str) -> list[dict]:
        found = json.loads(self.call("GET", "/api/v1/dashboard/?q=(page_size:100)"))["result"]
        return [d for d in found if name in (d.get("slug"), slugify(d["dashboard_title"]))]

    def one(self, name: str) -> dict:
        found = self.dashboards(name)
        if len(found) != 1:
            sys.exit(f"Expected one dashboard called {name!r} in Superset, found {len(found)}.")
        return found[0]


def export(api: Superset, name: str) -> None:
    dashboard = api.one(name)
    archive = zipfile.ZipFile(
        io.BytesIO(api.call("GET", f"/api/v1/dashboard/export/?q=!({dashboard['id']})"))
    )
    # Superset puts everything in a folder named after the export time, and ends
    # file names with a database ID that changes on every import. Drop both, so
    # diffs show real changes only.
    names = {}
    for item in archive.infolist():
        path = Path(*Path(item.filename).parts[1:])
        if not item.is_dir() and ".." not in path.parts:
            short = path.with_name(re.sub(r"_\d+\.yaml$", ".yaml", path.name))
            names[item] = path if short in names.values() else short

    target = ROOT / name
    shutil.rmtree(target, ignore_errors=True)
    for item, relative in names.items():
        text = archive.read(item).decode()
        if relative.name == "metadata.yaml":
            text = re.sub(r"^timestamp:.*\n", "", text, flags=re.M)
        if re.search(r"://[^:/\s]+:(?!X{4,}@)[^@\s]+@", text):
            sys.exit(f"{relative} holds a readable password. Nothing more was written.")
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    files = sum(1 for p in target.rglob("*") if p.is_file())
    print(
        f"Exported {dashboard['dashboard_title']!r}: {files} files in {target.relative_to(ROOT.parent.parent)}"
    )


def load(api: Superset, name: str) -> None:
    source = ROOT / name
    if not (source / "metadata.yaml").exists():
        sys.exit(f"No export in {source.relative_to(ROOT.parent.parent)}")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            text = path.read_text()
            if path.name == "metadata.yaml":
                text += "timestamp: '2026-01-01T00:00:00+00:00'\n"
            archive.writestr(f"{name}/{path.relative_to(source).as_posix()}", text)

    # The connection already exists. Its password is not in Git, so send the
    # demo's read-only one in case Superset asks for it.
    passwords = {f"databases/{p.name}": "lab_ro" for p in (source / "databases").glob("*.yaml")}
    boundary = uuid.uuid4().hex
    parts = b"".join(
        f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()
        for key, value in {"overwrite": "true", "passwords": json.dumps(passwords)}.items()
    )
    parts += (
        f'--{boundary}\r\nContent-Disposition: form-data; name="formData"; filename="{name}.zip"\r\n'
        "Content-Type: application/zip\r\n\r\n"
    ).encode()
    body = parts + buffer.getvalue() + f"\r\n--{boundary}--\r\n".encode()
    api.call("POST", "/api/v1/dashboard/import/", body, f"multipart/form-data; boundary={boundary}")
    dashboard = api.one(name)
    print(f"Imported {dashboard['dashboard_title']!r}: {BASE}{dashboard['url']}")


def delete(api: Superset, name: str) -> None:
    dashboard = api.one(name)
    charts = json.loads(api.call("GET", f"/api/v1/dashboard/{dashboard['id']}/charts"))["result"]
    api.call("DELETE", f"/api/v1/dashboard/{dashboard['id']}")
    for chart in charts:
        api.call("DELETE", f"/api/v1/chart/{chart['id']}")
    print(f"Deleted {dashboard['dashboard_title']!r} and its {len(charts)} charts from Superset.")


if __name__ == "__main__":
    commands = {"export": export, "import": load, "delete": delete}
    if len(sys.argv) != 3 or sys.argv[1] not in commands or slugify(sys.argv[2]) != sys.argv[2]:
        sys.exit(__doc__)
    commands[sys.argv[1]](Superset(), sys.argv[2])
