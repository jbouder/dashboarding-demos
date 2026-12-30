# Checkout on-call

Platform: Grafana. Owner: Johnny Bouder. Status: draft.
Output: `dashboards/grafana/checkout-oncall.json`

## Purpose

Reader: the engineer on call for checkout, perhaps at 3 a.m. after an alert.
It must answer, in five seconds: is checkout healthy, since when, and how bad
is it?
They will then: decide whether to act, and where to look first.

## Data

- Source: the `Demo warehouse` datasource, uid `lab-warehouse`
- Tables: `ops.request_metrics` and `ops.incidents`, for `service = 'checkout'`
- Definitions: `shared/context.md`
- Period: live, the last hour by default, refreshed every 5 seconds
- Limit: 5% error rate, from
  `grafana/provisioning/alerting/service-alerts.yaml`

## Layout

1. Status in words, the error rate over the last minute, and when the current
   incident started.
2. Error rate over time, with a line at 5%. The largest panel.
3. Requests per second, and p95 latency.
4. Payments' error rate, because checkout depends on it.
5. Checkout incidents from the last 24 hours.

## Design rules

Follow `shared/design-rules.md` for operational dashboards.

## Acceptance

Meet `shared/quality-bar.md`, plus:

- [ ] Every query runs as `lab_ro`
- [ ] With no incident, the status reads "Healthy"
- [ ] Within a minute of `make incident`, the status reads "Unhealthy" and the
      error rate is above 5%
- [ ] If the newest data is over a minute old, the status reads "No recent
      data", and not "Healthy"
- [ ] It fits one 1920 x 1080 screen without scrolling

## Decisions

Newest first. Record any change to the plan, and the reason.

| Date | Decision | Why |
| --- | --- | --- |
