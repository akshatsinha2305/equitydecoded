"""Refresh stats.json with the YouTube subscriber count and Instagram follower count.

Each number is kept from the last successful run if a fetch fails, so the site never shows a blank.
To set a number by hand, edit stats.json and put it in "instagram_manual" or "youtube_manual".
"""
import json, re, urllib.request, pathlib, datetime

IG_USER = "equitydecodedd"
OUT = pathlib.Path("stats.json")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def get(url, headers=None):
    h = {"User-Agent": UA, "Accept-Language": "en-US,en"}
    h.update(headers or {})
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30).read().decode("utf-8", "replace")

def parse_count(text):
    m = re.match(r"([\d.,]+)\s*([KMB]?)", text.strip(), re.I)
    if not m: return None
    n = float(m.group(1).replace(",", ""))
    return int(round(n * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m.group(2).upper()]))

stats = json.loads(OUT.read_text()) if OUT.exists() else {}
videos = json.loads(pathlib.Path("videos.json").read_text())
cid = videos.get("channel_id")

try:
    html = get(f"https://www.youtube.com/channel/{cid}/about?hl=en&gl=IN")
    m = re.search(r'([\d.,]+[KMB]?) subscribers', html)
    if m:
        stats["youtube_subscribers"] = parse_count(m.group(1))
        print("YouTube subscribers:", stats["youtube_subscribers"])
except Exception as e:
    print("YouTube fetch failed:", e)

try:
    raw = get(f"https://i.instagram.com/api/v1/users/web_profile_info/?username={IG_USER}",
              {"x-ig-app-id": "936619743392459", "Accept": "application/json"})
    n = json.loads(raw)["data"]["user"]["edge_followed_by"]["count"]
    stats["instagram_followers"] = int(n)
    print("Instagram followers:", n)
except Exception as e:
    print("Instagram fetch failed (keeping last value):", e)

for k in ("youtube", "instagram"):
    if stats.get(f"{k}_manual"):
        stats[f"{k}_{'subscribers' if k == 'youtube' else 'followers'}"] = int(stats[f"{k}_manual"])

stats["youtube_videos"] = len(videos.get("videos", []))
stats["updated"] = datetime.date.today().isoformat()
OUT.write_text(json.dumps(stats, indent=1) + "\n")
