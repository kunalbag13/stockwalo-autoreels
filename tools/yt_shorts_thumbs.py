"""Backfill: set each series Short's cover (queue/<date>/cover.jpg) as its YouTube thumbnail.
Finds Shorts on the channel whose title has "Day NN/30"; Day 00 = 2026-12-17. Usage: python tools/yt_shorts_thumbs.py <queue_dir> [days]  (days = only Shorts of the last N series days)
Also checks the live thumbnail: diff = mean pixel difference vs the cover (small = cover is showing)."""
import datetime as dt
import os
import re
import sys
import io
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from yt_post import access_token, set_thumb  # noqa: E402

DAY0 = dt.date(2026, 12, 17)
qdir = sys.argv[1]
DAYS = int(sys.argv[2]) if len(sys.argv) > 2 else 0
TODAY = (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()


def diff(vid, cover):
    try:
        from PIL import Image, ImageChops, ImageStat
        r = requests.get(f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg?t={int(time.time())}", timeout=60)
        th = Image.open(io.BytesIO(r.content)).convert("L")
        w, h = th.size  # 480x360, the 9:16 frame sits pillarboxed in the middle
        cw = int(h * 9 / 16)
        th = th.crop(((w - cw) // 2, 0, (w - cw) // 2 + cw, h)).resize((90, 160))
        cv = Image.open(cover).convert("L").resize((90, 160))
        return round(ImageStat.Stat(ImageChops.difference(th, cv)).mean[0], 1)
    except Exception as e:
        return f"? {e}"

tok, info = access_token()
if not tok:
    sys.exit(f"token: {info}")
H = {"Authorization": f"Bearer {tok}"}
up = requests.get("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", headers=H,
                  timeout=60).json()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
items, page = [], ""
while True:
    js = requests.get("https://www.googleapis.com/youtube/v3/playlistItems", headers=H, timeout=60,
                      params={"part": "snippet", "playlistId": up, "maxResults": 50, "pageToken": page}).json()
    items += js.get("items", [])
    page = js.get("nextPageToken")
    if not page:
        break
for it in items:
    title, vid = it["snippet"]["title"], it["snippet"]["resourceId"]["videoId"]
    m = re.search(r"Day\s*(\d{1,2})\s*/\s*30", title)
    if not m or "#shorts" not in title.lower():
        print("skip", vid, title)
        continue
    day = DAY0 + dt.timedelta(days=int(m.group(1)))
    if DAYS and (TODAY - day).days >= DAYS:
        continue
    cover = os.path.join(qdir, str(day), "cover.jpg")
    if not os.path.exists(cover):
        print("no cover", vid, title, cover)
        continue
    print(vid, title, "->", cover, set_thumb(vid, cover, tok))
    th = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=60,
                      params={"part": "snippet", "id": vid}).json()["items"][0]["snippet"]["thumbnails"]
    print("   now:", th.get("maxres", th.get("high", {})).get("url"), "diff vs cover:", diff(vid, cover))
