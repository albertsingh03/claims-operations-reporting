# Claims Operations Reporting

A small reporting pack for a generic claims-processing operation: a star-schema model, KPI definitions written as tested SQL views, data-quality checks and a one-page dashboard. All data is invented. It does not represent any real insurer, fund or customer.

## The business problem

Operations managers ask simple questions: how many claims came in, how many are closed within target, how much is reworked, and where is the backlog? The risk is that two reports answer the same question differently because the definitions are buried in spreadsheets. This project writes each KPI down once, in SQL, and checks it against the source rows.

## Approach

- **Model.** `fact_claim` (one row per claim) with `dim_date`, `dim_service` (including its SLA days) and `dim_channel`. See `sql/schema.sql`.
- **KPIs as views** (`sql/views.sql`): volume, closed-within-SLA, rework rate, backlog, value. Each has a one-line definition.
- **Definition choices that matter.** SLA is measured on closed claims only; open claims are shown separately as backlog rather than silently counted as pass or fail. The by-service SLA figure is computed from claim rows, not by averaging monthly percentages.
- **Data quality** (`sql/quality_checks.sql`): duplicate IDs, non-positive amounts, close before receipt, days-to-close that disagree with the dates, closed claims with no duration, orphan keys. A test proves a deliberately bad row is caught.
- **Dashboard.** `output/dashboard.html`, plain HTML and CSS, readable on a phone.

## Run it

Python 3.9+, standard library only (SQLite is built in).

```
python3 src/dashboard.py                      # builds output/claims.db and output/dashboard.html
python3 -B -m unittest discover -s tests -q   # 8 tests
```

## Tests

KPI totals tie back to the fact table (volume, value, closed plus open equals total), percentages stay in range, the service SLA matches a hand count, and the data build is deterministic.

## Limits

- Six months of generated claims; patterns in the charts come from the generator's settings and say nothing about real operations.
- SLA days are calendar days, not business days.
- No claim values are adjudicated; there is no fraud, eligibility or benefit logic.
- Static report: no refresh schedule or access control.
