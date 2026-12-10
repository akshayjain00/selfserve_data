# business.md — what HCV is, its vocabulary, and its conventions

`B-###` rows. Schema and rules: [CONTRIBUTING.md](./CONTRIBUTING.md). Entry point: [CONTEXT.md](./CONTEXT.md).
All rows `last_verified: 2026-08-14`.

> **Why so much of this file reads `verified` while its *strategic* content is missing.**
> The confidence scale grades **evidence type**, not importance ([CONTRIBUTING.md](./CONTRIBUTING.md) §4).
> Almost everything below was read out of SQL, card metadata or the dbt catalog, so it is `verified`
> — but that is exactly why the file is strong on *mechanics* and near-empty on *posture*. Nobody
> writes "HCV is pre-PMF" into a `WHERE` clause. **The business framing is a gap (`G-020`), not an
> oversight**, and this file must not be read as a strategy document.

---

## §1 What HCV is

| id | statement | source_ref | confidence | note |
|---|---|---|---|---|
| **B-001** | **HCV = Heavy Commercial Vehicle** — Porter's trucking vertical, distinct from PnM (Packers & Movers), PTL (Part Truck Load) and the 2W/3W fleets. | `store:metric.porter.*` tag `domain:HCV`; Data Catalog `model.porter.hcv_overall_demand_mart` tags `domain:HCV` | **verified** | — |
| **B-002** | HCV's vehicle scope is **`9ft, 10ft, 14ft, 17ft, 19ft`** (`T-021`). Some cards reach the same intent via `level0_mapping = 'HCV'`. | `repo@20f6416:hcv-selfserve/hcv_metrics_queries.md#L41`; `metabase:card/32713` | **verified** | Card picklists sometimes offer `8ft`, outside this scope → `T-021a` |
| **B-003** | Reporting is scoped to **Tier 1** geographies (`T-022`). | `repo@20f6416:…#L42` | **verified** | Tier is not a governed dimension → `T-022a`, `T-022b` |
| **B-004** | HCV demand arrives through **four booking types** — Schedule Order, Express Order, SPOT on Tray Order, SPOT Order (`T-027`). | `metabase:card/55561` | **verified** | Only source in this KB that defines them |
| **B-005** | **SOT ("Spot on Tray")** is HCV's marketplace: orders are listed on a tray and partners accept from it, rather than being force-assigned. Marked by `so_driver_assignment_type = 4`. | `metabase:card/55561` (`T-027b`); `gsheet:HCV_Metrics_DD` domain `Allocation-SOT` | **verified** | — |
| **B-006** | The demand side is modelled as a **full outer join of Scheduled Orders (SO) and Fact Orders (FO)** — a row may exist on either leg or both (`T-050`, `T-050a`). | Data Catalog `model.porter.hcv_overall_demand_mart` | **verified** | This is why allocation keys off `fo_driver_id`, not `driver_id` |
| **B-007** | The Sheet organises HCV's target-state metrics into **four domains**: Allocation-SOT · Onboarding · Partner Lifecycle · OLC-Partner. | `gsheet:HCV_Metrics_DD` | `assumption` | Ladder rung 5 — AI-drafted, every row `Status = Pending` |
| **B-008** | ⚠️ **HCV's business posture — stage, unit economics, margin, strategic priority — is not established anywhere in this KB's sources.** | — | — | Deliberately empty. → `G-020` |

---

## §2 Interventions and GTM events

Dated events that explain a step-change in a trend. **Populated for exactly one intervention class
on 2026-09-03 (`D-030`); still empty for every other.**

| date | event | scope | source |
|---|---|---|---|
| 2026-05-25 | Driver-skew allocation ramp | **14ft** — Delhi, Mumbai | `local:Downloads/hcv/90-colleague-session-extract.md` |
| 2026-05-25 | Driver-skew allocation ramp | **10ft** — Mumbai | ” |
| 2026-06-25 | Driver-skew allocation ramp | **9ft** — all Tier-1 cities **except Kolkata and Delhi** | ” |
| 2026-07-07 | Driver-skew allocation ramp | **10ft** — Delhi | ” |
| 2026-07-07 | Driver-skew allocation ramp | **8ft** — Delhi, Bangalore | ” |
| 2026-07-10 | Driver-skew allocation ramp | **8ft** — Mumbai | ” |
| 2026-08-18 | Skew driver-list method changed **quantitative → qualitative**; reporting split either side of this date | all active skew categories | ” |

> ⚠️ **This narrows `G-021`; it does not answer it.** These are **driver-allocation experiment
> ramps** — not the pricing changes, city launches, campaigns or policy changes that `G-021` names,
> and which remain unrecorded. All seven rows are `local:`-sourced and therefore `unverified`
> ([CONTRIBUTING.md](./CONTRIBUTING.md) §3); none may be quoted as a governed event.
>
> ⚠️ **`8ft` appears here as an experiment-active category with two launch dates**, while `T-021`
> scopes HCV to `9ft/10ft/14ft/17ft/19ft` and `G-008`/`G-075` treat an `8ft` option as a *defect*.
> Do not reconcile these by assuming one is wrong — the experiment's vehicle scope and this KB's
> governed scope are different questions. → `G-104`, `G-008`
>
> ⚠️ **Two ramps fall inside `G-081`'s unexplained May→June window** (25 May and 25 June).
> `G-081`'s `next_action` is *"establish why the SO-only share collapsed 22x"*, and these are the
> first dated candidates this KB has. **This is a lead, not a finding** — no source asserts a
> causal link, and the corpus never mentions SO-only rows.

---

## §3 Porter metric conventions — treat as non-negotiable

Cited directly by [CONTEXT.md](./CONTEXT.md)'s hard rules.

| id | statement | source_ref | confidence |
|---|---|---|---|
| **B-030** | **Aggregate-then-ratio.** Aggregate numerator and denominator at the cut you need, *then* divide. Never average daily ratios. | Porter house rule, carried from PnM/PTL; the pack computes every ratio this way (`repo@20f6416:…#L522–L524`) | **verified** |
| **B-031** | **Never average percentiles.** A weekly p50 is not the mean of daily p50s. | `nb1882` and `nb4146` design callouts, both naming it the largest roll-up trap | **verified** |
| **B-032** | **Divide-by-zero → null**, never zero. The pack uses `NULLIF(x, 0)` and `div0()`. | `repo@20f6416:…#L122,L522` | **verified** |
| **B-033** | Percentage movements are expressed in **"pp"** (percentage points), not "%". | Porter house rule, carried from PnM/PTL | **verified** |
| **B-034** | **Non-additive counts are never summed across periods** — any `COUNT(DISTINCT …)` over customers, partners or sessions. | `nb4146` design callout: *"summing daily DAP to a weekly number double-counts partners"* | **verified** |
| **B-035** | **A category dimension may contain overlapping members** (`T-024`). Summing across it is not safe by default in HCV. | `repo@20f6416:…#L496–L507` | **verified** |

---

## §4 Glossary

| id | term | expansion | source_ref | confidence |
|---|---|---|---|---|
| B-040 | **FF** | Fulfilment % — completed ÷ placed | `pack:§2` | **verified** |
| B-041 | **E-FF** | Effective Fulfilment % — completed ÷ (placed − customer-attributed cancellations) | `pack:§2`, `T-058` | **verified** |
| B-042 | **Unique FF** | Completed ÷ *deduplicated* demand (`B-062`) | `pack:§3` | **verified** |
| B-043 | **CBDF** | Cancelled Before Driver Found | `nb1882:M012`, `store:metric.porter.cadf` family | **verified** |
| B-044 | **CADF** | Cancelled After Driver Found | `nb1882:M013`, `store:metric.porter.cadf` | **verified** |
| B-045 | **CAC · PAC · PoAC** | Customer · Partner · Porter After-allocation Cancellation — the three CADF attributions | `gsheet:HCV_Metrics_DD`; `metabase:card/55612` | **verified** |
| B-046 | **MO** | Missed Order — no allocation within the window | `metabase:card/55612` description; `gsheet:HCV_Metrics_DD` | **verified** |
| B-047 | ⚠️ **SO** | **Overloaded — two unrelated meanings.** (a) **Schedule Order** / Scheduled Orders leg (`T-027`, `B-006`); (b) **Stock Out** — demand failing for zero supply (`metabase:card/55612`: *"MO, SO, CADF, PAC, CAC and PoAC"*) | `metabase:card/55561` vs `metabase:card/55612` | **verified** |
| B-048 | **ATA** | Actual Time of Arrival at pickup | `nb1882:M046`, `metabase:card/55503` | **verified** |
| B-049 | **ETA** | Estimated Time of Arrival | `nb1882:M045`, `metabase:card/55610` | **verified** |
| B-050 | **DAP · MAP** | Daily · Monthly Active Partners. **The two are defined on different bases** — see `B-071` | `store:metric.porter.map`; `pack:§5` | **verified** |
| B-051 | **Dry run** | Unbilled travel from the partner's location to the customer pickup point | `gsheet:HCV_Metrics_DD`; `nb1882:M044` | **verified** |
| B-052 | **NCR** | National Capital Region — in HCV metrics, exactly `geo_region_id = 2` (`T-023`) | `repo@20f6416:…#L381` | **verified** |
| B-053 | **FO · SO legs** | Fact Orders · Scheduled Orders — the two sides of the demand mart (`B-006`) | Data Catalog `model.porter.hcv_overall_demand_mart` | **verified** |
| B-054 | **Doshi categories** | Health · Usage · Adoption · Satisfaction · Ecosystem · Outcome — the classification both inventories use | `nb1882`, `nb4146` field glossaries | **verified** |
| B-055 | **L0–L3** | Metric levels: L0/NSM headline down to L3 diagnostic | `nb1882`, `nb4146` field glossaries | **verified** |
| B-056 | **Argus** | Porter's cross-vertical Metric Store programme — surfaces as `metric.porter.*` (`§5`) | `gsheet:HCV_Metrics_DD` column *"Implementation Phase for Project Argus"* | **verified** |
| B-057 | **MBG** | Minimum Business Guarantee — a gap-fill top-up to a partner earnings floor, not an additive bonus | `store:metric.porter.mbg_incentive_manually_adj` | **verified** |
| B-058 | **TPO** | Tickets Per Order | `gsheet:HCV_Metrics_DD` | **verified** |

> ⚠️ **`B-047` is a live ambiguity, not a curiosity.** "SO" appears in card *titles and descriptions*
> meaning **Stock Out**, and in *column names and SQL* meaning **Scheduled Order**. Read the SQL, not
> the label. → `G-022`

---

## §5 House formulas and standard dimensional cuts

| id | statement | source_ref | confidence |
|---|---|---|---|
| **B-060** | **The standard HCV scope filter** is: `vehicle_mapping IN ('9ft','10ft','14ft','17ft','19ft')` **and** Tier 1 **and** `customer_mobile <> '0000000001'` **and** `COALESCE(order_status,5) IN (4,5)`. A figure missing any one of these is not comparable to a reported HCV number. | `repo@20f6416:…#L40–L43` (`T-020`, `T-021`, `T-022`, `T-002`) | **verified** |
| **B-061** | **The standard cut is `month × category × distance`.** Category per `T-024`/`T-024a`; distance per `T-025`. | `pack:§2`, `§3`, `§4`, `§6` | **verified** |
| **B-062** | **Duplicate demand** (excluded from unique demand) = same customer, pickup **and** drop within **100 m**, next order within **60 min**, and the earlier order cancelled (`order_status = 5`). | `repo@20f6416:…#L473–L484` | **verified** |
| **B-063** | **Allocation is detected by `fo_driver_id IS NOT NULL`** — explicitly *not* `driver_id`. | `repo@20f6416:…#L512`; pack scope note *"Allocation uses `fo_driver_id` … not `driver_id`"* | **verified** |
| **B-064** | Reporting granularity is **monthly**; a partial month must be labelled month-to-date. | `pack` scope block: *"Period: May–Jul 2026, reported monthly (Jul is a partial month)"* | **verified** |

---

## §6 Governance — what the metric store requires

`D-013` makes this KB a **migration map** toward `metric.porter.*`. These rows record what the
target actually demands.

| id | statement | source_ref | confidence |
|---|---|---|---|
| **B-070** | **Every store metric carries named ownership and an approval record** — `business_owner`, `technical_owner`, `approved_by`, `approval_date`, and a governance `version`. Example: `metric.porter.map` — business owner `ankush.lohani@theporter.in`, approved by `sandip.dogra@theporter.in` on 2026-06-24, version 1.0. | `store:metric.porter.map` `metricMetadata.meta` | **verified** |
| **B-070a** | This gives every migration gap a **real `next_action` target**. Where a store counterpart exists, its owner is the person the gap is blocked on — no separate ownership exercise is needed. | derived from `B-070` | **verified** |
| **B-071** | ⚠️ **The store defines MAP as order-based** — `COUNT(DISTINCT driver_id) WHERE total_completed_orders >= 1`, monthly. The pack defines it as **login-based** — a partner-day with `SUM(business_login_hours) > 0.5`. | `store:metric.porter.map` `calculation_logic`; `repo@20f6416:…#L439` | **verified** |
| **B-072** | Store metrics carry a **freshness contract** — `metric.porter.map` is `data_latency: T+1`, `refresh_cadence: daily`. | `store:metric.porter.map` `meta.freshness` | **verified** |
| **B-072a** | ⚠️ **The pack has no freshness contract at all** — its base table is a hand-run sandbox object (`T-073`). This is a concrete, statable gap between current state and the target. | `T-073` vs `B-072` | **verified** |
| **B-073** | Store metrics declare **relationships** — parent, child and related metrics. `map` is the root of the PLC active-base tree, with `payout_per_active`, `orders_per_active` and `login_hrs_per_active` as children. | `store:metric.porter.map` `meta.relationship` | **verified** |

> ⚠️ **`B-071` is the migration's first real cost.** Repointing MAP at the store **changes the
> number reported in the MBR**, because a partner who logs in but completes nothing counts in the
> pack and not in the store. It is a business decision, not a mechanical repoint. → `G-023`

---

## §7 Snapshot — reported values

**One series is populated; everything else is still absent.** `last_verified 2026-08-27`

Fulfilment % and Allocation % at **month × overall** grain are warehouse-validated for May–Jul 2026
(`B-091`, `D-027`). **Nothing else is.** The pack's base table (`T-073`) has not been rebuilt in this
engagement, so there is **no category and no distance split**; and `T-030` leaves the **unit scaling
of every revenue and AOV figure unresolved**, so revenue and AOV are absent. → `G-024`

> ⚠️ **This preamble read "This section is deliberately empty" until 2026-08-27**, having survived
> `3dc65fd` (2026-08-14), the commit that added `B-091` and the table below. A section summary that
> contradicts its own detail is the defect class [CONTRIBUTING.md](./CONTRIBUTING.md) §8.5 names —
> recorded here rather than quietly deleted, because `G-024` was written from the stale wording and
> still told a reader to go and run a query that had already been run.

| id | statement | source_ref | confidence |
|---|---|---|---|
| **B-090** | **The snapshot contract.** Metric values live **only** in this section, tagged by **data period** (`May-2026`), never by review name. Every snapshot carries current **and prior** period columns, a blockquoted preamble naming source and capture date, and inline `⚠️` + gap ids on any figure with an open caveat | [CONTRIBUTING.md](./CONTRIBUTING.md) §7 | **verified** |
| **B-091** | **First values entered 2026-08-14** (`D-027`), from one owner-authorised read-only query against `hcv_overall_demand_mart`. **Scope is narrow**: month × overall only — **no distance and no category split**, because `mbr_mapping_v2` was not rebuilt (`T-073`) | `OWNER:2026-08-14` · Snowflake, read 2026-08-14 | **verified** |

### Snapshot · data period **May–Jul 2026** · captured 2026-08-14

> **Point-in-time.** Source: `prod_eldoria.mart.hcv_overall_demand_mart`, the pack's standard scope
> (`B-060`) at **month × overall** grain. Captured by one read-only query, 2026-08-14. **These are
> not the pack's published figures** — the pack cuts by category and distance and these do not, and
> `mbr_mapping_v2` was not rebuilt. Revenue and AOV are **absent** because `T-030` leaves unit
> scaling `unverified`. ⚠️ on a figure means read its gap row first.

| metric | May-2026 | Jun-2026 | Jul-2026 | note |
|---|---|---|---|---|
| Placed (`M-002`) | 620,065 | 630,365 | 640,894 | ⚠️ includes SO-only rows → `G-030` |
| **FF % as reported** (`M-001`) | **54.57** | **55.87** | **56.11** | ⚠️ includes SO-only rows in the base → `G-030` |
| FF % excl. SO-only (one candidate treatment) | 57.37 | 55.99 | 56.21 | ⚠️ one of two `G-030` treatments; **`G-030` is an open owner decision** — the other (SO-only as CBDF) leaves FF % as reported |
| **Reported minus excl.-SO-only (pp)** | **−2.80** | **−0.12** | **−0.10** | ⚠️ **not stable across months** |
| SO-only share of placed | **4.88 %** | 0.22 % | 0.18 % | ⚠️ a **22× collapse** May→Jun |
| Allocation % — `fo_driver_id` (`M-007`) | 83.56 | 86.31 | 88.38 | the pack's key |
| Allocation % — `driver_id` (store key) | 84.99 | 87.06 | 88.97 | → `G-032` |
| Key-choice spread (pp) | 1.43 | 0.75 | 0.59 | also shrinking |

> ⚠️ **Under one candidate `G-030` treatment the reported FF % trend reverses — and `G-030` is still
> an open owner decision.** As reported, FF % rises **+1.30 pp** May→Jun (54.57 → 55.87). Excluding
> SO-only rows (one candidate treatment), it **falls −1.38 pp** (57.37 → 55.99). The other treatment
> (SO-only as CBDF, per the cards) keeps the reported series. **Neither series is settled** until the
> owner rules `G-030`; do not present a May-vs-June HCV fulfilment trend meanwhile. → `G-030`, `G-081`
> *(Relabelled 2026-12-10 per gate finding C1, `kb-build/GATE-2026-11-30.md`: this said "corrected".)*

Per `B-090`, **the next snapshot** must carry, as the one above does:

- a blockquoted preamble — point-in-time, source, capture date, and that every value is `unverified`
- **current and prior period** columns, so movement is readable
- inline `⚠️` and gap IDs on any figure with an open caveat

→ `G-024` for what is still missing: revenue, AOV, and the category and distance splits.
