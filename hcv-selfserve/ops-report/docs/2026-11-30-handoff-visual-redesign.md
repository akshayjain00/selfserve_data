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
