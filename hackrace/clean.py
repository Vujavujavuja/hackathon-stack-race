"""Clean stage: HF dataset + scrape cache -> data/hackrace.duckdb.

Tables
  hackathons          one row per hackathon whose submission period ended in P1 or P2
  projects            one row per project URL (deduplicated), assigned to one window
  project_hackathons  every (project, in-window hackathon) submission
  tags                long format: one row per (project, raw tag), with canonical name
  meta                key/value facts about the build (coverage, crawl progress)
Also writes unmapped_tags.csv (top 300 tags with no entry in aliases.yaml).
"""
from __future__ import annotations

import ast
import collections
import csv
import datetime as dt
import json
import logging
import re

import duckdb
import pandas as pd

from .config import DB_PATH, ROOT, WRITEUPS_DB, window_of
from .fetch import HF_PARQUET, hf_hackathons
from .http import Fetcher
from .parse import (host_slug, parse_hackathon_page, parse_listing_item, parse_period_end,
                    parse_project)
from .scrape import _load
from .tags import compact, norm, resolve
from .text import challenge_terms, lead, n_words, rules, split_writeup, topics_of

log = logging.getLogger("hackrace.clean")

# Hackathons whose name, theme tags, sponsors or host mention AI, LLMs or a model vendor.
AI_PATTERN = re.compile(r"""\b(
    ai | a\.i\. | artificial[\s-]intelligence | machine[\s-]learning | ml | llms? | genai |
    gen[\s-]ai | generative | gpt[\w.-]* | chatgpt | openai | gemini | google[\s-]ai |
    deepmind | anthropic | claude | azure[\s-]openai | microsoft[\s-]ai | copilot |
    llama | meta[\s-]ai | mistral(\s?ai)? | cohere | hugging[\s-]?face | perplexity |
    groq | xai | grok | nvidia | bedrock | vertex[\s-]?ai | agentic | ai[\s-]agents? |
    agents? | elevenlabs | deepseek | qwen | together[\s-]ai | fireworks[\s-]ai |
    langchain | llamaindex | cerebras | sambanova | replicate | stability[\s-]ai |
    openrouter | [a-z]*ai(?=hack|thon)
    )\b | \b(hack|build|gen|open|deep|create|ignite|cognit)ai\b | \bai(hack|thon)""",
    re.I | re.X)


def ai_mentions(*fields) -> list[str]:
    hits = []
    for f in fields:
        for v in (f if isinstance(f, (list, tuple)) else [f]):
            if v and AI_PATTERN.search(str(v)):
                hits.append(str(v))
    return hits


def _lit(s: str | None) -> list:
    if not s:
        return []
    try:
        v = ast.literal_eval(s)
    except (ValueError, SyntaxError):
        return []
    return [str(x) for x in v] if isinstance(v, (list, tuple)) else []


# --------------------------------------------------------------------------- hackathons
def build_hackathons(f: Fetcher) -> dict[int, dict]:
    live = {int(h["id"]): h for h in (_load("listing.json") or [])}
    hf = {int(h["id"]): h for h in hf_hackathons()}
    out: dict[int, dict] = {}
    for hid in set(live) | set(hf):
        rec = parse_listing_item(live.get(hid) or hf[hid])
        w = window_of(rec["end_date"])
        if w is None:
            continue
        rec["window"] = w
        rec["source"] = "hf" if (w == "P1" and hid in hf) else "scrape"
        rec["in_hf_listing"] = hid in hf
        rec["in_live_listing"] = hid in live
        page = {"sponsors": [], "hosts": [], "start_ts": None, "end_ts": None,
                "attendance_mode": None, "keywords": []}
        if f.cached(rec["url"]):
            status, body = f._read(rec["url"])
            if status == 200:
                page = parse_hackathon_page(body)
        rec["page_fetched"] = f.cached(rec["url"])
        rec.update(sponsors=page["sponsors"], hosts=page["hosts"], start_ts=page["start_ts"],
                   end_ts=page["end_ts"], keywords=page["keywords"])
        mode = page["attendance_mode"] or ""
        rec["format"] = ("online" if mode.startswith("Online") else "in-person" if mode.startswith("Offline")
                         else "hybrid" if mode.startswith("Mixed")
                         else "online" if rec["is_online"] else "in-person")
        hits = ai_mentions(rec["name"], rec["themes"], rec["keywords"], rec["sponsors"],
                           rec["hosts"], rec["organization_name"])
        rec["ai_mentioned"] = bool(hits)
        rec["ai_mentions"] = sorted(set(hits))
        out[hid] = rec
    return out


# --------------------------------------------------------------------------- projects
def _pick(subs: list[tuple[int, list[str]]], hacks: dict[int, dict]) -> tuple[int, list[str]]:
    """Primary hackathon for a deduplicated project: the in-window hackathon it won in
    (latest if several), else the latest-ending one. Returns (hackathon_id, prizes)."""
    won = [s for s in subs if s[1]]
    pool = won or subs
    return max(pool, key=lambda s: (hacks[s[0]]["end_date"], s[0]))


def build_hf_projects(f: Fetcher, hacks: dict[int, dict]) -> list[dict]:
    p1_ids = [h for h, r in hacks.items() if r["window"] == "P1"]
    con = duckdb.connect()
    con.execute("CREATE TABLE w(id BIGINT)")
    con.executemany("INSERT INTO w VALUES (?)", [(i,) for i in p1_ids])
    df = con.sql(f"""
        WITH n AS (SELECT project_link, count(DISTINCT hackathon_id) n_hacks FROM '{HF_PARQUET}' GROUP BY 1)
        SELECT p.hackathon_id, p.project_link, p.title, p.team_members, p.prize, p.tags, p.full_desc, n.n_hacks
        FROM '{HF_PARQUET}' p JOIN w ON p.hackathon_id = w.id JOIN n USING (project_link)""").df()
    out = []
    for url, g in df.groupby("project_link", sort=False):
        first = g.iloc[0]
        hf_prize = _lit(first["prize"])
        multi = int(first["n_hacks"]) > 1
        prize_source = "hf"
        subs = [(int(h), hf_prize) for h in g["hackathon_id"].unique()]
        if multi and hf_prize:
            # HF repeats a project's prizes on every hackathon it was submitted to;
            # attribute them per hackathon from the project page where we have it
            prize_source = "hf_unattributed"
            if f.cached(url):
                status, body = f._read(url)
                if status == 200:
                    parsed = parse_project(body)
                    by_slug = {s["hackathon_slug"]: s["prizes"] for s in parsed["submissions"]}
                    subs = [(h, by_slug.get(hacks[h]["slug"], [])) for h, _ in subs]
                    prize_source = "page"
        hid, prizes = _pick(subs, hacks)
        out.append({
            "project_url": url, "title": first["title"], "hackathon_id": hid,
            "team_size": len(_lit(first["team_members"])) or None,
            "tags_raw": _lit(first["tags"]), "prize_raw": prizes, "is_winner": bool(prizes),
            "prize_source": prize_source, "source": "hf",
            "submissions": [h for h, _ in subs], "writeup": first["full_desc"] or "",
        })
    return out


def build_scraped_projects(f: Fetcher, hacks: dict[int, dict]) -> tuple[list[dict], dict]:
    gal = _load("galleries.json", {})
    url_hacks: dict[str, list[int]] = collections.defaultdict(list)
    for hid, urls in gal.items():
        hid = int(hid)
        if hid in hacks:          # P2 galleries, plus P1 hackathons missing from HF
            for u in urls:
                url_hacks[u].append(hid)
    stats = collections.Counter(gallery_urls=len(url_hacks))
    # gallery headers state a total ("1 - 24 of N") that includes projects not shown publicly
    from .scrape import gallery_page_url
    from .parse import parse_gallery
    for hid in gal:
        h = hacks.get(int(hid))
        u = gallery_page_url(h["url"], 1) if h else None
        if u and f.cached(u):
            st, body = f._read(u)
            if st == 200:
                g = parse_gallery(body)
                stats["gallery_stated_total"] += g["total"] if g["total"] is not None else len(g["project_urls"])
                stats["gallery_listed_urls"] += len(gal[hid])
    out = []
    for url, hids in url_hacks.items():
        if not f.cached(url):
            stats["not_fetched_yet"] += 1
            continue
        status, body = f._read(url)
        if status != 200:
            stats[f"http_{status}"] += 1
            continue
        p = parse_project(body)
        stats["parsed"] += 1
        by_slug = {s["hackathon_slug"]: s["prizes"] for s in p["submissions"]}
        subs = [(h, by_slug.get(hacks[h]["slug"], [])) for h in hids]
        hid, prizes = _pick(subs, hacks)
        out.append({
            "project_url": url, "title": p["title"], "hackathon_id": hid,
            "team_size": p["team_size"] or None, "tags_raw": p["tags"], "prize_raw": prizes,
            "is_winner": bool(prizes), "prize_source": "page", "source": "scrape",
            "submissions": hids, "writeup": p["writeup"],
        })
    return out, dict(stats)


# --------------------------------------------------------------------------- main
def run() -> None:
    f = Fetcher()
    hacks = build_hackathons(f)
    log.info("hackathons in windows: %s", collections.Counter(h["window"] for h in hacks.values()))
    hf_rows = build_hf_projects(f, hacks)
    sc_rows, sc_stats = build_scraped_projects(f, hacks)
    log.info("HF P1 projects %d; scraped projects %d; %s", len(hf_rows), len(sc_rows), sc_stats)

    # dedupe on project URL across sources: a URL present in both keeps the scraped row
    scraped = {r["project_url"] for r in sc_rows}
    cross = [r for r in hf_rows if r["project_url"] in scraped]
    projects = [r for r in hf_rows if r["project_url"] not in scraped] + sc_rows
    for r in projects:
        h = hacks[r["hackathon_id"]]
        r.update(hackathon_slug=h["slug"], hackathon_name=h["name"], end_date=h["end_date"],
                 period=h["window"], n_tags_raw=len(r["tags_raw"]))

    # tags: normalise, resolve aliases; unmapped tags group by punctuation-insensitive key
    variant_counts: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for r in projects:
        for t in set(norm(x) for x in r["tags_raw"]):
            if t and not resolve(t):
                variant_counts[compact(t)][t] += 1
    unmapped_name = {k: c.most_common(1)[0][0] for k, c in variant_counts.items()}
    tag_rows = []
    for r in projects:
        seen = set()
        for raw in r["tags_raw"]:
            t = norm(raw)
            if not t or (raw, t) in seen:
                continue
            seen.add((raw, t))
            c = resolve(t)
            tag_rows.append({
                "project_url": r["project_url"], "period": r["period"], "source": r["source"],
                "tag_raw": raw, "tag_norm": t,
                "canonical": c.name if c else unmapped_name[compact(t)],
                "category": c.category if c else "other", "mapped": c is not None,
            })

    DB_PATH.unlink(missing_ok=True)
    con = duckdb.connect(str(DB_PATH))
    hdf = pd.DataFrame([{k: v for k, v in h.items()} | {"hackathon_id": k} for k, h in hacks.items()])
    con.register("hdf", hdf)
    con.execute("""CREATE TABLE hackathons AS SELECT hackathon_id, slug, name, url, "window" AS period,
        end_date::DATE AS end_date, submission_period_dates, start_ts, end_ts, format, location,
        organization_name, hosts, sponsors, themes, keywords, ai_mentioned, ai_mentions,
        winners_announced, registrations_count, invite_only, in_hf_listing, in_live_listing,
        page_fetched, source FROM hdf ORDER BY end_date, hackathon_id""")
    pdf = pd.DataFrame(projects)
    con.register("pdf", pdf)
    con.execute("""CREATE TABLE projects AS SELECT project_url, title, hackathon_id, hackathon_slug,
        hackathon_name, end_date::DATE AS end_date, period, team_size::INTEGER AS team_size,
        n_tags_raw::INTEGER AS n_tags_raw, prize_raw, is_winner, prize_source, source
        FROM pdf ORDER BY period, project_url""")
    con.execute("ALTER TABLE projects ADD PRIMARY KEY (project_url)")
    links = pd.DataFrame([{"project_url": r["project_url"], "hackathon_id": h}
                          for r in projects for h in r["submissions"]])
    con.register("ldf", links)
    con.execute("CREATE TABLE project_hackathons AS SELECT DISTINCT * FROM ldf")
    tdf = pd.DataFrame(tag_rows)
    con.register("tdf", tdf)
    con.execute("""CREATE TABLE tags AS SELECT project_url, period, source, tag_raw, tag_norm,
        canonical, category, mapped FROM tdf""")

    build_text_tables(con, projects)

    cov = _load("p1_coverage.json", {})
    progress = _load("gallery_progress.json", {})
    meta = {
        "built_at": dt.datetime.now().isoformat(timespec="seconds"),
        "p1_coverage": {k: v for k, v in cov.items() if k != "missing_ids"},
        "scrape_stats": sc_stats, "crawl_progress": progress,
        "cross_window_duplicates_dropped_from_hf": len(cross),
        "hf_multi_hackathon_prize_projects": collections.Counter(r["prize_source"] for r in hf_rows),
    }
    con.execute("CREATE TABLE meta(key VARCHAR PRIMARY KEY, value JSON)")
    con.executemany("INSERT INTO meta VALUES (?, ?)", [(k, json.dumps(v, default=str)) for k, v in meta.items()])
    con.close()
    write_unmapped(tag_rows)
    log.info("wrote %s: %s", DB_PATH, {k: len(v) for k, v in
             {"hackathons": hacks, "projects": projects, "tags": tag_rows}.items()})


def build_text_tables(con, projects: list[dict]) -> None:
    """Write-ups: full text to WRITEUPS_DB (not committed); per-project features and
    challenge-term document counts to the main database."""
    r = rules()
    text_rows, feat_rows = [], []
    term_docs: dict[tuple[str, str], int] = collections.Counter()
    for p in projects:
        body, chal = split_writeup(p.get("writeup"))
        nw, nc = n_words(body), n_words(chal)
        text_rows.append((p["project_url"], p["period"], p["title"], body, chal))
        feat_rows.append({"project_url": p["project_url"], "period": p["period"], "n_words": nw,
                          "n_challenge_words": nc, "topics": topics_of(p["title"], body)})
        if nc >= r["challenge_min_words"]:
            for t in challenge_terms(lead(chal, r["challenge_lead_words"])):
                term_docs[(p["period"], t)] += 1
    WRITEUPS_DB.unlink(missing_ok=True)
    wc = duckdb.connect(str(WRITEUPS_DB))
    wc.execute("CREATE TABLE writeups(project_url VARCHAR PRIMARY KEY, period VARCHAR, title VARCHAR, "
               "body VARCHAR, challenges VARCHAR)")
    wc.register("wdf", pd.DataFrame(text_rows, columns=["project_url", "period", "title", "body", "challenges"]))
    wc.execute("INSERT INTO writeups SELECT * FROM wdf")
    wc.close()
    fdf = pd.DataFrame(feat_rows)
    con.register("fdf", fdf)
    con.execute("""CREATE TABLE project_text AS SELECT project_url, period, n_words::INTEGER AS n_words,
        n_challenge_words::INTEGER AS n_challenge_words, topics::VARCHAR[] AS topics FROM fdf ORDER BY project_url""")
    total = collections.Counter()
    for (_, t), v in term_docs.items():
        total[t] += v
    # keep every period's count for terms in at least 10 challenge sections overall
    tdf = pd.DataFrame([{"period": k[0], "term": k[1], "docs": v} for k, v in term_docs.items() if total[k[1]] >= 10])
    con.register("ctdf", tdf)
    con.execute("CREATE TABLE challenge_terms AS SELECT period, term, docs::INTEGER AS docs FROM ctdf ORDER BY 1, 2")
    log.info("write-ups: %d projects, %d with topics, %d challenge terms",
             len(feat_rows), sum(bool(f["topics"]) for f in feat_rows), len(tdf))


def write_unmapped(tag_rows: list[dict], top: int = 300) -> None:
    per = collections.defaultdict(lambda: {"P1": set(), "P2": set(), "variants": collections.Counter()})
    for t in tag_rows:
        if t["mapped"]:
            continue
        e = per[t["canonical"]]
        e[t["period"]].add(t["project_url"])
        e["variants"][t["tag_norm"]] += 1
    rows = sorted(((k, len(v["P1"]), len(v["P2"]), "|".join(x for x, _ in v["variants"].most_common(5)))
                   for k, v in per.items()), key=lambda r: -(r[1] + r[2]))[:top]
    with (ROOT / "unmapped_tags.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["tag", "projects_p1", "projects_p2", "projects_total", "variants"])
        for k, a, b, v in rows:
            w.writerow([k, a, b, a + b, v])
