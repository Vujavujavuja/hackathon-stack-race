"""Render findings.md from the figures dict. Pure function: verify re-renders it from
independently recomputed figures and requires an identical file."""
from __future__ import annotations

CUT_TITLES = {
    "all": "All projects",
    "winners": "Winners only",
    "no_ai_sponsor": "AI-mentioning hackathons excluded",
}


def _pct(x) -> str:
    return "n/a" if x is None else f"{x:.1f}%"


def _n(x) -> str:
    return "n/a" if x is None else f"{x:,}"


def _ci(c) -> str:
    return f"{c[0]:.1f} to {c[1]:.1f}"


def _rank(r) -> str:
    return "-" if r is None else str(r)


def _items(rows, kind: str) -> str:
    if not rows:
        return "_none_\n"
    out = ["| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |", "|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        ch = "NEW" if kind == "new" else "DROPPED" if kind == "dropped" else ("-" if r['rank_change'] is None else f"{r['rank_change']:+d}")
        out.append(f"| {r['name']} | {_rank(r['p1_rank'])} | {_rank(r['p2_rank'])} | {ch} | "
                   f"{r['p1_share']:.2f}% | {r['p2_share']:.2f}% |")
    return "\n".join(out) + "\n"


def render(f: dict) -> str:
    w = f["windows"]
    d = f["data"]
    c = f["cuts"]
    b = f["bias"]
    cov = d["p1_coverage"]
    sc = d["scrape_stats"]
    L = []
    a = L.append
    a("# Findings: hackathon tech stacks before and after ChatGPT\n")
    a("All numbers below are generated from `data/hackrace.duckdb` by `python -m hackrace analyze` "
      "and re-checked by `python -m hackrace verify`. Nothing in this file is typed by hand.\n")
    a(f"- **P1 (pre-ChatGPT):** hackathons whose submission period ended {w['P1'][0]} to {w['P1'][1]}.")
    a(f"- **P2 (latest):** hackathons whose submission period ended {w['P2'][0]} to {w['P2'][1]}.")
    a("- **Share** = % of a window's projects with at least one Built-with tag that use the technology. "
      "Ranks are by share within a window. `Change = P1 rank - P2 rank` (positive = gained places).")
    a(f"- **Universe** per cut = union of the top 120 technologies by share in P1 and in P2. "
      "NEW = outside the P1 top 120; DROPPED = outside the P2 top 120.\n")

    a("## Data\n")
    a("| | P1 | P2 |\n|---|---:|---:|")
    a(f"| Hackathons in the live Devpost listing ending in the window | {_n(d['hackathons_listed'].get('P1'))} | {_n(d['hackathons_listed'].get('P2'))} |")
    a(f"| Hackathons with at least one project in the dataset | {_n(c['all']['P1']['hackathons'])} | {_n(c['all']['P2']['hackathons'])} |")
    a(f"| Projects (deduplicated on URL) | {_n(c['all']['P1']['projects'])} | {_n(c['all']['P2']['projects'])} |")
    a(f"| Projects with at least one tag (share denominator) | {_n(c['all']['P1']['tagged_projects'])} | {_n(c['all']['P2']['tagged_projects'])} |")
    a(f"| Winning projects with at least one tag | {_n(c['winners']['P1']['tagged_projects'])} | {_n(c['winners']['P2']['tagged_projects'])} |")
    a(f"| Median raw tags per tagged project | {c['all']['P1']['median_tags_raw']} | {c['all']['P2']['median_tags_raw']} |")
    a(f"| Median distinct canonical technologies per tagged project | {c['all']['P1']['median_tags_canonical']} | {c['all']['P2']['median_tags_canonical']} |\n")
    src = d["projects_by_source"]
    a("Sources: " + ", ".join(f"{k.replace('_', ' from ')} {_n(v)}" for k, v in src.items()) + ".\n")
    a(f"P1 coverage of the Hugging Face snapshot against the live Devpost listing: {_n(cov.get('in_hf_listing'))} of "
      f"{_n(cov.get('live_p1_hackathons'))} P1 hackathons are in the HF listing "
      f"({100 * cov.get('coverage_listing', 0):.1f}%), {_n(cov.get('in_hf_with_projects'))} with projects "
      f"({100 * cov.get('coverage_with_projects', 0):.1f}%). The second figure is under the 80% threshold, so the "
      f"P1 hackathons missing from HF were scraped.\n")
    a(f"Gallery pages of scraped hackathons list {_n(sc.get('gallery_listed_urls', 0))} project URLs; their headers "
      f"state {_n(sc.get('gallery_stated_total', 0))} submissions. The difference is submissions counted by Devpost "
      f"but not shown in the public gallery (no page shows a duplicate; some pages show fewer than 24 entries).\n")
    fetched = sc.get("parsed", 0)
    total = sc.get("gallery_urls", 0)
    a(f"Project pages parsed from scraped galleries: {_n(fetched)} of {_n(total)} gallery project URLs "
      f"({100 * fetched / total if total else 0:.1f}%); not yet fetched: {_n(sc.get('not_fetched_yet', 0))}; "
      f"gone (404/410): {_n(sc.get('http_404', 0) + sc.get('http_410', 0))}. Project pages are crawled in a "
      f"seeded random order, so a partial crawl is a uniform random sample of gallery projects; 95% "
      f"confidence intervals are given for headline shares.\n")

    a("## Headline stats\n")
    a("| Cut | Window | Tagged projects | Hackathons | Any LLM/model API | 95% CI | Agent framework | Vector DB | AI coding tool | Generic AI tag | Any of these |")
    a("|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|")
    for cut in ("all", "winners", "no_ai_sponsor"):
        for per in ("P1", "P2"):
            s = c[cut][per]
            a(f"| {CUT_TITLES[cut]} | {per} | {_n(s['tagged_projects'])} | {_n(s['hackathons'])} | "
              f"{_pct(s['llm_api_pct'])} | {_ci(s['llm_api_ci95'])} | {_pct(s['agent_framework_pct'])} | "
              f"{_pct(s['vector_db_pct'])} | {_pct(s['ai_coding_tool_pct'])} | {_pct(s['generic_ai_tag_pct'])} | "
              f"{_pct(s['any_ai_pct'])} |")
    a("")
    a("LLM/model API = any technology in the `LLM/model API` category of `aliases.yaml` (OpenAI, Gemini, Claude, "
      "Llama, Groq, Hugging Face, ElevenLabs, Whisper and others). AI coding tool = Cursor, Claude Code, "
      "GitHub Copilot, Windsurf, Lovable, Bolt.new, v0, Kiro and similar. Generic AI tag = tags such as `ai`, `llm`, "
      "`genai`, `machine-learning`, `rag`.\n")

    for cut in ("all", "winners", "no_ai_sponsor"):
        x = c[cut]
        a(f"## {CUT_TITLES[cut]}\n")
        a(f"Universe: {x['universe']} technologies; {x['n_new']} NEW, {x['n_dropped']} DROPPED. "
          f"Full table: `data/rankings_{cut}.csv`.\n")
        a("### P2 top 10\n")
        a(_items(x["p2_top10"], "rank"))
        a("### Top 10 risers (in both top-120 lists)\n")
        a(_items(x["risers"], "rank"))
        a("### Top 10 fallers (in both top-120 lists)\n")
        a(_items(x["fallers"], "rank"))
        a("### NEW entries (in the P2 top 120, not in the P1 top 120)\n")
        a(_items(x["new"], "new"))
        a("### DROPPED (in the P1 top 120, not in the P2 top 120)\n")
        a(_items(x["dropped"], "dropped"))

    a("## Bias control\n")
    a("The third cut drops every hackathon whose name, theme tags, JSON-LD keywords, sponsor names, host or "
      "organiser match an AI pattern (AI, ML, LLM, GenAI, agents, OpenAI, Gemini, Google AI, Anthropic/Claude, "
      "Azure OpenAI, Microsoft AI, Llama/Meta AI, Mistral, NVIDIA, Hugging Face and other model vendors; "
      "see `AI_PATTERN` in `hackrace/clean.py`). Devpost's `Machine Learning/AI` theme counts as a mention.\n")
    a("| | P1 | P2 |\n|---|---:|---:|")
    a(f"| Hackathons with projects that mention AI | {_n(b['ai_mentioned_hackathons'].get('P1'))} of {_n(b['hackathons_with_projects'].get('P1'))} ({_pct(b['ai_mentioned_hackathons_pct'].get('P1'))}) | "
      f"{_n(b['ai_mentioned_hackathons'].get('P2'))} of {_n(b['hackathons_with_projects'].get('P2'))} ({_pct(b['ai_mentioned_hackathons_pct'].get('P2'))}) |")
    a(f"| Tagged projects from those hackathons | {_pct(b['tagged_projects_in_ai_hackathons_pct'].get('P1'))} | {_pct(b['tagged_projects_in_ai_hackathons_pct'].get('P2'))} |")
    a(f"| Any LLM/model API, all projects | {_pct(b['llm_api_pct_P1_all'])} | {_pct(b['llm_api_pct_P2_all'])} |")
    a(f"| Any LLM/model API, AI-mentioning hackathons excluded | {_pct(b['llm_api_pct_P1_no_ai'])} | {_pct(b['llm_api_pct_P2_no_ai'])} |\n")
    a(f"- Spearman correlation of P2 ranks, all projects vs AI-mentioning hackathons excluded, over the "
      f"{b['common_tags']} technologies in both universes: {b['spearman_p2_rank_all_vs_no_ai']:.3f}.")
    a(f"- Technologies whose status (up / down / same / NEW / DROPPED) differs between the two cuts: {b['status_changed']}.")
    a(f"- Risers in both top-10 riser lists: {', '.join(b['risers_in_both_top10']) or 'none'}.\n")

    a("## Context (external, not derived from this dataset)\n")
    a("Devpost's AI Trends Report 2026 (https://info.devpost.com/guides/ai-trends-report) reports that 1 in 4 "
      "community hackathon submissions and 1 in 10 enterprise submissions are now agents, and that enterprise "
      "AI hackathons grew 83% year over year.\n")

    a("## Limitations\n")
    a("- Built-with tags are self-reported by participants; absence of a tag does not mean absence of the technology.")
    a("- Devpost only: hackathons run on other platforms (MLH-only events, Luma, company sites) are not included.")
    a("- The hackathon mix shifts over time (more sponsor-run, online and AI-themed events in P2); the bias-control "
      "cut addresses only the AI-sponsor part of that shift.")
    a("- P1 comes mainly from the Hugging Face snapshot `alvanlii/devpost-hackathon-projects` (last updated January "
      "2025, no licence declared). Its `prize` field is per project, not per hackathon; "
      f"{_n(sum(d['hf_prize_attribution'].values()) - d['hf_prize_attribution'].get('hf', 0))} P1 projects "
      "submitted to several hackathons had prizes re-attributed from their live project pages "
      f"({_n(d['hf_prize_attribution'].get('page', 0))} succeeded, "
      f"{_n(d['hf_prize_attribution'].get('hf_unattributed', 0))} kept the HF value).")
    a(f"- P2 winners are undercounted where winners were not yet announced: {_pct(d['p2_winners_announced_pct'])} "
      "of P2 hackathons with projects had announced winners when the listing was fetched.")
    a(f"- P2 project coverage: {100 * fetched / total if total else 0:.1f}% of gallery project URLs were parsed (see Data).")
    a(f"- {_pct(d['unmapped_tag_rows_pct'])} of tag rows have no entry in `aliases.yaml` and are grouped only by "
      "punctuation-insensitive spelling; the top 300 are listed in `unmapped_tags.csv`.")
    a(f"- Projects whose URL appears in both windows are counted once, in P2 ({_n(d['cross_window_duplicates'])} such URLs).")
    a("- Devpost's Terms of Service (Section 4) prohibit automated scraping of the site; the P2 data was scraped at "
      "the repository owner's direction (see README).")
    return "\n".join(L) + "\n"
