"""Ordering rules of post.due (no network).  python purana/test_post.py"""
import json
import os
from datetime import datetime, timedelta

os.environ["GITHUB_REF_NAME"] = "test"  # never live here, also when this runs on main
import post

items = json.load(open(os.path.join(post.HERE, "schedule.json"), encoding="utf-8"))
at = lambda n: datetime.fromisoformat(items[n - 1]["at"])
key = lambda n: f"purana/part{n}"
m = timedelta(minutes=1)
part = lambda log, now: (post.due(items, log, "Telegram", now) or {}).get("part")

assert part({}, at(1) - m) is None                                                    # not before its time
assert part({}, at(1)) == 1
assert part({key(1): {"Telegram": at(1).isoformat()}}, at(1) + m) is None               # no double post
assert part({key(1): {"Telegram": at(1).isoformat()}}, at(2)) == 2
assert part({key(1): {"Instagram": at(1).isoformat()}}, at(2)) == 1                     # each platform has its own order
late = at(3)
assert part({key(1): {"Telegram": late.isoformat()}}, late + m) is None                 # catching up keeps the gap
assert part({key(1): {"Telegram": late.isoformat()}}, late + post.MIN_GAP) == 2
assert part({key(n): {"Telegram": at(n).isoformat()} for n in range(1, 9)}, at(8) + timedelta(days=9)) is None
assert not post.LIVE and post.meta_post.PAGE_ID == "none" and post.ig_post.IG_ID == ""  # never Stockwalo
up = {"items": [{"snippet": {"title": items[0]["yt_title"] + " #Shorts"}}]}
assert post.yt_has(items[0]["yt_title"], up) and not post.yt_has(items[1]["yt_title"], up)  # no double post on YouTube
assert post.yt_channel({}) is None                                                      # no token, no channel
assert len({i["yt_title"].split(" #")[0] for i in items}) == 8
assert post.awake(at(1)) and post.awake(at(2)) and not post.awake(at(2) + timedelta(hours=5))  # late cron at 1 am
print("ok")
