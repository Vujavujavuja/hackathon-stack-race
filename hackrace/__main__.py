"""CLI: python -m hackrace {all,fetch,scrape,clean,analyze,chart,verify}."""
from __future__ import annotations

import argparse
import logging
import sys

from .config import LOGS

STAGES = ["fetch", "scrape", "clean", "analyze", "chart", "verify"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="hackrace", description=__doc__)
    ap.add_argument("stage", choices=["all", *STAGES])
    ap.add_argument("--spot-check", type=int, default=30, help="live pages to re-fetch in verify")
    args = ap.parse_args(argv)
    LOGS.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s",
                        handlers=[logging.StreamHandler(sys.stderr),
                                  logging.FileHandler(LOGS / "hackrace.log")])
    logging.getLogger("httpx").setLevel(logging.WARNING)
    for stage in STAGES if args.stage == "all" else [args.stage]:
        logging.getLogger("hackrace").info("=== stage %s ===", stage)
        if stage == "fetch":
            from . import fetch; fetch.run()
        elif stage == "scrape":
            from . import scrape; scrape.run()
        elif stage == "clean":
            from . import clean; clean.run()
        elif stage == "analyze":
            from . import analyze; analyze.run()
        elif stage == "chart":
            from . import chart; chart.run()
        elif stage == "verify":
            from . import verify
            if not verify.run(spot_check=args.spot_check):
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
