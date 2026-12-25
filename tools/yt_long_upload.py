"""Upload a finished long video (16:9) to YouTube with title, description, tags and custom thumbnail.
Usage: python tools/yt_long_upload.py <video.mp4> <meta.txt> <thumb.jpg> [publishAt ISO-UTC]
meta.txt: first line = title, then description; a line starting 'Tags:' gives tags (lines 'Title:' ignored).
With publishAt the video is uploaded private and YouTube publishes it at that time.
"""
import json
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from yt_post import access_token  # noqa: E402


def parse(meta):
    lines = open(meta, encoding="utf-8").read().splitlines()
    tags, body = [], []
    for ln in lines:
        if ln.startswith("Tags:"):
            tags = [t.strip() for t in ln[5:].split(",") if t.strip()]
        elif ln.startswith("Title:"):
            continue
        else:
            body.append(ln)
    while body and not body[0].strip():
        body.pop(0)
    title = body.pop(0).strip()
    return title, "\n".join(body).strip(), tags


def main(video, meta, thumb, publish_at=None):
    title, desc, tags = parse(meta)
    tok, info = access_token()
    if not tok:
        sys.exit(f"token: {info}")
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    body = {"snippet": {"title": title[:100], "description": desc[:4900], "tags": tags, "categoryId": "27",
                        "defaultLanguage": "hi", "defaultAudioLanguage": "hi"}, "status": status}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                               "X-Upload-Content-Type": "video/mp4",
                               "X-Upload-Content-Length": str(os.path.getsize(video))},
                      data=json.dumps(body), timeout=60)
    if r.status_code != 200:
        sys.exit(f"start {r.status_code}: {r.text[:400]}")
    with open(video, "rb") as f:
        u = requests.put(r.headers["Location"], headers={"Content-Type": "video/mp4"}, data=f, timeout=1800)
    js = u.json()
    if u.status_code not in (200, 201):
        sys.exit(f"upload {u.status_code}: {str(js)[:400]}")
    vid = js["id"]
    print(f"OK video https://youtu.be/{vid} status={js.get('status', {})}")
    with open(thumb, "rb") as f:
        t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"}, data=f, timeout=120)
    print("thumbnail", t.status_code, t.text[:300])
    return vid, t.status_code == 200


if __name__ == "__main__":
    main(*sys.argv[1:5])
