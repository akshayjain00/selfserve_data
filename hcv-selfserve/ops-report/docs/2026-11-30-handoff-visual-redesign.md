```text
What this is:      Handoff for the next session: improve how the HCV intracity ops report presents its numbers.
Who it's for:      A fresh agent with no memory of the build; assumes nothing beyond this file and the paths it names.
What to do with it: Read "Next task", then the three files under "Read first", then lock the question with the owner before changing anything.
Status:            draft
```

# Handoff — HCV intracity ops report, visual and readability pass

Written 2026-11-30. Saved here, not in the OS temp folder, because the owner's global rules
(R6) keep anything needed next session in the working folder's `docs/`.

## Next task (the owner's words, lightly tidied)

Run `/data:create-viz`, or cherry-pick what is relevant from the three design skills below, to
improve the readability and absorption of the numbers using principles of data visualisation,
and so improve the quality of insight a reader takes from the report.

Sources the owner named:

| Source | Where | Installed locally as |
|---|---|---|
| Taste skill | https://www.tasteskill.dev/ · http://github.com/Leonxlnx/taste-skill/tree/main/skills/taste-skill | skill `design-taste-frontend` |
| Impeccable | — | skill `impeccable` |
| Hallmark | https://github.com/nutlope/hallmark | skill `hallmark` |
| Data-visualisation notes | `~/Downloads/data visualisation (1).md` (2,854 lines; themes: audience and message, choosing table vs graph vs number, decluttering, directing attention, …) | — |

That file is large. Read it by theme with `offset`/`limit`, or have a subagent return the rules
that apply to a tabular daily report; do not load it whole.

## Read first

1. `../SKILL.md` — how the pipeline runs, and the "Rules (do not regress)" table.
2. `../coordination/BOARD.md` — current state, open owner decisions, defaulted choices.
3. `2026-11-30-hcv-intracity-ops-report.html` — the page to improve. Open it in a browser.

Decision history with reasons: `../coordination/DECISIONS.md` (D-001 to D-029). Planned phases:
`ROADMAP.md`. Do not restate these; cite the IDs.

## State of the work

- Repo `~/dev/selfserve`, branch `hcv-ops-report`, last commit `ac01477`, pushed, clean. No PR,
  not merged. Pushing this branch is pre-authorised; `main`, PRs and sharing are not.
- The report is one self-contained HTML file with **no JavaScript**; tabs are CSS radios. It
  contains tables only — no chart of any kind yet. All presentation lives in
  `build_report.py` (the `CSS` string and the section functions).
- Every figure is rendered by code from `data/` through `metrics.Cube`. Two blind checks have
  each recomputed every cell from the raw exports (D-013, D-028).
- `data/`, `sql/` and `inbox/` are git-ignored. `data/` currently holds the 2026-11-30 run
  (data to 2026-11-29), so `python3 build_report.py` rebuilds the page with no query. A new
  day's data needs the 9-query run in `SKILL.md`.

## Constraints that bind a visual pass

- **No figure may be typed by hand.** A chart must be drawn by code from the same cube the
  tables use, so a chart can never disagree with the cell beside it.
- **Must work with JavaScript disabled** and print with every pane expanded (reference
  pipeline rule, kept here). That points to inline SVG generated in Python, not a JS chart
  library. Loading a library would also be a new dependency: ask first.
- **Colour already carries meaning.** Green/red = better/worse for the business, by metric
  direction (`META[key][4]`). Context metrics, AOV and DAP are deliberately uncoloured, and
  the context section must imply no causation (D-025, D-029). A new palette must not blur this.
- **Blank is not zero.** Blank cells mean "nothing to measure"; a chart must show a gap, not 0.
- **Guards to keep visible:** unusual-demand-day notes, the unsettled-day margin, the
  thin-row rule (< 100 orders shows no change), percentile coverage blanking (D-028, D-029).
- The owner's house rule for any restyle (reference `SKILL.md`, "Presentation"): change only
  presentation, then prove the numbers did not move. Practical check here: extract every
  table cell's text before and after and diff; it must be identical unless a change is intended.
- Stdlib only today (no numpy/pandas, no Pillow). Chrome headless is available for
  screenshots: see the command pattern in the session's build steps
  (`--headless=new --screenshot=… file://…`); `sips` can crop.

## Observations to start from (mine, not the owner's)

- The page opens with a five-bullet caveat box before any number. The month's main story
  (a demand dip on 7–13 Nov) is told in prose there and nowhere visually.
- The 14-day strip and the per-day context strip are natural sparkline or small-multiple
  candidates; today they are 14 × 20 grids of digits.
- Cut tables are 20+ columns wide and scroll horizontally; the sub-splits (CADF and CBDF by
  attribution, Stockout/Missed) are part-to-whole data shown as separate percentage columns.
- The cancel-reason table is a ranked list with a share column: a bar-in-cell fits it.
- Order type is dominated by one member (SPOT on Tray ≈ 98% of demand).

## Open with the owner before building (Question Lock applies)

The request allows several readings. Confirm which, with a recommended default:
1. In-place upgrade of the existing page (recommended: keeps one artifact and all guards), or
   a separate visual summary page beside it, or a new dashboard via `/data:create-viz`.
2. Audience: HCV leads reading daily on a phone, or leadership reading occasionally.
3. Whether the caveat box may be shortened or moved once the dip is shown in a chart.

Still open from earlier phases and unrelated to this task: BOARD.md, "Open for the owner".

## Everything still pending (complete list, as of 2026-11-30)

This is the full carry-over, not only what touches the visual pass. Each item is marked
PLANNED (the owner asked for it), PROPOSED (not asked for by name), OPEN (needs an owner
answer) or UNVERIFIED (a known doubt nobody has resolved). Details live where the last column
points; do not rebuild them from this table.

### A. Owner decisions waiting

| # | Item | Status | Detail |
|---|---|---|---|
| A1 | Visual pass: in-place upgrade vs separate page vs new dashboard; audience; fate of the caveat box | OPEN | this file, "Open with the owner" |
| A2 | Phase 4 choices: frames (month only or quarter too), Tier 2 scope, rule for the 7–13 Nov dip days, numpy or stdlib, price term | OPEN | `ROADMAP.md`, Phase 4 |
| A3 | Revenue is 0.68% below dashboard card 55587 for 16–22 Nov; hcv-data says about 0.3%. Accept or investigate | OPEN | `2026-11-27-reconciliation-dashboard-6406.md`, D-006 |
| A4 | Business meaning of a negative `FO_FLAT_SURGE` (shown as "flat reduction") — needs the table owner | OPEN | D-026 |
| A5 | Merge the branch, open a PR, share the report with anyone | OPEN | BOARD.md; none is pre-authorised |
| A6 | A month-to-date comparison with the dip days excluded — a new window, so not built | OPEN | D-014 |

### B. Planned build work

| # | Item | Status | Detail |
|---|---|---|---|
| B1 | Full driver decomposition for the Tier 1 total and the Tier 2 total | PLANNED | `ROADMAP.md`, Phase 4; method is the reference's `eff_drivers.py` |
| B2 | Outcome = Effective fulfilment %, with Fulfilment % as the disclosed fallback, or both views | PLANNED | already switchable: `metrics.OUTCOMES`, `DEFAULT_OUTCOME` (D-024) |
| B3 | Tier 2 in every export (the pipeline is Tier 1 only) | PLANNED, prerequisite of B1 | `hcvlib.TIER`; weather already covers 45 Tier 2 cities |
| B4 | About six months of daily history, cached | PLANNED, prerequisite of B1 | only 60 days are loaded per run today |
| B5 | Rupee value of multiplier surge, from a source other than the order mart | PLANNED, prerequisite of B1's price term | candidate: `trucks_daily_demand_summary` (hcv-data, Revenue & Cost tab) |
| B6 | Reach the reference pipeline's end state, tailored to HCV: QTD and exit-rate windows, long-run trend, unique demand, ping velocity and login hours, partner earnings, conversion, MAP and activations, AOP vs plan, competition pricing, board paper | PROPOSED | `ROADMAP.md`, "Later, from the reference"; several need an HCV coverage check first, and AOP / competition need the owner to name a sheet |

### C. Verification debt

| # | Item | Status | Detail |
|---|---|---|---|
| C1 | Fixes made after each blind check were verified by tests and a re-run, never by another blind pass | UNVERIFIED | D-013, D-028, D-029 |
| C2 | Only Demand, Allocated, Completed, CADF, CBDF, Fulfilment % and Revenue are reconciled to dashboard cards, for one week, on the 27 Nov build. Not reconciled: allocation time (card 55527), DAP (55573), CBDF by attribution and Stockout/Missed (60002, 55612), cancel reasons | UNVERIFIED | `reconcile.py`; method in `../SKILL.md` |
| C3 | Whether surge fields for the newest day load late (29 Nov multiplier share 0.15% vs 1.15% the previous Sunday) | UNVERIFIED | D-029 |
| C4 | Whether `fact_weather_x_demand_data` is exactly one row per cluster × 15 minutes; a fan-out would inflate rain | UNVERIFIED | second checker, "could not check" |
| C5 | Schedule orders show an allocation-time P50 of 2–4 seconds, which suggests `order_time` is not the booking time for that type | UNVERIFIED | first checker, M4 |
| C6 | 228 unallocated orders over 60 days are neither completed nor CBDF and appear in no row of the report | UNVERIFIED | second checker, L4 |
| C7 | No SQL filter enforces "9ft and above" or HCV on orders; it holds because the mart contains only 9ft–22ft | UNVERIFIED | second checker, L4 |
| C8 | DAP counts a driver once per city per day and assigns the string-maximum vehicle mapping (card 55573's own logic) | accepted, undisclosed | first checker, L2 |
| C9 | Yesterday's allocation-time baseline is a mean of four daily percentiles, not a pooled percentile | accepted, disclosed | D-029 |

### D. Operating gaps (nobody has asked for these to be fixed)

- A run is manual: nine SQL texts pasted into the Snowflake connector one at a time, then
  `capture_exports.py`. Nothing is scheduled.
- `capture_exports.py` depends on two Claude Code storage locations (D-012). In another
  harness, exports must be saved to `inbox/` by hand.
- All exports of a run must be pulled close together; the installer's cross-check enforces
  it for orders vs cancel reasons only, and warns for allocation time (D-027, D-028).
- The Snowflake connector truncates at about 468 KB. Order chunks are now about 265 KB each
  after columns were added; if more columns go in, lower `ORDERS_CHUNK_DAYS`.
- The liquidity table's Yesterday tab drops the DAP and rain columns when they are blank,
  instead of showing them empty with a caption (second checker, L3).

## Suggested skills

- `data:create-viz` — named by the owner as the first option.
- `dataviz` — chart-form heuristics, colour method and validator; read before any chart code.
- `impeccable`, `design-taste-frontend`, `hallmark` — the three design sources the owner
  listed; cherry-pick, do not adopt wholesale. Note `hallmark` says not to be used on an
  existing design unless the user names it — the owner did name it.
- `coordinated-work` — the build is governed by it; resume the existing `coordination/`
  folder, do not start a new one.
- `anthropic-skills:hcv-data` — only if a metric definition comes into question.
- Before circulating anything: a blind checker subagent (standing authorisation in the
  owner's global rules), given the page and the raw exports, never the author's reasoning.
