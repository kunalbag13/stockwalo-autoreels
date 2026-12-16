"""Put approved content into the 'queue' branch for a date (run only after Kunal's OK).

    python enqueue.py <date> [--reel DIR/series_dayNN.mp4] [--carousel DIR_WITH_SLIDES NAME]

Reel: copies the mp4, its _caption.txt, _cover.jpg and _story.jpg. Carousel: copies NAME_slide*.jpg + NAME_caption.txt.
Keeps everything already queued for other dates.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")
HERE = os.path.dirname(os.path.abspath(__file__))


def write_captions(day, ep=None, car=None):
    """Caption v2 from the content JSONs: IG/FB/Telegram caption, a short Threads text and the YouTube title/tags."""
    w = lambda name, txt: open(os.path.join(day, name), "w", encoding="utf-8").write(txt)
    if ep and os.path.exists(os.path.join(HERE, "content", "series30", f"{ep}.json")):
        e = json.load(open(os.path.join(HERE, "content", "series30", f"{ep}.json"), encoding="utf-8"))
        w("reel_caption.txt", e["caption"])
        if e.get("caption_threads"):
            w("reel_caption_threads.txt", e["caption_threads"])
        if e.get("yt"):
            w("reel_meta.json", json.dumps(e["yt"], ensure_ascii=False))
    if car and os.path.exists(os.path.join(HERE, "content", "carousels", f"{car}.json")):
        c = json.load(open(os.path.join(HERE, "content", "carousels", f"{car}.json"), encoding="utf-8"))
        w("carousel_caption.txt", c["caption"])
        if c.get("caption_threads"):
            w("carousel_caption_threads.txt", c["caption_threads"])


def main(a):
    date = a[0]
    tok = os.environ.get("GITHUB_TOKEN")
    url = f"https://x-access-token:{tok}@github.com/{REPO}" if tok else f"https://github.com/{REPO}"
    d = tempfile.mkdtemp()
    if subprocess.run(["git", "clone", "-q", "-b", "queue", "--depth=1", url, d], capture_output=True).returncode:
        subprocess.run(["git", "init", "-q", "-b", "queue", d], check=True)
    run = lambda *x: subprocess.run(x, cwd=d, check=True)
    day = os.path.join(d, date)
    os.makedirs(day, exist_ok=True)
    if "--reel" in a:
        mp4 = a[a.index("--reel") + 1]
        base = mp4[:-4]
        shutil.copy(mp4, os.path.join(day, "reel.mp4"))
        for suf, name in (("_caption.txt", "reel_caption.txt"), ("_cover.jpg", "cover.jpg"), ("_story.jpg", "story.jpg"), ("_meta.json", "reel_meta.json")):
            if os.path.exists(base + suf):
                shutil.copy(base + suf, os.path.join(day, name))
    if "--carousel" in a:
        i = a.index("--carousel")
        src, name = a[i + 1], a[i + 2]
        cd = os.path.join(day, "carousel")
        shutil.rmtree(cd, ignore_errors=True)
        os.makedirs(cd)
        for f in sorted(glob.glob(os.path.join(src, f"{name}_slide*.jpg"))):
            shutil.copy(f, os.path.join(cd, os.path.basename(f).split("_slide")[-1].join(["slide", ""])))
        if os.path.exists(os.path.join(src, f"{name}_caption.txt")):
            shutil.copy(os.path.join(src, f"{name}_caption.txt"), os.path.join(day, "carousel_caption.txt"))
    if "--captions" in a:  # caption-only refresh: --captions <episode or -> <carousel or ->
        i = a.index("--captions")
        ep, car = (None if x == "-" else x for x in a[i + 1:i + 3])
        write_captions(day, ep, car)
    elif "--reel" in a or "--carousel" in a:
        ep = os.path.basename(a[a.index("--reel") + 1])[7:-4] if "--reel" in a else None
        write_captions(day, ep, a[a.index("--carousel") + 2] if "--carousel" in a else None)
    run("git", "config", "user.name", "stockwalo-bot")
    run("git", "config", "user.email", "actions@users.noreply.github.com")
    run("git", "add", "-A")
    subprocess.run(["git", "commit", "-qm", f"queue {date}"], cwd=d)
    run("git", "push", "-q", url, "queue")
    print("[QUEUE]", date, sorted(os.listdir(day)))


if __name__ == "__main__":
    main(sys.argv[1:])
