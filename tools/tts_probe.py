"""One tiny Gemini TTS call per model: shows HTTP status and quota errors."""
import os, requests
for m in ["gemini-3.1-flash-tts-preview", "gemini-2.5-flash-preview-tts"]:
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                      headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, timeout=120,
                      json={"contents": [{"parts": [{"text": "नमस्ते"}]}], "generationConfig": {"responseModalities": ["AUDIO"],
                            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Puck"}}}}})
    print(m, r.status_code, r.text[:700].replace("\n", " ") if r.status_code != 200 else "OK")
