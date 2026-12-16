"""Carousel cheat-sheet for a series day: content/series30/carousel/dayNN.json -> slide JPGs (1080x1350) + caption.

Slide chart can be "@cover" (reuse the episode cover chart) or a chart dict whose "data" names a dataset in the episode json.
Usage: python carousel.py day04 [out_dir]
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SER = os.path.join(HERE, "content", "series30")


def _chart(ch, ep):
    if ch == "@cover":
        ch = (ep.get("cover") or {}).get("chart")
    if not ch:
        return None
    if isinstance(ch.get("data"), str):
        ch = dict(ch, data=ep["data"][ch["data"]])
    return ch


def build_tips(name, out_dir):
    """Carousel v2 ("kaam ki cheez"): content/carousels/<name>.json rendered with the Tips still."""
    car = json.load(open(os.path.join(HERE, "content", "carousels", f"{name}.json"), encoding="utf-8"))
    os.makedirs(out_dir, exist_ok=True)
    extra = [f"--browser-executable={os.environ['CHROME_PATH']}"] if os.environ.get("CHROME_PATH") else []
    outs, num, n = [], 0, len(car["slides"])
    for i, s in enumerate(car["slides"]):
        num += s["kind"] == "item"
        props = dict(s, idx=i, of=n, num=num)
        p = os.path.join(tempfile.mkdtemp(), "slide.json")
        json.dump(props, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        out = os.path.abspath(os.path.join(out_dir, f"{name}_slide{i + 1:02d}.jpg"))
        subprocess.run(["npx", "remotion", "still", "src/index.ts", car.get("template", "Tips"), out, f"--props={p}", "--log=error",
                        "--image-format=jpeg", "--jpeg-quality=92"] + extra, cwd=os.path.join(HERE, "remotion"), check=True)
        outs.append(out)
        print("[CAROUSEL]", out)
    with open(os.path.join(out_dir, f"{name}_caption.txt"), "w", encoding="utf-8") as f:
        f.write(car.get("caption", ""))
    return outs, car.get("caption", "")


def build(day, out_dir):
    car = json.load(open(os.path.join(SER, "carousel", f"{day}.json"), encoding="utf-8"))
    ep = json.load(open(os.path.join(SER, f"{car.get('episode', day)}.json"), encoding="utf-8"))
    os.makedirs(out_dir, exist_ok=True)
    slides, n, num = car["slides"], len(car["slides"]), 0
    extra = [f"--browser-executable={os.environ['CHROME_PATH']}"] if os.environ.get("CHROME_PATH") else []
    outs = []
    for i, s in enumerate(slides):
        if s["kind"] == "point":
            num += 1
        props = {"kind": s["kind"], "day": ep["day"], "topic": ep.get("topic", ""), "idx": i, "of": n,
                 "title": s.get("title"), "hook": s.get("hook"), "points": s.get("points"), "num": num,
                 "keyword": s.get("keyword", car.get("keyword")), "remember": s.get("remember"), "chart": _chart(s.get("chart"), ep)}
        p = os.path.join(tempfile.mkdtemp(), "slide.json")
        json.dump(props, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        out = os.path.abspath(os.path.join(out_dir, f"{day}_slide{i + 1:02d}.jpg"))
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "Slide", out, f"--props={p}", "--log=error",
                        "--image-format=jpeg", "--jpeg-quality=92"] + extra, cwd=os.path.join(HERE, "remotion"), check=True)
        outs.append(out)
        print("[CAROUSEL]", out)
    with open(os.path.join(out_dir, f"{day}_caption.txt"), "w", encoding="utf-8") as f:
        f.write(car.get("caption", ""))
    return outs, car.get("caption", "")


if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "out_carousel"
    if os.path.exists(os.path.join(HERE, "content", "carousels", f"{name}.json")):
        build_tips(name, out)
    else:
        build(name, out)
