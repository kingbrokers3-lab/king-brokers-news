#!/usr/bin/env python3
"""Fetch configured RSS/Atom feeds and publish a static news.json for GitHub Pages."""
import json, os, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime

FED_DEFAULT = [
    "https://www.federalreserve.gov/feeds/press_all.xml",
    "https://www.federalreserve.gov/feeds/speeches.xml",
]
GOLD_DEFAULT = ["https://www.kitco.com/rss/gold.xml"]

def local(tag):
    return tag.rsplit("}", 1)[-1].lower()

def child_text(node, names):
    for el in node.iter():
        if local(el.tag) in names and el.text and el.text.strip():
            return el.text.strip()
    return ""

def item_link(node):
    for el in node.iter():
        if local(el.tag) == "link":
            href = el.attrib.get("href")
            if href: return href
            if el.text and el.text.strip(): return el.text.strip()
    return ""

def item_date(node):
    raw = child_text(node, {"pubdate", "published", "updated", "date"})
    if not raw: return None
    try:
        dt = parsedate_to_datetime(raw)
    except Exception:
        try: dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except Exception: return None
    if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")

def fetch(url, kind):
    req = urllib.request.Request(url, headers={"User-Agent":"KingBrokersNews/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            root = ET.fromstring(response.read())
        out=[]
        for node in root.iter():
            if local(node.tag) not in {"item", "entry"}: continue
            title=child_text(node, {"title"})
            date=item_date(node)
            if not title or not date: continue
            image=""
            for el in node.iter():
                if local(el.tag) in {"content", "thumbnail", "enclosure"} and el.attrib.get("url"):
                    image=el.attrib["url"]; break
            out.append({"title":title,"url":item_link(node),"image":image,"date":date,"tag":kind})
        print(f"{kind}: {len(out)} items from {url}")
        return out
    except Exception as exc:
        print(f"Feed failed ({url}): {exc}")
        return []

def main():
    fed=os.getenv("FED_FEEDS","").strip()
    gold=os.getenv("GOLD_FEEDS","").strip()
    feeds=[(u.strip(),"fed") for u in (fed.split(",") if fed else FED_DEFAULT) if u.strip()]
    feeds += [(u.strip(),"gold") for u in (gold.split(",") if gold else GOLD_DEFAULT) if u.strip()]
    all_items=[]
    for url,kind in feeds: all_items.extend(fetch(url,kind))
    cutoff=datetime.now(timezone.utc)-timedelta(days=30)
    unique={}
    for n in all_items:
        dt=datetime.fromisoformat(n["date"].replace("Z","+00:00"))
        if dt >= cutoff: unique[n["url"] or (n["tag"]+n["title"])]=n
    result=sorted(unique.values(),key=lambda x:x["date"],reverse=True)
    with open("news.json","w",encoding="utf-8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
    print(f"Wrote {len(result)} news items")

if __name__=="__main__": main()
