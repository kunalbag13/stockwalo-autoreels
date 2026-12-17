"""Set custom thumbnails. Usage: python tools/yt_thumb.py <videoId>=<thumb.jpg> ... (needs a phone-verified channel)."""
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from yt_post import access_token  # noqa: E402

tok, info = access_token()
if not tok:
    sys.exit(f"token: {info}")
for arg in sys.argv[1:]:
    vid, path = arg.split("=", 1)
    with open(path, "rb") as f:
        t = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"}, data=f, timeout=120)
    print(vid, t.status_code, t.text[:300])
