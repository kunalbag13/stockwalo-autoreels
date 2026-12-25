"""Voice (with character timings) + sound effects for one Purana Trader reel -> out/."""
import base64, json, os, sys, requests
ep = json.load(open(sys.argv[1], encoding="utf-8"))
key, vid = os.environ["ELEVENLABS_API_KEY"].strip(), os.environ["ELEVENLABS_VOICE_ID"].strip()
H = {"xi-api-key": key}
os.makedirs("out", exist_ok=True)
A = "https://api.elevenlabs.io/v1"
print("chars:", sum(len(t) for _, t in ep["lines"]))
for name, text in ep["lines"]:
    body = {"text": text, "model_id": ep["model"], "voice_settings": {"stability": ep["stability"], "similarity_boost": ep["similarity"]}}
    r = requests.post(f"{A}/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128", headers=H, json=body, timeout=120)
    if r.ok:
        j = r.json()
        open(f"out/v_{name}.mp3", "wb").write(base64.b64decode(j["audio_base64"]))
        json.dump(j.get("alignment"), open(f"out/v_{name}.json", "w"), ensure_ascii=False)
        print("ok", name)
        continue
    print("timestamps failed", name, r.status_code, r.text[:160])
    r = requests.post(f"{A}/text-to-speech/{vid}?output_format=mp3_44100_128", headers=H, json=body, timeout=120)
    if not r.ok:
        sys.exit(f"TTS failed {r.status_code}: {r.text[:200]}")
    open(f"out/v_{name}.mp3", "wb").write(r.content)
for name, prompt, sec in ep["sfx"]:
    r = requests.post(f"{A}/sound-generation", headers=H, json={"text": prompt, "duration_seconds": sec, "prompt_influence": 0.6}, timeout=120)
    print("sfx", name, r.status_code, "" if r.ok else r.text[:160])
    if r.ok:
        open(f"out/s_{name}.mp3", "wb").write(r.content)
