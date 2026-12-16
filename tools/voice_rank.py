"""Ask Gemini to listen to TTS samples and rank them (blind, by file label)."""
import base64, glob, json, os, sys, requests

KEY = os.environ["GEMINI_API_KEY"]
files = sorted(glob.glob(sys.argv[1] + "/*.mp3"))
PROMPT = """You are a strict Indian YouTube voice-over director. The clips are the SAME
Hindi script (stock market lesson for beginners) read by different TTS voices.
For each clip rate 1-10: hindi_pronunciation (native Indian accent, correct words like
कैंडल, सपोर्ट, मार्केट), naturalness (not robotic, no glitches/skips), energy (engaging
YouTube teacher), clarity, and say gender + any defect heard (mispronounced word,
foreign accent, artifacts, wrong pauses). Be critical; do not give everyone high scores.
Then rank all clips best to worst for a 10-minute long-form YouTube lesson.
Return JSON only: {"clips":[{"label","gender","hindi_pronunciation","naturalness",
"energy","clarity","defects"}],"ranking":[labels],"why_top":"..."}"""
parts = [{"text": PROMPT}]
for f in files:
    lab = os.path.basename(f)[:-4]
    parts.append({"text": f"Clip label: {lab}"})
    parts.append({"inlineData": {"mimeType": "audio/mp3",
                                 "data": base64.b64encode(open(f, "rb").read()).decode()}})
for model in ["gemini-3.8-flash", "gemini-3.5-flash"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                      headers={"x-goog-api-key": KEY}, timeout=600,
                      json={"contents": [{"parts": parts}],
                            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}})
    if r.status_code == 200:
        print("MODEL", model)
        print(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        break
    print(model, r.status_code, r.text[:300])
