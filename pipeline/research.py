"""Fetch public RSS headlines as topic inspiration (titles only, no scraping)."""
import re, urllib.request, xml.etree.ElementTree as ET
from urllib.parse import quote_plus


def leads(conf, per_query=8):
    out, seen = [], set()
    for q in conf.get("rss_queries", []):
        try:
            url = ("https://news.google.com/rss/search?q=" + quote_plus(q) +
                   "&hl=en-IN&gl=IN&ceid=IN:en")
            req = urllib.request.Request(url, headers={"User-Agent": "NichePilot/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                root = ET.fromstring(r.read(1_500_000))
            for it in root.findall(".//item")[:per_query]:
                t = re.sub(r"\s+-\s+[^-]+$", "", (it.findtext("title") or "").strip())
                if t and t.lower() not in seen:
                    seen.add(t.lower())
                    out.append(t)
        except Exception as e:  # research is optional; never block publishing
            print(f"[research] skipped '{q}': {e}")
    return out[:30]
