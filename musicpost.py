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
    fade = max(dur - 1.2, 0.1)
    return (["-ss", str(start), "-i", music],
            ["-filter:a", f"volume=0.8,afade=t=in:d=0.6,afade=t=out:st={fade}:d=1.2", "-c:a", "aac", "-b:a", "160k"])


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
    a_in, a_out = audio_args(music, dur)
    run(["-i", video, *a_in, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *a_out, "-t", str(dur), "-shortest",
         "-movflags", "+faststart", out])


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


if __name__ == "__main__":
    k = sys.argv[1]
    if k == "cover":
        cover(sys.argv[2], sys.argv[3], sys.argv[4])
    elif k == "slides":
        slides(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif k == "single":
        single(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 9)
    else:
        sys.exit(__doc__)
    print("[MUSIC]", sys.argv[-1] if k != "slides" else sys.argv[3])
