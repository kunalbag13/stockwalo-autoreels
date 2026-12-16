"""Make short voice samples (same 3 lines) with different ElevenLabs settings/models so Kunal can pick by ear.
Writes out/voice_<name>.mp3 and out/voice_all.mp3 (all in a row with a short beep between)."""
import os
import subprocess

import numpy as np
import requests

import voice

L = ["मार्केट के पूरे तीन सौ पचहत्तर मिनट की लड़ाई… सिर्फ़ एक कैंडल में छुपी होती है।",
     "इसे पढ़ना आ गया, तो चार्ट ख़ुद बोलने लगेगा।",
     "नहीं। कैंडल कल का फ़्यूचर नहीं बताती। बिना कन्फ़र्मेशन के ट्रेड लेना, डेंजरस है।"]
L3 = ["[excited] मार्केट के पूरे तीन सौ पचहत्तर मिनट की लड़ाई… [dramatic pause] सिर्फ़ एक कैंडल में छुपी होती है!",
      "[confident] इसे पढ़ना आ गया, तो चार्ट ख़ुद बोलने लगेगा।",
      "[firmly] नहीं! [serious] कैंडल कल का फ़्यूचर नहीं बताती। बिना कन्फ़र्मेशन के ट्रेड लेना… डेंजरस है।"]

# Hindi male voices from the ElevenLabs Voice Library (found 16 Dec, searched "energetic", Hindi, male)
LIB = {"bunty_reel_king": "FZkK3TvQ0pjyDmT8fzIW", "viraj_energetic": "iWNf11sz1GrUE4ppxTOL",
       "rian_energetic": "IvLWq57RKibBrqZGpQrC", "vagmin_social": "grKNBjgpv2Ieen77CQvy", "akshat_influencer": "03reJ4gSgijKZDHx9KEK"}
HYPE = {"stability": 0.32, "similarity_boost": 0.8, "style": 0.6, "speed": 1.1}
OPTS = {f"{i + 7}_{n}": ("eleven_multilingual_v2", L, HYPE, vid) for i, (n, vid) in enumerate(LIB.items())}
OPTS["12_bunty_v3"] = ("eleven_v3", L3, {"stability": 0.0, "similarity_boost": 0.8}, LIB["bunty_reel_king"])


def eleven(model, lines, vs, name, vid=None):
    key, vid = os.environ["ELEVENLABS_API_KEY"], vid or os.environ["ELEVENLABS_VOICE_ID"]
    parts = []
    for i, t in enumerate(lines):
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                          headers={"xi-api-key": key}, json={"text": t, "model_id": model, "voice_settings": vs}, timeout=120)
        if r.status_code != 200:
            print(f"[VT] {name} line {i}: HTTP {r.status_code} {r.text[:200]}")
            return None
        p = f"/tmp/{name}_{i}.mp3"
        open(p, "wb").write(r.content)
        parts.append(voice._load(p))
    return parts


def save(parts, path, punch=False):
    gap = np.zeros(int(0.35 * voice.SR), np.float32)
    a = np.concatenate([np.concatenate([p, gap]) for p in parts])
    raw = "/tmp/x.f32"
    a.astype(np.float32).tofile(raw)
    af = "loudnorm=I=-14:TP=-1"
    if punch:  # radio-style energy: tighter dynamics + presence
        af = "highpass=f=90,equalizer=f=3200:t=q:w=1.2:g=4,acompressor=threshold=-20dB:ratio=4:attack=5:release=60:makeup=4," + af
    subprocess.run([voice._ff(), "-v", "error", "-y", "-f", "f32le", "-ar", str(voice.SR), "-ac", "1", "-i", raw,
                    "-af", af, "-ar", "44100", "-b:a", "160k", path], check=True)
    return a


os.makedirs("out", exist_ok=True)
done = []
for name, (model, lines, vs, vid) in OPTS.items():
    parts = eleven(model, lines, vs, name, vid)
    if parts:
        save(parts, f"out/voice_{name}.mp3", punch=True)
        done.append(name)
if os.environ.get("WITH_EDGE"):
  try:
    os.environ["VOICE"], os.environ["VOICE_RATE"] = "hi-IN-MadhurNeural", "+18%"
    import importlib
    importlib.reload(voice)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        save(voice._edge(L, tmp), "out/voice_6_free_microsoft.mp3")
        done.append("6_free_microsoft")
  except Exception as e:
    print("[VT] edge failed", e)
print("[VT] made:", done)
