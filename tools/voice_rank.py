"""Ask Gemini to listen to each TTS sample and score it (one clip per call)."""
import base64, glob, json, os, sys, time, requests

KEY = os.environ["GEMINI_API_KEY"]
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash", "gemini-3.5-flash"]
PROMPT = """You are a strict Indian YouTube voice-over director. This clip is a Hindi
stock-market lesson read by a TTS voice. Rate 1-10: hindi_pronunciation (native Indian
accent, correct words like कैंडल, सपोर्ट, मार्केट), naturalness (not robotic, no glitches or
skipped words), energy (engaging YouTube teacher), clarity. Give gender and list concrete
defects heard (mispronounced words, foreign accent, artifacts, odd pauses). Be critical:
an average TTS voice is 6. Return JSON only: {"gender","hindi_pronunciation",
"naturalness","energy","clarity","defects"}"""


def ask(model, f):
    body = {"contents": [{"parts": [{"text": PROMPT}, {"inlineData": {
        "mimeType": "audio/mp3", "data": base64.b64encode(open(f, "rb").read()).decode()}}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                      headers={"x-goog-api-key": KEY}, json=body, timeout=300)
    if r.status_code == 200:
        return r.json()["candidates"][0]["content"]["parts"][0]["text"]
    print(" ", model, r.status_code, r.text[:600].replace("\n", " "))
    return None


for f in sorted(glob.glob(sys.argv[1] + "/*.mp3")):
    lab = os.path.basename(f)[:-4]
    for m in MODELS:
        out = ask(m, f)
        if out:
            print("RESULT", lab, m, out.replace("\n", " "))
            break
        time.sleep(20)
    time.sleep(15)
