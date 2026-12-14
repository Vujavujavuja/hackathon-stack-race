"""Tag normalisation and alias resolution."""
from __future__ import annotations

import functools
import re
from dataclasses import dataclass

import yaml

from .config import ALIASES

CATEGORIES = [
    "LLM/model API", "agent framework", "vector DB", "frontend", "backend framework",
    "database", "cloud/hosting", "language", "hardware", "design tool", "other",
]


def norm(tag: str) -> str:
    """Lowercase, trim, collapse whitespace/underscores to '-', collapse repeated
    punctuation, strip leading/trailing separators. Keeps '.', '+', '#' (c++, c#, node.js)."""
    t = tag.strip().lower()
    t = re.sub(r"[\s_]+", "-", t)
    t = re.sub(r"-{2,}", "-", t)
    t = re.sub(r"\.{2,}", ".", t)
    t = re.sub(r"([^\w+#])\1+", r"\1", t)
    return t.strip("-.,;:/'\"!?()[]{}")


def compact(t: str) -> str:
    """Punctuation-insensitive key: 'react-js', 'react.js', 'reactjs' -> 'reactjs'.
    Keeps '+' and '#' so 'c++' and 'c#' stay apart from 'c'."""
    k = re.sub(r"[^\w+#]", "", t)
    return k or t


@dataclass(frozen=True)
class Canon:
    name: str
    category: str
    logo: str | None


@functools.cache
def load_aliases() -> tuple[dict[str, Canon], dict[str, Canon]]:
    """Returns (exact-norm -> Canon, compact-key -> Canon) from aliases.yaml."""
    data = yaml.safe_load(ALIASES.read_text())
    exact: dict[str, Canon] = {}
    by_compact: dict[str, Canon] = {}
    for name, spec in data["canonical"].items():
        cat = spec.get("category", "other")
        if cat not in CATEGORIES:
            raise ValueError(f"{name}: unknown category {cat!r}")
        c = Canon(name, cat, spec.get("logo"))
        for a in [name, *spec.get("aliases", [])]:
            a_n = norm(str(a))
            if a_n in exact and exact[a_n].name != name:
                raise ValueError(f"alias {a_n!r} maps to both {exact[a_n].name} and {name}")
            exact[a_n] = c
            k = compact(a_n)
            if k in by_compact and by_compact[k].name != name:
                raise ValueError(f"compact key {k!r} maps to both {by_compact[k].name} and {name}")
            by_compact[k] = c
    return exact, by_compact


def resolve(tag_norm: str) -> Canon | None:
    exact, by_compact = load_aliases()
    return exact.get(tag_norm) or by_compact.get(compact(tag_norm))
