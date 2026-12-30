# Examples

Finished versions of the two demos, to show what a spec produces. Neither one
loads by itself: Grafana and Superset only use the files in `dashboards/`.

Each folder holds the finished spec, the dashboard files and a screenshot. The
specs differ from the ones in [`specs/`](../specs). They include the decisions
made while planning and building, with the reasons.

Run these commands from the top of the repository, with everything started by
`make up`.

## Checkout on-call, in Grafana

Is checkout healthy, since when, and how bad is it?
[Read the spec](checkout-oncall/spec.md).

![The checkout dashboard, with the status Healthy](checkout-oncall/screenshot.png)

```sh
# Load it. After about 10 seconds, open http://localhost:3001/d/checkout-oncall
# If the page says it is not found, wait a moment and reload.
cp examples/checkout-oncall/checkout-oncall.json dashboards/grafana/

# Remove it.
rm dashboards/grafana/checkout-oncall.json
```

Run `make incident` while it is open to see the status change.

## Quarterly revenue review, in Superset

Did we hit target in Q3 2026, where did we miss, and why?
[Read the spec](quarterly-revenue-review/spec.md).

![The revenue dashboard, with no filters selected](quarterly-revenue-review/screenshot.png)

```sh
# Load it.
cp -R examples/quarterly-revenue-review/dashboard dashboards/superset/quarterly-revenue-review
make superset-import NAME=quarterly-revenue-review

# Remove it.
make superset-delete NAME=quarterly-revenue-review
rm -r dashboards/superset/quarterly-revenue-review
```

Do not load an example over a dashboard you are building. It uses the same name,
and replaces your files. Do not commit a loaded example either:
`make check-specs` fails, because its spec did not change with it.
