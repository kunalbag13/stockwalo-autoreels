"""What is working right now on Hindi finance YouTube (read-only).

1. Most viewed videos of the last 45 days for broad finance queries (search.list, 100 units each).
2. For every channel found (plus HANDLES): its last 50 uploads, and which videos beat that channel's own median (1-2 units per channel).
3. Top comments of the best long videos, to see what viewers ask.
Output: out/trend.json + printed tables. About 2,300 quota units in total.
"""
import datetime, json, os, re, statistics, sys
from concurrent.futures import ThreadPoolExecutor

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_post

API = "https://www.googleapis.com/youtube/v3/"
QUERIES = ["share market", "stock market hindi", "trading hindi", "trading for beginners hindi", "share market news explained",
           "stock market crash", "mutual fund sip", "investing hindi", "personal finance hindi", "paisa kaise bachaye",
           "gold silver price", "ipo", "income tax hindi", "trading psychology hindi", "stock market scam", "case study business hindi",
           "option trading hindi", "ai trading", "budget 2027", "candlestick chart pattern"]
HANDLES = ["pranjalkamra", "CARachanaRanade", "NeerajJoshi", "AssetYogi", "warikoo", "FinnovationZ", "SagarSinha", "LabourLawAdvisor",
           "TradewithPurab", "BoomingBulls", "PowerofStocks", "FinologyLegal", "AbhishekKar", "zerodhavarsity", "SanjayKathuria",
           "ConvexInvesting", "akshatshrivastava", "StockDictionary", "PriceLessonHindi", "UmarPunjabi", "ThinkSchool", "marketfeed"]
NOW = datetime.datetime.now(datetime.timezone.utc)


def secs(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    a = [int(x or 0) for x in m.groups()] if m else [0] * 4
    return a[0] * 86400 + a[1] * 3600 + a[2] * 60 + a[3]


def main():
    tok, info = yt_post.access_token()
    if not tok:
        sys.exit(f"token: {info}")

    def get(path, **p):
        r = requests.get(API + path, headers={"Authorization": f"Bearer {tok}"}, params=p, timeout=40)
        if r.status_code != 200:
            print("ERR", path, p.get("q") or p.get("playlistId") or p.get("forHandle") or p.get("videoId"), r.status_code, r.text[:160].replace("\n", " "))
            return {}
        return r.json()

    def videos(ids):
        out = []
        for i in range(0, len(ids), 50):
            for x in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", []):
                age = (NOW - datetime.datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))).total_seconds() / 86400
                out.append({"id": x["id"], "title": x["snippet"]["title"], "ch": x["snippet"]["channelTitle"], "chid": x["snippet"]["channelId"],
                            "views": int(x["statistics"].get("viewCount", 0)), "likes": int(x["statistics"].get("likeCount", 0)),
                            "comments": int(x["statistics"].get("commentCount", 0)), "age": round(age, 1),
                            "sec": secs(x["contentDetails"].get("duration")), "live": "liveStreamingDetails" in x})
        return out

    after = (NOW - datetime.timedelta(days=45)).strftime("%Y-%m-%dT%H:%M:%SZ")
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda q: get("search", part="snippet", q=q, type="video", maxResults=25, order="viewCount", publishedAfter=after,
                                        regionCode="IN", relevanceLanguage="hi"), QUERIES))
        chids = {i["snippet"]["channelId"] for r in res for i in r.get("items", [])}
        hs = list(ex.map(lambda h: get("channels", part="id", forHandle=h), HANDLES))
        chids |= {i["id"] for r in hs for i in r.get("items", [])}
        chids = sorted(chids)
        chans = {}
        for i in range(0, len(chids), 50):
            for c in get("channels", part="snippet,statistics,contentDetails", id=",".join(chids[i:i + 50])).get("items", []):
                chans[c["id"]] = {"name": c["snippet"]["title"], "subs": int(c["statistics"].get("subscriberCount", 0) or 0),
                                  "up": c["contentDetails"]["relatedPlaylists"]["uploads"]}
        found = videos(sorted({i["id"]["videoId"] for r in res for i in r.get("items", [])}))

        def channel(c):
            ids = [i["contentDetails"]["videoId"] for i in get("playlistItems", part="contentDetails", playlistId=c["up"], maxResults=50).get("items", [])]
            return videos(ids) if ids else []
        ups = list(ex.map(channel, chans.values()))

    out = []
    for c, vs in zip(chans.values(), ups):
        for kind, lo, hi in (("long", 181, 4 * 3600), ("short", 1, 180)):
            g = [v for v in vs if lo <= v["sec"] <= hi and v["age"] <= 120]
            if len(g) < 5:
                continue
            med = statistics.median(v["views"] for v in g)
            for v in g:
                if v["age"] >= 1:
                    out.append({**v, "kind": kind, "subs": c["subs"], "chmed": med, "x": round(v["views"] / max(med, 1), 1)})
    os.makedirs("out", exist_ok=True)
    print(len(chans), "channels,", len(out), "recent uploads")
    print("ROWS " + json.dumps([[v["kind"], v["title"], v["ch"], v["subs"], v["views"], v["x"], v["age"], v["sec"], v["comments"], v["id"]] for v in out if v["x"] >= 2 and v["views"] >= 20000], ensure_ascii=False))
    print("SEARCH " + json.dumps([[v["title"], v["ch"], chans.get(v["chid"], {}).get("subs", 0), v["views"], v["age"], v["sec"], v["comments"], v["id"]] for v in found if v["views"] >= 20000], ensure_ascii=False))
    print("DUR " + json.dumps([[v["kind"], v["sec"], v["x"], v["views"], v["subs"]] for v in out]))
    fin = re.compile(r"market|stock|share|trad|invest|sip|mutual|gold|ipo|scam|crash|paisa|money|मार्केट|शेयर|निवेश|पैसा", re.I)
    best = sorted((v for v in out if v["kind"] == "long" and fin.search(v["title"]) and v["comments"] > 50), key=lambda v: -v["x"])[:25]
    for v in best:
        cs = get("commentThreads", part="snippet", videoId=v["id"], order="relevance", maxResults=40, textFormat="plainText").get("items", [])
        t = [i["snippet"]["topLevelComment"]["snippet"] for i in cs]
        q = [x["textDisplay"].replace("\n", " ")[:180] for x in t if re.search(r"\?|video|kaise|kya|कैसे|क्या|please|topic", x["textDisplay"], re.I)]
        print("COMM", v["title"][:80], "|", json.dumps(q[:8], ensure_ascii=False))


if __name__ == "__main__":
    main()
