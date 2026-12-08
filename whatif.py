"""'What if' market-history Reel: "1990 me ₹10,000 Sensex jitna badhta toh 2025 ke end tak kitna hota?"

No Gemini here. Every number comes from content/whatif.json (verified, sourced) and is computed in code,
so the Reel can never show an invented figure. Spoken lines are Devanagari for the voice; captions are Roman.
"""
import json
import os
import random

import safety
from voice import hi_lakh, hi_num, hi_year

HERE = os.path.dirname(os.path.abspath(__file__))
BANK = json.load(open(os.path.join(HERE, "content", "whatif.json"), encoding="utf-8"))


def short(v):
    """851355 -> '₹8.5 lakh', 25300000 -> '₹2.5 crore'."""
    if v >= 1e7:
        x, u = v / 1e7, "crore"
    else:
        x, u = v / 1e5, "lakh"
    s = f"{x:.1f}".rstrip("0").rstrip(".") if x < 10 else str(round(x))
    return f"₹{s} {u}"


def inr(n):
    s = str(int(n))
    if len(s) > 3:
        head, tail, parts = s[:-3], s[-3:], []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return "₹" + s


def amount_words(a):
    return {10000: ("₹10,000", "दस हज़ार रुपये"), 100000: ("₹1 lakh", "एक लाख रुपये"),
            5000: ("₹5,000", "पाँच हज़ार रुपये")}.get(a, (inr(a), hi_num(a) + " रुपये"))


def build(state, seed=0):
    """Pick the next (start point, amount) combo that has not been used; return data for reel_engine.whatif."""
    used = state.setdefault("used_whatif", [])
    combos = [(s["id"], a) for a in BANK["amounts"] for s in BANK["start"]]
    left = [c for c in combos if f"{c[0]}:{c[1]}" not in used] or combos
    if len(left) == len(combos):
        used.clear()
    sid, amt = left[0]
    st = next(s for s in BANK["start"] if s["id"] == sid)
    end = BANK["end"]
    ev = end["values"][st["index"]]
    mult = ev / st["value"]
    result = round(amt * mult)
    years = end["year"] - st["year"]
    a_txt, a_hi = amount_words(amt)

    rnd = random.Random(seed)
    correct = rnd.randrange(4)
    others = [result * m for m in (0.3, 0.55, 2.3)]
    rnd.shuffle(others)
    vals = others[:correct] + [result] + others[correct:]
    options = [short(v) for v in vals]
    assert len(set(options)) == 4, options

    idx, idx_hi = st["index"], st["index_hi"]
    crash = BANK["crash"][idx]
    d = {
        "hook": f"{st['year']} me {a_txt} {idx} jitne badhte...",
        "sub": f"toh {end['year']} ke end tak kitne hote?",
        "guess_q": "Guess karo, comment me likho:",
        "index": idx,
        "start_label": st["label"].upper(), "start_value": f"{st['value']:,}",
        "end_label": end["label"].upper(), "end_value": f"{ev:,.2f}",
        "amount": amt, "amount_txt": f"{a_txt} ban jaate:", "result": result,
        "multiple": f"{round(mult)}x  ·  {years} saal",
        "options": options, "correct": correct,
        "crash": crash["roman"] + " Ye safar aasaan nahi tha.",
        "note": "Ye sirf index ke price ka hisaab hai. Dividend, tax aur kharche isme nahi. Purana return aage bhi mile, ye zaroori nahi.",
        "lesson": "Market me paisa time se banta hai, timing se nahi.",
        "outro1": "Ye Reel us dost ko bhejo", "outro2": "jo kehta hai market = jua.",
        "source": f"{st['source']}; {end['source']}",
    }
    d["say"] = {
        "hook": (f"Agar {st['year']} me aapke {a_txt} {idx} jitne badhte, toh {end['year']} ke end tak kitne hote?",
                 f"अगर {hi_year(st['year'])} में आपके {a_hi} {idx_hi} जितने बढ़ते, तो {hi_year(end['year'])} के अंत तक कितने होते?"),
        "guess": ("Socho. A, B, C ya D? Comment me likho.", "सोचो। ए, बी, सी या डी? कमेंट में लिखो।"),
        "journey": (f"{st['year']} me {idx} tha {st['value']:,}. {end['year']} ke end me {ev:,.0f}.",
                    f"{hi_year(st['year'])} में {idx_hi} था {hi_num(st['value'])}। {hi_year(end['year'])} के अंत में, {hi_num(round(ev))}।"),
        "reveal": (f"Yaani {a_txt} ban jaate lagbhag {short(result)}. {round(mult)} guna!",
                   f"यानी {a_hi} बन जाते {hi_lakh(result)} रुपये। {hi_num(round(mult))} गुना!"),
        "crash": ("Lekin " + crash["roman"] + " Jo darr ke nikal gaye, wo ye safar poora nahi kar paaye.",
                  "लेकिन " + crash["hi"] + " जो डर के निकल गए, वो ये सफ़र पूरा नहीं कर पाए।"),
        "lesson": ("Seekh? Market me paisa time se banta hai, timing se nahi.",
                   "सीख? मार्केट में पैसा टाइम से बनता है, टाइमिंग से नहीं।"),
        "outro": ("Ye Reel us dost ko bhejo jo kehta hai market jua hai. Aur follow karo Stockwalo.",
                  "ये रील उस दोस्त को भेजो जो कहता है मार्केट जुआ है। और फ़ॉलो करो स्टॉकवालो।"),
    }
    shown = {k: v for k, v in d.items() if isinstance(v, str)}
    shown.update({f"say_{k}": v[0] for k, v in d["say"].items()})
    probs = safety.check_all(shown, fmt="history")
    if probs:
        raise RuntimeError(f"whatif safety: {probs}")
    used.append(f"{sid}:{amt}")
    return d, {"model": "template", "topic": f"{idx} {st['year']} {a_txt}", "tries": 1, "fact": st}


def caption(d, handle="@stockwalo"):
    o = "\n".join(f"{'ABCD'[i]}) {x}" for i, x in enumerate(d["options"]))
    return "\n".join([
        f"{d['hook']} {d['sub']}", "", o, "", "Pehle comment me guess karo, phir Reel end tak dekho.", "",
        f"{d['index']}: {d['start_label'].title()} = {d['start_value']}, {d['end_label'].title()} = {d['end_value']}",
        "Ye sirf index ke price ka hisaab hai (dividend, tax, kharche shamil nahi). Purana return aage bhi mile, ye zaroori nahi.",
        "", f"Source: {d['source']}", "",
        "💬 Tumhara guess kya tha? A, B, C ya D?",
        "📤 Us dost ko bhejo jo kehta hai market = jua",
        "📌 Save karo, baad me kaam aayega",
        f"🔔 Follow {handle}: roz ek finance concept, bina tips", "",
        "Sirf education ke liye. Ye investment advice nahi hai.", "",
        "#markethistory #sensex #nifty50 #compounding #stockwalo"])
