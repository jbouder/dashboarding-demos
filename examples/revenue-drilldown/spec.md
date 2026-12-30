# Revenue drill-down

Platform: Superset. Owner: Johnny Bouder. Status: draft.
Output: `dashboards/superset/revenue-drilldown/`
URL slug: `revenue-drilldown`

## Purpose

Reader: an analyst, or a regional lead, after the quarterly review.
It must answer: where did the Q3 2026 miss come from, down to the orders?
They will then: take the exact channel, customers and products to the person who
can act on it.

## Data

- Datasets: `monthly_kpis` for targets, and `line_facts` for everything else
- Metrics: the saved metrics on those datasets. Do not write new ones
- Definitions: `shared/context.md`
- Period: Q3 2026 against Q2 2026, unless a chart says otherwise

## Layout

At the top, one line gives the period, and the date the sales data ends. The
next says how to drill down, and how to go back.

1. **Which region?** Attainment by region in Q3, lowest first. Select a bar to
   filter every chart below.
2. **Which channel?** Revenue by channel, Q2 and Q3. Select a bar to filter the
   charts below.
3. **When did it change?** Revenue by month, January to October 2026.
4. **Which customers and products?** Revenue by customer segment and by product
   category, Q2 beside Q3.
5. **Which orders?** Right-click a bar, then "Drill to detail by" and "all", to
   list the order lines behind it.

Filters: region, on every chart. Channel, on every chart except attainment.
They do the same as selecting a bar, for people who use a keyboard.

## Design rules

Follow `shared/design-rules.md` for business dashboards, plus:

- Q3 is blue. Q2 is gray, because it is only there to compare with.

## Acceptance

Meet `shared/quality-bar.md`, plus:

- [ ] With no filters: EMEA is lowest, at 89.6%
- [ ] Select EMEA: partner falls from about $297K in Q2 to about $94K in Q3, and
      web and mobile grow
- [ ] Then select partner: revenue drops in July and recovers in October.
      Enterprise falls the most of any segment, from about $193K to about $64K.
      Camping falls the most of any category, from about $82K to about $18K
- [ ] Then right-click Camping in Q3: the order lines are all EMEA, partner,
      Camping and Q3, and add up to about $18K
- [ ] Clearing the filters returns every chart to the start
- [ ] Signed in as `emea`: only EMEA appears, in the order lines too
- [ ] After `make superset-delete` and `make superset-import`, it looks and
      works the same

## Decisions

Newest first. Record any change to the plan, and the reason.

| Date | Decision | Why |
| --- | --- | --- |
| December 30, 2026 | Upright bars for attainment by region | In Superset 6.1, selecting a sideways bar filters by its value and not its name, so every chart below goes empty |
| December 30, 2026 | The month chart stops at October 2026 | November is only complete to the 21st, and would look like a drop |
| December 30, 2026 | Selecting a channel does not change attainment | Targets are set by region, so there is no target for a channel |
| December 30, 2026 | A new dataset, `line_facts`, with one row per order line | The other two have no product, and no rows to drill into |
| December 30, 2026 | Selecting a segment, category or month bar changes no chart | A segment bar would select the quarter, not the segment, and hide the comparison. Superset still shows a tag for it |
