"""Analyze stage: shares, ranks and headline figures per cut; writes rankings CSVs,
data/findings_figures.json and findings.md (rendered by hackrace.report)."""
from __future__ import annotations

import json
import logging
import math

import duckdb
import pandas as pd
import yaml

from .config import ALIASES, DATA, DB_PATH, ROOT, WINDOWS

log = logging.getLogger("hackrace.analyze")

TOP_N = 120
CUTS = {
    "all": "all projects",
    "winners": "winning projects only",
    "no_ai_sponsor": "projects from hackathons whose name, themes, sponsors or host do not mention AI",
}
CUT_FILTER = {
    "all": "TRUE",
    "winners": "p.is_winner",
    "no_ai_sponsor": "NOT h.ai_mentioned",
}
FIGURES = DATA / "findings_figures.json"


def groups() -> dict[str, dict]:
    data = yaml.safe_load(ALIASES.read_text())["canonical"]
    return {k: {"group": v.get("group"), "logo": v.get("logo")} for k, v in data.items()}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(100 * (c - h), 2), round(100 * (c + h), 2))


def cut_projects(con, cut: str) -> pd.DataFrame:
    """Projects in the cut that carry at least one tag (the share denominator)."""
    return con.execute(f"""
        SELECT p.project_url, p.period, p.hackathon_id, p.n_tags_raw, p.is_winner
        FROM projects p JOIN hackathons h USING (hackathon_id)
        WHERE {CUT_FILTER[cut]} AND p.n_tags_raw > 0""").df()


def rankings(con, cut: str) -> pd.DataFrame:
    proj = cut_projects(con, cut)
    tags = con.execute("SELECT DISTINCT project_url, canonical, category FROM tags").df()
    t = tags.merge(proj[["project_url", "period"]], on="project_url")
    denom = proj.groupby("period").size()
    cat = tags.drop_duplicates("canonical").set_index("canonical")["category"]
    out = {}
    for per in WINDOWS:
        c = t[t.period == per].groupby("canonical").project_url.nunique()
        df = pd.DataFrame({"projects": c, "share": 100 * c / denom.get(per, 0)})
        df = df.reset_index().sort_values(["share", "canonical"], ascending=[False, True])
        df["rank"] = range(1, len(df) + 1)
        out[per] = df.set_index("canonical")
    top1 = set(out["P1"].index[out["P1"]["rank"] <= TOP_N])
    top2 = set(out["P2"].index[out["P2"]["rank"] <= TOP_N])
    uni = sorted(top1 | top2)
    g = groups()
    rows = []
    for name in uni:
        r1 = out["P1"].loc[name] if name in out["P1"].index else None
        r2 = out["P2"].loc[name] if name in out["P2"].index else None
        p1_rank = int(r1["rank"]) if r1 is not None else None
        p2_rank = int(r2["rank"]) if r2 is not None else None
        change = (p1_rank - p2_rank) if (p1_rank and p2_rank) else None
        if name not in top1:
            status = "NEW"
        elif name not in top2:
            status = "DROPPED"
        else:
            status = "up" if change > 0 else "down" if change < 0 else "same"
        rows.append({
            "canonical": name, "category": cat.get(name, "other"),
            "group": (g.get(name) or {}).get("group") or "",
            "logo": (g.get(name) or {}).get("logo") or "",
            "p1_projects": int(r1["projects"]) if r1 is not None else 0,
            "p1_share": round(float(r1["share"]), 4) if r1 is not None else 0.0,
            "p1_rank": p1_rank,
            "p2_projects": int(r2["projects"]) if r2 is not None else 0,
            "p2_share": round(float(r2["share"]), 4) if r2 is not None else 0.0,
            "p2_rank": p2_rank,
            "rank_change": change, "status": status,
        })
    df = pd.DataFrame(rows)
    df["share_change_pp"] = (df["p2_share"] - df["p1_share"]).round(4)
    df = df.sort_values(["p2_share", "canonical"], ascending=[False, True]).reset_index(drop=True)
    for c in ("p1_rank", "p2_rank", "rank_change"):
        df[c] = df[c].astype("Int64")
    return df


def any_share(con, cut: str, per: str, where: str) -> tuple[int, int]:
    k, n = con.execute(f"""
        WITH cp AS (SELECT p.project_url FROM projects p JOIN hackathons h USING (hackathon_id)
                    WHERE {CUT_FILTER[cut]} AND p.n_tags_raw > 0 AND p.period = '{per}')
        SELECT (SELECT count(DISTINCT t.project_url) FROM tags t JOIN cp USING (project_url) WHERE {where}),
               (SELECT count(*) FROM cp)""").fetchone()
    return int(k), int(n)


def window_stats(con, cut: str, per: str, grp: dict[str, list[str]]) -> dict:
    n_all, n_hack = con.execute(f"""
        SELECT count(*), count(DISTINCT p.hackathon_id) FROM projects p JOIN hackathons h USING (hackathon_id)
        WHERE {CUT_FILTER[cut]} AND p.period = '{per}'""").fetchone()
    med_raw, med_canon = con.execute(f"""
        WITH cp AS (SELECT p.project_url, p.n_tags_raw FROM projects p JOIN hackathons h USING (hackathon_id)
                    WHERE {CUT_FILTER[cut]} AND p.n_tags_raw > 0 AND p.period = '{per}'),
        cc AS (SELECT project_url, count(DISTINCT canonical) n FROM tags JOIN cp USING (project_url) GROUP BY 1)
        SELECT (SELECT median(n_tags_raw) FROM cp), (SELECT median(n) FROM cc)""").fetchone()
    s = {"projects": int(n_all), "hackathons": int(n_hack),
         "median_tags_raw": float(med_raw) if med_raw is not None else None,
         "median_tags_canonical": float(med_canon) if med_canon is not None else None}

    def q(names):
        return "canonical IN (" + ",".join("'" + x.replace("'", "''") + "'" for x in names) + ")" if names else "FALSE"
    probes = {
        "llm_api": "category = 'LLM/model API'",
        "agent_framework": "category = 'agent framework'",
        "vector_db": "category = 'vector DB'",
        "ai_coding_tool": q(grp.get("AI coding tool", [])),
        "generic_ai_tag": q(grp.get("generic AI concept", [])),
    }
    probes["any_ai"] = "(" + " OR ".join(probes[k] for k in ("llm_api", "agent_framework", "vector_db", "ai_coding_tool", "generic_ai_tag")) + ")"
    for key, where in probes.items():
        k, n = any_share(con, cut, per, where)
        s["tagged_projects"] = n
        s[f"{key}_projects"] = k
        s[f"{key}_pct"] = round(100 * k / n, 2) if n else None
        s[f"{key}_ci95"] = list(wilson(k, n))
    return s


def lists(df: pd.DataFrame) -> dict:
    both = df[df.status.isin(["up", "down", "same"])]

    def rec(r):
        return {"name": r.canonical, "p1_rank": None if pd.isna(r.p1_rank) else int(r.p1_rank),
                "p2_rank": None if pd.isna(r.p2_rank) else int(r.p2_rank),
                "rank_change": None if pd.isna(r.rank_change) else int(r.rank_change),
                "p1_share": round(float(r.p1_share), 2), "p2_share": round(float(r.p2_share), 2)}
    ris = both.sort_values(["rank_change", "p2_share", "canonical"], ascending=[False, False, True]).head(10)
    fal = both.sort_values(["rank_change", "p1_share", "canonical"], ascending=[True, False, True]).head(10)
    new = df[df.status == "NEW"].sort_values(["p2_rank", "canonical"])
    drop = df[df.status == "DROPPED"].sort_values(["p1_rank", "canonical"])
    top10 = df.sort_values(["p2_rank", "canonical"]).head(10)
    return {"risers": [rec(r) for r in ris.itertuples()], "fallers": [rec(r) for r in fal.itertuples()],
            "new": [rec(r) for r in new.itertuples()], "dropped": [rec(r) for r in drop.itertuples()],
            "p2_top10": [rec(r) for r in top10.itertuples()],
            "universe": int(len(df)), "n_new": int(len(new)), "n_dropped": int(len(drop))}


def compute(con) -> tuple[dict, dict[str, pd.DataFrame]]:
    grp: dict[str, list[str]] = {}
    for name, v in groups().items():
        if v["group"]:
            grp.setdefault(v["group"], []).append(name)
    figs: dict = {"windows": {k: [str(a), str(b)] for k, (a, b) in WINDOWS.items()}, "cuts": {}}
    tables = {}
    for cut in CUTS:
        df = rankings(con, cut)
        tables[cut] = df
        figs["cuts"][cut] = {"P1": window_stats(con, cut, "P1", grp),
                             "P2": window_stats(con, cut, "P2", grp)} | lists(df)
    # bias control
    a, b = tables["all"].set_index("canonical"), tables["no_ai_sponsor"].set_index("canonical")
    common = a.index.intersection(b.index)
    ra, rb = a.loc[common, "p2_rank"].astype(float), b.loc[common, "p2_rank"].astype(float)
    both = ra.notna() & rb.notna()
    pr = ra[both].rank().corr(rb[both].rank())  # Spearman over tags ranked in both cuts
    st_changed = int((a.loc[common, "status"] != b.loc[common, "status"]).sum())
    r_all = {x["name"] for x in figs["cuts"]["all"]["risers"]}
    r_noai = {x["name"] for x in figs["cuts"]["no_ai_sponsor"]["risers"]}
    hk = con.execute("""SELECT period, count(*) n, sum(ai_mentioned::INT) ai FROM hackathons h
                    WHERE hackathon_id IN (SELECT hackathon_id FROM projects) GROUP BY 1""").df().set_index("period")
    pj = con.execute("""SELECT p.period, count(*) n, sum(h.ai_mentioned::INT) ai FROM projects p
                    JOIN hackathons h USING (hackathon_id) WHERE p.n_tags_raw > 0 GROUP BY 1""").df().set_index("period")
    figs["bias"] = {
        "hackathons_with_projects": {p: int(hk.loc[p, "n"]) for p in hk.index},
        "ai_mentioned_hackathons": {p: int(hk.loc[p, "ai"]) for p in hk.index},
        "ai_mentioned_hackathons_pct": {p: round(100 * float(hk.loc[p, "ai"]) / float(hk.loc[p, "n"]), 2) for p in hk.index},
        "tagged_projects_in_ai_hackathons_pct": {p: round(100 * float(pj.loc[p, "ai"]) / float(pj.loc[p, "n"]), 2) for p in pj.index},
        "spearman_p2_rank_all_vs_no_ai": round(float(pr), 3),
        "common_tags": int(len(common)),
        "status_changed": st_changed,
        "risers_in_both_top10": sorted(r_all & r_noai),
        "llm_api_pct_P2_all": figs["cuts"]["all"]["P2"]["llm_api_pct"],
        "llm_api_pct_P2_no_ai": figs["cuts"]["no_ai_sponsor"]["P2"]["llm_api_pct"],
        "llm_api_pct_P1_all": figs["cuts"]["all"]["P1"]["llm_api_pct"],
        "llm_api_pct_P1_no_ai": figs["cuts"]["no_ai_sponsor"]["P1"]["llm_api_pct"],
    }
    from . import extras
    top_names = tables["all"].dropna(subset=["p2_rank"]).sort_values("p2_rank").canonical.head(60).tolist()
    figs["extras"], extra_tables = extras.compute(con, CUT_FILTER, top_names)
    tables |= extra_tables
    meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
    figs["data"] = {
        "p1_coverage": json.loads(meta["p1_coverage"]),
        "scrape_stats": json.loads(meta["scrape_stats"]),
        "projects_by_source": {f"{p}_{s}": int(n) for p, s, n in con.execute(
            "SELECT period, source, count(*) FROM projects GROUP BY 1, 2 ORDER BY 1, 2").fetchall()},
        "hackathons_listed": {p: int(n) for p, n in con.execute(
            "SELECT period, count(*) FROM hackathons GROUP BY 1 ORDER BY 1").fetchall()},
        "p2_winners_announced_pct": round(float(con.execute("""
            SELECT 100.0 * avg(winners_announced::INT) FROM hackathons
            WHERE period = 'P2' AND hackathon_id IN (SELECT hackathon_id FROM projects)""").fetchone()[0] or 0), 2),
        "hf_prize_attribution": json.loads(meta["hf_multi_hackathon_prize_projects"]),
        "cross_window_duplicates": int(json.loads(meta["cross_window_duplicates_dropped_from_hf"])),
        "unmapped_tag_rows_pct": round(float(con.execute(
            "SELECT 100.0 * avg((NOT mapped)::INT) FROM tags").fetchone()[0]), 2),
    }
    return figs, tables


def run() -> None:
    from .report import render
    con = duckdb.connect(str(DB_PATH), read_only=True)
    figs, tables = compute(con)
    for name, df in tables.items():
        df.to_csv(DATA / (f"rankings_{name}.csv" if name in CUTS else f"{name}.csv"), index=False)
    FIGURES.write_text(json.dumps(figs, indent=1, default=str))
    (ROOT / "findings.md").write_text(render(figs))
    log.info("wrote rankings, %s and findings.md", FIGURES.name)
