"""Read-only: Stockwalo audience + post performance (when followers are online, which formats work)."""
import collections
import json

from ig_post import _call, ig_user_id

igid = ig_user_id()
ok, js = _call("GET", f"{igid}/insights", params={"metric": "online_followers", "period": "lifetime"})
if ok:
    vals = js["data"][0]["values"]
    hours = collections.Counter()
    for v in vals:
        for h, n in (v.get("value") or {}).items():
            hours[int(h)] += n
    print("online followers by hour (UTC -> IST +5:30):")
    for h in sorted(hours):
        print(f"  UTC {h:02d} = IST {(h + 5) % 24:02d}:30  {hours[h]}")
else:
    print("online_followers:", js)
for k in ("follower_demographics",):
    for b in ("city", "age", "gender"):
        ok, js = _call("GET", f"{igid}/insights", params={"metric": k, "period": "lifetime", "metric_type": "total_value", "breakdown": b})
        if ok:
            res = js["data"][0]["total_value"]["breakdowns"][0]["results"]
            res = sorted(res, key=lambda r: -r["value"])[:8]
            print(b, [(r["dimension_values"][0], r["value"]) for r in res])
        else:
            print(b, js)
ok, js = _call("GET", igid, params={"fields": "followers_count,media_count"})
print("account:", js)
rows, after = [], None
for _ in range(4):
    p = {"fields": "id,timestamp,media_type,media_product_type,like_count,comments_count,caption,permalink", "limit": 50}
    if after:
        p["after"] = after
    ok, js = _call("GET", f"{igid}/media", params=p)
    if not ok:
        print(js); break
    rows += js["data"]
    after = js.get("paging", {}).get("cursors", {}).get("after")
    if not js.get("paging", {}).get("next"):
        break
print("posts:", len(rows))
if rows:  # one probe, so the log says why reach/saves are missing
    print("insights probe:", _call("GET", f"{rows[0]['id']}/insights", params={"metric": "reach,saved,shares,total_interactions"}))
agg = collections.defaultdict(list)
for r in rows:
    ins = {}
    mets = "reach,saved,shares,total_interactions"
    ok, js = _call("GET", f"{r['id']}/insights", params={"metric": mets})
    if ok:
        ins = {d["name"]: d["values"][0]["value"] for d in js["data"]}
    t = r.get("media_product_type", "") + "/" + r["media_type"]
    agg[t].append((r.get("like_count", 0), r.get("comments_count", 0), ins.get("reach", 0), ins.get("saved", 0), ins.get("shares", 0)))
    if r.get("like_count", 0) > 900:
        print("TOP", r.get("permalink"), t, r.get("like_count"))
    print(r["timestamp"][:16], t, r.get("like_count"), r.get("comments_count"), ins, (r.get("caption") or "")[:60].replace("\n", " "))
print("\nAVERAGE by type (likes, comments, reach, saves, shares):")
for t, v in agg.items():
    n = len(v)
    print(t, n, [round(sum(x[i] for x in v) / n) for i in range(5)])
