"""Telegram channel posting via the Bot API (secrets TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL).

python telegram_post.py check                       -> bot + channel + admin rights, posts nothing
python telegram_post.py video FILE "caption" [cover] -> sends a video
python telegram_post.py photo FILE "caption"        -> sends a photo
python telegram_post.py document FILE "caption"     -> sends a file (PDF)
"""
import os
import sys

import requests

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
CHAN = os.environ.get("TELEGRAM_CHANNEL", "").strip()
API = f"https://api.telegram.org/bot{TOKEN}/"


def call(method, **kw):
    r = requests.post(API + method, timeout=120, **kw)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(f"{method}: {j.get('description')}")
    return j["result"]


def check():
    if not TOKEN or not CHAN:
        print("[TG] missing secret:", "TELEGRAM_BOT_TOKEN" if not TOKEN else "", "TELEGRAM_CHANNEL" if not CHAN else "")
        return False
    me = call("getMe")
    print(f"[TG] bot ok: @{me['username']}")
    chat = call("getChat", data={"chat_id": CHAN})
    print(f"[TG] channel ok: {chat.get('title')} ({chat.get('type')}, @{chat.get('username')})")
    m = call("getChatMember", data={"chat_id": CHAN, "user_id": me["id"]})
    can = m.get("can_post_messages")
    print(f"[TG] bot status in channel: {m.get('status')}, can_post_messages={can}")
    return m.get("status") == "administrator" and can is not False


def send(kind, path, caption="", cover=None):
    field = {"video": "video", "photo": "photo", "document": "document"}[kind]
    files = {field: open(path, "rb")}
    data = {"chat_id": CHAN, "caption": caption[:1024]}
    if kind == "video":
        data["supports_streaming"] = "true"
        if cover:
            files["thumbnail"] = open(cover, "rb")
    res = call("send" + kind.capitalize(), data=data, files=files)
    print(f"[TG] posted {kind}: message {res['message_id']}")
    return res


def album(paths, caption=""):
    """Up to 10 photos as one album (carousel)."""
    import json
    files, media = {}, []
    for i, p in enumerate(paths[:10]):
        files[f"f{i}"] = open(p, "rb")
        media.append({"type": "photo", "media": f"attach://f{i}", **({"caption": caption[:1024]} if i == 0 else {})})
    res = call("sendMediaGroup", data={"chat_id": CHAN, "media": json.dumps(media)}, files=files)
    print(f"[TG] posted album of {len(res)}")
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "check":
        sys.exit(0 if check() else 1)
    send(a[0], a[1], a[2] if len(a) > 2 else "", a[3] if len(a) > 3 else None)
