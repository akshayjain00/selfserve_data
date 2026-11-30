# BOARD — HCV intracity ops report: current state & handoff
# Mutable, single-writer (orchestrator). Decisions are referenced by ID; see DECISIONS.md.
Updated: 2026-11-30 (orchestrator) — visual pass in progress (D-030)

**Goal:** a daily, self-contained HTML ops report for Porter HCV intracity (Tier 1, 9ft and
above): yesterday, week to date, month to date. Re-run instructions: [../SKILL.md](../SKILL.md).

## Mode
SEQUENTIAL — one deep build whose steps need each other's live output (D-001).

## Roster
- orchestrator (me) — build, synthesis, sole writer of DECISIONS / BOARD
- blind-checker (done) — review of the built HTML against the hcv-data definitions, given only
  the spec, the SQL and the raw exports → no HIGH; findings and dispositions in D-013 to D-018

## Done-when status (original brief)
All four delivered on 2026-11-27 (D-013). Since then the scope has grown at the owner's request:

| Phase | Status |
|---|---|
| CBDF by attribution, cancel-reason section (D-020, D-021) | DELIVERED 2026-11-28 |
| Effective fulfilment %, liquidity / weather / pricing context (D-024, D-025) | DELIVERED 2026-11-30 |
| Blind check of the page with those additions | DELIVERED 2026-11-30 — 1 HIGH fixed (D-028), MEDIUMs dispositioned (D-029) |
| Full driver decomposition, Tier 1 total and Tier 2 total | PLANNED — docs/ROADMAP.md, Phase 4 |

Latest report: `docs/2026-11-30-hcv-intracity-ops-report.html` (data to 2026-11-29, 9 queries,
29 tests pass, status `reviewed`; fixes made after the check were not blind-checked again).

## Pending / next
0. Visual and readability pass (D-030 to D-032): DELIVERED 2026-11-30, status reviewed. Two blind checks; the second found no HIGH. Pass criteria: every pre-existing table cell's text identical before/after (SVG stripped); each chart mark's value equals the cube cell; blank renders as a gap; no `<script>`; prints with panes expanded; blind check before circulation.
1. Phase 4 needs five owner choices before any build: listed in docs/ROADMAP.md.

## Shared context (facts the work depends on)
- Branch `hcv-ops-report` of `~/dev/selfserve` (remote `akshayjain00/selfserve_data`), cut from
  `origin/main` at fa39797. Not merged, no PR (owner approval needed for either).
- Scope and definitions: D-002 … D-008. Export grain: D-009.
- Snowflake MCP truncates results at ~468 KB; order facts are chunked by 20 days (SKILL.md).
- Results reach disk via `capture_exports.py` (D-012).
- Dashboard 6406 card SQL is readable from `PROD_ELDORIA.CORE.FACT_MB_CARDS.dataset_query`
  (`stages[0].native`); no Metabase connector is needed.

## Learnings / caveats
- Revenue is 0.68% below card 55587 for the reconciled week (report ₹17.86 Cr vs card ₹17.99 Cr).
  hcv-data states the two revenue calculations agree within ~0.3%; this week's gap is wider than
  that. Definition kept as hcv-data's (D-006); the gap is reported, not explained.
- In Tier 1 intracity data, month to date 2026-11-01..26, 98% of demand classifies as
  "SPOT on Tray" and no order classifies as "Express". The classification is hcv-data's CASE,
  unchanged; the cut is therefore dominated by one member.
- Schedule orders show a Stockout share near half of their demand, because schedule-only rows
  have no matchmaking batch. This follows from the definitions as given; not adjusted.

## Defaulted decisions (made without asking; how to undo)
- Stdlib only, no pandas (D-010) — undo: none needed; add pandas later if wanted.
- Report committed to the repo under `docs/`; `sql/`, `inbox/`, `data/` git-ignored — undo: edit
  `.gitignore`.
- Cut tables open on "Week to date" — undo: change `chk` in `build_report.cut_section`.
- Percentile sample floor of 30 accepted orders (D-008) — undo: `P_MIN_N` in `metrics.py`.
- DAP carries the intracity vehicle filter (D-007) — undo: drop `INTRACITY_SQL` from `sql_daily_dap`.

- Visual pass (D-030): outcome bars show four parts (Completed / CADF / CBDF / still open); the CADF and CBDF attribution sub-splits stay in the tables only — undo: extend `charts.OUTCOMES`.
- Small multiples show 11 top-level metrics, not the sub-splits — undo: `charts.SPARK_KEYS`.
- Context section left without charts (descriptive-only rule) — undo: call `charts.outcome_bars`/`small_multiples` there.
- Last month in the month chart is lined up by date (the report's own LMTD rule), stated in the caption.
- No dark mode added: the page had none.

## Open for the owner
- Phase 4 choices (frames, Tier 2 scope, dip-day rule, numpy, price term): docs/ROADMAP.md.
- Meaning of a negative `FO_FLAT_SURGE`: needs the table owner.
- Yesterday's "still open" guard (D-029 M4): allocated-but-not-closed orders run at a median of 14/day on old days, so yesterday's "up to +0.4pp" overstates the likely recovery. Net out the typical level, or keep the upper bound (D-032)?
- Add a daily table for the whole month under the month chart (days before the last 14 are tooltip-only on touch screens; checker F4)?
- An ex-dip month comparison (checker M1) would be a new window; not built without approval.
- Revenue gap vs card 55587 (0.68%): accept as-is, or investigate the two fare sources?
- Whether to merge the branch / open a PR, and whether and with whom to share the report.
