"""HTML/JSON parsers for Devpost pages. Pure functions of the cached response body."""
from __future__ import annotations

import datetime as dt
import json
import math
import re
from urllib.parse import urlsplit

from selectolax.lexbor import LexborHTMLParser as HTMLParser

MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def parse_period_end(s: str | None) -> dt.date | None:
    """End date from Devpost's submission_period_dates, e.g. 'Oct 01 - Dec 04, 2024',
    'Dec 15, 2023 - Jan 10, 2024', 'Mar 03 - 05, 2022' or 'Mar 03, 2022'."""
    if not s:
        return None
    s = s.strip()
    m = re.search(r"-\s*([A-Z][a-z]{2})?\s*(\d{1,2}),\s*(\d{4})$", s)
    if m:
        mon = m.group(1) or re.match(r"([A-Z][a-z]{2})", s).group(1)
        return dt.date(int(m.group(3)), MONTHS[mon], int(m.group(2)))
    m = re.fullmatch(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})", s)
    if m:
        return dt.date(int(m.group(3)), MONTHS[m.group(1)], int(m.group(2)))
    return None


def host_slug(url: str) -> str:
    """'https://kiroween.devpost.com/' -> 'kiroween'."""
    host = urlsplit(url if "//" in url else f"https://{url}").netloc.lower()
    return host.split(".devpost.com")[0] if host.endswith(".devpost.com") else host


def _text(node) -> str:
    return re.sub(r"\s+", " ", node.text(deep=True)).strip() if node else ""


# --------------------------------------------------------------------------- listing
def parse_listing_item(h: dict) -> dict:
    loc = (h.get("displayed_location") or {}).get("location")
    return {
        "hackathon_id": int(h["id"]),
        "slug": host_slug(h["url"]),
        "name": h.get("title"),
        "url": h["url"],
        "submission_period_dates": h.get("submission_period_dates"),
        "end_date": parse_period_end(h.get("submission_period_dates")),
        "location": loc,
        "is_online": (loc or "").strip().lower() == "online",
        "organization_name": h.get("organization_name"),
        "themes": [t["name"] for t in h.get("themes") or []],
        "winners_announced": h.get("winners_announced"),
        "registrations_count": h.get("registrations_count"),
        "invite_only": h.get("invite_only"),
    }


# --------------------------------------------------------------------------- hackathon page
def parse_hackathon_page(html: str) -> dict:
    tree = HTMLParser(html)
    out: dict = {"sponsors": [], "hosts": [], "start_ts": None, "end_ts": None,
                 "attendance_mode": None, "keywords": []}
    seen = set()
    for img in tree.css("img.sponsor_logo_img"):
        alt = (img.attributes.get("alt") or "").strip()
        if alt and alt.lower() not in seen:
            seen.add(alt.lower())
            out["sponsors"].append(alt)
    out["hosts"] = sorted({_text(n) for n in tree.css(".host-label") if _text(n)})
    for s in tree.css('script[type="application/ld+json"]'):
        try:
            d = json.loads(s.text())
        except (json.JSONDecodeError, TypeError):
            continue
        for x in d if isinstance(d, list) else [d]:
            if not isinstance(x, dict):
                continue
            types = x.get("@type")
            types = types if isinstance(types, list) else [types]
            if "Hackathon" in types or "Event" in types:
                out["start_ts"] = x.get("startDate")
                out["end_ts"] = x.get("endDate")
                mode = x.get("eventAttendanceMode") or ""
                out["attendance_mode"] = mode.rsplit("/", 1)[-1] or None
                kw = x.get("keywords") or []
                out["keywords"] = kw if isinstance(kw, list) else [kw]
    return out


# --------------------------------------------------------------------------- gallery
def parse_gallery(html: str) -> dict:
    tree = HTMLParser(html)
    urls = []
    for a in tree.css(".gallery-item a.link-to-software"):
        href = (a.attributes.get("href") or "").split("?")[0]
        if href and href not in urls:
            urls.append(href)
    total = None
    m = re.search(r"of\s*<b>([\d,]+)</b>", html)
    if m:
        total = int(m.group(1).replace(",", ""))
    return {"project_urls": urls, "total": total,
            "n_pages": math.ceil(total / 24) if total else (1 if urls else 0)}


# --------------------------------------------------------------------------- project page
def parse_project(html: str) -> dict:
    tree = HTMLParser(html)
    title = _text(tree.css_first("#app-title")) or None
    tags = [_text(t) for t in tree.css("#built-with .cp-tag")]
    tags = [t for t in tags if t]
    submissions = []
    for li in tree.css("#submissions ul.software-list-with-thumbnail > li"):
        a = li.css_first(".software-list-content p a")
        if not a:
            continue
        prizes = []
        for p in li.css(".software-list-content ul li"):
            if p.css_first(".winner"):
                prizes.append(_text(p).removeprefix("Winner").strip())
        submissions.append({"hackathon_url": a.attributes.get("href"),
                            "hackathon_slug": host_slug(a.attributes.get("href") or ""),
                            "hackathon_name": _text(a), "prizes": prizes})
    team = tree.css("#app-team li.software-team-member")
    return {"title": title, "tags": tags, "submissions": submissions, "team_size": len(team),
            "writeup": parse_writeup(tree)}


def _clean_ws(s: str) -> str:
    return re.sub(r"[ \t\r\f\v ]+", " ", s).strip()


def parse_writeup(tree) -> str:
    """The project write-up in the same shape as the HF dataset's `full_desc`: gallery captions,
    then the write-up blocks (headings, paragraphs, list items), separated by blank lines."""
    root = tree.css_first("#app-details-left")
    if root is None:
        return ""
    blocks = [_clean_ws(_text(i)) for i in root.css("#gallery li p i")]
    body = next((d for d in root.iter() if d.tag == "div" and not d.attributes.get("id")
                 and "app-links" not in (d.attributes.get("class") or "")), None)
    if body is not None:
        for el in body.iter():
            if el.tag in ("ul", "ol"):
                blocks += [_clean_ws(li.text(deep=True, separator=" ")) for li in el.css("li")]
            else:
                blocks.append(_clean_ws(el.text(deep=True, separator=" ")))
    return "\n\n".join(b for b in blocks if b)
