"""Free YouTube keyword research for Stockwalo long videos.

1. YouTube search autocomplete (what people type) for seed topics + Hinglish modifiers.
2. For the most suggested phrases: YouTube Data API search (India, Hindi) -> top 10 videos' views, age, channel size.
Output: out/keywords.json + a printed table. Read-only; ~100 quota units per phrase.
Usage: yt_keywords.py [max phrases] [phrase file]
"""
import collections, datetime, json, os, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_post

SEEDS = ["candlestick patterns", "chart patterns", "price action", "technical analysis", "support and resistance",
         "moving average", "rsi indicator", "macd indicator", "volume analysis", "breakout trading", "intraday trading",
         "swing trading", "stock market for beginners", "share market kaise sikhe", "trading psychology", "stop loss",
         "risk management trading", "fundamental analysis", "pe ratio", "option trading for beginners", "nifty kya hai",
         "trading kaise kare", "share kaise kharide", "chart kaise padhe", "trendline", "fibonacci retracement"]
MODS = ["", " in hindi", " kya hai", " kaise", " for beginners", " full course", " hindi"]


def suggest(q):
    try:
        r = requests.get("https://suggestqueries.google.com/complete/search",
                         params={"client": "firefox", "ds": "yt", "hl": "hi", "gl": "in", "q": q}, timeout=20)
        return [s.lower().strip() for s in r.json()[1]]
    except Exception as e:
        print("suggest failed", q, e)
        return []


def pick_phrases(cnt, n):
    seed_of = {}
    for s in SEEDS:
        for m in MODS:
            for x in suggest(s + m):
                cnt[x] += 1
                seed_of.setdefault(x, s)
            time.sleep(0.3)
    print(f"{len(cnt)} distinct suggestions")
    # keep one phrase per seed family first, then the next most frequent
    picked, used = [], collections.Counter()
    for phrase, c in cnt.most_common():
        if used[seed_of[phrase]] < 2:
            picked.append(phrase); used[seed_of[phrase]] += 1
        if len(picked) >= n:
            break
    return picked


def measure(p, cnt, H, now):
    r = requests.get("https://www.googleapis.com/youtube/v3/search", headers=H, timeout=30, params={
        "part": "snippet", "q": p, "type": "video", "maxResults": 10, "regionCode": "IN", "relevanceLanguage": "hi",
        "videoDuration": "medium"})
    if r.status_code != 200:
        print("search", p, r.status_code, r.text[:200])
        return None
    items = r.json().get("items", [])
    ids = ",".join(i["id"]["videoId"] for i in items)
    if not ids:
        return None
    v = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=H, timeout=30,
                     params={"part": "statistics,snippet", "id": ids}).json().get("items", [])
    chs = ",".join({x["snippet"]["channelId"] for x in v})
    subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0) or 0) for c in requests.get(
        "https://www.googleapis.com/youtube/v3/channels", headers=H, timeout=30, params={"part": "statistics", "id": chs}).json().get("items", [])}
    vids = []
    for x in v:
        views = int(x["statistics"].get("viewCount", 0))
        age = max(1, (now - datetime.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))).days)
        vids.append({"title": x["snippet"]["title"], "views": views, "age_days": age, "vpd": views / age,
                     "subs": subs.get(x["snippet"]["channelId"], 0), "channel": x["snippet"]["channelTitle"]})
    vpd = statistics.median(x["vpd"] for x in vids)
    old = sum(1 for x in vids if x["age_days"] > 730) / len(vids)
    small = sum(1 for x in vids if x["subs"] < 100000 and x["views"] > 50000)
    return {"phrase": p, "suggested": cnt[p], "median_views": statistics.median(x["views"] for x in vids),
                 "median_views_per_day": round(vpd), "share_older_2y": round(old, 2), "small_channel_hits": small,
                 "top": sorted(vids, key=lambda x: -x["views"])[:3]}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    cnt = collections.Counter()
    if len(sys.argv) > 2:  # a text file with one phrase per line: skip autocomplete, measure exactly these
        with open(sys.argv[2], encoding="utf-8") as f:
            picked = [x.strip() for x in f if x.strip()][:n]
    else:
        picked = pick_phrases(cnt, n)
    tok, info = yt_post.access_token()
    if not tok:
        sys.exit(f"token: {info}")
    H = {"Authorization": f"Bearer {tok}"}
    now = datetime.datetime.now(datetime.timezone.utc)
    with ThreadPoolExecutor(5) as ex:
        rows = [r for r in ex.map(lambda p: measure(p, cnt, H, now), picked) if r]
    rows.sort(key=lambda r: -r["median_views_per_day"])
    os.makedirs("out", exist_ok=True)
    json.dump(rows, open("out/keywords.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{'phrase':45s} sug  medViews  med/day  old2y small")
    for r in rows:
        print(f"{r['phrase'][:45]:45s} {r['suggested']:3d} {int(r['median_views']):9d} {r['median_views_per_day']:8d} {r['share_older_2y']:5.2f} {r['small_channel_hits']:3d}")
    for r in rows:
        print("TOP", r["phrase"], "|", " || ".join(f"{t['title'][:70]} [{t['channel']}, {t['subs']} subs, {t['views']} views, {t['age_days']}d]" for t in r["top"]))
    print("ALLSUGGEST", json.dumps(cnt.most_common(150), ensure_ascii=False))


if __name__ == "__main__":
    main()
