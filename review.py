"""Gemini watches and listens to a rendered Reel and scores it like a strict Instagram editor.

python review.py out/series_day01.mp4 content/series30/day01.json  -> prints the review, writes out/..._review.json
Uses GEMINI_API_KEY (same key as the quiz writer). Never blocks a render: any failure just prints a warning.
"""
import json
import os
import sys
import time

MODELS = [os.environ.get("GEMINI_REVIEW_MODEL", "").strip() or "gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]

PROMPT = """You are a strict senior editor for Indian finance/trading Instagram Reels. Watch AND listen to this whole Reel.
Benchmark: @121pips "30 Days 30 Concepts" series (minimal dark motion graphics, one evolving chart, hook question in 0-3s,
'DAY N aaj ka topic' card, myth-break, danger beat, comment-for-PDF CTA, next-day teaser, confident Hinglish voiceover,
cinematic music bed, crisp SFX, a new shot every 2-3 seconds). That benchmark is a 9/10.

The intended Hinglish script (Roman) is below so you can check pronunciation and sync:
{script}

Return ONLY JSON:
{{
 "score": <0-10, one decimal, honest; be harsh>,
 "voice": {{"clarity": <0-10>, "naturalness": <0-10>, "energy": <0-10>, "mispronounced": [<words or phrases said wrong>], "notes": "<...>"}},
 "sync": {{"captions_match_voice": <0-10>, "visuals_match_voice": <0-10>, "notes": "<where it drifts, with timestamps>"}},
 "audio_mix": {{"music": "<too loud / too quiet / fits / missing>", "sfx": "<notes>"}},
 "visuals": {{"score": <0-10>, "empty_or_boring_moments": ["<mm:ss what>"], "notes": "<...>"}},
 "pacing": {{"score": <0-10>, "slow_parts": ["<mm:ss>"], "notes": "<...>"}},
 "hook": {{"score": <0-10>, "notes": "<would a cold viewer stop scrolling in 1.5s? why>"}},
 "top_fixes": ["<the 5 changes that would raise the score most, most important first, concrete>"]
}}"""


def review(video, episode=None):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("[REVIEW] GEMINI_API_KEY missing, skipped")
        return None
    from google import genai
    client = genai.Client(api_key=key)
    script = ""
    if episode:
        ep = json.load(open(episode, encoding="utf-8"))
        script = "\n".join(f"- {s['say'][0].replace('*', '')}" for s in ep["scenes"])
    f = client.files.upload(file=video)
    for _ in range(60):
        f = client.files.get(name=f.name)
        if str(getattr(f.state, "name", f.state)) == "ACTIVE":
            break
        time.sleep(3)
    for m in MODELS:
        try:
            r = client.models.generate_content(model=m, contents=[f, PROMPT.format(script=script)],
                                               config={"response_mime_type": "application/json", "temperature": 0.2})
            data = json.loads(r.text)
            data["model"] = m
            out = video.rsplit(".", 1)[0] + "_review.json"
            json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("[REVIEW]", json.dumps(data, ensure_ascii=False, indent=1))
            return data
        except Exception as e:
            print(f"[REVIEW] {m} failed: {str(e)[:200]}")
    return None


if __name__ == "__main__":
    review(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
