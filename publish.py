"""Daily publisher. Takes today's approved item from the 'queue' branch and posts it everywhere.

    python publish.py carousel|reel|story|rates|extra|game [YYYY-MM-DD]

Queue layout (branch 'queue', filled by enqueue.py after Kunal's OK):
    <date>/reel.mp4  reel_caption.txt  cover.jpg  story.jpg
    <date>/carousel/slide01.jpg ...    carousel_caption.txt
    <date>/extra/ = a second, one-off reel at 17:00 (same file names as the daily one; caption_link.txt is the text
                    for Facebook, Telegram and YouTube, where a web address in the text can be opened)
A date in content/toon/schedule.json gets its cartoon carousel instead, rendered here (toonday.py); the queue is the fallback.
The daily game story (kind game) is not queued either: game_story.py draws it.
The gold/silver post is not queued: it is rendered live from IBJA rates (rates.py).

Real posting happens ONLY when config/live_on exists; otherwise every platform call is a dry run.
Platforms without secrets (Threads, YouTube) are skipped. A failure on one platform never stops the others.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
IST = timezone(timedelta(hours=5, minutes=30))
REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")


def today():
    return datetime.now(IST).strftime("%Y-%m-%d")


def fetch_queue(date):
    """Files of one day from the 'queue' branch -> local dir (None if nothing queued)."""
    d = tempfile.mkdtemp()
    if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "queue"], cwd=HERE, capture_output=True).returncode:
        return None
    ls = subprocess.run(["git", "ls-tree", "-r", "--name-only", "FETCH_HEAD", date + "/"], cwd=HERE, capture_output=True, text=True).stdout.split()
    for f in ls:
        out = os.path.join(d, os.path.relpath(f, date))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as fh:
            fh.write(subprocess.run(["git", "show", f"FETCH_HEAD:{f}"], cwd=HERE, capture_output=True).stdout)
    return d if ls else None


def read(p, default=""):
    return open(p, encoding="utf-8").read().strip() if os.path.exists(p) else default


# ---------- what was already posted (branch 'posted', log.json) so a late or backup run never posts twice ----------
def load_log():
    if subprocess.run(["git", "fetch", "-q", "--depth=1", "origin", "posted"], cwd=HERE, capture_output=True).returncode:
        return {}
    out = subprocess.run(["git", "show", "FETCH_HEAD:log.json"], cwd=HERE, capture_output=True, text=True)
    return json.loads(out.stdout) if out.returncode == 0 and out.stdout.strip() else {}


def save_log(key, done):
    """Merge {platform: True} for key into log.json on the 'posted' branch (retries if another run pushed first)."""
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        print("[PUBLISH] no GITHUB_TOKEN: posted-log not saved")
        return
    url = f"https://x-access-token:{tok}@github.com/{REPO}"
    for _ in range(4):
        d = tempfile.mkdtemp()
        if subprocess.run(["git", "clone", "-q", "--depth=1", "-b", "posted", url, d], capture_output=True).returncode:
            subprocess.run(["git", "init", "-q", "-b", "posted", d])
        p = os.path.join(d, "log.json")
        log = json.load(open(p)) if os.path.exists(p) else {}
        log.setdefault(key, {}).update(done)
        json.dump(dict(sorted(log.items())[-400:]), open(p, "w"), indent=1)
        g = lambda *a: subprocess.run(["git", "-C", d, *a], capture_output=True)
        g("config", "user.name", "stockwalo-bot"); g("config", "user.email", "actions@users.noreply.github.com")
        g("add", "-A"); g("commit", "-qm", f"posted {key}")
        if g("push", "-q", url, "posted").returncode == 0:
            return
        time.sleep(5)
    print("[PUBLISH] could not save posted-log")


def with_music(kind, date, img, make):
    """Instagram gets a video slide with a royalty-free track (IG API can't add library music to photos).
    Returns the mp4 path, or None (then the plain image is used)."""
    try:
        import musicpost
        name = musicpost.track_for(date, 0 if kind == "carousel" else 3)
        mp3 = musicpost.get_track(name)
        if not mp3:
            return None
        out = os.path.join(tempfile.mkdtemp(), f"{kind}_music.mp4")
        make(musicpost, img, mp3, out)
        print(f"[PUBLISH] music: {musicpost.TRACKS[name][0]}")
        return out if os.path.exists(out) else None
    except Exception as e:
        print(f"[PUBLISH] music skipped: {e}")
        return None


def moving_slides(date, videos):
    """Instagram copies of the animated slides, the day's track running on from one slide to the next."""
    import musicpost
    mp3 = musicpost.get_track(musicpost.track_for(date))
    return musicpost.score(videos, mp3, tempfile.mkdtemp())


def ig_moving(meta_post, items, slides, cap):
    """Animated slides; if Instagram refuses one of them (nothing is published yet then), post the still slides."""
    ok, info = meta_post.ig_carousel(items, cap)
    if not ok and str(info).startswith(("IG carousel item", "hosting failed")):
        print(f"[PUBLISH] animated slides refused ({info}): posting stills")
        return meta_post.ig_carousel(slides, cap)
    return ok, info


def toon(date):
    """Today's cartoon carousel, rendered now. None (then the queue is used) if none is planned or rendering fails."""
    try:
        import toonday
        return toonday.render(date, tempfile.mkdtemp())
    except Exception as e:
        print(f"[PUBLISH] cartoon carousel failed, using the queue: {e}")
        return None


def run_all(steps):
    """steps: list of (name, fn). Returns {name: (ok, info)}."""
    res = {}
    for name, fn in steps:
        try:
            res[name] = fn()
        except Exception as e:
            res[name] = (False, str(e))
        ok, info = res[name] if isinstance(res[name], tuple) else (True, res[name])
        print(f"{'OK  ' if ok else 'FAIL'} {name}: {info}")
    return res


def main(kind, date):
    # Live only on main (where the cron runs); runs from claude/* branches stay dry even with live_on present.
    live = os.path.exists(os.path.join(HERE, "config", "live_on")) and os.environ.get("GITHUB_REF_NAME", "main") == "main"
    if not live:
        os.environ["DRY_RUN"] = "1"  # read by every poster module at import, so set it before importing them
    import meta_post, telegram_post, threads_post, yt_post
    dry = not live
    print(f"[PUBLISH] {kind} for {date} ({'LIVE' if live else 'dry run: config/live_on missing'})")
    tg = (lambda f: (True, "[DRY] telegram")) if dry or not telegram_post.TOKEN else (lambda f: (True, f()))
    has_threads, has_yt = bool(threads_post.TOKEN), bool(os.environ.get("YT_REFRESH_TOKEN"))

    if kind == "rates":
        out = os.path.join(tempfile.mkdtemp(), f"rates_{date}.jpg")
        if subprocess.run([sys.executable, os.path.join(HERE, "rates.py"), out]).returncode:
            print("[PUBLISH] rates missing or not sane today: skipping the gold post")
            return 0
        cap = read(out[:-4] + "_caption.txt")
        mv = with_music("rates", date, out, lambda m, i, a, o: m.cover(i, a, o, dur=8))
        steps = [("Instagram", lambda: meta_post.ig_carousel([mv, out], cap) if mv else meta_post.ig_image(out, cap)),
                 ("Facebook", lambda: meta_post.fb_photo(out, cap)),
                 ("Telegram", lambda: tg(lambda: telegram_post.send("photo", out, cap)))]
        if has_threads:
            steps.append(("Threads", lambda: threads_post.post(cap, image_url=None if dry else (meta_post.host([out]) or {}).get(out))))
        key = f"{date}/rates"
        done = {} if dry else load_log().get(key, {})
        steps = [(n, f) for n, f in steps if not done.get(n)]
        if not steps:
            print("[PUBLISH] gold post already out today")
            return 0
        res = run_all(steps)
        if not dry:
            save_log(key, {n: True for n, r in res.items() if r[0]})
        return 0 if all(r[0] for r in res.values()) else 1

    if kind == "game":
        d = ""
    else:
        d = (toon(date) if kind == "carousel" else None) or fetch_queue(date)
    if d is None:
        print(f"[PUBLISH] nothing queued for {date}: skipping")
        return 0
    if kind == "extra":
        d = os.path.join(d, "extra")
    if kind == "carousel":
        slides = sorted(glob.glob(os.path.join(d, "carousel", "*.jpg")))
        cap = read(os.path.join(d, "carousel_caption.txt"))
        if len(slides) < 2:
            print("[PUBLISH] no carousel today")
            return 0
        videos = [s[:-4] + ".mp4" for s in slides]
        ig_items = None
        if all(os.path.exists(v) for v in videos):
            try:
                ig_items = moving_slides(date, videos)
            except Exception as e:
                print(f"[PUBLISH] animated slides skipped: {e}")
        if not ig_items:
            mv = with_music("carousel", date, slides[0], lambda m, i, a, o: m.cover(i, a, o, dur=7))
            ig_items = ([mv] + slides[1:]) if mv else slides
        steps = [("Instagram", lambda: ig_moving(meta_post, ig_items, slides, cap)),
                 ("Facebook", lambda: meta_post.fb_multi(slides, cap)),
                 ("Telegram", lambda: tg(lambda: telegram_post.album(slides, cap)))]
        if has_threads:
            tcap = read(os.path.join(d, "carousel_caption_threads.txt")) or cap
            steps.append(("Threads", lambda: threads_post.carousel(tcap, [] if dry else list((meta_post.host(slides) or {}).values()))))
    elif kind in ("reel", "extra"):
        reel, cover = os.path.join(d, "reel.mp4"), os.path.join(d, "cover.jpg")
        cap = read(os.path.join(d, "reel_caption.txt"))
        lcap = read(os.path.join(d, "caption_link.txt")) or cap
        if not os.path.exists(reel):
            print("[PUBLISH] no reel today")
            return 0
        has_cover = os.path.exists(cover)
        urls = {} if dry else (meta_post.host([reel, cover] if has_cover else [reel]) or {})
        url, cover_url = urls.get(reel), urls.get(cover)
        steps = [("Instagram", lambda: meta_post.ig_reel(reel, cap, url=url, cover_url=cover_url)),
                 ("Facebook", lambda: meta_post.fb_reel(reel, lcap, cover=cover if has_cover else None)),
                 ("Telegram", lambda: tg(lambda: telegram_post.send("video", reel, lcap, cover if os.path.exists(cover) else None)))]
        if has_yt:
            meta = json.loads(read(os.path.join(d, "reel_meta.json"), "{}") or "{}")
            steps.append(("YouTube", lambda: yt_post.upload(reel, meta.get("title") or cap.split("\n")[0], lcap, meta.get("tags"),
                                                         thumb=cover if has_cover else None)))
        if has_threads:
            tcap = read(os.path.join(d, "reel_caption_threads.txt")) or cap
            steps.append(("Threads", lambda: threads_post.post(tcap, video_url=url)))
    elif kind == "story":
        st = os.path.join(d, "story.jpg")
        if not os.path.exists(st):
            print("[PUBLISH] no story today")
            return 0
        steps = [("Instagram story", lambda: meta_post.ig_story(st)),
                 ("Facebook story", lambda: meta_post.fb_story(st))]
    elif kind == "game":
        import game_story
        st = game_story.make(os.path.join(tempfile.mkdtemp(), f"game_{date}.jpg"), date)
        steps = [("Instagram story", lambda: meta_post.ig_story(st)),
                 ("Facebook story", lambda: meta_post.fb_story(st))]
    else:
        sys.exit(f"unknown kind {kind}")
    key = f"{date}/{kind}"
    done = {} if dry else load_log().get(key, {})
    if done:
        print(f"[PUBLISH] already posted earlier today on: {', '.join(done)}")
    steps = [(n, f) for n, f in steps if not done.get(n)]
    if not steps:
        print("[PUBLISH] everything already posted: nothing to do")
        return 0
    res = run_all(steps)
    if not dry:
        save_log(key, {n: True for n, r in res.items() if r[0]})
    if kind == "reel" and res.get("Instagram", (False,))[0]:
        try:  # engagement extras never fail the run
            import engage
            run_all(engage.steps(cap, dry))
        except Exception as e:
            print(f"FAIL engage: {e}")
    return 0 if all(r[0] for r in res.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else today()))
