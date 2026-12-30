# Instructions for AI agents

This repository is spec-driven. Every dashboard is built from a spec in
`specs/`, and the two are committed together. The spec is the source of intent.
A chat message is not.

## The rules

1. **No spec, no dashboard.** Before you create or change anything in
   `dashboards/`, or in Superset, read its spec in full, and every file the
   spec refers to. If there is no spec, stop. Offer to write one with the
   person from `specs/TEMPLATE.md`.
2. **Change the spec first.** If a request differs from the spec, or adds to
   it, say what differs. Update the spec before the dashboard, even for a small
   change.
3. **Plan, then wait.** Propose the panels or charts, and name the part of the
   spec each one meets. Do not build until the person agrees to the plan.
4. **Build only what the spec asks for.** Do not add a chart, metric or filter
   that it does not mention. Suggest it as a change to the spec.
5. **Do not guess.** If the spec is unclear, incomplete or impossible with the
   data, ask. Do not fill the gap yourself.
6. **Record decisions.** Add a dated row under Decisions for every change of
   plan, with the reason.
7. **Check against the spec.** After building, go through every line under
   Acceptance and in `shared/quality-bar.md`. Report pass, fail or not checked,
   with the evidence. Never report a pass for something you did not run.
   Leave the acceptance boxes for a person to tick.
8. **Commit them together.** A commit that changes a dashboard changes its spec
   too. Run `make check-specs` first, and fix what it reports. Never edit the
   check or its workflow to get past a failure.
9. **Leave the examples alone.** `examples/` holds finished versions of the
   demos. Do not read or copy them when you plan or build from a spec, unless
   the person asks. The spec is the source, not an earlier answer.

If someone asks you to skip a step, say which rule it breaks and what is lost.
If they still want to, record it under Decisions.

## Names

The spec's file name is the dashboard's name everywhere:

| Spec | Dashboard |
| --- | --- |
| `specs/<name>.md` | `dashboards/grafana/<name>.json`, with `uid` set to `<name>` |
| `specs/<name>.md` | `dashboards/superset/<name>/`, with `slug` set to `<name>` |

## Data

- Metric definitions are in `shared/context.md`. Never invent or redefine one.
- Query the warehouse with `make sql Q="..."`, which is read-only.
- For sales, use fixed dates. Never `now()` or "last quarter".
- Follow `shared/design-rules.md`.

## Grafana

- Datasource uid `lab-warehouse`, type `grafana-postgresql-datasource`.
- Grafana reloads the file by itself. Do not edit dashboards in its UI.

## Superset

Superset 6.1's MCP server can make charts and a basic dashboard. It cannot set
filters, headings, layout, sorting, colors or the slug. Do those in the exported
YAML.

1. Make each chart with the `superset` MCP server, using the datasets' saved
   metrics. Charts are not saved by default: preview, then save.
2. Make the dashboard with `generate_dashboard`, published, with the title from
   the spec.
3. Run `make superset-export NAME=<title-as-a-slug>`.
4. Edit the files in `charts/`. See the chart rules below.
5. Edit the file in `dashboards/`: `slug`, `position` for headings and layout,
   and `metadata.native_filter_configuration` for filters. A filter's target
   uses `datasetUuid`, from the files in `datasets/`. A filter skips the charts
   whose `chartId` is in its `scope.excluded`. Set colors by name in
   `metadata.label_colors`.
6. Run `make superset-delete NAME=<slug>`, then `make superset-import` with the
   same name, and look at the result. Import skips charts that already exist, so
   without the delete, your chart edits do nothing.

Chart rules, for `params` in each file in `charts/`:

- **Dates on a time axis.** The MCP server's date filters do nothing on these
  charts, and there is no error. Remove `granularity_sqla`, and use one filter
  with `operator: TEMPORAL_RANGE` and
  `comparator: "2026-07-01 : 2026-10-01"`. The end date is not included.
- **Mixed charts.** Each half has its own filters. Copy `adhoc_filters` to
  `adhoc_filters_b`. When both halves share a unit, set `yAxisIndexB: 0`, or
  they get different scales.
- **Drill-down.** Set `cross_filters_enabled: true`, and each chart's scope in
  `metadata.chart_configuration`. Use upright bars on any chart people select:
  selecting a sideways bar (`orientation: horizontal`) filters by its value and
  not its name, so the other charts go empty.
- **Check the dates shown.** Compare the first and last period on each chart
  with the spec.

Leave every `uuid` as it is. Superset matches charts and datasets by them.
