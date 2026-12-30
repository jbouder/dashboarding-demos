# Prompts

The same three prompts build every dashboard. Only the spec changes. Run them
in Claude Code, in this repository, one at a time. `AGENTS.md` holds the rules
behind them.

Replace `<name>` in the Plan prompt with the name of a spec:

- `checkout-oncall`, for Grafana
- `quarterly-revenue-review`, for Superset

## 1. Plan

```text
Read specs/<name>.md and every file it refers to. Look at the data it names.
Propose the panels or charts, and say which part of the spec each one meets.
Point out anything unclear, missing or impossible in the spec.
Do not build yet.
```

Then agree a change. Fix the spec before building if the plan shows a gap.

## 2. Build

```text
Update the spec with the change we just agreed, and add a row under Decisions
with the reason. Then build the dashboard at the spec's output.
```

- **Grafana:** Claude writes the JSON file, and tests each query with
  `make sql`. Grafana loads the file within seconds.
- **Superset:** Claude makes the charts and a basic dashboard through the MCP
  server, and exports it. It then edits the YAML for headings, layout and
  filters, and imports it. The steps are in `AGENTS.md`.

## 3. Check

Attach a screenshot of the dashboard.

```text
Check the dashboard against every line under Acceptance in the spec, and
against shared/quality-bar.md. Use the screenshot for layout, and run the
queries for numbers. List pass or fail for each, with the evidence. Then fix
the failures.
```

Tick the acceptance checks in the spec only once a person has seen them pass.

## 4. Commit

Commit the spec and the dashboard together, and open a pull request.

If anyone changed the dashboard in Superset's own interface, export it again
first, and bring the spec up to date:

```sh
make superset-export NAME=quarterly-revenue-review
```

Superset gives charts new numeric IDs each time they are imported, so a fresh
export can show `chartId` changes that mean nothing.
