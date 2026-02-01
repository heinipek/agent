# agents/news_agent.py
# Hakee uutisia RSS-lähteistä, siivoaa HTML:n, tukee geo- ja companies-suodatusta.

from __future__ import annotations

import feedparser
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Optional
from core.models import Item

# Voit lisätä/poistaa lähteitä vapaasti
RSS_FEEDS = [
    "https://www.fiercewireless.com/rss.xml",          # Telecom
    "https://www.supplychaindive.com/rss",             # Supply chain
    "https://feeds.bbci.co.uk/news/world/rss.xml",     # Yleiset maailmanuutiset
    "https://www.lightreading.com/rss_simple.asp",
    "https://www.reuters.com/world/rss",
    "https://www.reuters.com/markets/asia/rss",          
]

def clean_html(text: Optional[str]) -> str:
    """Poistaa HTML-tagit ja tiivistää välilyönnit."""
    if not text:
        return ""
    clean = BeautifulSoup(text, "html.parser").get_text(" ", strip=True)
    return " ".join(clean.split())

def excerpt(text: str, maxlen: int = 280) -> str:
    """Lyhyt esikatselu Streamlit-korttiin."""
    return (text[: maxlen - 1] + "…") if len(text) > maxlen else text

def _to_dt(entry) -> Optional[datetime]:
    """Yrittää lukea julkaisuajan feedparser-entryltä."""
    try:
        if getattr(entry, "published_parsed", None):
            return datetime(*entry.published_parsed[:6])
        if getattr(entry, "updated_parsed", None):
            return datetime(*entry.updated_parsed[:6])
    except Exception:
        pass
    return None

def fetch_news(query_keywords: List[str], geo: str = None, companies: List[str] = None, min_results: int = 10) -> List[Item]:
    # 1) Build keyword set (lowercased)
    all_kw = [k.strip().lower() for k in (query_keywords or []) if k.strip()]
    if companies:
        all_kw += [c.strip().lower() for c in companies if c.strip()]
    if geo:
        all_kw.append(geo.strip().lower())
    kw_set = set(all_kw)

    results_all: List[Item] = []   # everything we can parse
    results_hit: List[Item] = []   # keyword matches

    for feed in RSS_FEEDS:
        try:
            parsed = feedparser.parse(feed)
        except Exception:
            continue
        for e in parsed.entries[:100]:  # pull plenty per feed
            title = clean_html(getattr(e, "title", "")) or "(no title)"
            summary = clean_html(getattr(e, "summary", "")) or clean_html(getattr(e, "description", ""))
            match_text = f"{title} {summary}".lower()

            item = Item(
                source=feed,
                title=title,
                url=getattr(e, "link", None),
                published=_to_dt(e),
                summary=excerpt(summary) if summary else None,
                raw_text=match_text,
                kind="news",
            )
            results_all.append(item)
            if not kw_set or any(k in match_text for k in kw_set):
                results_hit.append(item)

    # 2) Dedup by title (first hits, then fill-ins)
    def dedup(items: List[Item]) -> List[Item]:
        seen = set(); out = []
        for r in items:
            key = (r.title or "").strip().lower()
            if key and key not in seen:
                seen.add(key); out.append(r)
        return out

    results_hit = dedup(results_hit)
    results_all = dedup(results_all)

    # 3) Top up to min_results with newest non-matching items
    #    (so you always see ~10 even if keywords are too strict)
    if len(results_hit) < min_results:
        # take non-hit items
        non_hits = [r for r in results_all if r.title.lower() not in {h.title.lower() for h in results_hit}]
        # sort by recency
        non_hits.sort(key=lambda x: x.published or datetime.min, reverse=True)
        results_hit.extend(non_hits[: max(0, min_results - len(results_hit))])

    # 4) Sort final list by published desc
    results_hit.sort(key=lambda x: x.published or datetime.min, reverse=True)
    return results_hit
