from __future__ import annotations

import datetime as dt
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"
HF_DIR = RAW / "hf"
CACHE = RAW / "cache"          # raw HTTP responses, gzip, one file per URL
LOGS = ROOT / "logs"
DB_PATH = DATA / "hackrace.duckdb"
WRITEUPS_DB = DATA / "writeups.duckdb"   # full write-up text; rebuilt by clean, not committed
CHARTS = ROOT / "charts"
ASSETS = ROOT / "assets"
ALIASES = ROOT / "aliases.yaml"

USER_AGENT = ("hackathon-stack-race/0.1 (academic-style research on hackathon tech stacks; "
              "1 req/s; https://github.com/Vujavujavuja/hackathon-stack-race)")
MIN_INTERVAL_S = 1.05          # at most one request per second, across all hosts

WINDOWS = {
    "P1": (dt.date(2021, 12, 1), dt.date(2022, 11, 30)),
    "P2": (dt.date(2025, 12, 1), dt.date(2026, 11, 30)),
}
P1_COVERAGE_THRESHOLD = 0.80
SHUFFLE_SEED = 20221130


def window_of(d: dt.date | None) -> str | None:
    if d is None:
        return None
    for name, (a, b) in WINDOWS.items():
        if a <= d <= b:
            return name
    return None
