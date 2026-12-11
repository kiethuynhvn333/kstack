#!/usr/bin/env python3
"""Quick chart: one small JSON spec in, one PNG out, in the growth-visualization look.

Usage:
    python3 quick_chart.py spec.json out.png [--dark]
    python3 quick_chart.py - out.png < spec.json

The model writes only the spec (the numbers and a title). This script draws the chart, runs the
checks for its chart type, prints them, and writes them under the chart. Needs matplotlib.

Exit codes: 0 drawn (printed lines start OK, NOTE or WARN; every WARN needs a word to the user),
2 bad spec, 3 refused (a number that cannot be right, e.g. a rate above 100%).

SPEC (all types)
  "chart":    "trend" | "correlation" | "funnel" | "waterfall" | "contribution"
  "title":    the answer in plain words, e.g. "Leads grew 18% from Jan to Jun"
  "note":     optional: what is measured, units, what is left out
  "unit":     "int" (default) | "money" | "percent" (values as 0-1 fractions) | "number"
  "currency": "$" (default) symbol put before money
  "people":   true when the values count people (users, buyers, signups): they overlap across
              sources, so parts are never added up as unique people

trend         "x": ["Jan", ...], "series": [{"name", "values": [...]}], "partialLast": false,
              "days": [31, 28, ...] days of data per period: with partialLast, the chart is drawn
              per day so a half month is not shown as a drop ("perDay": true forces it),
              "style": "line" (default) | "bars"
correlation   "points": [{"label", "x", "y"}], "xName", "yName", "xUnit", "yUnit",
              "overTime": true when the points are periods in time order
funnel        "steps": [{"name", "value"}], "samePeople": true
waterfall     "start": {"name", "value"}, "end": {"name", "value"},
              "parts": [{"name", "value": signed change}], "good": "up" (default) | "down"
contribution  one moment:  "parts": [{"name", "value"}], "total": optional, "unlinked": optional name
              over time:   "x": [...], "series": [{"name", "values": [...]}], "total": optional list
"""
import json
import math
import os
import sys

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import FancyBboxPatch
except ImportError:  # pragma: no cover
    sys.stderr.write("matplotlib is not installed. Install it (pip install matplotlib) or use the "
                     "text chart in references/quick-chart.md.\n")
    sys.exit(4)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

# Tokens from references/ui-spec.md
LIGHT = dict(bg="#ffffff", fg="#1c1c1a", muted="#6a6964", line="#e3e2dd", grid="#ecebe6",
             axis="#c8c7c1", ref="#8c8b85", ok="#1d7a4c", bad="#b42318", warn="#9a6700",
             smuted="#bdbcb5",
             series=["#2f6fd6", "#d9822b", "#7a5bd6", "#1f9e89", "#c94f7c", "#8a9a2b", "#4aa3c9", "#a0522d"])
DARK = dict(bg="#222220", fg="#ecebe6", muted="#a4a39d", line="#353532", grid="#2c2c2a",
            axis="#4b4b47", ref="#8c8b85", ok="#5cc48e", bad="#f4776b", warn="#e3b252",
            smuted="#5b5a55",
            series=["#6f9ff2", "#f2a65e", "#a68ef2", "#4fcab3", "#e883aa", "#b6c75d", "#80c7e8", "#d48a64"])


class Refuse(Exception):
    pass


class BadSpec(Exception):
    pass


# ---------- fonts ----------
FONT_URL = "https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/assets/fonts/"


def _fetch_fonts():
    """Skill used from a link: get the fonts once, quietly. Without internet, system fonts are used."""
    names = ("IBMPlexSans-Regular.ttf", "IBMPlexSans-Medium.ttf", "SourceSerif4-Regular.ttf")
    if all(os.path.exists(os.path.join(FONT_DIR, n)) for n in names):
        return
    try:
        import urllib.request
        os.makedirs(FONT_DIR, exist_ok=True)
        for n in names:
            path = os.path.join(FONT_DIR, n)
            if not os.path.exists(path):
                with urllib.request.urlopen(FONT_URL + n, timeout=5) as r:
                    data = r.read()
                with open(path + ".part", "wb") as f:
                    f.write(data)
                os.replace(path + ".part", path)
    except Exception:
        pass


_fetch_fonts()


def _font(name, fallback_family, weight="normal"):
    path = os.path.join(FONT_DIR, name)
    if os.path.exists(path):
        return font_manager.FontProperties(fname=path)
    return font_manager.FontProperties(family=fallback_family, weight=weight)


SANS = _font("IBMPlexSans-Regular.ttf", "sans-serif")
SANS_MED = _font("IBMPlexSans-Medium.ttf", "sans-serif", "medium")
SERIF = _font("SourceSerif4-Regular.ttf", "serif")


# ---------- numbers ----------
def fmt(v, unit, cur="$", signed=False):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "—"
    sign = ""
    if signed:
        sign = "+" if v > 0 else ("−" if v < 0 else "")
        v = abs(v)
    elif v < 0:
        sign, v = "−", -v
    if unit == "percent":
        return f"{sign}{v * 100:.1f}%"
    if unit == "money":
        if v >= 1e9:
            return f"{sign}{cur}{v / 1e9:.2f}B"
        if v >= 1e6:
            return f"{sign}{cur}{v / 1e6:.2f}M"
        if v < 100 and v != int(v):
            return f"{sign}{cur}{v:,.2f}"
        return f"{sign}{cur}{v:,.0f}"
    if unit == "number":
        return f"{sign}{v:,.2f}" if v != int(v) else f"{sign}{v:,.0f}"
    if abs(v) >= 1e6:
        return f"{sign}{v / 1e6:.2f}M"
    return f"{sign}{v:,.0f}"


def tick_fmt(unit, cur):
    def f(v, _pos=None):
        if unit == "percent":
            return f"{v * 100:.0f}%"
        a = abs(v)
        p = cur if unit == "money" else ""
        s = "−" if v < 0 else ""
        if a >= 1e9:
            return f"{s}{p}{a / 1e9:g}B"
        if a >= 1e6:
            return f"{s}{p}{a / 1e6:g}M"
        if a >= 1e4:
            return f"{s}{p}{a / 1e3:g}K"
        return f"{s}{p}{a:,.0f}" if a == int(a) else f"{s}{p}{a:,.1f}"
    return f


def pearson(xs, ys):
    n = len(xs)
    if n < 3:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx == 0 or syy == 0:
        return None
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / math.sqrt(sxx * syy)


def num(v, where):
    if v is None:
        return None
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise BadSpec(f"{where}: '{v}' is not a number")
    return float(v)


def check_percent(values, unit, where):
    if unit != "percent":
        return
    for v in values:
        if v is not None and (v > 1.0 + 1e-9 or v < 0):
            raise Refuse(f"{where}: {v * 100:.1f}% is not between 0 and 100%. A rate above 100% "
                         "is a bug: fix how it is counted (or give rates as 0-1 fractions), then redraw.")


# ---------- drawing helpers ----------
def new_fig(t, rows_of_checks):
    fig = plt.figure(figsize=(7.2, 4.2 + 0.18 * max(0, rows_of_checks - 1)), dpi=200)
    fig.patch.set_facecolor(t["bg"])
    return fig


def style_axes(ax, t, unit, cur, xgrid=False, ygrid=True):
    ax.set_facecolor(t["bg"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(t["axis"])
    ax.tick_params(colors=t["muted"], length=0, labelsize=8.5, pad=6)
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(SANS)
        lab.set_fontsize(8.5)
    if ygrid:
        ax.yaxis.grid(True, color=t["grid"], linewidth=0.8)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(tick_fmt(unit, cur)))
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=4, min_n_ticks=3))
    if xgrid:
        ax.xaxis.grid(True, color=t["grid"], linewidth=0.8)
    ax.set_axisbelow(True)


def top_on_tick(ax):
    """Extend the y-axis to the next tick above the data, so the top gridline is drawn."""
    lo, hi = ax.get_ylim()
    ticks = [t for t in ax.get_yticks()]
    above = [t for t in ticks if t >= hi - 1e-9]
    if len(ticks) >= 2 and not any(abs(t - hi) < 1e-9 for t in ticks):
        step = ticks[1] - ticks[0]
        nxt = min(above) if above else ticks[-1] + step
        ax.set_ylim(lo, nxt)


def fix_ticklabel_fonts(ax):
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(SANS)
        lab.set_fontsize(8.5)


def layout(fig, spec, checks):
    """Size the figure and place the chart once every check line is known, so nothing overlaps."""
    n = max(1, len(checks))
    w, _ = fig.get_size_inches()
    h = 4.2 + 0.2 * (n - 1)
    fig.set_size_inches(w, h)
    foot = (0.32 + 0.2 * n) / h          # inches for x labels + check lines
    head = (0.75 if spec.get("note") else 0.6) / h
    for ax in fig.axes:
        x0, _, wd, _ = ax.get_position().bounds
        ax.set_position([x0, foot + 0.06, wd, 1 - head - foot - 0.12])


def header_footer(fig, t, spec, checks):
    fig.text(0.04, 0.955, spec.get("title", ""), fontproperties=SERIF, fontsize=15, color=t["fg"],
             va="top", ha="left")
    if spec.get("note"):
        fig.text(0.04, 0.885, spec["note"], fontproperties=SANS, fontsize=8.5, color=t["muted"],
                 va="top", ha="left", wrap=True)
    h = fig.get_size_inches()[1]
    step = 0.2 / h
    y = 0.03 + step * (len(checks) - 1)
    for level, text in checks:
        mark, col = {"ok": ("✓", t["ok"]), "info": ("·", t["muted"])}.get(level, ("!", t["warn"]))
        fig.text(0.04, y, f"{mark}  {text}", fontproperties=SANS, fontsize=7.5, color=col,
                 va="bottom", ha="left")
        y -= step


def end_labels(ax, t, xs_last, items, unit, cur, fig):
    """Place 'Name value' labels at line ends, pushed apart so they never overlap."""
    if not items:
        return
    lo, hi = ax.get_ylim()
    span = hi - lo or 1
    gap = span * 0.075
    items = sorted(items, key=lambda d: d[1])
    pos = [y for _, y, _ in items]
    for i in range(1, len(pos)):
        if pos[i] - pos[i - 1] < gap:
            pos[i] = pos[i - 1] + gap
    over = pos[-1] - hi
    if over > 0:
        pos = [p - over for p in pos]
    for (name, y, col), p in zip(items, pos):
        ax.annotate(f"{name} {fmt(y, unit, cur)}", xy=(xs_last, y), xytext=(xs_last + 0.15, p),
                    textcoords="data", fontproperties=SANS, fontsize=8, color=col, va="center",
                    ha="left", annotation_clip=False)


# ---------- chart types ----------
def draw_trend(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    x = spec.get("x") or []
    series = spec.get("series") or []
    if not x or not series:
        raise BadSpec("trend needs 'x' and 'series'")
    for s in series:
        if len(s.get("values", [])) != len(x):
            raise BadSpec(f"series '{s.get('name')}' has {len(s.get('values', []))} values for {len(x)} periods")
        s["values"] = [num(v, s.get("name")) for v in s["values"]]
        check_percent(s["values"], unit, s.get("name"))
    if len(series) > 8:
        checks.append(("warn", f"{len(series)} lines: only the first 8 get their own color; consider fewer"))
    partial = bool(spec.get("partialLast"))
    days = spec.get("days")
    if days is not None and (len(days) != len(x) or any(not isinstance(d, (int, float)) or d <= 0 for d in days)):
        raise BadSpec("'days' needs one positive number per period (days of data in each period)")
    per_day = bool(days) and (partial or spec.get("perDay")) and unit != "percent" and not spec.get("rate")
    if per_day:  # draw per day, so a short period is compared fairly and the picture tells the truth
        for s in series:
            s["values"] = [None if v is None else v / d for v, d in zip(s["values"], days)]
        if partial:
            tot = [sum(s["values"][i] or 0 for s in series) for i in range(len(x))]
            ch = (tot[-1] / tot[-2] - 1) if len(x) > 1 and tot[-2] else None
            chtxt = f" ({fmt(ch, 'percent', signed=True)} per day vs {x[-2]})" if ch is not None else ""
            checks.append(("info", f"Shown per day: {x[-1]} has only {days[-1]:g} days of data{chtxt}"))
    elif partial:
        checks.append(("warn", f"{x[-1]} is a partial period: its total is not comparable to full periods; "
                               "add 'days' to draw it per day"))
    if spec.get("people") and len(series) > 1 and any(s["name"].lower() in ("total", "all") for s in series):
        checks.append(("warn", "People overlap across sources: the total line must come from raw data, not a sum of the lines"))
    if any(v is None for s in series for v in s["values"]):
        checks.append(("warn", "Some periods have no value: shown as gaps, not as 0"))
    if not any(c[0] == "warn" for c in checks):
        checks.append(("ok", f"{len(x)} periods, {len(series)} series, no gaps; partial periods handled"))

    fig = new_fig(t, len(checks))
    ax = fig.add_axes([0.08, 0.13 + 0.04 * (len(checks) - 1), 0.74 if len(series) > 1 else 0.86, 0.66 - 0.04 * (len(checks) - 1)])
    style_axes(ax, t, unit, cur)
    idx = list(range(len(x)))
    style = spec.get("style", "line")
    if style == "bars" and len(series) == 1:
        vals = series[0]["values"]
        cols = [t["series"][0]] * len(x)
        bars = ax.bar(idx, [v or 0 for v in vals], width=0.5, color=cols, zorder=2)
        if partial and not per_day:
            bars[-1].set_alpha(0.45)
        for i, v in enumerate(vals):
            ax.text(i, (v or 0), fmt(v, unit, cur), ha="center", va="bottom", fontproperties=SANS,
                    fontsize=8, color=t["fg"])
    else:
        labels = []
        for k, s in enumerate(series):
            col = t["series"][k % 8] if k < 8 else t["smuted"]
            if s.get("muted") or s["name"].lower() in ("not linked", "other"):
                col = t["smuted"]
            vals = s["values"]
            ys = [v if v is not None else float("nan") for v in vals]
            if partial and not per_day and len(ys) >= 2:
                ax.plot(idx[:-1], ys[:-1], color=col, lw=2, solid_capstyle="round", zorder=3)
                ax.plot(idx[-2:], ys[-2:], color=col, lw=2, ls=(0, (2, 2)), zorder=3)
            else:
                ax.plot(idx, ys, color=col, lw=2, solid_capstyle="round", solid_joinstyle="round", zorder=3)
            ax.scatter(idx, ys, s=10, color=col, zorder=4)
            last = next((v for v in reversed(vals) if v is not None), None)
            if last is not None:
                labels.append((s["name"], last, col))
        ax.set_ylim(bottom=0 if unit in ("int", "money", "percent") and all(
            v is None or v >= 0 for s in series for v in s["values"]) else None)
        ax.set_xlim(-0.3, len(x) - 0.7)
        if len(series) > 1:
            end_labels(ax, t, len(x) - 1, labels, unit, cur, fig)
        else:
            name, last, col = labels[0]
            ax.annotate(fmt(last, unit, cur), xy=(len(x) - 1, last), xytext=(0, 8),
                        textcoords="offset points", ha="center", fontproperties=SANS, fontsize=8, color=col)
    ax.set_ylim(bottom=0) if style == "bars" else None
    top_on_tick(ax)
    xl = list(x)
    if partial:
        xl[-1] = f"{xl[-1]} ({days[-1]:g} days)" if days else f"{xl[-1]} (partial)"
    ax.set_xticks(idx)
    ax.set_xticklabels(xl)
    fix_ticklabel_fonts(ax)
    return fig


def draw_correlation(spec, t, checks):
    pts = spec.get("points") or []
    if len(pts) < 3:
        raise BadSpec("correlation needs at least 3 points")
    xu, yu, cur = spec.get("xUnit", "int"), spec.get("yUnit", "int"), spec.get("currency", "$")
    xs = [num(p["x"], p.get("label")) for p in pts]
    ys = [num(p["y"], p.get("label")) for p in pts]
    check_percent(xs, xu, spec.get("xName", "x"))
    check_percent(ys, yu, spec.get("yName", "y"))
    r = pearson(xs, ys)
    n = len(pts)
    rtxt = f"r = {r:.2f}" if r is not None else "r not defined (a value never changes)"
    if n < 8:
        checks.append(("warn", f"Only {n} points: {rtxt} can be luck; treat it as a hint, not a finding"))
    if spec.get("overTime") and n >= 4:
        dx = [b - a for a, b in zip(xs, xs[1:])]
        dy = [b - a for a, b in zip(ys, ys[1:])]
        rd = pearson(dx, dy)
        if r is not None and abs(r) >= 0.6 and (rd is None or abs(rd) < abs(r) - 0.3):
            rdt = f"{rd:.2f}" if rd is not None else "not defined"
            checks.append(("warn", f"Both move with time: {rtxt} on levels but r = {rdt} on period-to-period "
                                   "changes. The link may just be time"))
        else:
            rdt = f"{rd:.2f}" if rd is not None else "not defined"
            checks.append(("ok", f"{rtxt}; on period-to-period changes r = {rdt}"))
    elif n >= 8:
        checks.append(("ok", f"{rtxt} over {n} points"))
    checks.append(("info", "A link is not a cause: other things may move both"))

    fig = new_fig(t, len(checks))
    off = 0.04 * (len(checks) - 1)
    ax = fig.add_axes([0.1, 0.17 + off, 0.84, 0.62 - off])
    style_axes(ax, t, yu, cur, xgrid=True)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(tick_fmt(xu, cur)))
    ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=5))
    ax.scatter(xs, ys, s=28, color=t["series"][0], zorder=3, edgecolors=t["bg"], linewidths=0.8)
    if spec.get("overTime"):
        ax.plot(xs, ys, color=t["series"][0], lw=0.8, alpha=0.35, zorder=2)
    for p, xv, yv in zip(pts, xs, ys):
        ax.annotate(str(p.get("label", "")), (xv, yv), xytext=(5, 4), textcoords="offset points",
                    fontproperties=SANS, fontsize=7.5, color=t["muted"])
    ax.set_xlim(left=0 if min(xs) >= 0 else None, right=max(xs) * 1.08 if max(xs) > 0 else None)
    ax.set_ylim(bottom=0 if min(ys) >= 0 else None, top=max(ys) * 1.1 if max(ys) > 0 else None)
    ax.set_xlabel(spec.get("xName", ""), fontproperties=SANS, fontsize=8.5, color=t["muted"])
    ax.set_ylabel(spec.get("yName", ""), fontproperties=SANS, fontsize=8.5, color=t["muted"])
    fix_ticklabel_fonts(ax)
    return fig


def draw_funnel(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    steps = spec.get("steps") or []
    if len(steps) < 2:
        raise BadSpec("funnel needs at least 2 steps")
    vals = [num(s["value"], s.get("name")) for s in steps]
    if spec.get("samePeople") is False:
        checks.append(("warn", "Steps do not count the same people: this is not a real funnel; "
                               "show bars side by side instead"))
    grew = [steps[i]["name"] for i in range(1, len(steps)) if vals[i] is not None and vals[i - 1] is not None and vals[i] > vals[i - 1]]
    if grew:
        checks.append(("warn", f"{', '.join(grew)} is bigger than the step before: steps mix people, "
                               "units or periods. Fix before trusting the drop-offs"))
    keep = [None] + [(vals[i] / vals[i - 1]) if vals[i - 1] else None for i in range(1, len(vals))]
    loss = [None] + [(1 - k) if k is not None else None for k in keep[1:]]
    worst = max(range(1, len(vals)), key=lambda i: loss[i] if loss[i] is not None else -1)
    if not grew and spec.get("samePeople") is not False:
        overall = vals[-1] / vals[0] if vals[0] else None
        checks.append(("ok", f"Each step is smaller than the one before; {fmt(overall, 'percent')} "
                             f"of {steps[0]['name']} reach {steps[-1]['name']}"))

    fig = new_fig(t, len(checks))
    off = 0.04 * (len(checks) - 1)
    ax = fig.add_axes([0.25, 0.13 + off, 0.58, 0.66 - off])
    ax.set_facecolor(t["bg"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([])
    ys = list(range(len(steps)))[::-1]
    top = max(v for v in vals if v is not None) or 1
    for i, (s, v, y) in enumerate(zip(steps, vals, ys)):
        col = t["series"][0]
        if i == worst and loss[worst] and loss[worst] > 0:
            col = t["bad"]
        ax.barh(y, v or 0, height=0.55, color=col, zorder=2)
        lab = fmt(v, unit, cur)
        if keep[i] is not None:
            lab += f"   {fmt(keep[i], 'percent')} kept"
        ax.text((v or 0) + top * 0.015, y, lab, va="center", ha="left", fontproperties=SANS,
                fontsize=8.5, color=t["bad"] if (i == worst and col == t["bad"]) else t["fg"])
    ax.set_yticks(ys)
    ax.set_yticklabels([s["name"] for s in steps])
    ax.tick_params(length=0, colors=t["fg"], pad=8)
    fix_ticklabel_fonts(ax)
    for lab in ax.get_yticklabels():
        lab.set_color(t["fg"])
        lab.set_fontsize(9)
    ax.set_xlim(0, top * 1.35)
    return fig


def draw_waterfall(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    start, end = spec.get("start"), spec.get("end")
    parts = [dict(p) for p in (spec.get("parts") or [])]
    if not start or not end or not parts:
        raise BadSpec("waterfall needs 'start', 'end' and 'parts'")
    sv, ev = num(start["value"], start.get("name")), num(end["value"], end.get("name"))
    for p in parts:
        p["value"] = num(p["value"], p.get("name"))
    if spec.get("people"):
        checks.append(("warn", "People overlap across sources: source changes may not add up to the "
                               "change in unique people"))
    gap = ev - sv - sum(p["value"] for p in parts)
    tol = max(abs(ev), abs(sv), 1) * 0.005
    if abs(gap) > tol:
        parts.append({"name": "Not explained", "value": gap, "unexplained": True})
        checks.append(("warn", f"Parts explain {fmt(ev - sv - gap, unit, cur, True)} of the "
                               f"{fmt(ev - sv, unit, cur, True)} change: the rest ({fmt(gap, unit, cur, True)}) "
                               "is shown as 'Not explained', not hidden"))
    else:
        checks.append(("ok", f"Parts add up to the change ({fmt(ev - sv, unit, cur, True)})"))
    good_up = spec.get("good", "up") != "down"

    fig = new_fig(t, len(checks))
    off = 0.04 * (len(checks) - 1)
    ax = fig.add_axes([0.08, 0.15 + off, 0.88, 0.64 - off])
    style_axes(ax, t, unit, cur)
    names = [start["name"]] + [p["name"] for p in parts] + [end["name"]]
    run = sv
    ax.bar(0, sv, width=0.6, color=t["ref"], zorder=2)
    ax.text(0, sv, fmt(sv, unit, cur), ha="center", va="bottom", fontproperties=SANS, fontsize=8, color=t["fg"])
    for i, p in enumerate(parts, start=1):
        v = p["value"]
        lo = run if v >= 0 else run + v
        if p.get("unexplained"):
            col = t["smuted"]
        else:
            col = t["ok"] if ((v >= 0) == good_up) else t["bad"]
        ax.bar(i, abs(v), bottom=lo, width=0.6, color=col, zorder=2)
        ax.plot([i - 1 + 0.3, i - 0.3], [run, run], color=t["axis"], lw=0.8, zorder=1)
        ax.text(i, lo + abs(v), fmt(v, unit, cur, signed=True), ha="center", va="bottom",
                fontproperties=SANS, fontsize=8, color=t["fg"])
        run += v
    k = len(parts) + 1
    ax.plot([k - 1 + 0.3, k - 0.3], [run, run], color=t["axis"], lw=0.8, zorder=1)
    ax.bar(k, ev, width=0.6, color=t["ref"], zorder=2)
    ax.text(k, ev, fmt(ev, unit, cur), ha="center", va="bottom", fontproperties=SANS, fontsize=8, color=t["fg"])
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names)
    lows = [0, sv, ev]
    r2 = sv
    for p in parts:
        r2 += p["value"]
        lows.append(r2)
    lo_run, hi_run = min(lows[1:]), max(lows[1:])
    if min(lows) >= 0 and (hi_run - lo_run) >= 0.25 * hi_run:
        ax.set_ylim(bottom=0)
    else:  # changes are small next to the totals: zoom in, and say so
        pad = (hi_run - lo_run) * 0.35 or abs(hi_run) * 0.05
        step = 10 ** math.floor(math.log10(pad)) if pad > 0 else 1
        bottom = math.floor((lo_run - pad) / step) * step
        ax.set_ylim(bottom, hi_run + pad)
        checks.append(("info", f"The axis starts at {tick_fmt(unit, cur)(bottom)}, not 0, so the changes are visible"))
    fix_ticklabel_fonts(ax)
    if len(names) > 7:
        for lab in ax.get_xticklabels():
            lab.set_rotation(25)
            lab.set_ha("right")
    return fig


def draw_contribution(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    people = bool(spec.get("people"))
    unl = (spec.get("unlinked") or "Not linked").lower()

    if spec.get("x"):  # over time: stacked bars
        x, series = spec["x"], [dict(s) for s in spec.get("series") or []]
        for s in series:
            if len(s.get("values", [])) != len(x):
                raise BadSpec(f"series '{s.get('name')}' has the wrong number of values")
            s["values"] = [num(v, s.get("name")) or 0 for v in s["values"]]
            check_percent(s["values"], unit, s.get("name"))
        if unit == "percent":
            raise Refuse("Rates do not add up: a stacked chart of rates is wrong. Show them as lines (trend).")
        series.sort(key=lambda s: s["name"].lower() == unl)  # Not linked last
        sums = [sum(s["values"][i] for s in series) for i in range(len(x))]
        totals = spec.get("total")
        if totals:
            totals = [num(v, "total") for v in totals]
            for i, (sm, tot) in enumerate(zip(sums, totals)):
                if tot is None:
                    continue
                if people and sm > tot * 1.005:
                    checks.append(("warn", f"{x[i]}: sources add to {fmt(sm, unit, cur)} but unique people "
                                           f"are {fmt(tot, unit, cur)}: overlap. Bars show visits by source, not unique people"))
                    break
                if not people and abs(sm - tot) > max(tot, 1) * 0.005:
                    checks.append(("warn", f"{x[i]}: parts add to {fmt(sm, unit, cur)}, total is "
                                           f"{fmt(tot, unit, cur)}. Add a '{spec.get('unlinked') or 'Not linked'}' series for the rest"))
                    break
        elif people:
            checks.append(("warn", "People overlap across sources: bar heights are a sum of sources, "
                                   "not unique people"))
        if not any(c[0] == "warn" for c in checks):
            checks.append(("ok", "Parts add up to the total in every period"))
        fig = new_fig(t, len(checks))
        off = 0.04 * (len(checks) - 1)
        ax = fig.add_axes([0.08, 0.13 + off, 0.74, 0.66 - off])
        style_axes(ax, t, unit, cur)
        idx = list(range(len(x)))
        bottom = [0.0] * len(x)
        labels = []
        for k, s in enumerate(series):
            col = t["smuted"] if s["name"].lower() == unl else t["series"][k % 8]
            ax.bar(idx, s["values"], bottom=bottom, width=0.6, color=col, zorder=2,
                   edgecolor=t["bg"], linewidth=0.6)
            share = s["values"][-1] / sums[-1] if sums[-1] else None
            labels.append((f"{s['name']} {fmt(share, 'percent')}", bottom[-1] + s["values"][-1] / 2, col))
            bottom = [b + v for b, v in zip(bottom, s["values"])]
        for i, sm in enumerate(sums):
            ax.text(i, sm, fmt(sm, unit, cur), ha="center", va="bottom", fontproperties=SANS, fontsize=8, color=t["fg"])
        ax.set_ylim(0, max(sums) * 1.1 if max(sums) > 0 else 1)
        ax.set_xticks(idx)
        ax.set_xticklabels(x)
        ax.set_xlim(-0.5, len(x) - 0.5)
        lo, hi = ax.get_ylim()
        gap = (hi - lo) * 0.07
        pos = []
        for _, y, _ in labels:
            pos.append(max(y, pos[-1] + gap) if pos else y)
        for (txt, _, col), p in zip(labels, pos):
            ax.text(len(x) - 0.5 + 0.08, p, txt, va="center", ha="left", fontproperties=SANS,
                    fontsize=8, color=col, clip_on=False)
        fix_ticklabel_fonts(ax)
        return fig

    parts = [dict(p) for p in spec.get("parts") or []]
    if len(parts) < 2:
        raise BadSpec("contribution needs 'parts' (one moment) or 'x' + 'series' (over time)")
    if unit == "percent":
        raise Refuse("Rates do not add up to a total: show them side by side (sorted bars) instead.")
    for p in parts:
        p["value"] = num(p["value"], p.get("name"))
    if any(p["value"] < 0 for p in parts):
        raise Refuse("A share of a total cannot be negative. For changes up and down, use a waterfall.")
    sm = sum(p["value"] for p in parts)
    tot = num(spec["total"], "total") if spec.get("total") is not None else None
    base = sm
    if tot is not None:
        if people and sm > tot * 1.005:
            checks.append(("warn", f"Sources add to {fmt(sm, unit, cur)} but unique people are {fmt(tot, unit, cur)}: "
                                   "people overlap. Shares are of the sum of sources, not of people"))
        elif not people and tot - sm > max(tot, 1) * 0.005:
            parts.append({"name": spec.get("unlinked") or "Not linked", "value": tot - sm})
            checks.append(("warn", f"Parts cover {fmt(sm / tot, 'percent')} of the total: the rest is shown "
                                   f"as '{parts[-1]['name']}', not hidden"))
            base = tot
        elif not people and sm - tot > max(tot, 1) * 0.005:
            checks.append(("warn", f"Parts add to {fmt(sm, unit, cur)}, more than the total {fmt(tot, unit, cur)}: "
                                   "something is counted twice"))
    elif people:
        checks.append(("warn", "People overlap across sources: shares are of the sum of sources, not of unique people"))
    if not any(c[0] == "warn" for c in checks):
        checks.append(("ok", f"Parts add up to the total ({fmt(base, unit, cur)})"))
    rest = [p for p in parts if p["name"].lower() == unl]
    body = sorted([p for p in parts if p["name"].lower() != unl], key=lambda p: -p["value"])
    parts = body + rest

    fig = new_fig(t, len(checks))
    off = 0.04 * (len(checks) - 1)
    ax = fig.add_axes([0.22, 0.13 + off, 0.62, 0.66 - off])
    ax.set_facecolor(t["bg"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([])
    ys = list(range(len(parts)))[::-1]
    top = max(p["value"] for p in parts) or 1
    for k, (p, y) in enumerate(zip(parts, ys)):
        col = t["smuted"] if p["name"].lower() == unl else t["series"][0]
        if spec.get("highlight") and p["name"] == spec["highlight"]:
            col = t["series"][1]
        ax.barh(y, p["value"], height=0.55, color=col, zorder=2)
        share = p["value"] / base if base else None
        ax.text(p["value"] + top * 0.015, y, f"{fmt(share, 'percent')}   {fmt(p['value'], unit, cur)}",
                va="center", ha="left", fontproperties=SANS, fontsize=8.5, color=t["fg"])
    ax.set_yticks(ys)
    ax.set_yticklabels([p["name"] for p in parts])
    ax.tick_params(length=0, pad=8)
    fix_ticklabel_fonts(ax)
    for lab in ax.get_yticklabels():
        lab.set_color(t["fg"])
        lab.set_fontsize(9)
    ax.set_xlim(0, top * 1.4)
    return fig


DRAW = {"trend": draw_trend, "correlation": draw_correlation, "funnel": draw_funnel,
        "waterfall": draw_waterfall, "contribution": draw_contribution}


def render(spec, out, dark=False):
    """Draw the chart. Returns the list of (level, text) checks. Raises BadSpec or Refuse."""
    kind = spec.get("chart")
    if kind not in DRAW:
        raise BadSpec(f"'chart' must be one of {', '.join(DRAW)}")
    if not spec.get("title"):
        raise BadSpec("add a 'title' that says the answer in plain words")
    t = DARK if dark else LIGHT
    checks = []
    fig = DRAW[kind](spec, t, checks)
    layout(fig, spec, checks)
    header_footer(fig, t, spec, checks)
    fig.savefig(out, facecolor=t["bg"])
    plt.close(fig)
    return checks


def main(argv):
    if len(argv) < 3:
        sys.stderr.write(__doc__)
        return 2
    src, out = argv[1], argv[2]
    try:
        spec = json.load(sys.stdin if src == "-" else open(src, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"BAD SPEC: cannot read JSON: {e}")
        return 2
    try:
        checks = render(spec, out, dark="--dark" in argv)
    except BadSpec as e:
        print(f"BAD SPEC: {e}")
        return 2
    except Refuse as e:
        print(f"REFUSED: {e}")
        return 3
    for level, text in checks:
        print({"ok": "OK   ", "info": "NOTE "}.get(level, "WARN ") + text)
    print(f"DRAWN {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
