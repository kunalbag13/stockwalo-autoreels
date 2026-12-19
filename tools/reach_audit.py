"""Read-only reach audit for @stockwalo (posts nothing).
Per post: reach/views/saves/shares/watch time, plus account reach trend and a competitor snapshot."""
import collections
import datetime as dt
import os
import re
import sys

import requests

GRAPH = "https://graph.facebook.com/v21.0"
TOKEN = os.environ["IG_TOKEN"]
ME = "17841465033661320"


def get(path, **params):
    params["access_token"] = TOKEN
    try:
        js = requests.get(f"{GRAPH}/{path}", params=params, timeout=40).json()
    except Exception as e:  # noqa: BLE001
        return False, {"error": str(e)}
    return "error" not in js, js


def ist(ts):
    t = dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S") + dt.timedelta(hours=5, minutes=30)
    return t.strftime("%m-%d %a %H:%M")


ok, js = get(ME, fields="username,followers_count,follows_count,media_count,biography,website")
print("ACCOUNT", js)

# account level reach trend (last 4 x 30 days, day values)
now = int(dt.datetime.utcnow().timestamp())
for m in ("reach", "follower_count"):
    for back in (0, 30):
        ok, js = get(f"{ME}/insights", metric=m, period="day", since=now - (back + 29) * 86400, until=now - back * 86400)
        if ok:
            vals = js["data"][0]["values"]
            print(f"\nACCOUNT {m} by day (back {back}):", " ".join(f"{v['end_time'][5:10]}={v['value']}" for v in vals))
        else:
            print(f"ACCOUNT {m}:", js.get("error", {}).get("message"))
for m in ("reach", "views", "profile_views", "website_clicks", "accounts_engaged", "total_interactions", "shares", "saves", "follows_and_unfollows"):
    for back in (0, 28):
        ok, js = get(f"{ME}/insights", metric=m, period="day", metric_type="total_value",
                     since=now - (back + 28) * 86400, until=now - back * 86400,
                     **({"breakdown": "follow_type"} if m in ("reach", "views") else {}))
        if ok:
            tv = js["data"][0].get("total_value", {})
            print(f"ACCOUNT28 {m} back{back}:", tv.get("value"), tv.get("breakdowns", ""))
        else:
            print(f"ACCOUNT28 {m} back{back}:", js.get("error", {}).get("message"))
ok, js = get(f"{ME}/insights", metric="online_followers", period="lifetime")
if ok:
    hours = collections.Counter()
    for v in js["data"][0]["values"]:
        for h, n in (v.get("value") or {}).items():
            hours[int(h)] += n
    print("ONLINE (IST):", {f"{(h * 60 + 330) // 60 % 24:02d}:30": n for h, n in sorted(hours.items())})
else:
    print("ONLINE:", js.get("error", {}).get("message"))

rows, after = [], None
for _ in range(3):
    p = {"fields": "id,timestamp,media_type,media_product_type,like_count,comments_count,caption,permalink,is_shared_to_feed", "limit": 50}
    if after:
        p["after"] = after
    ok, js = get(f"{ME}/media", **p)
    if not ok:
        print(js); break
    rows += js["data"]
    after = js.get("paging", {}).get("cursors", {}).get("after")
    if not js.get("paging", {}).get("next"):
        break
print("\nPOSTS fetched:", len(rows))
REEL = ["reach", "views", "saved", "shares", "total_interactions", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time", "follows", "profile_visits"]
FEED = ["reach", "views", "saved", "shares", "total_interactions", "follows", "profile_visits"]
agg = collections.defaultdict(list)
for r in rows[:120]:
    kind = r.get("media_product_type", "") + "/" + r["media_type"]
    mets = REEL if r.get("media_product_type") == "REELS" else FEED
    ins = {}
    ok, js = get(f"{r['id']}/insights", metric=",".join(mets))
    if ok:
        ins = {d["name"]: d["values"][0]["value"] for d in js["data"]}
    else:
        for m in mets:
            ok2, js2 = get(f"{r['id']}/insights", metric=m)
            if ok2:
                ins[m] = js2["data"][0]["values"][0]["value"]
        if not ins:
            ins = {"err": js.get("error", {}).get("message", "")[:80]}
    cap = (r.get("caption") or "")
    tags = len(re.findall(r"#\w+", cap))
    awt = ins.get("ig_reels_avg_watch_time")
    print(f"{ist(r['timestamp'])} {kind:20s} L{r.get('like_count')} C{r.get('comments_count')} "
          f"reach {ins.get('reach')} views {ins.get('views')} sav {ins.get('saved')} shr {ins.get('shares')} "
          f"fol {ins.get('follows')} pv {ins.get('profile_visits')} awt {awt}ms tags{tags} | {cap[:70]!r} {r.get('permalink')}")
    if r["timestamp"] >= "2026-12-16":
        agg["NEW " + kind].append(ins)
    else:
        agg["OLD " + kind].append(ins)
print("\nAVERAGES (reach, views, saved, shares, follows):")
for k, v in agg.items():
    def avg(m):
        xs = [x.get(m) for x in v if isinstance(x.get(m), (int, float))]
        return round(sum(xs) / len(xs)) if xs else None
    print(k, len(v), [avg(m) for m in ("reach", "views", "saved", "shares", "follows", "ig_reels_avg_watch_time")])

# full captions of the newest 6 posts
for r in rows[:6]:
    print("\nCAPTION", r["timestamp"][:16], repr((r.get("caption") or "")[:1200]))

HANDLES = sys.argv[1:] or ["121pips", "bsewala", "investaajforkal", "financewithsharan", "pranjalkamra", "rachanaranade",
                           "sharemarketgyan", "stockmarket.hindi", "tradingwithdeep", "the.trading.room.in", "nifty50guru",
                           "learnwithpowerofstocks", "powerofstocks", "chartmonks", "tradewithsiddhant", "thetradingtribe"]
F = "business_discovery.username({u}){{username,followers_count,media_count,media.limit(40){{caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink}}}}"
for u in HANDLES:
    ok, r = get(ME, fields=F.format(u=u))
    bd = r.get("business_discovery")
    if not bd:
        print(f"\n### {u}: n/a ({(r.get('error') or {}).get('message', '')[:80]})")
        continue
    posts = (bd.get("media") or {}).get("data", [])
    if not posts:
        continue
    days = max(1, (dt.datetime.strptime(posts[0]["timestamp"][:10], "%Y-%m-%d") - dt.datetime.strptime(posts[-1]["timestamp"][:10], "%Y-%m-%d")).days)
    likes = sorted((p.get("like_count") or 0) for p in posts)
    print(f"\n### @{bd['username']} followers {bd.get('followers_count')} last{len(posts)} posts over {days}d "
          f"median likes {likes[len(likes) // 2]} max {likes[-1]}  per-follower {likes[len(likes) // 2] / max(1, bd.get('followers_count') or 1):.4f}")
    kinds = collections.Counter(p.get("media_product_type", "") + "/" + p.get("media_type", "") for p in posts)
    print("   mix:", dict(kinds), " hours IST:", collections.Counter(ist(p["timestamp"])[-5:-3] for p in posts).most_common(4))
    for p in sorted(posts, key=lambda p: -(p.get("like_count") or 0))[:4]:
        cap = (p.get("caption") or "").replace("\n", " ⏎ ")
        print(f" - {p['timestamp'][:10]} {p.get('media_product_type')}/{p.get('media_type')} L{p.get('like_count')} C{p.get('comments_count')} "
              f"tags {len(re.findall(r'#\\w+', cap))} {p.get('permalink')}\n   CAP: {cap[:300]}")
