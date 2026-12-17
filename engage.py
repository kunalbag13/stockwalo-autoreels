"""After the daily reel: Telegram quiz poll + first comment (the day's question) on the Instagram reel.

The day number is read from the reel caption ("Day NN of 30"); question and options come from tools/captions_v2.META.
Nothing here can stop the reel itself: every step only reports OK/FAIL.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def day_question(caption):
    m = re.search(r"Day (\d{1,2}) of 30", caption or "")
    if not m:
        return None
    sys.path.insert(0, os.path.join(HERE, "tools"))
    from captions_v2 import META
    n = int(m.group(1))
    _, _, q, opts, _ = META.get(n, (None,) * 5)
    if not q or not opts:
        return None
    return n, q, [o.strip() for o in opts.split("|") if o.strip()][:10]


def telegram_poll(q, options):
    import telegram_post as tp
    if len(options) < 2:
        return False, "poll needs 2+ options"
    res = tp.call("sendPoll", data={"chat_id": tp.CHAN, "question": q[:300], "is_anonymous": "true",
                                    "options": json.dumps([{"text": o[:100]} for o in options])})
    return True, f"poll message {res['message_id']}"


def ig_first_comment(q, options):
    from ig_post import _call, ig_user_id
    igid = ig_user_id()
    ok, js = _call("GET", f"{igid}/media", params={"fields": "id,media_product_type,timestamp", "limit": 3})
    if not ok:
        return False, f"media list: {js}"
    reel = next((m for m in js.get("data", []) if m.get("media_product_type") == "REELS"), None)
    if not reel:
        return False, "no recent reel found"
    msg = f"💬 {q}\n👉 {' | '.join(options)}\nApna jawab comment me likho 👇"
    ok, c = _call("POST", f"{reel['id']}/comments", data={"message": msg})
    return (True, f"comment {c.get('id')} on {reel['id']}") if ok else (False, f"comment: {c}")


def steps(caption, dry):
    dq = day_question(caption)
    if not dq:
        return []
    n, q, opts = dq
    if dry:
        return [("Telegram poll", lambda: (True, f"[DRY] poll day {n}: {q} {opts}")),
                ("IG first comment", lambda: (True, f"[DRY] comment day {n}: {q}"))]
    out = [("IG first comment", lambda: ig_first_comment(q, opts))]
    if os.environ.get("TELEGRAM_BOT_TOKEN"):
        out.insert(0, ("Telegram poll", lambda: telegram_poll(q, opts)))
    return out


if __name__ == "__main__":
    cap = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else "Day 05 of 30"
    print(day_question(cap))
