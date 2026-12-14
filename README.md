# hackathon-stack-race

Research pipeline comparing the technologies ("Built with" tags) used in Devpost hackathon projects before ChatGPT (Dec 2021 to Nov 2022) and in the latest 12 months (Dec 2025 to Nov 2026).

**Status: blocked at Step 0.** Devpost's Terms of Service forbid automated scraping of the site and its user content, and Devpost offers no public API or data export. See [BLOCKED.md](BLOCKED.md) for what the terms say, what the Hugging Face dataset covers, and the alternatives.

## What runs today

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python -I scripts/hf_coverage.py
```

`scripts/hf_coverage.py` downloads the Hugging Face dataset `alvanlii/devpost-hackathon-projects` (about 380 MB) into `data/raw/hf/`, parses each hackathon's end date from `submission_period_dates`, joins projects to hackathons, and prints coverage for P1, P2 and the latest full 12 months in the snapshot. It makes no requests to devpost.com.

## Data sources

- Hugging Face: [alvanlii/devpost-hackathon-projects](https://huggingface.co/datasets/alvanlii/devpost-hackathon-projects), last updated January 2025, no licence declared.
- Devpost: [robots.txt](https://devpost.com/robots.txt) and [Terms of Service](https://info.devpost.com/terms), read only to check the rules.
