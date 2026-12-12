#!/usr/bin/env python3
"""Quick chart: one small JSON spec in, one PNG out, in the growth-visualization look.

Usage:
    python3 quick_chart.py spec.json out.png [--dark]
    python3 quick_chart.py - out.png < spec.json
    python3 quick_chart.py --version      # says whether this copy is the skill's script, unchanged

The model writes only the spec (the numbers and a title). This script draws the chart, runs the
checks for its chart type, prints them, and writes them under the chart. Needs matplotlib.

The last printed line, "SCRIPT quick_chart vX intact", proves the real script drew the chart. "CHANGED"
means this copy was edited or retyped: get it again, exactly.

Exit codes: 0 drawn (printed lines start OK, NOTE or WARN; every WARN needs a word to the user),
2 bad spec, 3 refused (a number that cannot be right, e.g. a rate above 100%).

SPEC (all types)
  "chart":    "trend" | "compare" | "combo" | "correlation" | "funnel" | "waterfall" |
              "contribution" | "pie"
  "title":    the answer in plain words, e.g. "Leads grew 18% from Jan to Jun"
  "note":     optional: what is measured, units, what is left out
  "unit":     "int" (default) | "money" | "percent" (values as 0-1 fractions) | "number"
  "currency": "$" (default) symbol put before money
  "people":   true when the values count people (users, buyers, signups): they overlap across
              sources, so parts are never added up as unique people

trend         "x": ["Jan", ...], "series": [{"name", "values": [...]}], "partialLast": false,
              "days": [31, 28, ...] days of data per period: with partialLast, the chart is drawn
              per day so a half month is not shown as a drop ("perDay": true forces it),
              "style": "line" (default) | "bars" (columns; grouped when there are several series),
              "layout": "panels" draws one small chart per series on the same scale,
              "yFrom": a number to start the axis there instead of 0 (says so on the chart)
compare       categories side by side (also rates): "categories": ["Google", ...],
              "series": [{"name", "values": [...]}] (several series = grouped columns),
              "orientation": "vertical" (default) | "horizontal", "sort": true, "yFrom"
combo         columns + line in one chart, like Google Sheets: "x": [...],
              "bars": [{"name", "values"}] on the LEFT axis, "lines": [{"name", "values"}] on the RIGHT
              axis ("line": {...} for one), "barName": "Spend", "lineName": "Cost per lead",
              "barUnit", "lineUnit", "partialLast". The right axis starts at 0 unless "lineFrom" is given.
              Several column series are stacked (total on top, values inside) when they add up;
              "stack": false puts them side by side. Never stacked: rates, people, negatives.
              A line with the same name as a column series gets the same color (columns then side by side).
pie           "parts": [{"name", "value"}], "total": optional, "unlinked": optional name. A donut.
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

HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
FONT_DIR = os.path.join(HERE, "fonts")
VERSION = "0.7.0"
SELF_SHA = "2252b92010af7cee"   # set by `python3 quick_chart.py --stamp`; lets a copy prove it is unchanged

# Tokens from references/ui-spec.md. Series colors pass the dataviz palette validator
# (lightness band, chroma, colorblind and normal-vision separation, 3:1 contrast) in both modes.
LIGHT = dict(bg="#ffffff", fg="#202124", muted="#5f6368", line="#dadce0", grid="#e8eaed",
             axis="#dadce0", ref="#80868b", ok="#188038", bad="#d93025", warn="#b06000",
             smuted="#c4c7cc",
             series=["#3a76e0", "#16a085", "#a259d9", "#ee6b1e", "#cf3f6c", "#2b9fc6", "#9a8a12", "#6d5cd6"])
DARK = dict(bg="#1f1f1f", fg="#e8eaed", muted="#9aa0a6", line="#3c4043", grid="#2d2e30",
            axis="#3c4043", ref="#80868b", ok="#81c995", bad="#f28b82", warn="#fdd663",
            smuted="#5f6368",
            series=["#5a8ff0", "#21a98d", "#ad6fe5", "#ec7631", "#e2558f", "#3ba7d4", "#a99b25", "#8a7ced"])


class Refuse(Exception):
    pass


class BadSpec(Exception):
    pass


# ---------- fonts ----------
FONT_URL = "https://raw.githubusercontent.com/kiethuynhvn333/kstack/main/skills/growth-visualization/assets/fonts/"
FONT_FILES = ("Roboto-Regular.ttf", "Roboto-Medium.ttf", "Roboto-Bold.ttf")


def _fetch_fonts():
    """Skill used from a link: get the fonts once, quietly. No internet (e.g. a Gemini or ChatGPT
    sandbox): give up after the first try and use the system sans; the chart still draws."""
    if all(os.path.exists(os.path.join(FONT_DIR, n)) for n in FONT_FILES):
        return
    try:
        import urllib.request
        os.makedirs(FONT_DIR, exist_ok=True)
        for n in FONT_FILES:
            path = os.path.join(FONT_DIR, n)
            if not os.path.exists(path):
                with urllib.request.urlopen(FONT_URL + n, timeout=3) as r:
                    data = r.read()
                with open(path + ".part", "wb") as f:
                    f.write(data)
                os.replace(path + ".part", path)
    except Exception:
        pass


_fetch_fonts()


_INSTALLED = {f.name for f in font_manager.fontManager.ttflist}
_FALLBACK = next((n for n in ("Roboto", "Arial", "Helvetica", "Liberation Sans", "DejaVu Sans") if n in _INSTALLED),
                 "sans-serif")


def _font(name, weight="normal"):
    path = os.path.join(FONT_DIR, name)
    if os.path.exists(path):
        return font_manager.FontProperties(fname=path)
    return font_manager.FontProperties(family=_FALLBACK, weight=weight)


SANS = _font("Roboto-Regular.ttf")
SANS_MED = _font("Roboto-Medium.ttf", "medium")
SERIF = _font("Roboto-Medium.ttf", "medium")   # titles and big numbers (name kept from older versions)
BOLD = _font("Roboto-Bold.ttf", "bold")
MARK = font_manager.FontProperties(family="DejaVu Sans")   # Roboto has no ✓: check marks use this


def _source_sha(text):
    """Hash of the script with the stamp line blanked and whitespace normalised, so a copy pasted
    through a chat (CRLF, trailing spaces) still matches, but any real change does not."""
    import hashlib
    lines = []
    for ln in text.replace("\r\n", "\n").split("\n"):
        if ln.startswith("SELF_SHA = "):
            ln = "SELF_SHA = "
        lines.append(ln.rstrip())
    while lines and not lines[-1]:
        lines.pop()
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]


def integrity():
    """One line saying whether this copy is the skill's script, unchanged."""
    try:
        src = open(os.path.abspath(__file__), encoding="utf-8").read()
    except Exception:
        return f"SCRIPT quick_chart v{VERSION} (not run from a file: copy not checked)"
    if _source_sha(src) == SELF_SHA:
        return f"SCRIPT quick_chart v{VERSION} intact"
    return (f"SCRIPT quick_chart v{VERSION} CHANGED: this copy differs from the skill's script. "
            "Get it again, exactly, before trusting the look and the checks")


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
        if a >= 1e3:
            return f"{s}{p}{a / 1e3:g}K"
        if a == int(a):
            return f"{s}{p}{a:,.0f}"
        return f"{s}{p}" + f"{a:,.2f}".rstrip("0").rstrip(".")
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
    fig = plt.figure(figsize=(FIG_W, 4.2), dpi=200)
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


FIG_W = 7.2


def _renderer(fig):
    return fig.canvas.get_renderer()


def text_px(fig, text, fp, size):
    tx = fig.text(0, 0, text, fontproperties=fp, fontsize=size)
    w = tx.get_window_extent(_renderer(fig)).width
    tx.remove()
    return w


def wrap(fig, text, fp, size, max_in):
    """Greedy word wrap measured in the real font, so no line runs off the image."""
    max_px = max_in * fig.dpi
    out, cur = [], ""
    for word in str(text).split():
        cand = f"{cur} {word}".strip()
        if cur and text_px(fig, cand, fp, size) > max_px:
            out.append(cur)
            cur = word
        else:
            cur = cand
    if cur:
        out.append(cur)
    return out or [""]


def finish(fig, spec, checks, t):
    """Lay the figure out in inches once every text is known: title, subtitle, legend, plot,
    x labels, check lines. Nothing overlaps and nothing is cut, whatever the text length."""
    W = FIG_W
    fig.set_size_inches(W, 4.2)
    text_w = W * 0.92
    title = wrap(fig, spec.get("title", ""), SERIF, 15, text_w)
    note_txt = " ".join(x for x in (getattr(fig, "_subtitle", ""), spec.get("note", "")) if x)
    note = wrap(fig, note_txt, SANS, 8.5, text_w) if note_txt else []
    rows = []
    for level, text in checks:
        mark, col = {"ok": ("✓", t["ok"]), "info": ("·", t["muted"])}.get(level, ("!", t["warn"]))
        for i, ln in enumerate(wrap(fig, text, SANS, 7.5, text_w - 0.12)):
            rows.append((mark if i == 0 else "", ln, col))
    leg_rows = getattr(fig, "_legend_rows", 0)
    panels = getattr(fig, "_panels", None)

    top = 0.22
    head = top + 0.27 * len(title) + (0.06 + 0.17 * len(note) if note else 0) + 0.16
    if leg_rows:
        head += 0.2 * leg_rows + 0.08
    xlab = 0.34 + (0.3 if getattr(fig, "_rotated_x", False) else 0)
    foot = xlab + 0.19 * len(rows) + 0.12
    plot = 2.75 if not panels else 1.55 * panels[0] + 0.42 * (panels[0] - 1)
    H = head + plot + foot
    fig.set_size_inches(W, H)

    if panels:
        nrows, cols, axes = panels
        left, right, hg = 0.07, 0.97, 0.05
        vg = 0.42 / H
        bottom, topf = foot / H, 1 - head / H
        cw = (right - left - hg * (cols - 1)) / cols
        rh = (topf - bottom - vg * (nrows - 1)) / nrows
        for k, ax in enumerate(axes):
            r, c = divmod(k, cols)
            ax.set_position([left + c * (cw + hg), topf - (r + 1) * rh - r * vg, cw, rh])
    else:
        for ax in fig.axes:
            x0, _, wd, _ = ax.get_position().bounds
            ax.set_position([x0, foot / H, wd, plot / H])

    y = top
    for ln in title:
        fig.text(0.04, 1 - y / H, ln, fontproperties=SERIF, fontsize=15, color=t["fg"], va="top", ha="left")
        y += 0.27
    if note:
        y += 0.06
        for ln in note:
            fig.text(0.04, 1 - y / H, ln, fontproperties=SANS, fontsize=8.5, color=t["muted"], va="top", ha="left")
            y += 0.17
    yb = 0.12 + 0.19 * (len(rows) - 1)
    for mark, ln, col in rows:
        if mark:
            fig.text(0.04, yb / H, mark, fontproperties=MARK, fontsize=7.5, color=col, va="bottom", ha="left")
        fig.text(0.056, yb / H, ln, fontproperties=SANS, fontsize=7.5, color=col, va="bottom", ha="left")
        yb -= 0.19
    for fn in getattr(fig, "_after_layout", []):
        fn()


def boxes_overlap(a, b, pad=2):
    return not (a.x1 + pad <= b.x0 or b.x1 + pad <= a.x0 or a.y1 + pad <= b.y0 or b.y1 + pad <= a.y0)


def end_boxes(fig, ax, t, items):
    """Boxed values just right of each line's last point, pushed apart so they never overlap."""
    if not items:
        return
    r = _renderer(fig)
    k = 72 / fig.dpi
    pts = sorted(((ax.transData.transform((x, y))[1], x, y, txt, col) for x, y, txt, col in items))
    gap = 7.5 * 1.9 / k
    pos = []
    for ypx, *_ in pts:
        pos.append(max(ypx, pos[-1] + gap) if pos else ypx)
    for (ypx, x, y, txt, col), p in zip(pts, pos):
        ax.annotate(txt, (x, y), xytext=(9, (p - ypx) * k), textcoords="offset points", ha="left",
                    va="center", fontproperties=SANS_MED, fontsize=7.5, color=t["fg"], zorder=8,
                    annotation_clip=False,
                    bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.5", fc=t["bg"], ec=col, lw=0.9))


def point_labels(fig, ax, t, items, obstacles=()):
    """Boxed value labels at points (white box, hairline in the series color, text in ink). Each
    label tries above, below, then further out, and takes the first spot that hits no other text."""
    r = _renderer(fig)
    taken = [o.get_window_extent(r) for o in obstacles if o.get_visible()]
    leg = ax.get_legend() or next((a.get_legend() for a in fig.axes if a.get_legend()), None)
    if leg:
        taken.append(leg.get_window_extent(r))
    for x, y, text, col in items:
        if y is None or (isinstance(y, float) and math.isnan(y)):
            continue
        best = None
        for dy, va in ((9, "bottom"), (-9, "top"), (21, "bottom"), (-21, "top")):
            a = ax.annotate(text, (x, y), xytext=(0, dy), textcoords="offset points", ha="center", va=va,
                            fontproperties=SANS_MED, fontsize=7.5, color=t["fg"], zorder=8,
                            annotation_clip=False,
                            bbox=dict(boxstyle="round,pad=0.28,rounding_size=0.5", fc=t["bg"], ec=col, lw=0.9))
            bb = a.get_window_extent(r).expanded(1.12, 1.45)
            hits = sum(boxes_overlap(bb, o) for o in taken)
            if best is None or hits < best[0]:
                if best:
                    best[1].remove()
                best = (hits, a, bb)
            else:
                a.remove()
            if hits == 0:
                break
        taken.append(best[2])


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

    xl = list(x)
    if partial:
        xl[-1] = f"{xl[-1]} ({days[-1]:g} days)" if days else f"{xl[-1]} (partial)"
    if spec.get("layout") == "panels" and len(series) > 1:
        return trend_panels(spec, t, checks, xl, series, unit, cur)
    if spec.get("style") == "bars" and len(series) > 1:
        fig = new_fig(t, len(checks))
        ax = fig.add_axes([0.08, 0.13, 0.88, 0.66])
        grouped_bars(fig, ax, t, xl, series, unit, cur, partial_last=partial and not per_day)
        y_from(ax, spec, checks, unit, cur)
        return fig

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
            ax.scatter(idx, ys, s=22 if len(x) <= 12 else 8, color=t["bg"] if len(x) <= 12 else col,
                       edgecolors=col, linewidths=1.6, zorder=4)
            last = next((v for v in reversed(vals) if v is not None), None)
            if last is not None:
                labels.append((s["name"], last, col))
        ax.set_ylim(bottom=0 if unit in ("int", "money", "percent") and all(
            v is None or v >= 0 for s in series for v in s["values"]) else None)
        ax.set_xlim(-0.3, len(x) - 0.7)
        if len(series) > 1:
            end_labels(ax, t, len(x) - 1, labels, unit, cur, fig)
        elif len(x) <= 12:  # one line: a boxed value on every point
            col = labels[0][2]
            vals = series[0]["values"]
            fig._after_layout = getattr(fig, "_after_layout", []) + [
                lambda: point_labels(fig, ax, t, [(i, v, fmt(v, unit, cur), col) for i, v in enumerate(vals)])]
        else:
            name, last, col = labels[0]
            ax.annotate(fmt(last, unit, cur), xy=(len(x) - 1, last), xytext=(0, 8),
                        textcoords="offset points", ha="center", fontproperties=SANS, fontsize=8, color=col)
    ax.set_ylim(bottom=0) if style == "bars" else None
    top_on_tick(ax)
    y_from(ax, spec, checks, unit, cur)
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
        fig._rotated_x = True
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


def y_from(ax, spec, checks, unit, cur, key="yFrom"):
    """The user asked to start the axis above 0 (to see small changes): allowed, and said on the chart."""
    v = spec.get(key)
    if v is None:
        return
    v = num(v, key)
    lo, hi = ax.get_ylim()
    if v >= hi:
        raise BadSpec(f"'{key}' ({v:g}) is above every value")
    ax.set_ylim(v, hi)
    checks.append(("info", f"The axis starts at {tick_fmt(unit, cur)(v)}, not 0: differences look bigger than they are"))


def nice_step(raw, fine=False):
    if raw <= 0:
        return 1
    e = 10 ** math.floor(math.log10(raw))
    for m in ((1, 1.25, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10) if fine else (1, 2, 2.5, 5, 10)):
        if m * e >= raw - 1e-12:
            return m * e
    return 10 * e


def legend_row(fig, ax, t, items):
    """Small swatches + names above the plot, left aligned (ui-spec legend). Wraps to more rows
    instead of running off the image."""
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    handles = []
    for name, col, kind in items:
        if kind == "line":
            handles.append(Line2D([0], [0], color=col, lw=2, marker="o", ms=3.5, label=name))
        else:
            handles.append(Patch(facecolor=col, edgecolor="none", label=name))
    fig.set_size_inches(FIG_W, fig.get_size_inches()[1])
    avail = (0.97 - ax.get_position().x0) * FIG_W * fig.dpi
    for ncol in range(len(items), 0, -1):
        leg = ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0, 1), ncol=ncol,
                        frameon=False, prop=SANS, fontsize=8, handlelength=1.1, handleheight=0.7,
                        columnspacing=1.6, borderaxespad=0.7, labelcolor=t["fg"])
        for txt in leg.get_texts():
            txt.set_fontproperties(SANS)
            txt.set_fontsize(8)
        if leg.get_window_extent(_renderer(fig)).width <= avail:
            break
    fig._legend_rows = math.ceil(len(items) / ncol)


def grouped_bars(fig, ax, t, cats, series, unit, cur, partial_last=False, colors=None, alpha=1.0,
                 labels=True, legend=True):
    style_axes(ax, t, unit, cur)
    n = len(series)
    width = 0.72 / n if n > 1 else 0.5
    idx = list(range(len(cats)))
    for k, s in enumerate(series):
        col = (colors or {}).get(s["name"], t["series"][k % 8])
        xs = [i - 0.36 + width * (k + 0.5) if n > 1 else i for i in idx]
        vals = [v or 0 for v in s["values"]]
        bars = ax.bar(xs, vals, width=width * 0.9, color=col, alpha=alpha, zorder=2)
        if partial_last:
            bars[-1].set_hatch("////")
            bars[-1].set_edgecolor(t["bg"])
            bars[-1].set_alpha(alpha * 0.6)
        if labels and len(cats) * n <= 18:
            for xv, v in zip(xs, s["values"]):
                if v is None:
                    ax.text(xv, 0, "—", ha="center", va="bottom", fontproperties=SANS, fontsize=8, color=t["muted"])
                else:
                    ax.text(xv, v, fmt(v, unit, cur), ha="center", va="bottom" if v >= 0 else "top",
                            fontproperties=SANS, fontsize=7 if n > 1 else 8, color=t["fg"])
    lo = min([0] + [v for s in series for v in s["values"] if v is not None])
    ax.set_ylim(bottom=lo)
    top_on_tick(ax)
    ax.set_xticks(idx)
    ax.set_xticklabels(cats)
    ax.set_xlim(-0.6, len(cats) - 0.4)
    fix_ticklabel_fonts(ax)
    if legend and n > 1:
        legend_row(fig, ax, t, [(s["name"], (colors or {}).get(s["name"], t["series"][k % 8]), "bar")
                                for k, s in enumerate(series)])


def read_series(series, n, unit, what):
    if not series:
        raise BadSpec(f"{what} needs at least one series")
    out = []
    for s in series:
        vals = s.get("values", [])
        if len(vals) != n:
            raise BadSpec(f"series '{s.get('name')}' has {len(vals)} values for {n} categories")
        vals = [num(v, s.get("name")) for v in vals]
        check_percent(vals, unit, s.get("name"))
        out.append({"name": str(s.get("name", "")), "values": vals})
    return out


def draw_compare(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    cats = [str(c) for c in (spec.get("categories") or [])]
    if not cats:
        raise BadSpec("compare needs 'categories'")
    series = spec.get("series") or ([{"name": spec.get("name", ""), "values": spec["values"]}] if spec.get("values") else [])
    series = read_series(series, len(cats), unit, "compare")
    if spec.get("sort") and len(series) == 1:
        order = sorted(range(len(cats)), key=lambda i: -(series[0]["values"][i] or 0))
        cats = [cats[i] for i in order]
        series[0]["values"] = [series[0]["values"][i] for i in order]
    if any(v is None for s in series for v in s["values"]):
        checks.append(("warn", "Some values are missing: shown as empty, not as 0"))
    if unit == "percent":
        checks.append(("ok", "Rates compared side by side, never added up"))
    elif not checks:
        checks.append(("ok", f"{len(cats)} categories, {len(series)} series"))
    fig = new_fig(t, len(checks))
    if spec.get("orientation") == "horizontal":
        ax = fig.add_axes([0.22, 0.13, 0.7, 0.66])
        ax.set_facecolor(t["bg"])
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.set_xticks([])
        n = len(series)
        h = 0.72 / n if n > 1 else 0.55
        ys = list(range(len(cats)))[::-1]
        top = max([v for s in series for v in s["values"] if v is not None] + [1e-9])
        for k, s in enumerate(series):
            col = t["series"][k % 8]
            yk = [y + 0.36 - h * (k + 0.5) if n > 1 else y for y in ys]
            ax.barh(yk, [v or 0 for v in s["values"]], height=h * 0.9, color=col, zorder=2)
            for yy, v in zip(yk, s["values"]):
                ax.text((v or 0) + top * 0.015, yy, fmt(v, unit, cur), va="center", ha="left",
                        fontproperties=SANS, fontsize=8, color=t["fg"] if v is not None else t["muted"])
        ax.set_yticks(ys)
        ax.set_yticklabels(cats)
        ax.tick_params(length=0, pad=8)
        ax.set_xlim(0, top * 1.25)
        fix_ticklabel_fonts(ax)
        for lab in ax.get_yticklabels():
            lab.set_color(t["fg"])
            lab.set_fontsize(9)
        if n > 1:
            legend_row(fig, ax, t, [(s["name"], t["series"][k % 8], "bar") for k, s in enumerate(series)])
        return fig
    ax = fig.add_axes([0.08, 0.13, 0.88, 0.66])
    grouped_bars(fig, ax, t, cats, series, unit, cur)
    y_from(ax, spec, checks, unit, cur)
    return fig


def fmt_short(v, unit, cur="$"):
    """Compact label inside a column: $18.2K, 4.5K, 1.2M."""
    if v is None:
        return "—"
    if unit == "percent":
        return fmt(v, unit, cur)
    p = cur if unit == "money" else ""
    a = abs(v)
    s = "−" if v < 0 else ""
    if a >= 1e6:
        return f"{s}{p}{a / 1e6:.1f}M"
    if a >= 1e3:
        return f"{s}{p}{a / 1e3:.1f}K"
    return fmt(v, unit, cur)


def stacked_bars(fig, ax, t, cats, series, unit, cur, colors, partial_last=False, alpha=1.0):
    """Stacked columns, a 1.2pt gap between segments, the value inside each segment when it fits,
    the total on top. Returns the label texts (obstacles for other labels)."""
    style_axes(ax, t, unit, cur)
    idx = list(range(len(cats)))
    width = 0.56
    bottom = [0.0] * len(cats)
    texts, fits = [], []
    for s in series:
        col = colors[s["name"]]
        vals = [v or 0 for v in s["values"]]
        bars = ax.bar(idx, vals, bottom=bottom, width=width, color=col, alpha=alpha, zorder=2,
                      edgecolor=t["bg"], linewidth=1.2)
        if partial_last:
            bars[-1].set_hatch("////")
            bars[-1].set_alpha(alpha * 0.6)
        if len(cats) <= 12:
            ink = "#ffffff" if alpha >= 0.9 else t["fg"]
            for i, v in enumerate(vals):
                if v > 0:
                    faded = partial_last and i == len(vals) - 1
                    tx = ax.text(i, bottom[i] + v / 2, fmt_short(v, unit, cur), ha="center", va="center",
                                 fontproperties=SANS_MED, fontsize=7, color=t["fg"] if faded else ink, zorder=3,
                                 bbox=dict(boxstyle="round,pad=0.15", fc=t["bg"], ec="none", alpha=0.85) if faded else None)
                    texts.append(tx)
                    fits.append((tx, bars[i]))
        bottom = [b + v for b, v in zip(bottom, vals)]
    totals = []
    if len(cats) <= 14:
        f = fmt if len(cats) <= 8 else fmt_short
        for i, tot in enumerate(bottom):
            totals.append(ax.text(i, tot, f(tot, unit, cur), ha="center", va="bottom", fontproperties=SANS_MED,
                                  fontsize=7.5, color=t["fg"], zorder=3))
    ax.set_xticks(idx)
    ax.set_xticklabels(cats)
    ax.set_xlim(-0.6, len(cats) - 0.4)
    fix_ticklabel_fonts(ax)

    def drop_labels_that_do_not_fit():
        r = _renderer(fig)
        for tx, bar in fits:
            tb, bb = tx.get_window_extent(r), bar.get_window_extent(r)
            if tb.height > bb.height - 2 or tb.width > bb.width - 3:
                tx.set_visible(False)
        for tx in totals:  # a total pushed past the top of the plot is lifted with headroom, not cut
            tx.set_clip_on(False)
    fig._after_layout = getattr(fig, "_after_layout", []) + [drop_labels_that_do_not_fit]
    return texts + totals, bottom


def draw_combo(spec, t, checks):
    x = [str(v) for v in (spec.get("x") or [])]
    if not x:
        raise BadSpec("combo needs 'x'")
    bu, lu = spec.get("barUnit", spec.get("unit", "int")), spec.get("lineUnit", "int")
    cur = spec.get("currency", "$")
    bars = read_series(spec.get("bars"), len(x), bu, "combo 'bars'")
    lines = read_series(spec.get("lines") or ([spec["line"]] if spec.get("line") else []), len(x), lu, "combo 'lines'")
    if len(lines) > 4:
        checks.append(("warn", f"{len(lines)} lines on the right axis are hard to read; consider fewer"))
    names = []
    for s in bars + lines:
        if s["name"] not in names:
            names.append(s["name"])
    colors = {nm: t["series"][k % 8] for k, nm in enumerate(names)}
    shared = any(s["name"] in [b["name"] for b in bars] for s in lines)
    has_neg = any(v is not None and v < 0 for s in bars for v in s["values"])
    can_stack = len(bars) > 1 and bu != "percent" and not spec.get("people") and not has_neg
    stack = spec.get("stack", can_stack and not shared)   # a line per column series reads better on grouped columns
    if stack and len(bars) > 1 and not can_stack:
        if bu == "percent":
            raise Refuse("Rates do not add up: stacked columns of rates are wrong. Use \"stack\": false.")
        why = "people overlap across sources" if spec.get("people") else "some values are negative"
        checks.append(("info", f"Columns side by side, not stacked: {why}"))
        stack = False
    partial = bool(spec.get("partialLast"))
    xl = list(x)
    if partial:
        xl[-1] = f"{xl[-1]} (partial)"
        checks.append(("warn", f"{x[-1]} is partial: its columns (totals) can't be compared with full periods; "
                               "a line of rates or averages can"))
    fig = new_fig(t, len(checks))
    ax = fig.add_axes([0.09, 0.13, 0.82, 0.66])
    obstacles = []
    if stack and len(bars) > 1:
        obstacles, totals = stacked_bars(fig, ax, t, xl, bars, bu, cur, colors, partial_last=partial,
                                         alpha=0.5 if shared else 1.0)
        top = max(totals + [1e-9])
    else:
        grouped_bars(fig, ax, t, xl, bars, bu, cur, partial_last=partial, colors=colors,
                     alpha=0.42 if shared else 1.0, labels=False, legend=False)
        top = max([v for s in bars for v in s["values"] if v is not None] + [1e-9])
    ax2 = ax.twinx()
    idx = list(range(len(x)))
    line_col = t["series"][3] if len(bars) <= 3 else t["series"][len(bars) % 8]
    for s in lines:
        col = colors[s["name"]] if (shared or len(lines) > 1) else line_col
        colors[s["name"] + " (line)"] = col
        ys = [v if v is not None else float("nan") for v in s["values"]]
        ax2.plot(idx, ys, color=col, lw=2.2, zorder=5, solid_capstyle="round", solid_joinstyle="round")
        ax2.scatter(idx, ys, s=30, color=t["bg"], edgecolors=col, linewidths=1.8, zorder=6)
    lvals = [v for s in lines for v in s["values"] if v is not None] or [1e-9]
    lmax, lmin = max(lvals + [1e-9]), min(lvals)
    lo = 0.0
    if spec.get("lineFrom") is not None:
        lo = num(spec["lineFrom"], "lineFrom")
        checks.append(("info", f"The right axis starts at {tick_fmt(lu, cur)(lo)}, not 0: the line's moves look bigger than they are"))

    def set_axes(bar_share):
        """Left axis so the columns fill `bar_share` of the height; right axis from `lo` (0 unless
        asked), ticks on the left gridlines, top as close above the line as a round step allows."""
        ax.set_ylim(0, top / bar_share)
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(nbins=5, min_n_ticks=4))
        top_on_tick(ax)
        lt = [v for v in ax.get_yticks() if ax.get_ylim()[0] - 1e-9 <= v <= ax.get_ylim()[1] + 1e-9]
        nint = max(1, len(lt) - 1)
        step = nice_step((lmax - lo) / nint, fine=True)
        ax2.set_ylim(lo, lo + step * nint)
        ax2.set_yticks([lo + step * i for i in range(nint + 1)])
        return (lmin - lo) / (step * nint), top / ax.get_ylim()[1]

    # the line sits high on its axis; push the columns below its lowest point when the data allow
    low, _ = set_axes(0.72)
    if not shared and low - 0.1 < 0.72:
        set_axes(max(0.5, low - 0.1))
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(tick_fmt(lu, cur)))
    if not (len(lines) == 1 and len(x) <= 12):
        ax.set_xlim(-0.6, len(x) - 0.1)
    for sp in ax2.spines.values():
        sp.set_visible(False)
    one = len(lines) == 1
    rc = colors[lines[0]["name"] + " (line)"] if one else t["muted"]
    ax2.tick_params(length=0, colors=rc, labelsize=8.5, pad=6)
    fix_ticklabel_fonts(ax2)
    bn, ln = spec.get("barName", "Columns"), spec.get("lineName", "Line")
    kind = "Stacked columns" if stack and len(bars) > 1 else "Columns"
    fig._subtitle = f"{kind}: {bn}, left axis. {'Lines' if len(lines) > 1 else 'Line'}: {ln}, right axis."
    items = [(nm, colors[nm], "bar") for nm in [b["name"] for b in bars]]
    for s in lines:
        if not (shared and s["name"] in [b["name"] for b in bars]):
            items.append((s["name"] or ln, colors[s["name"] + " (line)"], "line"))
    if shared:
        items.append((f"{ln} (lines)", t["muted"], "line"))
    legend_row(fig, ax2, t, items)

    def label_line():
        if one and len(x) <= 12:
            s = lines[0]
            pts = [(i, v, fmt(v, lu, cur), rc) for i, v in enumerate(s["values"])]
        else:
            ends = []
            for s in lines:
                last = max((i for i, v in enumerate(s["values"]) if v is not None), default=None)
                if last is not None:
                    ends.append((last, s["values"][last], fmt(s["values"][last], lu, cur),
                                 colors[s["name"] + " (line)"]))
            return end_boxes(fig, ax2, t, ends)
        point_labels(fig, ax2, t, pts, obstacles)
    fig._after_layout = getattr(fig, "_after_layout", []) + [label_line]
    if not any(c[0] == "warn" for c in checks):
        checks.append(("ok", "Columns on the left axis, line on the right axis" + ("" if lo else ", both from 0")))
    return fig


def trend_panels(spec, t, checks, xl, series, unit, cur):
    n = len(series)
    cols = min(3, n)
    rows = math.ceil(n / cols)
    fig = new_fig(t, len(checks))
    axes = [fig.add_axes([0, 0, 0.1, 0.1]) for _ in range(n)]
    fig._panels = (rows, cols, axes)
    top = max([v for s in series for v in s["values"] if v is not None] + [1e-9])
    for k, (ax, s) in enumerate(zip(axes, series)):
        style_axes(ax, t, unit, cur)
        col = t["series"][k % 8]
        idx = list(range(len(xl)))
        ys = [v if v is not None else float("nan") for v in s["values"]]
        ax.plot(idx, ys, color=col, lw=2, marker="o", ms=3, solid_capstyle="round")
        ax.set_ylim(0, top * 1.08)
        top_on_tick(ax)
        if spec.get("yFrom") is not None:
            ax.set_ylim(num(spec["yFrom"], "yFrom"), ax.get_ylim()[1])
        last = next((v for v in reversed(s["values"]) if v is not None), None)
        ax.set_title(f"{s['name']}  {fmt(last, unit, cur)}", loc="left", fontproperties=SANS, fontsize=9,
                     color=col, pad=4)
        ax.set_xticks(idx if len(xl) <= 6 else [0, len(xl) // 2, len(xl) - 1])
        ax.set_xticklabels(xl if len(xl) <= 6 else [xl[0], xl[len(xl) // 2], xl[-1]])
        if k % cols:
            ax.set_yticklabels([])
        fix_ticklabel_fonts(ax)
        for lab in ax.get_xticklabels():
            lab.set_fontsize(7.5)
    checks[:] = [c for c in checks if c[0] != "ok"]
    if spec.get("yFrom") is not None:
        checks.append(("info", "The axis does not start at 0: differences look bigger than they are"))
    if not any(c[0] == "warn" for c in checks):
        checks.append(("ok", f"One chart per series, all on the same scale ({n} panels)"))
    return fig


def draw_pie(spec, t, checks):
    unit, cur = spec.get("unit", "int"), spec.get("currency", "$")
    parts = [dict(p) for p in spec.get("parts") or []]
    if len(parts) < 2:
        raise BadSpec("pie needs at least 2 'parts'")
    for p in parts:
        p["value"] = num(p["value"], p.get("name"))
        if p["value"] is None or p["value"] < 0:
            raise Refuse("A pie slice cannot be negative or empty. For ups and downs, use a waterfall.")
    sm = sum(p["value"] for p in parts)
    if unit == "percent" and not 0.98 <= sm <= 1.02:
        raise Refuse(f"These rates add up to {sm * 100:.0f}%, not 100%: they are not parts of one whole. "
                     "Compare them side by side instead (chart 'compare').")
    tot = num(spec["total"], "total") if spec.get("total") is not None else None
    unl = spec.get("unlinked") or "Not linked"
    if tot is not None and not spec.get("people") and tot - sm > max(tot, 1) * 0.005:
        parts.append({"name": unl, "value": tot - sm})
        checks.append(("warn", f"Parts cover {fmt(sm / tot, 'percent')} of the total: the rest is shown as '{unl}', not hidden"))
    if spec.get("people"):
        checks.append(("warn", "People overlap across sources: slices are shares of the sum of sources, not of unique people"))
    if len(parts) > 5:
        checks.append(("warn", f"{len(parts)} slices are hard to compare by eye: sorted bars read better"))
    if not any(c[0] == "warn" for c in checks):
        checks.append(("ok", f"Slices add up to the whole ({fmt(sum(p['value'] for p in parts), unit, cur)})"))
    body = sorted([p for p in parts if p["name"] != unl], key=lambda p: -p["value"])
    parts = body + [p for p in parts if p["name"] == unl]
    total = sum(p["value"] for p in parts)
    fig = new_fig(t, len(checks))
    ax = fig.add_axes([0.06, 0.13, 0.88, 0.66])
    cols = [t["smuted"] if p["name"] == unl else t["series"][k % 8] for k, p in enumerate(parts)]
    wedges, _ = ax.pie([p["value"] for p in parts], colors=cols, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.38, edgecolor=t["bg"], linewidth=2))
    for w, p in zip(wedges, parts):
        ang = math.radians((w.theta1 + w.theta2) / 2)
        xo, yo = math.cos(ang), math.sin(ang)
        ax.annotate(f"{p['name']}  {fmt(p['value'] / total, 'percent')}", xy=(0.81 * xo, 0.81 * yo),
                    xytext=(1.18 * xo, 1.12 * yo), ha="left" if xo >= 0 else "right", va="center",
                    fontproperties=SANS, fontsize=8.5, color=t["fg"],
                    arrowprops=dict(arrowstyle="-", color=t["axis"], lw=0.8))
    ax.text(0, 0.06, fmt(total, unit, cur), ha="center", va="center", fontproperties=SERIF, fontsize=16, color=t["fg"])
    ax.text(0, -0.16, "total", ha="center", va="center", fontproperties=SANS, fontsize=8, color=t["muted"])
    ax.set_aspect("equal")
    return fig


DRAW = {"trend": draw_trend, "compare": draw_compare, "combo": draw_combo, "pie": draw_pie, "correlation": draw_correlation, "funnel": draw_funnel,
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
    finish(fig, spec, checks, t)
    fig.savefig(out, facecolor=t["bg"])
    plt.close(fig)
    return checks


def stamp():
    """Maintainers: run after every change so copies can be checked (`--stamp`)."""
    path = os.path.abspath(__file__)
    src = open(path, encoding="utf-8").read()
    sha = _source_sha(src)
    out = "\n".join(f'SELF_SHA = "{sha}"   # set by `python3 quick_chart.py --stamp`; lets a copy prove it is unchanged'
                    if ln.startswith("SELF_SHA = ") else ln for ln in src.split("\n"))
    open(path, "w", encoding="utf-8").write(out)
    print(f"stamped {sha}")
    return 0


def main(argv):
    if "--stamp" in argv:
        return stamp()
    if "--version" in argv:
        print(integrity())
        return 0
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
    print(integrity())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
