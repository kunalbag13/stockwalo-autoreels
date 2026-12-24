"""Auto-posting for Purana Trader (separate from Stockwalo: own accounts, own queue branch, own log keys).

    python purana/post.py            post whatever is due (dry run unless config/purana_live_on exists on main)
    python purana/post.py check      which accounts are connected, posts nothing

Schedule and texts: purana/schedule.json. Videos: branch 'purana-queue' (partN/reel.mp4, cover.jpg, thumb.jpg).
Every platform gets the parts in order, one per run, at least MIN_GAP hours apart, so a late run never
skips a part or drops several at once. A platform that is not connected is left alone and can join later.
YouTube uses its own Google project (secrets CLIENTS_YT_CLIENT_ID / _SECRET) and one refresh token per channel
(PURANA_YT_REFRESH_TOKEN). Never the Stockwalo uploader, which was declared to Google as Stockwalo only (PRIVACY.md).
It uploads only to YT_CHANNEL and skips a part whose title is already on the channel (e.g. uploaded by hand).
The Stockwalo account can never be hit: accounts are looked up by the username puranatrader only.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
IST = timezone(timedelta(hours=5, minutes=30))
REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")
RAW = f"https://raw.githubusercontent.com/{REPO}/purana-queue"
USER = "puranatrader"
YT_CHANNEL = "UCM1qBzrG8jlvIaz_qk5EEpw"  # @PuranaTrader
MIN_GAP = timedelta(hours=5)
HOURS = (9, 23)  # IST; GitHub's own cron can fire 4-6 h late, so nothing is posted at night
CHECK = "check" in sys.argv[1:]
LIVE = (not CHECK and os.path.exists(os.path.join(ROOT, "config", "purana_live_on"))
        and os.environ.get("GITHUB_REF_NAME") == "main")

# set before the shared posters are imported: they read the environment at import time
if not LIVE:
    os.environ["DRY_RUN"] = "1"
os.environ["IG_USERNAME"] = USER
os.environ["IG_USER_ID"] = ""
os.environ["FB_PAGE_ID"] = "none"
os.environ["TELEGRAM_CHANNEL"] = "@" + USER

import ig_post          # noqa: E402
import meta_post        # noqa: E402
import publish          # noqa: E402
import telegram_post    # noqa: E402
import yt_post          # noqa: E402


def connect():
    """{platform: True/False}; fills in the Instagram id and Page id of puranatrader."""
    on = {"Instagram": False, "Facebook": False, "Telegram": False, "YouTube": False}
    if ig_post.TOKEN:
        ok, js = ig_post._call("GET", "me/accounts", params={"fields": "id,name,instagram_business_account{id,username}"})
        for pg in (js.get("data", []) if ok else []):
            iba = pg.get("instagram_business_account") or {}
            if iba.get("username", "").lower() == USER:
                ig_post.IG_ID, meta_post.PAGE_ID = iba["id"], pg["id"]
                on["Instagram"] = on["Facebook"] = True
    if telegram_post.TOKEN:
        for _ in range(4):  # the connection is sometimes reset
            try:
                on["Telegram"] = telegram_post.check()
                break
            except RuntimeError as e:  # a real answer from Telegram, e.g. the bot is not in the channel
                print(f"[TG] {e}")
                break
            except Exception as e:
                print(f"[TG] {type(e).__name__}, retrying")
                time.sleep(5)
    if all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")):
        ch = yt_channel(yt_get("channels", part="id", mine="true"))
        on["YouTube"] = ch == YT_CHANNEL
        if on["YouTube"] and "youtube.upload" not in str((yt_post.access_token()[1] or {}).get("scope")):
            on["YouTube"] = False
            print("[YT] the token may not upload: give access again with both YouTube permissions ticked")
        elif not on["YouTube"]:
            print(f"[YT] token is not for @{USER} (channel {ch}), YouTube stays off")
    return on


def yt_get(what, **params):
    """GET from the YouTube Data API; {} on any problem."""
    tok, info = yt_post.access_token()
    if not tok:
        print("[YT] no access token:", (info or {}).get("error") if isinstance(info, dict) else info)
        return {}
    try:
        return yt_post.requests.get(f"https://www.googleapis.com/youtube/v3/{what}", params=params, timeout=60,
                                    headers={"Authorization": f"Bearer {tok}"}).json()
    except Exception as e:
        print(f"[YT] {type(e).__name__}")
        return {}


def yt_channel(js):
    return (js.get("items") or [{}])[0].get("id")


def yt_has(title, js):
    """True if the title is already among the channel's uploads (scheduled and private ones included)."""
    norm = lambda t: t.split(" #")[0].strip().lower()
    return norm(title) in {norm(i["snippet"]["title"]) for i in js["items"]}


def youtube(it, d):
    js = yt_get("playlistItems", part="snippet", maxResults=50, playlistId="UU" + YT_CHANNEL[2:])
    if "items" not in js and (js.get("error") or {}).get("code") != 404:  # 404 = no upload yet
        return False, "could not read the channel's uploads, not risking a double post"
    if "items" in js and yt_has(it["yt_title"], js):
        return True, "already on the channel, skipped"
    return yt_post.upload(f"{d}/reel.mp4", it["yt_title"], it["yt_description"], it["yt_tags"], thumb=f"{d}/thumb.jpg")


def fetch(part):
    d = tempfile.mkdtemp()
    subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "purana-queue"], cwd=ROOT, check=True)
    for f in ("reel.mp4", "cover.jpg", "thumb.jpg"):
        with open(os.path.join(d, f), "wb") as fh:
            subprocess.run(["git", "show", f"FETCH_HEAD:part{part}/{f}"], cwd=ROOT, stdout=fh, check=True)
    return d


def due(items, log, name, now):
    """The first part this platform has not had yet, if its time has come and the last one is old enough."""
    last = None
    for it in items:
        done = log.get(f"purana/part{it['part']}", {}).get(name)
        if done:
            last = done
            continue
        if now < datetime.fromisoformat(it["at"]):
            return None
        if last and now - datetime.fromisoformat(last) < MIN_GAP:
            return None
        return it
    return None


def instagram(it, d):
    base = f"{RAW}/part{it['part']}"
    ok, info = meta_post.ig_reel(f"{d}/reel.mp4", it["caption"], url=f"{base}/reel.mp4", cover_url=f"{base}/cover.jpg")
    if ok and LIVE:
        try:  # extras never fail the post
            got, js = ig_post._call("GET", f"{ig_post.IG_ID}/media", params={"fields": "id", "limit": 1})
            if got and js.get("data"):
                print("[IG] first comment:", ig_post._call("POST", f"{js['data'][0]['id']}/comments", data={"message": it["comment"]}))
            print("[IG] story:", meta_post.ig_story(f"{d}/cover.jpg", url=f"{base}/cover.jpg"))
        except Exception as e:
            print(f"[IG] extras: {e}")
    return ok, info


def telegram(it, d):
    if not LIVE:
        return True, "[DRY] telegram"
    return True, telegram_post.send("video", f"{d}/reel.mp4", it["telegram"], f"{d}/thumb.jpg").get("message_id")


POST = {
    "Instagram": instagram,
    "Facebook": lambda it, d: meta_post.fb_reel(f"{d}/reel.mp4", it["caption"], cover=f"{d}/cover.jpg"),
    "Telegram": telegram,
    "YouTube": youtube,
}


def awake(now):
    return HOURS[0] <= now.hour < HOURS[1]


def main():
    on = connect()
    print("[PURANA] connected:", ", ".join(f"{k} {'YES' if v else 'no'}" for k, v in on.items()))
    if CHECK:
        return 0
    items = json.load(open(os.path.join(HERE, "schedule.json"), encoding="utf-8"))
    log, now, bad, dirs = publish.load_log(), datetime.now(IST), 0, {}
    print(f"[PURANA] {'LIVE' if LIVE else 'dry run'} at {now:%d %b %H:%M} IST")
    if not awake(now):
        print("[PURANA] outside posting hours, waiting for the next run")
        return 0
    for name, fn in POST.items():
        it = due(items, log, name, now) if on[name] else None
        if not it:
            continue
        n = it["part"]
        try:
            dirs[n] = dirs.get(n) or fetch(n)
            ok, info = fn(it, dirs[n])
        except Exception as e:
            ok, info = False, str(e)
        print(f"{'OK  ' if ok else 'FAIL'} {name} part {n}: {info}")
        bad += not ok
        if ok and LIVE:
            publish.save_log(f"purana/part{n}", {name: datetime.now(IST).isoformat(timespec="seconds")})
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
