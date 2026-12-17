"""Threads posting (graph.threads.net). Secret THREADS_TOKEN = long-lived Threads user token (60 days,
refreshed by refresh()). Media must be at a public URL (meta_post.host).
Every function returns (ok, info) and never raises.
"""
import os
import sys
import time

import requests

API = "https://graph.threads.net/v1.0"
TOKEN = os.environ.get("THREADS_TOKEN", "").strip()
DRY = os.environ.get("DRY_RUN", "").lower() in ("1", "true", "yes")


def _call(method, path, **params):
    params["access_token"] = TOKEN
    last = ""
    for _ in range(3):
        try:
            r = requests.request(method, f"{API}/{path}", params=params, timeout=90)
            js = r.json() if r.content else {}
        except Exception as e:
            last = str(e)
            time.sleep(5)
            continue
        if r.status_code == 200 and "error" not in js:
            return True, js
        err = js.get("error", {}) if isinstance(js, dict) else {}
        last = f"{r.status_code} {err.get('message', r.text[:200])} {err.get('error_user_msg', '')}".strip()
        if r.status_code >= 500:
            time.sleep(8)
            continue
        break
    return False, last


def _wait(cid, tries=40):
    for _ in range(tries):
        ok, st = _call("GET", cid, fields="status,error_message")
        if ok and st.get("status") == "FINISHED":
            return True, ""
        if ok and st.get("status") in ("ERROR", "EXPIRED"):
            return False, st.get("error_message", st.get("status"))
        time.sleep(6)
    return False, "timeout"


def _publish(cid, publish):
    ok, why = _wait(cid)
    if not ok:
        return False, f"Threads processing: {why}"
    if not publish:
        return True, f"Threads test OK: container {cid} FINISHED (not published)"
    ok, js = _call("POST", "me/threads_publish", creation_id=cid)
    if not ok:
        return False, f"Threads publish: {js}"
    ok, pl = _call("GET", js["id"], fields="permalink")
    return True, pl.get("permalink") if ok else js["id"]


def post(text, image_url=None, video_url=None, publish=True):
    if DRY:
        return True, f"[DRY] Threads {text[:40]}"
    if not TOKEN:
        return False, "THREADS_TOKEN not set"
    p = {"text": text[:500]}
    if video_url:
        p.update(media_type="VIDEO", video_url=video_url)
    elif image_url:
        p.update(media_type="IMAGE", image_url=image_url)
    else:
        p.update(media_type="TEXT")
    ok, js = _call("POST", "me/threads", **p)
    return _publish(js["id"], publish) if ok else (False, f"Threads container: {js}")


def carousel(text, image_urls, publish=True):
    if DRY:
        return True, "[DRY] Threads carousel"
    kids = []
    for u in image_urls[:20]:
        ok, js = _call("POST", "me/threads", media_type="IMAGE", image_url=u, is_carousel_item="true")
        if not ok:
            return False, f"Threads item: {js}"
        kids.append(js["id"])
    for k in kids:  # the carousel container is refused ("Invalid parameter") while items are still processing
        ok, why = _wait(k)
        if not ok:
            return False, f"Threads item processing: {why}"
    ok, js = _call("POST", "me/threads", media_type="CAROUSEL", children=",".join(kids), text=text[:500])
    return _publish(js["id"], publish) if ok else (False, f"Threads carousel: {js}")


def refresh():
    """Extend the 60-day token. Prints the new token's expiry; the new token itself must be saved as the secret."""
    ok, js = _call("GET", "refresh_access_token", grant_type="th_refresh_token")
    return ok, js


def check():
    ok, me = _call("GET", "me", fields="id,username")
    return f"Threads me: {me}"


if __name__ == "__main__":
    print(check() if len(sys.argv) < 2 else post(" ".join(sys.argv[1:]), publish=False))
