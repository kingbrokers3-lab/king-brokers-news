#!/usr/bin/env python3
"""Fetch currency, gold and oil RSS feeds for the static King Brokers news site."""
import json, os, re, html, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from urllib.parse import urlparse

FEEDS = {
    "currencies": [
        "https://www.fxstreet.com/rss/news",
        "https://www.dailyfx.com/feeds/market-news",
    ],
    "gold": [
        "https://www.kitco.com/rss/gold.xml",
    ],
    "oil": [
        "https://oilprice.com/rss/main",
    ],
}

def local(tag):
    return tag.rsplit("}", 1)[-1].lower()

def child_text(node, names):
    for el in node.iter():
        if local(el.tag) in names and el.text and el.text.strip():
            return el.text.strip()
    return ""

def clean_summary(value):
    value=re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()[:420]

def item_link(node):
    for el in node.iter():
        if local(el.tag) == "link":
            href = el.attrib.get("href")
            if href: return href
            if el.text and el.text.strip(): return el.text.strip()
    return ""

def item_date(node):
    raw = child_text(node, {"pubdate", "published", "updated", "date", "dc:date"})
    if not raw: return None
    try:
        dt = parsedate_to_datetime(raw)
    except Exception:
        try: dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except Exception: return None
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def fetch(url, kind):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0 (compatible; KingBrokersNews/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            root = ET.fromstring(response.read())
        out=[]
        for node in root.iter():
            if local(node.tag) not in {"item", "entry"}: continue
            title=child_text(node, {"title"})
            date=item_date(node)
            description=clean_summary(child_text(node, {"description", "summary"}))
            if not title or not date: continue
            image=""
            for el in node.iter():
                if local(el.tag) in {"content", "thumbnail", "enclosure"} and el.attrib.get("url"):
                    image=el.attrib["url"]; break
            out.append({
                "title":title, "description":description, "url":item_link(node), "image":image,
                "date":date, "tag":kind, "source":urlparse(url).netloc.replace("www.","")
            })
        print(f"{kind}: {len(out)} items from {url}")
        return out
    except Exception as exc:
        print(f"Feed failed ({url}): {exc}")
        return []

def main():
    all_items=[]
    for kind, defaults in FEEDS.items():
        override=os.getenv(kind.upper()+"_FEEDS","").strip()
        urls=[u.strip() for u in override.split(",") if u.strip()] if override else defaults
        for url in urls: all_items.extend(fetch(url,kind))

    cutoff=datetime.now(timezone.utc)-timedelta(days=30)
    unique={}
    for n in all_items:
        dt=datetime.fromisoformat(n["date"].replace("Z","+00:00"))
        if dt >= cutoff:
            unique[n["url"] or (n["tag"]+n["title"])]=n

    result=sorted(unique.values(),key=lambda x:x["date"],reverse=True)
    with open("news.json","w",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    print(f"Wrote {len(result)} news items")

if __name__=="__main__": main()
