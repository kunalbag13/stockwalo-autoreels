"""One-off: set the Stockwalo YouTube channel banner via the Data API (channelBanners.insert + channels.update).
Profile picture can't be set through the API; that is done in YouTube Studio."""
import json
import sys

import requests

from yt_post import access_token

API = "https://www.googleapis.com/youtube/v3"


def main(path="assets/yt_banner.jpg"):
    tok, info = access_token()
    if not tok:
        sys.exit(f"token: {info}")
    h = {"Authorization": f"Bearer {tok}"}
    with open(path, "rb") as f:
        r = requests.post("https://www.googleapis.com/upload/youtube/v3/channelBanners/insert",
                          headers={**h, "Content-Type": "image/jpeg"}, data=f, timeout=120)
    if r.status_code != 200:
        sys.exit(f"banner upload {r.status_code}: {r.text[:400]}")
    url = r.json()["url"]
    ch = requests.get(f"{API}/channels?part=brandingSettings&mine=true", headers=h, timeout=60).json()["items"][0]
    bs = ch.get("brandingSettings", {})
    bs.setdefault("image", {})["bannerExternalUrl"] = url
    u = requests.put(f"{API}/channels?part=brandingSettings", headers={**h, "Content-Type": "application/json"},
                     data=json.dumps({"id": ch["id"], "brandingSettings": {"channel": bs.get("channel", {}),
                                                                         "image": bs["image"]}}), timeout=60)
    if u.status_code != 200:
        sys.exit(f"channel update {u.status_code}: {u.text[:400]}")
    print("Banner set on channel", ch["id"])


if __name__ == "__main__":
    main(*sys.argv[1:])
