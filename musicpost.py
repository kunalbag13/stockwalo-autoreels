"""Music for image posts. The Instagram API cannot attach library music to photos, so these turn images into short
videos with a royalty-free track (Pixabay licence: free, no attribution needed).

    python musicpost.py cover   <slide01.jpg> <music.mp3> <out.mp4>          # 7 s animated first slide for a carousel
    python musicpost.py slides  <music.mp3> <out.mp4> <slide01.jpg> ...      # 9:16 slideshow reel, ~3 s per slide
    python musicpost.py single  <image.jpg> <music.mp3> <out.mp4> [seconds]  # 9:16 reel from one image (gold rates)
"""
import os
import subprocess
import sys
import tempfile
from datetime import date as _date

import numpy as np

# Royalty-free tracks (Pixabay Content License: free for commercial use, no attribution needed). Rotates daily.
TRACKS = {
    "phonk_hard": ("Phonk Hard · Sub_Clair", "https://cdn.pixabay.com/audio/2026/10/22/audio_947593963a.mp3"),
    "trap_beat": ("Trap Beat · ViacheslavStarostin", "https://cdn.pixabay.com/audio/2026/11/19/audio_800c67eac9.mp3"),
    "trap_hype": ("Trap Hype Beat · APALONBeats", "https://cdn.pixabay.com/audio/2026/07/29/audio_d4db8ba7de.mp3"),
    "bouncy_trap": ("Bouncy Trap Hip Hop · LightBeatsMusic", "https://cdn.pixabay.com/audio/2026/12/11/audio_f369f8e33f.mp3"),
    "aggressive_trap": ("Aggressive Trap Beat · vaitsez", "https://cdn.pixabay.com/audio/2026/09/20/audio_151fbc30a0.mp3"),
    "latino_trap": ("Latino Trap Beat · vaitsez", "https://cdn.pixabay.com/audio/2026/08/21/audio_c80c15ec05.mp3"),
}
CACHE = os.path.expanduser("~/.cache/stockwalo-music")


def track_for(day, shift=0):
    """Track name for a YYYY-MM-DD date; shift gives a different track for a second post the same day."""
    names = list(TRACKS)
    return names[(_date.fromisoformat(day).toordinal() + shift) % len(names)]


def get_track(name):
    """Local mp3 path (downloads once), or None. Tries the other tracks if this one fails."""
    import requests
    os.makedirs(CACHE, exist_ok=True)
    names = [name] + [n for n in TRACKS if n != name]
    for n in names:
        p = os.path.join(CACHE, n + ".mp3")
        if os.path.exists(p) and os.path.getsize(p) > 100_000:
            return p
        try:
            r = requests.get(TRACKS[n][1], headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            if r.ok and len(r.content) > 100_000:
                open(p, "wb").write(r.content)
                return p
            print(f"[MUSIC] {n}: HTTP {r.status_code}")
        except Exception as e:
            print(f"[MUSIC] {n}: {e}")
    return None


def best_start(music, dur, search=75):
    """Start offset (s) of the loudest dur-second window in the first `search` seconds: lands on the beat drop."""
    sr = 4000
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-t", str(search), "-i", music, "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    if len(x) < sr * (dur + 1):
        return 0
    sec = np.sqrt(np.add.reduceat(x * x, np.arange(0, len(x), sr)) / sr)  # loudness per second
    w = int(dur)
    sums = np.convolve(sec, np.ones(w), "valid")
    return int(np.argmax(sums[: len(sec) - w]))

FPS = 30
BG = "0x05070a"


def ffmpeg():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def run(args):
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", *args], check=True)


def audio_args(music, dur, start=0):
    fade = max(dur - 1.0, 0.1)
    return (["-ss", str(start), "-i", music],
            ["-filter:a", f"volume=0.85,afade=t=in:d=0.3,afade=t=out:st={fade}:d=1.0", "-c:a", "aac", "-b:a", "160k"])


def zoom(img, w, h, dur, out, z0=1.0, z1=1.06, box=None):
    """Slow push-in on one image. box=(bw, bh): image placed on a dark canvas w x h (for 4:5 on 9:16)."""
    n = int(dur * FPS)
    bw, bh = box or (w, h)
    zp = (f"scale={bw * 2}:{bh * 2},zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
          f":d={n}:s={bw}x{bh}:fps={FPS}")
    vf = zp if not box else f"{zp},pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color={BG}"
    run(["-loop", "1", "-i", img, "-vf", vf + ",format=yuv420p", "-t", str(dur), "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-an", out])


def mux(video, music, dur, out):
    a_in, a_out = audio_args(music, dur, best_start(music, dur))
    run(["-i", video, *a_in, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *a_out, "-t", str(dur), "-shortest",
         "-movflags", "+faststart", out])


def length(media):
    """Duration in seconds, read from ffmpeg's own header line (imageio-ffmpeg ships no ffprobe)."""
    err = subprocess.run([ffmpeg(), "-i", media], capture_output=True, text=True).stderr
    h, m, s = err.split("Duration: ")[1].split(",")[0].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def score(videos, music, outdir):
    """Lay the track over the silent slide videos, running on from slide to slide.
    Without a track the slides get a silent audio stream. Returns the new paths."""
    durs = [length(v) for v in videos]
    at = min(best_start(music, 20), max(0, length(music) - sum(durs))) if music else 0
    outs = []
    for v, dur in zip(videos, durs):
        out = os.path.join(outdir, os.path.basename(v))
        src = ["-ss", f"{at:.2f}", "-i", music] if music else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        run(["-i", v, *src, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-af", f"volume=0.85,afade=t=in:d=0.15,afade=t=out:st={dur - 0.3:.2f}:d=0.3,apad", "-c:a", "aac", "-b:a", "128k",
             "-t", f"{dur:.2f}", "-movflags", "+faststart", out])
        at += dur
        outs.append(out)
    return outs


def cover(slide, music, out, dur=7):
    t = tempfile.mkdtemp()
    zoom(slide, 1080, 1350, dur, f"{t}/v.mp4", 1.0, 1.08)
    mux(f"{t}/v.mp4", music, dur, out)


def single(img, music, out, dur=9):
    t = tempfile.mkdtemp()
    zoom(img, 1080, 1920, dur, f"{t}/v.mp4", 1.0, 1.05, box=(1080, 1350))
    mux(f"{t}/v.mp4", music, dur, out)


def slides(music, out, imgs, per=3.0, xf=0.4):
    t = tempfile.mkdtemp()
    parts = []
    for i, img in enumerate(imgs):
        p = f"{t}/p{i}.mp4"
        zoom(img, 1080, 1920, per + xf, p, 1.0, 1.04, box=(1080, 1350))
        parts.append(p)
    # crossfade the pieces into one video
    inputs, chain, last, off = [], [], "0:v", per
    for p in parts:
        inputs += ["-i", p]
    for i in range(1, len(parts)):
        lbl = f"v{i}"
        chain.append(f"[{last}][{i}:v]xfade=transition=slideleft:duration={xf}:offset={off:.2f}[{lbl}]")
        last, off = lbl, off + per
    dur = per * len(parts) + xf
    run([*inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-c:v", "libx264", "-preset", "medium",
         "-crf", "21", "-pix_fmt", "yuv420p", f"{t}/v.mp4"])
    mux(f"{t}/v.mp4", music, dur, out)


def preview(out, secs=8):
    """One mp3 with every track's best part, a short gap between them, in rotation order."""
    t = tempfile.mkdtemp()
    parts = []
    for i, n in enumerate(TRACKS):
        p = get_track(n)
        if not p:
            continue
        q = f"{t}/{i}.wav"
        run(["-ss", str(best_start(p, secs)), "-t", str(secs), "-i", p, "-af",
             f"afade=t=in:d=0.2,afade=t=out:st={secs - 0.8}:d=0.8,apad=pad_dur=1", "-ar", "44100", "-ac", "2", q])
        parts.append(q)
        print(f"[MUSIC] {i + 1}. {TRACKS[n][0]}")
    open(f"{t}/l.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["-f", "concat", "-safe", "0", "-i", f"{t}/l.txt", "-c:a", "libmp3lame", "-b:a", "160k", out])


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "preview":
        preview(sys.argv[2])
        sys.exit()
    if k == "cover":
        cover(sys.argv[2], sys.argv[3], sys.argv[4])
    elif k == "slides":
        slides(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif k == "single":
        single(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 9)
    else:
        sys.exit(__doc__)
    print("[MUSIC]", sys.argv[-1] if k != "slides" else sys.argv[3])
