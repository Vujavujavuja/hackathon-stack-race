"""Charts for the extra analyses, in the treemap's house style:

stack_waterfall   horizontal waterfall: mean technologies per project, P1 -> P2, by bucket
winner_lift       forest plot: wins / expected wins per technology with 95% CI, P2 vs P1
topics_slope      slope chart: share of write-ups per topic, P1 -> P2
challenge_terms   dumbbell chart: share of "Challenges" sections using a term, P1 -> P2

Each chart is written at 1080x1350 and 1080x1080 as PNG and SVG, with a .data.json recording
what is plotted (verify compares it with findings_figures.json).
"""
from __future__ import annotations

import json
import logging
import math

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

from .chart import (BG, FOOTER, GREEN, GREY, HEADLINE, INK, MUTED, NEW_GREEN, RED, SANS, SANS_BOLD,
                    SANS_MED, SERIF, SYMBOL, pt, text_w)
from .config import CHARTS, DATA

log = logging.getLogger("hackrace.chart")
SIZES = [(1080, 1350), (1080, 1080)]
M = 44
P1_LABEL, P2_LABEL = "Dec 2021 to Nov 2022", "Dec 2025 to Nov 2026"
AI_BUCKETS = {"AI models & APIs", "Agent frameworks & vector DBs", "AI coding tools", "Generic AI tags"}
LIGHT = "#BDB7AB"


# --------------------------------------------------------------------------- frame
def canvas(W, H, dpi=100):
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    return fig, ax


def wrap(text, px, prop, width):
    lines, cur = [], ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if cur and text_w(cand, px, prop) > width:
            lines.append(cur)
            cur = word
        else:
            cur = cand
    return lines + [cur]


def header(ax, W, H, paras, dpi=100) -> float:
    hpx = 92 if H > W else 80
    x = M
    for word, col in HEADLINE:
        ax.text(x, M - 6, word.strip(), fontproperties=SERIF, fontsize=pt(hpx, dpi), color=col, va="top", ha="left")
        x += text_w(word.strip(), hpx, SERIF) + hpx * 0.26
    y = M + hpx * 1.08
    fs = 19 if H > W else 17
    lines = [ln for p in paras for ln in wrap(p, fs, SANS, W - 2 * M)]
    for i, s in enumerate(lines):
        ax.text(M, y + i * fs * 1.4, s, fontproperties=SANS, fontsize=pt(fs, dpi), color=MUTED, va="top")
    return y + len(lines) * fs * 1.4 + 26


def footer(ax, W, H, dpi=100):
    ax.text(M, H - M + 4, FOOTER, fontproperties=SANS, fontsize=pt(14.5 if H > W else 13.5, dpi),
            color=MUTED, va="bottom", ha="left")


def legend(ax, items, y, dpi=100, fs=17):
    """items: (label, kind, colour) with kind 'box', 'dot' or 'ring'."""
    x = M
    for label, kind, col in items:
        if kind == "box":
            ax.add_patch(FancyBboxPatch((x, y - 10), 20, 20, boxstyle="round,pad=0,rounding_size=4",
                                        facecolor=col, edgecolor="none"))
        else:
            ax.add_patch(Circle((x + 10, y), 8, facecolor=col if kind == "dot" else BG,
                                edgecolor=col, linewidth=2.2))
        ax.text(x + 30, y, label, fontproperties=SANS_MED, fontsize=pt(fs, dpi), color=INK, va="center_baseline")
        x += 30 + text_w(label, fs, SANS_MED) + 34


def save(fig, stem, data):
    fig.savefig(stem.with_suffix(".png"), dpi=100, facecolor=BG)
    fig.savefig(stem.with_suffix(".svg"), facecolor=BG)
    plt.close(fig)
    stem.with_suffix(".data.json").write_text(json.dumps(data, indent=1))
    log.info("wrote %s", stem.name)


def fmt_signed(v: float) -> str:
    return f"+{v:.2f}" if v >= 0 else f"−{-v:.2f}"


# --------------------------------------------------------------------------- 1. waterfall
def stack_waterfall(e, W, H):
    s = e["stack"]
    m1, m2 = s["mean_technologies"]["P1"], s["mean_technologies"]["P2"]
    rows = sorted(s["buckets"], key=lambda b: (-b["change"], b["bucket"]))
    big = [b for b in rows if abs(b["change"]) >= 0.03]
    small = [b for b in rows if abs(b["change"]) < 0.03]
    steps = [(("Long tail (unmapped tags)" if b["bucket"] == "Unmapped tags" else b["bucket"]), b["change"],
              b["bucket"] in AI_BUCKETS) for b in big]
    if small:
        steps.append(("Everything else", sum(b["change"] for b in small), False))
    fig, ax = canvas(W, H)
    n = s["tagged_projects"]
    top = header(ax, W, H, [
        f"Average number of technologies a project lists, {P1_LABEL} (n = {n['P1']:,}) vs {P2_LABEL} "
        f"(n = {n['P2']:,}), and which kinds account for the change. Each bar starts where the previous one ended."])
    bottom = H - M - 34 - 56
    label_w = 300
    x0, x1 = M + label_w, W - M - 70
    vmax = math.ceil(max(m1, m2) + 0.5)
    sx = (x1 - x0) / vmax
    nrows = len(steps) + 2
    rh = (bottom - top - 56) / nrows
    bh = rh * 0.62
    fs = min(19, rh * 0.42)
    # grid
    for v in range(0, vmax + 1, 2 if vmax > 6 else 1):
        gx = x0 + v * sx
        ax.plot([gx, gx], [top, top + nrows * rh], color="#DDD8CE", lw=1, zorder=0)
        ax.text(gx, top + nrows * rh + 8, f"{v}", fontproperties=SANS, fontsize=pt(15, 100), color=MUTED,
                ha="center", va="top")
    data = []

    def bar(i, a, b, col, label, value, bold=False):
        y = top + i * rh + (rh - bh) / 2
        lo, hi = min(a, b), max(a, b)
        ax.add_patch(FancyBboxPatch((x0 + lo * sx, y), max((hi - lo) * sx, 1.5), bh,
                                    boxstyle="round,pad=0,rounding_size=3", facecolor=col, edgecolor="none"))
        ax.text(x0 - 14, y + bh / 2, label, fontproperties=SANS_BOLD if bold else SANS_MED, fontsize=pt(fs, 100),
                color=INK, ha="right", va="center_baseline")
        ax.text(x0 + hi * sx + 8, y + bh / 2, value, fontproperties=SANS_BOLD, fontsize=pt(fs, 100),
                color=INK if bold else col, ha="left", va="center_baseline")
        return y

    yprev = bar(0, 0, m1, LIGHT, P1_LABEL, f"{m1:.2f}", bold=True)
    data.append({"row": P1_LABEL, "from": 0, "to": round(m1, 4)})
    cum = m1
    for i, (label, ch, ai) in enumerate(steps, start=1):
        col = RED if ch < 0 else (NEW_GREEN if ai else GREEN)
        y = bar(i, cum, cum + ch, col, label, fmt_signed(ch))
        ax.plot([x0 + cum * sx] * 2, [yprev + bh, y], color=MUTED, lw=1, zorder=0)
        data.append({"row": label, "from": round(cum, 4), "to": round(cum + ch, 4), "change": round(ch, 4)})
        cum += ch
        yprev = y
    y = bar(nrows - 1, 0, m2, INK, P2_LABEL, f"{m2:.2f}", bold=True)
    ax.plot([x0 + cum * sx] * 2, [yprev + bh, y], color=MUTED, lw=1, zorder=0)
    data.append({"row": P2_LABEL, "from": 0, "to": round(m2, 4)})
    ax.text(x0 + vmax * sx / 2, top + nrows * rh + 30, "technologies per project", fontproperties=SANS,
            fontsize=pt(15, 100), color=MUTED, ha="center", va="top")
    legend(ax, [("AI-related increase", "box", NEW_GREEN), ("Other increase", "box", GREEN),
                ("Decrease", "box", RED)], bottom + 34)
    footer(ax, W, H)
    return fig, {"rows": data, "end_matches_p2": abs(cum - m2) < 1e-3}


# --------------------------------------------------------------------------- 2. forest plot
def winner_lift(e, W, H):
    x = e["winners"]
    nshow = 25 if H > W else 18
    rows = sorted(x["rows"], key=lambda r: (-r["p2_projects"], r["canonical"]))[:nshow]
    rows = sorted(rows, key=lambda r: (-r["p2_lift"], r["canonical"]))
    pop = x["population"]
    fig, ax = canvas(W, H)
    top = header(ax, W, H, [
        f"Wins relative to expectation inside the same hackathons, adjusted for how many tags a project lists. "
        f"1.0 = wins as often as similar projects. {P2_LABEL}: {pop['P2']['winners']:,} winning projects of "
        f"{pop['P2']['projects']:,}; {P1_LABEL}: {pop['P1']['winners']:,} of {pop['P1']['projects']:,}. "
        f"The {len(rows)} technologies used by most projects."])
    bottom = H - M - 34 - 56
    label_w, right_w = 220, 120
    x0, x1 = M + label_w, W - M - right_w
    lo_v, hi_v = 0.25, 4.0
    vals = [v for r in rows for v in ((r["p2_ci95"] or [1, 1]) + [r["p1_lift"] or 1])]
    lo_v = min(lo_v, max(2 ** math.floor(math.log2(max(min(vals), 0.05))), 0.125))   # CIs below are clipped
    hi_v = max(hi_v, 2 ** math.ceil(math.log2(max(vals))))

    def X(v):
        v = min(max(v, lo_v), hi_v)
        return x0 + (math.log(v) - math.log(lo_v)) / (math.log(hi_v) - math.log(lo_v)) * (x1 - x0)
    hdr = top + 4
    ax.text(x1 + right_w, hdr, "Wins from a prize\nnamed after it", fontproperties=SANS_MED, fontsize=pt(14, 100),
            color=MUTED, ha="right", va="top", linespacing=1.15)
    top = hdr + 46
    rh = (bottom - top - 40) / len(rows)
    fs = min(18, rh * 0.5)
    t = lo_v
    while t <= hi_v + 1e-9:
        ax.plot([X(t)] * 2, [top, top + len(rows) * rh], color=INK if abs(t - 1) < 1e-9 else "#DDD8CE",
                lw=1.6 if abs(t - 1) < 1e-9 else 1, ls="--" if abs(t - 1) < 1e-9 else "-", zorder=0)
        ax.text(X(t), top + len(rows) * rh + 8, f"{t:g}×", fontproperties=SANS, fontsize=pt(15, 100),
                color=MUTED, ha="center", va="top")
        t *= 2
    data = []
    for i, r in enumerate(rows):
        cy = top + (i + 0.5) * rh
        if i % 2 == 0:
            ax.add_patch(FancyBboxPatch((M, cy - rh / 2), W - 2 * M, rh, boxstyle="round,pad=0,rounding_size=4",
                                        facecolor="#E7E2D8", edgecolor="none", zorder=-1))
        lo, hi = r["p2_ci95"]
        col = GREEN if lo > 1 else RED if hi < 1 else INK
        ax.text(x0 - 14, cy, r["canonical"].replace(" (generic tag)", " (tag)"), fontproperties=SANS_MED,
                fontsize=pt(fs, 100), color=INK, ha="right", va="center_baseline")
        ax.plot([X(lo), X(hi)], [cy, cy], color=col, lw=2.4, solid_capstyle="round", zorder=2)
        if r["p1_lift"] is not None:
            ax.add_patch(Circle((X(r["p1_lift"]), cy), rh * 0.2, facecolor=BG, edgecolor=MUTED, lw=2, zorder=3))
        ax.add_patch(Circle((X(r["p2_lift"]), cy), rh * 0.22, facecolor=col, edgecolor="none", zorder=4))
        named = f"{r['p2_named_prize_wins']} of {r['p2_winners']}"
        ax.text(x1 + right_w, cy, named, fontproperties=SANS, fontsize=pt(fs * 0.9, 100), color=MUTED,
                ha="right", va="center_baseline")
        data.append({"name": r["canonical"], "p2_lift": r["p2_lift"], "p2_ci95": r["p2_ci95"],
                     "p1_lift": r["p1_lift"], "colour": col, "named": named})
    legend(ax, [(f"{P2_LABEL}, with 95% CI", "dot", INK), (P1_LABEL, "ring", MUTED)], bottom + 34, fs=16)
    footer(ax, W, H)
    return fig, {"rows": data}


# --------------------------------------------------------------------------- 3. slope chart
def spread(ys, gap, lo, hi):
    """Push label positions apart to at least `gap`, keeping order, within [lo, hi]."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    pos = [ys[i] for i in order]
    for _ in range(200):
        moved = False
        for k in range(1, len(pos)):
            if pos[k] - pos[k - 1] < gap:
                mid = (pos[k] + pos[k - 1]) / 2
                pos[k - 1], pos[k] = mid - gap / 2, mid + gap / 2
                moved = True
        pos = [min(max(p, lo), hi) for p in pos]
        if not moved:
            break
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


def topics_slope(e, W, H):
    tp = e["topics"]
    c = tp["cuts"]["all"]
    names = list(c["P1"]["topics"])
    fig, ax = canvas(W, H)
    top = header(ax, W, H, [
        f"Share of project write-ups about each topic, {P1_LABEL} (n = {c['P1']['writeups']:,}) vs {P2_LABEL} "
        f"(n = {c['P2']['writeups']:,}). Keyword rules on each project's title and the first "
        f"{tp['rules']['lead_words']} words of its write-up; a project can have several topics."])
    bottom = H - M - 34 - 56
    xa, xb = M + 330, W - M - 330
    ytop, ybot = top + 40, bottom - 10
    vmax = max(max(c[p]["topics"][n]["pct"] for n in names) for p in ("P1", "P2"))
    vmax = math.ceil(vmax / 5) * 5

    def Y(v):
        return ybot - v / vmax * (ybot - ytop)
    for xx, lab in ((xa, P1_LABEL), (xb, P2_LABEL)):
        ax.plot([xx, xx], [ytop, ybot], color="#CFC9BD", lw=1.5, zorder=0)
        ax.text(xx, ytop - 16, lab, fontproperties=SANS_BOLD, fontsize=pt(17, 100), color=INK, ha="center", va="bottom")
    fs = 15.5 if H > W else 14
    gap = fs * 1.25
    rows = []
    for n in names:
        a, b = c["P1"]["topics"][n], c["P2"]["topics"][n]
        col = GREEN if b["ci95"][0] > a["ci95"][1] else RED if b["ci95"][1] < a["ci95"][0] else LIGHT
        rows.append((n, a["pct"], b["pct"], col))
    la = spread([Y(r[1]) for r in rows], gap, ytop, ybot)
    lb = spread([Y(r[2]) for r in rows], gap, ytop, ybot)
    data = []
    for (n, a, b, col), ya, yb in sorted(zip(rows, la, lb), key=lambda z: z[0][3] != LIGHT):
        label = n + (" (project type)" if n in tp["types"] else "")
        ink = INK if col != LIGHT else MUTED
        ax.plot([xa, xb], [Y(a), Y(b)], color=col, lw=3.2 if col != LIGHT else 2, zorder=2 if col != LIGHT else 1,
                solid_capstyle="round", ls=(0, (5, 3)) if n in tp["types"] else "-")
        for xx, v in ((xa, a), (xb, b)):
            ax.add_patch(Circle((xx, Y(v)), 5.5, facecolor=col, edgecolor="none", zorder=3))
        ax.text(xa - 14, ya, f"{label}  {a:.1f}%", fontproperties=SANS_MED, fontsize=pt(fs, 100), color=ink,
                ha="right", va="center_baseline")
        ax.text(xb + 14, yb, f"{b:.1f}%  {label}", fontproperties=SANS_MED, fontsize=pt(fs, 100), color=ink,
                ha="left", va="center_baseline")
        data.append({"topic": n, "p1_pct": a, "p2_pct": b, "colour": col})
    legend(ax, [("Rose", "box", GREEN), ("Fell", "box", RED), ("Change within 95% CIs", "box", LIGHT)],
           bottom + 34, fs=16)
    footer(ax, W, H)
    return fig, {"rows": sorted(data, key=lambda d: d["topic"])}


# --------------------------------------------------------------------------- 4. dumbbell chart
def challenge_terms(e, W, H):
    ch = e["challenges"]
    k = 12 if H > W else 9
    rising, falling = ch["rising"][:k], ch["falling"][:k]
    fig, ax = canvas(W, H)
    top = header(ax, W, H, [
        f"Share of \"Challenges we ran into\" sections that use a word, {P1_LABEL} "
        f"(n = {ch['sections']['P1']:,}) vs {P2_LABEL} (n = {ch['sections']['P2']:,}). First "
        f"{ch['min_words']} words of each section; the {k} words that rose and fell most (weighted log-odds)."])
    bottom = H - M - 34 - 56
    label_w, col_w = 170, 170
    x0, x1 = M + label_w, W - M - col_w
    vmax = max(max(r["p1_pct"], r["p2_pct"]) for r in rising + falling)
    vmax = math.ceil(vmax / 5) * 5

    def X(v):
        return x0 + v / vmax * (x1 - x0)
    section_h = 40
    rh = (bottom - top - 2 * section_h - 40) / (len(rising) + len(falling))
    fs = min(18, rh * 0.52)
    y = top
    data = []
    for title, rows, col in (("Used more in recent challenge sections", rising, GREEN),
                             ("Used less", falling, RED)):
        ax.text(M, y + 8, title, fontproperties=SANS_BOLD, fontsize=pt(18, 100), color=col, va="top")
        y += section_h
        for r in rows:
            cy = y + rh / 2
            ax.plot([x0, x1], [cy, cy], color="#E2DDD3", lw=1, zorder=0)
            ax.text(x0 - 14, cy, r["term"], fontproperties=SANS_MED, fontsize=pt(fs, 100), color=INK,
                    ha="right", va="center_baseline")
            a, b = X(r["p1_pct"]), X(r["p2_pct"])
            ax.plot([a, b], [cy, cy], color=col, lw=3, alpha=0.55, solid_capstyle="round", zorder=1)
            ax.add_patch(Circle((a, cy), rh * 0.2, facecolor=BG, edgecolor=MUTED, lw=2, zorder=2))
            ax.add_patch(Circle((b, cy), rh * 0.22, facecolor=col, edgecolor="none", zorder=3))
            p2s, p1s, vf = f"{r['p2_pct']:.1f}%", f"{r['p1_pct']:.1f}%", fs * 0.85
            ax.text(W - M, cy, p2s, fontproperties=SANS_BOLD, fontsize=pt(vf, 100), color=col,
                    ha="right", va="center_baseline")
            xr = W - M - text_w(p2s, vf, SANS_BOLD) - 6
            ax.text(xr, cy, "→", fontproperties=SYMBOL, fontsize=pt(vf * 0.8, 100), color=MUTED,
                    ha="right", va="center_baseline")       # DM Sans has no arrow glyph
            xr -= text_w("→", vf * 0.8, SYMBOL) + 6
            ax.text(xr, cy, p1s, fontproperties=SANS, fontsize=pt(vf, 100), color=MUTED,
                    ha="right", va="center_baseline")
            data.append({"term": r["term"], "p1_pct": r["p1_pct"], "p2_pct": r["p2_pct"]})
            y += rh
    for v in range(0, vmax + 1, 5):
        ax.text(X(v), y + 8, f"{v}%", fontproperties=SANS, fontsize=pt(15, 100), color=MUTED, ha="center", va="top")
    legend(ax, [(P1_LABEL, "ring", MUTED), (P2_LABEL, "dot", INK)], bottom + 34, fs=16)
    footer(ax, W, H)
    return fig, {"rows": data}


CHARTS_EXTRA = {"stack_waterfall": stack_waterfall, "winner_lift": winner_lift,
                "topics_slope": topics_slope, "challenge_terms": challenge_terms}


def run() -> None:
    plt.rcParams["svg.fonttype"] = "path"
    e = json.loads((DATA / "findings_figures.json").read_text())["extras"]
    for name, fn in CHARTS_EXTRA.items():
        for W, H in SIZES:
            fig, data = fn(e, W, H)
            save(fig, CHARTS / f"{name}_{W}x{H}", data)
    topics_paper(e)


# --------------------------------------------------------------------------- plain figure
PAPER_HIGHLIGHT = ["AI agent or assistant", "Web3 & crypto", "Games & entertainment"]


def topics_paper(e) -> dict:
    """Plain matplotlib slope chart of topic shares, P1 -> P2: no house style or headline;
    a one-line source note. Only PAPER_HIGHLIGHT is coloured and labelled (blue = rose,
    red = fell); every other topic is a thin unlabelled grey line. PNG (300 dpi), SVG, PDF."""
    c = e["topics"]["cuts"]["all"]
    names = list(c["P1"]["topics"])
    with plt.rc_context({"font.family": "serif", "font.serif": ["DejaVu Serif"], "font.size": 9,
                         "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "none"}):
        fig, ax = plt.subplots(figsize=(6.5, 6.0))
        vmax = max(c[p]["topics"][n]["pct"] for p in ("P1", "P2") for n in names)
        ytop = math.ceil(vmax / 5) * 5
        gap = ytop * 0.035
        rows = [(n, c["P1"]["topics"][n]["pct"], c["P2"]["topics"][n]["pct"]) for n in names]
        hi = [r for r in rows if r[0] in PAPER_HIGHLIGHT]
        for n, a, b in rows:
            if n not in PAPER_HIGHLIGHT:
                ax.plot([0, 1], [a, b], color="0.82", lw=0.9, marker="o", ms=2.2, zorder=1)
        la = spread([r[1] for r in hi], gap, 0, ytop)
        lb = spread([r[2] for r in hi], gap, 0, ytop)
        for (n, a, b), ya, yb in zip(hi, la, lb):
            col = "tab:blue" if b > a else "tab:red"
            ax.plot([0, 1], [a, b], color=col, lw=2.0, marker="o", ms=4.5, zorder=3)
            ax.text(-0.04, ya, f"{n}  {a:.1f}", ha="right", va="center", fontsize=9, color=col)
            ax.text(1.04, yb, f"{b:.1f}  {n}", ha="left", va="center", fontsize=9, color=col)
        ax.set_xlim(-0.8, 1.8)
        ax.set_ylim(0, ytop * 1.03)
        ax.set_xticks([0, 1], [P1_LABEL, P2_LABEL])
        ax.spines["bottom"].set_bounds(0, 1)
        ax.spines["left"].set_visible(False)
        ax.set_yticks([])
        for xx in (0, 1):
            ax.axvline(xx, color="0.85", lw=0.8, zorder=0)
        ax.text(-0.8, ytop * 1.03, "Share of project write-ups (%)", ha="left", va="top", fontsize=9)
        ax.text(-0.8, ytop * 0.975, f"A project can match several topics, so shares do not sum to 100%.\n"
                f"Grey: the other {len(rows) - len(hi)} topics.", ha="left", va="top", fontsize=7.5, color="0.4")
        fig.tight_layout(rect=(0, 0.035, 1, 1))
        fig.text(0.02, 0.012, "Source: Devpost project pages; Hugging Face dataset alvanlii/devpost-hackathon-projects.",
                 ha="left", va="bottom", fontsize=7, color="0.35")
        stem = CHARTS / "topics_paper"
        for ext, kw in ((".png", {"dpi": 300}), (".svg", {}), (".pdf", {})):
            fig.savefig(stem.with_suffix(ext), **kw)
        plt.close(fig)
    data = {"highlighted": PAPER_HIGHLIGHT, "rows": [{"topic": n, "p1_pct": a, "p2_pct": b} for n, a, b in rows]}
    stem.with_suffix(".data.json").write_text(json.dumps(data, indent=1))
    return data
