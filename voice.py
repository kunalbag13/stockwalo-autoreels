"""Hinglish voiceover for Reels (free, no API key).

speak(lines) -> list of (samples float32 mono 48 kHz) per line, or None if no engine works.
Each line is spoken from Devanagari text (Hindi voices read it far better than Roman Hinglish).

Engines, in order (VOICE_ORDER=clone,eleven,edge,piper changes it):
  -1. clone     Kunal's own voice, cloned for free with Chatterbox Multilingual (MIT) on the GitHub runner CPU.
                Reference clip comes from secret VOICE_REF_B64 (base64 of a short opus/mp3 of his voice; the repo is
                public, so the recording itself is never committed).
  0. ElevenLabs Kunal's own voice (only if secrets ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID are set; ~600 chars per Reel)
  1. edge-tts   Microsoft neural voice hi-IN-MadhurNeural (best quality, needs speech.platform.bing.com)
  2. piper      offline hi_IN voice (downloads ~60 MB once from the sherpa-onnx GitHub release, then cached)
VOICE_ENGINE=eleven|edge|piper|off forces one. If ElevenLabs fails (credits over, key wrong) the next engine is used. VOICE=<edge voice name> changes the edge voice.
"""
import hashlib
import json
import os
import re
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


def _clone_ref(tmp):
    import base64
    b = os.environ.get("VOICE_REF_B64", "").strip()
    if not b:
        raise RuntimeError("VOICE_REF_B64 not set")
    raw = os.path.join(tmp, "ref_in")
    open(raw, "wb").write(base64.b64decode(b))
    ref = os.path.join(tmp, "ref.wav")
    subprocess.run([_ff(), "-v", "error", "-y", "-i", raw, "-ac", "1", "-ar", "24000", ref], check=True)
    return ref


def _clone(lines, tmp):
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(os.cpu_count() or 2)
    ref = _clone_ref(tmp)
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    outs = []
    for i, t in enumerate(lines):
        wav = m.generate(t, language_id="hi", audio_prompt_path=ref,
                         exaggeration=float(os.environ.get("CLONE_EXAGGERATION") or "0.55"),
                         cfg_weight=float(os.environ.get("CLONE_CFG") or "0.4"))
        p = os.path.join(tmp, f"c{i}.wav")
        ta.save(p, wav, m.sr)
        a = _load(p)
        sp = float(os.environ.get("CLONE_SPEED") or "1.1")
        if abs(sp - 1) > 0.01:  # speed up without changing pitch
            q = os.path.join(tmp, f"c{i}f.wav")
            subprocess.run([_ff(), "-v", "error", "-y", "-i", p, "-af", f"atempo={sp}", q], check=True)
            a = _load(q)
        outs.append(a)
        print(f"[VOICE] clone line {i + 1}/{len(lines)} done")
    return outs


VOICE_CACHE = os.path.expanduser(os.environ.get("VOICE_CACHE", "~/.cache/stockwalo-voice"))


def _eleven(lines, tmp):
    import requests
    key, vid = os.environ.get("ELEVENLABS_API_KEY", "").strip(), os.environ.get("ELEVENLABS_VOICE_ID", "").strip()
    if not key or not vid:
        raise RuntimeError("ELEVENLABS_API_KEY / ELEVENLABS_VOICE_ID not set")
    try:
        r = requests.get(f"https://api.elevenlabs.io/v1/voices/{vid}", headers={"xi-api-key": key}, timeout=30)
        nm = r.json()
        print(f"[VOICE] ElevenLabs voice: {nm.get('name')} (voice id ends ...{vid[-4:]}, lookup HTTP {r.status_code}"
              f"{', ' + str(nm.get('detail'))[:160] if r.status_code != 200 else ''})")
    except Exception:
        pass
    outs = []
    for i, t in enumerate(lines):
        model = os.environ.get("ELEVENLABS_MODEL") or "eleven_multilingual_v2"
        if model.startswith(("eleven_v3", "eleven_v4")):
            # expressive models: [excited]/[serious] audio tags in the text drive delivery; stability 0 = most expressive
            body = {"text": t, "model_id": model,
                    "voice_settings": {"stability": float(os.environ.get("ELEVENLABS_STABILITY") or "0.0"),
                                       "similarity_boost": float(os.environ.get("ELEVENLABS_SIMILARITY") or "0.85")}}
        else:
            t = re.sub(r"\[[^\]]+\]\s*", "", t)  # older models would read tags aloud
            body = {"text": t, "model_id": model,
                    "voice_settings": {"stability": float(os.environ.get("ELEVENLABS_STABILITY") or "0.46"),
                                       "similarity_boost": float(os.environ.get("ELEVENLABS_SIMILARITY") or "0.81"), "style": float(os.environ.get("ELEVENLABS_STYLE") or "0.2"),
                                       "speed": float(os.environ.get("ELEVENLABS_SPEED") or "1.08")},
                    "previous_text": lines[i - 1] if i else None, "next_text": lines[i + 1] if i + 1 < len(lines) else None}
        # Voice cache: the same line with the same voice/model/settings is never paid for twice.
        hk = hashlib.sha1(json.dumps([vid, body], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        cp = os.path.join(VOICE_CACHE, hk + ".mp3")
        if os.path.exists(cp) and os.path.getsize(cp) > 1000:
            outs.append(_load(cp))
            print(f"[VOICE] cache hit line {i + 1}/{len(lines)} (0 credits)")
            continue
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128",
                          headers={"xi-api-key": key, "Content-Type": "application/json"}, json=body, timeout=90)
        if r.status_code != 200:
            raise RuntimeError(f"ElevenLabs HTTP {r.status_code}: {r.text[:200]}")
        os.makedirs(VOICE_CACHE, exist_ok=True)
        open(cp, "wb").write(r.content)
        print(f"[VOICE] new line {i + 1}/{len(lines)} ({len(t)} credits)")
        outs.append(_load(cp))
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


GEMINI_STYLE = ("Read this in Hindi like an energetic, friendly Indian YouTube teacher explaining the stock market to "
                "beginners. Natural pace, clear words, warm and confident.\n\n")


def _gemini_call(text, model, vname, key):
    import base64, time, requests
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {"contents": [{"parts": [{"text": GEMINI_STYLE + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": vname}}}}}
    for attempt in range(7):
        r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=300)
        if r.status_code == 200:
            return base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        print(f"[VOICE] gemini {model} HTTP {r.status_code}: {r.text[:400]}", flush=True)
        if r.status_code == 429 and "PerDay" in r.text:
            raise RuntimeError(f"Gemini TTS daily free limit reached for {model}")
        if r.status_code in (429, 500, 503):
            time.sleep(30 * (attempt + 1))
            continue
        break
    raise RuntimeError("Gemini TTS failed")


def _split_pcm(pcm, lines, sr=24000):
    """One chunk of speech -> one piece per line, cut at the pauses closest to where each line should end."""
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    if len(lines) == 1:
        return [a]
    hop = int(sr * 0.02)
    rms = np.sqrt(np.convolve(a ** 2, np.ones(hop) / hop, mode="same")[::hop])
    quiet = rms < max(0.004, 0.06 * np.percentile(rms, 95))
    gaps, i = [], 0  # (centre seconds, length seconds)
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if (j - i) * 0.02 >= 0.18 and i > 0 and j < len(quiet):
                gaps.append(((i + j) / 2 * 0.02, (j - i) * 0.02))
            i = j
        else:
            i += 1
    total = len(a) / sr
    w = [len(x) + 8 for x in lines]
    exp = np.cumsum(w)[:-1] / sum(w) * total
    cuts, last = [], 0.0
    for k, e in enumerate(exp):
        left = len(exp) - k - 1
        cand = [g for g in gaps if g[0] > last + 0.3]
        cand = cand[:len(cand) - left] if left else cand
        if not cand:
            cuts.append(max(e, last + 0.3)); last = cuts[-1]; continue
        best = max(cand, key=lambda g: g[1] - 0.25 * abs(g[0] - e))
        cuts.append(best[0]); last = best[0]
    edges = [0] + [int(c * sr) for c in cuts] + [len(a)]
    return [a[edges[k]:edges[k + 1]] for k in range(len(lines))]


def _gemini(lines, tmp):
    """Gemini TTS (free tier): a few lines per call, split back into lines at the pauses. Cached like ElevenLabs."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        raise RuntimeError("GEMINI_API_KEY not set")
    import time
    model = os.environ.get("GEMINI_TTS_MODEL") or "gemini-3.1-flash-tts-preview"
    vname = os.environ.get("GEMINI_VOICE") or "Puck"
    clean = [re.sub(r"\[[^\]]+\]\s*", "", t).strip() for t in lines]
    chunks, cur = [], []
    for k, t in enumerate(clean):
        # 1 line per call by default: cutting a long take at its pauses drifted out of sync (17 Dec)
        if cur and (len(cur) >= int(os.environ.get("GEMINI_LINES_PER_CALL", "1")) or sum(len(clean[x]) for x in cur) + len(t) > 850):
            chunks.append(cur); cur = []
        cur.append(k)
    if cur:
        chunks.append(cur)
    outs = [None] * len(lines)
    for n, ch in enumerate(chunks):
        text = "\n\n".join(clean[k] for k in ch)
        hk = hashlib.sha1(json.dumps(["gemini", model, vname, GEMINI_STYLE, text], ensure_ascii=False).encode()).hexdigest()
        cp = os.path.join(VOICE_CACHE, "g_" + hk + ".pcm")
        if os.path.exists(cp):
            pcm = open(cp, "rb").read()
            print(f"[VOICE] gemini chunk {n + 1}/{len(chunks)} from cache")
        else:
            pcm = _gemini_call(text, model, vname, key)
            os.makedirs(VOICE_CACHE, exist_ok=True)
            open(cp, "wb").write(pcm)
            print(f"[VOICE] gemini chunk {n + 1}/{len(chunks)}: {len(ch)} lines, {len(pcm) / 48000:.1f}s")
            time.sleep(float(os.environ.get("GEMINI_GAP", "7")))
        for k, piece in zip(ch, _split_pcm(pcm, [clean[x] for x in ch])):
            p = os.path.join(tmp, f"g{k}.wav")
            with wave.open(p, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
                w.writeframes((np.clip(piece, -1, 1) * 32767).astype(np.int16).tobytes())
            outs[k] = _load(p)
    return outs


def speak(lines):
    want = os.environ.get("VOICE_ENGINE", "").strip().lower()
    if want == "off" or not lines:
        return None, None
    allx = {"clone": _clone, "eleven": _eleven, "gemini": _gemini, "edge": _edge, "piper": _piper}
    order = [x.strip() for x in (os.environ.get("VOICE_ORDER") or "clone,eleven,edge,piper").split(",") if x.strip() in allx]
    if not os.environ.get("VOICE_REF_B64", "").strip():
        order = [x for x in order if x != "clone"]
    if not os.environ.get("ELEVENLABS_API_KEY", "").strip():
        order = [x for x in order if x != "eleven"]
    engines = [(x, allx[x]) for x in order]
    if want:
        engines = [(want, allx[want])] if want in allx else []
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
