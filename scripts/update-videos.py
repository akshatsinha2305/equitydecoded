"""Fetch the latest uploads from the EquityDecoded YouTube channel into videos.json.

The channel is found from SEED_VIDEO the first time; after that the saved channel_id is reused.
"""
import json, re, urllib.request, xml.etree.ElementTree as ET, pathlib

SEED_VIDEO = "kLm02OTCL7g"
OUT = pathlib.Path("videos.json")
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")

data = json.loads(OUT.read_text()) if OUT.exists() else {}
cid = data.get("channel_id")
if not cid:
    html = get(f"https://www.youtube.com/watch?v={SEED_VIDEO}")
    m = re.search(r'"channelId":"(UC[\w-]{22})"', html) or re.search(r'"externalId":"(UC[\w-]{22})"', html)
    if not m:
        raise SystemExit("Could not find channel id")
    cid = m.group(1)

ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "media": "http://search.yahoo.com/mrss/"}
root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
videos = []
for e in root.findall("a:entry", ns):
    link = e.find("a:link", ns).get("href", "")
    videos.append({
        "id": e.find("yt:videoId", ns).text,
        "title": e.find("a:title", ns).text,
        "published": e.find("a:published", ns).text[:10],
        "short": "/shorts/" in link,
    })
author = root.find("a:author", ns)
new = {
    "channel_id": cid,
    "channel_title": root.find("a:title", ns).text,
    "channel_url": author.find("a:uri", ns).text if author is not None else f"https://www.youtube.com/channel/{cid}",
    "videos": videos,
}
if new != {k: data.get(k) for k in new}:
    OUT.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n")
    print(f"Saved {len(videos)} videos")
else:
    print("No change")
