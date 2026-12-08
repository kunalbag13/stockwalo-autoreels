"""Hinglish voiceover for Reels (free, no API key).

speak(lines) -> list of (samples float32 mono 48 kHz) per line, or None if no engine works.
Each line is spoken from Devanagari text (Hindi voices read it far better than Roman Hinglish).

Engines, in order:
  0. ElevenLabs Kunal's own voice (only if secrets ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID are set; ~600 chars per Reel)
  1. edge-tts   Microsoft neural voice hi-IN-MadhurNeural (best quality, needs speech.platform.bing.com)
  2. piper      offline hi_IN voice (downloads ~60 MB once from the sherpa-onnx GitHub release, then cached)
VOICE_ENGINE=eleven|edge|piper|off forces one. If ElevenLabs fails (credits over, key wrong) the next engine is used. VOICE=<edge voice name> changes the edge voice.
"""
import os
import shutil
import subprocess
import tarfile
import tempfile
import wave

import numpy as np

SR = 48000
EDGE_VOICE = os.environ.get("VOICE", "hi-IN-MadhurNeural")
EDGE_RATE = os.environ.get("VOICE_RATE", "+10%")
PIPER_NAME = os.environ.get("PIPER_VOICE", "hi_IN-rohan-medium")
PIPER_URL = "https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-{n}.tar.bz2"
CACHE = os.path.expanduser(os.environ.get("VOICE_CACHE", "~/.cache/stockwalo-voice"))


def _ff():
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return "ffmpeg"


def _load(path):
    """Any audio file -> float32 mono 48 kHz, with leading/trailing silence trimmed."""
    raw = subprocess.run([_ff(), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32).copy()
    loud = np.where(np.abs(a) > 0.01)[0]
    if len(loud):
        a = a[max(0, loud[0] - 800): loud[-1] + 2400]
    peak = float(np.max(np.abs(a))) if len(a) else 0
    return a * (0.9 / peak) if peak > 0 else a


def _eleven(lines, tmp):
    import requests
    key, vid = os.environ.get("ELEVENLABS_API_KEY", "").strip(), os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if not key or not vid:
        raise RuntimeError("ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID not set")
    outs = []
    for i, t in enumerate(lines):
        body = {"text": t, "model_id": (os.environ.get("ELEVENLABS_MODEL") or "eleven_multilingual_v2"),
                "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.2,
                                   "speed": float(os.environ.get("ELEVENLABS_SPEED") or "1.08")},
                "previous_text": lines[i - 1] if i else None, "next_text": lines[i + 1] if i + 1 < len(lines) else None}
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                          headers={"xi-api-key": key, "Content-Type": "application/json"}, json=body, timeout=90)
        if r.status_code != 200:
            raise RuntimeError(f"ElevenLabs HTTP {r.status_code}: {r.text[:200]}")
        p = os.path.join(tmp, f"x{i}.mp3")
        open(p, "wb").write(r.content)
        outs.append(_load(p))
    return outs


def _edge(lines, tmp):
    import asyncio
    import edge_tts

    async def one(text, out):
        kw = {"proxy": os.environ.get("HTTPS_PROXY")} if os.environ.get("HTTPS_PROXY") else {}
        await edge_tts.Communicate(text, EDGE_VOICE, rate=EDGE_RATE, **kw).save(out)

    outs = []
    for i, t in enumerate(lines):
        p = os.path.join(tmp, f"e{i}.mp3")
        asyncio.run(one(t, p))
        outs.append(_load(p))
    return outs


def _piper_model():
    d = os.path.join(CACHE, f"vits-piper-{PIPER_NAME}")
    onnx = os.path.join(d, f"{PIPER_NAME}.onnx")
    if not os.path.exists(onnx):
        import requests
        os.makedirs(CACHE, exist_ok=True)
        tb = os.path.join(CACHE, "v.tar.bz2")
        with requests.get(PIPER_URL.format(n=PIPER_NAME), stream=True, timeout=120) as r:
            r.raise_for_status()
            with open(tb, "wb") as f:
                shutil.copyfileobj(r.raw, f)
        with tarfile.open(tb) as t:
            t.extractall(CACHE, filter="data")
        os.remove(tb)
    return onnx


def _piper(lines, tmp):
    try:
        from piper_tts import PiperVoice
    except ImportError:
        from piper import PiperVoice
    v = PiperVoice.load(_piper_model())
    try:
        from piper_tts import SynthesisConfig
    except ImportError:
        from piper import SynthesisConfig
    cfg = SynthesisConfig(length_scale=float(os.environ.get("PIPER_SPEED", "0.82")))
    outs = []
    for i, t in enumerate(lines):
        p = os.path.join(tmp, f"p{i}.wav")
        with wave.open(p, "wb") as w:
            v.synthesize_wav(t, w, syn_config=cfg)
        outs.append(_load(p))
    return outs


def speak(lines):
    want = os.environ.get("VOICE_ENGINE", "").strip().lower()
    if want == "off" or not lines:
        return None, None
    engines = [("edge", _edge), ("piper", _piper)]
    if os.environ.get("ELEVENLABS_API_KEY", "").strip():
        engines.insert(0, ("eleven", _eleven))
    if want:
        engines = [e for e in engines if e[0] == want]
    with tempfile.TemporaryDirectory() as tmp:
        for name, fn in engines:
            try:
                out = fn(lines, tmp)
                if all(len(a) > SR * 0.2 for a in out):
                    print(f"[VOICE] {name}: {len(out)} lines, {sum(len(a) for a in out) / SR:.1f}s")
                    return out, name
            except Exception as e:
                print(f"[VOICE] {name} failed: {str(e)[:160]}")
    return None, None


# ------------------------------------------------------------------ Hindi numbers (for the spoken script)
_U = ("शून्य एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस "
      "तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस "
      "उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन "
      "तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर "
      "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी "
      "चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे "
      "अट्ठानवे निन्यानवे").split()
assert len(_U) == 100


def hi_num(n):
    """Integer -> Hindi words, Indian system (crore, lakh, hazaar)."""
    n = int(n)
    if n < 100:
        return _U[n]
    parts = []
    for size, word in ((10 ** 7, "करोड़"), (10 ** 5, "लाख"), (1000, "हज़ार"), (100, "सौ")):
        if n >= size:
            parts += [hi_num(n // size), word]
            n %= size
    if n:
        parts.append(_U[n])
    return " ".join(parts)


def hi_year(y):
    """1990 -> उन्नीस सौ नब्बे, 2005 -> दो हज़ार पाँच."""
    y = int(y)
    if 1100 <= y < 2000:
        return f"{_U[y // 100]} सौ {_U[y % 100]}" if y % 100 else f"{_U[y // 100]} सौ"
    return hi_num(y)


def hi_lakh(rupees):
    """851355 -> 'लगभग साढ़े आठ लाख' style rough spoken amount."""
    lakh = rupees / 1e5
    if lakh >= 100:
        return f"लगभग {hi_num(round(lakh / 100))} करोड़"
    whole, frac = int(lakh), lakh - int(lakh)
    if frac < 0.15:
        return f"लगभग {hi_num(whole)} लाख"
    if frac < 0.4:
        return f"सवा {hi_num(whole)} लाख"
    if frac < 0.65:
        return f"साढ़े {hi_num(whole)} लाख" if whole >= 3 else f"लगभग {hi_num(whole)} लाख"
    if frac < 0.9:
        return f"पौने {hi_num(whole + 1)} लाख"
    return f"लगभग {hi_num(whole + 1)} लाख"
