# Runbook

For the talk "Building High-Quality Dashboards with AI". Each demo has 11
minutes.

## Before the talk

- [ ] Run `make up`, then `make check`. Every check passes.
- [ ] Run `make mcp`, and check that Claude Code can list Superset's datasets.
- [ ] Build both dashboards once, and time them. Commit each on its own branch:
      `demo/grafana-finished` and `demo/superset-finished`.
- [ ] Practice `make superset-delete` and `make superset-import`.
- [ ] Take the two screenshots for slide 5.
- [ ] Start from a clean `main`, with neither dashboard in it.
- [ ] Open tabs: Grafana, Superset as `admin`, and Superset as `emea` in a
      private window.

## Demo 1: Grafana

| Time | Do |
| --- | --- |
| 0:00 | Show `specs/checkout-oncall.md`. Run the Plan prompt |
| 2:00 | Change one panel. Run the Build prompt |
| 6:00 | Open the dashboard. Run the Check prompt with a screenshot |
| 8:30 | Commit the spec and JSON. Show the diff |
| 9:30 | Run `make incident`, and watch the status change |

**Fallback:** `git checkout demo/grafana-finished`, then start at 6:00.

## Demo 2: Superset

| Time | Do |
| --- | --- |
| 0:00 | Show `specs/quarterly-revenue-review.md`. Run the Plan prompt |
| 2:00 | Change one chart. Run the Build prompt. Show the YAML Claude edits |
| 6:30 | Compare with the known answers. Refresh as the `emea` user |
| 8:30 | Commit the spec and YAML. Show the diff |
| 9:30 | Run `make superset-delete NAME=quarterly-revenue-review`, show it is gone, then run `make superset-import` with the same name |

**Fallback:** `git checkout demo/superset-finished`, run `make superset-import
NAME=quarterly-revenue-review`, then start at 6:30.

## If something breaks

| Problem | Do this |
| --- | --- |
| A port is taken | Stop `dashboarding-lab` if it is running, or change the port in `.env` |
| Numbers differ from the spec | `make check`. If it fails, `make reset`, then `make up` |
| Grafana does not show the dashboard | `docker compose logs grafana`, and look for the file name |
| Claude Code cannot see Superset | `docker compose logs superset-mcp`, then `make mcp` again |
