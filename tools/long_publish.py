"""Daily long-video publish: upload the freshly rendered long video to YouTube, one per IST day at 7 PM.

python tools/long_publish.py <name> <final_dir>
- skips if this video was uploaded before (posted-log key long/<name> on branch 'posted')
- release day = first IST date from today with no long video yet (key long-day/<date>), public at 13:30 UTC;
  if that time already passed, the video goes public right away
- thumbnail = final/thumb<yt.thumb_pick or 1>.jpg; YouTube's "too many thumbnails" 429 is retried for ~1 h
Kunal (24 Dec 2026): make and publish one long video a day, no per-video review.
"""
import datetime as dt
import json
import os
import sys
import time

import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "tools"))
from publish import load_log, save_log  # noqa: E402
import yt_long_upload  # noqa: E402
from yt_post import access_token  # noqa: E402


def main(name, final):
    log = load_log()
    if log.get(f"long/{name}"):
        print(f"[LONG-PUB] {name} already uploaded: {log[f'long/{name}']}")
        return
    ep = json.load(open(os.path.join(HERE, f"content/long/{name}.json"), encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc)
    day = (now + dt.timedelta(hours=5, minutes=30)).date()
    while log.get(f"long-day/{day}"):
        day += dt.timedelta(days=1)
    at = dt.datetime(day.year, day.month, day.day, 13, 30, tzinfo=dt.timezone.utc)
    publish_at = at.strftime("%Y-%m-%dT%H:%M:%SZ") if at > now + dt.timedelta(minutes=20) else None
    thumb = os.path.join(final, f"thumb{ep.get('yt', {}).get('thumb_pick', 1)}.jpg")
    vid, ok = yt_long_upload.main(os.path.join(final, f"{name}.mp4"), os.path.join(final, "description.txt"), thumb, publish_at)
    save_log(f"long/{name}", {"youtube": vid, "day": str(day), "thumb": ok})
    save_log(f"long-day/{day}", {"youtube": vid, "name": name})
    for i in range(4):
        if ok:
            break
        time.sleep(900)
        tok, _ = access_token()
        with open(thumb, "rb") as f:
            t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"}, data=f, timeout=120)
        print("[LONG-PUB] thumbnail retry", t.status_code, t.text[:160])
        ok = t.status_code == 200
    if ok:
        save_log(f"long/{name}", {"thumb": True})
    print(f"[LONG-PUB] {name}: https://youtu.be/{vid} public {publish_at or 'now'} (IST day {day}), thumbnail {'set' if ok else 'NOT set'}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
