import feedparser
from core.models import Item
from typing import List

ALERT_FEEDS = [
    "https://www.gdacs.org/xml/rss.xml",  # Maailman katastrofihälytykset
    "https://feeds.meteoalarm.org/alerts/rss/europe.xml"  # Sää- ja kriisihälytykset EU
]

def fetch_alerts() -> List[Item]:
    items: List[Item] = []
    for feed in ALERT_FEEDS:
        parsed = feedparser.parse(feed)
        for e in parsed.entries[:20]:
            items.append(Item(
                source=feed,
                title=e.get("title",""),
                url=e.get("link"),
                summary=e.get("summary"),
                raw_text=" ".join([e.get("title",""), e.get("summary","")]),
                kind="alert"
            ))
    return items
