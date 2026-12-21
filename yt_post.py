"""YouTube Shorts upload (YouTube Data API v3, OAuth refresh token of the Stockwalo channel).
Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. Upload costs 1600 of the 10,000 daily quota units.
Note: until the Google Cloud project passes YouTube's API audit, uploads from it are forced to private.
Every function returns (ok, info) and never raises.
"""
import json
import os
import sys
import time

import requests

DRY = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")


def access_token():
    try:
        r = requests.post("https://oauth2.googleapis.com/token", data={
            "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
            "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=60)
        js = r.json()
        return js.get("access_token"), js
    except Exception as e:
        return None, str(e)


def set_thumb(vid, img, tok=None):
    """Custom thumbnail (JPG/PNG < 2 MB) for an uploaded video/Short. Returns (ok, info), never raises."""
    if DRY:
        return True, f"[DRY] YouTube thumbnail {vid}"
    try:
        if not tok:
            tok, info = access_token()
            if not tok:
                return False, f"YouTube token: {info}"
        ctype = "image/png" if img.lower().endswith(".png") else "image/jpeg"
        with open(img, "rb") as f:
            t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": ctype}, data=f, timeout=120)
        return t.status_code == 200, f"thumbnail {t.status_code}: {t.text[:200]}"
    except Exception as e:
        return False, f"thumbnail: {e}"


def wait_processed(vid, tok, max_s=360):
    """Poll until YouTube has finished processing the upload (max ~6 min; schedule.yml job limit is 30 min). Returns a short status text."""
    t0 = time.time()
    while time.time() - t0 < max_s:
        try:
            it = requests.get("https://www.googleapis.com/youtube/v3/videos", timeout=60,
                              headers={"Authorization": f"Bearer {tok}"},
                              params={"part": "status,processingDetails", "id": vid}).json().get("items", [])
            st = it[0]["status"].get("uploadStatus") if it else None
            if st in ("processed", "failed", "rejected"):
                return f"[{st} after {int(time.time() - t0)}s]"
        except Exception:
            pass
        time.sleep(20)
    return "[still processing]"


def upload(path, title, description, tags=None, privacy="public", publish=True, thumb=None):
    """publish=False uploads as private (a safe test; delete it from YouTube Studio afterwards).
    thumb = cover JPG set as the custom thumbnail after upload (best effort: a failure never fails the upload)."""
    if DRY:
        return True, f"[DRY] YouTube {title}"
    tok, info = access_token()
    if not tok:
        return False, f"YouTube token: {info}"
    title = title[:95] + ("" if "#shorts" in title.lower() else " #Shorts")
    # YouTube rejects titles/descriptions containing < or > (invalidDescription, e.g. "Close > Open")
    fix = lambda s: s.replace("<", "‹").replace(">", "›")
    title, description = fix(title), fix(description)
    meta = {"snippet": {"title": title[:100], "description": description[:4900], "tags": tags or [], "categoryId": "27",
                        "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
            "status": {"privacyStatus": privacy if publish else "private", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    try:
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(os.path.getsize(path))},
                          data=json.dumps(meta), timeout=60)
        if r.status_code != 200:
            return False, f"YouTube start {r.status_code}: {r.text[:300]}"
        with open(path, "rb") as f:
            u = requests.put(r.headers["Location"], headers={"Content-Type": "video/mp4"}, data=f, timeout=600)
        js = u.json()
    except Exception as e:
        return False, f"YouTube upload: {e}"
    if u.status_code not in (200, 201):
        return False, f"YouTube upload {u.status_code}: {str(js)[:300]}"
    st = js.get("status", {}).get("privacyStatus")
    extra = ""
    if thumb and os.path.exists(thumb):
        # A thumbnail set while YouTube is still processing the upload gets replaced by the auto frame
        # (Day 03/04 on 20-21 Dec), so wait until processing is done, then set it.
        extra = " " + wait_processed(js["id"], tok) + " " + set_thumb(js["id"], thumb, tok)[1]
    return True, f"https://youtube.com/shorts/{js['id']} ({st}){extra}"


def check():
    tok, info = access_token()
    if not tok:
        return f"YouTube token: {info}"
    r = requests.get("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true",
                     headers={"Authorization": f"Bearer {tok}"}, timeout=60)
    items = r.json().get("items", [])
    return f"YouTube channel: {[i['snippet']['title'] for i in items]}"


if __name__ == "__main__":
    print(check())
