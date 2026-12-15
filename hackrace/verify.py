"""Verify stage.

1. Spot-check N random scraped projects against the live Devpost page (tags, winner status).
2. Recompute every figure with an independent SQL-only path, require it to equal
   data/findings_figures.json, and re-render findings.md from it: the file must be identical.
3. Sanity checks: window counts, share bounds, unique canonical names, no missed duplicates
   among the top 150 canonical tags, chart labels equal to the rankings CSVs.
"""
from __future__ import annotations

import json
import logging
import math
import random
from collections import Counter

import duckdb
import yaml
from rapidfuzz import fuzz

from .config import ALIASES, CHARTS, DATA, DB_PATH, ROOT, WINDOWS
from .http import Fetcher
from .parse import parse_project
from .report import render
from .tags import compact

log = logging.getLogger("hackrace.verify")
TOP_N = 120
CUT_SQL = {"all": "TRUE", "winners": "p.is_winner", "no_ai_sponsor": "NOT h.ai_mentioned"}


class Checks:
    def __init__(self):
        self.failures: list[str] = []
        self.passed = 0

    def ok(self, cond: bool, msg: str) -> None:
        if cond:
            self.passed += 1
        else:
            self.failures.append(msg)
            log.error("FAIL: %s", msg)


# --------------------------------------------------------------------------- 1. spot check
def spot_check_live(con, n: int, ck: Checks) -> dict:
    rows = con.execute("""SELECT p.project_url, p.hackathon_slug, p.is_winner,
                                 list(t.tag_raw ORDER BY t.tag_raw) FILTER (WHERE t.tag_raw IS NOT NULL)
                          FROM projects p LEFT JOIN tags t USING (project_url)
                          WHERE p.source = 'scrape' GROUP BY ALL ORDER BY p.project_url""").fetchall()
    sample = random.Random(1130).sample(rows, min(n, len(rows)))
    f = Fetcher()
    res = {"checked": 0, "tags_match": 0, "winner_match": 0, "unavailable": 0, "mismatches": []}
    for url, slug, win, tags in sample:
        status, body = f.get_raw(url, refresh=True)
        if status != 200:
            res["unavailable"] += 1
            res["mismatches"].append({"url": url, "issue": f"HTTP {status}"})
            continue
        live = parse_project(body)
        res["checked"] += 1
        db_tags = sorted({t for t in (tags or [])})
        live_tags = sorted({t for t in live["tags"]})
        live_win = any(s["prizes"] for s in live["submissions"] if s["hackathon_slug"] == slug)
        if db_tags == live_tags:
            res["tags_match"] += 1
        else:
            res["mismatches"].append({"url": url, "issue": "tags", "db": db_tags, "live": live_tags})
        if bool(win) == live_win:
            res["winner_match"] += 1
        else:
            res["mismatches"].append({"url": url, "issue": "winner", "db": bool(win), "live": live_win})
    c = res["checked"]
    ck.ok(c >= 0.9 * len(sample), f"spot check: only {c}/{len(sample)} live pages available")
    ck.ok(res["tags_match"] >= 0.9 * c, f"spot check: tags matched {res['tags_match']}/{c}")
    ck.ok(res["winner_match"] >= 0.9 * c, f"spot check: winner status matched {res['winner_match']}/{c}")
    return res


# --------------------------------------------------------------------------- 2. independent figures
def _cp(cut: str, per: str) -> str:
    return f"""SELECT p.* FROM projects p JOIN hackathons h ON h.hackathon_id = p.hackathon_id
               WHERE ({CUT_SQL[cut]}) AND p.n_tags_raw > 0 AND p.period = '{per}'"""


def sql_rankings(con, cut: str) -> list[dict]:
    con.execute(f"""CREATE OR REPLACE TEMP TABLE r_{cut} AS
        WITH cp AS (SELECT p.project_url, p.period FROM projects p JOIN hackathons h USING (hackathon_id)
                    WHERE ({CUT_SQL[cut]}) AND p.n_tags_raw > 0),
        den AS (SELECT period, count(*) n FROM cp GROUP BY 1),
        c AS (SELECT cp.period, t.canonical, count(DISTINCT t.project_url) k
              FROM tags t JOIN cp USING (project_url) GROUP BY 1, 2)
        SELECT c.period, c.canonical, c.k, 100.0 * c.k / den.n AS share,
               row_number() OVER (PARTITION BY c.period ORDER BY 100.0 * c.k / den.n DESC, c.canonical) AS rnk
        FROM c JOIN den USING (period)""")
    rows = con.execute(f"""
        WITH a AS (SELECT * FROM r_{cut} WHERE period = 'P1'), b AS (SELECT * FROM r_{cut} WHERE period = 'P2'),
        uni AS (SELECT canonical FROM r_{cut} WHERE rnk <= {TOP_N})
        SELECT u.canonical, coalesce(a.k, 0), coalesce(a.share, 0), a.rnk, coalesce(b.k, 0), coalesce(b.share, 0), b.rnk
        FROM (SELECT DISTINCT canonical FROM uni) u
        LEFT JOIN a USING (canonical) LEFT JOIN b USING (canonical)""").fetchall()
    out = []
    for name, k1, s1, r1, k2, s2, r2 in rows:
        in1, in2 = r1 is not None and r1 <= TOP_N, r2 is not None and r2 <= TOP_N
        ch = (r1 - r2) if (r1 is not None and r2 is not None) else None
        status = "NEW" if not in1 else "DROPPED" if not in2 else ("up" if ch > 0 else "down" if ch < 0 else "same")
        out.append({"canonical": name, "p1_projects": k1, "p1_share": round(s1, 4), "p1_rank": r1,
                    "p2_projects": k2, "p2_share": round(s2, 4), "p2_rank": r2, "rank_change": ch, "status": status})
    return out


def _rec(r):
    return {"name": r["canonical"], "p1_rank": r["p1_rank"], "p2_rank": r["p2_rank"],
            "rank_change": r["rank_change"], "p1_share": round(r["p1_share"], 2), "p2_share": round(r["p2_share"], 2)}


def sql_lists(rows: list[dict]) -> dict:
    both = [r for r in rows if r["status"] in ("up", "down", "same")]
    new = sorted((r for r in rows if r["status"] == "NEW"), key=lambda r: (r["p2_rank"], r["canonical"]))
    drop = sorted((r for r in rows if r["status"] == "DROPPED"), key=lambda r: (r["p1_rank"], r["canonical"]))
    big = 10 ** 9
    return {
        "risers": [_rec(r) for r in sorted(both, key=lambda r: (-r["rank_change"], -r["p2_share"], r["canonical"]))[:10]],
        "fallers": [_rec(r) for r in sorted(both, key=lambda r: (r["rank_change"], -r["p1_share"], r["canonical"]))[:10]],
        "new": [_rec(r) for r in new], "dropped": [_rec(r) for r in drop],
        "p2_top10": [_rec(r) for r in sorted(rows, key=lambda r: (r["p2_rank"] or big, r["canonical"]))[:10]],
        "universe": len(rows), "n_new": len(new), "n_dropped": len(drop),
    }


def _wilson(k, n, z=1.96):
    if n == 0:
        return [math.nan, math.nan]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 2), round(100 * (c + h), 2)]


def sql_window(con, cut: str, per: str, grp: dict) -> dict:
    cp = _cp(cut, per)
    projects, hacks = con.execute(f"""SELECT count(*), count(DISTINCT p.hackathon_id) FROM projects p
        JOIN hackathons h ON h.hackathon_id = p.hackathon_id WHERE ({CUT_SQL[cut]}) AND p.period = '{per}'""").fetchone()
    n = con.execute(f"SELECT count(*) FROM ({cp})").fetchone()[0]
    med_raw = con.execute(f"SELECT median(n_tags_raw) FROM ({cp})").fetchone()[0]
    med_can = con.execute(f"""SELECT median(c) FROM (SELECT count(DISTINCT canonical) c FROM tags
                              WHERE project_url IN (SELECT project_url FROM ({cp})) GROUP BY project_url)""").fetchone()[0]

    def names(g):
        return "(" + ",".join("'" + x.replace("'", "''") + "'" for x in grp.get(g, [])) + ")" if grp.get(g) else "('')"
    conds = {
        "llm_api": "category = 'LLM/model API'", "agent_framework": "category = 'agent framework'",
        "vector_db": "category = 'vector DB'", "ai_coding_tool": f"canonical IN {names('AI coding tool')}",
        "generic_ai_tag": f"canonical IN {names('generic AI concept')}",
    }
    conds["any_ai"] = " OR ".join(f"({v})" for v in conds.values())
    s = {"projects": projects, "hackathons": hacks,
         "median_tags_raw": float(med_raw) if med_raw is not None else None,
         "median_tags_canonical": float(med_can) if med_can is not None else None}
    for key, cond in conds.items():
        k = con.execute(f"""SELECT count(DISTINCT project_url) FROM tags WHERE ({cond})
                            AND project_url IN (SELECT project_url FROM ({cp}))""").fetchone()[0]
        s["tagged_projects"] = n
        s[f"{key}_projects"] = k
        s[f"{key}_pct"] = round(100 * k / n, 2) if n else None
        s[f"{key}_ci95"] = _wilson(k, n)
    return s


def sql_figures(con) -> dict:
    canon = yaml.safe_load(ALIASES.read_text())["canonical"]
    grp: dict[str, list[str]] = {}
    for k, v in canon.items():
        if v.get("group"):
            grp.setdefault(v["group"], []).append(k)
    figs = {"windows": {k: [str(a), str(b)] for k, (a, b) in WINDOWS.items()}, "cuts": {}}
    ranks = {}
    for cut in CUT_SQL:
        rows = sql_rankings(con, cut)
        ranks[cut] = rows
        figs["cuts"][cut] = {"P1": sql_window(con, cut, "P1", grp), "P2": sql_window(con, cut, "P2", grp)} | sql_lists(rows)
    a = {r["canonical"]: r for r in ranks["all"]}
    b = {r["canonical"]: r for r in ranks["no_ai_sponsor"]}
    common = sorted(set(a) & set(b))
    con.execute("CREATE OR REPLACE TEMP TABLE sp(canonical VARCHAR, ra DOUBLE, rb DOUBLE)")
    con.executemany("INSERT INTO sp VALUES (?, ?, ?)", [(k, a[k]["p2_rank"], b[k]["p2_rank"]) for k in common])
    rho = con.execute("""SELECT corr(x, y) FROM (SELECT rank() OVER (ORDER BY ra) + (count(*) OVER (PARTITION BY ra) - 1) / 2.0 x,
                                                       rank() OVER (ORDER BY rb) + (count(*) OVER (PARTITION BY rb) - 1) / 2.0 y
                                                FROM sp WHERE ra IS NOT NULL AND rb IS NOT NULL)""").fetchone()[0]
    hk = {p: (n, ai) for p, n, ai in con.execute("""SELECT period, count(*), sum(ai_mentioned::INT) FROM hackathons
          WHERE hackathon_id IN (SELECT hackathon_id FROM projects) GROUP BY 1""").fetchall()}
    pj = {p: (n, ai) for p, n, ai in con.execute("""SELECT p.period, count(*), sum(h.ai_mentioned::INT) FROM projects p
          JOIN hackathons h ON h.hackathon_id = p.hackathon_id WHERE p.n_tags_raw > 0 GROUP BY 1""").fetchall()}
    r_all = {x["name"] for x in figs["cuts"]["all"]["risers"]}
    r_no = {x["name"] for x in figs["cuts"]["no_ai_sponsor"]["risers"]}
    figs["bias"] = {
        "hackathons_with_projects": {p: v[0] for p, v in sorted(hk.items())},
        "ai_mentioned_hackathons": {p: v[1] for p, v in sorted(hk.items())},
        "ai_mentioned_hackathons_pct": {p: round(100 * v[1] / v[0], 2) for p, v in sorted(hk.items())},
        "tagged_projects_in_ai_hackathons_pct": {p: round(100 * v[1] / v[0], 2) for p, v in sorted(pj.items())},
        "spearman_p2_rank_all_vs_no_ai": round(float(rho), 3) if rho is not None else math.nan,
        "common_tags": len(common),
        "status_changed": sum(a[k]["status"] != b[k]["status"] for k in common),
        "risers_in_both_top10": sorted(r_all & r_no),
        "llm_api_pct_P2_all": figs["cuts"]["all"]["P2"]["llm_api_pct"],
        "llm_api_pct_P2_no_ai": figs["cuts"]["no_ai_sponsor"]["P2"]["llm_api_pct"],
        "llm_api_pct_P1_all": figs["cuts"]["all"]["P1"]["llm_api_pct"],
        "llm_api_pct_P1_no_ai": figs["cuts"]["no_ai_sponsor"]["P1"]["llm_api_pct"],
    }
    meta = {k: json.loads(v) for k, v in con.execute("SELECT key, value FROM meta").fetchall()}
    ann = con.execute("""SELECT 100.0 * sum(winners_announced::INT) / count(*) FROM hackathons
                         WHERE period = 'P2' AND hackathon_id IN (SELECT hackathon_id FROM projects)""").fetchone()[0]
    figs["data"] = {
        "p1_coverage": meta["p1_coverage"], "scrape_stats": meta["scrape_stats"],
        "projects_by_source": {f"{p}_{s}": n for p, s, n in con.execute(
            "SELECT period, source, count(*) FROM projects GROUP BY 1, 2 ORDER BY 1, 2").fetchall()},
        "hackathons_listed": {p: n for p, n in con.execute(
            "SELECT period, count(*) FROM hackathons GROUP BY 1 ORDER BY 1").fetchall()},
        "p2_winners_announced_pct": round(float(ann or 0), 2),
        "hf_prize_attribution": meta["hf_multi_hackathon_prize_projects"],
        "cross_window_duplicates": int(meta["cross_window_duplicates_dropped_from_hf"]),
        "unmapped_tag_rows_pct": round(float(con.execute(
            "SELECT 100.0 * sum(CASE WHEN mapped THEN 0 ELSE 1 END) / count(*) FROM tags").fetchone()[0]), 2),
    }
    return figs, ranks


def same(a, b, path="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict):
        diffs = [f"{path}.{k}: missing on one side" for k in set(a) ^ set(b)]
        for k in set(a) & set(b):
            diffs += same(a[k], b[k], f"{path}.{k}")
        return diffs
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [f"{path}: length {len(a)} != {len(b)}"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in same(x, y, f"{path}[{i}]")]
    if isinstance(a, float) or isinstance(b, float):
        if a is None or b is None or not (math.isclose(float(a), float(b), abs_tol=1e-6)
                                          or (math.isnan(float(a)) and math.isnan(float(b)))):
            return [f"{path}: {a} != {b}"]
        return []
    return [] if a == b else [f"{path}: {a!r} != {b!r}"]


# --------------------------------------------------------------------------- 3. sanity
def sanity(con, ranks: dict, ck: Checks) -> None:
    import pandas as pd
    for per, (lo, label) in {"P1": (10_000, "P1"), "P2": (1_000, "P2")}.items():
        n = con.execute(f"SELECT count(*) FROM projects WHERE period = '{per}' AND n_tags_raw > 0").fetchone()[0]
        ck.ok(n >= lo, f"{label}: only {n} tagged projects (expected >= {lo})")
        h = con.execute(f"SELECT count(DISTINCT hackathon_id) FROM projects WHERE period = '{per}'").fetchone()[0]
        ck.ok(h >= 100, f"{label}: only {h} hackathons with projects")
    for per, (a, b) in WINDOWS.items():
        bad = con.execute(f"""SELECT count(*) FROM projects WHERE period = '{per}'
                              AND NOT (end_date BETWEEN DATE '{a}' AND DATE '{b}')""").fetchone()[0]
        ck.ok(bad == 0, f"{per}: {bad} projects with end dates outside the window")
    dup = con.execute("SELECT count(*) - count(DISTINCT project_url) FROM projects").fetchone()[0]
    ck.ok(dup == 0, f"{dup} duplicate project URLs")
    for cut in CUT_SQL:
        df = pd.read_csv(DATA / f"rankings_{cut}.csv", dtype={"p1_rank": "Int64", "p2_rank": "Int64", "rank_change": "Int64"})
        ck.ok(df.p1_share.between(0, 100).all() and df.p2_share.between(0, 100).all(), f"{cut}: share outside 0-100")
        ck.ok(df.canonical.is_unique, f"{cut}: a canonical tag appears twice")
        ck.ok(df.canonical.str.lower().is_unique, f"{cut}: canonical names collide case-insensitively")
        sq = {r["canonical"]: r for r in ranks[cut]}
        for r in df.itertuples():
            s = sq.get(r.canonical)
            ok = s is not None and s["status"] == r.status and \
                (s["rank_change"] if s["rank_change"] is not None else None) == (None if pd.isna(r.rank_change) else int(r.rank_change))
            ck.ok(ok, f"{cut}: CSV row {r.canonical} differs from SQL recomputation")
        ck.ok(len(df) == len(sq), f"{cut}: CSV has {len(df)} rows, SQL {len(sq)}")
        # chart labels must match the CSV
        for size in ("1080x1350", "1080x1080"):
            p = CHARTS / f"treemap_{cut}_{size}.tiles.json"
            ck.ok(p.exists(), f"missing {p.name}")
            if not p.exists():
                continue
            csv_ = df.set_index("canonical")
            for t in json.loads(p.read_text()):
                r = csv_.loc[t["name"]]
                if r.status == "NEW":
                    want = "NEW"
                elif pd.isna(r.rank_change) or int(r.rank_change) == 0:
                    want = "="
                else:
                    want = f"▲{int(r.rank_change)}" if r.rank_change > 0 else f"▼{-int(r.rank_change)}"
                ck.ok(t["label"] == want, f"chart {cut} {size}: {t['name']} shows {t['label']}, CSV says {want}")
    # no missed duplicates among the top 150 canonical tags
    top = [r[0] for r in con.execute("""SELECT canonical FROM tags GROUP BY 1
                                        ORDER BY count(DISTINCT project_url) DESC, 1 LIMIT 150""").fetchall()]
    reviewed = {tuple(sorted(p)) for p in yaml.safe_load(ALIASES.read_text()).get("not_duplicates", [])}
    keys = {t: compact(t.lower().split(" (")[0]) for t in top}
    suspicious = []
    for i, x in enumerate(top):
        for y in top[i + 1:]:
            kx, ky = keys[x], keys[y]
            if fuzz.ratio(kx, ky) >= 85 or (min(len(kx), len(ky)) >= 4 and (kx in ky or ky in kx)):
                if tuple(sorted((x, y))) not in reviewed:
                    suspicious.append((x, y))
    ck.ok(not suspicious, f"possible missed duplicates in top 150 (review, then merge or list under "
                          f"not_duplicates in aliases.yaml): {suspicious}")
    unm = con.execute("""WITH t AS (SELECT canonical, bool_or(mapped) m, count(DISTINCT project_url) n FROM tags GROUP BY 1)
                         SELECT canonical FROM t WHERE NOT m ORDER BY n DESC, 1 LIMIT 150""").fetchall()
    log.info("unmapped canonical tags in the overall top list: %s", [u[0] for u in unm[:20]])


# --------------------------------------------------------------------------- main
def run(spot_check: int = 30) -> bool:
    ck = Checks()
    con = duckdb.connect(str(DB_PATH), read_only=True)
    figs_sql, ranks = sql_figures(con)
    from . import verify_extras
    figs_sql["extras"], extra_report = verify_extras.compute(con, ranks["all"], ck)
    figs_py = json.loads((DATA / "findings_figures.json").read_text())
    diffs = same(json.loads(json.dumps(figs_sql, default=str)), figs_py)
    for d in diffs[:30]:
        log.error("figure mismatch %s", d)
    ck.ok(not diffs, f"{len(diffs)} figures differ between analyze and the SQL recomputation")
    rendered = render(json.loads(json.dumps(figs_sql, default=str)))
    ck.ok(rendered == (ROOT / "findings.md").read_text(), "findings.md differs from the re-render of SQL figures")
    sanity(con, ranks, ck)
    verify_extras.charts(figs_py["extras"], ck)
    report = {"passed": ck.passed, "failures": ck.failures} | extra_report
    if spot_check:
        report["spot_check"] = spot_check_res = spot_check_live(con, spot_check, ck)
        log.info("spot check: %s", {k: v for k, v in spot_check_res.items() if k != "mismatches"})
        report["passed"], report["failures"] = ck.passed, ck.failures
    (DATA / "verify_report.json").write_text(json.dumps(report, indent=1, default=str))
    log.info("verify: %d checks passed, %d failed", ck.passed, len(ck.failures))
    return not ck.failures
