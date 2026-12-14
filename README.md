# hackathon-stack-race

How the technologies in Devpost hackathon projects changed after ChatGPT. The pipeline compares the self-reported "Built with" tags of projects from two equal 12-month windows:

- **P1, pre-ChatGPT:** hackathons whose submission period ended 1 Dec 2021 to 30 Nov 2022
- **P2, latest:** hackathons whose submission period ended 1 Dec 2025 to 30 Nov 2026

It produces a cleaned dataset, ranked comparisons for all projects, for winners only, and with AI-themed or AI-sponsored hackathons excluded, treemap charts, and [`findings.md`](findings.md), whose every number is regenerated and checked by `python -m hackrace verify`.

![All projects, portrait](charts/treemap_all_1080x1350.png)

## Run it

Python 3.11+ and [uv](https://docs.astral.sh/uv/) (or any venv). The SVG logo rendering needs the system cairo library (`brew install cairo` on macOS, `apt install libcairo2` on Debian/Ubuntu).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -m hackrace all
```

`all` runs these stages in order. Each can be run alone:

| Stage | What it does |
|---|---|
| `fetch` | Downloads the Hugging Face dataset `alvanlii/devpost-hackathon-projects` into `data/raw/hf/`. |
| `scrape` | Devpost listing API (all ended hackathons) → P2 galleries → P1 hackathons missing from HF → hackathon pages → every project page, at 1 request per second. Resumable: every response is cached gzip-compressed in `data/raw/cache/`, so a rerun only fetches what is missing. |
| `clean` | Parses HF and the cache into `data/hackrace.duckdb`, normalises tags through `aliases.yaml`, writes `unmapped_tags.csv`. |
| `analyze` | Shares, ranks and headline figures; writes `data/rankings_*.csv`, `data/findings_figures.json` and `findings.md`. |
| `chart` | Treemaps in `charts/` (PNG and SVG, 1080x1350 and 1080x1080, three cuts). |
| `verify` | Re-fetches 30 random scraped project pages and compares tags and winner status. Recomputes every figure with an independent SQL path and requires `findings.md` to re-render identically. Runs sanity checks (window counts, share bounds, unique canonical names, near-duplicates in the top 150, chart labels against the CSVs). Results go to `data/verify_report.json`. |

`python -m hackrace.aliases` writes `data/alias_clusters.csv`: rapidfuzz clusters of the top 1,000 tags, used to build and review `aliases.yaml`.

## Outputs

| Path | Contents |
|---|---|
| `data/hackrace.duckdb` | Tables `hackathons`, `projects` (one row per project URL, `source` = `hf` or `scrape`), `project_hackathons`, `tags` (long format: raw tag, normalised tag, canonical name, category) and `meta`. |
| `data/rankings_all.csv`, `rankings_winners.csv`, `rankings_no_ai_sponsor.csv` | For the union of the top 120 technologies in each window: projects, share and rank per window, `rank_change = P1_rank - P2_rank`, status (`up`, `down`, `same`, `NEW`, `DROPPED`). |
| `aliases.yaml` | Canonical technology names, their aliases, category, Simple Icons logo slug, and reviewed non-duplicate pairs. |
| `unmapped_tags.csv` | The 300 most used tags with no alias entry. |
| `charts/*.png`, `charts/*.svg` | Treemaps; `*.tiles.json` records what each tile shows; `hidden_tiles.log` lists tile labels hidden for lack of space. |
| `findings.md` | Headline stats, risers, fallers, NEW and DROPPED for all three cuts, the bias-control comparison and limitations. |

## Method

- **Windows** are assigned by the end of each hackathon's submission period, as given in Devpost's listing (`submission_period_dates`). Exact timestamps from each hackathon page's JSON-LD are stored too.
- **P1** comes from the Hugging Face snapshot (January 2025). Measured against the live Devpost listing, HF had projects for fewer than 80% of P1 hackathons, so the P1 hackathons missing from HF were scraped as well. HF's `prize` column is per project, not per hackathon, so P1 prize winners submitted to several hackathons were re-attributed from their live project pages.
- **P2** is scraped: every public gallery of every P2 hackathon, then every project page.
- **Deduplication:** one row per project URL. A project submitted to several in-window hackathons is assigned to the one it won in, otherwise to the latest-ending one. `is_winner` means it won a prize in that window.
- **Tags** are lowercased, trimmed and punctuation-collapsed, then mapped through `aliases.yaml`. The alias map was seeded from rapidfuzz clusters and reviewed by hand. Near-variants of different technologies are kept apart (`react-native` is not `react`, `java` is not `javascript`).
- **Share** = % of a window's projects with at least one tag that use the technology. Raw volumes differ between windows, so ranks use share.
- **Bias control:** the `no_ai_sponsor` cut drops hackathons whose name, theme tags, keywords, sponsors, host or organiser mention AI, LLMs, agents or a model vendor (`AI_PATTERN` in `hackrace/clean.py`).
- **Crawl order:** project pages are fetched in a seeded random order, so a partial crawl is a uniform random sample. `findings.md` reports how much of P2 had been fetched and gives 95% confidence intervals for headline shares.

## Data sources

- Devpost: the public hackathon listing (`devpost.com/api/hackathons`, the JSON behind devpost.com/hackathons), hackathon pages, project galleries and project pages.
- Hugging Face: [alvanlii/devpost-hackathon-projects](https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects), last updated January 2025, no licence declared on the dataset card.
- Logos: [Simple Icons](https://simpleicons.org) (CC0), cached in `assets/logos/`. Brands without a Simple Icons logo get initials.
- Fonts: DM Serif Display and DM Sans (SIL Open Font License), bundled in `assets/fonts/`.

## Devpost's Terms of Service

Devpost's robots.txt allows generic crawlers. Its [Terms of Service](https://info.devpost.com/terms) (Section 4, last updated 5 December 2025) prohibit using automated means to access, scrape, crawl or spider the site or its user content. Devpost offers no public API or data export. The repository owner reviewed this and chose to proceed with the P2 scrape. The scraper sends a descriptive User-Agent, honours robots.txt, never exceeds one request per second (a throttle shared across processes), caches every response so nothing is fetched twice, and collects only public pages. Raw HTML is not committed to this repository.

## Limitations

- Built-with tags are self-reported and optional.
- Devpost only. Hackathons run elsewhere are not covered.
- The mix of hackathons shifts over time: more online, sponsor-run and AI-themed events in P2. The bias-control cut covers the AI part of that shift only.
- P1 rests on a third-party snapshot from January 2025.
- P2 winners are undercounted for hackathons that had not announced winners when crawled.
- Gallery headers count some submissions that are not publicly shown. Those cannot be collected.
