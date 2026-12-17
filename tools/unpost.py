"""One-off: remove the Day 01 reel that a late cron posted early (18 Dec 00:18 IST), so the 19:30 IST run posts it again.
Kunal chose 'Delete karke 7:30 PM pe dobara' on 18 Dec."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import ig_post, meta_post, threads_post, telegram_post  # noqa: E402

IG_MEDIA = "18141692539730407"
FB_VIDEO = "30079771488375815"
TG_MSGS = [890, 891]  # reel + quiz poll
THREADS_CODE = "DhD3PfSA0Wn"
KEY = "2026-12-18/reel"
bad = 0

ok, js = ig_post._call("DELETE", IG_MEDIA)
print("IG delete:", ok, js); bad += not ok
ok, js = meta_post._fb("DELETE", FB_VIDEO)
print("FB delete:", ok, js); bad += not ok
for m in TG_MSGS:
    try:
        print("TG delete", m, telegram_post.call("deleteMessage", data={"chat_id": telegram_post.CHAN, "message_id": m}))
    except Exception as e:
        print("TG delete", m, "FAILED", e); bad += 1
ok, js = threads_post._call("GET", "me/threads", fields="id,permalink", limit=10)
tid = next((x["id"] for x in (js.get("data", []) if ok else []) if THREADS_CODE in x.get("permalink", "")), None)
print("Threads id:", tid)
if tid:
    ok, js = threads_post._call("DELETE", tid)
    print("Threads delete:", ok, js); bad += not ok
else:
    bad += 1

# posted-log: drop the key so tonight's reel slot posts again
tok = os.environ["GITHUB_TOKEN"]; repo = os.environ["GITHUB_REPOSITORY"]
url = f"https://x-access-token:{tok}@github.com/{repo}.git"
d = tempfile.mkdtemp()
subprocess.run(["git", "clone", "-q", "--depth=1", "-b", "posted", url, d], check=True)
p = os.path.join(d, "log.json"); log = json.load(open(p))
print("log before:", log.pop(KEY, None))
json.dump(log, open(p, "w"), indent=1)
g = lambda *a: subprocess.run(["git", "-C", d, *a], check=True)
g("config", "user.name", "bot"); g("config", "user.email", "bot@users.noreply.github.com")
g("commit", "-qam", f"unpost {KEY} (late cron)"); g("push", "-q", url, "posted")
print("log key removed")
sys.exit(1 if bad else 0)
