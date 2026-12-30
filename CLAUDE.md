# Working in this repository

Dashboards here are built from specs, and both are committed.

- The spec in `specs/` is the source of intent. If the request and the spec
  disagree, say so and update the spec first.
- Metric definitions are in `shared/context.md`. Never invent or redefine one.
- Follow `shared/design-rules.md` and `shared/quality-bar.md`.
- Record every change of plan under Decisions in the spec, with the reason.
- Query the warehouse with `make sql Q="..."`, which is read-only.
- For sales, use fixed dates. Never `now()` or "last quarter".

## Grafana

- One JSON file per dashboard in `dashboards/grafana/`, named after its spec,
  with `uid` equal to the file name without `.json`.
- Datasource uid `lab-warehouse`, type `grafana-postgresql-datasource`.
- Grafana reloads the file by itself. Do not edit dashboards in its UI.

## Superset

Superset 6.1's MCP server can make charts and a basic dashboard. It cannot set
filters, headings, layout or the slug. Do those in the exported YAML.

1. Make each chart with the `superset` MCP server, using the datasets' saved
   metrics. Charts are not saved by default: preview, then save.
2. Make the dashboard with `generate_dashboard`, published, with the title from
   the spec.
3. Run `make superset-export NAME=<title-as-a-slug>`.
4. Edit the file in `dashboards/`: `slug`, `position` for headings and layout,
   and `metadata.native_filter_configuration` for filters. A filter's target
   uses `datasetUuid`, from the files in `datasets/`. A filter skips the charts
   whose `chartId` is in its `scope.excluded`.
5. Run `make superset-import NAME=<slug>`, and look at the result.

Leave every `uuid` as it is. Superset matches charts and datasets by them.

Do not say a check passed unless you ran it. Leave acceptance boxes for a
person to tick.
