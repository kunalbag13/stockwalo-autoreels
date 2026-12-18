"""Instagram Reel publishing for Stockwalo (Graph API, system-user token).

Upload path 1 (default): resumable upload, the MP4 bytes go straight from GitHub Actions to Meta.
                         No website or public URL needed.
Upload path 2 (fallback): video_url = public URL (GitHub Pages of this repo), used only if path 1 is refused.
Every function returns (ok, info) and never raises.
"""
import os
import re
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"
TOKEN = os.environ.get("IG_TOKEN", "").strip()
IG_ID = os.environ.get("IG_USER_ID", "").strip()
DRY = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")
TAG_RE = re.compile(r"(?<!\w)#[A-Za-z]\w*")


def cap_tags(caption, limit=5):
    """Keep only the first 5 hashtags (Instagram limit since Dec 2025). Same as MegaNaukri meta_post.cap_tags."""
    seen = 0

    def keep(m):
        nonlocal seen
        seen += 1
        return m.group(0) if seen <= limit else ""
    out = TAG_RE.sub(keep, caption)
    out = re.sub(r"[ \t]{2,}", " ", out)
    return re.sub(r"\n{3,}", "\n\n", out).strip()


def _call(method, path, **kw):
    kw.setdefault("timeout", 90)
    params = kw.pop("params", {})
    params["access_token"] = TOKEN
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


def ig_user_id():
    """IG_USER_ID secret, else found from the Facebook Page the token can see."""
    global IG_ID
    if IG_ID:
        return IG_ID
    if not TOKEN:
        return None
    ok, js = _call("GET", "me/accounts", params={"fields": "name,instagram_business_account{id,username}"})
    if ok:
        for pg in js.get("data", []):
            iba = pg.get("instagram_business_account") or {}
            if iba.get("username", "").lower() == os.environ.get("IG_USERNAME", "stockwalo").lower():
                IG_ID = iba["id"]
                return IG_ID
    print(f"[IG] could not find the Instagram account id: {js}")
    return None


def _wait(cid, tries=45):
    for _ in range(tries):
        ok, st = _call("GET", cid, params={"fields": "status_code,status"})
        if ok and st.get("status_code") == "FINISHED":
            return True, ""
        if ok and st.get("status_code") == "ERROR":
            return False, st.get("status", "ERROR")
        time.sleep(6)
    return False, "timeout"


def _container_resumable(igid, path, caption, cover_url=None):
    data = {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true"}
    if cover_url:
        data["cover_url"] = cover_url
    else:
        data["thumb_offset"] = "1200"
    ok, js = _call("POST", f"{igid}/media", data=data)
    if not ok:
        return False, f"resumable container: {js}"
    cid = js["id"]
    uri = js.get("uri") or f"https://rupload.facebook.com/ig-api-upload/v21.0/{cid}"
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        data = f.read()
    try:
        r = requests.post(uri, headers={"Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size),
                                        "Content-Type": "application/octet-stream"},
                          data=data, timeout=300)
    except Exception as e:
        return False, f"upload: {e}"
    if r.status_code != 200:
        return False, f"upload {r.status_code}: {r.text[:200]}"
    return True, cid


def public_url_for(path):
    """Fallback host: push the MP4 to the public 'media' branch and return its raw URL.
    Needs GITHUB_TOKEN + GITHUB_REPOSITORY (set in the workflow). Returns None if not possible."""
    import subprocess
    import tempfile
    tok, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
    if not tok or not repo:
        return None
    name = os.path.basename(path)
    d = tempfile.mkdtemp()
    try:
        run = lambda *a: subprocess.run(a, cwd=d, check=True, capture_output=True)
        run("git", "init", "-q", "-b", "media")
        run("git", "config", "user.name", "stockwalo-bot")
        run("git", "config", "user.email", "actions@users.noreply.github.com")
        import shutil
        shutil.copy(path, os.path.join(d, name))
        run("git", "add", name)
        run("git", "commit", "-qm", f"media {name}")
        run("git", "push", "-qf", f"https://x-access-token:{tok}@github.com/{repo}", "media")
    except Exception as e:
        print(f"[IG] media branch push failed: {e}")
        return None
    time.sleep(15)
    return f"https://raw.githubusercontent.com/{repo}/media/{name}"


def _container_url(igid, url, caption, cover_url=None):
    data = {"media_type": "REELS", "video_url": url, "caption": caption, "share_to_feed": "true"}
    if cover_url:  # custom cover image (grid + reels tab); without it IG takes the frame at thumb_offset
        data["cover_url"] = cover_url
    else:
        data["thumb_offset"] = "1200"
    ok, js = _call("POST", f"{igid}/media", data=data)
    return (True, js["id"]) if ok else (False, f"url container: {js}")


def post_reel(path, caption, public_url=None, publish=True, cover_url=None):
    """publish=False = safe test: upload + processing check, nothing appears on the page."""
    caption = cap_tags(caption)
    if DRY:
        print(f"[DRY RUN][IG] REEL {path}\n{caption}\n")
        return True, "dry"
    if not TOKEN:
        return False, "IG_TOKEN not set"
    igid = ig_user_id()
    if not igid:
        return False, "no Instagram account id"
    if public_url:  # resumable upload keeps failing with ProcessingFailedError (Dec 2026), so a URL goes first
        ok, cid, how = False, "skipped", "resumable"
    else:
        ok, cid = _container_resumable(igid, path, caption, cover_url)
        how = "resumable"
    if not ok and not public_url:
        print(f"[IG] resumable failed ({cid}), hosting the MP4 on the public 'media' branch")
        public_url = public_url_for(path)
    if not ok and public_url:
        print(f"[IG] using public URL ({cid})")
        ok, cid = _container_url(igid, public_url, caption, cover_url)
        how = "url"
    if not ok:
        if cover_url:  # never lose a post because of the cover: retry once with the default frame
            print(f"[IG] container with cover failed ({cid}), retrying without cover")
            return post_reel(path, caption, public_url=public_url, publish=publish)
        return False, cid
    ok, why = _wait(cid)
    if not ok:
        if cover_url:
            print(f"[IG] processing with cover failed ({why}), retrying without cover")
            return post_reel(path, caption, public_url=public_url, publish=publish)
        return False, f"processing ({how}): {why}"
    if not publish:
        return True, f"test OK via {how}: container {cid} FINISHED (not published)"
    ok, pub = _call("POST", f"{igid}/media_publish", data={"creation_id": cid})
    if not ok:
        return False, f"publish: {pub}"
    mid = pub.get("id")
    ok, pl = _call("GET", mid, params={"fields": "permalink"})
    return True, (pl.get("permalink") if ok else mid)


def check_token():
    """Token test without posting: who am I, which page, which IG account."""
    if not TOKEN:
        return "IG_TOKEN not set"
    ok, me = _call("GET", "me", params={"fields": "id,name"})
    ok2, acc = _call("GET", "me/accounts", params={"fields": "name,id,instagram_business_account{id,username}"})
    return f"me: {me}\naccounts: {acc}\nIG id used: {ig_user_id()}"
