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

# Round 3 (16 Dec): Kunal still prefers Aarush -> push Aarush harder (new Eleven v4 + hotter settings),
# plus the most-used Hindi male library voices of the narrator/ads type, found by name via the shared-voices API.
WANT = ["Viraj - Energetic, Clear", "Ranga - Powerful", "Krishna - Energetic", "Rudra - Intense", "Bunty - Loud"]
L4 = ["[excited] मार्केट के पूरे तीन सौ पचहत्तर मिनट की लड़ाई… [pause] सिर्फ़ एक कैंडल में छुपी होती है!",
      "[confident] इसे पढ़ना आ गया… तो चार्ट ख़ुद बोलने लगेगा!",
      "[shouting] नहीं! [serious] कैंडल कल का फ़्यूचर नहीं बताती। बिना कन्फ़र्मेशन के ट्रेड लेना… डेंजरस है।"]
HOT = {"stability": 0.22, "similarity_boost": 0.85, "style": 0.8, "speed": 1.15, "use_speaker_boost": True}
V3 = {"stability": 0.0, "similarity_boost": 0.85}


def models():
    try:
        r = requests.get("https://api.elevenlabs.io/v1/models", headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}, timeout=30)
        ids = [m["model_id"] for m in r.json()] if r.ok else []
        print("[VT] models:", r.status_code, ids)
        return ids
    except Exception as e:
        print("[VT] models failed", e)
        return []


def library():
    found = {}
    for q in ["energetic", "narrator", "powerful", "intense", "loud", ""]:
        try:
            r = requests.get("https://api.elevenlabs.io/v1/shared-voices", params={"language": "hi", "gender": "male", "search": q,
                             "sort": "cloned_by_count", "page_size": 60}, headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}, timeout=30)
            if not r.ok:
                print("[VT] shared-voices", r.status_code, r.text[:150])
                continue
            for v in r.json().get("voices", []):
                found.setdefault(v["name"], v["voice_id"])
        except Exception as e:
            print("[VT] shared-voices failed", e)
    print("[VT] library:", len(found), sorted(found)[:60])
    out = {}
    for w in WANT:
        hit = next((n for n in found if n.startswith(w)), None)
        if hit:
            out[w.split(" ")[0].lower() + "_" + w.split(" ")[2].strip(",").lower()] = found[hit]
    print("[VT] picked:", out)
    return out


# Hindi male library voices (ids read from the Voice Library page, 16 Dec; the API key can't list voices)
LIB = {"viraj_narrator": "FmBhnvP58BK0vz65OOj7", "ranga_powerful": "d0grukerEzs069eKIauC", "krishna_energetic": "m5qndnI7u4OAdXhH0Mr5",
       "rudra_documentary": "vIdhHAZdn1bGjKe1dFw8", "amit_explosive": "BTNeCNdXniCSbjEac5vd", "raju_clear": "zT03pEAEi0VHKciJODfn"}
OPTS = {f"{16 + i}_{n}_v4": ("eleven_v4", L4, V3, vid) for i, (n, vid) in enumerate(LIB.items())}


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
