"""Cinematic series Reels ("Share Market Zero Se: 30 Din").

An episode is a JSON file in content/series30/ with a list of scenes (types drawn by cine/engine.js).
Each scene has say = [roman Hinglish caption with *keywords*, Devanagari line for the voice].
Steps: voice every line -> scene lengths follow the voice -> word-by-word captions -> frames drawn in headless
Remotion (remotion/, React + headless Chrome) -> ffmpeg adds voice, whooshes and soft music.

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
            if not os.environ.get(k):  # empty repo vars count as unset
                os.environ[k] = str(v)
        if ep.get("voice_engine") and not os.environ.get("VOICE_ENGINE"):
            os.environ["VOICE_ENGINE"] = ep["voice_engine"]
        brk = [i for i, s in enumerate(scenes) if s.get("chapter") or s.get("vbreak")] if ep.get("chapter_chunks") else None
        audio, _ = voice.speak(lines, brk)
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
        dur = max(s.get("min", MIN_DUR.get(s.get("viz") or s.get("type", ""), 2.4)), VOFF + ln + 0.4)
        sc = {k: v for k, v in s.items() if k != "say"}
        sc["shots"] = [dict(sh, data=ep["data"][sh["data"]]) if isinstance(sh.get("data"), str) else sh for sh in s.get("shots", [])]
        sc.update(start=round(t0, 3), dur=round(dur, 3))
        out.append(sc)
        if a is not None:
            clips.append((t0 + VOFF, a))
        # words spread over the line by length; groups of up to 3, broken at punctuation
        tot = sum(len(w) + 2 for w, _ in ws)
        tt, cur, sw = t0 + VOFF, [], []
        for w, hi in ws:
            dw = ln * (len(w) + 2) / tot
            cur.append({"w": w.upper(), "hi": hi, "t0": round(tt, 3)})
            sw.append((re.sub(r"[^a-z0-9]", "", w.lower()), tt))
            tt += dw
            if len(cur) == 3 or w[-1] in ".,?!…:":
                groups.append({"t0": cur[0]["t0"], "t1": round(tt + 0.05, 3), "words": cur})
                cur = []
        if cur:
            groups.append({"t0": cur[0]["t0"], "t1": round(tt + 0.05, 3), "words": cur})
        # long-form "pops" (icons/chips that appear on a spoken word): pop.on = the word, matched in order
        last = t0
        for pp in sc.get("pops", []):
            key = re.sub(r"[^a-z0-9]", "", str(pp.get("on", "")).lower())
            hit = next((x for w, x in sw if key and w.startswith(key) and x >= last - 1e-6), None)
            pp["t"] = round(hit if hit is not None else last + 0.3, 3)
            last = pp["t"]
        t0 += dur
    for a, b in zip(groups, groups[1:]):  # no gaps between groups inside a line
        if b["t0"] - a["t1"] < 0.35:
            a["t1"] = b["t0"]
    total = round(t0 + 0.3, 3)
    tl = {"fps": FPS, "total": total, "seed": ep.get("day", 1) * 7 + 1, "day": ep["day"], "of": ep.get("of", 30),
          "series": ep.get("series", ""), "next": ep.get("next", ""), "topic": ep.get("topic", ""),
          "accent": ep.get("accent", "gold"), "scenes": out, "groups": groups}
    tl["voiced"] = bool(audio)
    marks = [(sc["start"], sc["chapter"]) for sc in out if sc.get("chapter")]
    if marks:  # long-form: chapter spans for the progress bar and the YouTube description
        tl["chapters"] = [{"t0": a, "t1": (marks[k + 1][0] if k + 1 < len(marks) else total), "n": c["n"], "title": c["title"]}
                          for k, (a, c) in enumerate(marks)]
        tl["chapters"][0]["t0"] = 0
    whoosh, boom, pop = _sfx()
    pack = {}
    if not silent:
        try:
            import sfx
            import voice as _v
            pack = sfx.get()
            if "whoosh" in pack:
                whoosh = _v._load(pack["whoosh"]) * 0.45
            if "impact" in pack:
                boom = _v._load(pack["impact"]) * 0.75
            if "click" in pack:
                pop = _v._load(pack["click"]) * 0.6
        except Exception as e:
            print(f"[SFX] pack failed, using synthesised sounds: {e}")
    want = ep.get("music") or os.environ.get("MUSIC", "corporate_power")
    tl["music"] = pack.get("music_" + want) or pack.get("music")
    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(at, clip, gain=1.0):
        i = int(at * SR)
        j = min(len(buf), i + len(clip))
        buf[i:j] += clip[:j - i] * gain

    for sc in out:
        for sh in sc.get("shots", []):
            at = sc["start"] + sh["at"] * sc["dur"]
            if at > 0.1:
                add(max(0, at - 0.28), whoosh, 0.8)
    for sc in out:
        for sh in sc.get("shots", []):
            at = sc["start"] + sh["at"] * sc["dur"]
            typ = sh.get("type")
            if typ == "pdf":
                add(at + 52 / FPS, pop)
            if typ == "done":
                add(at + 10 / FPS, pop)
            if any(x.get("s") == "red" for x in sh.get("lines", [])) or sh.get("hstyle") == "red" or at < 0.05:
                add(at + 0.02, boom, 0.7)
    for sc in out:
        for pp in sc.get("pops", []):
            add(pp["t"], pop, 0.45)
    for at, a in clips:
        add(at, a, 1.0)
    return tl, buf


def cover(ep, out_jpg, rdir, rcmd, story=False):
    """Reel cover (grid thumbnail) in the same style; failures never stop the video."""
    try:
        cv = ep.get("cover") or {}
        ch = cv.get("chart")
        if ch and isinstance(ch.get("data"), str):
            ch = dict(ch, data=ep["data"][ch["data"]])
        props = {"day": ep["day"], "of": ep.get("of", 30), "topic": cv.get("title") or ep.get("topic", ""), "hook": cv.get("hook"), "chart": ch, "story": story}
        p = os.path.join(tempfile.mkdtemp(), "cover.json")
        json.dump(props, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        extra = [a for a in rcmd[5:] if a.startswith("--browser-executable")]
        subprocess.run(["npx", "remotion", "still", "src/index.ts", "Cover", out_jpg, f"--props={p}", "--log=error", "--image-format=jpeg",
                        "--jpeg-quality=92"] + extra, cwd=rdir, check=True)
        print("[CINE] cover", out_jpg)
    except Exception as e:
        print("[CINE] cover failed:", e)


def render(ep_path, out_path, silent=False, stills=None):
    ep = json.load(open(ep_path, encoding="utf-8"))
    tl, buf = build(ep, silent=silent)
    tmp = tempfile.mkdtemp()
    props = os.path.join(tmp, "props.json")
    json.dump({"tl": tl}, open(props, "w", encoding="utf-8"), ensure_ascii=False)
    rdir = os.path.join(HERE, "remotion")
    comp = ep.get("composition", "Episode")
    rcmd = ["npx", "remotion", "render", "src/index.ts", comp, f"--props={props}", "--log=error",
            f"--concurrency={os.environ.get('REMOTION_CONCURRENCY', '2')}"]
    if os.environ.get("CHROME_PATH"):
        rcmd.append(f"--browser-executable={os.environ['CHROME_PATH']}")
    if stills:
        os.makedirs(out_path, exist_ok=True)
        prev = os.path.join(out_path, "preview.mp4")
        subprocess.run(rcmd[:5] + [prev] + rcmd[5:] + ["--scale=0.5"], cwd=rdir, check=True)
        for s_ in stills.split(","):
            subprocess.run([_ff(), "-v", "error", "-y", "-ss", s_, "-i", prev, "-frames:v", "1", os.path.join(out_path, f"still_{s_}.jpg")], check=True)
        return {"stills": out_path, "seconds": tl["total"], "preview": prev}
    if comp == "Episode":
        cover(ep, os.path.abspath(os.path.splitext(out_path)[0] + "_cover.jpg"), rdir, rcmd)
        cover(ep, os.path.abspath(os.path.splitext(out_path)[0] + "_story.jpg"), rdir, rcmd, story=True)
    silent_mp4 = os.path.join(tmp, "video.mp4")
    subprocess.run(rcmd[:5] + [silent_mp4] + rcmd[5:], cwd=rdir, check=True)
    wav = os.path.join(tmp, "fx.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32000).astype(np.int16).tobytes())
    import reel_engine
    track = tl.get("music") or reel_engine.pick_track(ep.get("day", 1))
    music_vol = float(os.environ.get("MUSIC_VOL", "0.22")) if tl.get("music") else 0.10
    total = tl["total"]
    fade = f"afade=t=in:d=0.1,afade=t=out:st={total - 1.0:.2f}:d=1.0"
    cmd = [_ff(), "-y", "-v", "error", "-i", silent_mp4, "-i", wav]
    if track:
        start = 0.0 if tl.get("music") else reel_engine.analyse(track)[0]
        cmd += ["-ss", f"{start:.2f}", "-stream_loop", "-1", "-i", track, "-filter_complex",
                f"[2:a]atrim=0:{total:.2f},aresample=48000,volume={music_vol}[m];[1:a]aresample=48000,asplit[v][sc];"
                f"[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[md];"
                f"[md][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},{fade}[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a", "-af", f"atrim=0:{total:.2f},{fade}"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-c:v", "copy", "-t", f"{total:.2f}", "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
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
