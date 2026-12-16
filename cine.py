"""Cinematic series Reels ("Share Market Zero Se: 30 Din").

An episode is a JSON file in content/series30/ with a list of scenes (types drawn by cine/engine.js).
Each scene has say = [roman Hinglish caption with *keywords*, Devanagari line for the voice].
Steps: voice every line -> scene lengths follow the voice -> word-by-word captions -> frames drawn in headless
Chromium (cine/render.cjs) -> ffmpeg adds voice, whooshes and soft music.

python cine.py content/series30/day01.json out/day01.mp4 [--silent] [--stills 1,5,9]
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30
SR = 48000
MIN_DUR = {"hookline": 3.6, "daytitle": 2.8, "daydone": 4.8, "pdf": 4.0, "candleform": 4.5, "pricepath": 4.5,
           "wick": 4.0, "pair": 3.8, "chart": 3.5}
VOFF = 0.15  # voice starts this long after the cut


def _ff():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def _words(roman):
    # a highlight that spans words "*chhota sa hissa*": mark every word inside the stars
    inside, res = False, []
    for tok in roman.split():
        starts, ends = tok.startswith("*"), tok.rstrip(".,?!…:").endswith("*")
        w = tok.replace("*", "")
        if not w:
            continue
        res.append((w, inside or starts))
        if starts and not ends:
            inside = True
        elif ends:
            inside = False
    return res


def _sfx():
    """Whoosh (cut), boom (hook), pop (UI tap): synthesised so no sound files are needed."""
    r = np.random.default_rng(3)
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    noise = r.standard_normal(n).astype(np.float32)
    # band sweep: cumulative low-pass with a moving coefficient
    a = np.interp(t, [0, 0.3, 0.55], [0.02, 0.35, 0.05])
    y = np.zeros(n, np.float32)
    acc = 0.0
    for i in range(n):
        acc += a[i] * (noise[i] - acc)
        y[i] = acc
    env = np.sin(np.pi * np.clip(t / 0.55, 0, 1)) ** 2
    whoosh = (y * env)
    whoosh *= 0.32 / (np.max(np.abs(whoosh)) + 1e-9)
    tb = np.arange(int(0.9 * SR)) / SR
    boom = (np.sin(2 * np.pi * (55 + 40 * np.exp(-tb * 8)) * tb) * np.exp(-tb * 4.5)).astype(np.float32) * 0.5
    tp = np.arange(int(0.12 * SR)) / SR
    pop = (np.sin(2 * np.pi * 900 * tp) * np.exp(-tp * 40)).astype(np.float32) * 0.25
    return whoosh.astype(np.float32), boom, pop


def build(ep, silent=False):
    """Returns (timeline dict, mixed voice+sfx float32 buffer or None)."""
    scenes = ep["scenes"]
    lines = [s["say"][1] for s in scenes]
    audio = None
    if not silent:
        import voice
        for k, v in (ep.get("voice_env") or {}).items():
            os.environ.setdefault(k, str(v))
        audio, _ = voice.speak(lines)
    t0, groups, out = 0.0, [], []
    clips = []
    for i, s in enumerate(scenes):
        roman = s["say"][0]
        ws = _words(roman)
        if audio:
            a = audio[i]
            ln = len(a) / SR
        else:  # no voice: reading speed of a fast Hinglish narrator
            a, ln = None, max(1.2, len(ws) / 2.9)
        dur = max(MIN_DUR.get(s.get("viz") or s.get("type", ""), 2.6), VOFF + ln + 0.45)
        sc = {k: v for k, v in s.items() if k != "say"}
        sc.update(start=round(t0, 3), dur=round(dur, 3))
        out.append(sc)
        if a is not None:
            clips.append((t0 + VOFF, a))
        # words spread over the line by length; groups of up to 3, broken at punctuation
        tot = sum(len(w) + 2 for w, _ in ws)
        tt, cur = t0 + VOFF, []
        for w, hi in ws:
            dw = ln * (len(w) + 2) / tot
            cur.append({"w": w.upper(), "hi": hi, "t0": round(tt, 3)})
            tt += dw
            if len(cur) == 3 or w[-1] in ".,?!…:":
                groups.append({"t0": cur[0]["t0"], "t1": round(tt + 0.05, 3), "words": cur})
                cur = []
        if cur:
            groups.append({"t0": cur[0]["t0"], "t1": round(tt + 0.05, 3), "words": cur})
        t0 += dur
    for a, b in zip(groups, groups[1:]):  # no gaps between groups inside a line
        if b["t0"] - a["t1"] < 0.35:
            a["t1"] = b["t0"]
    total = round(t0 + 0.3, 3)
    tl = {"fps": FPS, "total": total, "seed": ep.get("day", 1) * 7 + 1, "day": ep["day"], "of": ep.get("of", 30),
          "series": ep.get("series", ""), "next": ep.get("next", ""), "topic": ep.get("topic", ""),
          "accent": ep.get("accent", "gold"), "scenes": out, "groups": groups}
    whoosh, boom, pop = _sfx()
    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(at, clip, gain=1.0):
        i = int(at * SR)
        j = min(len(buf), i + len(clip))
        buf[i:j] += clip[:j - i] * gain

    for sc in out[1:]:
        add(max(0, sc["start"] - 0.3), whoosh)
    for sc in out:
        if sc.get("viz") == "pdf":
            add(sc["start"] + 2.5, pop)
        if sc.get("viz") == "daydone":
            add(sc["start"] + 0.45, pop)
        if sc.get("viz") == "hookline" or (sc.get("text") and any(x.get("s") == "red" for x in sc["text"])):
            add(sc["start"] + 0.05, boom, 0.7)
    for at, a in clips:
        add(at, a, 1.0)
    return tl, buf


def render(ep_path, out_path, silent=False, stills=None):
    ep = json.load(open(ep_path, encoding="utf-8"))
    tl, buf = build(ep, silent=silent)
    tmp = tempfile.mkdtemp()
    tlp = os.path.join(tmp, "timeline.json")
    json.dump(tl, open(tlp, "w", encoding="utf-8"), ensure_ascii=False)
    node = ["node", os.path.join(HERE, "cine", "render.cjs"), tlp]
    if stills:
        os.makedirs(out_path, exist_ok=True)
        subprocess.run(node + ["--stills", stills, out_path], check=True)
        return {"stills": out_path, "seconds": tl["total"]}
    wav = os.path.join(tmp, "fx.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32000).astype(np.int16).tobytes())
    import reel_engine
    track = reel_engine.pick_track(ep.get("day", 1))
    total = tl["total"]
    fade = f"afade=t=in:d=0.1,afade=t=out:st={total - 1.0:.2f}:d=1.0"
    cmd = [_ff(), "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
           "-i", wav]
    if track:
        start, _ = reel_engine.analyse(track)
        cmd += ["-ss", f"{start:.2f}", "-i", track, "-filter_complex",
                f"[2:a]atrim=0:{total:.2f},volume=0.10[m];[1:a]aresample=48000[v];"
                f"[m][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},{fade}[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a", "-af", f"atrim=0:{total:.2f},{fade}"]
    cmd += ["-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-r", str(FPS), "-t", f"{total:.2f}",
            "-movflags", "+faststart", out_path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nd = subprocess.Popen(node, stdout=ff.stdin)
    nd.wait()
    ff.stdin.close()
    ff.wait()
    if nd.returncode or ff.returncode:
        raise RuntimeError(f"render failed (node {nd.returncode}, ffmpeg {ff.returncode})")
    cap = ep.get("caption", "")
    if cap:
        open(re.sub(r"\.mp4$", "_caption.txt", out_path), "w", encoding="utf-8").write(cap)
    return {"path": out_path, "seconds": total, "voice": not silent and bool(np.any(buf))}


if __name__ == "__main__":
    args = sys.argv[1:]
    silent = "--silent" in args
    stills = None
    if "--stills" in args:
        stills = args[args.index("--stills") + 1]
    pos = [a for a in args if not a.startswith("--") and a != stills]
    print(render(pos[0], pos[1], silent=silent, stills=stills))
