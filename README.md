# Dashboarding demos

Build high-quality dashboards with AI, on platforms made for real work. Two
demos, each built from a written spec and committed to source:

| Demo | Platform | Reader | Spec |
| --- | --- | --- | --- |
| Checkout on-call | Grafana | An engineer, at 3 a.m. | [`specs/checkout-oncall.md`](specs/checkout-oncall.md) |
| Quarterly revenue review | Superset | An executive, before a meeting | [`specs/quarterly-revenue-review.md`](specs/quarterly-revenue-review.md) |

**Status:** the specs, data and platforms are ready. `dashboards/` is empty, so
you can build both yourself. To see finished versions, open
[`examples/`](examples/README.md).

## Why specs

Anybody can vibe code a dashboard. Then someone asks where a number came from,
or who can fix it. Here, the spec answers why, and the committed files rebuild
the result.

- **Reproducible.** Rebuild from the files in `dashboards/`, not from a prompt.
  The same prompt can give a different dashboard each time. The files can't.
- **Explainable.** Each spec records the purpose, definitions and decisions.
  Git records who changed what, and when.
- **Reviewable.** A spec and its dashboard change in the same pull request.

## Start

You need Docker with Compose, `make`, Python 3 and
[Claude Code](https://code.claude.com/docs).

```sh
make up      # start Grafana, Superset and the warehouse
make check   # check the data matches the known answers
make mcp     # connect Claude Code to Superset
```

Then follow [`PROMPTS.md`](PROMPTS.md).

| | URL | Sign-in |
| --- | --- | --- |
| Grafana | <http://localhost:3001> | None needed to view |
| Superset | <http://localhost:8088> | `admin` / `admin` |
| Superset, EMEA only | <http://localhost:8088> | `emea` / `emea-viewer-1` |

## How it works

1. **Write the spec.** Copy [`specs/TEMPLATE.md`](specs/TEMPLATE.md).
2. **Plan.** Claude reads the spec and proposes the charts.
3. **Build.** Claude writes Grafana JSON. For Superset, it makes the charts
   through MCP, then sets the layout and filters in YAML.
4. **Check.** Test the result against the spec's acceptance checks and the
   [quality bar](shared/quality-bar.md).
5. **Commit.** Put the spec and dashboard in one pull request.

To change a dashboard, change its spec first. [`AGENTS.md`](AGENTS.md) gives AI
agents these rules, and `make check-specs` enforces them on every pull request.

## Add a demo

1. Create a branch from `main`.
2. Copy [`specs/TEMPLATE.md`](specs/TEMPLATE.md) to `specs/<name>.md`, and fill
   it in. The file name becomes the dashboard's name everywhere.
3. Run the prompts in [`PROMPTS.md`](PROMPTS.md).
4. Run `make check-specs`, then commit the spec and dashboard together.

Grafana shows the dashboards on the branch you have checked out. Superset keeps
its dashboards when you change branches. Remove one with
`make superset-delete NAME=<name>`.

If the demo needs data that is not here yet:

| To add | Change |
| --- | --- |
| A Superset dataset or metric | `DATASETS` in `superset/setup.py`, and its definition in `shared/context.md` |
| Sales data | The scripts in `warehouse/seed/`. Raise `DATA_VERSION`, or the new data will not load |
| Known answers | `shared/expected.json` and `scripts/check.py` |

## What is here

| Path | Holds |
| --- | --- |
| `specs/` | One spec per dashboard, and a template |
| `shared/` | Metric definitions, design rules, the quality bar and known answers |
| `dashboards/` | The committed dashboards |
| [`examples/`](examples/README.md) | Finished versions of both demos, with their specs |
| `grafana/`, `superset/`, `warehouse/` | Setup for each platform and the data |
| [`AGENTS.md`](AGENTS.md) | The spec-driven rules AI agents follow |
| `scripts/` | The incident, the data and spec checks, and Superset export and import |
| [`RUNBOOK.md`](RUNBOOK.md) | Timings and fallbacks for the talk |

## Limits

- Everything is for local use. Passwords are defaults, ports are bound to your
  own machine, and Superset's MCP server acts as an admin.
- Committed files reproduce a dashboard, not the live data behind it. The sales
  data is fixed, so its numbers always match. The service metrics are live.

The data and setup come from
[dashboarding-lab](https://github.com/jbouder/dashboarding-lab). Licensed under
[Apache 2.0](LICENSE).
