# Dashboards

Built from the specs in `specs/`. Commit a dashboard with the spec it came
from.

- `grafana/`: one JSON file per dashboard. Grafana loads them from here.
- `superset/`: one folder of YAML per dashboard, written by
  `make superset-export` and loaded by `make superset-import`.
