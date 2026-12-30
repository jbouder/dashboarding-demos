# Data and metric definitions

Every spec refers to this file. It says what the data is and what each metric
means, so neither a person nor an AI has to guess.

## The business

Lumen Supply is a made-up online retailer of outdoor and home gear. It sells
in four regions (North America, EMEA, APAC, LATAM) through three channels
(web, mobile, partner). It has a monthly revenue target for each region. Its
storefront runs on five services (web, checkout, payments, search, inventory).

## Two kinds of data

| Data | Covers | Changes? |
| --- | --- | --- |
| Sales | November 2024 to November 21, 2026 | No. It is the same on every machine |
| Service metrics | The last few hours, up to now | Yes. New rows every 5 seconds |

The sales data is fixed so that results can be checked. **Use the dates
2026-07-01 to 2026-10-01 for Q3 2026. Do not use "last quarter" or `now()` for
sales**, because the answer would change with the calendar.

## Connecting

Always use the read-only user, `lab_ro`.

- Grafana: the `Demo warehouse` datasource, uid `lab-warehouse`, type
  `grafana-postgresql-datasource`
- Superset: the `monthly_kpis`, `daily_revenue` and `line_facts` datasets
- To test a query: `make sql Q="SELECT ..."`

## Governed sales metrics

Query the views in schema `metrics`. Do not calculate revenue from the raw
`shop` tables.

| View | One row per | Columns |
| --- | --- | --- |
| `metrics.monthly_kpis` | month and region | `month`, `region`, `revenue`, `revenue_target`, `attainment`, `orders`, `active_customers`, `avg_order_value` |
| `metrics.daily_revenue` | day, region, segment and channel | `order_date`, `region`, `segment`, `channel`, `revenue`, `gross_margin`, `orders`, `customers` |
| `metrics.line_facts` | order line | `order_id`, `ordered_at`, `order_date`, `segment`, `region`, `channel`, `category`, `product`, `units`, `revenue` |

- **Revenue:** completed orders only, net of discounts. In Superset, use the
  saved metric `revenue`.
- **Target:** the monthly plan for each region. Saved metric `target`.
- **Attainment:** total revenue divided by total target. Never average the
  `attainment` column. Saved metric `attainment`.
- **Orders:** completed orders. Saved metric `orders`. In `line_facts` an order
  has several rows, so count distinct `order_id`. The saved metric does.
- **Units:** units sold. Saved metric `units`, on `line_facts` only.
- **Quarter:** calendar quarter, such as `Q3 2026`. A calculated column on the
  Superset dataset `line_facts`, not in the view.

`monthly_kpis` has targets but no channel. `daily_revenue` has channels but no
target. A channel filter cannot apply to a chart that shows targets.

Use `line_facts` for products and categories, or to list the orders behind a
number. Use `daily_revenue` for everything else with a channel. Both give the
same revenue.

## Live service metrics

| Table | One row per | Columns |
| --- | --- | --- |
| `ops.request_metrics` | service, every 5 seconds | `ts`, `service`, `requests`, `errors`, `p95_latency_ms` |
| `ops.incidents` | incident | `service`, `kind` (`errors` or `latency`), `started_at`, `ends_at` |

- **Error rate:** `sum(errors) / sum(requests)` over the period shown.
- **p95 latency:** the highest `p95_latency_ms` reading in the period shown, or
  in each time bucket on a chart. p95 values cannot be averaged correctly. Say
  "highest" in the title.
- **Alert limit:** 5% error rate over the last minute, for 20 seconds. Defined
  in `grafana/provisioning/alerting/service-alerts.yaml`.
- History loaded at startup has a row every 10 seconds, and live rows come
  every 5. For requests per second, divide by the length of the time bucket,
  not by the number of rows.

## Known answers for Q3 2026

`make check` compares the warehouse with `shared/expected.json`.

- Revenue **$5.64M**, **98.6%** of target
- Attainment by region: **EMEA 89.6%**, LATAM 93.3%, APAC 100.8%, North
  America 104.9%
- Why EMEA missed: **partner** revenue fell from about $297K in Q2 to about
  $94K in Q3. Web and mobile grew
