"""Read-only: public top posts of other finance creators via IG business_discovery (posts nothing).
Prints, per account, the best recent posts by likes+comments with their captions, so we can learn hooks, CTAs and hashtags."""
import os
import re
import sys

import requests

GRAPH = "https://graph.facebook.com/v21.0"
TOKEN = os.environ["IG_TOKEN"]
ME = "17841465033661320"
HANDLES = sys.argv[1:] or ["121pips", "rachanaranade", "pranjalkamra", "finologyindia", "zerodhaonline", "groww_official",
                           "investaajforkal", "thetradingtribe", "ankurwarikoo", "sharmarketgyan", "tradewithsiddhant", "bsewala"]
F = "business_discovery.username({u}){{username,followers_count,media_count,media.limit(60){{caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink}}}}"

for u in HANDLES:
    r = requests.get(f"{GRAPH}/{ME}", params={"fields": F.format(u=u), "access_token": TOKEN}, timeout=40).json()
    bd = r.get("business_discovery")
    if not bd:
        print(f"\n### {u}: not available ({(r.get('error') or {}).get('message', '')[:90]})")
        continue
    posts = (bd.get("media") or {}).get("data", [])
    for p in posts:
        p["eng"] = (p.get("like_count") or 0) + 3 * (p.get("comments_count") or 0)
    posts.sort(key=lambda p: -p["eng"])
    avg = sum(p["eng"] for p in posts) / max(1, len(posts))
    kinds = {}
    for p in posts:
        k = p.get("media_product_type", "") + "/" + p.get("media_type", "")
        kinds.setdefault(k, []).append(p["eng"])
    print(f"\n### @{bd['username']}  followers {bd.get('followers_count')}  posts {bd.get('media_count')}  last{len(posts)} avg eng {avg:.0f}")
    print("   by type:", {k: f"{len(v)} posts, avg {sum(v) / len(v):.0f}" for k, v in kinds.items()})
    for p in posts[:6]:
        cap = (p.get("caption") or "").replace("\n", " ⏎ ")
        tags = re.findall(r"#\w+", cap)
        print(f" - {p['timestamp'][:10]} {p.get('media_product_type')}/{p.get('media_type')} likes {p.get('like_count')} comments {p.get('comments_count')} "
              f"tags {len(tags)} len {len(cap)} {p.get('permalink')}")
        print("   CAP:", cap[:420])
