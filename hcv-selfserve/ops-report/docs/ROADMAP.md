```text
What this is:      The plan for taking the HCV intracity ops report to the same end state as the marketplace ops report, tailored to HCV.
Who it's for:      The report owner, and whoever builds the next phase; assumes you have read ../SKILL.md.
What to do with it: Pick the next phase and confirm the open choices listed under it before any build starts.
Status:            draft
```

# HCV ops report — roadmap

Reference end state: `~/dev/ops_report_dailydigest` (the marketplace ops report). Owner
instruction, 2026-11-30: reach the same end state, tailored to HCV; build the descriptive
context first, then the full decomposition for the Tier 1 total and the Tier 2 total, with
Effective Fulfilment % as the outcome and Fulfilment % as the fallback, or both views.

Every item is marked DELIVERED, PLANNED or PROPOSED. PLANNED means the owner asked for it.
PROPOSED means it exists in the reference and has not been asked for by name.

## Phase 1 — core report · DELIVERED

Demand, Allocated %, Fulfilment %, CADF and CBDF with their splits, Revenue, AOV, DAP,
allocation time P50/P90; cuts by vehicle, order type and city; yesterday, week to date and
month to date with like-for-like comparisons; 14-day strip; install-time validation;
reconciliation against dashboard 6406.

## Phase 2 — attribution · DELIVERED

CBDF by attribution (customer / porter / none); cancel-reason section; the cross-export check
that reasons add up to the order facts.

## Phase 3 — context: liquidity, weather, pricing · DELIVERED (descriptive only)

Effective Fulfilment % beside Fulfilment %; demand per DAP; rain (mm and share of the day
raining); flat surge, flat reduction, AOV excluding both, share of orders with a surge
multiplier. Shown in the scorecard, by city, and by day. No causal claim is made.

Known limits carried into Phase 4:
- The rupee value of multiplier surge is not on `HCV_OVERALL_DEMAND_MART`; only the share of
  orders with a multiplier above 1 is available there.
- `FO_FLAT_SURGE` is signed. Negative values are reported as "flat reduction"; their business
  meaning is unconfirmed.
- Effective Fulfilment % is not an hcv-data metric. It is the reference's EFF:
  completed ÷ (demand − customer-attributed cancels).

## Phase 4 — full decomposition, Tier 1 total and Tier 2 total · PLANNED

Goal: split a change in the outcome (month to date vs last month, and one longer frame) into
contributions from liquidity, price, surge, weather, calendar mix, and an unexplained remainder,
so that the contributions add up to the actual change exactly.

Method to port from `eff_drivers.py` (reference), in outline:
1. Daily panel per scope (Tier 1 total, Tier 2 total).
2. Stage 1: surge regressed on rain, tightness (ln demand per DAP) and day of week.
3. Stage 2: the outcome regressed on tightness, ln base AOV, residual surge, rain and day of
   week, weighted by each day's outcome denominator.
4. Contribution = coefficient × (weighted mean of the driver in the current window − in the
   base window), plus calendar-mix, unmodelled-days and unexplained terms.
5. Assert that contributions sum to the scorecard's delta for the same scope and frame.

Outcome is already pluggable: `metrics.OUTCOMES` and `DEFAULT_OUTCOME` (`eff_pct`, fallback
`ff_pct`). The decomposition must take the outcome key as a parameter and can render both.

What it needs that does not exist yet:

| Need | Why | Size |
|---|---|---|
| About six months of daily history | The reference fits on two quarters; 60 days cannot separate rain from calendar | a history query per quarter, cached |
| Tier 2 in every export | The report is Tier 1 only today | add `TIER` to the grain, or a second run |
| Rain for Tier 2 | Weather table covers 45 Tier 2 cities to the same date | same query, wider filter |
| numpy | Weighted least squares | allowed dependency, not installed on this machine |
| A rule for anomalous days | 7–13 Nov would dominate any fit | exclude, dummy, or report as "unmodelled days" |

Choices to confirm with the owner before building:
1. Frames: month to date vs last month only, or also a quarter frame (the reference has four).
2. Tier 2 scope: Tier 2 total as one series, or its largest cities too.
3. How to treat the 7–13 Nov dip days.
4. Whether to install numpy, or write the regression in the standard library.
5. Price term: AOV excluding flat adjustments (available now) or a base fare net of multiplier
   surge (needs another source, for example `trucks_daily_demand_summary`).

## Later, from the reference · PROPOSED

Not asked for by name; listed so the gap to the reference end state is visible.

| Reference feature | HCV version | Note |
|---|---|---|
| Quarter-to-date and last-quarter-exit-rate windows | same windows | was out of v1 scope |
| Long-run month and quarter trend with a cache | same | needs the history from Phase 4 |
| Unique demand and Unique FF | from the dbt mart `TRUCKS_UNIQUE_DEMAND_SUMMARY` | check HCV coverage first |
| Ping velocity and login hours | `BO_PING_VELOCITY` | check HCV coverage first |
| Partner earnings per trip, take rate, incentives | `CA_ORDER_LEVEL_DATA` | check HCV coverage first |
| Price-shown conversion | `CONVERSION_DATA` | reference found it unreliable in places |
| Monthly active partners and activations | order-based MAP | — |
| AOP vs plan, festive targets | needs an HCV plan sheet | owner to point at the sheet |
| Competition pricing | no HCV competition book known | owner to confirm |
| Board paper and CEO note | prose from the same cube | after the tables are stable |

Explicitly not planned: any LFC category.
