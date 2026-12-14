"""Polite, cached HTTP fetcher: 1 request/second, robots.txt, retries, on-disk cache."""
from __future__ import annotations

import fcntl
import gzip
import hashlib
import json
import logging
import time
import urllib.robotparser
from pathlib import Path
from urllib.parse import urlsplit

import httpx

from .config import CACHE, LOGS, MIN_INTERVAL_S, USER_AGENT

log = logging.getLogger("hackrace.http")
SUBDOMAIN_CHECKS = 5
RATE_FILE = LOGS / ".last_request"


class Fetcher:
    def __init__(self, cache_dir: Path = CACHE, min_interval: float = MIN_INTERVAL_S):
        self.cache_dir = cache_dir
        self.min_interval = min_interval
        self._robots: dict[str, urllib.robotparser.RobotFileParser] = {}
        self._robots_body: dict[str, str] = {}
        self._sub_ok = 0
        self.client = httpx.Client(headers={"User-Agent": USER_AGENT}, follow_redirects=True,
                                   timeout=httpx.Timeout(30.0, connect=15.0))
        LOGS.mkdir(parents=True, exist_ok=True)
        self.fail_log = LOGS / "failures.log"
        self.n_network = 0

    # -- cache -------------------------------------------------------------
    def _path(self, url: str) -> Path:
        h = hashlib.sha1(url.encode()).hexdigest()
        return self.cache_dir / h[:2] / f"{h}.gz"

    def cached(self, url: str) -> bool:
        return self._path(url).exists()

    def _read(self, url: str) -> tuple[int, str]:
        rec = json.loads(gzip.decompress(self._path(url).read_bytes()))
        return rec["status"], rec["body"]

    def _write(self, url: str, status: int, body: str) -> None:
        p = self._path(url)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(json.dumps(
            {"url": url, "status": status, "fetched_at": time.time(), "body": body}).encode()))
        tmp.replace(p)

    # -- politeness ---------------------------------------------------------
    def _wait(self) -> None:
        """Global throttle shared by every hackrace process on this machine (scrape and
        verify may run at once): a lock file holds the time of the last request."""
        with RATE_FILE.open("a+") as fh:
            fcntl.flock(fh, fcntl.LOCK_EX)
            fh.seek(0)
            try:
                last = float(fh.read().strip() or 0)
            except ValueError:
                last = 0.0
            wait = last + self.min_interval - time.time()
            if wait > 0:
                time.sleep(wait)
            fh.seek(0)
            fh.truncate()
            fh.write(f"{time.time():.3f}")
            fh.flush()
            fcntl.flock(fh, fcntl.LOCK_UN)

    def allowed(self, url: str) -> bool:
        host = urlsplit(url).netloc
        key = host
        if host.endswith(".devpost.com"):
            # hackathon subdomains are one Rails app with one robots.txt. Verify that on the
            # first few subdomains; once SUBDOMAIN_CHECKS of them match devpost.com's file,
            # reuse it for every *.devpost.com host instead of spending a request per host.
            if self._sub_ok >= SUBDOMAIN_CHECKS:
                key = "devpost.com"
        if key not in self._robots:
            status, body = self.get_raw(f"https://{key}/robots.txt", check_robots=False)
            body = body if status == 200 else ""
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(body.splitlines())
            self._robots[key] = rp
            self._robots_body[key] = body
            if key != "devpost.com" and key.endswith(".devpost.com"):
                if "devpost.com" not in self._robots_body:
                    self.allowed("https://devpost.com/")
                if body == self._robots_body["devpost.com"]:
                    self._sub_ok += 1
                else:
                    self._sub_ok = -10**9      # a mismatch: check every host individually
                    log.warning("robots.txt on %s differs from devpost.com", key)
        return self._robots[key].can_fetch(USER_AGENT, url)

    # -- fetch ----------------------------------------------------------------
    def get_raw(self, url: str, *, check_robots: bool = True, refresh: bool = False,
                accept: str | None = None, retries: int = 5) -> tuple[int, str]:
        if not refresh and self.cached(url):
            return self._read(url)
        if check_robots and not self.allowed(url):
            self._fail(url, "disallowed by robots.txt")
            return 999, ""
        headers = {"Accept": accept} if accept else {}
        for attempt in range(retries):
            self._wait()
            try:
                r = self.client.get(url, headers=headers)
                self.n_network += 1
            except httpx.HTTPError as e:
                err = f"{type(e).__name__}: {e}"
            else:
                if r.status_code in (200, 404, 410):
                    if not refresh:
                        self._write(url, r.status_code, r.text)
                    if r.status_code != 200:
                        self._fail(url, f"HTTP {r.status_code}")
                    return r.status_code, r.text
                err = f"HTTP {r.status_code}"
                if r.status_code == 429:
                    time.sleep(int(r.headers.get("Retry-After", "60") or 60))
            backoff = min(2 ** (attempt + 1), 120)
            log.warning("retry %s in %ss (%s)", url, backoff, err)
            time.sleep(backoff)
        self._fail(url, f"gave up after {retries} attempts: {err}")
        return 0, ""

    def get(self, url: str, **kw) -> str | None:
        status, body = self.get_raw(url, **kw)
        return body if status == 200 else None

    def _fail(self, url: str, msg: str) -> None:
        with self.fail_log.open("a") as f:
            f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{url}\t{msg}\n")
