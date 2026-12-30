# Quarterly revenue review

Platform: Superset. Owner: Johnny Bouder. Status: draft.
Output: `dashboards/superset/quarterly-revenue-review/`
URL slug: `quarterly-revenue-review`

## Purpose

Reader: an executive with two minutes before a meeting.
It must answer: did we hit target in Q3 2026, where did we miss, and why?
They will then: decide which region and channel to discuss.

## Data

- Datasets: `monthly_kpis` and `daily_revenue` only
- Metrics: the saved metrics on those datasets. Do not write new ones
- Definitions: `shared/context.md`
- Period: Q3 2026, 2026-07-01 to 2026-10-01, unless a chart says otherwise

## Layout

1. **Did we hit target?** Revenue, target and attainment.
2. **Where did we miss?** Attainment by region, lowest first.
3. **Why?** Revenue by channel, for the four quarters to Q3 2026.
4. **Detail.** Revenue against target by month, for the last 12 full months.

Filters: region, on every chart. Channel, on the channel chart only.

## Design rules

Follow `shared/design-rules.md` for business dashboards.

## Acceptance

Meet `shared/quality-bar.md`, plus:

- [ ] With no filters: revenue $5.64M, attainment 98.6%, and EMEA lowest at
      89.6%
- [ ] With EMEA selected: partner revenue falls from about $297K in Q2 to
      about $94K in Q3
- [ ] Signed in as `emea`: only EMEA appears, and the layout still makes sense
- [ ] After `make superset-delete` and `make superset-import`, it looks and
      works the same

## Decisions

Newest first. Record any change to the plan, and the reason.

| Date | Decision | Why |
| --- | --- | --- |
| 2026-12-29 | Fixed dates for Q3 2026, not "last quarter" | The known answers stay true whenever the demo runs |
| 2026-12-29 | The channel filter covers the channel chart only | Targets are set by region, so there is no target for a channel |
