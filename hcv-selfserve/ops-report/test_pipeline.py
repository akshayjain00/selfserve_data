#!/usr/bin/env python3
"""Pipeline tests (stdlib unittest). Run: python3 test_pipeline.py

Covers the checks the report depends on: like-for-like windows, export
validation (truncation, stale tag, fan-out, missing window), conservation of
sums across every cut, and blank-not-zero behaviour.
"""

from __future__ import annotations

import datetime as _dt
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import hcvlib  # noqa: E402
import install_exports as inst  # noqa: E402
import metrics  # noqa: E402
from hcvlib import Periods, SUM_KEYS  # noqa: E402


def mcp_json(cols: list[str], rows: list[list], num_rows: int | None = None) -> str:
    return json.dumps({"result_set": {
        "data": [[str(x) if x is not None else "" for x in r] for r in rows],
        "resultSetMetaData": {"numRows": len(rows) if num_rows is None else num_rows,
                              "rowType": [{"name": c} for c in cols]}}})


def manifest_for(p: Periods) -> dict:
    qs = hcvlib.queries_for(p)
    a, b = p.date_range()
    return {
        "analysis_end": p.analysis_end.isoformat(),
        "date_range": [a.isoformat(), b.isoformat()],
        "periods": p.period_keys(), "queries": list(qs), "labels": p.labels,
        "tags": {n: hcvlib.tag(n, p) for n in qs},
        "required_cols": {n: hcvlib.required_cols(n) for n in qs},
        "orders_chunks": {n: [x.isoformat(), y.isoformat()]
                          for n, (x, y) in hcvlib.orders_chunks(p).items()},
        "reasons_chunks": {n: [x.isoformat(), y.isoformat()]
                           for n, (x, y) in hcvlib.reasons_chunks(p).items()},
    }


def order_row(d, city, vm, ot, demand=10, completed=6, cadf=2, cbdf=2, rev=6000.0):
    # D CITY VM OT N_ROWS DEMAND ALLOCATED COMPLETED CADF cust partner porter CBDF SO MO
    # REVENUE CBDF_CUSTOMER CBDF_PORTER SURGE N_SURGED N_MULT FLAT_CUT N_FLAT_CUT
    return [d, city, vm, ot, demand, demand, completed + cadf, completed, cadf,
            1, 1, 0, cbdf, 1, cbdf - 1, rev, 1, 0, 300.0, 2, 3, 60.0, 1]


def synth(p: Periods, data: pathlib.Path) -> dict:
    """A complete, valid synthetic run written to ``data``."""
    m = manifest_for(p)
    ocols = hcvlib.required_cols("daily_orders_1")
    for name, (a, b) in hcvlib.orders_chunks(p).items():
        rows = []
        for i in range((b - a).days + 1):
            d = (a + _dt.timedelta(days=i)).isoformat()
            for city in ("1", "2"):
                for vm in ("9ft", "14ft", "17ft"):
                    for ot in ("SCHEDULE", "EXPRESS"):
                        rows.append(order_row(d, city, vm, ot, demand=10 + i % 3))
        (data / f"hcv_{name}.json").write_text(mcp_json(ocols + [m["tags"][name]], rows))
        # reasons that add up exactly to the CADF / CBDF of the order rows above
        rname, tot = name.replace("orders", "reasons"), {}
        for r in rows:
            tot[r[0]] = tot.get(r[0], [0, 0])
            tot[r[0]][0] += r[8]
            tot[r[0]][1] += r[12]
        rrows = []
        for d, (cadf, cbdf) in tot.items():
            rrows += [[d, "CADF", "customer", "Changed my mind", cadf - 5],
                      [d, "CADF", "partner", "Vehicle issue", 5],
                      [d, "CBDF", "none", "No cancel reason recorded", cbdf]]
        (data / f"hcv_{rname}.json").write_text(mcp_json(
            hcvlib.REQUIRED_COLS["daily_reasons"] + [m["tags"][rname]], rrows))
    a, b = p.date_range()
    drows = [[(a + _dt.timedelta(days=i)).isoformat(), c, vm, 5, 5]
             for i in range((b - a).days + 1) for c in ("1", "2") for vm in ("9ft", "14ft")]
    (data / "hcv_daily_dap.json").write_text(
        mcp_json(hcvlib.REQUIRED_COLS["daily_dap"] + [m["tags"]["daily_dap"]], drows))
    rrows = [[(a + _dt.timedelta(days=i)).isoformat(), c, 2.0 if c == "1" else 4.0, 10, 5.0]
             for i in range((b - a).days + 1) for c in ("1", "2")]
    (data / "hcv_daily_rain.json").write_text(
        mcp_json(hcvlib.REQUIRED_COLS["daily_rain"] + [m["tags"]["daily_rain"]], rrows))
    arows = []
    for per in p.period_keys():
        arows.append([per, "ALL", "ALL", None, 10 ** 6, 12, 60])   # full coverage
        for c, nm in (("1", "Mumbai"), ("2", "Delhi NCR")):
            arows.append([per, "CITY", c, nm, 10 ** 5, 10, 50])
        arows.append([per, "VM", "9ft", None, 5, 9, 40])      # below the sample floor
    (data / "hcv_period_alloc.json").write_text(
        mcp_json(hcvlib.REQUIRED_COLS["period_alloc"] + [m["tags"]["period_alloc"]], arows))
    (data / "manifest.json").write_text(json.dumps(m))
    return m


class TestPeriods(unittest.TestCase):
    def test_like_for_like_every_day_of_a_year(self):
        d = _dt.date(2026, 1, 1)
        for i in range(400):
            p = Periods(d + _dt.timedelta(days=i))
            ae = p.analysis_end
            n = lambda r: (r[1] - r[0]).days + 1  # noqa: E731
            self.assertEqual(n(p.wtd), n(p.lwtd), ae)
            self.assertEqual(p.wtd[0].weekday(), 0)
            self.assertEqual(p.lwtd[0], p.wtd[0] - _dt.timedelta(days=7))
            self.assertLessEqual(n(p.lmtd), n(p.mtd))            # clamped to shorter month
            self.assertEqual(p.lmtd[0].day, 1)
            if ae.day <= 28:
                self.assertEqual(n(p.mtd), n(p.lmtd), ae)
            self.assertEqual(len(p.strip_days), 14)
            self.assertEqual(p.strip_days[-1], ae)
            self.assertTrue(all(x.weekday() == ae.weekday() for x in p.sw_days))
            self.assertNotIn(ae, p.sw_days)

    def test_chunks_cover_the_range_exactly_once(self):
        p = Periods(_dt.date(2026, 11, 26))
        a, b = p.date_range()
        seen = []
        for x, y in hcvlib.orders_chunks(p).values():
            seen += [x + _dt.timedelta(days=i) for i in range((y - x).days + 1)]
        self.assertEqual(seen, [a + _dt.timedelta(days=i) for i in range((b - a).days + 1)])
        self.assertTrue(set(p.all_dates()) <= set(seen))


class TestInstaller(unittest.TestCase):
    def setUp(self):
        self.p = Periods(_dt.date(2026, 11, 26))
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.m = synth(self.p, self.tmp)

    def _orders(self, mutate=None, num_rows=None, tag=None):
        name = "daily_orders_1"
        j = json.loads((self.tmp / f"hcv_{name}.json").read_text())["result_set"]
        cols = [c["name"] for c in j["resultSetMetaData"]["rowType"]]
        rows = j["data"]
        if tag:
            cols[-1] = tag
        if mutate:
            mutate(cols, rows)
        return inst.validate(name, mcp_json(cols, rows, num_rows), self.m)[1]

    def test_valid_run_passes(self):
        for name in self.m["queries"]:
            rows, probs = inst.validate(
                name, (self.tmp / f"hcv_{name}.json").read_text(), self.m)
            self.assertEqual(probs, [], name)
            self.assertTrue(rows)

    def test_truncated_response_refused(self):
        self.assertTrue(any("numRows" in x for x in self._orders(num_rows=99999)))

    def test_stale_tag_refused(self):
        probs = self._orders(tag="TAG__daily_orders_1__2026-11-25")
        self.assertTrue(any("stale" in x for x in probs))

    def test_fan_out_refused(self):
        def m(cols, rows):
            rows[0][cols.index("N_ROWS")] = "999"
        self.assertTrue(any("fan-out" in x for x in self._orders(m)))

    def test_missing_day_refused(self):
        def m(cols, rows):
            d0 = rows[0][0]
            rows[:] = [r for r in rows if r[0] != d0]
        self.assertTrue(any("no rows" in x for x in self._orders(m)))

    def test_cbdf_split_must_add_up(self):
        def m(cols, rows):
            rows[0][cols.index("CBDF_SO")] = "0"
        self.assertTrue(any("CBDF_SO" in x for x in self._orders(m)))

    def test_missing_column_refused(self):
        def m(cols, rows):
            i = cols.index("REVENUE")
            cols.pop(i)
            for r in rows:
                r.pop(i)
        self.assertTrue(any("missing columns" in x for x in self._orders(m)))

    def test_missing_window_refused(self):
        j = json.loads((self.tmp / "hcv_period_alloc.json").read_text())["result_set"]
        cols = [c["name"] for c in j["resultSetMetaData"]["rowType"]]
        rows = [r for r in j["data"] if r[0] != "LMTD"]
        probs = inst.validate("period_alloc", mcp_json(cols, rows), self.m)[1]
        self.assertTrue(any("missing windows" in x for x in probs))

    def test_reasons_must_add_up_to_order_facts(self):
        o = hcvlib.load_export(self.tmp / "hcv_daily_orders_1.json")
        r = hcvlib.load_export(self.tmp / "hcv_daily_reasons_1.json")
        self.assertEqual(inst.cross_check(o, r), [])
        r[0] = dict(r[0], ORDERS=str(int(r[0]["ORDERS"]) + 1))
        self.assertTrue(inst.cross_check(o, r))
        self.assertTrue(inst.cross_check(o, r[3:]))          # a dropped day is caught too

    def test_garbage_refused(self):
        self.assertTrue(inst.validate("daily_dap", "not json", self.m)[1])
        self.assertTrue(inst.validate("daily_dap", mcp_json(["D"], []), self.m)[1])


class TestCube(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Periods(_dt.date(2026, 11, 26))
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        synth(cls.p, cls.tmp)
        cls.cube = metrics.Cube(cls.tmp)

    def test_every_cut_conserves_every_sum_in_every_window(self):
        c = self.cube
        for win in ("D1", "SW4", "WTD", "LWTD", "MTD", "LMTD"):
            total = c.sums(c.dates(win))
            self.assertGreater(total["DEMAND"], 0)
            for cut in ("CITY", "VM", "OT"):
                parts = [c.sums(c.dates(win), cut, k) for k in c.members(cut)]
                for key in SUM_KEYS:
                    self.assertAlmostEqual(sum(x[key] for x in parts), total[key],
                                           msg=f"{win} {cut} {key}")

    def test_all_rows_loaded(self):
        raw = sum(len(hcvlib.load_export(f))
                  for f in self.tmp.glob("hcv_daily_orders_*.json"))
        self.assertEqual(len(self.cube.orders), raw)

    def test_definitions(self):
        m = metrics.derive({"DEMAND": 200, "ALLOCATED": 150, "COMPLETED": 120, "CADF": 30,
                            "CADF_CUSTOMER": 20, "CADF_PARTNER": 6, "CADF_PORTER": 4,
                            "CBDF": 50, "CBDF_SO": 10, "CBDF_MO": 40, "REVENUE": 600000})
        self.assertEqual(m["alloc_pct"], 75.0)
        self.assertEqual(m["ff_pct"], 60.0)          # completed / demand
        self.assertEqual(m["cadf_pct"], 15.0)
        self.assertEqual(m["cbdf_pct"], 25.0)
        self.assertEqual(m["cbdf_so_pct"] + m["cbdf_mo_pct"], m["cbdf_pct"])
        self.assertEqual(m["aov"], 5000.0)           # revenue / completed

    def test_blank_is_not_zero(self):
        m = metrics.derive(dict.fromkeys(SUM_KEYS, 0))
        for k in ("demand", "ff_pct", "aov", "revenue", "cbdf_pct"):
            self.assertIsNone(m[k], k)
        self.assertEqual(metrics.delta("ff_pct", None, 50.0), (None, None))

    def test_sw4_is_a_per_day_mean(self):
        c = self.cube
        tot = c.sums(c.dates("SW4"))["DEMAND"]
        self.assertAlmostEqual(c.cell("SW4")["demand"], tot / 4)

    def test_percentile_sample_floor_and_dap_scope(self):
        c = self.cube
        self.assertIsNone(c.cell("MTD", "VM", "9ft")["alloc_p90"])     # n = 5 < 30
        self.assertEqual(c.cell("MTD", "CITY", "1")["alloc_p50"], 10)
        self.assertIsNone(c.cell("MTD", "OT", "SCHEDULE")["dap"])
        self.assertEqual(c.cell("MTD")["dap"], 20)                       # 2 cities x 2 vm x 5

    def test_unusual_day_is_flagged(self):
        c = metrics.Cube(self.tmp)
        d = c.dates("MTD")[5]
        for k in [k for k in c.orders if k[0] == d]:
            c.orders[k] = dict(c.orders[k], DEMAND=c.orders[k]["DEMAND"] * 0.3)
        self.assertEqual([x[0] for x in c.unusual_days(c.dates("MTD"))], [d])
        self.assertEqual(self.cube.unusual_days(self.cube.dates("MTD")), [])

    def test_in_progress_orders(self):
        ip, dem = self.cube.in_progress("D1")
        self.assertEqual(ip, 0)                     # synth: allocated = completed + cadf
        self.assertGreater(dem, 0)

    def test_cbdf_attribution_partitions_cbdf(self):
        m = self.cube.cell("MTD")
        self.assertAlmostEqual(
            m["cbdf_customer_pct"] + m["cbdf_porter_pct"] + m["cbdf_other_pct"], m["cbdf_pct"])

    def test_reason_counts_conserve(self):
        c = self.cube
        for win in ("D1", "WTD", "MTD", "LMTD"):
            s = c.sums(c.dates(win))
            self.assertAlmostEqual(sum(c.reason_counts(win).values()), s["CADF"] + s["CBDF"])

    def test_effective_fulfilment_and_outcome_switch(self):
        s = {"DEMAND": 200, "COMPLETED": 120, "CADF_CUSTOMER": 20, "CBDF_CUSTOMER": 30}
        self.assertEqual(metrics.outcome(s, "ff_pct"), 60.0)
        self.assertEqual(metrics.outcome(s, "eff_pct"), 80.0)       # 120 / (200 - 50)
        self.assertEqual(metrics.derive(s)["eff_pct"], 80.0)
        self.assertIsNone(metrics.outcome({"DEMAND": 0}, "eff_pct"))
        self.assertIn(metrics.DEFAULT_OUTCOME, metrics.OUTCOMES)

    def test_context_metrics(self):
        c = self.cube
        m = c.cell("MTD")
        s = c.sums(c.dates("MTD"))
        self.assertAlmostEqual(m["rain_mm"], 3.0)                    # mean of 2.0 and 4.0
        self.assertAlmostEqual(c.cell("MTD", "CITY", "1")["rain_mm"], 2.0)
        self.assertIsNone(c.cell("MTD", "VM", "9ft")["rain_mm"])
        self.assertAlmostEqual(m["demand_per_dap"], s["DEMAND"] / (20 * len(c.dates("MTD"))))
        self.assertIsNone(c.cell("MTD", "OT", "SCHEDULE")["demand_per_dap"])
        self.assertAlmostEqual(
            m["aov_ex_surge"] + m["surge_per_order"] - m["cut_per_order"], m["aov"])
        self.assertEqual(metrics.delta("rain_mm", 3.0, 1.0), (2.0, "mm"))

    def test_part_loaded_acceptance_times_blank_the_percentile(self):
        c = metrics.Cube(self.tmp)
        self.assertEqual(c.cell("MTD")["alloc_p50"], 12)
        c.alloc[("MTD", "ALL", "ALL")] = (40, 12, 60)        # 40 of thousands allocated
        self.assertIsNone(c.cell("MTD")["alloc_p50"])
        n, alloc = c.alloc_coverage("MTD")
        self.assertLess(n / alloc, metrics.ALLOC_COV_MIN)

    def test_dap_comparison_uses_the_same_days_on_both_sides(self):
        c = metrics.Cube(self.tmp)
        last = c.dates("WTD")[-1]
        c.dap_days.discard(last)
        c.dap = {k: v for k, v in c.dap.items() if k[0] != last}
        n = len(c.dates("WTD"))
        self.assertEqual(len(c.covered("WTD", c.dap_days)), n - 1)
        self.assertEqual(len(c.covered("LWTD", c.dap_days)), n - 1)    # partner cut too
        self.assertEqual(c.covered("LWTD", c.dap_days), c.dates("LWTD")[:-1])

    def test_thin_rows_show_no_change(self):
        import build_report as br
        cur = dict.fromkeys([k for k, _ in br.CUT_COLS], 1.0)
        thin = br._cut_row("x", dict(cur, demand=5), dict(cur, demand=500))
        full = br._cut_row("x", dict(cur, demand=500), dict(cur, demand=400))
        self.assertNotIn("%", thin.split("</td>")[2])
        self.assertIn("+25.0%", full)

    def test_deltas(self):
        self.assertEqual(metrics.delta("ff_pct", 60.0, 57.5), (2.5, "pp"))
        self.assertEqual(metrics.delta("demand", 110, 100), (10.0, "%"))
        self.assertEqual(metrics.delta("alloc_p90", 50, 60), (-10, "s"))


class TestFormat(unittest.TestCase):
    def test_formatters(self):
        import build_report as br
        self.assertEqual(br.f_int(1234567), "12,34,567")
        self.assertEqual(br.f_int(999), "999")
        self.assertEqual(br.f_money(123456789), "₹12.35 Cr")
        self.assertEqual(br.f_money(250000), "₹2.50 L")
        self.assertEqual(br.f_time(59.4), "59s")
        self.assertEqual(br.f_time(125), "2m 05s")
        self.assertEqual(br.f_pct(57.25), "57.3%")           # half rounds up
        self.assertEqual(br.fmt("ff_pct", None), "")
        self.assertEqual(br.f_delta(-0.25, "pp"), "−0.3pp")
        self.assertEqual(br.f_delta(0.0, "%"), "0.0%")
        self.assertEqual(br.f_delta(-3.6, "rs"), "−₹4")
        self.assertEqual(br.d_cls("ff_pct", -0.3, "pp", margin=0.4), "flat")
        self.assertEqual(br.d_cls("ff_pct", -0.5, "pp", margin=0.4), "neg")


class TestCharts(unittest.TestCase):
    """Charts are drawn from the same cube as the tables (D-030): a mark's
    value is the cube's value, a blank is a gap, the page carries no script."""

    @classmethod
    def setUpClass(cls):
        cls.p = Periods(_dt.date(2026, 11, 26))
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        synth(cls.p, cls.tmp)
        cls.cube = metrics.Cube(cls.tmp)

    def test_outcome_parts_add_up_to_demand(self):
        import charts
        c = self.cube
        for win in ("D1", "WTD", "MTD"):
            for cut, k in [("ALL", None)] + [(cut, k) for cut in ("VM", "OT", "CITY")
                                             for k in c.members(cut)]:
                s = c.sums(c.dates(win), cut, k)
                parts = charts.outcome_parts(s)
                self.assertEqual(sum(n for _, n in parts), s["DEMAND"], f"{win} {cut} {k}")
                self.assertTrue(all(n >= 0 for _, n in parts))
        with self.assertRaises(ValueError):           # parts larger than demand are refused
            charts.outcome_parts({"DEMAND": 10, "ALLOCATED": 10, "COMPLETED": 8, "CADF": 2,
                                  "CBDF": 1})

    def test_each_outcome_part_matches_its_own_definition(self):
        # blind check F1: a residual must not carry a narrower label than it holds
        import charts
        parts = dict(charts.outcome_parts({"DEMAND": 100, "ALLOCATED": 80, "COMPLETED": 50,
                                           "CADF": 20, "CBDF": 15}))
        self.assertEqual(parts["Completed"], 50)
        self.assertEqual(parts["Allocated, not yet closed"], 10)        # 80 - 50 - 20
        self.assertEqual(parts["No driver, not cancelled"], 5)          # 100 - 80 - 15
        self.assertEqual(sum(parts.values()), 100)

    def test_blank_is_a_gap_not_zero(self):
        import charts
        d = charts.line_path([1.0, None, 3.0, 4.0], 0.0, 4.0)
        self.assertEqual(d.count("M"), 2)              # the line breaks at the blank
        self.assertEqual(charts.line_path([None, None], 0.0, 1.0), "")

    def test_mark_titles_carry_the_table_values(self):
        import build_report as br
        import charts
        c = self.cube
        html = charts.month_trend(c)
        for d in c.dates("MTD"):
            v = c.cell(f"DAY|{d}")["demand"]
            self.assertIn(br.fmt("demand", v), html)
        strip = charts.small_multiples(c)
        last = c.cell(f"DAY|{c.p.strip_days[-1].isoformat()}")
        for k in charts.SPARK_KEYS:
            if last[k] is not None:
                self.assertIn(br.fmt(k, last[k]), strip)

    def test_dip_runs_group_consecutive_flagged_days(self):
        import charts
        c = metrics.Cube(self.tmp)
        ds = c.dates("MTD")[5:8]
        for k in [k for k in c.orders if k[0] in ds]:
            c.orders[k] = dict(c.orders[k], DEMAND=c.orders[k]["DEMAND"] * 0.3)
        runs = charts.dip_runs(c)
        self.assertEqual(len(runs), 1)
        self.assertEqual([x[0] for x in runs[0]], ds)
        self.assertEqual(charts.dip_runs(self.cube), [])

    def test_page_has_charts_and_no_script(self):
        import build_report as br
        install = {"exports": {}, "installed_at": "test"}
        page = br.build(self.cube, install, "draft")
        self.assertNotIn("<script", page)
        self.assertGreaterEqual(page.count("<svg"), 3)
        self.assertNotIn(">None<", page)
        self.assertNotIn("nan<", page)


if __name__ == "__main__":
    unittest.main(verbosity=1)
