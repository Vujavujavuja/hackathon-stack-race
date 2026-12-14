"""Scrape stage: Devpost listing -> hackathon pages -> galleries -> project pages.

Everything fetched goes through Fetcher (1 req/s, robots.txt, on-disk cache), so the stage
is resumable: rerunning skips anything already cached. Parsing for the database happens in
the clean stage, from the cache. This stage only writes small manifests to data/raw/scrape/.
"""
from __future__ import annotations

import json
import logging
import math
import random
import time

from .config import RAW, SHUFFLE_SEED, WINDOWS, P1_COVERAGE_THRESHOLD, window_of
from .http import Fetcher
from .parse import parse_gallery, parse_listing_item

log = logging.getLogger("hackrace.scrape")
MANIFEST = RAW / "scrape"
LISTING_URL = "https://devpost.com/api/hackathons?status[]=ended&per_page=40&page={}"


def _dump(name: str, obj) -> None:
    MANIFEST.mkdir(parents=True, exist_ok=True)
    tmp = MANIFEST / f"{name}.tmp"
    tmp.write_text(json.dumps(obj, default=str))
    tmp.replace(MANIFEST / name)


def _load(name: str, default=None):
    p = MANIFEST / name
    return json.loads(p.read_text()) if p.exists() else default


def gallery_page_url(hack_url: str, page: int) -> str:
    base = hack_url.rstrip("/") + "/project-gallery"
    return base if page == 1 else f"{base}?page={page}"


def scrape_listing(f: Fetcher) -> list[dict]:
    first = json.loads(f.get(LISTING_URL.format(1)))
    total = first["meta"]["total_count"]
    n_pages = math.ceil(total / 40)
    items: dict[int, dict] = {}
    for p in range(1, n_pages + 2):            # one extra page in case the list grew
        body = f.get(LISTING_URL.format(p))
        if not body:
            continue
        hs = json.loads(body)["hackathons"]
        for h in hs:
            items[int(h["id"])] = h
        if not hs:
            break
        if p % 50 == 0:
            log.info("listing page %d/%d (%d hackathons)", p, n_pages, len(items))
    log.info("listing: %d unique hackathons (API total_count %d)", len(items), total)
    raw = list(items.values())
    _dump("listing.json", raw)
    return raw


def p1_coverage(listing: list[dict]) -> dict:
    from .fetch import hf_hackathon_ids_with_projects, hf_hackathons
    hf_ids = {h["id"] for h in hf_hackathons()}
    with_proj = hf_hackathon_ids_with_projects()
    live_p1 = [parse_listing_item(h) for h in listing]
    live_p1 = [h for h in live_p1 if window_of(h["end_date"]) == "P1"]
    ids = {h["hackathon_id"] for h in live_p1}
    cov = {
        "live_p1_hackathons": len(ids),
        "in_hf_listing": len(ids & hf_ids),
        "in_hf_with_projects": len(ids & with_proj),
    }
    cov["coverage_listing"] = cov["in_hf_listing"] / max(cov["live_p1_hackathons"], 1)
    cov["coverage_with_projects"] = cov["in_hf_with_projects"] / max(cov["live_p1_hackathons"], 1)
    cov["missing_ids"] = sorted(ids - hf_ids)
    _dump("p1_coverage.json", cov)
    log.info("P1 coverage: %s", {k: v for k, v in cov.items() if k != "missing_ids"})
    return cov


def scrape_pages(f: Fetcher, hacks: list[dict]) -> None:
    """Hackathon main pages: sponsors, hosts, exact start/end timestamps, format."""
    for i, h in enumerate(hacks, 1):
        f.get(h["url"])
        if i % 200 == 0:
            log.info("hackathon pages %d/%d", i, len(hacks))


def scrape_galleries(f: Fetcher, hacks: list[dict]) -> dict[str, list[str]]:
    out = _load("galleries.json", {})
    for i, h in enumerate(hacks, 1):
        key = str(h["hackathon_id"])
        if key in out:
            continue
        first = f.get(gallery_page_url(h["url"], 1))
        urls: list[str] = []
        if first:
            g = parse_gallery(first)
            urls += g["project_urls"]
            for p in range(2, g["n_pages"] + 1):
                body = f.get(gallery_page_url(h["url"], p))
                if body:
                    urls += [u for u in parse_gallery(body)["project_urls"] if u not in urls]
        out[key] = urls
        if i % 25 == 0:
            _dump("galleries.json", out)
            log.info("galleries %d/%d, %d project urls so far", i, len(hacks),
                     sum(len(v) for v in out.values()))
    _dump("galleries.json", out)
    return out


def scrape_projects(f: Fetcher, urls: list[str], label: str) -> None:
    urls = sorted(set(urls))
    random.Random(SHUFFLE_SEED).shuffle(urls)      # any prefix is a uniform random sample
    _dump(f"{label}_project_order.json", urls)
    t0, done = time.time(), 0
    for i, u in enumerate(urls, 1):
        if f.cached(u):
            continue
        f.get(u)
        done += 1
        if done % 200 == 0:
            rate = done / (time.time() - t0)
            left = sum(1 for x in urls[i:] if not f.cached(x))
            log.info("%s projects %d/%d fetched; ~%.1f h left", label, i, len(urls), left / rate / 3600)
            _dump(f"{label}_progress.json", {"position": i, "total": len(urls), "ts": time.time()})
    _dump(f"{label}_progress.json", {"position": len(urls), "total": len(urls), "ts": time.time(), "done": True})


def run() -> None:
    from .fetch import hf_multi_hackathon_project_urls
    f = Fetcher()
    listing = _load("listing.json") or scrape_listing(f)
    items = [parse_listing_item(h) for h in listing]
    p2 = sorted([h for h in items if window_of(h["end_date"]) == "P2"], key=lambda h: h["end_date"])
    p1 = [h for h in items if window_of(h["end_date"]) == "P1"]
    log.info("live listing: %d P1 hackathons, %d P2 hackathons", len(p1), len(p2))
    cov = p1_coverage(listing)

    # 1. every P2 gallery page (project URLs)
    gal = scrape_galleries(f, p2)

    # 2. P1 gaps, only if HF coverage of the live listing is under the threshold
    if cov["coverage_with_projects"] < P1_COVERAGE_THRESHOLD:
        missing_ids = set(cov["missing_ids"])
        missing = [h for h in p1 if h["hackathon_id"] in missing_ids]
        log.info("P1 coverage %.1f%% < %.0f%%: scraping %d P1 hackathons missing from HF",
                 100 * cov["coverage_with_projects"], 100 * P1_COVERAGE_THRESHOLD, len(missing))
        gal = scrape_galleries(f, missing)

    # 3. P1 multi-hackathon prize projects (HF's prize column is per project)
    scrape_projects(f, hf_multi_hackathon_project_urls("P1"), "p1multi")

    # 4. hackathon pages (sponsors for the bias cut, exact dates), only for hackathons that
    #    have projects in the dataset: a gallery with projects, or projects in HF
    from .fetch import hf_hackathon_ids_with_projects
    with_projects = {int(k) for k, v in gal.items() if v} | hf_hackathon_ids_with_projects()
    scrape_pages(f, [h for h in p2 + p1 if h["hackathon_id"] in with_projects])

    # 5. every gallery project page, shuffled: the long tail of the crawl
    scrape_projects(f, [u for v in gal.values() for u in v], "gallery")
    log.info("scrape complete; %d network requests this run", f.n_network)
