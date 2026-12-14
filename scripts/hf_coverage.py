"""Step 0 check: what the Hugging Face dataset alvanlii/devpost-hackathon-projects
covers for the target windows. Reads only Hugging Face files, never devpost.com.

Usage: python -I scripts/hf_coverage.py [data/raw/hf]
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path

import duckdb
import httpx

REPO = "https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects/resolve/main"
FILES = ("hackathons.json", "combined_hackathons.parquet", "README.md")
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}
WINDOWS = {
    "P1 (Dec 2021 - Nov 2022)": ("2021-12-01", "2022-11-30"),
    "Latest full 12 months in HF (Dec 2023 - Nov 2024)": ("2023-12-01", "2024-11-30"),
    "P2 (Dec 2025 - Nov 2026)": ("2025-12-01", "2026-11-30"),
}


def download(dest: Path) -> None:
    dest.mkdir(parents=True, exist_ok=True)
    with httpx.Client(follow_redirects=True, timeout=600) as c:
        for name in FILES:
            out = dest / name
            if out.exists():
                continue
            with c.stream("GET", f"{REPO}/{name}") as r:
                r.raise_for_status()
                with out.open("wb") as f:
                    for chunk in r.iter_bytes():
                        f.write(chunk)


def parse_end(s: str) -> dt.date:
    """End date from strings like 'Oct 01 - Dec 04, 2024', 'Dec 15, 2023 - Jan 10, 2024',
    'Mar 03 - 05, 2022' or 'Mar 03, 2022'."""
    s = s.strip()
    m = re.search(r"-\s*([A-Z][a-z]{2})?\s*(\d{1,2}),\s*(\d{4})$", s)
    if m:
        mon = m.group(1) or re.match(r"([A-Z][a-z]{2})", s).group(1)
        return dt.date(int(m.group(3)), MONTHS[mon], int(m.group(2)))
    m = re.fullmatch(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", s)
    if not m:
        raise ValueError(f"unparsed date range: {s!r}")
    return dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))


def main(root: Path) -> None:
    download(root)
    hacks = json.loads((root / "hackathons.json").read_text())
    con = duckdb.connect()
    con.execute("CREATE TABLE ends(hid BIGINT, end_date DATE)")
    con.executemany("INSERT INTO ends VALUES (?, ?)",
                    [(h["id"], parse_end(h["submission_period_dates"])) for h in hacks])
    pq = (root / "combined_hackathons.parquet").as_posix()
    total, links, hk = con.execute(f"SELECT count(*), count(DISTINCT project_link), count(DISTINCT hackathon_id) FROM '{pq}'").fetchone()
    print(f"hackathons.json: {len(hacks)} hackathons; latest end date {con.execute('SELECT max(end_date) FROM ends').fetchone()[0]}")
    print(f"combined_hackathons.parquet: {total} rows, {links} unique project links, {hk} hackathons")
    print(f"projects whose hackathon_id is missing from hackathons.json: "
          f"{con.execute(f'SELECT count(*) FROM {chr(39)}{pq}{chr(39)} p ANTI JOIN ends e ON p.hackathon_id = e.hid').fetchone()[0]}")
    for label, (a, b) in WINDOWS.items():
        listed, with_proj, projects, tagged, winners = con.execute(f"""
            SELECT (SELECT count(*) FROM ends WHERE end_date BETWEEN '{a}' AND '{b}'),
                   count(DISTINCT p.hackathon_id), count(DISTINCT project_link),
                   count(DISTINCT project_link) FILTER (WHERE tags NOT IN ('[]', '')),
                   count(DISTINCT project_link) FILTER (WHERE prize NOT IN ('[]', ''))
            FROM '{pq}' p JOIN ends e ON p.hackathon_id = e.hid
            WHERE e.end_date BETWEEN '{a}' AND '{b}'""").fetchone()
        share = f"{100 * with_proj / listed:.1f}%" if listed else "n/a"
        print(f"{label}: {listed} hackathons listed, {with_proj} with projects ({share}), "
              f"{projects} projects, {tagged} with tags, {winners} with a prize")


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/hf"))
