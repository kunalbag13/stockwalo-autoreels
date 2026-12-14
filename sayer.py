"""Voice lines for Gemini-written Reels (scam now, quiz/explainer/myth later).

The voice reads what is on screen. Gemini writes Roman Hinglish; one extra Gemini call turns those lines into
Devanagari so the Hindi voice pronounces them well. If that call fails, the Roman line is spoken as is
(ElevenLabs handles Roman Hinglish acceptably), so a Reel never loses its voice because of this step.
"""
import re

import safety

def _spoken(t):
    t = re.sub(r"₹\s?([\d,.]+)(?!\s*(lakh|crore|hazaar|thousand))", r"\1 rupaye", t)
    t = re.sub(r"₹\s?", "", t).replace(" = ", " barabar ")
    t = t.replace("%", " percent").replace("≈", "lagbhag").replace("÷", "divided by").replace("×", "into")
    return re.sub(r"\s{2,}", " ", t).strip()


OUTRO = {
    "quiz": ("Apna answer comment karo aur aise sawaal ke liye Stockwalo follow karo!",
             "अपना आंसर कमेंट करो और ऐसे सवाल के लिए स्टॉकवालो फ़ॉलो करो!"),
    "scam": ("Ye Reel apne family group me bhejo. Scam se bachna bhi ek skill hai.",
             "ये रील अपने फ़ैमिली ग्रुप में भेजो। स्कैम से बचना भी एक स्किल है।"),
}


def roman_lines(fmt, d):
    if fmt == "scam":
        return {"hook": d["hook"], "title": "Scam alert: " + d["title"],
                "signs": "Red flags: " + ". ".join(s.rstrip(".") for s in d["signs"]) + ".",
                "todo": "Kya karein? " + d["todo"]}
    if fmt == "quiz":
        opts = d.get("options") or []
        letters = "ABCD"
        c = d.get("correct", 0)
        q = d["question"] + " " + "? ".join(f"{letters[i]}, {o}" for i, o in enumerate(opts)) + "?"
        ro = {"hook": d.get("hook") or "5 second. Ek sawal.", "question": q,
              "countdown": "Paanch second! Jaldi comment karo!",
              "answer": f"Sahi jawab hai {letters[c]}! {opts[c] if c < len(opts) else ''}",
              "why": d.get("explanation", "")}
        return {k: _spoken(v) for k, v in ro.items() if v}
    return {}


def _devanagari(lines):
    import content
    prompt = (
        "Convert each Roman-script Hinglish line below into Devanagari script, for a Hindi text-to-speech voice.\n"
        "Rules: keep exactly the same words and meaning, do not add or drop anything. Write English words the way an "
        "Indian says them (SEBI -> सेबी, OTP -> ओ टी पी, app -> ऐप, Telegram -> टेलीग्राम). Write every number "
        "in Hindi words. Keep ? and . as । or ?.\n"
        f'Return ONLY JSON {{"lines": [...]}} with exactly {len(lines)} strings, same order.\n\n'
        + "\n".join(f"{i + 1}. {t}" for i, t in enumerate(lines)))
    out, _ = content._gemini(prompt, 0.2)
    dev = out.get("lines") or []
    if len(dev) != len(lines):
        raise ValueError("line count mismatch")
    for r, v in zip(lines, dev):
        latin = len(re.findall(r"[A-Za-z]", v))
        if not re.search(r"[ऀ-ॿ]", v) or latin > 0.15 * len(v):
            raise ValueError(f"not Devanagari: {v[:40]}")
        if not 0.5 < len(v.split()) / max(1, len(r.split())) < 1.8:
            raise ValueError(f"word count drift: {v[:40]}")
    return dev


def add_say(fmt, d):
    """Adds d['say'] = {scene: (roman, devanagari)} in place. Never raises."""
    if d.get("say"):
        return d
    ro = roman_lines(fmt, d)
    if not ro:
        return d
    keys = list(ro)
    try:
        dev = _devanagari([ro[k] for k in keys])
        if safety.check_all({k: v for k, v in zip(keys, dev)}, fmt=fmt):
            raise ValueError("safety")
    except Exception as e:
        print(f"[SAY] Devanagari step failed ({str(e)[:80]}), voice reads Roman text")
        dev = [ro[k] for k in keys]
    d["say"] = {k: (ro[k], v) for k, v in zip(keys, dev)}
    if fmt in OUTRO:
        d["say"]["outro"] = OUTRO[fmt]
    return d
