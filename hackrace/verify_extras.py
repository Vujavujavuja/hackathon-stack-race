"""Independent recomputation of the extra analyses (stack, winners, topics, challenges) for verify.

Thresholds and rule files are shared with analyze (they are inputs, not computations); every
count, mean, model fit and selection is recomputed here by a separate path, mostly in SQL:
topic matching and tokenising run in DuckDB's RE2 engine instead of Python's `re`.
"""
from __future__ import annotations

import json
import math

import yaml

from .config import ALIASES, CHARTS, WRITEUPS_DB
from .extras import (ALPHA0, LIFT_MIN_EXPECTED, LIFT_MIN_PROJECTS, LIFT_TOP, TAG_BANDS, TEMPLATE_STACK,
                     TERM_MIN_DOCS, TERMS_SHOWN)
from .text import TOPICS_FILE

BUCKET_SQL = """CASE
    WHEN NOT t.mapped THEN 'Unmapped tags'
    WHEN g.grp = 'AI coding tool' THEN 'AI coding tools'
    WHEN g.grp = 'generic AI concept' THEN 'Generic AI tags'
    WHEN g.grp = 'dev tooling' THEN 'Dev tooling'
    WHEN t.category = 'LLM/model API' THEN 'AI models & APIs'
    WHEN t.category IN ('agent framework', 'vector DB') THEN 'Agent frameworks & vector DBs'
    WHEN t.category = 'language' THEN 'Languages'
    WHEN t.category = 'frontend' THEN 'Frontend'
    WHEN t.category = 'backend framework' THEN 'Backend'
    WHEN t.category = 'database' THEN 'Databases'
    WHEN t.category = 'cloud/hosting' THEN 'Cloud & hosting'
    WHEN t.category = 'hardware' THEN 'Hardware'
    WHEN t.category = 'design tool' THEN 'Design tools'
    ELSE 'Other mapped' END"""
BUCKET_ORDER = ["AI models & APIs", "Agent frameworks & vector DBs", "AI coding tools", "Generic AI tags",
                "Dev tooling", "Languages", "Frontend", "Backend", "Databases", "Cloud & hosting", "Hardware",
                "Design tools", "Other mapped", "Unmapped tags"]


def _q(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def load_groups(con, canon: dict) -> None:
    con.execute("CREATE OR REPLACE TEMP TABLE grp(canonical VARCHAR, grp VARCHAR)")
    con.executemany("INSERT INTO grp VALUES (?, ?)", [(k, v.get("group")) for k, v in canon.items()])


# --------------------------------------------------------------------------- stack
def stack(con) -> dict:
    con.execute(f"""CREATE OR REPLACE TEMP TABLE sb AS
        SELECT DISTINCT t.project_url, p.period, t.canonical, {BUCKET_SQL} AS bucket
        FROM tags t JOIN projects p USING (project_url) LEFT JOIN grp g USING (canonical)
        WHERE p.n_tags_raw > 0""")
    n = dict(con.execute("SELECT period, count(*) FROM projects WHERE n_tags_raw > 0 GROUP BY 1").fetchall())
    cnt = {(p, b): k for p, b, k in con.execute("SELECT period, bucket, count(*) FROM sb GROUP BY 1, 2").fetchall()}
    buckets = []
    for b in BUCKET_ORDER:
        m1, m2 = cnt.get(("P1", b), 0) / n["P1"], cnt.get(("P2", b), 0) / n["P2"]
        buckets.append({"bucket": b, "p1_mean": round(m1, 4), "p2_mean": round(m2, 4), "change": round(m2 - m1, 4)})
    tot = dict(con.execute("SELECT period, count(*) FROM sb GROUP BY 1").fetchall())
    names = ", ".join(_q(x) for x in TEMPLATE_STACK)
    tmpl = dict(con.execute(f"""SELECT period, count(*) FROM (SELECT project_url, any_value(period) period FROM sb
        WHERE canonical IN ({names}) GROUP BY 1 HAVING count(DISTINCT canonical) = {len(TEMPLATE_STACK)}) GROUP BY 1""").fetchall())
    ct = con.execute("""
        WITH c AS (SELECT DISTINCT project_url FROM sb WHERE bucket = 'AI coding tools')
        SELECT count(*) FILTER (WHERE c.project_url IS NOT NULL),
               median(p.n_tags_raw) FILTER (WHERE c.project_url IS NOT NULL),
               median(p.n_tags_raw) FILTER (WHERE c.project_url IS NULL)
        FROM projects p LEFT JOIN c USING (project_url) WHERE p.period = 'P2' AND p.n_tags_raw > 0""").fetchone()
    return {
        "tagged_projects": {p: int(n[p]) for p in ("P1", "P2")},
        "mean_technologies": {p: round(tot.get(p, 0) / n[p], 4) for p in ("P1", "P2")},
        "buckets": buckets, "template_stack": TEMPLATE_STACK,
        "template_stack_pct": {p: round(100 * tmpl.get(p, 0) / n[p], 2) for p in ("P1", "P2")},
        "p2_ai_coding_tool": {"projects": int(ct[0]),
                              "median_tags_raw_with": float(ct[1]) if ct[1] is not None else None,
                              "median_tags_raw_without": float(ct[2]) if ct[2] is not None else None},
    }


# --------------------------------------------------------------------------- winners
def byar(o, e, z=1.96):
    lo = 0.0 if o == 0 else o * (1 - 1 / (9 * o) - z / (3 * math.sqrt(o))) ** 3 / e
    hi = (o + 1) * (1 - 1 / (9 * (o + 1)) + z / (3 * math.sqrt(o + 1))) ** 3 / e
    return [round(lo, 4), round(hi, 4)]


def winners(con, canon: dict, ranks_all: list[dict]) -> dict:
    band_case = "CASE " + " ".join(f"WHEN n_tags_raw BETWEEN {lo} AND {hi} THEN {i}"
                                   for i, (lo, hi) in enumerate(TAG_BANDS)) + " END"
    con.execute(f"""CREATE OR REPLACE TEMP TABLE wp AS
        WITH p AS (SELECT * FROM projects WHERE n_tags_raw > 0),
        h AS (SELECT hackathon_id, sum(is_winner::INT) w, count(*) n FROM p GROUP BY 1 HAVING sum(is_winner::INT) > 0)
        SELECT p.project_url, p.period, p.hackathon_id, p.is_winner::INT AS win, p.n_tags_raw, p.prize_raw,
               {band_case} AS band, h.w::DOUBLE / h.n AS rate, h.w::DOUBLE / h.n AS e
        FROM p JOIN h USING (hackathon_id)""")
    for _ in range(500):   # iterative proportional fitting, hackathon x tag band, per window
        before = con.execute("SELECT list(e ORDER BY project_url) FROM wp").fetchone()[0]
        for key in ("period, band", "period, hackathon_id"):
            con.execute(f"""UPDATE wp SET e = CASE WHEN s.ex > 0 THEN wp.e * s.ob / s.ex ELSE 0 END
                FROM (SELECT {key}, sum(win) ob, sum(e) ex FROM wp GROUP BY {key}) s
                WHERE {' AND '.join(f'wp.{k.strip()} = s.{k.strip()}' for k in key.split(','))}""")
        after = con.execute("SELECT list(e ORDER BY project_url) FROM wp").fetchone()[0]
        if max(abs(a - b) for a, b in zip(after, before)) < 1e-12:
            break
    top60 = [r["canonical"] for r in sorted((r for r in ranks_all if r["p2_rank"] is not None),
                                            key=lambda r: r["p2_rank"])[:60]]
    con.execute("CREATE OR REPLACE TEMP TABLE cand(canonical VARCHAR)")
    con.executemany("INSERT INTO cand VALUES (?)", [(x,) for x in top60])
    agg = con.execute("""SELECT c.canonical, w.period, count(*), sum(w.win), sum(w.rate), sum(w.e)
        FROM cand c JOIN (SELECT DISTINCT project_url, canonical FROM tags) t USING (canonical)
        JOIN wp w USING (project_url) GROUP BY 1, 2""").fetchall()
    agg = {(c, p): (int(n), int(o), float(eh), float(e)) for c, p, n, o, eh, e in agg}
    # named-prize wins: prize text and technology terms matched with a RE2 regex in SQL
    named = {}
    for name in top60:
        base = name.split(" (")[0].lower()
        terms = ({base} if len(base) >= 3 else set()) | {
            str(a).lower().replace("-", " ").replace("_", " ") for a in (canon.get(name) or {}).get("aliases", [])
            if len(str(a)) >= 4}
        if not terms:
            continue
        rx = "(^| )(" + "|".join(sorted(_re_escape(t) for t in terms)) + ")( |$)"
        for p, k in con.execute(f"""SELECT w.period, count(*) FROM wp w
            JOIN (SELECT DISTINCT project_url FROM tags WHERE canonical = {_q(name)}) t USING (project_url)
            WHERE w.win = 1 AND regexp_matches({_dedot("regexp_replace(lower(array_to_string(w.prize_raw, ' | ')), '[^a-z0-9+#.]+', ' ', 'g')")}, {_q(rx)})
            GROUP BY 1""").fetchall():
            named[(name, p)] = int(k)
    rows = []
    for name in top60:
        rec = {"canonical": name}
        for per in ("P1", "P2"):
            k = per.lower()
            n, o, eh, e = agg.get((name, per), (0, 0, 0.0, 0.0))
            ok = n >= LIFT_MIN_PROJECTS and e >= LIFT_MIN_EXPECTED
            rec |= {f"{k}_projects": n, f"{k}_winners": o, f"{k}_expected": round(e, 4),
                    f"{k}_expected_hackathon_only": round(eh, 4),
                    f"{k}_lift": round(o / e, 4) if ok else None,
                    f"{k}_lift_hackathon_only": round(o / eh, 4) if ok else None,
                    f"{k}_ci95": byar(o, e) if ok else None,
                    f"{k}_named_prize_wins": named.get((name, per), 0) if ok else None}
        rows.append(rec)
    rows = [r for r in rows if r["p2_lift"] is not None]
    rows = sorted(rows, key=lambda r: (-r["p2_projects"], r["canonical"]))[:LIFT_TOP]
    rows = sorted(rows, key=lambda r: (-r["p2_lift"], r["canonical"]))
    pop = {p: {"projects": int(a), "winners": int(b), "hackathons": int(c)} for p, a, b, c in con.execute(
        "SELECT period, count(*), sum(win), count(DISTINCT hackathon_id) FROM wp GROUP BY 1 ORDER BY 1").fetchall()}
    med = {(p, w): float(m) for p, w, m in con.execute(
        "SELECT period, win, median(n_tags_raw) FROM wp GROUP BY 1, 2").fetchall()}
    return {"population": pop,
            "median_tags_raw": {p: {"winners": med[(p, 1)], "others": med[(p, 0)]} for p in pop},
            "min_projects": LIFT_MIN_PROJECTS, "min_expected": LIFT_MIN_EXPECTED,
            "tag_bands": [list(b) for b in TAG_BANDS], "rows": rows}


def _dedot(expr: str, passes: int = 4) -> str:
    """Drop dots not followed by a letter or digit (RE2 has no lookahead: repeat a consuming
    replacement so runs of dots are handled), then trim, as norm_prize does."""
    for _ in range(passes):
        expr = f"regexp_replace({expr}, '\\.([^a-z0-9]|$)', ' \\1', 'g')"
    return f"trim({expr})"


def _re_escape(t: str) -> str:
    return "".join("\\" + ch if ch in r".^$*+?()[]{}|\\" else ch for ch in t)


# --------------------------------------------------------------------------- topics
def wilson(k, n, z=1.96):
    if n == 0:
        return [math.nan, math.nan]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 2), round(100 * (c + h), 2)]


def topics(con, rules: dict, cut_sql: dict, ck) -> dict:
    """Re-match every write-up in SQL (RE2) and require the same topics per project."""
    con.execute(f"ATTACH IF NOT EXISTS '{WRITEUPS_DB}' AS wu (READ_ONLY)")
    lw = int(rules["lead_words"])
    allt = rules["topics"] | rules["types"]
    cols = ", ".join(
        f"len(regexp_extract_all(txt, {_q('(?i)' + chr(92) + 'b(?:' + '|'.join(fr) + ')' + chr(92) + 'b')})) >= {int(rules['min_hits'])} AS {_q(name).replace(chr(39), chr(34))}"
        for name, fr in allt.items())
    con.execute(f"""CREATE OR REPLACE TEMP TABLE tm AS
        WITH w AS (SELECT project_url, period, title, body,
                          len(regexp_extract_all(body, '\\b\\w+\\b')) AS nw FROM wu.writeups),
        x AS (SELECT *, coalesce(title, '') || chr(10) ||
                 CASE WHEN nw > {lw} THEN regexp_extract(body, '^\\W*(?:\\w+\\W+){{{lw - 1}}}\\w+') ELSE body END AS txt
              FROM w WHERE nw >= {int(rules['min_words'])})
        SELECT project_url, period, nw, {cols} FROM x""")
    names = list(allt)
    sel = " , ".join(f"CASE WHEN {_q(n).replace(chr(39), chr(34))} THEN {_q(n)} END" for n in names)
    diff = con.execute(f"""
        WITH s AS (SELECT project_url, list_sort(list_filter([{sel}], lambda x: x IS NOT NULL)) t FROM tm)
        SELECT count(*) FROM project_text p FULL JOIN s USING (project_url)
        WHERE (p.n_words >= {int(rules['min_words'])} OR s.project_url IS NOT NULL)
          AND coalesce(list_sort(p.topics), []) IS DISTINCT FROM coalesce(s.t, [])""").fetchone()[0]
    ck.ok(diff == 0, f"topics: {diff} projects get different topics from the SQL re-match")
    out = {}
    for cut, where in cut_sql.items():
        res = {}
        for per in ("P1", "P2"):
            q = f"""FROM tm JOIN projects p USING (project_url) JOIN hackathons h ON h.hackathon_id = p.hackathon_id
                    WHERE ({where}) AND tm.period = '{per}'"""
            n, med = con.execute(f"SELECT count(*), median(nw) {q}").fetchone()
            cnts = con.execute("SELECT " + ", ".join(f"sum(tm.{_q(x).replace(chr(39), chr(34))}::INT)" for x in names) + f" {q}").fetchone()
            res[per] = {"writeups": int(n), "median_words": float(med) if med is not None else None,
                        "topics": {x: {"projects": int(c or 0), "pct": round(100 * int(c or 0) / n, 2) if n else None,
                                       "ci95": wilson(int(c or 0), n)} for x, c in zip(names, cnts)}}
        out[cut] = res
    return {"rules": {k: rules[k] for k in ("min_hits", "min_words", "lead_words")},
            "types": list(rules["types"]), "cuts": out}


# --------------------------------------------------------------------------- challenges
def challenges(con, rules: dict, ck) -> dict:
    lw, mw = int(rules["challenge_lead_words"]), int(rules["challenge_min_words"])
    stop = "[" + ", ".join(_q(s) for s in sorted(set(rules["stopwords"]))) + "]"
    con.execute(f"""CREATE OR REPLACE TEMP TABLE cs AS
        WITH w AS (SELECT project_url, period, challenges, len(regexp_extract_all(challenges, '\\b\\w+\\b')) nw
                   FROM wu.writeups),
        x AS (SELECT project_url, period,
                 regexp_extract_all(lower(CASE WHEN nw > {lw} THEN regexp_extract(challenges, '^\\W*(?:\\w+\\W+){{{lw - 1}}}\\w+')
                                               ELSE challenges END), '[a-z][a-z0-9]+') tok
              FROM w WHERE nw >= {mw})
        SELECT project_url, period, tok FROM x""")
    con.execute(f"""CREATE OR REPLACE TEMP TABLE cterm AS
        WITH u AS (SELECT DISTINCT project_url, period, unnest(tok) term FROM cs),
        b AS (SELECT DISTINCT project_url, period, unnest(list_transform(list_zip(tok, tok[2:]), lambda z: z[1] || ' ' || z[2])) term
              FROM cs WHERE len(tok) > 1)
        SELECT period, term, count(*) docs FROM (
            SELECT * FROM u WHERE NOT list_contains({stop}, term)
            UNION ALL
            SELECT * FROM b WHERE NOT list_contains({stop}, split_part(term, ' ', 1))
                              AND NOT list_contains({stop}, split_part(term, ' ', 2)))
        GROUP BY 1, 2""")
    bad = con.execute("""
        WITH k AS (SELECT term FROM cterm GROUP BY 1 HAVING sum(docs) >= 10),
        s AS (SELECT c.* FROM cterm c JOIN k USING (term))
        SELECT count(*) FROM s FULL JOIN challenge_terms t USING (period, term)
        WHERE s.docs IS DISTINCT FROM t.docs""").fetchone()[0]
    ck.ok(bad == 0, f"challenge terms: {bad} (period, term) counts differ from the SQL re-tokenisation")
    sections = dict(con.execute("SELECT period, count(*) FROM cs GROUP BY 1").fetchall())
    rows = con.execute(f"""SELECT term, coalesce(sum(docs) FILTER (WHERE period = 'P1'), 0),
                                  coalesce(sum(docs) FILTER (WHERE period = 'P2'), 0)
                           FROM cterm GROUP BY 1 HAVING sum(docs) >= {TERM_MIN_DOCS}""").fetchall()
    n1, n2 = float(sections.get("P1", 0)), float(sections.get("P2", 0))
    scored = []
    for term, y1, y2 in rows:
        a = ALPHA0 * (y1 + y2) / (n1 + n2)
        d = math.log((y2 + a) / (n2 + ALPHA0 - y2 - a)) - math.log((y1 + a) / (n1 + ALPHA0 - y1 - a))
        z = d / math.sqrt(1 / (y1 + a) + 1 / (y2 + a))
        scored.append({"term": term, "p1_docs": int(y1), "p2_docs": int(y2),
                       "p1_pct": round(100 * y1 / n1, 2), "p2_pct": round(100 * y2 / n2, 2),
                       "log_odds": round(d, 4), "z": round(z, 4)})
    scored.sort(key=lambda r: (-r["z"], r["term"]))
    by = {r["term"]: r for r in scored}

    def shown(seq):
        out = []
        for r in seq:
            if " " not in r["term"]:
                tot = r["p1_docs"] + r["p2_docs"]
                alt = [by[t] for t in by if " " in t and r["term"] in t.split(" ")
                       and by[t]["p1_docs"] + by[t]["p2_docs"] >= 0.5 * tot and (by[t]["z"] > 0) == (r["z"] > 0)]
                if alt:
                    r = max(alt, key=lambda x: (x["p1_docs"] + x["p2_docs"], x["term"]))
            words = set(r["term"].split(" "))
            if any(r["term"] == o["term"] or words & set(o["term"].split(" ")) and
                   (len(words) == 1 or len(o["term"].split(" ")) == 1) for o in out):
                continue
            out.append(r)
            if len(out) == TERMS_SHOWN:
                break
        return out
    return {"sections": {p: int(sections.get(p, 0)) for p in ("P1", "P2")}, "min_words": mw,
            "min_docs": TERM_MIN_DOCS, "alpha0": ALPHA0, "terms_scored": len(scored),
            "rising": sorted(shown(scored), key=lambda r: (-r["z"], r["term"])),
            "falling": sorted(shown(list(reversed(scored))), key=lambda r: (r["z"], r["term"]))}


# --------------------------------------------------------------------------- charts and parser
def charts(e: dict, ck) -> None:
    for size in ("1080x1350", "1080x1080"):
        def load(name):
            p = CHARTS / f"{name}_{size}.data.json"
            ck.ok(p.exists(), f"missing {p.name}")
            return json.loads(p.read_text()) if p.exists() else None
        w = load("stack_waterfall")
        if w:
            ck.ok(w["end_matches_p2"], f"waterfall {size}: steps do not add up to the P2 mean")
            ck.ok(math.isclose(w["rows"][0]["to"], e["stack"]["mean_technologies"]["P1"], abs_tol=1e-4)
                  and math.isclose(w["rows"][-1]["to"], e["stack"]["mean_technologies"]["P2"], abs_tol=1e-4),
                  f"waterfall {size}: end bars differ from the figures")
        f = load("winner_lift")
        if f:
            fig = {r["canonical"]: r for r in e["winners"]["rows"]}
            ck.ok(all(r["name"] in fig and r["p2_lift"] == fig[r["name"]]["p2_lift"]
                      and r["p2_ci95"] == fig[r["name"]]["p2_ci95"] for r in f["rows"]),
                  f"winner lift {size}: plotted values differ from the figures")
        s = load("topics_slope")
        if s:
            c = e["topics"]["cuts"]["all"]
            ck.ok(all(r["p1_pct"] == c["P1"]["topics"][r["topic"]]["pct"] and
                      r["p2_pct"] == c["P2"]["topics"][r["topic"]]["pct"] for r in s["rows"])
                  and len(s["rows"]) == len(c["P1"]["topics"]), f"topics slope {size}: values differ from the figures")
        d = load("challenge_terms")
        if d:
            terms = {r["term"]: r for r in e["challenges"]["rising"] + e["challenges"]["falling"]}
            ck.ok(all(r["term"] in terms and r["p1_pct"] == terms[r["term"]]["p1_pct"]
                      and r["p2_pct"] == terms[r["term"]]["p2_pct"] for r in d["rows"]),
                  f"challenge terms {size}: values differ from the figures")


def parser_agreement(con, ck) -> dict:
    """P1 projects with both an HF write-up and a cached live page: word counts should agree."""
    from .fetch import HF_PARQUET
    from .http import Fetcher
    from .parse import parse_project
    from .text import n_words, split_writeup
    f = Fetcher()
    rows = con.execute(f"""SELECT DISTINCT project_link, full_desc FROM '{HF_PARQUET}'
                           WHERE full_desc IS NOT NULL""").fetchall()
    n = close = 0
    for url, desc in rows:
        if not f.cached(url):
            continue
        st, body = f._read(url)
        if st != 200:
            continue
        a = n_words(split_writeup(desc)[0])
        b = n_words(split_writeup(parse_project(body)["writeup"])[0])
        if a < 30:
            continue
        n += 1
        close += abs(a - b) <= 0.1 * a
        if n == 400:
            break
    ck.ok(n == 0 or close >= 0.9 * n, f"write-up parser: only {close}/{n} page/HF word counts within 10%")
    return {"compared": n, "within_10pct": close}


def compute(con, ranks_all: list[dict], ck) -> tuple[dict, dict]:
    canon = yaml.safe_load(ALIASES.read_text())["canonical"]
    rules = yaml.safe_load(TOPICS_FILE.read_text())
    load_groups(con, canon)
    from .verify import CUT_SQL
    e = {"stack": stack(con), "winners": winners(con, canon, ranks_all),
         "topics": topics(con, rules, CUT_SQL, ck), "challenges": challenges(con, rules, ck)}
    return e, {"parser_agreement": parser_agreement(con, ck)}
