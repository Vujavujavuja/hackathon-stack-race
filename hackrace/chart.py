"""Chart stage: squarified treemaps of P2 share coloured by rank change vs P1.

Writes charts/treemap_<cut>_<W>x<H>.png and .svg, plus a .tiles.json per chart recording
what each tile shows (verify checks those labels against the rankings CSVs) and
charts/hidden_tiles.log listing which tile elements were hidden for lack of space.
"""
from __future__ import annotations

import io
import json
import re
import logging
import os
from pathlib import Path

os.environ.setdefault("DYLD_FALLBACK_LIBRARY_PATH", "/opt/homebrew/lib:/usr/local/lib")

import httpx  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import squarify  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from matplotlib.textpath import TextPath  # noqa: E402

from .config import ASSETS, CHARTS, DATA  # noqa: E402

log = logging.getLogger("hackrace.chart")

BG = "#EFEBE3"
GREEN = "#1E9E4A"
RED = "#D93A2F"
GREY = "#D6D2C8"
NEW_GREEN = "#0B5E2C"
INK = "#1F1D1A"
MUTED = "#6B665E"
FONTS = ASSETS / "fonts"
LOGOS = ASSETS / "logos"
SIZES = {(1080, 1350): 40, (1080, 1080): 32}   # canvas -> number of tiles (top by P2 share)
CUT_LABEL = {"all": "All projects", "winners": "Winning projects only",
             "no_ai_sponsor": "Excluding hackathons that mention AI in name, themes or sponsors"}
FOOTER = ("Data: Devpost project pages + HF dataset alvanlii/devpost-hackathon-projects. "
          "P1 Dec 2021 to Nov 2022, P2 Dec 2025 to Nov 2026.")
HEADLINE = [("TITLE ", INK), ("GOES ", INK), ("HERE", RED)]   # placeholder; one word in red

for f in FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
SERIF = FontProperties(fname=str(FONTS / "DMSerifDisplay-Regular.ttf"))
SANS = FontProperties(fname=str(FONTS / "DMSans-Regular.ttf"))
SANS_MED = FontProperties(fname=str(FONTS / "DMSans-Medium.ttf"))
SANS_BOLD = FontProperties(fname=str(FONTS / "DMSans-Bold.ttf"))
SYMBOL = FontProperties(family="DejaVu Sans", weight="bold")   # ▲ ▼ glyphs


# --------------------------------------------------------------------------- logos
def logo_svg(slug: str) -> bytes | None:
    """Simple Icons SVG in brand colour, cached in assets/logos/ (CC0 icon data)."""
    if not slug:
        return None
    LOGOS.mkdir(parents=True, exist_ok=True)
    path, miss = LOGOS / f"{slug}.svg", LOGOS / f"{slug}.missing"
    if path.exists():
        return path.read_bytes()
    if miss.exists():
        return None
    try:
        r = httpx.get(f"https://cdn.simpleicons.org/{slug}", timeout=20, follow_redirects=True)
    except httpx.HTTPError as e:
        log.warning("logo %s: %s", slug, e)
        return None
    if r.status_code == 200 and r.text.lstrip().startswith("<svg"):
        svg = darken_if_light(r.text)
        path.write_text(svg)
        return svg.encode()
    miss.write_text(str(r.status_code))
    return None


def darken_if_light(svg: str) -> str:
    """Logos drawn on a white square: a near-white brand colour would vanish, so use ink."""
    m = re.search(r'fill="#([0-9A-Fa-f]{6})"', svg)
    if not m:
        return svg
    r_, g_, b_ = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
    if 0.2126 * r_ + 0.7152 * g_ + 0.0722 * b_ > 0.85:
        return svg.replace(m.group(0), f'fill="{INK}"')
    return svg


def logo_png(slug: str, px: int = 256):
    svg = logo_svg(slug)
    if svg is None:
        return None
    import cairosvg
    png = cairosvg.svg2png(bytestring=svg, output_width=px, output_height=px)
    return mpimg.imread(io.BytesIO(png), format="png")


# --------------------------------------------------------------------------- helpers
def text_w(s: str, px: float, prop: FontProperties) -> float:
    return TextPath((0, 0), s, size=px, prop=prop).get_extents().width


def pt(px: float, dpi: int) -> float:
    return px * 72 / dpi


def display_name(name: str) -> str:
    return name.replace(" (generic tag)", " (tag)")


def initials(name: str) -> str:
    base = name.split(" (")[0].strip()          # "AI (generic tag)" -> "AI"
    words = [w for w in re.split(r"[\s/.-]+", base) if w and w[0].isalnum()]
    if len(words) >= 2:
        return "".join(w[0] for w in words[:3]).upper()
    caps = [ch for ch in base if ch.isupper() or ch.isdigit()]
    if len(caps) >= 2:
        return "".join(caps[:3])                 # "OpenAI" -> "OAI", "AWS" -> "AWS"
    return base[:2].capitalize()


def delta_label(r) -> tuple[str, str]:
    if r.status == "NEW":
        return "NEW", NEW_GREEN
    ch = r.rank_change
    if pd.isna(ch):
        return "=", GREY
    ch = int(ch)
    if ch > 0:
        return f"▲{ch}", GREEN
    if ch < 0:
        return f"▼{-ch}", RED
    return "=", GREY


def draw_logo(ax, r, x, y, size, dpi):
    ax.add_patch(FancyBboxPatch((x, y), size, size, boxstyle=f"round,pad=0,rounding_size={size * 0.2:.1f}",
                                facecolor="white", edgecolor="none"))
    img = logo_png(r.logo) if r.logo else None
    inset = size * 0.2
    if img is not None:
        ax.imshow(img, extent=(x + inset, x + size - inset, y + size - inset, y + inset),
                  interpolation="lanczos", zorder=3)
    else:
        ini = initials(r.canonical)
        fs_i = size * (0.42 if len(ini) <= 2 else 0.32)
        ax.text(x + size / 2, y + size / 2, ini, fontproperties=SANS_BOLD, fontsize=pt(fs_i, dpi),
                color=INK, ha="center", va="center_baseline", zorder=3)


def draw_delta(ax, label, x, y, fs, ink, dpi, align="center"):
    if label[0] in "▲▼":
        # arrow glyph from DejaVu Sans (DM Sans lacks it), digits in DM Sans
        aw, nw = text_w(label[0], fs * 0.8, SYMBOL), text_w(label[1:], fs, SANS_BOLD)
        start = x - (aw + 2 + nw) / 2 if align == "center" else x
        ax.text(start, y + fs * 0.1, label[0], fontproperties=SYMBOL, fontsize=pt(fs * 0.8, dpi),
                color=ink, ha="left", va="top")
        ax.text(start + aw + 2, y, label[1:], fontproperties=SANS_BOLD, fontsize=pt(fs, dpi),
                color=ink, ha="left", va="top")
    else:
        ax.text(x, y, label, fontproperties=SANS_BOLD, fontsize=pt(fs, dpi), color=ink, ha=align, va="top")


def tile_record(r, label, colour, show, x0, y0, w, h, layout):
    return {"name": r.canonical, "status": r.status,
            "rank_change": None if pd.isna(r.rank_change) else int(r.rank_change),
            "label": label, "colour": colour, "p2_share": float(r.p2_share), "layout": layout,
            "shown": [k for k, v in show.items() if v],
            "rect": [round(x0, 1), round(y0, 1), round(w, 1), round(h, 1)]}


# --------------------------------------------------------------------------- drawing
def draw(cut: str, df: pd.DataFrame, size: tuple[int, int], n_tiles: int, meta: dict, dpi: int = 100):
    W, H = size
    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis("off")
    M = 44

    # headline (placeholder) with one word in red
    hpx = 92 if H > W else 80
    x = M
    for word, col in HEADLINE:
        ax.text(x, M - 6, word.strip(), fontproperties=SERIF, fontsize=pt(hpx, dpi), color=col, va="top", ha="left")
        x += text_w(word.strip(), hpx, SERIF) + hpx * 0.26
    sub_y = M + hpx * 1.08
    paras = [f"{CUT_LABEL[cut]}. Tile size: share of Devpost projects using the technology, "
             f"Dec 2025 to Nov 2026 (n = {meta['n_p2']:,}).",
             f"Colour: change in rank vs Dec 2021 to Nov 2022 (n = {meta['n_p1']:,}). Top {n_tiles} by share."]
    fs_sub = 19 if H > W else 17
    lines = []
    for para in paras:                       # greedy wrap to the canvas width
        cur = ""
        for word in para.split():
            cand = f"{cur} {word}".strip()
            if cur and text_w(cand, fs_sub, SANS) > W - 2 * M:
                lines.append(cur)
                cur = word
            else:
                cur = cand
        lines.append(cur)
    for i, s in enumerate(lines):
        ax.text(M, sub_y + i * fs_sub * 1.4, s, fontproperties=SANS, fontsize=pt(fs_sub, dpi), color=MUTED, va="top")

    top = sub_y + len(lines) * fs_sub * 1.4 + 22
    legend_h, footer_h = 40, 34
    bottom = H - M - footer_h - legend_h - 12
    tw, th = W - 2 * M, bottom - top

    d = df[df.p2_share > 0].sort_values(["p2_share", "canonical"], ascending=[False, True]).head(n_tiles)
    vals = squarify.normalize_sizes(d.p2_share.tolist(), tw, th)
    rects = squarify.squarify(vals, M, top, tw, th)
    gap = 3.0
    tiles, hidden = [], []
    for r, rect in zip(d.itertuples(), rects):
        x0, y0 = rect["x"] + gap, rect["y"] + gap
        w, h = rect["dx"] - 2 * gap, rect["dy"] - 2 * gap
        label, colour = delta_label(r)
        ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=7",
                                    facecolor=colour, edgecolor="none"))
        ink = INK if colour == GREY else "white"
        name = display_name(r.canonical)
        s = min(w, h)
        logo = max(min(0.36 * s, 118), 0)
        fs_name = max(min(0.105 * s + 4, 30), 0)
        fs_delta = fs_name * 0.92
        pad = 6
        show = {"name": True, "delta": True, "logo": True}

        def fits(show, logo, fs_name):
            nw = text_w(name, fs_name, SANS_BOLD) if show["name"] else 0
            dw = text_w(label, fs_delta, SANS_BOLD) if show["delta"] else 0
            hh = (logo if show["logo"] else 0) + (fs_name * 1.45 if show["name"] else 0) \
                + (fs_delta * 1.35 if show["delta"] else 0)
            return max(nw, dw, logo if show["logo"] else 0) + 2 * pad <= w and hh + 2 * pad <= h

        # shrink first, then hide name -> delta -> logo, per the brief
        while not fits(show, logo, fs_name) and fs_name > 11:
            fs_name -= 1
            fs_delta = fs_name * 0.92
            logo = max(min(logo, 2.6 * fs_name + 8), 0)
        for part in ("name", "delta", "logo"):
            if fits(show, logo, fs_name):
                break
            show[part] = False
            if part == "name":                       # give the space back to the logo
                logo = min(0.42 * s, 118)
                while not fits(show, logo, fs_name) and logo > 14:
                    logo -= 2
        if show["logo"] and logo < 14:
            show["logo"] = False
        if not any(show.values()) or not fits(show, logo, fs_name):
            show = {"name": False, "delta": False, "logo": False}
        # wide, short tiles: logo on the left, name and delta on the right, before hiding anything
        horiz = None
        if not show["name"] and w / max(h, 1) >= 1.6:
            for fs in range(int(min(0.32 * h, 22)), 9, -1):
                fd = fs * 0.92
                lg = min(h - 2 * pad, 2.4 * fs + 6)
                nw, dw = text_w(name, fs, SANS_BOLD), text_w(label, fd, SANS_BOLD)
                if lg >= 14 and lg + 8 + max(nw, dw) + 2 * pad <= w and fs * 1.3 + fd * 1.2 + 2 * pad <= h:
                    horiz = (fs, fd, lg)
                    show = {"name": True, "delta": True, "logo": True}
                    break
        hid = [k for k, v in show.items() if not v]
        if hid:
            hidden.append({"tile": r.canonical, "hidden": hid, "w": round(w, 1), "h": round(h, 1)})

        if horiz:
            fs_name, fs_delta, logo = horiz
            nw = max(text_w(name, fs_name, SANS_BOLD), text_w(label, fs_delta, SANS_BOLD))
            lx0 = x0 + (w - (logo + 8 + nw)) / 2
            ly0 = y0 + (h - logo) / 2
            draw_logo(ax, r, lx0, ly0, logo, dpi)
            tx, ty = lx0 + logo + 8, y0 + h / 2 - (fs_name * 1.3 + fs_delta * 1.2) / 2
            ax.text(tx, ty, name, fontproperties=SANS_BOLD, fontsize=pt(fs_name, dpi), color=ink, ha="left", va="top")
            draw_delta(ax, label, tx, ty + fs_name * 1.3, fs_delta, ink, dpi, align="left")
            tiles.append(tile_record(r, label, colour, show, x0, y0, w, h, layout="horizontal"))
            continue
        stack = (logo if show["logo"] else 0) + (fs_name * 1.45 if show["name"] else 0) \
            + (fs_delta * 1.35 if show["delta"] else 0)
        cx, cy = x0 + w / 2, y0 + h / 2 - stack / 2
        if show["logo"]:
            draw_logo(ax, r, cx - logo / 2, cy, logo, dpi)
            cy += logo + (fs_name * 0.3 if show["name"] or show["delta"] else 0)
        if show["name"]:
            ax.text(cx, cy, name, fontproperties=SANS_BOLD, fontsize=pt(fs_name, dpi), color=ink,
                    ha="center", va="top")
            cy += fs_name * 1.3
        if show["delta"]:
            draw_delta(ax, label, cx, cy, fs_delta, ink, dpi, align="center")
        tiles.append(tile_record(r, label, colour, show, x0, y0, w, h, layout="vertical"))

    # legend
    ly = bottom + 18
    lx = M
    for lab, col in (("Lost places", RED), ("Gained places", GREEN), ("No change", GREY), ("New", NEW_GREEN)):
        ax.add_patch(FancyBboxPatch((lx, ly), 22, 22, boxstyle="round,pad=0,rounding_size=4",
                                    facecolor=col, edgecolor="none"))
        ax.text(lx + 32, ly + 11, lab, fontproperties=SANS_MED, fontsize=pt(19, dpi), color=INK, va="center_baseline")
        lx += 32 + text_w(lab, 19, SANS_MED) + 38
    # footer
    ax.text(M, H - M + 4, FOOTER, fontproperties=SANS, fontsize=pt(14.5 if H > W else 13.5, dpi),
            color=MUTED, va="bottom", ha="left")
    return fig, tiles, hidden


def run() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    figs = json.loads((DATA / "findings_figures.json").read_text())
    hidden_log = []
    plt.rcParams["svg.fonttype"] = "path"
    for cut in ("all", "winners", "no_ai_sponsor"):
        df = pd.read_csv(DATA / f"rankings_{cut}.csv", dtype={"p1_rank": "Int64", "p2_rank": "Int64",
                                                              "rank_change": "Int64"}, keep_default_na=True)
        df["logo"] = df["logo"].fillna("")
        meta = {"n_p1": figs["cuts"][cut]["P1"]["tagged_projects"], "n_p2": figs["cuts"][cut]["P2"]["tagged_projects"]}
        for size, n in SIZES.items():
            fig, tiles, hidden = draw(cut, df, size, n, meta)
            stem = CHARTS / f"treemap_{cut}_{size[0]}x{size[1]}"
            fig.savefig(stem.with_suffix(".png"), dpi=100, facecolor=BG)
            fig.savefig(stem.with_suffix(".svg"), facecolor=BG)
            plt.close(fig)
            Path(f"{stem}.tiles.json").write_text(json.dumps(tiles, indent=1))
            for h in hidden:
                hidden_log.append(f"{stem.name}\t{h['tile']}\thidden={','.join(h['hidden'])}\t{h['w']}x{h['h']}px")
            log.info("wrote %s (%d tiles, %d with hidden parts)", stem.name, len(tiles), len(hidden))
    (CHARTS / "hidden_tiles.log").write_text("\n".join(hidden_log) + "\n")
    from . import chart_extras
    chart_extras.run()
