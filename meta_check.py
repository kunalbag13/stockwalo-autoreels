"""Checks what the IG_TOKEN can reach (Instagram, Facebook Page, comments, DMs). Posts nothing."""
import os

import requests

G = "https://graph.facebook.com/v21.0"
T = os.environ["IG_TOKEN"].strip()


def get(path, **p):
    p["access_token"] = T
    r = requests.get(f"{G}/{path}", params=p, timeout=40)
    j = r.json()
    if "error" in j:
        return None, f"{j['error'].get('code')} {j['error'].get('message', '')[:160]}"
    return j, None


me, e = get("me", fields="id,name")
print("[META] me:", me or e)
perms, e = get("me/permissions")
if perms:
    print("[META] granted:", sorted(x["permission"] for x in perms.get("data", []) if x.get("status") == "granted"))
else:
    print("[META] permissions list:", e)
acc, e = get("me/accounts", fields="id,name,access_token,instagram_business_account{id,username,followers_count}")
if not acc:
    print("[META] pages:", e)
for pg in (acc or {}).get("data", []):
    ig = pg.get("instagram_business_account") or {}
    print(f"[META] page: {pg['name']} ({pg['id']}), page token: {'yes' if pg.get('access_token') else 'no'}, IG: @{ig.get('username')} {ig.get('followers_count')} followers")
    if ig.get("id"):
        m, e = get(f"{ig['id']}/media", fields="id,caption,comments_count,timestamp,media_product_type,permalink", limit=8)
        for x in (m or {}).get("data", []):
            print("[META] IG media:", x.get("timestamp"), x.get("media_product_type"), x.get("permalink"), (x.get("caption") or "")[:70].replace("\n", " "))
        print("[META] IG latest media:", (m or {}).get("data", [{}])[0].get("timestamp") if m else e)
        if m and m.get("data"):
            c, e = get(f"{m['data'][0]['id']}/comments", fields="id,text,username", limit=2)
            print("[META] IG comments read:", "ok" if c is not None else e)
        r = requests.get(f"{G}/{pg['id']}/conversations", params={"access_token": pg.get("access_token"), "platform": "instagram", "limit": 1, "fields": "id,updated_time"}, timeout=90).json()
        print("[META] IG DMs (conversations, page token):", "ok" if "data" in r else r.get("error", {}).get("message", "")[:200])
    ptok = pg.get("access_token")
    if ptok:
        r = requests.get(f"{G}/{pg['id']}/published_posts", params={"access_token": ptok, "limit": 6, "fields": "created_time,message"}, timeout=40).json()
        for x in r.get("data", []):
            print("[META] FB post:", x.get("created_time"), (x.get("message") or "")[:70].replace("\n", " "))
        print("[META] FB page posts read:", "ok" if "data" in r else r.get("error", {}).get("message", "")[:160])
        r = requests.get(f"{G}/{pg['id']}", params={"access_token": ptok, "fields": "name,tasks"}, timeout=40).json()
        print("[META] FB page tasks:", r.get("tasks") or r.get("error", {}).get("message", "")[:160])
