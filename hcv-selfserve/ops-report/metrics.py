#!/usr/bin/env python3
"""Metric cube for the HCV intracity ops report.

Composable sums (date x city x vehicle x order type) are windowed here in
Python; allocation-time percentiles are read per window as SQL computed them.
Definitions follow the hcv-data skill; every percentage is over Demand.
A cell with no denominator is None (rendered blank) — never zero.
"""

from __future__ import annotations

import datetime as _dt
import json
import pathlib
import re
from collections import defaultdict

from hcvlib import ORDER_TYPES, SUM_KEYS, Periods, load_export, num

P_MIN_N = 30          # a percentile on fewer allocated orders is blanked
ALLOC_COV_MIN = 0.95  # percentiles need acceptance times on this share of allocated orders
MIN_N_CHANGE = 100    # a row with fewer orders than this on either side shows no change
PAIR = {"WTD": "LWTD", "LWTD": "WTD", "MTD": "LMTD", "LMTD": "MTD"}
UNUSUAL_TOL = 0.20    # a day this far from its same-weekday median is flagged

CUTS = {"VM": "Vehicle", "OT": "Order type", "CITY": "City"}

# key, label, basis (what the number is "of"), kind, good direction (+1 up is good)
METRICS = [
    ("demand", "Demand", "orders placed", "count", +1),
    ("alloc_pct", "Allocated %", "% of demand", "pct", +1),
    ("ff_pct", "Fulfilment %", "% of demand", "pct", +1),
    ("eff_pct", "Effective fulfilment %", "% of demand excl. customer cancels", "pct", +1),
    ("cadf_pct", "CADF %", "% of demand", "pct", -1),
    ("cadf_customer_pct", "customer", "% of demand", "pct", -1),
    ("cadf_partner_pct", "partner", "% of demand", "pct", -1),
    ("cadf_porter_pct", "porter", "% of demand", "pct", -1),
    ("cbdf_pct", "CBDF %", "% of demand", "pct", -1),
    ("cbdf_so_pct", "Stockout", "% of demand", "pct", -1),
    ("cbdf_mo_pct", "Missed order", "% of demand", "pct", -1),
    ("cbdf_customer_pct", "customer-attributed", "% of demand", "pct", -1),
    ("cbdf_porter_pct", "porter-attributed", "% of demand", "pct", -1),
    ("cbdf_other_pct", "no attribution", "% of demand", "pct", 0),
    ("revenue", "Revenue", "₹, completed orders", "money", +1),
    ("aov", "AOV", "₹ per completed order", "aov", 0),
    ("dap", "DAP", "partners per day", "dap", 0),
    ("alloc_p50", "Alloc time P50", "order placed → accepted", "time", -1),
    ("alloc_p90", "Alloc time P90", "order placed → accepted", "time", -1),
    # Context: read beside the outcome, never coloured good or bad.
    ("demand_per_dap", "Demand per DAP", "orders placed per active partner-day", "ratio", 0),
    ("rain_mm", "Rain", "mm per city-day", "mm", 0),
    ("wet_pct", "Time raining", "% of the day, city average", "pct", 0),
    ("aov_ex_surge", "AOV excl. flat adjustments", "₹ per completed order", "aov", 0),
    ("surge_per_order", "Flat surge", "₹ per completed order", "rs", 0),
    ("surged_pct", "Orders with flat surge", "% of completed orders", "pct", 0),
    ("cut_per_order", "Flat reduction", "₹ per completed order", "rs", 0),
    ("cut_pct", "Orders with flat reduction", "% of completed orders", "pct", 0),
    ("mult_pct", "Orders with surge multiplier", "% of completed orders", "pct", 0),
]
CONTEXT_METRICS = ["demand_per_dap", "rain_mm", "wet_pct", "aov_ex_surge",
                   "surge_per_order", "surged_pct", "cut_per_order", "cut_pct", "mult_pct"]

# Outcome metrics a driver analysis can be pointed at. Effective fulfilment is
# the reference pipeline's EFF (customer-attributed cancels leave the
# denominator); it is NOT an hcv-data metric. Fulfilment % is the fallback.
OUTCOMES = {
    "eff_pct": {"num": ["COMPLETED"], "den_minus": ["CADF_CUSTOMER", "CBDF_CUSTOMER"]},
    "ff_pct": {"num": ["COMPLETED"], "den_minus": []},
}
DEFAULT_OUTCOME = "eff_pct"


def outcome(s: dict, key: str = DEFAULT_OUTCOME):
    """An OUTCOMES metric from sums; None when the denominator is empty."""
    o = OUTCOMES[key]
    den = (s.get("DEMAND") or 0) - sum(s.get(k, 0) for k in o["den_minus"])
    return (100.0 * sum(s.get(k, 0) for k in o["num"]) / den) if den > 0 else None
META = {m[0]: m for m in METRICS}
SUB_METRICS = {"cadf_customer_pct", "cadf_partner_pct", "cadf_porter_pct",
               "cbdf_so_pct", "cbdf_mo_pct", "cbdf_customer_pct", "cbdf_porter_pct",
               "cbdf_other_pct"}


def derive(s: dict, days: float = 1.0) -> dict:
    """Sums -> metrics. ``days`` > 1 turns counts into a per-day mean (SW4)."""
    d = s.get("DEMAND") or 0

    def pct(k):
        return (100.0 * s.get(k, 0) / d) if d else None

    comp = s.get("COMPLETED") or 0
    rev = s.get("REVENUE") or 0
    return {
        "demand": (d / days) if d else None,
        "alloc_pct": pct("ALLOCATED"),
        "ff_pct": pct("COMPLETED"),
        "cadf_pct": pct("CADF"),
        "cadf_customer_pct": pct("CADF_CUSTOMER"),
        "cadf_partner_pct": pct("CADF_PARTNER"),
        "cadf_porter_pct": pct("CADF_PORTER"),
        "cbdf_pct": pct("CBDF"),
        "cbdf_so_pct": pct("CBDF_SO"),
        "cbdf_mo_pct": pct("CBDF_MO"),
        "cbdf_customer_pct": pct("CBDF_CUSTOMER"),
        "cbdf_porter_pct": pct("CBDF_PORTER"),
        "cbdf_other_pct": ((100.0 * (s.get("CBDF", 0) - s.get("CBDF_CUSTOMER", 0)
                                     - s.get("CBDF_PORTER", 0)) / d) if d else None),
        "revenue": (rev / days) if d else None,
        "aov": (rev / comp) if comp else None,
        "eff_pct": outcome(s, "eff_pct"),
        "aov_ex_surge": ((rev - s.get("SURGE", 0) + s.get("FLAT_CUT", 0)) / comp
                         if comp else None),
        "cut_per_order": (s.get("FLAT_CUT", 0) / comp) if comp else None,
        "cut_pct": (100.0 * s.get("N_FLAT_CUT", 0) / comp) if comp else None,
        "surge_per_order": (s.get("SURGE", 0) / comp) if comp else None,
        "surged_pct": (100.0 * s.get("N_SURGED", 0) / comp) if comp else None,
        "mult_pct": (100.0 * s.get("N_MULT", 0) / comp) if comp else None,
        "completed": (comp / days) if d else None,
    }


def delta(key: str, cur, base):
    """(value, unit) of the change. Percentages move in pp, times in seconds,
    everything else in % of the base. None when either side is blank."""
    if cur is None or base is None:
        return None, None
    kind = META[key][3]
    if kind == "pct":
        return cur - base, "pp"
    if kind == "time":
        return cur - base, "s"
    if kind == "mm":
        return cur - base, "mm"
    if kind == "rs":
        return cur - base, "rs"
    if not base:
        return None, None
    return 100.0 * (cur - base) / base, "%"


def _vm_sort(v: str):
    m = re.match(r"(\d+(?:\.\d+)?)", v)
    return (0, float(m.group(1)), v) if m else (1, 0.0, v)


class Cube:
    def __init__(self, data_dir, manifest: dict | None = None):
        data = pathlib.Path(data_dir)
        self.m = manifest or json.loads((data / "manifest.json").read_text())
        self.p = Periods(_dt.date.fromisoformat(self.m["analysis_end"]))

        self.orders: dict[tuple, dict] = {}
        for f in sorted(data.glob("hcv_daily_orders_*.json")):
            for r in load_export(f):
                k = (r["D"], str(r["CITY"]), r["VM"], r["OT"])
                if k in self.orders:
                    raise ValueError(f"duplicate order cell {k} across chunks")
                self.orders[k] = {c: num(r[c]) for c in SUM_KEYS}

        # (D, stage, attribution, reason) -> cancelled orders, Tier 1 total
        self.reasons: dict[tuple, int] = {}
        for f in sorted(data.glob("hcv_daily_reasons_*.json")):
            for r in load_export(f):
                k = (r["D"], r["STAGE"], r["ATTRIBUTION"], r["REASON"])
                if k in self.reasons:
                    raise ValueError(f"duplicate reason cell {k} across chunks")
                self.reasons[k] = num(r["ORDERS"])

        self.dap: dict[tuple, int] = {}
        for r in load_export(data / "hcv_daily_dap.json"):
            self.dap[(r["D"], str(r["CITY"]), r["VM"])] = num(r["DAP"])
        self.dap_days = {k[0] for k in self.dap}

        self.rain: dict[tuple, tuple] = {}       # (D, city) -> (mm, wet %)
        rain_f = data / "hcv_daily_rain.json"
        if rain_f.exists():
            for r in load_export(rain_f):
                self.rain[(r["D"], str(r["CITY"]))] = (num(r["RAIN_MM"]), num(r["WET_PCT"]))
        self.rain_days = {k[0] for k in self.rain}

        self.alloc: dict[tuple, tuple] = {}
        self.city_names: dict[str, str] = {}
        for r in load_export(data / "hcv_period_alloc.json"):
            self.alloc[(r["PERIOD"], r["CUT"], str(r["K"]))] = (
                num(r["ALLOC_N"]), num(r["P50"]), num(r["P90"]))
            if r["CUT"] == "CITY" and r.get("LABEL"):
                self.city_names[str(r["K"])] = r["LABEL"]

    # -- windows ----------------------------------------------------------
    def dates(self, win: str) -> list[str]:
        p = self.p
        if win == "D1":
            return [p.analysis_end.isoformat()]
        if win == "SW4":
            return [d.isoformat() for d in p.sw_days]
        if win.startswith("DAY|"):
            return [win[4:]]
        a, b = p.windows[win]
        return [(a + _dt.timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]

    # -- members ----------------------------------------------------------
    def members(self, cut: str) -> list[str]:
        """Members of a cut, in a stable business order."""
        idx = {"CITY": 1, "VM": 2, "OT": 3}[cut]
        seen = {k[idx] for k in self.orders}
        if cut == "OT":
            return [o for o in ORDER_TYPES if o in seen]
        if cut == "VM":
            return sorted(seen, key=_vm_sort)
        tot = defaultdict(float)
        mtd = set(self.dates("MTD"))
        for k, v in self.orders.items():
            if k[0] in mtd:
                tot[k[1]] += v["DEMAND"]
        return sorted(seen, key=lambda c: -tot[c])

    def label(self, cut: str, k: str) -> str:
        if cut == "OT":
            return ORDER_TYPES.get(k, k)
        if cut == "CITY":
            return self.city_names.get(k, f"City {k}")
        return k

    # -- aggregation ------------------------------------------------------
    @staticmethod
    def _match(key: tuple, cut: str, k: str | None) -> bool:
        return cut == "ALL" or key[{"CITY": 1, "VM": 2, "OT": 3}[cut]] == k

    def sums(self, dates: list[str], cut: str = "ALL", k: str | None = None) -> dict:
        ds = set(dates)
        out = dict.fromkeys(SUM_KEYS, 0)
        for key, v in self.orders.items():
            if key[0] in ds and self._match(key, cut, k):
                for c in SUM_KEYS:
                    out[c] += v[c]
        return out

    def dap_avg(self, dates: list[str], cut: str = "ALL", k: str | None = None):
        """Mean daily DAP over the days of the window that HAVE DAP rows."""
        if cut == "OT":
            return None        # a partner is not an order type
        covered = [d for d in dates if d in self.dap_days]
        if not covered:
            return None
        ds = set(covered)
        tot = sum(v for key, v in self.dap.items()
                  if key[0] in ds and (cut == "ALL" or key[{"CITY": 1, "VM": 2}[cut]] == k))
        return tot / len(covered)

    def demand_per_dap(self, dates: list[str], cut: str = "ALL", k: str | None = None):
        """Orders placed per active partner-day, over the days that have DAP."""
        if cut == "OT":
            return None
        covered = [d for d in dates if d in self.dap_days]
        dap = self.dap_avg(covered, cut, k) if covered else None
        if not dap:
            return None
        return self.sums(covered, cut, k)["DEMAND"] / (dap * len(covered))

    def rain_avg(self, dates: list[str], cut: str = "ALL", k: str | None = None):
        """(mean mm, mean wet %) per city-day. Rain belongs to a city, so it is
        blank for vehicle and order-type cuts."""
        if cut in ("VM", "OT"):
            return None, None
        ds = set(dates)
        vals = [v for (d, c), v in self.rain.items()
                if d in ds and (cut == "ALL" or c == k)]
        if not vals:
            return None, None
        wet = [v[1] for v in vals if v[1] is not None]
        return (sum(v[0] for v in vals) / len(vals),
                (sum(wet) / len(wet)) if wet else None)

    def covered(self, win: str, have: set) -> list[str]:
        """Days of a window that have data. For a window with a like-for-like
        partner (WTD/LWTD, MTD/LMTD) a day counts only if the SAME day position
        is covered on both sides, so the two averages span the same days."""
        dates = self.dates(win)
        other = self.dates(PAIR[win]) if win in PAIR else None
        if other and len(other) == len(dates):
            return [d for d, o in zip(dates, other) if d in have and o in have]
        return [d for d in dates if d in have]

    def alloc_coverage(self, win: str, cut: str = "ALL", k: str | None = None):
        """(orders with an allocation time, allocated orders) for a window."""
        dates = self.dates(win)
        period = f"DAY|{dates[0]}" if win == "D1" else win
        n = self.alloc.get((period, cut, "ALL" if cut == "ALL" else k), (0,))[0] or 0
        return n, self.sums(dates, cut, k)["ALLOCATED"]

    def _pctl(self, period: str, cut: str, k: str | None, allocated: float = 0):
        n, p50, p90 = self.alloc.get((period, cut, "ALL" if cut == "ALL" else k),
                                     (None, None, None))
        if not n or n < P_MIN_N:
            return None, None
        if allocated and n / allocated < ALLOC_COV_MIN:    # acceptance times part-loaded
            return None, None
        return p50, p90

    def cell(self, win: str, cut: str = "ALL", k: str | None = None) -> dict:
        dates = self.dates(win)
        out = derive(self.sums(dates, cut, k), days=len(dates) if win == "SW4" else 1.0)
        dap_days = self.covered(win, self.dap_days)
        out["dap"] = self.dap_avg(dap_days, cut, k)
        out["demand_per_dap"] = self.demand_per_dap(dap_days, cut, k)
        out["rain_mm"], out["wet_pct"] = self.rain_avg(self.covered(win, self.rain_days), cut, k)
        if win == "SW4":       # mean of the same-weekday percentiles that exist
            ps = [self._pctl(f"SWD|{d}", cut, k, self.sums([d], cut, k)["ALLOCATED"])
                  for d in dates]
            for i, key in enumerate(("alloc_p50", "alloc_p90")):
                vals = [x[i] for x in ps if x[i] is not None]
                out[key] = (sum(vals) / len(vals)) if vals else None
        else:
            period = f"DAY|{dates[0]}" if win == "D1" else win
            out["alloc_p50"], out["alloc_p90"] = self._pctl(
                period, cut, k, self.sums(dates, cut, k)["ALLOCATED"])
        return out

    def reason_counts(self, win: str) -> dict[tuple, float]:
        """(stage, attribution, reason) -> cancelled orders in the window
        (a per-day mean for SW4, like every other count)."""
        dates = self.dates(win)
        ds, div = set(dates), (len(dates) if win == "SW4" else 1)
        out: dict[tuple, float] = defaultdict(float)
        for k, v in self.reasons.items():
            if k[0] in ds:
                out[k[1:]] += v / div
        return dict(out)

    def daily_demand(self) -> dict[str, float]:
        out: dict[str, float] = defaultdict(float)
        for k, v in self.orders.items():
            out[k[0]] += v["DEMAND"]
        return dict(out)

    def unusual_days(self, dates: list[str], tol: float = UNUSUAL_TOL) -> list[tuple[str, float]]:
        """Days whose Tier 1 demand is more than ``tol`` away from the median of
        the same weekday across every day loaded. Returns (date, % vs median)."""
        dd = self.daily_demand()
        by_wd = defaultdict(list)
        for d, v in dd.items():
            by_wd[_dt.date.fromisoformat(d).weekday()].append(v)
        out = []
        for d in dates:
            vals = sorted(by_wd[_dt.date.fromisoformat(d).weekday()])
            if len(vals) < 4 or d not in dd:
                continue
            n = len(vals)
            med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
            dev = 100.0 * (dd[d] - med) / med
            if abs(dev) > 100.0 * tol:
                out.append((d, dev))
        return out

    def in_progress(self, win: str) -> tuple[int, int]:
        """(allocated orders neither completed nor cancelled, demand)."""
        s = self.sums(self.dates(win))
        return s["ALLOCATED"] - s["COMPLETED"] - s["CADF"], s["DEMAND"]

    def cadf_unattributed(self, win: str) -> tuple[int, int]:
        """(CADF orders with no customer/partner/porter attribution, CADF orders)."""
        s = self.sums(self.dates(win))
        return (s["CADF"] - s["CADF_CUSTOMER"] - s["CADF_PARTNER"] - s["CADF_PORTER"],
                s["CADF"])
