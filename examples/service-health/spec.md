# Service health

Platform: Grafana. Owner: Johnny Bouder. Status: draft.
Output: `dashboards/grafana/service-health.json`

## Purpose

Reader: an engineer on call for the whole storefront, who does not know yet
which service has the problem.
It must answer: which service is in trouble, how bad is it, and what happened
during an incident?
They will then: decide which service to act on, and hand over a link to the
exact incident.

## Data

- Source: the `Demo warehouse` datasource, uid `lab-warehouse`
- Tables: `ops.request_metrics` and `ops.incidents`, for all five services
- Definitions: `shared/context.md`
- Period: the service table is always live. The charts follow the time picker,
  the last hour by default. Refreshed every 5 seconds
- Limit: 5% error rate, from
  `grafana/provisioning/alerting/service-alerts.yaml`

## Layout

Three levels, on one page. Each click narrows what is below it.

1. **Which service?** One row for each service: status in words, error rate over
   the last minute, requests per second, highest p95 latency in the last minute,
   current incident, incidents in the last 24 hours, and the age of its newest
   data.
   - Worst first: unhealthy, then no recent data, then healthy with a current
     incident. The rest stay in alphabetical order.
   - Select a service's name to show it below.
2. **How bad is it?** For the selected service: error rate over time with a line
   at 5% (the largest chart), requests per second, and p95 latency. Incidents
   are shaded on every chart.
3. **What happened?** The selected service's incidents from the last 24 hours.
   Select a start time to zoom every chart to that incident, with two minutes on
   each side.

A Service menu at the top does the same as selecting a name, and works with a
keyboard. A "Back to the last
hour" link undoes the zoom, and keeps the service.

## Design rules

Follow `shared/design-rules.md` for operational dashboards, plus:

- Every title names the selected service, so a screenshot makes sense alone.
- The service and the time range are in the URL, so a copied link opens the same
  view.

## Acceptance

Meet `shared/quality-bar.md`, plus:

- [ ] Every query runs as `lab_ro`
- [ ] All five services appear, even one with no data
- [ ] Selecting a service changes every chart, title and the incident table
- [ ] Selecting an incident zooms every chart to it, and the link back works
- [ ] A copied link opens the same service and time range
- [ ] With the keyboard only, the Service menu selects a service, and the time
      picker reaches an incident
- [ ] Within a minute of `./scripts/incident.sh payments`, payments is
      "Unhealthy" and in the first row
- [ ] It fits a normal browser window on a 1920 x 1080 screen without scrolling

## Decisions

Newest first. Record any change to the plan, and the reason.

| Date | Decision | Why |
| --- | --- | --- |
| December 30, 2026 | The Service menu is the keyboard route. The table links need a pointer | In Grafana 13.2, Enter does not open a link in a table cell |
| December 30, 2026 | Healthy services stay in alphabetical order | Sorted by error rate, rows would swap every few seconds and be hard to click |
| December 30, 2026 | The service table ignores the time picker, and its title says "right now" | While you study an old incident, you still need to see a new one |
| December 30, 2026 | All three levels are on one page | You can compare services without losing your place, and one file holds it all |
| December 30, 2026 | Status follows the error rate only | It should match the alert, as on the checkout dashboard |
