# HCV KB build — board

**Living document.** Overwrite freely; the durable record is [DECISIONS.md](./DECISIONS.md).
Last updated 2026-09-07. Spec: [DESIGN.md](./DESIGN.md) (v2).

**Goal:** `hcv-selfserve/kb/` — a base-context knowledge base for HCV that a cold reader can load
and trust.

---

## Coordination mode

**This folder is the coordination record** — `DECISIONS.md` (append-only, orchestrator-only) +
`BOARD.md` (living state) + `DESIGN.md` (the spec). It is named `kb-build/` rather than
`coordination/` to mirror PTL, whose trail lived in `coordination/kb-build/`. No separate
`coordination/` folder exists in this repo; do not create one.

**Mode: SEQUENTIAL** (recorded 2026-08-14, per the four-question test)

| Question | Answer |
|---|---|
| Decomposable into sub-tasks not needing each other's live output? | **Partly.** Steps 2 → 3 → 4 → 5 → 6 are strictly ordered — `CONTRIBUTING.md` sets the schema every later file conforms to, and `CONTEXT.md` summarises all of them |
| Breadth or depth? | **Depth** for steps 2 and 6. **Breadth** only inside step 3's per-metric comparison |
| Can parallel workers avoid writing the same section? | Only in step 3 — every other step writes one file end-to-end |
| Worth the token cost + a synthesis step? | Not for steps 2, 4, 6. **Arguably yes for step 3's ~12 independent store-vs-pack-vs-card comparisons** |

**Decision:** SEQUENTIAL throughout, with one reviewed exception — **step 3's evidence-gathering is
a candidate for parallel fan-out and will be put to the owner before spawning**, since house rules
require explicit approval for parallel fan-out on production work. Blind checkers used as gates
(steps 0 and 7) are standing-authorised and are not fan-out.

**Roles:** orchestrator (this session) is the sole writer of `DECISIONS.md` and `BOARD.md`. Workers
return findings; they never write the shared record.

---

## Roster — workers in flight

**Status as of 2026-09-07.** ⚠️ **This section was 24 days stale** — it described a step-7 gate as
"now running" that had in fact died on a session limit (`D-024`) and never restarted.

**Current roster: the `D-029` harvest — four workers, ALL REPORTED, findings folded in.** Owner ruled
**parallel harvest, sequential gate**, so the three blind checkers below run **one at a time**.

| worker | source | returned |
|---|---|---|
| ~~H1~~ | `dashboard_6248_metric_inventory.md` | ✅ 19 additive metrics + 21 facts · 74 dup · 11 conflicts · 130 cards |
| ~~H2~~ | `dashboard_3823_metric_inventory.md` | ✅ 6 additive + tables/defects · 39 dup · 10 conflicts · 47 cards |
| ~~H3~~ | `colleague_kb_extract_hcv.md` | ✅ 20 additive · 23 dup · 10 conflicts — **and the finding that it is the pack's own pre-history** |
| ~~H4~~ | `90-colleague-session-extract.md` | ✅ 30 additive · 11 dup · 6 conflicts · 9 gap movements — **different workstream**, scoped by `D-030` |

Earlier roster, spawned for step 3 under `D-016`; findings in `D-017`–`D-023`.

| Worker | Metrics (`D-015` numbering) | Open question it carries |
|---|---|---|
| ~~W1~~ — OMS revenue trio | 1 Completed Orders (OMS) · 2 Revenue · 3 AOV | ✅ **REPORTED** — units resolved as rupees. See `D-018`, `D-019` |
| ~~W2~~ — demand & allocation | 4 Total Placed · 5 Allocation % · 6 Completed Orders (mart) | ✅ **REPORTED** — silent denominator defect found. See `D-020`, `D-021` |
| ~~W3~~ — fulfilment ratios | 7 Fulfilment % (L0) · 8 E-FF % · 10 Unique FF % | ✅ **REPORTED** — denominator map delivered, all five cards, verbatim SQL. See `D-017` |
| ~~W4~~ — dedup, ATA, MAP | 9 Unique Demand · 11 Time to Accept · 12 MAP | ✅ **REPORTED** — MAP migration is definition-only. See `D-022`, `D-023` |

**If resuming cold and these have not reported:** re-spawn from the prompts implied by the table
above; nothing they produce is written to disk, so no partial state needs cleaning up. Their output
is evidence only — every judgement call still belongs to the orchestrator.

**Why each carries a question:** pure transcription would have returned what the Notion inventories
already say, and those inventories are known to under-report (see Conflicts, below). Each question
is one the KB cannot ship honestly without.

---

## Status

Steps map 1:1 onto DESIGN.md §14.

| # | Step | State |
|---|---|---|
| 0 | Design agreed, branch cut, query pack committed | **done** — `5a06a81`, `20f6416` |
| 1 | `CONTRIBUTING.md` — schema contract (§6.3) | **done** |
| 2 | `data-model.md` (§6.5) + `business.md` (§6.4) | **done** |
| 3a | `metrics.md` §1 — 12 full blocks + §1d + reconciliation | **done** |
| 3b | `metrics.md` §2 — deduped index, **98 rows**, counts fixed | **done** |
| 4 | `dashboards.md` — registers first, then cards (§6.8) | **done** |
| 5 | `GAPS.md` — 45 explicit rows across classes A–H + 98 class-G | **done** |
| 6 | `CONTEXT.md` — entry point, 145/150 lines, written last (§6.2) | **done** |
| 7 | Verification gate (§15) | ⚠️ **PARTIAL** — mechanical re-run **PASS** 2026-09-07; **Checker A completed** (42 findings, `b210da4`); **B and C never ran** (`D-024`) — superseded 2026-11-30: B and C ran, gate **FAILED** (`GATE-2026-11-30.md`). 2026-12-10: owner default applied (C1, C2) and mechanical fixes folded in (`D-031`). **Re-gated 2026-12-10: PASS-WITH-FIXES** — C1-C5 resolved, no new HIGH; N1-N6, `G-111`, C7, B10, B11 and an email scrub folded in (`D-032`). C6, C9-C13 open, non-blocking |
| 8 | `WALKTHROUGH.md` + published artifact (§6.9) | **Unblocked 2026-12-10** — step 7 PASS-WITH-FIXES (`D-032`); not started. No longer blocked on Metabase (`D-030` ruling 3) |

## Sources

| Source | Access | Notes |
|---|---|---|
| `hcv_metrics_queries.md` | ✅ committed `20f6416` | Top of the ladder; anatomy verified in DESIGN §10 |
| Notion `HSC : HCV Dashboard` | ✅ read | 54 metrics, 16 contested, 10 callouts, snapshot 2026-07-18 |
| Notion `HSC : HCV Deep Dive` | ✅ read | 34 metrics, 9 contested, 8 callouts, snapshot 2026-07-18 |
| Sheet `HCV_Metrics_DD` | ✅ read | ~90 rows; exact count confirmed at step 3 |
| Metabase (domestic) | ✅ live, pre-authenticated | `get_card` verified on 32713; returns `updated_at`, `database_id`, parameter defaults, native SQL |
| Governed store `metric.porter.*` | ✅ live via Data Catalog | `list_metrics` / `get_metric` verified. `D-004` is executable |

**Store metrics confirmed to exist** (read 2026-08-14, not reported second-hand):
`map` · `accept_rate` · `accepted_notifications` · `notification_acceptance_rate` ·
`avg_time_to_accept_seconds` · `total_accept_seconds` · `total_accepted_pings` · `cadf` ·
`cadf_customer` · `cadf_partner` · `cadf_customer_attr_pct` · `cadf_partner_attr_pct` ·
`login_hrs_per_active` · `orders_per_active` · `payout_per_active` · `spot_acquisition` ·
`cge_rc_m1_retained_customers`

### Conflicts verified first-hand — two are NOT in either Notion inventory

| # | Conflict | Status |
|---|---|---|
| 1 | **MAP** — `metric.porter.map` = "distinct partners who **completed at least 1 order**" (order-based); pack §5 = `SUM(business_login_hours) > 0.5`/day (login-based) | Reported by `4146`, now **verified from both sides** |
| 2 | **Allocation key** — `metric.porter.cadf` detects allocation via `driver_id IS NOT NULL`; the pack states explicitly *"Allocation uses `fo_driver_id` (fact-orders driver), **not** `driver_id`"* | ⚠️ **NEW — in neither inventory** |
| 3 | **Time-to-accept** — store `avg_time_to_accept_seconds` is a **mean**, measured **notification-sent → acceptance**; pack §4 is **P50/P75/P90**, measured **order_time → `fo_trip_accepted_time`**. Different aggregation *and* different start point | ⚠️ **NEW — in neither inventory** |
| 4 | **Card 32713 defaults silently scope to Delhi + 14ft + a 2-week 2025 window** (`geo_region_id=2`, `vehicle_category=14ft`, `Start_date=2025-04-28`, `End_date=2025-05-11`). `4146` flagged card 33106 for *hardcoding* Delhi but not this | ⚠️ **NEW — in neither inventory** |
| 5 | `32713`'s `vehicle_category` picklist offers **`8ft`**, outside the pack's `9ft–19ft` HCV scope; `Tier` values are `Tier1`/`Tier2` (no space) — confirms hard rule 9 first-hand | ⚠️ **NEW** |

> ⚠️ **Consequence for the build:** the inventories under-report. `GAPS.md` cannot be assembled by
> transcribing their contested-definition lists — each metric the KB covers needs its own
> store-vs-pack-vs-card comparison. Costed into step 3, not step 5.

## Open — needs a person, not more analysis

DESIGN.md §13; these become `GAPS.md` rows at step 5 and `WALKTHROUGH.md` §9 at step 8.

- ~~No north star~~ — **SETTLED `D-011`: Fulfilment % is L0** (`OWNER:2026-08-14`)
- **Fulfilment denominator** — total vs unique vs business-hours demand. `D-011` designates the
  metric, not its formula; this stays open and is now the highest-priority gap, since it is the
  denominator of the north star
- Canonical revenue — four formulas on `1882`, plus the pack's, plus the store's
- Canonical AOV — three on `1882`, one on `4146`, plus `metric.porter.average_order_value`
- MAP/DAP — login-based (pack, dashboards) vs order-based (store)
- Allocation % — three formulas on `4146`, plus the pack's `fo_driver_id IS NOT NULL`
- **Allocation key** — store `cadf` uses `driver_id`; pack uses `fo_driver_id` (new, 2026-08-14)
- **Time-to-accept** — store mean/notification-clocked vs pack percentiles/order-clocked (new)
- CADF attribution base — total demand vs CADF
- Argus posture — is HCV self-serve targeting the store, or working around it?
- **Gate MEDs left open on 2026-12-10 (`D-032`), each with a recommended default:**
  - **C6** — `M-007` migration (a) attributes the `driver_id` spread to SO-only rows, but the spread
    (0.75 pp) dwarfs the SO-only share (0.22%, Jun). *Default:* say the mechanism is unexplained.
  - **C9** — hard rule 3 bans query results, yet `business.md` §7 holds them. *Default:* carve out §7
    explicitly in `CONTEXT.md`, trading a line to stay at 150.
  - **C10** — `M-011` is `verified` while its 3600 s tail cut is unsized and biases p90 down.
    *Default:* `M-011` → `unverified`; size the >3600 s share with one read-only aggregate.
  - **C11** — the dedup `LEAD` partitions by customer only, so cross-category rebooks are marked
    duplicates (pack `#L244`). *Default:* open a gap.
  - **C12** — any period outside May–Jul lands silently in the `unknown` distance bucket
    (`mbr_mapping_v2` window, pack `#L44-45`). *Default:* add a hard rule, trading a `CONTEXT.md` line.
  - **C13** (LOW) — no query-rules / SOP file like the PTL KB's. *Default:* add one at step 8 or after.
- **Git history still holds the scrubbed employee addresses** (public repo), and `DECISIONS.md`
  holds 7 (append-only). Removal needs a history rewrite + force-push — owner's call (`D-032`).

## Risks being carried

- `mbr_mapping_v2` is a sandbox table with no refresh contract; gates every pack section except §5
- The Sheet's ~90 definitions are AI-drafted and unratified — ladder position 5, `assumption` by default
- Metabase connector auth was flaky during the PTL build; budget for it recurring
- No number will be warehouse-validated at ship; this also removes `WALKTHROUGH.md`'s natural
  worked example (DESIGN §6.9 names the substitute)
- PTL has moved on — remote is one commit ahead of this branch's base (`1f008cd`, iteration-2 spec);
  does not touch `kb/`, so the template is unaffected

## Learnings — carry these forward

Things this build discovered that a future session (or the PnM/PTL equivalents) should not re-learn.

1. **Blind checks find shape defects that self-review cannot.** The spec's own author had specified
   the reference architecture's *rules* faithfully and its *shapes* not at all. Two blind checkers
   found 28 coherence defects and 14 classes of missing structure. The most expensive — flat ID
   allocation (`D-008`) — would have been **irreversible** once ~140 rows landed.
2. **Cite the source's own words, then check them.** The pack's caveat says "sections 1–4 depend on
   `mbr_mapping_v2`"; reading the SQL showed **every section except §5** does. Transcribing a
   source's self-description propagates its errors.
3. **Inventories under-report.** Two probes against Metabase and the metric store found three
   conflicts present in neither Notion page. A KB assembled by transcription would have shipped
   confidently incomplete.
4. **Metric-store metadata is richer than expected and solves a problem PTL never did.** Every
   `metric.porter.*` metric carries a named business owner, an approval record and a freshness
   contract (`B-070`). PTL's highest-leverage unresolved gap was *"assign per-metric ownership"*;
   for HCV, ownership arrives free wherever a store counterpart exists (`B-070a`).
5. **Cross-vertical enum collisions are a real hazard, not a theoretical one.** `status = 4` means
   *Cancelled* in PTL and *completed* in HCV, in KBs sitting side by side on branches cut from each
   other (`T-003`).
6. **An append-only log needs its ordering checked, not assumed.** Two structural bugs were
   introduced into `DECISIONS.md` by anchored edits — one entry landed *inside* another, orphaning
   its closing note; two more were written above their predecessor. Both were caught only by
   grepping the ID sequence. Do that check before every commit that touches the log.

---

## Mechanical pass — re-runnable

⚠️ **The counts below were superseded twice** — by `D-026` (25 / 99 / 111) and again by the `D-029`
harvest. **Current, re-verified 2026-09-07:** `CONTEXT.md` **150/150 — at cap, having been found at
158 and compressed back**; §2 index numbered **1..129 exactly, contiguous, no duplicates**;
**12 + 129 = 141**; class G spans `G-201`..`G-329`; `derive.py --check` **in sync**.

Original 2026-08-14 wording, kept for the trail:
`CONTEXT.md` ≤150 (145) · cross-refs resolve, no orphans · every KB file routed from CONTEXT ·
12 entries each with `store_ref` + verbatim SQL · partition 9+3=12 · index numbered 1..98 exactly ·
178−26−57+3=98 · 12+98=110 · no bare `M0##` outside quotes · no bare `pack:§` without `repo@` ·
`last_verified` in every header · confidence vocabulary closed to the three · `next_action` present
in classes A–D, F, H · every full entry carries all six required fields · relative links only ·
gap status vocabulary conforms.

> Two checker bugs found and fixed while running these, both false positives: a regex choking on the
> hyphen in `data-model.md`, and one matching the prose heading "**Ho**w ids are allocated" as class
> H. **A verification script is itself unverified code** — its failures look identical to real defects.

## Verification history

| Date | Check | Result |
|---|---|---|
| 2026-08-14 | Blind coherence audit of DESIGN/DECISIONS/BOARD v1 | 28 defects — 5 design-changing, 7 contradictions, rest ambiguity/underspecification. All accepted except the `M001`–`M047` id-range flag (explicable: lettered children) |
| 2026-08-14 | Blind coverage audit vs `ptl-selfserve/kb/` | *"Reproduces the reference's rules but not its shapes."* 14 classes of missing structure; highest rework cost = flat ID allocation (`D-008`) |
| 2026-08-26 | Blind conformance check (Checker A) | **42 findings** — 7 fixed, 5 deferred, 1 flagged for recount (`b210da4`) |
| 2026-09-07 | Mechanical re-run after the `D-029` harvest | **PASS** — 150/150 lines, 1..129 contiguous, `derive.py` in sync. ⚠️ Found `CONTEXT.md` had silently regressed to **158 lines**, breaching a hard cap |
| 2026-11-30 | Blind accuracy check (Checker B) | **Ran** — ~62 confirmed, 17 wrong, 7 overstated, ~20 unverifiable (no auth). 1 HIGH. See `GATE-2026-11-30.md` |
| 2026-11-30 | Adversarial check (Checker C) | **FAIL** — 5 HIGH, 7 MED, 1 LOW. See `GATE-2026-11-30.md` |
| 2026-11-30 | Zero-context loadability test | **PASS** — 3/3 tasks routed to the expected file. See `GATE-2026-11-30.md` |
| 2026-12-10 | Fix round on the 2026-11-30 gate (`D-031`) | C1 relabelled, M-009 → `unverified`; B1-B9, C3, C4, C5, C8 folded in. `derive.py --check` in sync; `CONTEXT.md` 150/150; §2 rows 1..129 contiguous; gap tally recounted by script. **Not re-gated** |
| 2026-12-10 | Re-gate + fix round (`D-032`) | **PASS-WITH-FIXES** — C1-C5 resolved, no new HIGH; N1-N6 fixed; `G-111` closed (51 groups, 0 differ); C7, B10, B11 fixed; 47 addresses scrubbed from `kb/`. `derive.py --check` in sync; `CONTEXT.md` 150/150; tally 69 · 2 · 16 · 44 · 7 |

---

## Gate — re-spawn briefs (step 7)

**All three died on a session limit at ~06:40 IST 2026-08-14, resets 08:20.** Re-spawn verbatim.
Each must be **BLIND**: give it the sources and the artifact, **never the orchestrator's reasoning**.

**Artifact for all three:** `hcv-selfserve/kb/` — CONTEXT · CONTRIBUTING · business · data-model ·
metrics · dashboards · GAPS. **All read-only.**

| # | checker | given | asked |
|---|---|---|---|
| **A** | Spec conformance | `kb-build/DESIGN.md` + DECISIONS + BOARD, and the artifact | Section by section: MET / PARTIAL / VIOLATED / UNVERIFIABLE. Focus §6 per-file anatomy, §7 ID blocks, §11 counting contract (recompute every number), §12 ten hard rules + backing ids, §15 gate, and whether each of D-001..D-024 is actually implemented. Also: anything in the artifact the spec does **not** authorise |
| **B** | Accuracy vs sources | the pack (`hcv_metrics_queries.md`), Metabase (**metadata only**), Data Catalog, both Notion pages — and the artifact | Is each claim true? Priority: every SQL excerpt verbatim at its cited line · every `store_ref` incl. **hunting for counterparts the author may have missed behind a `none`** · every card fingerprint · every Notion attribution · the column claims · the numbers 54/34/90/178/26/47/10/3/98/12/110. Classify CONFIRMED / WRONG / OVERSTATED / UNVERIFIABLE |
| **C** | Adversarial | proposed (`kb-build/`) vs built (`kb/`) vs reference (`ptl-selfserve/kb/`) | Blind spots nobody named · resource constraints that will not survive contact with reality · logical flaws. Plus: *where is this KB most likely to be wrong, and why?* and *what is the strongest criticism a skeptical senior stakeholder would make?* |

**Then:** the **zero-context loadability test** — a fresh reader loads `CONTEXT.md` alone and routes
three tasks to the right file. Not yet run.

**Mechanical cross-file totals check — run before any blind checker** (added 2026-12-10, gate C4): the
metric total must agree across `CONTEXT.md` (`N distinct HCV metrics`), `metrics.md` §2's row count
(recount the table, do not trust the preamble) and §3's totals table; and `GAPS.md`'s `## Closed`
tally must match a script recount of `G-###` rows by status. A mismatch fails the gate before it starts.

**Fold every must-fix back in and log it as a decision**, so the trail shows what review changed.
