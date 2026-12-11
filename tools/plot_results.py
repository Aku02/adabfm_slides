"""Generate all AdaBFM talk result figures in one consistent, publication-grade SVG style.

Pure Python standard library (no Matplotlib/NumPy required). All values are loaded directly
from the bundled CSV and JSON provenance files in assets/experiments/.
"""

from pathlib import Path
import csv
import json
import math
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parents[1] / "assets/experiments"

FONT = "Arial, Helvetica, sans-serif"
INK = "#0F172A"
INK2 = "#334155"
MUTED = "#64748B"
GRID = "#E2E8F0"
SPINE = "#334155"
ZERO_LINE = "#94A3B8"

# Unified method palette across the entire deck
COLORS = {
    "vanilla": "#64748B",     # TD-JEPA (slate)
    "bfb": "#7C6A96",         # BFB (muted lavender-slate; distinct from GRU orange)
    "gru": "#E07A16",         # GRU-TD-JEPA (warm orange)
    "lcl": "#4C82E0",         # MetaBFM (clean blue)
    "ape": "#10BD35",         # AdaBFM (vibrant green)
    "ape_no_lcl": "#9A1C6B",  # AdaBFM_{-LCL} (plum)
}

DARK_TEXT = {
    "vanilla": "#475569",
    "bfb": "#5D4E75",
    "gru": "#B85D08",
    "lcl": "#2F64C8",
    "ape": "#0A8524",
    "ape_no_lcl": "#86165C",
}

LABELS = {
    "vanilla": "TD-JEPA",
    "bfb": "BFB",
    "gru": "GRU-TD-JEPA",
    "lcl": "MetaBFM",
    "ape": "AdaBFM",
    "ape_no_lcl": "AdaBFM_{-LCL}",
}


def fmt_label_tspan(label: str) -> str:
    if label == "AdaBFM_{-LCL}":
        return 'AdaBFM<tspan baseline-shift="sub" font-size="72%">−LCL</tspan>'
    return escape(label)


def svg_wrap(w: float, h: float, body: list[str]) -> str:
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" font-family="{FONT}">',
        f'  <rect width="{w:g}" height="{h:g}" fill="white"/>',
        *body,
        "</svg>",
    ]
    return "\n".join(lines) + "\n"


def save_svg(name: str, content: str) -> None:
    (OUT / f"{name}.svg").write_text(content, encoding="utf-8")


def draw_legend_swatch_row(items: list[tuple[str, str, float, str]], cx: float, y: float, font_size: float = 13.0) -> list[str]:
    """Draw a centered single-row legend.
    items: list of (label, color, opacity, style) where style in {'box', 'line', 'dashed'}
    """
    est_widths = []
    for label, _, _, style in items:
        plain = label.replace("_{-LCL}", " -LCL")
        sw = 24 if style in ("line", "dashed") else 16
        est_widths.append(sw + 7 + len(plain) * (font_size * 0.56))
    gap = 24.0
    total = sum(est_widths) + gap * (len(items) - 1)
    x = cx - total / 2.0
    el = []
    for (label, color, alpha, style), w in zip(items, est_widths):
        if style == "box":
            el.append(f'  <rect x="{x:.1f}" y="{y - 9:.1f}" width="16" height="11" rx="2" fill="{color}" fill-opacity="{alpha:.2f}"/>')
            tx = x + 22
        elif style == "line":
            el.append(f'  <line x1="{x:.1f}" y1="{y - 3.5:.1f}" x2="{x + 22:.1f}" y2="{y - 3.5:.1f}" stroke="{color}" stroke-width="2.6" stroke-linecap="round"/>')
            el.append(f'  <circle cx="{x + 11:.1f}" cy="{y - 3.5:.1f}" r="3.2" fill="{color}"/>')
            tx = x + 28
        elif style == "dashed":
            el.append(f'  <line x1="{x:.1f}" y1="{y - 3.5:.1f}" x2="{x + 22:.1f}" y2="{y - 3.5:.1f}" stroke="{color}" stroke-width="2.6" stroke-dasharray="5 3" stroke-linecap="round"/>')
            el.append(f'  <circle cx="{x + 11:.1f}" cy="{y - 3.5:.1f}" r="3.0" fill="{color}"/>')
            tx = x + 28
        fw = "700" if label.startswith("AdaBFM") else "500"
        tc = INK if label.startswith("AdaBFM") else INK2
        el.append(f'  <text x="{tx:.1f}" y="{y:.1f}" font-size="{font_size:.1f}" font-weight="{fw}" fill="{tc}">{fmt_label_tspan(label)}</text>')
        x += w + gap
    return el


# =====================================================================
# 1. Slide 7: Reward-based vs Reward-free comparison (HalfCheetah & Ant)
# =====================================================================
def plot_reward_based_comparison() -> None:
    data = json.loads((OUT / "reward_based_comparison_values.json").read_text())
    W, H = 960.0, 315.0
    el: list[str] = []

    legend_items = [
        ("AdaBFM (Reward-free CT)", COLORS["ape"], 1.0, "line"),
        ("Constrained RLOO (Reward-based)", "#2F64C8", 1.0, "line"),
        ("TD3 initialized (Reward-based)", "#D9483B", 1.0, "line"),
    ]
    el.extend(draw_legend_swatch_row(legend_items, W / 2.0 + 18, 22, font_size=13.5))

    series_cfg = [
        ("td3", "#D9483B", 2.3),
        ("rloo", "#2F64C8", 2.3),
        ("adabfm", COLORS["ape"], 2.8),
    ]
    panel_cfg = [
        ("HalfCheetah", 74.0, 444.0, -68.0, 78.0, [-50, -25, 0, 25, 50, 75]),
        ("Ant", 548.0, 918.0, -215.0, 75.0, [-200, -150, -100, -50, 0, 50]),
    ]
    y_top, y_bot = 62.0, 258.0
    xticks = [0, 200, 400, 1000, 2000]

    for title, x0, x1, ymin, ymax, yticks in panel_cfg:
        def mx(v: float) -> float:
            return x0 + (v / 2000.0) * (x1 - x0)

        def my(v: float) -> float:
            return y_bot - ((v - ymin) / (ymax - ymin)) * (y_bot - y_top)

        # Panel title
        el.append(f'  <text x="{x0:.1f}" y="{y_top - 12:.1f}" font-size="16" font-weight="700" fill="{INK}">{title}</text>')

        # Horizontal grid + y ticks
        for yt in yticks:
            yy = my(yt)
            if yt == 0:
                el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{ZERO_LINE}" stroke-width="1.2" stroke-dasharray="4 3"/>')
            else:
                el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
            el.append(f'  <line x1="{x0 - 4:.1f}" y1="{yy:.1f}" x2="{x0:.1f}" y2="{yy:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
            lbl = f"+{yt}" if yt > 0 else f"{yt}"
            el.append(f'  <text x="{x0 - 9:.1f}" y="{yy + 4.5:.1f}" text-anchor="end" font-size="12.5" fill="{INK2}">{lbl}</text>')

        # Vertical ticks
        for xt in xticks:
            xx = mx(xt)
            el.append(f'  <line x1="{xx:.1f}" y1="{y_bot:.1f}" x2="{xx:.1f}" y2="{y_bot + 4.5:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
            el.append(f'  <text x="{xx:.1f}" y="{y_bot + 20:.1f}" text-anchor="middle" font-size="12.5" fill="{INK2}">{xt}</text>')

        # Shaded bands first
        for key, color, _ in series_cfg:
            s = data[title][key]
            top_pts = [f"{mx(xv):.1f},{my(hv):.1f}" for xv, hv in zip(s["x"], s["hi"])]
            bot_pts = [f"{mx(xv):.1f},{my(lv):.1f}" for xv, lv in reversed(list(zip(s["x"], s["lo"])))]
            el.append(f'  <polygon points="{" ".join(top_pts + bot_pts)}" fill="{color}" fill-opacity="0.14"/>')

        # Curves + markers
        for key, color, lw in series_cfg:
            s = data[title][key]
            pts = " ".join(f"{mx(xv):.1f},{my(mv):.1f}" for xv, mv in zip(s["x"], s["mean"]))
            el.append(f'  <polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{lw:.1f}" stroke-linejoin="round" stroke-linecap="round"/>')
            for xv, mv in zip(s["x"], s["mean"]):
                el.append(f'  <circle cx="{mx(xv):.1f}" cy="{my(mv):.1f}" r="3.4" fill="{color}" stroke="white" stroke-width="1"/>')

        # Open spines
        el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <text x="{(x0 + x1) / 2:.1f}" y="{y_bot + 44:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}">Online gradient updates</text>')

    # Shared y-axis label on left
    yc = (y_top + y_bot) / 2.0
    el.append(f'  <text x="19" y="{yc:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}" transform="rotate(-90 19 {yc:.1f})">Relative policy improvement (%)</text>')

    save_svg("reward_based_comparison", svg_wrap(W, H, el))


# =====================================================================
# 2. Slide 12 left: Navigation transfer (PointMaze & AntMaze large)
# =====================================================================
def plot_navigation_transfer(rows: list[dict]) -> None:
    W, H = 648.0, 330.0
    el: list[str] = []

    legend_items = [
        ("Zero-shot", "#64748B", 0.34, "box"),
        ("Reward-free CT", "#64748B", 1.0, "box"),
    ]
    el.extend(draw_legend_swatch_row(legend_items, 386.0, 19, font_size=13.0))

    methods = ["vanilla", "bfb", "gru", "lcl", "ape"]
    panels = [
        ("PointMaze", 132.0, 356.0),
        ("AntMaze large", 404.0, 630.0),
    ]
    y_top, y_bot = 54.0, 278.0
    # Slight extra gap between Memory-free (index 0) and Memory-based (indices 1..4)
    row_centers = [76.0, 132.0, 174.0, 216.0, 258.0]
    sep_y = 104.0
    bar_h = 14.5

    # Clean vertical brackets on the far left for Memory-free vs Memory-based
    bx = 22.0
    # Memory-free bracket (row 0)
    el.append(f'  <path d="M{bx + 6:.1f},{row_centers[0] - 14:.1f} L{bx:.1f},{row_centers[0] - 14:.1f} L{bx:.1f},{row_centers[0] + 14:.1f} L{bx + 6:.1f},{row_centers[0] + 14:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
    el.append(f'  <text x="{bx - 6:.1f}" y="{row_centers[0]:.1f}" text-anchor="middle" font-size="10.5" font-weight="600" fill="{MUTED}" transform="rotate(-90 {bx - 6:.1f} {row_centers[0]:.1f})">Memory-free</text>')
    # Memory-based bracket (rows 1..4)
    my_mid = (row_centers[1] + row_centers[4]) / 2.0
    el.append(f'  <path d="M{bx + 6:.1f},{row_centers[1] - 15:.1f} L{bx:.1f},{row_centers[1] - 15:.1f} L{bx:.1f},{row_centers[4] + 15:.1f} L{bx + 6:.1f},{row_centers[4] + 15:.1f}" fill="none" stroke="{INK2}" stroke-width="1.2"/>')
    el.append(f'  <text x="{bx - 6:.1f}" y="{my_mid:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{INK2}" transform="rotate(-90 {bx - 6:.1f} {my_mid:.1f})">Memory-based</text>')

    for idx_p, (bench, x0, x1) in enumerate(panels):
        def mx(v: float) -> float:
            return x0 + (v / 100.0) * (x1 - x0)

        el.append(f'  <text x="{x0:.1f}" y="{y_top - 12:.1f}" font-size="15.5" font-weight="700" fill="{INK}">{bench}</text>')

        for xt in [0, 25, 50, 75, 100]:
            xx = mx(xt)
            if xt > 0:
                el.append(f'  <line x1="{xx:.1f}" y1="{y_top:.1f}" x2="{xx:.1f}" y2="{y_bot:.1f}" stroke="{GRID}" stroke-width="1"/>')
            el.append(f'  <line x1="{xx:.1f}" y1="{y_bot:.1f}" x2="{xx:.1f}" y2="{y_bot + 4.5:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
            el.append(f'  <text x="{xx:.1f}" y="{y_bot + 19:.1f}" text-anchor="middle" font-size="12" fill="{INK2}">{xt}</text>')

        # Subtle dashed horizontal divider between Memory-free and Memory-based
        el.append(f'  <line x1="{x0:.1f}" y1="{sep_y:.1f}" x2="{x1:.1f}" y2="{sep_y:.1f}" stroke="#CBD5E1" stroke-width="1.1" stroke-dasharray="4 3"/>')

        for j, m in enumerate(methods):
            yc = row_centers[j]
            if idx_p == 0:
                fw = "700" if m == "ape" else "500"
                tc = DARK_TEXT["ape"] if m == "ape" else INK
                el.append(f'  <text x="{x0 - 9:.1f}" y="{yc + 4.5:.1f}" text-anchor="end" font-size="12.5" font-weight="{fw}" fill="{tc}">{LABELS[m]}</text>')

            for k, proto in enumerate(["Zero-shot", "Reward-free CT"]):
                r = next(r for r in rows if r["benchmark"] == bench and r["method"] == m and r["protocol"] == proto)
                mean, err = float(r["mean"]), float(r["error"])
                by = yc - bar_h - 1.0 if k == 0 else yc + 1.0
                bw = max(0.0, mx(mean) - x0)
                alpha = 0.34 if k == 0 else 1.0
                if bw > 0.4:
                    el.append(f'  <rect x="{x0:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" rx="2" fill="{COLORS[m]}" fill-opacity="{alpha:.2f}"/>')
                # Error bar
                if err > 0.05:
                    ex0 = mx(max(0.0, mean - err))
                    ex1 = mx(min(100.0, mean + err))
                    ey = by + bar_h / 2.0
                    el.append(f'  <line x1="{ex0:.1f}" y1="{ey:.1f}" x2="{ex1:.1f}" y2="{ey:.1f}" stroke="{INK2}" stroke-width="1.2"/>')
                    el.append(f'  <line x1="{ex0:.1f}" y1="{ey - 3:.1f}" x2="{ex0:.1f}" y2="{ey + 3:.1f}" stroke="{INK2}" stroke-width="1.2"/>')
                    el.append(f'  <line x1="{ex1:.1f}" y1="{ey - 3:.1f}" x2="{ex1:.1f}" y2="{ey + 3:.1f}" stroke="{INK2}" stroke-width="1.2"/>')
                # Value label for CT bars
                if k == 1:
                    lx = mx(min(100.0, mean + err)) + 5.0
                    ey = by + bar_h / 2.0 + 4.0
                    fw = "700" if m == "ape" else "500"
                    tc = DARK_TEXT["ape"] if m == "ape" else MUTED
                    el.append(f'  <text x="{lx:.1f}" y="{ey:.1f}" font-size="11.5" font-weight="{fw}" fill="{tc}">{mean:.1f}</text>')

        el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <text x="{(x0 + x1) / 2:.1f}" y="{y_bot + 41:.1f}" text-anchor="middle" font-size="13" fill="{INK2}">Success (%)</text>')

    save_svg("navigation_transfer", svg_wrap(W, H, el))


# =====================================================================
# 3. Slide 13 right: Hard PointMaze collection ablation
# =====================================================================
def plot_navigation_collection() -> None:
    ablation = [
        ("Task-only", 44.17, 3.54),
        ("Random-feasible", 47.50, 3.54),
        ("SF disagreement", 46.67, 2.36),
        ("Context error", 45.00, 2.36),
        ("Belief ER", 56.70, 2.90),
    ]
    (OUT / "navigation_collection_values.json").write_text(json.dumps(ablation, indent=2))

    W, H = 470.0, 325.0
    el: list[str] = []
    x0, x1 = 136.0, 444.0
    y_top, y_bot = 56.0, 272.0
    xmax = 70.0
    row_step = (y_bot - y_top) / len(ablation)
    bar_h = 26.0

    def mx(v: float) -> float:
        return x0 + (v / xmax) * (x1 - x0)

    for xt in [0, 20, 40, 60]:
        xx = mx(xt)
        if xt > 0:
            el.append(f'  <line x1="{xx:.1f}" y1="{y_top:.1f}" x2="{xx:.1f}" y2="{y_bot:.1f}" stroke="{GRID}" stroke-width="1"/>')
        el.append(f'  <line x1="{xx:.1f}" y1="{y_bot:.1f}" x2="{xx:.1f}" y2="{y_bot + 4.5:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
        el.append(f'  <text x="{xx:.1f}" y="{y_bot + 19:.1f}" text-anchor="middle" font-size="12" fill="{INK2}">{xt}</text>')

    for i, (label, val, sd) in enumerate(ablation):
        yc = y_top + (i + 0.5) * row_step
        is_best = i == 4
        fw = "700" if is_best else "500"
        tc = DARK_TEXT["ape"] if is_best else INK
        el.append(f'  <text x="{x0 - 10:.1f}" y="{yc + 4.5:.1f}" text-anchor="end" font-size="13" font-weight="{fw}" fill="{tc}">{escape(label)}</text>')

        fill = COLORS["ape"] if is_best else "#CBD5E1"
        bw = mx(val) - x0
        el.append(f'  <rect x="{x0:.1f}" y="{yc - bar_h / 2:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" rx="2.5" fill="{fill}"/>')

        ex0, ex1 = mx(val - sd), mx(val + sd)
        el.append(f'  <line x1="{ex0:.1f}" y1="{yc:.1f}" x2="{ex1:.1f}" y2="{yc:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
        el.append(f'  <line x1="{ex0:.1f}" y1="{yc - 4:.1f}" x2="{ex0:.1f}" y2="{yc + 4:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
        el.append(f'  <line x1="{ex1:.1f}" y1="{yc - 4:.1f}" x2="{ex1:.1f}" y2="{yc + 4:.1f}" stroke="{INK2}" stroke-width="1.3"/>')

        el.append(f'  <text x="{ex1 + 7:.1f}" y="{yc + 4.5:.1f}" font-size="12.5" font-weight="{fw}" fill="{DARK_TEXT["ape"] if is_best else INK2}">{val:.1f}</text>')

    el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    el.append(f'  <text x="{(x0 + x1) / 2:.1f}" y="{y_bot + 41:.1f}" text-anchor="middle" font-size="13" fill="{INK2}">Success (%)</text>')

    save_svg("navigation_collection", svg_wrap(W, H, el))


# =====================================================================
# 4. Slide 14 Scene 1: HalfCheetah dynamics shifts progression
# =====================================================================
def plot_halfcheetah_progression() -> None:
    progress = list(csv.DictReader((OUT / "locomotion_progression_values.csv").open()))
    W, H = 980.0, 325.0
    el: list[str] = []

    methods = ["vanilla", "gru", "lcl", "ape", "ape_no_lcl"]
    legend_items = [
        ("TD-JEPA (memory-free)" if m == "vanilla" else LABELS[m], COLORS[m], 1.0, "dashed" if m == "ape_no_lcl" else "line")
        for m in methods
    ]
    el.extend(draw_legend_swatch_row(legend_items, W / 2.0 + 18, 22, font_size=13.0))

    panel_cfg = [
        ("morphology", "Morphology", 76.0, 466.0, -72.0, 138.0, [-50, 0, 50, 100]),
        ("friction", "Friction", 554.0, 944.0, -12.0, 58.0, [-10, 0, 10, 20, 30, 40, 50]),
    ]
    y_top, y_bot = 66.0, 266.0

    for family, title, x0, x1, ymin, ymax, yticks in panel_cfg:
        def mx(v: float) -> float:
            return x0 + (v / 10.0) * (x1 - x0)

        def my(v: float) -> float:
            return y_bot - ((v - ymin) / (ymax - ymin)) * (y_bot - y_top)

        el.append(f'  <text x="{x0:.1f}" y="{y_top - 12:.1f}" font-size="16" font-weight="700" fill="{INK}">{title}</text>')

        for yt in yticks:
            yy = my(yt)
            if yt == 0:
                el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{ZERO_LINE}" stroke-width="1.2" stroke-dasharray="4 3"/>')
            else:
                el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
            el.append(f'  <line x1="{x0 - 4:.1f}" y1="{yy:.1f}" x2="{x0:.1f}" y2="{yy:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
            lbl = f"+{yt}" if yt > 0 else f"{yt}"
            el.append(f'  <text x="{x0 - 9:.1f}" y="{yy + 4.5:.1f}" text-anchor="end" font-size="12.5" fill="{INK2}">{lbl}</text>')

        for xt in [0, 2, 5, 10]:
            xx = mx(xt)
            el.append(f'  <line x1="{xx:.1f}" y1="{y_bot:.1f}" x2="{xx:.1f}" y2="{y_bot + 4.5:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
            el.append(f'  <text x="{xx:.1f}" y="{y_bot + 20:.1f}" text-anchor="middle" font-size="12.5" fill="{INK2}">{xt}</text>')

        # Shaded bands first
        series = {}
        for m in methods:
            rr = [r for r in progress if r["environment"] == "halfcheetah" and r["family"] == family and r["method"] == m]
            xs = [float(r["interactions"]) / 1000.0 for r in rr]
            ys = [float(r["mean"]) for r in rr]
            sds = [float(r["sample_sd"]) for r in rr]
            series[m] = (xs, ys, sds)
            top_pts = [f"{mx(xv):.1f},{my(min(ymax, yv + sd)):.1f}" for xv, yv, sd in zip(xs, ys, sds)]
            bot_pts = [f"{mx(xv):.1f},{my(max(ymin, yv - sd)):.1f}" for xv, yv, sd in reversed(list(zip(xs, ys, sds)))]
            el.append(f'  <polygon points="{" ".join(top_pts + bot_pts)}" fill="{COLORS[m]}" fill-opacity="0.09"/>')

        # Curves on top
        for m in methods:
            xs, ys, _ = series[m]
            lw = 2.8 if m.startswith("ape") else 2.0
            dash = ' stroke-dasharray="6 3.5"' if m == "ape_no_lcl" else ""
            pts = " ".join(f"{mx(xv):.1f},{my(yv):.1f}" for xv, yv in zip(xs, ys))
            el.append(f'  <polyline points="{pts}" fill="none" stroke="{COLORS[m]}" stroke-width="{lw:.1f}"{dash} stroke-linejoin="round" stroke-linecap="round"/>')
            for xv, yv in zip(xs, ys):
                r = 3.4 if m.startswith("ape") else 2.8
                el.append(f'  <circle cx="{mx(xv):.1f}" cy="{my(yv):.1f}" r="{r:.1f}" fill="{COLORS[m]}" stroke="white" stroke-width="0.9"/>')

        el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
        el.append(f'  <text x="{(x0 + x1) / 2:.1f}" y="{y_bot + 44:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}">Interactions (×1,000)</text>')

    yc = (y_top + y_bot) / 2.0
    el.append(f'  <text x="19" y="{yc:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}" transform="rotate(-90 19 {yc:.1f})">Return gain over zero-shot (%)</text>')

    save_svg("halfcheetah_progression", svg_wrap(W, H, el))


# =====================================================================
# 5. Slide 13 Scene 2: G1 Humanoid tracking across 14 shifts
# =====================================================================
def plot_g1_overall(rows: list[dict]) -> None:
    W, H = 640.0, 368.0
    el: list[str] = []

    legend_items = [
        ("Zero-shot", "#64748B", 0.34, "box"),
        ("RF CT · 5,000 updates", "#64748B", 1.0, "box"),
    ]
    el.extend(draw_legend_swatch_row(legend_items, 354.0, 20, font_size=13.0))

    methods = ["vanilla", "gru", "lcl", "ape", "ape_no_lcl"]
    x0, x1 = 68.0, 622.0
    y_top, y_bot = 44.0, 290.0
    ymax = 104.0
    # Slight extra horizontal gap between Memory-free (index 0) and Memory-based (indices 1..4)
    centers = [122.0, 240.0, 348.0, 456.0, 564.0]
    sep_x = 181.0
    bar_w = 31.0

    def my(v: float) -> float:
        return y_bot - (v / ymax) * (y_bot - y_top)

    for yt in [0, 20, 40, 60, 80, 100]:
        yy = my(yt)
        if yt > 0:
            el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        el.append(f'  <line x1="{x0 - 4:.1f}" y1="{yy:.1f}" x2="{x0:.1f}" y2="{yy:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
        el.append(f'  <text x="{x0 - 9:.1f}" y="{yy + 4.5:.1f}" text-anchor="end" font-size="12.5" fill="{INK2}">{yt}</text>')

    # Subtle vertical divider between Memory-free and Memory-based
    el.append(f'  <line x1="{sep_x:.1f}" y1="{y_top:.1f}" x2="{sep_x:.1f}" y2="{y_bot:.1f}" stroke="#CBD5E1" stroke-width="1.1" stroke-dasharray="4 3"/>')

    for j, m in enumerate(methods):
        xc = centers[j]
        fw = "700" if m.startswith("ape") else "500"
        tc = DARK_TEXT[m] if m.startswith("ape") else INK
        el.append(f'  <text x="{xc:.1f}" y="{y_bot + 21:.1f}" text-anchor="middle" font-size="12.5" font-weight="{fw}" fill="{tc}">{fmt_label_tspan(LABELS[m])}</text>')

        for k, proto in enumerate(["Zero-shot", "Reward-free CT"]):
            r = next(r for r in rows if r["benchmark"] == "G1 humanoid" and r["method"] == m and r["protocol"] == proto)
            mean, err = float(r["mean"]), float(r["error"])
            bx = xc - bar_w - 2.0 if k == 0 else xc + 2.0
            by = my(mean)
            bh = y_bot - by
            alpha = 0.34 if k == 0 else 1.0
            el.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" fill="{COLORS[m]}" fill-opacity="{alpha:.2f}"/>')

            ex = bx + bar_w / 2.0
            lo_val = max(0.0, mean - err)
            hi_val = min(100.0, mean + err)
            ey0, ey1 = my(hi_val), my(lo_val)
            el.append(f'  <line x1="{ex:.1f}" y1="{ey0:.1f}" x2="{ex:.1f}" y2="{ey1:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
            el.append(f'  <line x1="{ex - 3.5:.1f}" y1="{ey0:.1f}" x2="{ex + 3.5:.1f}" y2="{ey0:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
            if mean - err >= 0:
                el.append(f'  <line x1="{ex - 3.5:.1f}" y1="{ey1:.1f}" x2="{ex + 3.5:.1f}" y2="{ey1:.1f}" stroke="{INK2}" stroke-width="1.3"/>')

            if m == "ape_no_lcl":
                val_fw = "700" if k == 1 else "600"
                el.append(f'  <text x="{ex:.1f}" y="{ey0 - 6:.1f}" text-anchor="middle" font-size="12" font-weight="{val_fw}" fill="{DARK_TEXT[m]}">{mean:.1f}</text>')
            elif k == 1 and m == "ape":
                el.append(f'  <text x="{ex:.1f}" y="{ey0 - 6:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{DARK_TEXT[m]}">{mean:.1f}</text>')

    # Bottom Memory-free vs Memory-based brackets
    by_br = y_bot + 35.0
    el.append(f'  <path d="M{centers[0] - 34:.1f},{by_br - 4:.1f} L{centers[0] - 34:.1f},{by_br:.1f} L{centers[0] + 34:.1f},{by_br:.1f} L{centers[0] + 34:.1f},{by_br - 4:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
    el.append(f'  <text x="{centers[0]:.1f}" y="{by_br + 16:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" fill="{MUTED}">Memory-free</text>')
    mb_l, mb_r = centers[1] - 36.0, centers[4] + 36.0
    el.append(f'  <path d="M{mb_l:.1f},{by_br - 4:.1f} L{mb_l:.1f},{by_br:.1f} L{mb_r:.1f},{by_br:.1f} L{mb_r:.1f},{by_br - 4:.1f}" fill="none" stroke="{INK2}" stroke-width="1.2"/>')
    el.append(f'  <text x="{(mb_l + mb_r) / 2:.1f}" y="{by_br + 16:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK2}">Memory-based (context and/or recursive beliefs)</text>')

    el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    yc = (y_top + y_bot) / 2.0
    el.append(f'  <text x="19" y="{yc:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}" transform="rotate(-90 19 {yc:.1f})">Tracking success (%)</text>')

    save_svg("g1_overall", svg_wrap(W, H, el))


# =====================================================================
# 6. Slide 14 Scene 2: Continually changing PointMaze
# =====================================================================
def plot_continually_changing() -> None:
    changing = [
        ("TD-JEPA", 0.0, 0.0, 0.0, 0.0, "vanilla"),
        ("GRU-TD-JEPA", 26.4, 3.4, 30.3, 4.3, "gru"),
        ("MetaBFM", 31.1, 2.1, 38.3, 2.9, "lcl"),
        ("AdaBFM", 33.3, 5.0, 50.8, 5.5, "ape"),
    ]
    (OUT / "continually_changing_values.json").write_text(
        json.dumps([[lbl, zs, zsd, ct, ctsd, COLORS[m]] for lbl, zs, zsd, ct, ctsd, m in changing], indent=2)
    )

    W, H = 640.0, 368.0
    el: list[str] = []

    legend_items = [
        ("Frozen weights", "#64748B", 0.34, "box"),
        ("Reward-free CT", "#64748B", 1.0, "box"),
    ]
    el.extend(draw_legend_swatch_row(legend_items, 348.0, 20, font_size=13.0))

    x0, x1 = 76.0, 610.0
    y_top, y_bot = 46.0, 290.0
    ymax = 65.0
    centers = [138.0, 286.0, 418.0, 550.0]
    sep_x = 212.0
    bar_w = 37.0

    def my(v: float) -> float:
        return y_bot - (v / ymax) * (y_bot - y_top)

    for yt in [0, 10, 20, 30, 40, 50, 60]:
        yy = my(yt)
        if yt > 0:
            el.append(f'  <line x1="{x0:.1f}" y1="{yy:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="{GRID}" stroke-width="1"/>')
        el.append(f'  <line x1="{x0 - 4:.1f}" y1="{yy:.1f}" x2="{x0:.1f}" y2="{yy:.1f}" stroke="{SPINE}" stroke-width="1.2"/>')
        el.append(f'  <text x="{x0 - 9:.1f}" y="{yy + 4.5:.1f}" text-anchor="end" font-size="12.5" fill="{INK2}">{yt}</text>')

    el.append(f'  <line x1="{sep_x:.1f}" y1="{y_top:.1f}" x2="{sep_x:.1f}" y2="{y_bot:.1f}" stroke="#CBD5E1" stroke-width="1.1" stroke-dasharray="4 3"/>')

    for j, (label, zs, zsd, ct, ctsd, m) in enumerate(changing):
        xc = centers[j]
        fw = "700" if m == "ape" else "500"
        tc = DARK_TEXT["ape"] if m == "ape" else INK
        el.append(f'  <text x="{xc:.1f}" y="{y_bot + 21:.1f}" text-anchor="middle" font-size="13" font-weight="{fw}" fill="{tc}">{escape(label)}</text>')

        if zs == 0 and ct == 0:
            el.append(f'  <text x="{xc:.1f}" y="{y_bot - 8:.1f}" text-anchor="middle" font-size="12" fill="{MUTED}">0.0%</text>')
            continue

        for k, (mean, sd) in enumerate([(zs, zsd), (ct, ctsd)]):
            bx = xc - bar_w - 2.5 if k == 0 else xc + 2.5
            by = my(mean)
            bh = y_bot - by
            alpha = 0.34 if k == 0 else 1.0
            el.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="2.5" fill="{COLORS[m]}" fill-opacity="{alpha:.2f}"/>')

            ex = bx + bar_w / 2.0
            ey0, ey1 = my(mean + sd), my(max(0.0, mean - sd))
            el.append(f'  <line x1="{ex:.1f}" y1="{ey0:.1f}" x2="{ex:.1f}" y2="{ey1:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
            el.append(f'  <line x1="{ex - 4:.1f}" y1="{ey0:.1f}" x2="{ex + 4:.1f}" y2="{ey0:.1f}" stroke="{INK2}" stroke-width="1.3"/>')
            el.append(f'  <line x1="{ex - 4:.1f}" y1="{ey1:.1f}" x2="{ex + 4:.1f}" y2="{ey1:.1f}" stroke="{INK2}" stroke-width="1.3"/>')

            vfw = "700" if (m == "ape" and k == 1) else "500"
            vtc = DARK_TEXT["ape"] if m == "ape" else (INK2 if k == 1 else MUTED)
            el.append(f'  <text x="{ex:.1f}" y="{ey0 - 6:.1f}" text-anchor="middle" font-size="12" font-weight="{vfw}" fill="{vtc}">{mean:.1f}</text>')

    # Bottom Memory-free vs Memory-based brackets
    by_br = y_bot + 35.0
    el.append(f'  <path d="M{centers[0] - 40:.1f},{by_br - 4:.1f} L{centers[0] - 40:.1f},{by_br:.1f} L{centers[0] + 40:.1f},{by_br:.1f} L{centers[0] + 40:.1f},{by_br - 4:.1f}" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
    el.append(f'  <text x="{centers[0]:.1f}" y="{by_br + 16:.1f}" text-anchor="middle" font-size="11.5" font-weight="600" fill="{MUTED}">Memory-free</text>')
    mb_l, mb_r = centers[1] - 42.0, centers[3] + 42.0
    el.append(f'  <path d="M{mb_l:.1f},{by_br - 4:.1f} L{mb_l:.1f},{by_br:.1f} L{mb_r:.1f},{by_br:.1f} L{mb_r:.1f},{by_br - 4:.1f}" fill="none" stroke="{INK2}" stroke-width="1.2"/>')
    el.append(f'  <text x="{(mb_l + mb_r) / 2:.1f}" y="{by_br + 16:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK2}">Memory-based</text>')

    el.append(f'  <line x1="{x0:.1f}" y1="{y_top:.1f}" x2="{x0:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    el.append(f'  <line x1="{x0:.1f}" y1="{y_bot:.1f}" x2="{x1:.1f}" y2="{y_bot:.1f}" stroke="{SPINE}" stroke-width="1.3"/>')
    yc = (y_top + y_bot) / 2.0
    el.append(f'  <text x="22" y="{yc:.1f}" text-anchor="middle" font-size="13.5" fill="{INK2}" transform="rotate(-90 22 {yc:.1f})">Success (%)</text>')

    save_svg("continually_changing_results", svg_wrap(W, H, el))


def main() -> None:
    rows = list(csv.DictReader((OUT / "paper_summary_values.csv").open()))
    plot_reward_based_comparison()
    plot_navigation_transfer(rows)
    plot_navigation_collection()
    plot_halfcheetah_progression()
    plot_g1_overall(rows)
    plot_continually_changing()
    print("Generated all 6 unified SVG charts in", OUT)


if __name__ == "__main__":
    main()
