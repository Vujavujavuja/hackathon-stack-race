"""Project write-ups: split into body and "Challenges we ran into", count topic keywords,
extract challenge terms. Rules live in topics.yaml; verify re-implements the counting in SQL."""
from __future__ import annotations

import functools
import re

import yaml

from .config import ROOT

TOPICS_FILE = ROOT / "topics.yaml"

# Devpost's write-up template headings (one per line in both HF text and parsed pages)
HEADING = re.compile(
    r"^(inspiration|what it does|how (we|i) built it|challenges (we|i) ran into|challenges|"
    r"accomplishments that (we're|we are|i'm|i am) proud of|accomplishments|what (we|i) learned|"
    r"what's next for .{0,120}|what is next for .{0,120}|built with|try it out)$", re.I)
CHALLENGES = re.compile(r"^(challenges (we|i) ran into|challenges)$", re.I)
TRAILER = re.compile(r"^(built with|try it out)$", re.I)
WORD = re.compile(r"\b\w+\b", re.ASCII)   # ASCII \b and \w, as in RE2 (DuckDB)
TOKEN = re.compile(r"[a-z][a-z0-9]+")


@functools.cache
def rules() -> dict:
    d = yaml.safe_load(TOPICS_FILE.read_text())
    d["stopwords"] = sorted(set(d["stopwords"]))
    return d


def pattern(fragments: list[str]) -> str:
    """One case-insensitive regex for a topic, valid in Python re and RE2 (DuckDB)."""
    return r"(?i)\b(?:" + "|".join(fragments) + r")\b"


@functools.cache
def compiled() -> dict[str, re.Pattern]:
    r = rules()
    return {name: re.compile(pattern(frags), re.ASCII) for name, frags in (r["topics"] | r["types"]).items()}


def split_writeup(text: str | None) -> tuple[str, str]:
    """(body, challenges). Body: write-up lines without template headings, up to the
    Built With / Try it out trailer. Challenges: lines under the challenges heading."""
    if not isinstance(text, str) or not text:     # HF rows without a write-up load as NaN
        return "", ""
    body, chal, in_chal = [], [], False
    for line in text.split("\n"):
        s = line.strip()
        if not s:
            continue
        if TRAILER.match(s):
            break
        if HEADING.match(s):
            in_chal = bool(CHALLENGES.match(s))
            continue
        body.append(s)
        if in_chal:
            chal.append(s)
    return "\n".join(body), "\n".join(chal)


def n_words(s: str) -> int:
    return len(WORD.findall(s))


def lead(body: str, n: int) -> str:
    """The body up to the end of its n-th word: topic matching uses only the opening of each
    write-up, because P2 write-ups are much longer and longer texts hit any keyword list more."""
    for i, m in enumerate(WORD.finditer(body), 1):
        if i == n:
            return body[:m.end()]
    return body


def topics_of(title: str | None, body: str) -> list[str]:
    r = rules()
    if n_words(body) < r["min_words"]:
        return []
    text = f"{title or ''}\n{lead(body, r['lead_words'])}"
    return sorted(name for name, rx in compiled().items() if len(rx.findall(text)) >= r["min_hits"])


def challenge_terms(chal: str) -> set[str]:
    """Distinct unigrams and bigrams (neither word a stopword) in a challenges section."""
    stop = set(rules()["stopwords"])
    toks = TOKEN.findall(chal.lower())
    uni = {t for t in toks if t not in stop}
    bi = {f"{a} {b}" for a, b in zip(toks, toks[1:]) if a not in stop and b not in stop}
    return uni | bi
