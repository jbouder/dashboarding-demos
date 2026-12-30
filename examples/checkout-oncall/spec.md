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

1. Status in words, the error rate over the last minute, when the current
   incident started and its type, and the age of the newest data.
   - Status follows the error rate only, like the alert. A latency incident
     shows in the incident panel, and does not change the status.
   - An incident counts as current until one minute after it ends.
2. Error rate over time, with a line at 5%. The largest panel. Each point
   covers the minute before it, so the line matches the alert.
3. Requests per second, and p95 latency. For p95, show the highest reading in
   each minute, and say so in the title.
4. Payments' error rate over time, because checkout depends on it. Measured
   the same way as checkout's, with the same line at 5%.
5. Checkout incidents from the last 24 hours. With none, it says "No checkout
   incidents in the last 24 hours".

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
- [ ] It fits a normal browser window on a 1920 x 1080 screen without scrolling

## Decisions

Newest first. Record any change to the plan, and the reason.

| Date | Decision | Why |
| --- | --- | --- |
| December 29, 2026 | Show the age of the newest data beside the status | The design rules ask for freshness, and the layout had no place for it |
| December 29, 2026 | Status follows the error rate only. The incident panel names a latency incident | There is no agreed latency limit, and the status should match the alert |
| December 29, 2026 | An incident stays current until one minute after it ends | The one-minute error rate stays high for a while after an incident ends |
| December 29, 2026 | Error rate over time uses a rolling minute | So the line can be compared with the 5% alert limit |
| December 29, 2026 | p95 latency is the highest reading in each minute | p95 values cannot be averaged correctly |
| December 29, 2026 | An empty incident table says there were none | An empty panel looks broken |
| December 29, 2026 | "One screen" means a normal browser window, not only full screen | That is how the reader will open it |
