"""Paper-style "hand-drawn" pattern reel (sample, posts nothing).

Notebook paper, marker candles that draw themselves, text that writes left to right.
    python tools/paper_reel.py content/paper/candles6.json out.mp4 [music.mp3]
Fonts: Kalam + Permanent Marker (Google Fonts, OFL/Apache) in --fonts dir (default assets/fonts).
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
INK = (32, 34, 44, 255)
GREEN = (28, 150, 78, 255)
RED = (214, 52, 52, 255)
BLUE = (40, 90, 200, 255)
PEN_RED = (220, 40, 40, 255)
GREY = (120, 120, 128, 255)
FONTS = os.environ.get("PAPER_FONTS", "assets/fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def paper():
    rng = np.random.default_rng(7)
    base = np.zeros((H, W, 3), np.uint8)
    base[:] = (246, 241, 229)
    noise = rng.normal(0, 4, (H // 4, W // 4)).astype(np.int16)
    noise = np.kron(noise, np.ones((4, 4), np.int16))
    base = np.clip(base.astype(np.int16) + noise[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(base)
    d = ImageDraw.Draw(im)
    for y in range(260, H - 80, 64):  # ruled lines
        d.line([(0, y), (W, y)], fill=(178, 200, 228), width=2)
    d.line([(96, 0), (96, H)], fill=(232, 150, 150), width=3)  # margin
    # soft vignette
    v = Image.new("L", (W, H), 0)
    ImageDraw.Draw(v).ellipse((-300, -200, W + 300, H + 200), fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (214, 206, 190))
    return Image.composite(im, dark, v)


def wobble(pts, seed, amp=2.2, step=14):
    """Turn a polyline into a hand-drawn one: dense points with small smooth jitter."""
    rnd = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        ph, fr = rnd.random() * 6.28, rnd.uniform(0.6, 1.4)
        for i in range(n):
            t = i / n
            j = amp * math.sin(ph + t * 6.28 * fr)
            nx, ny = -(y1 - y0), (x1 - x0)
            ln = math.hypot(nx, ny) or 1
            out.append((x0 + (x1 - x0) * t + j * nx / ln, y0 + (y1 - y0) * t + j * ny / ln))
    out.append(pts[-1])
    return out


def draw_partial(d, pts, frac, fill, width):
    if frac <= 0:
        return
    n = max(2, int(len(pts) * min(1, frac)))
    d.line(pts[:n], fill=fill, width=width, joint="curve")


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


class Text:
    """Pre-rendered text block, revealed by a left-to-right wipe (looks written)."""

    def __init__(self, lines, fnt, fill, x, y, gap=10, center=True, maxw=W - 140):
        self.img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(self.img)
        cy = y
        self.boxes = []
        for ln in lines:
            for part in wrap(d, ln, fnt, maxw):
                w = d.textlength(part, font=fnt)
                cx = (W - w) / 2 if center else x
                d.text((cx, cy), part, font=fnt, fill=fill)
                b = d.textbbox((cx, cy), part, font=fnt)
                self.boxes.append(b)
                cy = b[3] + gap
        self.bottom = cy

    def paste(self, canvas, frac):
        if frac <= 0:
            return
        total = sum(b[2] - b[0] for b in self.boxes) or 1
        left = frac * total
        for b in self.boxes:
            w = b[2] - b[0]
            if left <= 0:
                break
            cut = int(b[0] + min(w, left)) + 2
            region = (int(max(0, b[0] - 6)), int(max(0, b[1] - 12)), int(min(W, cut)), int(min(H, b[3] + 14)))
            canvas.alpha_composite(self.img.crop(region), region[:2])
            left -= w


def wrap(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def candle_strokes(c, x, cw, ymap, seed):
    o, h, l, cl = c[:4]
    top, bot = ymap(max(o, cl)), ymap(min(o, cl))
    if bot - top < 6:
        top, bot = top - 3, bot + 3
    col = GREEN if cl >= o else RED
    s = []
    s.append((wobble([(x, ymap(h)), (x, top)], seed, 1.2), INK, 6))
    s.append((wobble([(x - cw / 2, top), (x + cw / 2, top), (x + cw / 2, bot), (x - cw / 2, bot), (x - cw / 2, top)], seed + 1, 1.6), INK, 7))
    s.append((wobble([(x, bot), (x, ymap(l))], seed + 2, 1.2), INK, 6))
    return s, (x - cw / 2, top, x + cw / 2, bot), col


def build_chart(sc, region, seed):
    """Returns list of candle drawings: (strokes, body_box, colour, role)."""
    cs = sc["candles"]
    lo = min(c[2] for c in cs)
    hi = max(c[1] for c in cs)
    x0, y0, x1, y1 = region
    pad = (hi - lo) * 0.08

    def ymap(p):
        return y1 - (p - lo + pad) / (hi - lo + 2 * pad) * (y1 - y0)
    n = len(cs)
    step = (x1 - x0) / n
    out = []
    for i, c in enumerate(cs):
        role = c[4] if len(c) > 4 else "ctx"
        cw = step * (0.66 if role == "pat" else 0.5)
        x = x0 + step * (i + 0.5)
        st, box, col = candle_strokes(c, x, cw, ymap, seed + i * 7)
        out.append((st, box, col, role))
    return out, ymap, step


def render(spec, out_path, music=None):
    base = paper().convert("RGBA")
    title_f = font("PermanentMarker-Regular.ttf", 150)
    name_f = font("PermanentMarker-Regular.ttf", 104)
    body_f = font("Kalam-Bold.ttf", 74)
    small_f = font("Kalam-Bold.ttf", 52)
    tag_f = font("Kalam-Regular.ttf", 40)

    hdr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hdr)
    hd.text((130, 120), "@stockwalo", font=tag_f, fill=(90, 90, 100, 255))

    scenes = []
    t = 0.0
    # hook scene: everything visible on the very first frame
    hook = spec["hook"]
    ht = Text(hook["title"], title_f, INK, 0, 260, gap=0)
    hs = Text([hook["sub"]], body_f, PEN_RED, 0, ht.bottom + 30)
    hchart, _, _ = build_chart({"candles": hook["candles"]}, (200, hs.bottom + 110, 880, 1700), 3)
    scenes.append(("hook", t, hook["dur"], dict(t1=ht, t2=hs, chart=hchart)))
    t += hook["dur"]
    for k, p in enumerate(spec["patterns"]):
        nm = Text([f"{k + 1}. {p['name']}"], name_f, INK, 0, 250)
        where = Text([p["where"]], small_f, GREY, 0, nm.bottom + 10)
        chart, ymap, step = build_chart(p, (150, 620, 760, 1330), 100 + k * 31)
        mean = Text(p["meaning"], body_f, INK, 0, 1440, gap=6)
        scenes.append(("pat", t, p["dur"], dict(nm=nm, where=where, chart=chart, mean=mean, next=p.get("next"),
                                                step=step, idx=k, n=len(spec["patterns"]))))
        t += p["dur"]
    end = spec["end"]
    e1 = Text(end["title"], title_f, INK, 0, 420, gap=4)
    e2 = Text(end["lines"], body_f, PEN_RED, 0, e1.bottom + 60, gap=8)
    e3 = Text(end["cta"], body_f, BLUE, 0, e2.bottom + 120, gap=8)
    scenes.append(("end", t, end["dur"], dict(e1=e1, e2=e2, e3=e3)))
    total = t + end["dur"]

    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if music:
        cmd += ["-stream_loop", "-1", "-i", music, "-filter_complex",
                f"[1:a]volume=0.55,afade=t=out:st={total - 1.5:.2f}:d=1.5[a]", "-map", "0:v", "-map", "[a]", "-shortest",
                "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    nf = int(total * FPS)
    for f in range(nf):
        tt = f / FPS
        kind, st, dur, s = next(x for x in scenes if x[1] <= tt < x[1] + x[2]) if tt < total else scenes[-1]
        lt = tt - st
        fr = base.copy()
        fr.alpha_composite(hdr)
        d = ImageDraw.Draw(fr)
        if kind == "hook":
            s["t1"].paste(fr, 1)
            s["t2"].paste(fr, 1)
            draw_chart(fr, d, s["chart"], 99, 0)
            # underline swoosh draws in
            ul = wobble([(220, s["t1"].bottom + 2), (860, s["t1"].bottom - 6)], 11, 3)
            draw_partial(d, ul, ease(lt / 0.8), PEN_RED, 9)
        elif kind == "pat":
            d.text((W - 300, 120), f"PATTERN {s['idx'] + 1}/{s['n']}", font=tag_f, fill=(90, 90, 100, 255))
            s["nm"].paste(fr, ease(lt / 0.7))
            s["where"].paste(fr, ease((lt - 0.5) / 0.6))
            draw_chart(fr, d, s["chart"], lt, 0.6)
            npat = [c for c in s["chart"] if c[3] == "pat"]
            done = 0.6 + 0.18 * (len(s["chart"]) - len(npat)) + 0.45 * len(npat)
            if npat:  # circle around the pattern
                bx0 = min(min(p[0] for p in stp[0]) for c in npat for stp in [c[0][0]]) - s["step"] * 0.6
                bx1 = max(max(p[0] for p in stp[0]) for c in npat for stp in [c[0][0]]) + s["step"] * 0.6
                ys = [p[1] for c in npat for stroke in c[0] for p in stroke[0]]
                by0, by1 = min(ys) - 40, max(ys) + 40
                cx, cy, rx, ry = (bx0 + bx1) / 2, (by0 + by1) / 2, (bx1 - bx0) / 2, (by1 - by0) / 2
                ring = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(-1.9, 4.6, 60)]
                ring = wobble(ring, 5, 2.5, 30)
                draw_partial(d, ring, ease((lt - done) / 0.5), PEN_RED, 8)
                nx = s.get("next")
                if nx and lt > done + 0.5:
                    a = ease((lt - done - 0.5) / 0.5)
                    sx, sy = bx1 + 10, cy
                    ex = sx + 150
                    ey = sy - 170 if nx == "up" else sy + 170 if nx == "down" else sy
                    if nx == "both":
                        for e2 in (sy - 150, sy + 150):
                            draw_partial(d, wobble([(sx, sy), (ex, e2)], 9, 2), a, BLUE, 7)
                        d.text((ex + 10, sy - 70), "?", font=name_f, fill=BLUE) if a >= 1 else None
                    else:
                        arr = wobble([(sx, sy), (ex, ey)], 9, 2)
                        draw_partial(d, arr, a, BLUE, 8)
                        if a >= 1:
                            ang = math.atan2(ey - sy, ex - sx)
                            for da in (2.6, -2.6):
                                d.line([(ex, ey), (ex + 38 * math.cos(ang + da), ey + 38 * math.sin(ang + da))], fill=BLUE, width=8)
                            d.text((sx + 10, sy + (30 if nx == "up" else -95)), "aksar", font=small_f, fill=BLUE)
            s["mean"].paste(fr, ease((lt - done - 0.2) / 1.3))
        else:
            s["e1"].paste(fr, ease(lt / 0.7))
            s["e2"].paste(fr, ease((lt - 0.6) / 1.0))
            s["e3"].paste(fr, ease((lt - 1.7) / 0.9))
        ff.stdin.write(fr.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    return total


def draw_chart(fr, d, chart, lt, start):
    t = start
    for strokes, box, col, role in chart:
        dur = 0.45 if role == "pat" else 0.18
        a = (lt - t) / dur
        if a > 0:
            if role == "ctx":
                for i, (pts, _, w) in enumerate(strokes):
                    draw_partial(d, pts, ease(a * 3 - i), GREY, 5)
                if a >= 1:
                    d.rectangle(box, fill=col[:3] + (90,))
            else:
                for i, (pts, ink, w) in enumerate(strokes):
                    draw_partial(d, pts, ease(a * 3 - i), ink, w)
                if a >= 1:
                    fill = Image.new("RGBA", (int(box[2] - box[0]) - 8, max(2, int(box[3] - box[1]) - 8)), col[:3] + (200,))
                    fr.alpha_composite(fill, (int(box[0]) + 4, int(box[1]) + 4))
        t += dur


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    print("seconds:", round(render(spec, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None), 1))
