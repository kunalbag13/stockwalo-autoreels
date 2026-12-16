"""Helpers to write series episodes (content/series30/dayNN.json) from Python.

Price data is built candle by candle (Series), indicators are computed from it, and scene() keeps each scene short to write.
All prices are made-up example prices (no real share), as the reels say on screen.
"""
import json
import math
import os
import random

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "content", "series30")
SERIES = "Chart Padhna Seekho · 30 Din"
VOICE = {"ELEVENLABS_MODEL": "eleven_v4", "ELEVENLABS_STABILITY": "0.0", "ELEVENLABS_SIMILARITY": "0.85"}
NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
       "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty one", "twenty two", "twenty three",
       "twenty four", "twenty five", "twenty six", "twenty seven", "twenty eight", "twenty nine", "thirty"]
NUM_HI = ["ज़ीरो", "वन", "टू", "थ्री", "फ़ोर", "फ़ाइव", "सिक्स", "सेवन", "एट", "नाइन", "टेन", "इलेवन", "ट्वेल्व", "थर्टीन", "फ़ोर्टीन",
          "फ़िफ़्टीन", "सिक्सटीन", "सेवनटीन", "एटीन", "नाइनटीन", "ट्वेंटी", "ट्वेंटी वन", "ट्वेंटी टू", "ट्वेंटी थ्री", "ट्वेंटी फ़ोर",
          "ट्वेंटी फ़ाइव", "ट्वेंटी सिक्स", "ट्वेंटी सेवन", "ट्वेंटी एट", "ट्वेंटी नाइन", "थर्टी"]


class Series:
    """Candles one by one. move() walks closes to a price with small noise; candle() places one exact OHLC candle."""

    def __init__(self, start, seed=1):
        self.c, self.og, self.hl, self.v = [], {}, {}, []
        self.last = start
        self.o0 = start
        self.r = random.Random(seed)

    def move(self, n, to, noise=0.35, vol=50, vnoise=8):
        a = self.last
        for k in range(1, n + 1):
            base = a + (to - a) * (1 - math.cos(math.pi * k / n)) / 2
            p = base + (self.r.random() - 0.5) * 2 * noise if k < n else to
            self.c.append(round(p, 2))
            self.v.append(max(5, round(vol + (self.r.random() - 0.5) * 2 * vnoise)))
        self.last = self.c[-1]
        return self

    def candle(self, o, h, l, c, vol=50):
        i = len(self.c)
        if i == 0:
            self.o0 = o
        elif abs(o - self.last) > 1e-9:
            self.og[str(i)] = o
        self.c.append(c)
        self.hl[str(i)] = [h, l]
        self.v.append(vol)
        self.last = c
        return i

    def i(self):
        return len(self.c) - 1

    def data(self, vol=True):
        d = {"c": self.c, "o0": self.o0}
        if self.og:
            d["og"] = self.og
        if self.hl:
            d["hl"] = self.hl
        if vol:
            d["v"] = self.v
        return d


def sma(c, n):
    return [None if i < n - 1 else round(sum(c[i - n + 1:i + 1]) / n, 2) for i in range(len(c))]


def ema(c, n):
    k, out, e = 2 / (n + 1), [], None
    for i, x in enumerate(c):
        e = x if e is None else x * k + e * (1 - k)
        out.append(round(e, 2) if i >= n - 1 else None)
    return out


def rsi(c, n=14):
    out, g, l = [None], 0.0, 0.0
    for i in range(1, len(c)):
        ch = c[i] - c[i - 1]
        gi, li = max(ch, 0), max(-ch, 0)
        if i <= n:
            g += gi / n
            l += li / n
            out.append(None if i < n else round(100 - 100 / (1 + g / max(l, 1e-9)), 1))
        else:
            g = (g * (n - 1) + gi) / n
            l = (l * (n - 1) + li) / n
            out.append(round(100 - 100 / (1 + g / max(l, 1e-9)), 1))
    return out


def macd(c, f=12, s=26, sig=9):
    ef, es = ema(c, f), ema(c, s)
    m = [None if a is None or b is None else round(a - b, 3) for a, b in zip(ef, es)]
    vals = [x for x in m if x is not None]
    sg = ema(vals, sig) if vals else []
    pad = len(m) - len(vals)
    sgl = [None] * pad + sg
    hist = [None if a is None or b is None else round(a - b, 3) for a, b in zip(m, sgl)]
    return m, sgl, hist


def boll(c, n=20, k=2):
    mid = sma(c, n)
    up, dn = [], []
    for i in range(len(c)):
        if mid[i] is None:
            up.append(None)
            dn.append(None)
            continue
        w = c[i - n + 1:i + 1]
        sd = (sum((x - mid[i]) ** 2 for x in w) / n) ** 0.5
        up.append(round(mid[i] + k * sd, 2))
        dn.append(round(mid[i] - k * sd, 2))
    return up, mid, dn


def scene(roman, hindi, *shots, mn=None):
    s = {"say": [roman, hindi], "shots": [dict(sh, at=sh.get("at", 0)) for sh in shots]}
    if mn:
        s["min"] = mn
    return s


def chart(data, heading, **kw):
    return dict(type="chart", mode="custom", data=data, heading=heading, **kw)


def title(*lines, **kw):
    return dict(type="title", lines=[{"t": t, "s": s, **({"size": z} if z else {})} for t, s, z in
                                    [(l + (None,))[:3] if isinstance(l, tuple) else (l, "big", None) for l in lines]], **kw)


def day_scene(n, topic_roman, topic_hi):
    return scene(f"Day {NUM[n]}. Aaj ka concept: *{topic_roman}*.", f"[excited] डे {NUM_HI[n]}। आज का कॉन्सेप्ट: {topic_hi}!",
                 {"type": "day"}, mn=3.2)


def pdf_scene(keyword, pdf_title, roman, hindi):
    return scene(roman, hindi, {"type": "pdf", "keyword": keyword, "title": pdf_title}, mn=4.4)


def done_scene(n, nxt_roman, nxt_hi, tease_roman="", tease_hi=""):
    r = f"Day {NUM[n]} complete. Kal Day {NUM[n + 1]}: *{nxt_roman}*. {tease_roman} Follow kar lo, miss mat karna.".replace("  ", " ")
    h = f"[excited] डे {NUM_HI[n]} कम्प्लीट! कल, डे {NUM_HI[n + 1]}: {nxt_hi}। {tease_hi} फ़ॉलो कर लो, मिस मत करना।".replace("  ", " ")
    return scene(r, h, {"type": "done"}, mn=5.0)


def episode(n, topic, nxt, cover, scenes, caption, data):
    ep = {"series": SERIES, "day": n, "of": 30, "topic": topic, "next": nxt, "accent": "gold", "voice_env": VOICE,
          "data": data, "cover": cover, "scenes": scenes, "caption": caption}
    p = os.path.join(OUT, f"day{n:02d}.json")
    json.dump(ep, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(p, "a").write("\n")
    chars = sum(len(s["say"][1]) for s in scenes)
    print(f"[EP] {p}: {len(scenes)} scenes, {chars} voice chars")
    return ep


def caption(hook, n, topic_caps, bullets, keyword, kw_line, share, nxt_n_topic, tags):
    lines = [hook, "", f"DAY {n:02d}/30: {topic_caps}", ""] + bullets + [""]
    if keyword:
        lines.append(f"📄 {kw_line} Comment karo \"{keyword}\" 👇")
    lines += ["🔖 Save karo, chart dekhte waqt kaam aayega", f"📤 {share}", f"➡️ Follow karo, kal {nxt_n_topic}", "",
              "Sirf education ke liye. Investment advice nahi. Example prices hain.", "", tags]
    return "\n".join(lines)
