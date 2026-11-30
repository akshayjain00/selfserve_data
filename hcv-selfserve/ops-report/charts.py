"""Charts for the ops report (D-030): inline SVG marks + HTML text, no JavaScript.

Every chart reads the same ``metrics.Cube`` the tables read, and every value it
shows is formatted by ``build_report.fmt``, so a chart cannot disagree with the
cell beside it. The tables stay on the page as the record and the accessible
twin of each chart.

Geometry: an SVG is a 1000 x 100 box stretched to its container
(``preserveAspectRatio="none"``) with non-scaling strokes, so lines stay 2px at
any width. All text is HTML positioned in % of the plot, so it never scales
with the SVG. Hover is the native SVG ``<title>`` / HTML ``title`` tooltip.
A blank value breaks the line; it is never drawn as zero.
"""

from __future__ import annotations

import datetime as _dt
import math

from metrics import META, UNUSUAL_TOL

# Dataviz reference hues blue / magenta / violet, an order validated on #fff
# (magenta is 2.69:1, so the bars carry a legend and the tables beside them).
# No green, red or orange: on this page those mean a good or bad change.
C_THIS, C_CADF, C_CBDF = "#2a78d6", "#e87ba4", "#6250d6"
C_BASE, C_OPEN, C_NODRV = "#9a988f", "#bdbab0", "#e2e0d8"

SPARK_KEYS = ["demand", "alloc_pct", "ff_pct", "eff_pct", "cadf_pct", "cbdf_pct",
              "revenue", "aov", "dap", "alloc_p50", "alloc_p90"]


def _br():
    import build_report as br      # late import: build_report imports this module
    return br


def _day(d: str) -> _dt.date:
    return _dt.date.fromisoformat(d)


# --------------------------------------------------------------------------
# Primitives
# --------------------------------------------------------------------------


def nice_ticks(lo: float, hi: float, n: int = 3) -> list[float]:
    """Round tick values covering [lo, hi]."""
    if hi <= lo:
        hi = lo + 1.0
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    start = math.floor(lo / step) * step
    out = [start]
    while out[-1] < hi - 1e-9:
        out.append(out[-1] + step)
    return out


def _y(v: float, lo: float, hi: float) -> float:
    return 100.0 - (v - lo) / (hi - lo) * 100.0


def _x(i: int, n: int) -> float:
    return (i + 0.5) / n * 1000.0


def line_path(vals: list, lo: float, hi: float) -> str:
    """SVG path through the non-blank values; a blank starts a new segment."""
    parts, pen = [], False
    for i, v in enumerate(vals):
        if v is None:
            pen = False
            continue
        parts.append(f"{'L' if pen else 'M'}{_x(i, len(vals)):.1f},{_y(v, lo, hi):.2f}")
        pen = True
    return " ".join(parts)


def _svg(body: str, cls: str = "plot") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 1000 100" preserveAspectRatio="none" '
            f'aria-hidden="true">{body}</svg>')


def _line(d: str, color: str, w: float = 2.0) -> str:
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" '
            f'stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>'
            if d else "")


def _bands(flags: list[bool]) -> str:
    """One shaded rect per run of flagged days."""
    n, out, i = len(flags), [], 0
    while i < n:
        if flags[i]:
            j = i
            while j + 1 < n and flags[j + 1]:
                j += 1
            out.append(f'<rect class="band" x="{i / n * 1000:.1f}" y="0" '
                       f'width="{(j - i + 1) / n * 1000:.1f}" height="100"/>')
            i = j + 1
        else:
            i += 1
    return "".join(out)


# --------------------------------------------------------------------------
# Unusual-demand runs
# --------------------------------------------------------------------------


def dip_runs(cube) -> list[list[tuple[str, float]]]:
    """Runs of consecutive month-to-date days flagged by ``Cube.unusual_days``,
    split where the direction (above / below usual) changes."""
    runs: list[list[tuple[str, float]]] = []
    for d, dev in cube.unusual_days(cube.dates("MTD")):
        last = runs[-1][-1] if runs else None
        if (last and (_day(d) - _day(last[0])).days == 1 and (dev < 0) == (last[1] < 0)):
            runs[-1].append((d, dev))
        else:
            runs.append([(d, dev)])
    return runs


def _span(run) -> str:
    a, b = _day(run[0][0]), _day(run[-1][0])
    if a == b:
        return a.strftime("%-d %b")
    return f"{a.day}–{b.strftime('%-d %b')}" if a.month == b.month else \
        f"{a.strftime('%-d %b')}–{b.strftime('%-d %b')}"


def _run_phrase(run) -> str:
    br = _br()
    neg = run[0][1] < 0
    mags = sorted(abs(v) for _, v in run)
    lo, hi = br.f_int(mags[0]), br.f_int(mags[-1])
    rng = f"{lo}%" if lo == hi else f"{lo}% to {hi}%"
    return f"{rng} {'below' if neg else 'above'}"


# --------------------------------------------------------------------------
# Month at a glance
# --------------------------------------------------------------------------


def _panel(key, cur, base, days, base_days, flags, labels_x, band_labels,
           base_flagged=frozenset(), provisional="") -> str:
    br = _br()
    vals = [v for v in cur + base if v is not None]
    if not vals:
        return ""
    lo, hi = (0.0, max(vals)) if key == "demand" else (min(vals), max(vals))
    ticks = nice_ticks(lo, hi)
    lo, hi = ticks[0], ticks[-1]
    n = len(days)
    grid = "".join(f'<line class="grid" x1="0" x2="1000" y1="{_y(t, lo, hi):.2f}" '
                   f'y2="{_y(t, lo, hi):.2f}" vector-effect="non-scaling-stroke"/>'
                   for t in ticks)
    hits = []
    for i, d in enumerate(days):
        tip = f"{_day(d).strftime('%a %d %b')}: {br.fmt(key, cur[i]) or 'no data'}"
        if i < len(base_days):
            if flags[i]:
                tip += " (unusual-demand day)"
            tip += (f" · last month ({_day(base_days[i]).strftime('%a %d %b')}): "
                    f"{br.fmt(key, base[i]) or 'no data'}")
            if base_days[i] in base_flagged:
                tip += " (unusual-demand day)"
        elif flags[i]:
            tip += " (unusual-demand day)"
        if i == n - 1 and provisional:
            tip += f" · {provisional}"
        hits.append(f'<rect class="hit" x="{i / n * 1000:.1f}" y="0" width="{1000 / n:.1f}" '
                    f'height="100"><title>{br.e(tip)}</title></rect>')
    body = (_bands(flags) + grid + _line(line_path(base + [None] * (n - len(base)), lo, hi),
                                         C_BASE, 1.5)
            + _line(line_path(cur, lo, hi), C_THIS) + "".join(hits))
    yl = "".join(f'<span style="top:{_y(t, lo, hi):.2f}%">{br.e(br.fmt(key, t))}</span>'
                 for t in ticks)
    bl = "".join(f'<span style="left:{left:.2f}%;transform:none;padding-left:3px">'
                 f'{br.e(t)}</span>' for left, t in band_labels)
    xl = "".join(f'<span style="left:{left:.2f}%'
                 + (';transform:translateX(-100%)' if left > 92 else '')
                 + f'">{br.e(t)}</span>' for left, t in labels_x)
    _, label, basis, _, _ = META[key]
    return (f'<div class="panel"><div class="ptitle">{br.e(label)}'
            f'<span class="basis">{br.e(basis)}, per day</span></div>'
            f'<div class="pbody"><div class="yax">{yl}</div><div class="parea">'
            f'<div class="blab">{bl}</div>{_svg(body)}<div class="xax">{xl}</div>'
            f'</div></div></div>')


def month_trend(cube) -> str:
    """Daily demand and fulfilment this month vs the same days last month,
    with the unusual-demand days shaded and the largest run named in the title."""
    br = _br()
    days, base_days = cube.dates("MTD"), cube.dates("LMTD")
    cells = {d: cube.cell(f"DAY|{d}") for d in days + base_days}
    flagged = {d for d, _ in cube.unusual_days(days)}
    base_flagged = {d for d, _ in cube.unusual_days(base_days)}
    flags = [d in flagged for d in days]
    n = len(days)
    runs = dip_runs(cube)
    band_labels = [(days.index(r[0][0]) / n * 100, _span(r)) for r in runs]
    step = 7 if n > 10 else 1
    labels_x = [(_x(i, n) / 10, _day(days[i]).strftime("%-d %b")) for i in range(0, n, step)]

    if runs:
        big = max(runs, key=lambda r: sum(abs(v) for _, v in r))
        verb = "fell" if big[0][1] < 0 else "rose"
        title = (f"Demand {verb} on {_span(big)}: {_run_phrase(big)} the usual level "
                 "for each weekday")
        others = [r for r in runs if r is not big]
        if others:
            title += "; " + "; ".join(f"{_span(r)} ran {_run_phrase(r)}" for r in others)
    else:
        title = "No day this month was unusual for its weekday"
    n_loaded = len(cube.daily_demand())
    panels = "".join(_panel(k, [cells[d][k] for d in days], [cells[d][k] for d in base_days],
                            days, base_days, flags, labels_x,
                            band_labels if k == "demand" else [], base_flagged,
                            _provisional(cube, k))
                     for k in ("demand", "ff_pct"))
    legend = (f'<div class="legend"><span><i style="background:{C_THIS}"></i>This month '
              f'({br.e(cube.m["labels"]["mtd"])})</span><span><i style="background:{C_BASE}">'
              f'</i>Last month, same days ({br.e(cube.m["labels"]["lmtd"])})</span>'
              f'<span><i class="sw-band"></i>Unusual-demand day</span></div>')
    return (f'<figure class="viz"><figcaption><b>{br.e(title)}.</b> '
            f'Shaded days are this month\'s days more than {br.f_int(100 * UNUSUAL_TOL)}% from the '
            f'median of the '
            f'same weekday across all {n_loaded} days loaded. Last month is lined up by date, '
            f'as in the comparisons, so its weekends fall on different days. '
            f'Hover a day for its values; the last 14 days are also tabled at the foot of '
            f'the page.</figcaption>{legend}{panels}</figure>')


def _provisional(cube, key) -> str:
    """Yesterday's fulfilment can still rise by the share of its orders open."""
    br = _br()
    if key not in br.MARGIN_KEYS:
        return ""
    mg = br.d1_margin(cube)
    return f"provisional: up to +{br.f_pct(mg)[:-1]}pp still open" if mg > 0 else ""


# Smallest y-span per unit, so a 1-second or 0.1pp wobble is not drawn full height
MIN_SPAN = {"time": 10.0, "pct": 2.0}

# --------------------------------------------------------------------------
# Last 14 days: small multiples
# --------------------------------------------------------------------------


def small_multiples(cube) -> str:
    br = _br()
    days = [d.isoformat() for d in cube.p.strip_days]
    cells = [cube.cell(f"DAY|{d}") for d in days]
    flagged = {d for d, _ in cube.unusual_days(days)}
    flags = [d in flagged for d in days]
    n, tiles = len(days), []
    for k in SPARK_KEYS:
        vals = [c[k] for c in cells]
        have = [v for v in vals if v is not None]
        _, label, basis, _, _ = META[k]
        if not have:
            continue
        lo, hi = min(have), max(have)
        span = max(hi - lo, MIN_SPAN.get(META[k][3], 0.0))
        if span == 0:
            span = 2.0
        mid = (hi + lo) / 2
        lo, hi = mid - span / 2, mid + span / 2
        pad = (hi - lo) * 0.12
        lo, hi = lo - pad, hi + pad
        last_i = max(i for i, v in enumerate(vals) if v is not None)
        tips = "".join(
            f'<rect class="hit" x="{i / n * 1000:.1f}" y="0" width="{1000 / n:.1f}" height="100">'
            f'<title>{br.e(_day(d).strftime("%a %d %b"))}: {br.e(br.fmt(k, vals[i]) or "no data")}'
            f'</title></rect>' for i, d in enumerate(days))
        prov = (f'<div class="prov">{br.e(_provisional(cube, k))}</div>'
                if days[last_i] == cube.p.analysis_end.isoformat() and _provisional(cube, k)
                else "")
        dot = (f'<i class="dot" style="left:{_x(last_i, n) / 10:.2f}%;'
               f'top:{_y(vals[last_i], lo, hi):.2f}%"></i>')
        tiles.append(
            f'<div class="tile"><div class="tl">{br.e(label)}<span class="basis">'
            f'{br.e(basis)}</span></div><div class="tv">{br.e(br.fmt(k, vals[last_i]))}'
            f'<span>{br.e(_day(days[last_i]).strftime("%a %d %b"))}</span></div>'
            f'<div class="spark">{_svg(_bands(flags) + _line(line_path(vals, lo, hi), C_THIS) + tips, "plot")}'
            f'{dot}</div><div class="tr">low {br.e(br.fmt(k, min(have)))} · high '
            f'{br.e(br.fmt(k, max(have)))}</div>{prov}</div>')
    return f'<div class="tiles">{"".join(tiles)}</div>'


# --------------------------------------------------------------------------
# Where demand went: part-to-whole per cut row
# --------------------------------------------------------------------------

OUTCOMES = [("Completed", C_THIS), ("Cancelled after driver found (CADF)", C_CADF),
            ("Cancelled before driver found (CBDF)", C_CBDF),
            ("Allocated, other status", C_OPEN), ("No driver, not cancelled", C_NODRV)]


def outcome_parts(s: dict) -> list[tuple[str, float]]:
    """Demand split into five parts, each by its own definition, that add up to
    it exactly: allocated orders are completed, CADF or still open; the rest
    are CBDF or neither (no driver and not cancelled)."""
    d, alloc = s.get("DEMAND") or 0, s.get("ALLOCATED") or 0
    comp, cadf, cbdf = s.get("COMPLETED") or 0, s.get("CADF") or 0, s.get("CBDF") or 0
    parts = [comp, cadf, cbdf, alloc - comp - cadf, d - alloc - cbdf]
    if min(parts) < 0:
        raise ValueError(f"outcome parts do not partition demand: {s}")
    return list(zip([o[0] for o in OUTCOMES], parts))


def outcome_bars(rows: list[tuple[str, dict, str]]) -> str:
    """``rows``: (label, sums, css class). A row with no demand draws no bar.
    Segment width is ``flex: n 1 0`` (zero basis), so it is proportional to the
    count; a label is absolutely positioned and never widens its segment.
    A row under ``MIN_N_CHANGE`` orders is drawn faded and marked."""
    br = _br()
    from metrics import MIN_N_CHANGE
    out = []
    for label, s, cls in rows:
        d = s.get("DEMAND") or 0
        if not d:
            out.append(f'<div class="ob {cls}"><div class="obl">{br.e(label)}</div>'
                       f'<div class="obb"></div><div class="obn"></div></div>')
            continue
        segs = []
        for (name, n), (_, color) in zip(outcome_parts(s), OUTCOMES):
            if not n:
                continue
            share = 100.0 * n / d
            txt = br.f_pct(share)
            lab = ("w8" if share >= 8 else "") if share < 14 else ("w14" if share < 30 else "w30")
            dark = ' style="color:#16202e"' if color == C_CADF else ""
            inner = f'<span class="{lab}"{dark}>{txt}</span>' if lab else ""
            segs.append(f'<i style="flex:{n} 1 0;background:{color}" title="{br.e(label)} · '
                        f'{br.e(name)}: {br.f_int(n)} order{"" if n == 1 else "s"} ({txt} of demand)">'
                        f'{inner}</i>')
        thin = d < MIN_N_CHANGE
        out.append(f'<div class="ob {cls}{" thin" if thin else ""}"><div class="obl">'
                   f'{br.e(label)}</div><div class="obb">{"".join(segs)}</div>'
                   f'<div class="obn">{br.f_int(d)}{"<small> n&lt;100</small>" if thin else ""}'
                   f'</div></div>')
    legend = "".join(f'<span><i style="background:{c}"></i>{br.e(n)}</span>' for n, c in OUTCOMES)
    return (f'<div class="obfig"><div class="legend">{legend}<span class="obnote">'
            f'right: orders placed</span></div>{"".join(out)}</div>')


def share_bar(share, top) -> str:
    """A bar inside a table cell, on a scale shared by the rows of that table."""
    if share is None or not top:
        return ""
    return f'<span class="cbar"><i style="width:{100.0 * share / top:.1f}%"></i></span>'
