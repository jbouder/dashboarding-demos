# Examples

Finished dashboards, to show what a spec produces: the two demos, and a more
advanced one for each platform, with drill-down. None of them load by
themselves: Grafana and Superset only use the files in `dashboards/`.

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

## Service health, in Grafana (advanced)

Which service is in trouble, how bad is it, and what happened?
[Read the spec](service-health/spec.md).

![Five services in a table, with charts zoomed to one checkout incident](service-health/screenshot.png)

```sh
# Load it. After about 10 seconds, open http://localhost:3001/d/service-health
cp examples/service-health/service-health.json dashboards/grafana/

# Remove it.
rm dashboards/grafana/service-health.json
```

To drill down:

1. Run `./scripts/incident.sh payments`. Within a minute, payments moves to the
   first row and reads "Unhealthy".
2. Select **payments** to show it in the charts below.
3. Select the incident's start time to zoom every chart to it.
4. Select **Back to the last hour** to undo the zoom.

Try `./scripts/incident.sh search latency 5` for a different kind.

## Revenue drill-down, in Superset (advanced)

Where did the Q3 2026 miss come from, down to the orders?
[Read the spec](revenue-drilldown/spec.md).

![The dashboard with EMEA and partner selected](revenue-drilldown/screenshot.png)

It needs the `line_facts` dataset. If you set this up before December 30, 2026,
run `make up` once to add it.

```sh
# Load it.
cp -R examples/revenue-drilldown/dashboard dashboards/superset/revenue-drilldown
make superset-import NAME=revenue-drilldown

# Remove it.
make superset-delete NAME=revenue-drilldown
rm -r dashboards/superset/revenue-drilldown
```

To drill down:

1. Select the **EMEA** bar, the lowest region. Partner falls from $297K to $94K.
2. Select a **partner** bar. Revenue drops in July and is back in October.
   Enterprise and Camping fall the most.
3. Right-click the blue **Camping** bar. Choose **Drill to detail by**, then
   **Drill to detail by all**, to list the 21 order lines behind it.
4. To go back, close the tags (×) under **Cross-filters**, on the left.

Sign in as `emea` and do the same. Only EMEA appears, in the order lines too.

## Before you load one

Do not load an example over a dashboard you are building. It uses the same name,
and replaces your files. Do not commit a loaded example either:
`make check-specs` fails, because its spec did not change with it.
