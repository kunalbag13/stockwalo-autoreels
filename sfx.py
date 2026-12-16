"""Sound pack for series Reels, made once with ElevenLabs (sound effects + music) and cached on the runner.

get() -> dict name -> path of an mp3 (missing names fall back to the synthesised sounds in cine.py / the old music track).
Files live in ~/.cache/stockwalo-sfx (GitHub Actions cache), never in the public repo.
"""
import os

import requests

CACHE = os.path.expanduser(os.environ.get("SFX_CACHE", "~/.cache/stockwalo-sfx"))
SFX = {
    "whoosh": ("fast cinematic swoosh transition, clean, short, no music", 1.0),
    "impact": ("deep cinematic sub boom impact hit, dark, short tail", 1.6),
    "click": ("soft modern UI click tap, subtle", 0.5),
    "riser": ("short tense cinematic riser, airy, builds then stops", 2.0),
    "ding": ("soft positive notification chime, warm, short", 1.0),
}
PIXABAY = {
    "corporate_power": "https://cdn.pixabay.com/download/audio/2023/04/11/audio_7fdfc549c1.mp3?filename=vasilyatsevich-corporate-power-suspense-sci-fi-background-145902.mp3",
    "toxic_scydust": "https://cdn.pixabay.com/download/audio/2024/03/07/audio_12362ac83d.mp3?filename=audiorezout-toxic-scydust-dark-sci-fi-future-ambient-space-cinematic-trailer-194928.mp3",
    "exit_simulation": "https://cdn.pixabay.com/download/audio/2026/06/09/audio_ead191033f.mp3?filename=lux-aeterna-exit-the-simulation-slowed-cinematic-music-540645.mp3",
}
MUSIC = ("Dark minimal cinematic underscore for a finance education video. Slow pulsing analog synth bass, soft ticking "
         "percussion, warm pads, subtle piano notes, focused and premium, steady energy, no vocals, no drops.")


def _key():
    return os.environ.get("ELEVENLABS_API_KEY", "").strip()


def get():
    os.makedirs(CACHE, exist_ok=True)
    out = {}
    key = _key()
    for name, (prompt, sec) in SFX.items():
        path = os.path.join(CACHE, name + ".mp3")
        if not os.path.exists(path) and key:
            try:
                r = requests.post("https://api.elevenlabs.io/v1/sound-generation", headers={"xi-api-key": key},
                                  json={"text": prompt, "duration_seconds": sec, "prompt_influence": 0.6}, timeout=90)
                if r.ok and len(r.content) > 2000:
                    open(path, "wb").write(r.content)
                    print(f"[SFX] made {name}")
                else:
                    print(f"[SFX] {name} failed: HTTP {r.status_code} {r.text[:160]}")
            except Exception as e:
                print(f"[SFX] {name} failed: {e}")
        if os.path.exists(path):
            out[name] = path
    # Free-licence music beds from Pixabay (Pixabay Content License: free for videos, no credit needed)
    for name, url in PIXABAY.items():
        mp = os.path.join(CACHE, f"music_{name}.mp3")
        if not os.path.exists(mp):
            try:
                r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
                if r.ok and len(r.content) > 50000:
                    open(mp, "wb").write(r.content)
                    print(f"[SFX] downloaded music {name}")
                else:
                    print(f"[SFX] music {name}: HTTP {r.status_code}")
            except Exception as e:
                print(f"[SFX] music {name} failed: {e}")
        if os.path.exists(mp):
            out["music_" + name] = mp
    path = os.path.join(CACHE, "music_v1.mp3")
    if not os.path.exists(path) and key and os.environ.get("SFX_MUSIC", "0") == "1":
        try:
            r = requests.post("https://api.elevenlabs.io/v1/music", headers={"xi-api-key": key},
                              json={"prompt": MUSIC, "music_length_ms": 95000}, timeout=300)
            if r.ok and len(r.content) > 20000:
                open(path, "wb").write(r.content)
                print("[SFX] made music")
            else:
                print(f"[SFX] music failed: HTTP {r.status_code} {r.text[:200]}")
        except Exception as e:
            print(f"[SFX] music failed: {e}")
    if os.path.exists(path):
        out["music"] = path
    return out
