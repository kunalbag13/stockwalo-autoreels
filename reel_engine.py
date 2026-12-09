"""Stockwalo Reel engine (1080x1920, 30 fps). Pillow draws every frame, FFmpeg encodes MP4 with music.

Based on the MegaNaukri reel.py engine (word pop, punch-in, progress bar, beat-aware timing),
restyled as a premium finance look: dark navy, gold accent, faint grid + slow abstract candles.

Formats: quiz, explainer, myth, scam, history. Each gets a dict (see content.py) and returns an MP4.
"""
import glob
import math
import os
import random
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(HERE, "assets", "fonts")
W, H, FPS = 1080, 1920, 30
SAFE_TOP, SAFE_BOT = 230, 430   # keep text clear of the Reels UI (top bar, caption + buttons)
X0 = 84                         # left margin
TW = W - 2 * X0                 # text width
HANDLE = os.environ.get("IG_HANDLE", "@stockwalo")
_fc = {}

C = {
    "bg1": (5, 8, 15), "bg2": (12, 22, 42), "txt": (248, 250, 252), "mut": (148, 163, 184),
    "gold": (245, 196, 81), "green": (34, 197, 94), "red": (240, 68, 82), "cyan": (56, 189, 248),
    "amber": (251, 146, 60), "card": (255, 255, 255, 16), "line": (255, 255, 255, 34),
}
ACCENT = {"whatif": "green", "quiz": "gold", "explainer": "cyan", "myth": "gold", "scam": "red", "history": "gold"}
LABEL = {"whatif": "WHAT IF?", "quiz": "FINANCE QUIZ", "explainer": "CONCEPT CLEAR", "myth": "MYTH vs FACT", "scam": "SCAM ALERT",
         "history": "MARKET HISTORY"}


def ffmpeg_bin():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def F(name, size):
    k = (name, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FD, name), size)
    return _fc[k]


BLACK, XB, BOLD, PB, PM = "InterDisplay-Black.otf", "InterDisplay-ExtraBold.otf", "Inter-Bold.otf", "Poppins-Bold.ttf", "Poppins-Medium.ttf"


# ------------------------------------------------------------------ easing
def clamp(x):
    return max(0.0, min(1.0, x))


def oc(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ob(x, s=1.7):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ------------------------------------------------------------------ music
def pick_track(seed):
    tracks = sorted(glob.glob(os.path.join(HERE, "assets", "music", "*.mp3")))
    return tracks[seed % len(tracks)] if tracks else None


def analyse(track):
    """(start_sec, beat_sec): first loud part of the track and its beat length (from MegaNaukri reel.py)."""
    try:
        import numpy as np
        sr = 8000
        raw = subprocess.run([ffmpeg_bin(), "-v", "error", "-i", track, "-t", "70", "-ac", "1", "-ar", str(sr),
                              "-f", "s16le", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        hop = 80
        env = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
        sm = np.convolve(env, np.ones(50) / 50, mode="same")
        start_i = int(np.argmax(sm >= 0.8 * np.percentile(sm, 95)))
        onset = np.maximum(0, np.diff(env))
        seg = onset[start_i:start_i + 1500]
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, mode="full")[len(seg) - 1:]
        lags = np.arange(len(ac))
        ok = (lags >= 38) & (lags <= 86)
        beat = int(lags[ok][np.argmax(ac[ok])]) / 100.0
        win = onset[max(0, start_i - 30):start_i + 30]
        start = (max(0, start_i - 30) + int(np.argmax(win))) / 100.0
        return max(0.0, start), beat
    except Exception:
        return 0.0, 0.5


# ------------------------------------------------------------------ drawing helpers
def sprite(text, fnt, fill):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    asc, desc = fnt.getmetrics()
    l, _, r, _ = d.textbbox((0, 0), text, font=fnt)
    top = int(asc * 0.18)
    im = Image.new("RGBA", (max(1, r - l + 8), asc + desc - top + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - top), text, font=fnt, fill=fill)
    return im


def put(canvas, spr, x, y, scale=1.0, alpha=1.0, anchor="l"):
    if alpha <= 0.01 or scale <= 0.01:
        return
    s = spr
    if abs(scale - 1) > 0.01:
        s = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    x = x - s.width // 2 if anchor == "c" else x - (s.width - spr.width) // 2
    y = y - (s.height - spr.height) // 2
    canvas.alpha_composite(s, (int(x), int(y)))


def pill(text, fnt, fg, bg=None, outline=None, pad=30, h=None):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    w = int(d.textlength(text, font=fnt)) + pad * 2
    h = h or fnt.size + 34
    im = Image.new("RGBA", (w + 4, h + 4), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    if bg:
        dd.rounded_rectangle((2, 2, w + 2, h + 2), radius=h // 2, fill=bg)
    if outline:
        dd.rounded_rectangle((2, 2, w + 2, h + 2), radius=h // 2, outline=outline, width=3)
    dd.text((w / 2 + 2, h / 2 + 2), text, font=fnt, fill=fg, anchor="mm")
    return im


def wrap(text, fnt, max_w):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=fnt) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def fit(text, name, start, max_w, max_lines, min_size):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    size = start
    while size > min_size:
        f = F(name, size)
        ls = wrap(text, f, max_w)
        if len(ls) <= max_lines and all(d.textlength(l, font=f) <= max_w for l in ls):
            return f, ls
        size -= 4
    f = F(name, min_size)
    return f, wrap(text, f, max_w)[:max_lines]


def block(text, name, start, max_lines, min_size, fill, max_w=TW, lh=1.18):
    """Wrapped text -> (list of (sprite, dy)), total height."""
    f, ls = fit(text, name, start, max_w, max_lines, min_size)
    out, y = [], 0
    for l in ls:
        out.append((sprite(l, f, fill), y))
        y += int(f.size * lh)
    return out, y


def draw_block(c, blk, x, y, t, delay=0.0, step=0.08, rise=30, alpha=1.0, anchor="l"):
    for i, (s, dy) in enumerate(blk):
        k = (t - delay - i * step) / 0.32
        put(c, s, x, y + dy + rise * (1 - oc(k)), alpha=oc(k) * alpha, anchor=anchor)


def card(w, h, fill=C["card"], outline=C["line"], r=34, bar=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=fill, outline=outline, width=2)
    if bar:
        d.rounded_rectangle((0, 0, 12, h - 1), radius=6, fill=bar)
    return im


def warn_icon(size, col):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(size / 2, 4), (size - 4, size - 6), (4, size - 6)], fill=col)
    f = F(BLACK, int(size * 0.55))
    d.text((size / 2, size * 0.62), "!", font=f, fill=C["bg1"], anchor="mm")
    return im


def tick_icon(size, col, cross=False):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=col)
    w = max(6, size // 9)
    if cross:
        m = size * 0.3
        d.line((m, m, size - m, size - m), fill=(255, 255, 255), width=w)
        d.line((m, size - m, size - m, m), fill=(255, 255, 255), width=w)
    else:
        d.line((size * 0.27, size * 0.52, size * 0.43, size * 0.68, size * 0.74, size * 0.34), fill=(255, 255, 255),
               width=w, joint="curve")
    return im


# ------------------------------------------------------------------ background
class Background:
    """Navy gradient, faint grid, two drifting glows, slow abstract candles along the bottom (no axis, no numbers)."""

    def __init__(self, accent, seed=0):
        g = Image.new("RGB", (1, H))
        for y in range(H):
            t = y / H
            g.putpixel((0, y), tuple(int(C["bg1"][i] + (C["bg2"][i] - C["bg1"][i]) * t) for i in range(3)))
        self.base = g.resize((W, H)).convert("RGBA")
        grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(grid)
        for x in range(0, W, 90):
            d.line((x, 0, x, H), fill=(255, 255, 255, 9))
        for y in range(0, H, 90):
            d.line((0, y, W, y), fill=(255, 255, 255, 9))
        self.base.alpha_composite(grid)
        self.glow = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
        ImageDraw.Draw(self.glow).ellipse((150, 150, 750, 750), fill=accent + (60,))
        self.glow = self.glow.filter(ImageFilter.GaussianBlur(120))
        self.glow2 = Image.new("RGBA", (700, 700), (0, 0, 0, 0))
        ImageDraw.Draw(self.glow2).ellipse((120, 120, 580, 580), fill=(56, 120, 248, 45))
        self.glow2 = self.glow2.filter(ImageFilter.GaussianBlur(110))
        rnd = random.Random(seed)
        cw, n = 34, 70
        strip = Image.new("RGBA", (cw * n, 420), (0, 0, 0, 0))
        sd = ImageDraw.Draw(strip)
        v = 210
        for i in range(n):
            o = v
            v = max(60, min(360, v + rnd.uniform(-38, 38)))
            hi, lo = min(o, v) - rnd.uniform(5, 30), max(o, v) + rnd.uniform(5, 30)
            col = (34, 197, 94, 34) if v < o else (240, 68, 82, 30)
            x = i * cw + cw // 2
            sd.line((x, hi, x, lo), fill=col, width=2)
            sd.rectangle((x - 9, min(o, v), x + 9, max(o, v) + 2), fill=col)
        self.candles = strip
        fade = Image.linear_gradient("L").resize((strip.width, 420))
        a = strip.getchannel("A")
        self.candles.putalpha(Image.composite(a, Image.new("L", a.size, 0), fade))

    def frame(self, t):
        im = self.base.copy()
        im.alpha_composite(self.glow, (int(380 + 140 * math.sin(t * 0.5)), int(-300 + 110 * math.cos(t * 0.4))))
        im.alpha_composite(self.glow2, (int(-250 + 120 * math.cos(t * 0.45)), int(1150 + 120 * math.sin(t * 0.35))))
        off = int(t * 22) % (self.candles.width - W)
        im.alpha_composite(self.candles.crop((off, 0, off + W, 420)), (0, H - 520))
        return im


def read_time(text, base=1.0, wps=3.0):
    return base + len(str(text).split()) / wps


# ------------------------------------------------------------------ common scenes
class Reel:
    def __init__(self, fmt, seed=0, number=None):
        self.fmt, self.seed = fmt, seed
        self.acc = C[ACCENT[fmt]]
        self.scenes = []  # (duration, fn(canvas, t), dy)
        self.dy = 0 if fmt == "quiz" else 120
        ser = _SERIES or {}
        self.series, self.teaser = ser.get("series"), ser.get("teaser")
        lab = (f"DAY {ser['day']}/{ser.get('of', 7)}  ·  " if ser.get("day") else "") + LABEL[fmt] + \
            (f"  #{number}" if number and not ser.get("day") else "")
        dark = C["bg1"] if sum(self.acc) > 450 else (255, 255, 255)
        self.tag = pill(lab, F(BOLD, 32), dark, bg=self.acc, pad=26, h=62)
        self.brand = self._brand()
        self.note = sprite("Sirf education ke liye  ·  Investment advice nahi", F(PM, 26), C["mut"])
        self.ser_spr = sprite(self.series.upper(), F(BLACK, 46), self.acc) if self.series else None

    def _brand(self):
        f = F(XB, 38)
        word = sprite("STOCKWALO", f, C["txt"])
        im = Image.new("RGBA", (word.width + 56, max(word.height, 44)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, hh in enumerate((16, 26, 38)):
            d.rounded_rectangle((i * 13, 40 - hh, i * 13 + 8, 40), radius=3, fill=self.acc)
        im.alpha_composite(word, (50, -2))
        return im

    def add(self, dur, fn, dy=None, say=None, cap=True):
        """dy: move the scene down (most format scenes are laid out from y~520; 120 centres them better).
        say: optional (roman_caption, devanagari_voice) spoken in this scene; the scene stretches to fit the voice.
        cap: show word-by-word captions for this scene (off when the screen already shows the same words)."""
        self.scenes.append([dur, fn, self.dy if dy is None else dy, say, cap])

    # hook: words pop one by one, last line in accent
    def hook(self, text, sub=None, say=None):
        f, ls = fit(text, BLACK, 132, TW, 4, 80)
        words, y = [], 720
        for li, line in enumerate(ls):
            x = X0
            col = self.acc if li == len(ls) - 1 and len(ls) > 1 else C["txt"]
            for w in line.split():
                s = sprite(w, f, col)
                words.append((s, x, y))
                x += s.width + int(f.size * 0.2)
            y += int(f.size * 1.08)
        subb, sh = block(sub, PB, 54, 2, 40, C["mut"]) if sub else ([], 0)
        tw = 0.1
        dur = max(2.2, 0.3 + tw * len(words) + 1.4 + (0.6 if sub else 0))

        def fn(c, t):
            put(c, self.tag, X0, SAFE_TOP + 110, scale=ob(t / 0.35), alpha=oc(t / 0.25))
            if self.ser_spr:
                put(c, self.ser_spr, X0, SAFE_TOP + 200, alpha=oc((t - 0.2) / 0.3))
            for i, (s, x, yy) in enumerate(words):
                k = (t - 0.2 - i * tw) / 0.28
                put(c, s, x, yy + 36 * (1 - oc(k)), scale=0.55 + 0.45 * ob(k), alpha=oc(k * 1.6))
            draw_block(c, subb, X0, y + 40, t, delay=0.3 + tw * len(words))
        self.add(dur, fn, 0, say, cap=False)

    def outro(self, line1="Roz ek naya finance concept.", line2="Bina tips. Bina hype.", say=None, ctas=None):
        if self.teaser and line1 == "Roz ek naya finance concept.":
            line1, line2 = self.series + ":", "har din ek galti kam."
        a, ah = block(line1, BLACK, 96, 3, 64, C["txt"])
        b, bh = block(line2, BLACK, 96, 1, 56, self.acc)
        ctas = ctas or [("Follow " + HANDLE, C["txt"]), ("Save karo, baad me kaam aayega", C["mut"]),
                        ("Us dost ko bhejo jo tips ke peeche bhaagta hai", C["mut"])]
        if self.teaser:
            ctas = [(self.teaser, self.acc), ("Follow " + HANDLE + ", kal miss mat karna", C["txt"]),
                    ("Us dost ko bhejo jo ye galti karta hai", C["mut"])]
        cs = [block(t, PB, 46, 2, 34, col, max_w=TW - 60) for t, col in ctas]
        dot = sprite("•", F(PB, 64), self.acc)

        def fn(c, t):
            y = 640
            draw_block(c, a, X0, y, t)
            y += ah + 10
            draw_block(c, b, X0, y, t, delay=0.25)
            y += bh + 70
            for i, (bl, hh) in enumerate(cs):
                k = (t - 0.8 - i * 0.18) / 0.3
                put(c, dot, X0, y - 8, alpha=oc(k))
                draw_block(c, bl, X0 + 54, y, t, delay=0.8 + i * 0.18, rise=0)
                y += hh + 26
        self.add(3.4, fn, 0, say, cap=False)

    # ---------------------------------------------------------------- render
    def _voice(self):
        """Speak every scene's line; stretch scenes to fit. Returns (voice wav path or None, caption words)."""
        says = [s[3] for s in self.scenes if s[3]]
        if not says:
            return None, []
        import voice
        audio, _ = voice.speak([d for _, d in says])
        if not audio:
            return None, []
        VOFF, it, words, t0 = 0.12, iter(audio), [], 0.0
        for s in self.scenes:
            if s[3]:
                a = next(it)
                ln = len(a) / voice.SR
                s[0] = max(s[0], VOFF + ln + 0.3)
                s.append((t0 + VOFF, a))
                if not s[4]:
                    t0 += s[0]
                    continue
                ws = s[3][0].split()
                tot = sum(len(w) + 2 for w in ws)
                tt = t0 + VOFF
                for w in ws:  # spread the line's time over its words by length
                    dw = ln * (len(w) + 2) / tot
                    words.append((tt, tt + dw, w))
                    tt += dw
            t0 += s[0]
        buf = np.zeros(int((t0 + 0.5) * voice.SR), dtype=np.float32)
        for s in self.scenes:
            if len(s) > 5:
                st, a = s[5]
                i = int(st * voice.SR)
                buf[i:i + len(a)] += a[:len(buf) - i]
        path = tempfile.mktemp(suffix=".wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(voice.SR)
            w.writeframes((np.clip(buf, -1, 1) * 32000).astype(np.int16).tobytes())
        return path, words

    def _captions(self, words):
        """Groups of up to 3 words that stay on screen together; the spoken word lights up."""
        groups, cur = [], []
        for w in words:
            if cur and (len(cur) == 3 or w[0] - cur[-1][1] > 0.25):
                groups.append(cur)
                cur = []
            cur.append(w)
        if cur:
            groups.append(cur)
        f = F(BLACK, 66)
        out = []
        for g in groups:
            sprs = [(sprite(w.upper(), f, C["txt"]), sprite(w.upper(), f, self.acc)) for _, _, w in g]
            gap = 22
            wid = sum(a.width for a, _ in sprs) + gap * (len(sprs) - 1)
            out.append((g[0][0], g[-1][1] + 0.15, g, sprs, wid))
        return out

    def _draw_caption(self, c, caps, t):
        for st, en, g, sprs, wid in caps:
            if st <= t < en:
                y = H - SAFE_BOT - 150
                bg = Image.new("RGBA", (wid + 70, 112), (0, 0, 0, 0))
                ImageDraw.Draw(bg).rounded_rectangle((0, 0, wid + 69, 111), radius=30, fill=(5, 8, 15, 200))
                c.alpha_composite(bg, ((W - wid - 70) // 2, y - 14))
                x = (W - wid) // 2
                for (w0, w1, _), (a, b) in zip(g, sprs):
                    on = w0 <= t < w1 + 0.05
                    k = (t - w0) / 0.12
                    put(c, b if on else a, x, y, scale=1 + 0.08 * (1 - oc(k)) if on else 1)
                    x += a.width + 22
                return

    def render(self, out, music_seed=None):
        track = pick_track(self.seed if music_seed is None else music_seed)
        start, beat = analyse(track) if track else (0.0, 0.5)
        vpath, words = self._voice()
        caps = self._captions(words) if words else []
        total = sum(s[0] for s in self.scenes)
        bg = Background(self.acc, self.seed)
        cmd = [ffmpeg_bin(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-"]
        fade = f"afade=t=in:d=0.2,afade=t=out:st={total - 1.2:.2f}:d=1.2"
        if track and vpath:  # voice on top, music ducked under it
            cmd += ["-ss", f"{start:.2f}", "-i", track, "-i", vpath, "-filter_complex",
                    f"[1:a]atrim=0:{total:.2f},volume=0.13[m];[2:a]aresample=48000,volume=1.0[v];"
                    f"[m][v]amix=inputs=2:duration=first:normalize=0,{fade}[a]",
                    "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
        elif vpath:
            cmd += ["-i", vpath, "-map", "0:v", "-map", "1:a", "-af", f"apad,atrim=0:{total:.2f},{fade}",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
        elif track:
            cmd += ["-ss", f"{start:.2f}", "-i", track, "-map", "0:v", "-map", "1:a", "-af",
                    f"atrim=0:{total:.2f},volume=0.85,{fade}",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
                "-r", str(FPS), "-t", f"{total:.2f}", "-movflags", "+faststart", out]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        starts, acc_t = [], 0.0
        for d, *_ in self.scenes:
            starts.append(acc_t)
            acc_t += d
        n = len(self.scenes)
        for fi in range(int(total * FPS)):
            t = fi / FPS
            idx = max(i for i, s in enumerate(starts) if s <= t + 1e-6)
            d, fn, dy = self.scenes[idx][:3]
            lt = t - starts[idx]
            base = bg.frame(t)
            c = base.copy()
            if dy:
                layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                fn(layer, lt)
                c.alpha_composite(layer.crop((0, 0, W, H - dy)), (0, dy))
            else:
                fn(c, lt)
            if idx < n - 1 and d - lt < 0.14:
                c = Image.blend(base, c, max(0.0, (d - lt) / 0.14))
            dr = ImageDraw.Draw(c)
            dr.rounded_rectangle((60, 150, W - 60, 157), radius=4, fill=(255, 255, 255, 60))
            dr.rounded_rectangle((60, 150, 60 + (W - 120) * min(1.0, t / total), 157), radius=4, fill=self.acc)
            c.alpha_composite(self.brand, (X0, 186))
            c.alpha_composite(self.note, (X0, 250))
            if caps:
                self._draw_caption(c, caps, t)
            proc.stdin.write(c.convert("RGB").tobytes())
        proc.stdin.close()
        proc.wait()
        if proc.returncode:
            raise RuntimeError("ffmpeg failed")
        if vpath:
            os.remove(vpath)
        return {"path": out, "seconds": round(total, 1), "track": os.path.basename(track) if track else None,
                "voice": bool(vpath)}


# ------------------------------------------------------------------ formats
def quiz(d, out, seed=0, number=None):
    """d: hook, question, options[4], correct (index), explanation"""
    r = Reel("quiz", seed, number)
    sy = d.get("say") or {}
    r.hook(d.get("hook") or "5 second. Ek sawal.", "Answer comment karo, phir end tak dekho", say=sy.get("hook"))
    q, qh = block(d["question"], XB, 68, 5, 46, C["txt"])
    letters = "ABCD"
    acc = r.acc

    def acc_or(state):
        return C["mut"] if state == "w" else acc

    def opt(i, state):
        f, ls = fit(d["options"][i], PB, 48, TW - 170, 2, 34)
        h = max(36 + len(ls) * int(f.size * 1.25), 100)
        fill = {"n": C["card"], "r": C["green"] + (235,), "w": (255, 255, 255, 6)}[state]
        im = card(TW, h, fill=fill, outline=C["line"] if state != "r" else None, r=30)
        dd = ImageDraw.Draw(im)
        cc = (255, 255, 255) if state == "r" else acc_or(state)
        dd.ellipse((26, h / 2 - 34, 94, h / 2 + 34), outline=cc, width=4, fill=(255, 255, 255, 40) if state == "r" else None)
        dd.text((60, h / 2 + 1), letters[i], font=F(BLACK, 38), fill=cc, anchor="mm")
        y = (h - len(ls) * int(f.size * 1.25)) / 2
        tc = (255, 255, 255) if state == "r" else (C["mut"] if state == "w" else C["txt"])
        for l in ls:
            dd.text((128, y), l, font=f, fill=tc)
            y += int(f.size * 1.25)
        return im

    norm_ = [opt(i, "n") for i in range(4)]
    revealed = [opt(i, "r" if i == d["correct"] else "w") for i in range(4)]
    y_q = 500
    ys, y = [], y_q + qh + 40
    for b in norm_:
        ys.append(y)
        y += b.height + 18
    y_end = y
    read = min(9.0, read_time(d["question"] + " " + " ".join(d["options"]), 1.0, 3.4))
    nums = [sprite(str(n), F(BLACK, 110), acc) for n in (5, 4, 3, 2, 1)]
    cta = block("Comment karo: A, B, C ya D?", XB, 52, 2, 40, C["txt"], max_w=TW - 200)[0]
    tick = tick_icon(70, C["green"])

    def ask(c, t, countdown=False):
        draw_block(c, q, X0, y_q, t if not countdown else 9)
        for i, b in enumerate(norm_):
            k = (t - 0.5 - i * 0.22) / 0.3 if not countdown else 9
            put(c, b, X0, ys[i], scale=ob(k), alpha=oc(k * 2))

    r.add(read, lambda c, t: ask(c, t), say=sy.get("question"), cap=False)

    def countdown(c, t):
        ask(c, t, True)
        yc = y_end + 14  # one row: text on the left, ring countdown on the right
        draw_block(c, cta, X0, yc + 30, t, step=0.05, rise=20)
        n = min(4, int(t))
        k = (t - int(t)) / 0.25
        ring = Image.new("RGBA", (170, 170), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse((6, 6, 164, 164), outline=(255, 255, 255, 40), width=8)
        rd.arc((6, 6, 164, 164), -90, -90 + 360 * (1 - (t % 1)), fill=acc, width=8)
        put(c, ring, W - X0 - 170, yc)
        put(c, nums[n], W - X0 - 85, yc + 34, scale=1.3 - 0.3 * ob(k), alpha=oc(k * 2), anchor="c")
    r.add(5.0, countdown, say=sy.get("countdown"), cap=False)

    ex, exh = block(d.get("explanation", ""), PB, 60, 6, 42, C["txt"])
    mth = block(d["math"], BLACK, 120, 2, 70, acc)[0] if d.get("math") else []
    ans = pill(f"Sahi jawab: {letters[d['correct']]}", F(BLACK, 64), (255, 255, 255), bg=C["green"], pad=44, h=112)

    def reveal(c, t):
        for s, dy in q:
            put(c, s, X0, y_q + dy, alpha=0.45)
        for i in range(4):
            b = revealed[i] if t > 0.15 else norm_[i]
            put(c, b, X0, ys[i], scale=1 + 0.05 * (1 - oc(t / 0.3)) if i == d["correct"] else 1)
        put(c, tick, W - X0 - 60, ys[d["correct"]] + revealed[d["correct"]].height // 2 - 35, scale=ob((t - 0.2) / 0.3))
        ya = min(y_end + 20, H - SAFE_BOT - 140 - exh - 40)
        put(c, ans, X0, ya, scale=0.7 + 0.3 * ob((t - 0.3) / 0.3), alpha=oc((t - 0.3) / 0.2))
        draw_block(c, ex, X0, ya + 150, t, delay=0.8, step=0.12)
    # if the explanation does not fit under the options, show it on its own scene
    if y_end + 20 + 150 + exh > H - SAFE_BOT:
        def reveal1(c, t):
            for s, dy in q:
                put(c, s, X0, y_q + dy, alpha=0.45)
            for i in range(4):
                put(c, revealed[i] if t > 0.15 else norm_[i], X0, ys[i])
            put(c, tick, W - X0 - 60, ys[d["correct"]] + revealed[d["correct"]].height // 2 - 35, scale=ob((t - 0.2) / 0.3))
            put(c, ans, X0, y_end + 10, scale=0.7 + 0.3 * ob((t - 0.3) / 0.3), alpha=oc((t - 0.3) / 0.2))
        r.add(2.2, reveal1, say=sy.get("answer"), cap=False)
        why = sprite("Kyun?", F(BLACK, 96), C["mut"])
        mh = len(mth) * 140

        def reveal2(c, t):
            put(c, why, X0, 600, alpha=oc(t / 0.3))
            for i, (s, dy) in enumerate(mth):
                put(c, s, X0, 740 + dy * 1.15, scale=1.25 - 0.25 * ob((t - 0.15) / 0.35), alpha=oc((t - 0.15) / 0.2))
            draw_block(c, ex, X0, 760 + mh + 30, t, delay=0.5, step=0.1)
        r.add(min(8.0, read_time(d.get("explanation", ""), 1.6, 3.2)), reveal2, say=sy.get("why"), cap=False)
    else:
        both = (sy["answer"][0] + " " + sy["why"][0], sy["answer"][1] + " " + sy["why"][1]) if sy.get("answer") and sy.get("why") else None
        r.add(read_time(d.get("explanation", ""), 2.0), reveal, say=both, cap=False)
    r.outro(say=sy.get("outro"))
    return r.render(out)


def explainer(d, out, seed=0, number=None):
    """d: hook, title, points[3-4], example (optional), takeaway"""
    r = Reel("explainer", seed, number)
    acc = r.acc
    r.hook(d["hook"])
    tt, th = block(d["title"], BLACK, 140, 3, 90, acc)
    kick = sprite("Simple bhasha me:", F(PB, 52), C["mut"])
    r.add(1.8, lambda c, t: (put(c, kick, X0, 640, alpha=oc(t / 0.3)), draw_block(c, tt, X0, 730, t, delay=0.15)))
    for i, p in enumerate(d["points"]):
        num = sprite(f"{i + 1:02d}", F(BLACK, 200), acc)
        pb, ph = block(p, XB, 74, 6, 48, C["txt"])

        def fn(c, t, num=num, pb=pb):
            k = t / 0.3
            put(c, num, X0 - 100 * (1 - oc(k)), 520, alpha=oc(k) * 0.9)
            ImageDraw.Draw(c).rectangle((X0, 760, X0 + int(140 * oc((t - 0.15) / 0.3)), 768), fill=acc)
            draw_block(c, pb, X0, 810, t, delay=0.2)
        r.add(read_time(p, 1.3), fn)
    if d.get("example"):
        eb, eh = block(d["example"], PB, 56, 7, 38, C["txt"], max_w=TW - 90)
        bx = card(TW, eh + 140, bar=acc)
        lab = sprite("Example", F(BLACK, 64), acc)

        def ex(c, t):
            put(c, lab, X0, 560, alpha=oc(t / 0.3))
            put(c, bx, X0, 680, alpha=oc(t / 0.3), scale=0.96 + 0.04 * oc(t / 0.3))
            draw_block(c, eb, X0 + 56, 750, t, delay=0.25, step=0.12)
        r.add(read_time(d["example"], 1.6, 2.3), ex)
    kb, kh = block(d["takeaway"], BLACK, 92, 5, 60, C["txt"])
    lab2 = pill("YAAD RAKHO", F(BOLD, 34), C["bg1"], bg=acc, pad=26, h=66)
    r.add(read_time(d["takeaway"], 1.6), lambda c, t: (put(c, lab2, X0, 600, scale=ob(t / 0.3)),
                                                      draw_block(c, kb, X0, 720, t, delay=0.2)))
    r.outro()
    return r.render(out)


def myth(d, out, seed=0, number=None):
    """d: hook, myth, fact, why[1-3]"""
    r = Reel("myth", seed, number)
    r.hook(d["hook"])
    mb, mh = block(d["myth"], XB, 80, 5, 52, C["txt"])
    fb, fh = block(d["fact"], XB, 80, 5, 52, C["txt"])
    mp = pill("MYTH", F(BLACK, 56), (255, 255, 255), bg=C["red"], pad=40, h=96)
    fp = pill("FACT", F(BLACK, 56), (255, 255, 255), bg=C["green"], pad=40, h=96)
    x_ic, ok_ic = tick_icon(120, C["red"], cross=True), tick_icon(120, C["green"])
    tm = read_time(d["myth"], 1.6)

    def m(c, t):
        put(c, mp, X0, 560, scale=ob(t / 0.3))
        draw_block(c, mb, X0, 700, t, delay=0.2)
        if t > tm - 0.9:  # strike-through + cross at the end
            k = (t - (tm - 0.9)) / 0.3
            dr = ImageDraw.Draw(c)
            for s, dy in mb:
                dr.line((X0, 700 + dy + s.height // 2, X0 + s.width * oc(k), 700 + dy + s.height // 2), fill=C["red"], width=8)
            put(c, x_ic, W - X0 - 120, 548, scale=ob((t - (tm - 0.7)) / 0.3))
    r.add(tm, m)
    r.add(read_time(d["fact"], 1.8), lambda c, t: (put(c, fp, X0, 560, scale=ob(t / 0.3)),
                                                    put(c, ok_ic, W - X0 - 120, 548, scale=ob((t - 0.2) / 0.3)),
                                                    draw_block(c, fb, X0, 700, t, delay=0.2)))
    if d.get("why"):
        lab = sprite("Kyun?", F(BLACK, 96), r.acc)
        items = [block(w, PB, 54, 4, 38, C["txt"], max_w=TW - 70) for w in d["why"]]
        dot = sprite("•", F(PB, 64), r.acc)

        def why(c, t):
            put(c, lab, X0, 540, alpha=oc(t / 0.3))
            y = 700
            for i, (bl, hh) in enumerate(items):
                dl = 0.3 + i * 1.6
                put(c, dot, X0, y - 8, alpha=oc((t - dl) / 0.3))
                draw_block(c, bl, X0 + 60, y, t, delay=dl)
                y += hh + 40
        r.add(read_time(" ".join(d["why"]), 1.6), why)
    r.outro()
    return r.render(out)


def scam(d, out, seed=0, number=None):
    """d: hook, title, signs[3], todo, source, optional say{hook,title,signs,todo,outro: (roman, devanagari)}"""
    r = Reel("scam", seed, number)
    sy = d.get("say") or {}
    r.hook(d["hook"], say=sy.get("hook"))
    tb, th = block(d["title"], BLACK, 110, 4, 70, C["txt"])
    wi = warn_icon(150, C["amber"])
    r.add(read_time(d["title"], 1.5), lambda c, t: (put(c, wi, X0, 520, scale=ob(t / 0.3) * (1 + 0.04 * math.sin(t * 8))),
                                                     draw_block(c, tb, X0, 720, t, delay=0.2)), say=sy.get("title"), cap=False)
    lab = sprite("Red flags:", F(BLACK, 90), C["red"])
    items = [block(s, PB, 52, 3, 38, C["txt"], max_w=TW - 90) for s in d["signs"]]
    sw = warn_icon(60, C["amber"])
    k_sig = len(r.scenes)

    def signs(c, t):
        dur = r.scenes[k_sig][0]  # final length (stretched to the voice), so each flag lands while it is spoken
        step = max(1.2, (dur - 0.8) / len(items)) if sy.get("signs") else 1.7
        put(c, lab, X0, 520, alpha=oc(t / 0.3))
        y = 680
        for i, (bl, hh) in enumerate(items):
            dl = 0.4 + i * step
            put(c, sw, X0, y + 2, scale=ob((t - dl) / 0.3))
            draw_block(c, bl, X0 + 86, y, t, delay=dl)
            y += max(hh, 70) + 44
    r.add(read_time(" ".join(d["signs"]), 2.0), signs, say=sy.get("signs"), cap=False)
    kb, kh = block(d["todo"], XB, 70, 6, 46, C["txt"])
    src = sprite(("Source: " + d["source"])[:70], F(PM, 30), C["mut"]) if d.get("source") else None
    lab2 = pill("KYA KAREIN", F(BOLD, 34), (255, 255, 255), bg=C["green"], pad=26, h=66)

    def todo(c, t):
        put(c, lab2, X0, 580, scale=ob(t / 0.3))
        draw_block(c, kb, X0, 700, t, delay=0.2)
        if src:
            put(c, src, X0, 720 + kh + 40, alpha=oc((t - 0.8) / 0.4))
    r.add(read_time(d["todo"], 2.0), todo, say=sy.get("todo"), cap=False)
    r.outro("Scam se bachna bhi", "ek skill hai.", say=sy.get("outro"),
            ctas=[("Ye Reel family group me bhejo", C["txt"]), ("Follow " + HANDLE, C["mut"]),
                  ("Save karo, baad me kaam aayega", C["mut"])])
    return r.render(out)


def history(d, out, seed=0, number=None):
    """d: hook, when, headline, points[2-3], lesson, source   (numbers only from the verified fact bank)"""
    r = Reel("history", seed, number)
    r.hook(d["hook"])
    wb, wh = block(d["when"], BLACK, 150, 2, 90, r.acc)
    hb, hh = block(d["headline"], XB, 76, 5, 50, C["txt"])
    r.add(read_time(d["headline"], 1.8), lambda c, t: (draw_block(c, wb, X0, 560, t, rise=60),
                                                        draw_block(c, hb, X0, 600 + wh + 40, t, delay=0.35)))
    for i, p in enumerate(d["points"]):
        pb, ph = block(p, XB, 70, 6, 46, C["txt"])
        num = sprite(f"{i + 1:02d}", F(BLACK, 180), r.acc)
        r.add(read_time(p, 1.4), lambda c, t, pb=pb, num=num: (put(c, num, X0, 540, alpha=oc(t / 0.3)),
                                                              draw_block(c, pb, X0, 780, t, delay=0.2)))
    lb, lh = block(d["lesson"], BLACK, 88, 5, 58, C["txt"])
    lab = pill("SEEKH", F(BOLD, 34), C["bg1"], bg=r.acc, pad=26, h=66)
    src = sprite(("Source: " + d.get("source", ""))[:70], F(PM, 30), C["mut"])
    r.add(read_time(d["lesson"], 2.0), lambda c, t: (put(c, lab, X0, 580, scale=ob(t / 0.3)),
                                                     draw_block(c, lb, X0, 700, t, delay=0.2),
                                                     put(c, src, X0, 740 + lh + 30, alpha=oc((t - 1) / 0.4))))
    r.outro("Market ka itihaas", "sabse bada teacher hai.")
    return r.render(out)


def whatif(d, out, seed=0, number=None):
    """d (built by whatif.py, every number computed from the verified fact bank):
    hook, sub, index, start_label, start_value, end_label, end_value, amount, result, multiple,
    options[4], correct, crash, lesson, note, source, say{hook, guess, journey, reveal, crash, lesson, outro}"""
    r = Reel("whatif", seed, number)
    acc, sy = r.acc, d["say"]
    r.hook(d["hook"], d["sub"], say=sy["hook"])
    letters = "ABCD"

    # --- guess: 4 options + countdown ring
    gq, gqh = block(d["guess_q"], BLACK, 92, 2, 64, C["txt"])

    def opt(i, state):
        h = 112
        fill = {"n": C["card"], "r": C["green"] + (235,), "w": (255, 255, 255, 6)}[state]
        im = card(TW - 200, h, fill=fill, outline=None if state == "r" else C["line"], r=30)
        dd = ImageDraw.Draw(im)
        cc = (255, 255, 255) if state == "r" else (C["mut"] if state == "w" else acc)
        dd.ellipse((24, 22, 92, 90), outline=cc, width=4)
        dd.text((58, 57), letters[i], font=F(BLACK, 38), fill=cc, anchor="mm")
        tc = (255, 255, 255) if state == "r" else (C["mut"] if state == "w" else C["txt"])
        dd.text((126, 57), d["options"][i], font=F(BLACK, 54), fill=tc, anchor="lm")
        return im
    norm_ = [opt(i, "n") for i in range(4)]
    rev = [opt(i, "r" if i == d["correct"] else "w") for i in range(4)]
    y_opt = [560 + gqh + 30 + i * 130 for i in range(4)]
    nums = [sprite(str(n), F(BLACK, 96), acc) for n in (3, 2, 1)]

    def guess(c, t):
        draw_block(c, gq, X0, 540, t)
        for i, b in enumerate(norm_):
            k = (t - 0.3 - i * 0.15) / 0.3
            put(c, b, X0, y_opt[i], scale=ob(k), alpha=oc(k * 2))
        n = min(2, int(t / 1.0))
        ring = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.ellipse((6, 6, 144, 144), outline=(255, 255, 255, 40), width=8)
        rd.arc((6, 6, 144, 144), -90, -90 + 360 * (1 - (t % 1)), fill=acc, width=8)
        put(c, ring, W - X0 - 150, y_opt[1])
        put(c, nums[n], W - X0 - 75, y_opt[1] + 30, anchor="c")
    r.add(3.2, guess, 0, sy["guess"])

    # --- journey: start value -> end value
    idx = pill(d["index"].upper(), F(BOLD, 36), C["bg1"], bg=acc, pad=28, h=70)
    sl, sv = sprite(d["start_label"], F(PB, 46), C["mut"]), sprite(d["start_value"], F(BLACK, 130), C["txt"])
    el, ev = sprite(d["end_label"], F(PB, 46), C["mut"]), sprite(d["end_value"], F(BLACK, 130), acc)

    def journey(c, t):
        put(c, idx, X0, 470, scale=ob(t / 0.3))
        put(c, sl, X0, 1080, alpha=oc((t - 0.2) / 0.3))
        put(c, sv, X0, 1140, alpha=oc((t - 0.3) / 0.3), scale=0.8 + 0.2 * ob((t - 0.3) / 0.3))
        k = oc((t - 1.0) / 0.9)
        dr = ImageDraw.Draw(c)
        x = X0 + 40
        dr.line((x, 1060, x, 1060 - 230 * k), fill=acc, width=10)
        if k > 0.95:
            dr.polygon([(x - 26, 835), (x + 26, 835), (x, 800)], fill=acc)
        put(c, el, X0, 590, alpha=oc((t - 1.8) / 0.3))
        put(c, ev, X0, 650, alpha=oc((t - 1.9) / 0.3), scale=0.8 + 0.2 * ob((t - 1.9) / 0.3))
    r.add(4.5, journey, 0, sy["journey"])

    # --- reveal: money counter rolls up, right option lights up
    amt_s = sprite(d["amount_txt"], F(PB, 56), C["mut"])
    mult = pill(d["multiple"], F(BLACK, 64), (255, 255, 255), bg=C["green"], pad=40, h=108)
    tick = tick_icon(64, C["green"])
    res = d["result"]
    small = lambda im: im.resize((int(im.width * 0.8), int(im.height * 0.8)), Image.LANCZOS)
    small_n, small_r = [small(x) for x in norm_], [small(x) for x in rev]

    def reveal(c, t):
        put(c, amt_s, X0, 480, alpha=oc(t / 0.3))
        k = oc((t - 0.2) / 1.6)
        v = int(d["amount"] + (res - d["amount"]) * k)
        put(c, sprite(inr(v), F(BLACK, 150), acc if k > 0.99 else C["txt"]), X0, 560,
            scale=1 + 0.06 * (1 - oc((t - 1.8) / 0.3)) if t > 1.8 else 1)
        put(c, mult, X0, 770, scale=ob((t - 1.9) / 0.3), alpha=oc((t - 1.9) / 0.2))
        for i in range(4):
            b = small_r[i] if t > 2.2 else small_n[i]
            put(c, b, X0, 930 + i * 100, alpha=1 if (i == d["correct"] or t <= 2.2) else 0.5)
        if t > 2.3:
            put(c, tick, X0 + int((TW - 200) * 0.8) + 16, 930 + d["correct"] * 100 + 12, scale=ob((t - 2.3) / 0.3))
    r.add(4.2, reveal, 0, sy["reveal"])

    # --- reality check
    lk = sprite("Lekin...", F(BLACK, 120), C["red"])
    cb, ch = block(d["crash"], XB, 70, 4, 48, C["txt"])
    nb, nh = block(d["note"], PB, 44, 3, 34, C["mut"])
    wi = warn_icon(110, C["amber"])

    def crash(c, t):
        put(c, lk, X0, 500, alpha=oc(t / 0.3))
        put(c, wi, W - X0 - 110, 505, scale=ob((t - 0.2) / 0.3))
        draw_block(c, cb, X0, 680, t, delay=0.3)
        draw_block(c, nb, X0, 700 + ch + 50, t, delay=1.2)
    r.add(4.5, crash, 0, sy["crash"])

    # --- lesson
    lb, lh = block(d["lesson"], BLACK, 96, 4, 62, C["txt"])
    lab = pill("SEEKH", F(BOLD, 34), C["bg1"], bg=acc, pad=26, h=66)
    src = block("Source: " + d["source"], PM, 30, 2, 26, C["mut"])[0]
    r.add(3.5, lambda c, t: (put(c, lab, X0, 560, scale=ob(t / 0.3)), draw_block(c, lb, X0, 680, t, delay=0.2),
                             draw_block(c, src, X0, 720 + lh + 30, t, delay=1.0)), 0, sy["lesson"])
    r.outro(d["outro1"], d["outro2"], say=sy["outro"],
            ctas=[("Follow " + HANDLE, C["txt"]), ("Comment me batao: tumhara guess kya tha?", C["mut"]),
                  ("Save karo, baad me kaam aayega", C["mut"])])
    return r.render(out)


def inr(n):
    """851355 -> ₹8,51,355 (Indian grouping)."""
    s = str(int(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return "₹" + s


MAKERS = {"whatif": whatif, "quiz": quiz, "explainer": explainer, "myth": myth, "scam": scam, "history": history}


_SERIES = None


def make(fmt, data, out, seed=0, number=None):
    """data may carry series info: series (title), day, of (total days), teaser ("Kal Day 3: ...")."""
    global _SERIES
    _SERIES = {k: data[k] for k in ("series", "day", "of", "teaser") if data.get(k)} or None
    try:
        return MAKERS[fmt](data, out, seed=seed, number=number)
    finally:
        _SERIES = None
