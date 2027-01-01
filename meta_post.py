"""Instagram + Facebook Page posting for Stockwalo (Graph API, system-user token IG_TOKEN).

Instagram: reel (ig_post.post_reel), single image, carousel (2-10 images), story (image or video).
Facebook Page: photo, multi-photo post (carousel-like), reel, photo story.

Media must be at a public URL for Meta to pull it. host() pushes the files to the public
'media' branch in ONE commit and returns raw.githubusercontent URLs.

publish=False is the safe test: Instagram containers are created and checked, nothing is published
(containers expire on their own after 24h). Facebook test uploads unpublished media and deletes it again.
Every function returns (ok, info) and never raises.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

import requests

import ig_post
from ig_post import GRAPH, TOKEN, DRY, _call, _wait, cap_tags, ig_user_id

PAGE_ID = os.environ.get("FB_PAGE_ID", "242580462278339").strip()
_page_token = None


# ---------- hosting ----------
def host(paths):
    """Push all files to the public 'media' branch in one commit. Returns {path: url} or None."""
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo:
        print("[META] GITHUB_TOKEN/GITHUB_REPOSITORY missing, cannot host media")
        return None
    d = tempfile.mkdtemp()
    stamp = time.strftime("%Y%m%d%H%M%S")
    urls = {}
    try:
        run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True)
        run("git", "init", "-q", "-b", "media")
        run("git", "config", "user.name", "stockwalo-bot")
        run("git", "config", "user.email", "actions@users.noreply.github.com")
        for i, p in enumerate(paths):
            name = f"{stamp}_{i}_{os.path.basename(p)}"
            shutil.copy(p, os.path.join(d, name))
            urls[p] = f"https://raw.githubusercontent.com/{repo}/media/{name}"
        run("git", "add", "-A")
        run("git", "commit", "-qm", f"media {stamp}")
        run("git", "push", "-qf", f"https://x-access-token:{tok}@github.com/{repo}", "media")
    except Exception as e:
        print(f"[META] media push failed: {e}")
        return None
    for u in urls.values():  # wait until raw.githubusercontent serves the files
        for _ in range(12):
            try:
                if requests.head(u, timeout=20).status_code == 200:
                    break
            except Exception:
                pass
            time.sleep(5)
    return urls


# ---------- Instagram ----------
def _ig_publish(igid, cid, publish, kind):
    ok, why = _wait(cid)
    if not ok:
        return False, f"IG {kind} processing: {why}"
    if not publish:
        return True, f"IG {kind} test OK: container {cid} FINISHED (not published)"
    ok, pub = _call("POST", f"{igid}/media_publish", data={"creation_id": cid})
    if not ok:
        return False, f"IG {kind} publish: {pub}"
    ok, pl = _call("GET", pub["id"], params={"fields": "permalink"})
    return True, (pl.get("permalink") if ok else pub["id"])


def _ig_ready():
    if not TOKEN:
        return None, "IG_TOKEN not set"
    igid = ig_user_id()
    return (igid, "") if igid else (None, "no Instagram account id")


def ig_image(path, caption, publish=True, url=None):
    caption = cap_tags(caption)
    if DRY:
        return True, f"[DRY] IG image {path}"
    igid, err = _ig_ready()
    if not igid:
        return False, err
    url = url or (host([path]) or {}).get(path)
    if not url:
        return False, "hosting failed"
    ok, js = _call("POST", f"{igid}/media", data={"image_url": url, "caption": caption})
    if not ok:
        return False, f"IG image container: {js}"
    return _ig_publish(igid, js["id"], publish, "image")


def ig_carousel(paths, caption, publish=True):
    """2-10 items; .jpg = image, .mp4 = video slide (its music plays on that slide)."""
    caption = cap_tags(caption)
    if not 2 <= len(paths) <= 10:
        return False, f"carousel needs 2-10 images, got {len(paths)}"
    if DRY:
        return True, f"[DRY] IG carousel {len(paths)} slides"
    igid, err = _ig_ready()
    if not igid:
        return False, err
    urls = host(paths)
    if not urls:
        return False, "hosting failed"
    kids = []
    for p in paths:
        item = ({"media_type": "VIDEO", "video_url": urls[p]} if p.lower().endswith(".mp4") else {"media_type": "IMAGE", "image_url": urls[p]})
        ok, js = _call("POST", f"{igid}/media", data={**item, "is_carousel_item": "true"})
        if not ok:
            return False, f"IG carousel item {os.path.basename(p)}: {js}"
        kids.append(js["id"])
    for k in kids:  # Instagram processes them side by side: nine video slides one after the other took 6 min
        ok, why = _wait(k)
        if not ok:
            return False, f"IG carousel item processing: {why}"
    ok, js = _call("POST", f"{igid}/media", data={"media_type": "CAROUSEL", "children": ",".join(kids),
                                                   "caption": caption})
    if not ok:
        return False, f"IG carousel container: {js}"
    return _ig_publish(igid, js["id"], publish, "carousel")


def ig_story(path, publish=True, url=None):
    """Image (.jpg) or video (.mp4, up to 60s) story. The API cannot add stickers (poll/link)."""
    if DRY:
        return True, f"[DRY] IG story {path}"
    igid, err = _ig_ready()
    if not igid:
        return False, err
    url = url or (host([path]) or {}).get(path)
    if not url:
        return False, "hosting failed"
    key = "video_url" if path.lower().endswith(".mp4") else "image_url"
    ok, js = _call("POST", f"{igid}/media", data={"media_type": "STORIES", key: url})
    if not ok:
        return False, f"IG story container: {js}"
    return _ig_publish(igid, js["id"], publish, "story")


def ig_reel(path, caption, publish=True, url=None, cover_url=None):
    """cover_url = public URL of a 9:16 JPG used as the reel cover (grid thumbnail)."""
    if DRY:
        return True, f"[DRY] IG reel {path} cover={cover_url}"
    url = url or (host([path]) or {}).get(path)
    return ig_post.post_reel(path, caption, public_url=url, publish=publish, cover_url=cover_url)


# ---------- Facebook Page ----------
def page_token():
    global _page_token
    if _page_token:
        return _page_token
    ok, js = _call("GET", "me/accounts", params={"fields": "id,name,access_token"})
    if ok:
        for pg in js.get("data", []):
            if pg.get("id") == PAGE_ID:
                _page_token = pg.get("access_token")
                return _page_token
    print(f"[FB] page token not found: {js}")
    return None


def _fb(method, path, **kw):
    """Graph call with the PAGE token instead of the system-user token."""
    pt = page_token()
    if not pt:
        return False, "no page token"
    kw.setdefault("timeout", 120)
    params = kw.pop("params", {})
    params["access_token"] = pt
    last = ""
    for _ in range(3):
        try:
            r = requests.request(method, f"{GRAPH}/{path}", params=params, **kw)
            js = r.json() if r.content else {}
        except Exception as e:
            last = str(e)
            time.sleep(5)
            continue
        if r.status_code == 200 and "error" not in js:
            return True, js
        err = js.get("error", {})
        last = f"{r.status_code} {err.get('message', r.text[:200])}"
        if err.get("is_transient") or r.status_code >= 500:
            time.sleep(8)
            continue
        break
    return False, last


def _fb_photo_upload(path, caption="", published=False):
    with open(path, "rb") as f:
        return _fb("POST", f"{PAGE_ID}/photos", data={"caption": caption, "published": str(published).lower()},
                   files={"source": (os.path.basename(path), f, "image/jpeg")})


def fb_photo(path, caption, publish=True):
    if DRY:
        return True, f"[DRY] FB photo {path}"
    ok, js = _fb_photo_upload(path, caption, published=publish)
    if not ok:
        return False, f"FB photo: {js}"
    if not publish:
        _fb("DELETE", js["id"])
        return True, f"FB photo test OK: uploaded unpublished {js['id']} and deleted it"
    return True, f"https://www.facebook.com/{js.get('post_id', js['id'])}"


def fb_multi(paths, caption, publish=True):
    """Several photos in one Page post (FB has no IG-style carousel for organic posts)."""
    if DRY:
        return True, f"[DRY] FB multi-photo {len(paths)}"
    ids = []
    for p in paths:
        ok, js = _fb_photo_upload(p)
        if not ok:
            return False, f"FB photo {os.path.basename(p)}: {js}"
        ids.append(js["id"])
    if not publish:
        for i in ids:
            _fb("DELETE", i)
        return True, f"FB multi-photo test OK: {len(ids)} unpublished photos uploaded and deleted"
    data = {"message": caption}
    for i, pid in enumerate(ids):
        data[f"attached_media[{i}]"] = json.dumps({"media_fbid": pid})
    ok, js = _fb("POST", f"{PAGE_ID}/feed", data=data)
    return (True, f"https://www.facebook.com/{js['id']}") if ok else (False, f"FB multi post: {js}")


def fb_story(path, publish=True):
    """Photo story on the Page."""
    if DRY:
        return True, f"[DRY] FB story {path}"
    ok, js = _fb_photo_upload(path)
    if not ok:
        return False, f"FB story photo: {js}"
    if not publish:
        _fb("DELETE", js["id"])
        return True, "FB story test OK: photo uploaded unpublished and deleted (story not created)"
    ok, st = _fb("POST", f"{PAGE_ID}/photo_stories", data={"photo_id": js["id"]})
    return (True, f"FB story {st.get('post_id', st)}") if ok else (False, f"FB story: {st}")


def fb_thumb(vid, cover):
    """Custom thumbnail for a Page video/reel. Best effort: a failure never stops the post."""
    try:
        with open(cover, "rb") as f:
            img = f.read()  # bytes, so _fb's retries resend the whole file
        ok, js = _fb("POST", f"{vid}/thumbnails", data={"is_preferred": "true"},
                     files={"source": (os.path.basename(cover), img, "image/jpeg")})
        print(f"[FB] thumbnail {'set' if ok else 'failed'}: {js}")
    except Exception as e:
        print(f"[FB] thumbnail failed: {e}")


def fb_reel(path, caption, publish=True, cover=None):
    """Page reel: start -> upload bytes -> (wait) -> finish. Test mode stops before finish."""
    if DRY:
        return True, f"[DRY] FB reel {path}"
    ok, js = _fb("POST", f"{PAGE_ID}/video_reels", data={"upload_phase": "start"})
    if not ok:
        return False, f"FB reel start: {js}"
    vid = js["video_id"]
    up = js.get("upload_url") or f"https://rupload.facebook.com/video-upload/v21.0/{vid}"
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        data = f.read()
    try:
        r = requests.post(up, headers={"Authorization": f"OAuth {page_token()}", "offset": "0",
                                       "file_size": str(size)}, data=data, timeout=300)
    except Exception as e:
        return False, f"FB reel upload: {e}"
    if r.status_code != 200:
        return False, f"FB reel upload {r.status_code}: {r.text[:200]}"
    if cover and os.path.exists(cover) and publish:
        fb_thumb(vid, cover)
    if not publish:
        ok, st = _fb("GET", vid, params={"fields": "status"})
        _fb("DELETE", vid)
        return True, f"FB reel test OK: bytes uploaded (video {vid}, status {st}), not finished, deleted"
    ok, js = _fb("POST", f"{PAGE_ID}/video_reels", data={"upload_phase": "finish", "video_id": vid,
                                                         "video_state": "PUBLISHED", "description": caption})
    if not ok:
        return False, f"FB reel finish: {js}"
    for _ in range(40):
        ok, st = _fb("GET", vid, params={"fields": "status,permalink_url"})
        s = (st.get("status") or {}) if ok else {}
        if s.get("video_status") == "ready" or (s.get("publishing_phase") or {}).get("status") == "complete":
            return True, "https://www.facebook.com" + st.get("permalink_url", f"/{vid}")
        if s.get("video_status") == "error":
            return False, f"FB reel processing: {s}"
        time.sleep(10)
    return True, f"FB reel {vid} submitted (still processing)"


# ---------- gate ----------
def live():
    """Real posting only when config/live_on exists in the repo."""
    return (os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "live_on"))
            and os.environ.get("GITHUB_REF_NAME", "main") == "main")


if __name__ == "__main__":
    # Test: python meta_post.py test <reel.mp4> <story_9x16.jpg> <img1_4x5.jpg> <img2_4x5.jpg> ...  (never publishes)
    if len(sys.argv) < 6 or sys.argv[1] != "test":
        sys.exit("usage: meta_post.py test <reel.mp4> <story.jpg> <img1.jpg> <img2.jpg> ...")
    reel, story, imgs = sys.argv[2], sys.argv[3], sys.argv[4:]
    cap = "Test post (not published) #stockwalo"
    results = {
        "IG image": ig_image(imgs[0], cap, publish=False),
        "IG carousel": ig_carousel(imgs, cap, publish=False),
        "IG story image": ig_story(story, publish=False),
        "IG reel": ig_reel(reel, cap, publish=False),
        "FB photo": fb_photo(imgs[0], cap, publish=False),
        "FB multi-photo": fb_multi(imgs, cap, publish=False),
        "FB story": fb_story(story, publish=False),
        "FB reel": fb_reel(reel, cap, publish=False),
    }
    bad = 0
    for k, (ok, info) in results.items():
        print(f"{'OK  ' if ok else 'FAIL'} {k}: {info}")
        bad += not ok
    sys.exit(1 if bad else 0)
