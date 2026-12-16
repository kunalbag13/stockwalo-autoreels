"""Gemini TTS samples for long-form YouTube narration (free tier).

Reads the Hindi voice lines of an episode JSON, joins them into one
narration and renders it with several Gemini prebuilt voices.
Output: out/tts/<model>_<voice>.mp3
"""
import base64, json, os, re, subprocess, sys, time, wave

import imageio_ffmpeg
import requests

KEY = os.environ["GEMINI_API_KEY"]
EP = sys.argv[1] if len(sys.argv) > 1 else "content/series30/day01.json"
MODELS = ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]
VOICES = ["Puck", "Fenrir", "Charon", "Orus", "Sadachbia", "Iapetus"]
STYLE = ("Read this in Hindi like an energetic, friendly Indian YouTube "
         "teacher explaining the stock market to beginners. Natural pace, "
         "clear words, warm and confident, small pauses at '…':\n\n")


def narration(path):
    ep = json.load(open(path, encoding="utf-8"))
    lines = []
    for sc in ep["scenes"]:
        say = sc.get("say") or []
        if len(say) > 1:
            t = re.sub(r"\[[^\]]*\]", "", say[1]).replace("*", "").strip()
            if t:
                lines.append(t)
    return "\n".join(lines)


def tts(model, voice, text):
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
           f"{model}:generateContent")
    body = {"contents": [{"parts": [{"text": STYLE + text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {
                                     "prebuiltVoiceConfig": {"voiceName": voice}}}}}
    for attempt in range(5):
        r = requests.post(url, json=body, headers={"x-goog-api-key": KEY},
                          timeout=300)
        if r.status_code == 200:
            part = r.json()["candidates"][0]["content"]["parts"][0]
            return base64.b64decode(part["inlineData"]["data"])
        print(f"  {model} {voice}: HTTP {r.status_code} {r.text[:200]}")
        if r.status_code in (429, 500, 503):
            time.sleep(40 * (attempt + 1))
            continue
        return None
    return None


def main():
    text = narration(EP)
    print(f"narration: {len(text)} chars")
    os.makedirs("out/tts", exist_ok=True)
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    ok = 0
    for model in MODELS:
        voices = VOICES if model == MODELS[0] else VOICES[:3]
        for v in voices:
            pcm = tts(model, v, text)
            if not pcm:
                continue
            tag = "g31" if "3.1" in model else "g25"
            wav = f"out/tts/{tag}_{v}.wav"
            with wave.open(wav, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
                w.writeframes(pcm)
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", wav,
                            "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
            os.remove(wav)
            secs = len(pcm) / 48000
            print(f"[OK] {tag}_{v}.mp3 {secs:.0f}s")
            ok += 1
            time.sleep(8)
    if not ok:
        sys.exit("no audio produced")


if __name__ == "__main__":
    main()
