"""Three extra analyses, run by the analyze stage:

stack      where the extra technologies per project come from (mean per project, by bucket)
winners    which technologies win more often than expected inside the same hackathons
topics     what projects are about (keyword topics in write-ups) and what their
           "Challenges we ran into" sections talk about (weighted log-odds of terms)

Figures go to findings_figures.json under "extras"; tables to data/*.csv.
"""
from __future__ import annotations

import math
import re

import pandas as pd
import yaml

from .config import ALIASES
from .text import rules

# --------------------------------------------------------------------------- stack buckets
BUCKETS = [  # (label, rule); a technology's group wins over its category
    ("AI models & APIs", ("category", "LLM/model API")),
    ("Agent frameworks & vector DBs", ("category", "agent framework", "vector DB")),
    ("AI coding tools", ("group", "AI coding tool")),
    ("Generic AI tags", ("group", "generic AI concept")),
    ("Dev tooling", ("group", "dev tooling")),
    ("Languages", ("category", "language")),
    ("Frontend", ("category", "frontend")),
    ("Backend", ("category", "backend framework")),
    ("Databases", ("category", "database")),
    ("Cloud & hosting", ("category", "cloud/hosting")),
    ("Hardware", ("category", "hardware")),
    ("Design tools", ("category", "design tool")),
    ("Other mapped", ("category", "other")),
    ("Unmapped tags", ("unmapped",)),
]
TEMPLATE_STACK = ["React", "TypeScript", "Tailwind CSS", "Vite"]
LIFT_TOP = 25          # technologies shown in the winner-lift table
LIFT_MIN_PROJECTS = 40  # minimum projects using a technology (per window) for a lift estimate
LIFT_MIN_EXPECTED = 5.0  # and at least this many expected wins
TAG_BANDS = [(1, 2), (3, 4), (5, 6), (7, 9), (10, 14), (15, 10 ** 6)]   # tag-count bands for the adjustment
ALPHA0 = 500.0          # prior strength for the weighted log-odds of challenge terms
TERM_MIN_DOCS = 30      # minimum challenge sections (both windows) mentioning a term
TERMS_SHOWN = 12        # rising and falling terms each


def canon_meta() -> dict[str, dict]:
    return yaml.safe_load(ALIASES.read_text())["canonical"]


GROUP_BUCKET = {rule[1]: label for label, rule in BUCKETS if rule[0] == "group"}
CATEGORY_BUCKET = {c: label for label, rule in BUCKETS if rule[0] == "category" for c in rule[1:]}


def bucket_of(category: str, group: str | None, mapped: bool) -> str:
    if not mapped:
        return "Unmapped tags"
    if group in GROUP_BUCKET:
        return GROUP_BUCKET[group]
    return CATEGORY_BUCKET.get(category, "Other mapped")


def stack(con) -> tuple[dict, pd.DataFrame]:
    meta = canon_meta()
    proj = con.execute("""SELECT project_url, period, n_tags_raw FROM projects WHERE n_tags_raw > 0""").df()
    tags = con.execute("SELECT DISTINCT project_url, canonical, category, mapped FROM tags").df()
    tags["bucket"] = [bucket_of(c, (meta.get(n) or {}).get("group"), m)
                      for n, c, m in zip(tags.canonical, tags.category, tags.mapped)]
    tags = tags.merge(proj[["project_url", "period"]], on="project_url")
    n = proj.groupby("period").size()
    per = tags.groupby(["period", "bucket"]).size().unstack(0).fillna(0)
    rows = []
    for label, _ in BUCKETS:
        m1 = float(per.loc[label, "P1"]) / n["P1"] if label in per.index else 0.0
        m2 = float(per.loc[label, "P2"]) / n["P2"] if label in per.index else 0.0
        rows.append({"bucket": label, "p1_mean": round(m1, 4), "p2_mean": round(m2, 4), "change": round(m2 - m1, 4)})
    df = pd.DataFrame(rows)
    tot = tags.groupby("period").size() / n
    has = tags.groupby(["period", "project_url"]).canonical.apply(set)
    tmpl = {p: round(100 * sum(set(TEMPLATE_STACK) <= s for s in has.loc[p]) / int(n[p]), 2) for p in ("P1", "P2")}
    coding = set(tags.loc[tags.bucket == "AI coding tools", "project_url"])
    p2 = proj[proj.period == "P2"]
    with_ct = p2[p2.project_url.isin(coding)]
    without = p2[~p2.project_url.isin(coding)]
    figs = {
        "tagged_projects": {p: int(n[p]) for p in ("P1", "P2")},
        "mean_technologies": {p: round(float(tot[p]), 4) for p in ("P1", "P2")},
        "buckets": rows,
        "template_stack": TEMPLATE_STACK,
        "template_stack_pct": tmpl,
        "p2_ai_coding_tool": {
            "projects": int(len(with_ct)),
            "median_tags_raw_with": float(with_ct.n_tags_raw.median()) if len(with_ct) else None,
            "median_tags_raw_without": float(without.n_tags_raw.median()) if len(without) else None,
        },
    }
    return figs, df


# --------------------------------------------------------------------------- winner lift
def byar(o: int, e: float, z: float = 1.96) -> tuple[float, float]:
    """95% CI for an observed/expected ratio (Byar's approximation to the exact Poisson)."""
    if e <= 0:
        return (math.nan, math.nan)
    lo = 0.0 if o == 0 else o * (1 - 1 / (9 * o) - z / (3 * math.sqrt(o))) ** 3 / e
    hi = (o + 1) * (1 - 1 / (9 * (o + 1)) + z / (3 * math.sqrt(o + 1))) ** 3 / e
    return (round(lo, 4), round(hi, 4))


def norm_prize(s: str) -> str:
    s = re.sub(r"[^a-z0-9+#.]+", " ", s.lower())
    return " " + re.sub(r"\.(?![a-z0-9])", " ", s).strip() + " "


def prize_terms(name: str, meta: dict) -> set[str]:
    base = name.split(" (")[0].lower()
    terms = {base} if len(base) >= 3 else set()
    for a in (meta.get(name) or {}).get("aliases", []):
        a = str(a).lower().replace("-", " ").replace("_", " ")
        if len(a) >= 4:
            terms.add(a)
    return {t for t in terms if t}


def band(n: int) -> int:
    return next(i for i, (lo, hi) in enumerate(TAG_BANDS) if lo <= n <= hi)


def lift_population(con) -> pd.DataFrame:
    """Tagged projects in hackathons with at least one winner in the data. `rate` is the
    hackathon's win rate; `expected` is a project's expected win from a multiplicative model
    hackathon x tag-count band, fitted by iterative proportional fitting per window (winners
    list more tags, so without this every technology looks over-represented among winners)."""
    pop = con.execute("""
        WITH p AS (SELECT project_url, period, hackathon_id, is_winner, prize_raw, n_tags_raw
                   FROM projects WHERE n_tags_raw > 0),
        h AS (SELECT hackathon_id, avg(is_winner::INT) rate, sum(is_winner::INT) w FROM p GROUP BY 1)
        SELECT p.*, h.rate FROM p JOIN h USING (hackathon_id) WHERE h.w > 0
        ORDER BY p.project_url""").df()
    pop["band"] = [band(int(n)) for n in pop.n_tags_raw]
    pop["win"] = pop.is_winner.astype(float)
    e = pop["rate"].astype(float).copy()
    for _ in range(500):
        before = e.copy()
        for key in (["period", "band"], ["period", "hackathon_id"]):
            obs = pop.groupby(key)["win"].transform("sum")
            exp = e.groupby([pop[k] for k in key]).transform("sum")
            e = (e * (obs / exp.where(exp > 0, 1))).where(exp > 0, 0.0)
        if (e - before).abs().max() < 1e-12:
            break
    pop["expected"] = e
    return pop


def _clean(k: str, v):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return None
    if k.endswith(("_projects", "_winners", "_named_prize_wins")):
        return int(v)
    return v


def winners(con, top_names: list[str]) -> tuple[dict, pd.DataFrame]:
    meta = canon_meta()
    pop = lift_population(con)
    tags = con.execute("SELECT DISTINCT project_url, canonical FROM tags").df()
    t = tags.merge(pop, on="project_url")
    rows = []
    for name in top_names:
        g = t[t.canonical == name]
        terms = prize_terms(name, meta)
        rec = {"canonical": name}
        for per in ("P1", "P2"):
            x = g[g.period == per]
            k = per.lower()
            o, e_h, e = int(x.is_winner.sum()), float(x.rate.sum()), float(x.expected.sum())
            named = 0
            for pr in x.loc[x.is_winner, "prize_raw"]:
                text = norm_prize(" | ".join(pr))
                named += any(f" {term} " in text for term in terms)
            ok = len(x) >= LIFT_MIN_PROJECTS and e >= LIFT_MIN_EXPECTED
            rec |= {f"{k}_projects": int(len(x)), f"{k}_winners": o,
                    f"{k}_expected": round(e, 4), f"{k}_expected_hackathon_only": round(e_h, 4),
                    f"{k}_lift": round(o / e, 4) if ok else None,
                    f"{k}_lift_hackathon_only": round(o / e_h, 4) if ok else None,
                    f"{k}_ci95": list(byar(o, e)) if ok else None,
                    f"{k}_named_prize_wins": named if ok else None}
        rows.append(rec)
    df = pd.DataFrame(rows)
    df = df[df.p2_lift.notna()].sort_values(["p2_projects", "canonical"], ascending=[False, True]).head(LIFT_TOP)
    df = df.sort_values(["p2_lift", "canonical"], ascending=[False, True]).reset_index(drop=True)
    stats = pop.groupby("period").agg(projects=("project_url", "size"), winners=("is_winner", "sum"),
                                      hackathons=("hackathon_id", "nunique"))
    med = pop.groupby(["period", "is_winner"]).n_tags_raw.median()
    figs = {
        "population": {p: {k: int(stats.loc[p, k]) for k in stats.columns} for p in stats.index},
        "median_tags_raw": {p: {"winners": float(med.loc[(p, True)]), "others": float(med.loc[(p, False)])}
                            for p in stats.index},
        "min_projects": LIFT_MIN_PROJECTS, "min_expected": LIFT_MIN_EXPECTED, "tag_bands": TAG_BANDS,
        "rows": [{k: _clean(k, v) for k, v in r.items()} for r in df.to_dict("records")],
    }
    return figs, df


# --------------------------------------------------------------------------- topics and challenges
def wilson(k: int, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [math.nan, math.nan]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [round(100 * (c - h), 2), round(100 * (c + h), 2)]


def topics(con, cut_filter: dict[str, str]) -> tuple[dict, pd.DataFrame]:
    r = rules()
    names = list(r["topics"]) + list(r["types"])
    out, rows = {}, []
    for cut, where in cut_filter.items():
        df = con.execute(f"""SELECT t.period, t.topics, t.n_words FROM project_text t
            JOIN projects p USING (project_url) JOIN hackathons h ON h.hackathon_id = p.hackathon_id
            WHERE {where} AND t.n_words >= {int(r['min_words'])}""").df()
        res = {}
        for per in ("P1", "P2"):
            x = df[df.period == per]
            n = len(x)
            cnt = pd.Series([t for ts in x.topics for t in ts]).value_counts()
            res[per] = {"writeups": n, "median_words": float(x.n_words.median()) if n else None,
                        "topics": {name: {"projects": int(cnt.get(name, 0)),
                                          "pct": round(100 * int(cnt.get(name, 0)) / n, 2) if n else None,
                                          "ci95": wilson(int(cnt.get(name, 0)), n)} for name in names}}
        out[cut] = res
        for name in names:
            a, b = res["P1"]["topics"][name], res["P2"]["topics"][name]
            rows.append({"cut": cut, "topic": name, "kind": "type" if name in r["types"] else "topic",
                         "p1_projects": a["projects"], "p1_pct": a["pct"], "p2_projects": b["projects"],
                         "p2_pct": b["pct"], "change_pp": round(b["pct"] - a["pct"], 2)})
    return {"rules": {k: r[k] for k in ("min_hits", "min_words", "lead_words")},
            "types": list(r["types"]), "cuts": out}, pd.DataFrame(rows)


def log_odds(y1: float, y2: float, n1: float, n2: float, a: float, a0: float) -> tuple[float, float]:
    """Monroe, Colaresi & Quinn (2008) weighted log-odds ratio with an informative Dirichlet prior,
    on section counts: y = sections containing the term, n = sections. Positive = more frequent
    in window 2. Returns (delta, z)."""
    d = math.log((y2 + a) / (n2 + a0 - y2 - a)) - math.log((y1 + a) / (n1 + a0 - y1 - a))
    return d, d / math.sqrt(1 / (y1 + a) + 1 / (y2 + a))


def challenges(con) -> tuple[dict, pd.DataFrame]:
    r = rules()
    docs = dict(con.execute(f"""SELECT period, count(*) FROM project_text
        WHERE n_challenge_words >= {int(r['challenge_min_words'])} GROUP BY 1""").fetchall())
    ct = con.execute("SELECT period, term, docs FROM challenge_terms").df()
    wide = ct.pivot_table(index="term", columns="period", values="docs", fill_value=0)
    for p in ("P1", "P2"):
        if p not in wide:
            wide[p] = 0
    n1, n2 = float(docs.get("P1", 0)), float(docs.get("P2", 0))   # sections: shares of sections are compared
    wide = wide[(wide["P1"] + wide["P2"]) >= TERM_MIN_DOCS].copy()
    rows = []
    for term, y1, y2 in zip(wide.index, wide["P1"], wide["P2"]):
        a = ALPHA0 * (y1 + y2) / (n1 + n2)
        d, z = log_odds(float(y1), float(y2), n1, n2, a, ALPHA0)
        rows.append({"term": term, "p1_docs": int(y1), "p2_docs": int(y2),
                     "p1_pct": round(100 * y1 / docs.get("P1", 1), 2), "p2_pct": round(100 * y2 / docs.get("P2", 1), 2),
                     "log_odds": round(d, 4), "z": round(z, 4)})
    df = pd.DataFrame(rows).sort_values(["z", "term"], ascending=[False, True]).reset_index(drop=True)

    by_term = {r["term"]: r for r in df.to_dict("records")}
    bigrams = [t for t in by_term if " " in t]

    def dominant(rec):
        """A word whose uses mostly come from one two-word term is shown as that term."""
        t = rec["term"]
        if " " in t:
            return rec
        tot = rec["p1_docs"] + rec["p2_docs"]
        cands = [by_term[b] for b in bigrams if t in b.split(" ")
                 and by_term[b]["p1_docs"] + by_term[b]["p2_docs"] >= 0.5 * tot
                 and (by_term[b]["z"] > 0) == (rec["z"] > 0)]
        return max(cands, key=lambda r: (r["p1_docs"] + r["p2_docs"], r["term"])) if cands else rec

    def pick(seq):
        chosen = []
        for rec in seq:
            rec = dominant(rec)
            t = rec["term"]
            if any(t == c or t in c.split(" ") or c in t.split(" ") for c in (x["term"] for x in chosen)):
                continue                      # skip a word already shown inside a two-word term, and vice versa
            chosen.append(rec)
            if len(chosen) == TERMS_SHOWN:
                break
        return chosen
    recs = df.to_dict("records")
    figs = {"sections": {p: int(docs.get(p, 0)) for p in ("P1", "P2")},
            "min_words": r["challenge_min_words"], "min_docs": TERM_MIN_DOCS, "alpha0": ALPHA0,
            "terms_scored": int(len(df)),
            "rising": sorted(pick(recs), key=lambda r: (-r["z"], r["term"])),
            "falling": sorted(pick(list(reversed(recs))), key=lambda r: (r["z"], r["term"]))}
    return figs, df


def compute(con, cut_filter: dict[str, str], top_names: list[str]) -> tuple[dict, dict[str, pd.DataFrame]]:
    s_f, s_df = stack(con)
    w_f, w_df = winners(con, top_names)
    t_f, t_df = topics(con, cut_filter)
    c_f, c_df = challenges(con)
    return ({"stack": s_f, "winners": w_f, "topics": t_f, "challenges": c_f},
            {"stack_buckets": s_df, "winner_lift": w_df, "topics": t_df, "challenge_terms": c_df})
