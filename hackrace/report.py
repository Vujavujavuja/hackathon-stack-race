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


def _f2(x) -> str:
    return "n/a" if x is None else f"{x:.2f}"


def _lift_ci(c) -> str:
    return "n/a" if c is None else f"{c[0]:.2f} to {c[1]:.2f}"


def render_extras(e: dict, w: dict) -> list[str]:
    L = []
    a = L.append
    s = e["stack"]
    m = s["mean_technologies"]
    inc = m["P2"] - m["P1"]
    a("## Stack size: where the extra technologies come from\n")
    a(f"Mean distinct technologies (canonical tags, after alias mapping) per tagged project: {m['P1']:.2f} in P1, "
      f"{m['P2']:.2f} in P2 (+{inc:.2f}). Each technology is counted in one bucket: its `group` in `aliases.yaml` "
      "if it has one (AI coding tool, generic AI concept, dev tooling), otherwise its category. Unmapped tags have "
      "no entry in `aliases.yaml`. Table: `data/stack_buckets.csv`; chart: `charts/stack_waterfall_*`.\n")
    a("| Bucket | P1 mean per project | P2 mean per project | Change | Share of the increase |")
    a("|---|---:|---:|---:|---:|")
    for b in s["buckets"]:
        a(f"| {b['bucket']} | {b['p1_mean']:.2f} | {b['p2_mean']:.2f} | {b['change']:+.2f} | "
          f"{100 * b['change'] / inc if inc else 0:.1f}% |")
    a("")
    t = s["template_stack_pct"]
    ct = s["p2_ai_coding_tool"]
    a(f"- Projects tagging all of {', '.join(s['template_stack'])}: {_pct(t['P1'])} in P1, {_pct(t['P2'])} in P2.")
    a(f"- P2 projects tagging an AI coding tool: {_n(ct['projects'])}; median raw tags {ct['median_tags_raw_with']} "
      f"for them and {ct['median_tags_raw_without']} for other P2 projects.\n")

    x = e["winners"]
    a("## What wins: technologies among winners, within the same hackathons\n")
    a("Population: tagged projects from hackathons with at least one winning project in the data. For each "
      "technology, `lift = winners using it / expected winners`. Expected winners come from a multiplicative "
      "model, hackathon x number of tags (bands " + ", ".join(f"{lo}-{hi}" if hi < 10 ** 5 else f"{lo}+" for lo, hi in x["tag_bands"])
      + "), fitted by iterative proportional fitting in each window: a technology is compared with projects in "
      "the same hackathons that list a similar number of tags. Lift 1 = wins as often as expected. "
      "`hackathon only` uses each hackathon's win rate without the tag-count adjustment. 95% CI: Byar's "
      f"approximation to the exact Poisson interval. Shown: the {len(x['rows'])} technologies used by most P2 projects among those "
      f"with at least {x['min_projects']} projects and {x['min_expected']:.0f} expected wins. `Named prize` = winning "
      "projects whose prize name contains the technology's name or an alias (for example \"Best Use of Gemini\"). "
      "Table: `data/winner_lift.csv`; chart: `charts/winner_lift_*`.\n")
    a("| | P1 | P2 |\n|---|---:|---:|")
    pop = x["population"]
    a(f"| Projects | {_n(pop['P1']['projects'])} | {_n(pop['P2']['projects'])} |")
    a(f"| Winning projects | {_n(pop['P1']['winners'])} | {_n(pop['P2']['winners'])} |")
    a(f"| Hackathons | {_n(pop['P1']['hackathons'])} | {_n(pop['P2']['hackathons'])} |")
    md = x["median_tags_raw"]
    a(f"| Median raw tags, winners / other projects | {md['P1']['winners']} / {md['P1']['others']} | "
      f"{md['P2']['winners']} / {md['P2']['others']} |\n")
    a("| Technology | P2 projects | P2 wins | P2 expected | P2 lift | 95% CI | P2 lift, hackathon only | "
      "P2 wins from a named prize | P1 lift | P1 lift, hackathon only |")
    a("|---|---:|---:|---:|---:|---|---:|---:|---:|---:|")
    for r in x["rows"]:
        a(f"| {r['canonical']} | {_n(r['p2_projects'])} | {_n(r['p2_winners'])} | {r['p2_expected']:.1f} | "
          f"{_f2(r['p2_lift'])} | {_lift_ci(r['p2_ci95'])} | {_f2(r['p2_lift_hackathon_only'])} | "
          f"{_n(r['p2_named_prize_wins'])} | {_f2(r['p1_lift'])} | {_f2(r['p1_lift_hackathon_only'])} |")
    a("")

    tp = e["topics"]
    rl = tp["rules"]
    tc = tp["cuts"]
    names = list(tc["all"]["P1"]["topics"])
    a("## What projects are about: topics in write-ups\n")
    a(f"Keyword rules in `topics.yaml`: a project gets a topic when its title plus the first {rl['lead_words']} words "
      f"of its write-up (template headings removed) contain at least {rl['min_hits']} matches of the topic's patterns. "
      f"Only the opening is used because P2 write-ups are longer: median {tc['all']['P2']['median_words']:.0f} words "
      f"against {tc['all']['P1']['median_words']:.0f} in P1. Write-ups under {rl['min_words']} words are excluded. "
      "A project can have several topics. Table: `data/topics.csv`; chart: `charts/topics_slope_*`.\n")
    a("| Topic | P1 all | P2 all | Change (pp) | P1 winners | P2 winners | P1 AI-mentioning excluded | P2 AI-mentioning excluded |")
    a("|---|---:|---:|---:|---:|---:|---:|---:|")
    for n_ in names:
        v = {(c, p): tc[c][p]["topics"][n_]["pct"] for c in tc for p in ("P1", "P2")}
        label = f"{n_} (project type)" if n_ in tp["types"] else n_
        a(f"| {label} | {_pct(v[('all', 'P1')])} | {_pct(v[('all', 'P2')])} | "
          f"{v[('all', 'P2')] - v[('all', 'P1')]:+.1f} | {_pct(v[('winners', 'P1')])} | {_pct(v[('winners', 'P2')])} | "
          f"{_pct(v[('no_ai_sponsor', 'P1')])} | {_pct(v[('no_ai_sponsor', 'P2')])} |")
    a("")
    a("| Write-ups counted | " + " | ".join(f"{CUT_TITLES[c]} {p}: {_n(tc[c][p]['writeups'])}"
                                        for c in tc for p in ("P1", "P2")) + " |")
    a("|" + "---|" * (1 + 2 * len(tc)) + "\n")

    ch = e["challenges"]
    a("## \"Challenges we ran into\": words that rose and fell\n")
    a(f"Sections under the template heading \"Challenges we ran into\" with at least {ch['min_words']} words: "
      f"{_n(ch['sections']['P1'])} in P1, {_n(ch['sections']['P2'])} in P2. Only the first {ch['min_words']} words "
      "of each are used, so sections are the same length in both windows. Terms are words and two-word terms "
      f"without stopwords (`topics.yaml`) in at least {ch['min_docs']} sections; {_n(ch['terms_scored'])} were scored. "
      "Ranking: weighted log-odds ratio with an informative Dirichlet prior (Monroe, Colaresi and Quinn 2008; "
      f"prior strength {ch['alpha0']:.0f}), on the share of sections containing the term. A word is shown as a "
      "two-word term when that term accounts for at least half its uses. Table: `data/challenge_terms.csv`; "
      "chart: `charts/challenge_terms_*`.\n")
    for kind, title in (("rising", "More frequent in P2"), ("falling", "Less frequent in P2")):
        a(f"### {title}\n")
        a("| Term | P1 share of sections | P2 share of sections | z |\n|---|---:|---:|---:|")
        for r in ch[kind]:
            a(f"| {r['term']} | {r['p1_pct']:.2f}% | {r['p2_pct']:.2f}% | {r['z']:+.1f} |")
        a("")
    return L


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

    L.extend(render_extras(f["extras"], w))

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
    a("- Topics come from keyword rules (`topics.yaml`), not from reading each write-up. They favour precision: "
      "a project whose opening does not name its subject at least twice gets no topic.")
    a("- Winner lift in P2 rests on the winners in the crawled sample; most P2 technologies have wide intervals.")
    a("- Devpost's Terms of Service (Section 4) prohibit automated scraping of the site; the P2 data was scraped at "
      "the repository owner's direction (see README).")
    return "\n".join(L) + "\n"
