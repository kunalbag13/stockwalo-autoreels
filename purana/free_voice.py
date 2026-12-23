"""Purana Trader long video: free Gemini voice, one call per chapter, then the time of every word (torchaudio MMS forced aligner).
python purana/free_voice.py purana/long1_lines.txt out   -> out/ch<N>.wav + out/words.json. Never prints the key."""
import base64, json, os, re, sys, time, wave
import requests
SRC, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
KEY = os.environ["GEMINI_API_KEY"]; VOICE = os.environ.get("VOICE", "Puck")
MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
STYLE = ("Read this Hindi narration word for word, like a gripping Indian documentary storyteller: a seasoned old trader telling a true "
         "story late at night. Low, warm, tense voice. Natural pace, clear words, a short pause at every full stop and a longer one at '…' "
         "and between paragraphs. Do not add or skip any word:\n\n")
NUM = {"1982": "unnissaubayasi", "1958": "unnissauatthavan", "1977": "unnissausatattar", "350": "sadheteensau", "121": "eksauikkis", "131": "eksauikattis",
       "201": "dosauek", "100": "sau", "90": "nabbe", "21": "ikkis", "11": "gyarah", "16": "solah", "18": "atharah", "30": "tees", "8": "aath", "25": "pachchees",
       "50": "pachaas", "80": "assi", "22": "baees", "1000": "ekhazaar", "80000": "assihazaar"}
ch = {}
for ln in open(SRC, encoding="utf-8"):
    if ln.strip() and ln[0] != "#":
        c, i, ro, hi = ln.rstrip("\n").split("|"); ch.setdefault(c, []).append((i, ro, hi))


def say(text):
    for m in MODELS:
        for k in range(4):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": KEY}, timeout=400,
                              json={"contents": [{"parts": [{"text": STYLE + text}]}], "generationConfig": {"responseModalities": ["AUDIO"],
                                    "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}})
            if r.status_code == 200:
                try: return base64.b64decode(r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]), m
                except Exception: print("  no audio in the answer, again", flush=True); time.sleep(20); continue
            print(f"  {m} HTTP {r.status_code}", re.sub(r"\s+", " ", r.text)[:160], flush=True)
            if r.status_code == 429 and "PerDay" in r.text: break
            if r.status_code not in (429, 500, 503): break
            time.sleep(35 * (k + 1))
    return None, None


for c, ls in ch.items():
    f = f"{OUT}/ch{c}.wav"
    if os.path.exists(f): print("have", f); continue
    pcm, m = say("\n\n".join(h for _, _, h in ls))
    if not pcm: print("MISSING chapter", c, flush=True); continue
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
    print("chapter", c, m, round(len(pcm) / 48000, 1), "s", flush=True); time.sleep(22)

import numpy as np, torch, torchaudio
B = torchaudio.pipelines.MMS_FA; mod = B.get_model(); tok = B.get_tokenizer(); al = B.get_aligner(); res = {}
for c, ls in ch.items():
    f = f"{OUT}/ch{c}.wav"
    if not os.path.exists(f): continue
    with wave.open(f) as w: x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    y = torchaudio.functional.resample(torch.tensor(x)[None], 24000, 16000); W = []
    for i, ro, _ in ls:
        for k, wd in enumerate(ro.split()):
            p = re.sub(r"[^a-z0-9]", "", wd.lower()); W.append((i, k, NUM[p] if p.isdigit() else p))
    with torch.inference_mode(): em, _ = mod(y)
    sp = al(em[0], tok([w for _, _, w in W])); q = y.shape[1] / em.shape[1] / 16000
    for (i, k, w), s in zip(W, sp):
        res.setdefault(i, dict(ch=c, w=[]))["w"].append([round(s[0].start * q, 3), round(s[-1].end * q, 3), round(sum(z.score for z in s) / len(s), 2)])
    print("aligned", c, "mean score", round(float(np.mean([v[2] for i, _, _ in ls for v in res[i]["w"]])), 2), flush=True)
json.dump(res, open(f"{OUT}/words.json", "w"))
