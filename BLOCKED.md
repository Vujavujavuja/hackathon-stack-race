# BLOCKED: Devpost's Terms of Service forbid scraping

Status: stopped after Step 0, as the project brief requires when scraping public project pages is clearly forbidden. No devpost.com project, gallery or listing page has been fetched by this repo. The only Devpost requests made were `robots.txt` and the Terms of Service page.

## What the rules say (checked 14 Dec 2026)

### robots.txt (https://devpost.com/robots.txt)

`User-agent: *` has an empty `Disallow:`, so generic crawlers are allowed everywhere. Five named bots are disallowed from the whole site: BLEXBot, Omgilibot, Omgili, ImagesiftBot and Bytespider. On its own, robots.txt would allow a polite crawler.

### Terms of Service (https://info.devpost.com/terms, "Last Updated: December 5, 2025")

Section 4, "Code of Conduct and Responsibility for User Content", lists what all users agree not to do. One item bans using "manual or automated software, devices, scripts robots, or other means" to access, scrape, crawl or spider the Site, User Content (including User Profiles and Team Pages), or any related data. A nearby item bans placing "an undue burden" on the Services.

That clause covers the exact pages this project needed: hackathon listings, project galleries and project pages, including "Built with" tags and prize badges. A permissive robots.txt does not override an explicit ToS prohibition.

### Official API or data export

- The Terms of Service say nothing about an API, API keys or data export.
- Devpost does not document a public API. `https://devpost.com/api` returns HTTP 403.
- The Help Center has a "Metrics and Reports" section for hackathon managers. It is for organisers exporting their own hackathon's data, not a public dataset.

## What this means for the brief

| Brief item | Status |
|---|---|
| P2 dataset (Dec 2025 to Nov 2026) | **Not obtainable without scraping.** No source other than devpost.com has P2 project-level tags. |
| P1 dataset (Dec 2021 to Nov 2022) | Obtainable from the Hugging Face dataset (see below). No gap-fill scraping needed. |
| Spot-check of 30 live project pages (Step 6) | Not possible: it requires fetching Devpost pages. |
| Comparing P1 coverage with the Devpost hackathon listing | Not done live: it requires fetching the listing. The HF `hackathons.json` is itself a snapshot of that listing, so coverage was measured against it instead. |

## Step 0 findings: Hugging Face dataset `alvanlii/devpost-hackathon-projects`

Reproduce with `python -I scripts/hf_coverage.py`. It downloads the HF files into `data/raw/hf/`, which is gitignored, and touches nothing on devpost.com.

- Files: `combined_hackathons.parquet` (372 MB) and `hackathons.json` (9.1 MB). Last modified 13 Jan 2025. The dataset card declares **no licence**.
- Parquet schema matches the brief: `hackathon_id`, `project_link`, `full_desc`, `title`, `brief_desc`, `team_members`, `prize`, `tags`, plus a pandas index column. `tags`, `prize` and `team_members` are stringified Python lists, for example `"['c#', 'unity']"`.
- Size: 261,940 rows, 251,065 unique project links, 7,136 hackathons.
- `hackathons.json` has 9,207 hackathons with the same fields as Devpost's listing: title, URL, organisation, themes, location, prize amount and `submission_period_dates`. It has **no end-date column**, but `submission_period_dates` (for example `"Oct 01 - Dec 04, 2024"`) parses to an end date for all 9,207 hackathons. Every parquet project joins to a hackathon. The latest end date is 3 Jan 2025.

| Window | Hackathons listed | With projects in parquet | Projects | With tags | With a prize |
|---|---:|---:|---:|---:|---:|
| P1: Dec 2021 to Nov 2022 | 1,015 | 887 (87.4%) | 31,810 | 31,803 | 7,248 |
| Dec 2023 to Nov 2024 (latest full 12 months in HF) | 1,174 | 945 (80.5%) | 37,749 | 37,703 | 6,797 |
| P2: Dec 2025 to Nov 2026 | 0 | 0 | 0 | 0 | 0 |

P1 coverage is above the brief's 80% threshold, measured against the listing snapshot in `hackathons.json`. Listed hackathons with no projects most likely had no public gallery.

Provenance caveat: the HF dataset was itself collected from Devpost project pages, and its card gives no licence or collection method. Using it does not involve this repo accessing Devpost, but its terms of reuse are unstated.

## Alternatives

1. **HF-only comparison, no new scraping.** Compare P1 (Dec 2021 to Nov 2022) with Dec 2023 to Nov 2024, the latest full 12 months in the snapshot, about 1 to 2 years after ChatGPT. All of Steps 3 to 6 work on this, except the live spot-check. It does not answer the question for 2026.
2. **Devpost AI Trends Report 2026** (https://info.devpost.com/guides/ai-trends-report) as the source for the current period. It gives aggregate figures, for example that 1 in 4 community hackathon submissions and 1 in 10 enterprise ones are now agents, and that enterprise AI hackathons grew 83% year over year. It has no per-technology tag shares, so it cannot fill the P2 side of a ranked treemap.
3. **Ask Devpost for data or written permission.** Devpost clearly holds the data, since it publishes trend reports. A data request or partnership would make the P2 scrape, or an export, legitimate. This is the only route to the brief as written.
4. **A different population for P2**, for example public GitHub repositories tagged `hackathon`, using the GitHub API's language and topic data. That is a different measurement, not Devpost "Built with" tags, so it is not comparable like for like with P1.
