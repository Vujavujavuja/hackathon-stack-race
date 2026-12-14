"""Semi-automatic alias suggestions: top raw tags -> rapidfuzz clusters for human review.

`python -m hackrace.aliases` writes data/alias_clusters.csv. Every cluster is reviewed by
hand and only the correct merges go into aliases.yaml (react-native is not react).
"""
from __future__ import annotations

import collections
import csv

from rapidfuzz import fuzz, process

from .config import DATA
from .tags import compact, norm


def tag_counts() -> collections.Counter:
    """Counts of normalised tags over all projects currently in the database."""
    import duckdb
    from .config import DB_PATH
    con = duckdb.connect(str(DB_PATH), read_only=True)
    rows = con.sql("SELECT tag_raw, count(DISTINCT project_url) FROM tags GROUP BY 1").fetchall()
    c = collections.Counter()
    for raw, n in rows:
        c[norm(raw)] += n
    return c


def clusters(counts: collections.Counter, top: int = 1000, cutoff: float = 86.0) -> list[list[str]]:
    names = [t for t, _ in counts.most_common(top)]
    keys = [compact(t) for t in names]
    parent = list(range(len(names)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    sim = process.cdist(keys, keys, scorer=fuzz.ratio, score_cutoff=cutoff, workers=-1)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if sim[i][j]:
                parent[find(i)] = find(j)
    # token containment: 'gemini' vs 'google-gemini' / 'gemini-api'
    tokens = [set(t.replace(".", "-").split("-")) for t in names]
    for i in range(len(names)):
        for j in range(len(names)):
            if i != j and len(tokens[i]) == 1 and tokens[i] < tokens[j] and len(keys[i]) >= 4:
                parent[find(j)] = find(i)
    groups: dict[int, list[str]] = collections.defaultdict(list)
    for i, t in enumerate(names):
        groups[find(i)].append(t)
    return sorted((sorted(g, key=lambda t: -counts[t]) for g in groups.values() if len(g) > 1),
                  key=lambda g: -sum(counts[t] for t in g))


def main() -> None:
    counts = tag_counts()
    out = DATA / "alias_clusters.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cluster", "tag", "projects"])
        for i, g in enumerate(clusters(counts), 1):
            for t in g:
                w.writerow([i, t, counts[t]])
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
