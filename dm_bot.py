"""Comment keyword -> Instagram DM (private reply) with the cheat-sheet PDF link.

Runs every 15 min on GitHub Actions. Reads comments on the posts of the last 7 days (Instagram allows one
private reply per comment, within 7 days), matches keywords from content/series30/keywords.json, sends the DM
and (optionally) a short public reply. Already handled comment ids are kept on the 'dm-state' branch.

DM_MODE: dry  = only print what it would send (default)
         test = send only to usernames in DM_ALLOW (comma list); with no DM_ALLOW, only to comments
                with the test word TESTPDF (so no username has to sit in this public repo)
         live = send to everyone, and only when config/live_on exists
"""
import json
import os
import random
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

import meta_post
from ig_post import _call, ig_user_id

HERE = os.path.dirname(os.path.abspath(__file__))
MODE = os.environ.get("DM_MODE", "dry").lower()
ALLOW = {u.strip().lstrip("@").lower() for u in os.environ.get("DM_ALLOW", "").split(",") if u.strip()}
REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")
PUBLIC_REPLY = os.environ.get("PUBLIC_REPLY", "1") == "1"
ME = os.environ.get("IG_USERNAME", "stockwalo").lower()
# Instagram restricted DMs on @stockwalo until 15 Jan 2027: while config/no_dm exists, keywords get a PUBLIC comment
# reply that points to the free PDF on the lesson website (bio link) and Telegram. No DMs at all.
NO_DM = os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "no_dm"))
LINK_LINES = [
    "@{u} {what} free hai 📄 Bio ke link (website) me milegi. Telegram pe bhi: t.me/stockwalo",
    "@{u} ye lo 🙌 {what}: bio ka link kholo, wahan free download. Updates Telegram t.me/stockwalo pe",
    "@{u} {what} ready hai ✅ Profile ke bio link me dekho. Doubt ho to Telegram t.me/stockwalo pe pucho",
]
PUBLIC_LINES = ["DM check karo 📩", "Bhej diya, DM dekho ✅", "PDF DM mein hai 📩", "Done! Inbox check karo 🙌"]


TEST_WORD = "TESTPDF"


def keywords():
    kw = json.load(open(os.path.join(HERE, "content", "series30", "keywords.json"), encoding="utf-8"))
    kw = {k.upper(): v for k, v in kw.items() if not k.startswith("_")}
    if MODE == "test":
        kw[TEST_WORD] = kw["TREND"]
    return kw


def match(text, kw):
    words = set(re.findall(r"[A-Za-z]+", (text or "").upper()))
    for k in kw:
        if k in words:
            return k
    return None


def message_for(k, v):
    if v.get("pdf"):
        url = f"https://raw.githubusercontent.com/{REPO}/pdfs/{v['pdf']}"
        return (f"Ye lo aapki Day {v['day']:02d} cheat sheet 📄\n{url}\n\n"
                "Save kar lo, chart dekhte waqt kaam aayegi. Roz 7:30 PM naya concept aata hai, follow karke rakho 🙌\n"
                "(Sirf education ke liye, koi buy/sell advice nahi.)")
    if v.get("ebook"):
        url = f"https://raw.githubusercontent.com/{REPO}/pdfs/{v['ebook']}"
        return (f"{v.get('text', 'Ye lo aapka free course PDF 📘')}\n{url}\n\n"
                "Save kar lo aur roz thoda practice karo. Naye concepts ke liye follow karke rakho 🙌\n"
                "(Sirf education ke liye, koi buy/sell advice nahi.)")
    return v.get("text")


# ---------- state on the 'dm-state' branch ----------
def load_state():
    d = tempfile.mkdtemp()
    r = subprocess.run(["git", "fetch", "-q", "origin", "dm-state"], cwd=HERE, capture_output=True)
    if r.returncode == 0:
        out = subprocess.run(["git", "show", "FETCH_HEAD:state.json"], cwd=HERE, capture_output=True, text=True)
        if out.returncode == 0:
            return json.loads(out.stdout)
    return {"done": []}


def save_state(st):
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        print("[DM] no GITHUB_TOKEN, state not saved")
        return
    st["done"] = st["done"][-3000:]
    d = tempfile.mkdtemp()
    run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True)
    run("git", "init", "-q", "-b", "dm-state")
    run("git", "config", "user.name", "stockwalo-bot")
    run("git", "config", "user.email", "actions@users.noreply.github.com")
    json.dump(st, open(os.path.join(d, "state.json"), "w"), indent=0)
    run("git", "add", "state.json")
    run("git", "commit", "-qm", "dm state")
    run("git", "push", "-qf", f"https://x-access-token:{tok}@github.com/{REPO}", "dm-state")


# ---------- Graph ----------
def recent_media(igid, days=7):
    ok, js = _call("GET", f"{igid}/media", params={"fields": "id,timestamp,caption,comments_count", "limit": 25})
    if not ok:
        print("[DM] media list failed:", js)
        return []
    cut = datetime.now(timezone.utc) - timedelta(days=days)
    return [m for m in js.get("data", []) if datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z") > cut]


def comments(mid):
    out, after = [], None
    for _ in range(20):
        p = {"fields": "id,text,username,timestamp,from{id,username}", "limit": 50}
        if after:
            p["after"] = after
        ok, js = _call("GET", f"{mid}/comments", params=p)
        if not ok:
            print("[DM] comments failed:", mid, js)
            break
        out += js.get("data", [])
        after = (js.get("paging") or {}).get("cursors", {}).get("after")
        if not (js.get("paging") or {}).get("next"):
            break
    return out


def private_reply(cid, text):
    return meta_post._fb("POST", "me/messages", json={"recipient": {"comment_id": cid}, "message": {"text": text}})


def public_reply(cid):
    return _call("POST", f"{cid}/replies", data={"message": random.choice(PUBLIC_LINES)})


def main():
    if MODE == "live" and not meta_post.live():
        print("[DM] live mode but config/live_on missing: nothing sent")
        return 0
    igid = ig_user_id()
    if not igid:
        print("[DM] no IG id")
        return 1
    kw, st = keywords(), load_state()
    done = set(st["done"])
    sent = fail = 0
    for m in recent_media(igid):
        for c in comments(m["id"]):
            if c["id"] in done:
                continue
            user = (c.get("username") or (c.get("from") or {}).get("username") or "").lower()
            k = match(c.get("text"), kw)
            if not k or user == ME:
                continue
            msg = message_for(k, kw[k])
            if MODE == "test" and (user not in ALLOW if ALLOW else k != TEST_WORD):
                continue
            if MODE not in ("test", "live"):
                print(f"[DRY] @{user} '{c.get('text')}' -> {k}")
                continue
            if NO_DM:
                v = kw[k]
                what = f"Day {v['day']:02d} cheat sheet" if v.get("day") else ("30 din ka poora course PDF" if v.get("ebook") else "")
                if what:
                    reply = random.choice(LINK_LINES).format(u=user, what=what)
                elif v.get("text"):  # READY / DONE: the message itself, as a public reply (no "DM karo" while DMs are blocked)
                    reply = f"@{user} " + v["text"].replace("Koi doubt ho to yahin DM karo.", "Doubt ho to Telegram t.me/stockwalo pe pucho.")
                else:
                    done.add(c["id"]); st["done"].append(c["id"])
                    continue
                ok, info = _call("POST", f"{c['id']}/replies", data={"message": reply})
                print(f"[DM] public link reply @{user} {k}: {'ok' if ok else 'FAILED ' + str(info)}")
                if ok:
                    sent += 1
                    done.add(c["id"]); st["done"].append(c["id"])
                else:
                    fail += 1
                time.sleep(8)
                continue
            ok, info = private_reply(c["id"], msg)
            print(f"[DM] @{user} {k}: {'sent' if ok else 'FAILED ' + str(info)}")
            if ok:
                sent += 1
                if PUBLIC_REPLY:
                    public_reply(c["id"])
                done.add(c["id"])
                st["done"].append(c["id"])
            else:
                fail += 1
                if "outside of allowed window" in str(info).lower() or "already" in str(info).lower():
                    st["done"].append(c["id"])  # cannot be retried
            time.sleep(2)
    if MODE in ("test", "live"):
        save_state(st)
    print(f"[DM] mode={MODE} sent={sent} failed={fail}")
    return 1 if fail and not sent else 0


if __name__ == "__main__":
    sys.exit(main())
