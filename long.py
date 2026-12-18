"""Long-form YouTube lesson (16:9) in parallel pieces.

python long.py prep  content/long/week1.json work/     -> work/props.json, work/audio.wav, work/meta.json, YouTube texts
python long.py part  work/ <k> <n> work/part_<k>.mp4   -> frames of piece k of n (Remotion composition "Long")
python long.py mux   work/ out/long.mp4                -> joins the pieces and adds the audio
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

import cine

HERE = os.path.dirname(os.path.abspath(__file__))
sys.stdout.reconfigure(line_buffering=True)  # live logs on Actions (also see PYTHONUNBUFFERED)


def fmt(t):
    t = int(t)
    return f"{t // 3600}:{t // 60 % 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def overlay(ep, ep_path):
    """3D pops layer kept beside the script: content/long/pops/<name>.json maps scene index ->
    {pops: [...], explain: heading, hstyle}. 'explain' swaps a plain title shot for the pops layout."""
    path = os.path.join(os.path.dirname(ep_path), "pops", os.path.basename(ep_path))
    if not os.path.exists(path):
        return
    for k, v in json.load(open(path, encoding="utf-8")).items():
        if k.startswith("_"):
            continue
        sc = ep["scenes"][int(k)]
        sc["pops"] = v.get("pops", [])
        if v.get("explain") and [x.get("type") for x in sc.get("shots", [])] == ["title"]:
            sc["shots"] = [{"at": 0, "type": "explain", "heading": v["explain"], **({"hstyle": v["hstyle"]} if v.get("hstyle") else {})}]
    print(f"[LONG] pops overlay: {path}")


def prep(ep_path, work):
    os.makedirs(work, exist_ok=True)
    ep = json.load(open(ep_path, encoding="utf-8"))
    overlay(ep, ep_path)
    tl, buf = cine.build(ep)
    if not tl.get("voiced") and not os.environ.get("ALLOW_SILENT"):
        sys.exit("[LONG] no voice was made (TTS limit?), stopping instead of rendering a silent video")
    total = tl["total"]
    json.dump({"tl": tl}, open(os.path.join(work, "props.json"), "w", encoding="utf-8"), ensure_ascii=False)
    fx = os.path.join(work, "fx.wav")
    with wave.open(fx, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(cine.SR)
        w.writeframes((np.clip(buf, -1, 1) * 32000).astype(np.int16).tobytes())
    out = os.path.join(work, "audio.wav")
    vol = float(os.environ.get("MUSIC_VOL", "0.13"))
    fade = f"afade=t=in:d=0.1,afade=t=out:st={total - 2:.2f}:d=2"
    cmd = [cine._ff(), "-y", "-v", "error", "-i", fx]
    if tl.get("music"):
        cmd += ["-stream_loop", "-1", "-i", tl["music"], "-filter_complex",
                f"[1:a]atrim=0:{total:.2f},aresample=48000,volume={vol}[m];[0:a]aresample=48000,asplit[v][sc];"
                f"[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=15:release=350[md];"
                f"[md][v]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},{fade}[a]", "-map", "[a]"]
    else:
        cmd += ["-af", f"atrim=0:{total:.2f},{fade}"]
    subprocess.run(cmd + ["-ar", "48000", out], check=True)
    yt = ep.get("yt", {})
    chap = "\n".join(f"{fmt(c['t0'])} {c['title']}" for c in tl.get("chapters", []))
    desc = (yt.get("description", "").replace("{CHAPTERS}", chap)).strip()
    meta = {"total": total, "frames": int(round(total * cine.FPS)), "title": yt.get("title", ""), "tags": yt.get("tags", []),
            "description": desc, "chapters": tl.get("chapters", [])}
    json.dump(meta, open(os.path.join(work, "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(os.path.join(work, "description.txt"), "w", encoding="utf-8").write(f"{meta['title']}\n\n{desc}\n\nTags: {', '.join(meta['tags'])}\n")
    print(f"[LONG] {total:.1f}s, {meta['frames']} frames, {len(meta['chapters'])} chapters")


def part(work, k, n, out):
    meta = json.load(open(os.path.join(work, "meta.json")))
    fr = meta["frames"]
    a, b = fr * k // n, fr * (k + 1) // n - 1
    rcmd = ["npx", "remotion", "render", "src/index.ts", "Long", os.path.abspath(out), f"--props={os.path.abspath(os.path.join(work, 'props.json'))}",
            "--log=error", f"--frames={a}-{b}", f"--concurrency={os.environ.get('REMOTION_CONCURRENCY', '4')}", "--muted"]
    if os.environ.get("CHROME_PATH"):
        rcmd.append(f"--browser-executable={os.environ['CHROME_PATH']}")
    subprocess.run(rcmd, cwd=os.path.join(HERE, "remotion"), check=True)
    print(f"[LONG] part {k + 1}/{n}: frames {a}-{b}")


def mux(work, out):
    parts = sorted([p for p in os.listdir(work) if re.match(r"part_\d+\.mp4$", p)], key=lambda p: int(re.findall(r"\d+", p)[0]))
    lst = os.path.join(work, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(os.path.join(work, p))}'\n" for p in parts))
    meta = json.load(open(os.path.join(work, "meta.json")))
    subprocess.run([cine._ff(), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(work, "audio.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{meta['total']:.2f}",
                    "-movflags", "+faststart", out], check=True)
    print(f"[LONG] {out}: {len(parts)} parts joined")


if __name__ == "__main__":
    cmd, *a = sys.argv[1:]
    if cmd == "prep":
        prep(a[0], a[1])
    elif cmd == "part":
        part(a[0], int(a[1]), int(a[2]), a[3])
    elif cmd == "mux":
        mux(a[0], a[1])
