"""Fetch stage: download the Hugging Face dataset alvanlii/devpost-hackathon-projects."""
from __future__ import annotations

import functools
import json
import logging

import duckdb
import httpx

from .config import HF_DIR, WINDOWS
from .parse import parse_period_end

log = logging.getLogger("hackrace.fetch")
HF_REPO = "https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects/resolve/main"
HF_FILES = ("hackathons.json", "combined_hackathons.parquet", "README.md")
HF_PARQUET = HF_DIR / "combined_hackathons.parquet"


def run() -> None:
    HF_DIR.mkdir(parents=True, exist_ok=True)
    with httpx.Client(follow_redirects=True, timeout=600) as c:
        for name in HF_FILES:
            out = HF_DIR / name
            if out.exists():
                log.info("have %s (%d bytes)", name, out.stat().st_size)
                continue
            log.info("downloading %s", name)
            tmp = out.with_suffix(".part")
            with c.stream("GET", f"{HF_REPO}/{name}") as r:
                r.raise_for_status()
                with tmp.open("wb") as f:
                    for chunk in r.iter_bytes(1 << 20):
                        f.write(chunk)
            tmp.replace(out)


@functools.cache
def hf_hackathons() -> list[dict]:
    return json.loads((HF_DIR / "hackathons.json").read_text())


@functools.cache
def hf_end_dates() -> dict[int, object]:
    return {int(h["id"]): parse_period_end(h["submission_period_dates"]) for h in hf_hackathons()}


def hf_hackathon_ids_with_projects() -> set[int]:
    return {r[0] for r in duckdb.sql(f"SELECT DISTINCT hackathon_id FROM '{HF_PARQUET}'").fetchall()}


def hf_multi_hackathon_project_urls(window: str) -> list[str]:
    """Projects in `window` that HF lists under more than one hackathon and that carry a
    prize. HF's prize column is per project, so these need their page to attribute it."""
    a, b = WINDOWS[window]
    ids = [k for k, d in hf_end_dates().items() if d and a <= d <= b]
    con = duckdb.connect()
    con.execute("CREATE TABLE w(id BIGINT)")
    con.executemany("INSERT INTO w VALUES (?)", [(i,) for i in ids])
    rows = con.sql(f"""
        WITH p AS (SELECT project_link, hackathon_id, prize FROM '{HF_PARQUET}'),
        multi AS (SELECT project_link FROM p GROUP BY 1 HAVING count(DISTINCT hackathon_id) > 1)
        SELECT DISTINCT p.project_link FROM p JOIN w ON p.hackathon_id = w.id
        JOIN multi USING (project_link) WHERE p.prize NOT IN ('[]', '')""").fetchall()
    return sorted(r[0] for r in rows)
