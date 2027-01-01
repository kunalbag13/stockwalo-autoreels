"""Backup scheduler. GitHub's cron for schedule.yml is often hours late, but the auto-DM job runs for hours,
so every round it calls this: any post whose time has passed today (IST) and that the posted-log does not show
as done gets a workflow_dispatch of schedule.yml. publish.py itself never posts twice.

    python due.py            (needs GITHUB_TOKEN with actions: write)
"""
import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone

import requests

import toonday

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")
IST = timezone(timedelta(hours=5, minutes=30))
SLOTS = [("game", "09:05"), ("carousel", "10:05"), ("rates", "12:35"), ("extra", "17:05"), ("reel", "19:35"), ("story", "20:05")]  # a few min after the crons
LATEST = timedelta(hours=4)          # don't post a slot more than 4 h late
GAP = 25 * 60                        # one dispatch per slot per 25 min (a run takes 2-6 min)
STATE = os.path.join(os.environ.get("RUNNER_TEMP", "/tmp"), "due_state.json")


def git_show(branch, path):
    if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", branch], cwd=HERE, capture_output=True).returncode:
        return None
    r = subprocess.run(["git", "show", f"FETCH_HEAD:{path}"], cwd=HERE, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def queued(day, kind):
    if kind in ("rates", "game"):
        return True
    if kind == "carousel" and toonday.slug_for(day):
        return True
    if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "queue"], cwd=HERE, capture_output=True).returncode:
        return False
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", day + "/"], cwd=HERE,
                        capture_output=True, text=True).stdout
    need = {"carousel": "/carousel/", "reel": f"{day}/reel.mp4", "extra": "/extra/reel.mp4", "story": "story.jpg"}[kind]
    return need in ls


def main():
    now = datetime.now(IST)
    day = now.strftime("%Y-%m-%d")
    log = json.loads(git_show("posted", "log.json") or "{}")
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    for kind, hm in SLOTS:
        at = datetime.strptime(f"{day} {hm}", "%Y-%m-%d %H:%M").replace(tzinfo=IST)
        if not (at <= now <= at + LATEST):
            continue
        if any(k.startswith("Instagram") for k in log.get(f"{day}/{kind}", {})):
            continue
        key = f"{day}/{kind}"
        if time.time() - st.get(key, 0) < GAP or not queued(day, kind):
            continue
        r = requests.post(f"https://api.github.com/repos/{REPO}/actions/workflows/schedule.yml/dispatches",
                          headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
                                   "Accept": "application/vnd.github+json"},
                          json={"ref": "main", "inputs": {"kind": kind, "date": day}}, timeout=30)
        print(f"[DUE] {key} not posted yet: dispatch -> HTTP {r.status_code}")
        st[key] = time.time()
    # lesson site: rebuild once a day after 00:30 IST (site.yml's own cron is unreliable), so today's lesson + PDF is up before the reel
    last = subprocess.run(["git", "log", "-1", "--format=%cI", "FETCH_HEAD"], cwd=HERE, capture_output=True, text=True) \
        if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "gh-pages"], cwd=HERE, capture_output=True).returncode == 0 else None
    built = datetime.fromisoformat(last.stdout.strip()).astimezone(IST).strftime("%Y-%m-%d") if last and last.stdout.strip() else ""
    if built != day and now.hour * 60 + now.minute >= 30 and time.time() - st.get("site/" + day, 0) > GAP:
        r = requests.post(f"https://api.github.com/repos/{REPO}/actions/workflows/site.yml/dispatches",
                          headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"},
                          json={"ref": "main"}, timeout=30)
        print(f"[DUE] lesson site last built {built or '?'}: dispatch -> HTTP {r.status_code}")
        st["site/" + day] = time.time()
    # long YouTube video: one per day after the Gemini TTS quota reset (08:00 UTC); long-video.yml's cron is unreliable
    utc = datetime.now(timezone.utc)
    if utc.hour * 60 + utc.minute >= 8 * 60 + 25 and time.time() - st.get("long/" + utc.strftime("%F"), 0) > 6 * 3600:
        h = {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"}
        api = f"https://api.github.com/repos/{REPO}"
        runs = requests.get(f"{api}/actions/workflows/long-video.yml/runs?per_page=10", headers=h, timeout=30).json().get("workflow_runs", [])
        if not any(r["created_at"][:10] == utc.strftime("%F") and r["event"] in ("schedule", "workflow_dispatch") for r in runs):
            rel = requests.get(f"{api}/releases/tags/long-samples", headers=h, timeout=30).json()
            have = {a["name"] for a in rel.get("assets", [])}
            plan = (git_show("main", "content/long/plan.txt") or "").split()
            nxt = next((n for n in plan if f"{n}.mp4" not in have), None)
            if nxt:
                r = requests.post(f"{api}/actions/workflows/long-video.yml/dispatches", headers=h,
                                  json={"ref": "main", "inputs": {"name": nxt, "publish": "yes"}}, timeout=30)
                print(f"[DUE] long video {nxt}: dispatch -> HTTP {r.status_code}")
        st["long/" + utc.strftime("%F")] = time.time()
    json.dump(st, open(STATE, "w"))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"[DUE] skipped: {e}")
