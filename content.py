"""Daily script writer: Gemini writes the Reel text, safety.py + shape checks decide if it can be used.

Rules that never change:
  - education only, Hinglish (Roman script)
  - no stock names, no buy/sell/target, no guaranteed returns, no referral, no live/recent data (safety.py)
  - numbers: quiz/explainer examples are pure maths; history + scam use ONLY facts from content/facts.json,
    and every number in the script must appear in that fact (no invented statistics)
  - a quiz answer is solved twice (separate Gemini call) and must match
"""
import json
import os
import re
import time

import safety

HERE = os.path.dirname(os.path.abspath(__file__))
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "").strip() or "gemini-3.8-flash"
FALLBACK_MODELS = ["gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite"]
FACTS = json.load(open(os.path.join(HERE, "content", "facts.json"), encoding="utf-8"))

# Weekday -> format (Mon=0).
WEEK = {0: "whatif", 1: "quiz", 2: "scam", 3: "whatif", 4: "quiz", 5: "scam", 6: "quiz"}  # Top 3 + voiceover (8 Dec)

TOPICS = {
    "explainer": ["SIP kya hai", "Compounding", "P/E ratio ka matlab", "F&O me risk kyun zyada hai", "Index fund",
                  "Expense ratio", "Inflation paisa kaise khata hai", "Diversification", "Emergency fund",
                  "Market cap: large, mid, small", "Mutual fund NAV", "Demat account kya hota hai", "IPO kaise kaam karta hai",
                  "Dividend kya hota hai", "Bull vs bear market (sirf meaning)", "Lump sum vs SIP", "Risk vs return",
                  "Rupee cost averaging", "Exit load kya hai", "Sensex aur Nifty me fark", "Volatility ka matlab",
                  "Asset allocation", "Leverage ka khatra", "Circuit breaker kya hai", "Settlement T+1"],
    "myth": ["Share market = jua", "Bahut paisa chahiye invest karne ke liye", "Sasta share = accha share",
             "SIP me kabhi loss nahi hota", "F&O se jaldi ameer", "Market ko time kar sakte hain",
             "Mutual fund sirf ameeron ke liye", "Zyada trades = zyada profit", "Tips follow karke paisa banta hai",
             "Index fund boring hai to bekaar hai", "Girta market = hamesha ke liye nuksaan", "FD hi sabse safe, inflation se fark nahi padta",
             "Demat ke liye bahut kagaz chahiye", "Social media influencer SEBI registered hi hote hain"],
    "quiz": ["Rule of 72 / compounding maths", "SIP basics", "Index basics (Nifty 50 me kitni companies)", "Inflation maths",
             "Expense ratio maths", "P/E ratio basic calculation", "Simple vs compound interest", "Diversification concept",
             "Market cap concept", "Mutual fund NAV maths", "T+1 settlement", "Dividend concept", "Risk concept",
             "Emergency fund kitne mahine ka", "SEBI ka kaam kya hai", "Demat vs trading account"],
}

STYLE = """Language: Hinglish in ROMAN script only (no Devanagari), simple words a 20-year-old understands.
Tone: friendly teacher, short punchy lines, no emojis, no hashtags inside the Reel text.
HARD RULES (SEBI): education only. Never name any listed company or stock. Never say buy, sell, target, stop loss,
entry, exit, hold, "ye chalega", tips, calls. Never promise returns or use words like guaranteed, assured, pakka,
risk-free, paisa double. No broker/app names, no referral, no links. No current or recent market levels, prices or dates.
NUMBERS: do not invent statistics. Use only simple illustrative maths (label it as example) or the numbers given to you.
In explainer and myth Reels put every number ONLY inside the "example" field (or quote a verified statistic exactly)."""

SCHEMA = {
    "quiz": '{"hook": "<=7 words", "question": "<=150 chars", "options": ["..","..","..",".."], "correct_index": 0, '
            '"math": "short formula line or empty", "explanation": "<=180 chars", "working": "step by step", '
            '"caption_hook": "1 line", "comment_q": "1 line question for comments"}',
    "explainer": '{"hook": "<=8 words", "title": "<=4 words concept name", "points": ["<=110 chars", "<=110 chars", "<=110 chars"], '
                 '"example": "<=170 chars simple maths example starting with Example:", "takeaway": "<=90 chars", '
                 '"caption_hook": "1 line", "comment_q": "1 line question for comments"}',
    "myth": '{"hook": "<=8 words", "myth": "<=90 chars", "fact": "<=120 chars", "why": ["<=110 chars", "<=110 chars"], '
            '"caption_hook": "1 line", "comment_q": "1 line question for comments"}',
    "scam": '{"hook": "<=8 words", "title": "<=40 chars", "signs": ["<=90 chars", "<=90 chars", "<=90 chars"], '
            '"todo": "<=150 chars what an investor should do", "caption_hook": "1 line", "comment_q": "1 line question"}',
    "history": '{"hook": "<=8 words", "headline": "<=120 chars", "points": ["<=110 chars", "<=110 chars"], '
               '"lesson": "<=90 chars general lesson, no advice", "caption_hook": "1 line", "comment_q": "1 line question"}',
}

LIMITS = {"hook": 60, "question": 170, "explanation": 220, "title": 50, "example": 200, "takeaway": 110, "myth": 110,
          "fact": 140, "todo": 170, "headline": 140, "lesson": 110, "math": 30}


def _gemini(prompt, temperature=0.6):
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=GEMINI_API_KEY)
    last = None
    for m in [GEMINI_MODEL] + FALLBACK_MODELS:
        for _ in range(2):
            try:
                txt = client.models.generate_content(model=m, contents=prompt,
                                                     config=types.GenerateContentConfig(temperature=temperature)).text or ""
                return json.loads(re.search(r"\{.*\}", txt, re.S).group(0)), m
            except Exception as e:
                last = e
                time.sleep(6)
    raise RuntimeError(f"Gemini failed: {last}")


def numbers_in(text):
    return set(re.findall(r"\d+(?:[.,]\d+)*%?", str(text)))


HINDI_WORDS = {"hai", "hain", "ka", "ki", "ke", "ko", "se", "me", "mein", "nahi", "karo", "kya", "aur", "ye", "yeh",
               "agar", "toh", "kitna", "kitne", "kitni", "hota", "hoga", "apna", "apne", "kabhi", "mat", "par", "wala",
               "wale", "jaise", "kyunki", "sirf", "lagbhag", "saal", "paisa", "kaise", "kab", "bhi", "ho", "kar"}


def is_hinglish(text):
    """True when enough of the words are Roman Hindi (stops fallback models writing plain English)."""
    words = re.findall(r"[a-z]+", text.lower())
    if len(words) < 6:
        return True
    return sum(w in HINDI_WORDS for w in words) / len(words) >= 0.12


def validate(fmt, d, fact=None, today=None):
    """Returns list of problems; empty = usable."""
    p = []
    if fmt != "explainer" and isinstance(d.get("question"), str):
        d["question"] = re.sub(r"^\s*(Example|Sawal|Question)\s*:\s*", "", d["question"], flags=re.I)
    need = re.findall(r'"(\w+)"', SCHEMA[fmt])
    need = [k for k in need if k not in ("working",)]
    for k in need:
        if k not in d or d[k] in ("", None, []):
            if k != "math":
                p.append(f"missing {k}")
    for k, lim in LIMITS.items():
        if isinstance(d.get(k), str) and len(d[k]) > lim:
            p.append(f"{k} too long")
    for k in ("points", "why", "signs"):
        if k in d and (not isinstance(d[k], list) or not 2 <= len(d[k]) <= 4 or any(len(str(x)) > 130 for x in d[k])):
            p.append(f"{k} bad shape")
    if fmt == "quiz":
        o = d.get("options", [])
        if len(o) != 4 or len({str(x).strip().lower() for x in o}) != 4 or any(len(str(x)) > 45 for x in o):
            p.append("options bad")
        if not isinstance(d.get("correct_index"), int) or not 0 <= d["correct_index"] <= 3:
            p.append("correct_index bad")
    if re.search(r"[ऀ-ॿ]", json.dumps(d, ensure_ascii=False)):
        p.append("Devanagari found (need Roman)")
    if not is_hinglish(" ".join(str(d.get(k, "")) for k in ("hook", "title", "question", "todo", "explanation", "signs"))):
        p.append("written in English, need Hinglish (Roman Hindi)")
    shown = {k: v for k, v in d.items() if k != "working"}
    p += safety.check_all(shown, today, fmt)
    if fmt in ("history", "scam", "explainer", "myth"):
        allowed = set(fact.get("numbers", [])) if fact else set()
        for st in FACTS["stats"]:
            allowed |= set(st["numbers"])
        for k, v in shown.items():
            if k in ("example",):
                continue
            extra = numbers_in(json.dumps(v)) - allowed - {"1", "2", "3", "4", "5", "10", "100"}
            if fmt in ("explainer", "myth") and k not in ("hook", "points", "fact", "why", "takeaway", "myth"):
                continue
            if extra:
                p.append(f"unverified number(s) in {k}: {sorted(extra)[:3]}")
    return p


def prompt_for(fmt, topic, fact=None):
    extra = ""
    if fact:
        extra = (f"\nUSE ONLY THIS VERIFIED FACT (do not add any other number, date or claim):\n{fact['fact']}\n"
                 f"Source: {fact['source']}\n")
    stats = "\n".join("- " + s["text"] for s in FACTS["stats"])
    what = {
        "quiz": "ONE multiple-choice finance quiz for Indian beginners. Exactly 4 options, one correct. Wrong options = "
                "common mistakes. Solve it in 'working' first and re-check. If it is maths, keep numbers small and the "
                "answer exact or clearly 'lagbhag'.",
        "explainer": "ONE concept explainer Reel. 3 points that build understanding step by step, one simple maths example.",
        "myth": "ONE Myth vs Fact Reel. The myth is a common belief, the fact corrects it gently with logic.",
        "scam": "ONE scam-awareness Reel based on the verified fact. Red flags + what to do (check SEBI registration, "
                "never share OTP/password, report to the exchange/SEBI SCORES).",
        "history": "ONE market-history Reel (index level only) based on the verified fact, ending with a calm general lesson.",
    }[fmt]
    return f"""You write the on-screen text for a 25-35 second Instagram Reel for "Stockwalo" (Indian finance education page).
Task: {what}
Topic: {topic}{extra}
Verified statistics you MAY quote (only if relevant, exactly as written):
{stats}

{STYLE}

Return ONLY JSON in this shape:
{SCHEMA[fmt]}"""


def verify_quiz(d):
    """Second, independent solve. True only if it picks the same option."""
    letters = "ABCD"
    q = d["question"] + "\n" + "\n".join(f"{letters[i]}) {o}" for i, o in enumerate(d["options"]))
    ans, _ = _gemini(f"Solve this carefully step by step. Return ONLY JSON {{\"working\": \"...\", \"answer\": \"A/B/C/D\"}}\n{q}", 0.0)
    return str(ans.get("answer", "")).strip().upper()[:1] == letters[d["correct_index"]]


def pick(fmt, state):
    """Topic or verified fact for this format, rotating so nothing repeats until the list is used up."""
    if fmt in ("history", "scam"):
        items = FACTS[fmt]
        used = state.setdefault(f"used_{fmt}", [])
        left = [x for x in items if x["id"] not in used] or items
        if len(left) == len(items):
            used.clear()
        return left[0]["title"] if fmt == "scam" else left[0]["when"], left[0]
    items = TOPICS[fmt]
    used = state.setdefault(f"used_{fmt}", [])
    left = [x for x in items if x not in used] or items
    if len(left) == len(items):
        used.clear()
    return left[0], None


def write(fmt, state, today=None, tries=4):
    """Returns (data dict ready for reel_engine, meta) or raises."""
    topic, fact = pick(fmt, state)
    last = None
    for i in range(tries):
        d, model = _gemini(prompt_for(fmt, topic, fact), 0.7 if i == 0 else 0.5)
        probs = validate(fmt, d, fact, today)
        if not probs and fmt == "quiz" and not verify_quiz(d):
            probs = ["second solve disagrees with the answer"]
        if not probs:
            if fmt == "quiz":
                d["correct"] = d.pop("correct_index")
            if fact:
                d["source"] = fact["source"]
                if fmt == "history":
                    d["when"] = fact["when"]
            used = state.setdefault(f"used_{fmt}", [])
            used.append(fact["id"] if fact else topic)
            return d, {"model": model, "topic": topic, "tries": i + 1, "fact": fact}
        last = probs
        print(f"[CONTENT] {fmt} try {i + 1} rejected: {probs}")
    raise RuntimeError(f"{fmt}: no safe script after {tries} tries: {last}")


TAGS = {
    "quiz": "#stockmarketquiz #financequiz #personalfinance #investing #stockwalo",
    "explainer": "#stockmarketbasics #personalfinance #financialliteracy #investing #stockwalo",
    "myth": "#mythvsfact #personalfinance #stockmarketbasics #financialliteracy #stockwalo",
    "scam": "#scamalert #investorawareness #stockmarketindia #financialliteracy #stockwalo",
    "history": "#markethistory #stockmarketindia #sensex #nifty50 #stockwalo",
}


def caption(fmt, d, handle="@stockwalo"):
    letters = "ABCD"
    lines = [d.get("caption_hook") or d["hook"], ""]
    if fmt == "quiz":
        lines += [d["question"], ""] + [f"{letters[i]}) {o}" for i, o in enumerate(d["options"])]
        lines += ["", "Answer Reel ke end me hai. Pehle comment karo, phir dekho."]
    elif fmt == "explainer":
        lines += [f"{i}. {p}" for i, p in enumerate(d["points"], 1)]
    elif fmt == "myth":
        lines += [f"Myth: {d['myth']}", f"Fact: {d['fact']}"]
    elif fmt == "scam":
        lines += ["Red flags:"] + [f"- {s}" for s in d["signs"]] + ["", d["todo"]]
    elif fmt == "history":
        lines += [d["headline"], "", d["lesson"]]
    if d.get("source"):
        lines += ["", f"Source: {d['source']}"]
    lines += ["", f"💬 {d.get('comment_q') or 'Aapka kya kehna hai? Comment karo.'}",
              "📌 Save karo, baad me kaam aayega",
              "📤 Us dost ko bhejo jise ye jaanna chahiye",
              f"🔔 Follow {handle}: roz ek finance concept, bina tips",
              "", "Sirf education ke liye. Ye investment advice nahi hai.", "", TAGS[fmt]]
    return "\n".join(lines)
