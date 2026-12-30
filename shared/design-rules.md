# Design rules

Rules for every dashboard here. A spec can add to them. If a spec needs to
break one, it says why under Decisions.

## Every dashboard

- Put the answer first. Then what explains it, then detail.
- Every chart answers a question in the spec. If it doesn't, remove it.
- Titles say what is measured, in plain words, with units.
- Never use color alone to carry meaning. Add a word, icon or label.
- Show how fresh the data is, and the period it covers.
- Say so clearly when there is no data. Never show a missing value as zero.
- Money: `$5.64M` for headlines, `$1,560,053` in tables. Percentages to one
  decimal place.

## Operational dashboards

For someone acting under pressure.

- One 1080p screen, with no scrolling.
- Order: status, cause, next action.
- Neutral colors while healthy, so a problem stands out.
- Give the most important panel the most space.
- Draw alert limits on the charts they apply to.

## Business dashboards

For someone making a decision in a meeting.

- Order: answer, explanation, detail.
- A heading for each section, with one sentence on what to look for.
- Text must stay true when filters change. Describe what to look for, not
  what the numbers currently say.
- Blue (`#2563eb`) for actuals and orange (`#d9730d`) for target. For
  channels: blue web, teal (`#0f9d8a`) mobile, purple (`#8b5cf6`) partner.
- At most six charts.
