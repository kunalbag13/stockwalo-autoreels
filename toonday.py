"""Cartoon carousel of the day: content/toon/schedule.json says which one goes out on which date.

    python toonday.py YYYY-MM-DD <outdir>            # render that day's slides (jpg + silent looping mp4) and captions
    python toonday.py plan YYYY-MM-DD                # rewrite schedule.json: one carousel a day from this date

Rendered on the runner from the approved text in content/toon (about 20 s), so no big files sit in the repo.
Needs node, ffmpeg, Chrome and `npm ci` in toon/ (schedule.yml does this for the carousel run).
"""
import json
import os
import subprocess
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "content", "toon")
PLAN = os.path.join(DIR, "schedule.json")
FIXED = {"newyear": "01-01", "patang": "01-14", "budgetday": "02-01", "breakupshare": "02-14", "holirang": "03-22"}  # Holi 2027
LAST = "centurylast"


def load():
    return {c["slug"]: c for c in json.load(open(os.path.join(DIR, "toon.json"), encoding="utf-8"))}


def slug_for(day):
    return json.load(open(PLAN)).get(day) if os.path.exists(PLAN) else None


def render(day, out):
    """Render the day's carousel in the queue layout (carousel/slideNN.jpg|mp4 + captions). None if that date has none."""
    slug = slug_for(day)
    if not slug:
        return None
    car = load()[slug]
    subprocess.run(["node", os.path.join(HERE, "toon", "render.js"), os.path.join(DIR, "toon.json"), out, "--only", slug],
                   check=True, timeout=600)
    os.rename(os.path.join(out, slug), os.path.join(out, "carousel"))
    have = os.listdir(os.path.join(out, "carousel"))
    if len(have) != 2 * len(car["slides"]):
        raise RuntimeError(f"{slug}: expected {len(car['slides'])} slides, got files {sorted(have)}")
    for key, name in (("caption", "carousel_caption.txt"), ("caption_threads", "carousel_caption_threads.txt")):
        with open(os.path.join(out, name), "w", encoding="utf-8") as f:
            f.write(car[key])
    print(f"[TOON] {day}: {slug}, {len(car['slides'])} slides")
    return out


def plan(start):
    cars = load()
    first = date.fromisoformat(start)
    days = [(first + timedelta(days=i)).isoformat() for i in range(len(cars))]
    out = {d: s for s, md in FIXED.items() for d in days if d[5:] == md}
    out[days[-1]] = LAST
    rest = [s for s in cars if s not in out.values()]
    theme = lambda s: cars[s]["theme"] if s else None
    for i, d in enumerate(days):
        if d in out:
            continue
        near = {theme(out.get(days[i - 1])) if i else None, theme(out.get(days[i + 1])) if i + 1 < len(days) else None}
        pick = next((s for s in rest if theme(s) not in near), rest[0])  # neighbours never share a page colour
        rest.remove(pick)
        out[d] = pick
    with open(PLAN, "w") as f:
        json.dump(dict(sorted(out.items())), f, indent=1)
    print(f"[TOON] {len(out)} days: {days[0]} to {days[-1]}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    if sys.argv[1] == "plan":
        plan(sys.argv[2])
    elif not render(sys.argv[1], sys.argv[2]):
        sys.exit(f"no carousel planned for {sys.argv[1]}")
