"""Builds content/long/week1.json: a 16:9 YouTube lesson from the Week 1 series reels (Day 1-7)
plus new intro, mid recap, quiz and outro. Voice: Gemini TTS (free), see voice.py _gemini.

python tools/long_week1.py
"""
import copy, json, os, re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = lambda roman, hindi, shots, **kw: dict(say=[roman, hindi], shots=shots, **kw)
T = lambda *lines, at=0: {"at": at, "type": "title", "lines": [dict(t=l[0], s=l[1]) if isinstance(l, tuple) else dict(t=l) for l in lines]}
NUM = ["", "one", "two", "three", "four", "five", "six", "seven"]
HNUM = ["", "वन", "टू", "थ्री", "फ़ोर", "फ़ाइव", "सिक्स", "सेवन"]
CH = {1: "Candlestick", 2: "Support", 3: "Resistance", 4: "Trend", 5: "Timeframe", 6: "Volume", 7: "Breakout ya Fakeout"}
HCH = {1: "कैंडलस्टिक", 2: "सपोर्ट", 3: "रेज़िस्टेंस", 4: "ट्रेंड", 5: "टाइमफ़्रेम", 6: "वॉल्यूम", 7: "ब्रेकआउट या फ़ेकआउट"}
# small line edits so the reels read as one video
EDIT = {
    (3, 1): ("Abhi humne floor dekha. Ab dekhenge *chhat*.", "अभी हमने फ़्लोर देखा। अब देखेंगे छत।"),
    (7, 7): ("Ab aapki baari. Is chart me breakout *asli* hai ya *fake*? Socho. Jawab video ke end me.",
             "अब आपकी बारी। इस चार्ट में ब्रेकआउट असली है या फ़ेक? सोचो। जवाब वीडियो के एंड में।"),
}
DROP_TYPES = {"pdf", "done"}
YT = {
    "title": "Share Market Chart Kaise Padhe? Beginners Complete Guide (Hindi)",
    "description": (
        "Share market chart kaise padhe, zero se, Hindi mein. Is ek video mein candlestick, support, resistance, trend, "
        "timeframe, volume aur breakout ko real chart ke saath samjho. Beginners ke liye stock market chart reading ka complete guide.\n\n"
        "Chapters:\n{CHAPTERS}\n\n"
        "Free cheat sheet PDF: Instagram @stockwalo pe Day 1 Candlestick reel pe CANDLE comment karo, DM me aa jayegi.\n"
        "Roz ek naya concept, 30 din: Instagram @stockwalo\n\n"
        "Disclaimer: Ye video sirf education ke liye hai. Hum SEBI registered investment adviser nahi hain. Koi buy/sell tip ya "
        "recommendation nahi. Market me risk hota hai, apna research khud karo.\n\n"
        "#ChartKaisePadhe #StockMarketHindi #TechnicalAnalysis"),
    "tags": ["chart kaise padhe", "share market chart kaise padhe", "candlestick chart hindi", "stock market for beginners hindi",
             "support and resistance hindi", "trend kaise pehchane", "volume analysis hindi", "breakout trading hindi",
             "technical analysis hindi", "share market kaise sikhe", "chart reading hindi", "stockwalo"],
    "thumbs": [{"variant": 1, "big": "Chart|Kaise|Padhe?", "small": "Zero se · 7 concepts · Hindi", "tag": "BEGINNERS"},
               {"variant": 2, "big": "Chart|Padhna|Seekho", "small": "Candle se Breakout tak · 1 video", "tag": "COMPLETE GUIDE"},
               {"variant": 3, "big": "Chart Me|Kya|Dekhe?", "small": "Beginners ke 7 steps", "tag": "BEGINNERS"}],
}


def clean(h):
    return re.sub(r"\[[^\]]*\]\s*", "", h).strip()


def build():
    data, scenes = {}, []
    # ---------------------------------------------------------------- intro (new)
    scenes += [
        S("Ye ek share ka chart hai. Zyada tar naye log ise dekh ke bas *andaaza* lagate hain.",
          "ये एक शेयर का चार्ट है। ज़्यादातर नए लोग इसे देख के बस अंदाज़ा लगाते हैं।",
          [{"at": 0, "type": "chart", "mode": "many", "heading": "Ye chart kya *bol* raha hai?"}], min=4.5, chapter={"n": 0, "title": "Intro"}),
        S("Aaj is ek video me, aap chart padhna seekhoge. *Zero* se.",
          "आज इस एक वीडियो में, आप चार्ट पढ़ना सीखोगे। ज़ीरो से।",
          [T(("Chart padhna", "thin"), ("Zero *se*", "big"))]),
        S("Saat concepts. Candle, support, resistance, trend, timeframe, volume, aur breakout. Har ek, *real* chart ke saath.",
          "सात कॉन्सेप्ट्स। कैंडल, सपोर्ट, रेज़िस्टेंस, ट्रेंड, टाइमफ़्रेम, वॉल्यूम, और ब्रेकआउट। हर एक, रियल चार्ट के साथ।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj ke *7* concepts", "items": [
              {"w": "01", "t": "Candlestick", "d": "Ek candle, poore din ki kahani"},
              {"w": "02 · 03", "t": "Support + Resistance", "d": "Floor aur chhat"},
              {"w": "04 · 05", "t": "Trend + Timeframe", "d": "Direction aur zoom"},
              {"w": "06 · 07", "t": "Volume + Breakout", "d": "Dum hai ya dhoka?"}]}], min=8),
        S("Aur end me ek chhota sa *quiz* hai. Dekhte hain aap kitna samjhe.",
          "और एंड में एक छोटा सा क्विज़ है। देखते हैं आप कितना समझे।",
          [T(("End me", "thin"), ("*Quiz*", "big"))]),
        S("Video kaam ki lage, to channel *subscribe* kar lo. Chalo, shuru karte hain.",
          "वीडियो काम की लगे, तो चैनल सब्सक्राइब कर लो। चलो, शुरू करते हैं।",
          [T(("Chalo", "thin"), ("*Shuru* karte hain", "big"))]),
    ]
    for d in range(1, 8):
        ep = json.load(open(os.path.join(HERE, f"content/series30/day{d:02d}.json"), encoding="utf-8"))
        for k, v in (ep.get("data") or {}).items():
            data[f"d{d}{k}"] = v
        if d == 5:  # mid-video recap keeps viewers oriented
            scenes.append(S("Ab tak: candle, support, resistance, aur trend. Ab chart ko *zoom* karna seekhte hain.",
                            "अब तक: कैंडल, सपोर्ट, रेज़िस्टेंस, और ट्रेंड। अब चार्ट को ज़ूम करना सीखते हैं।",
                            [T(("Ab tak", "thin"), ("Candle · Support", "big"), ("Resistance · *Trend*", "big"))], min=5))
        for i, sc in enumerate(ep["scenes"]):
            types = {sh.get("type") for sh in sc["shots"]}
            if d == 7 and i >= 8:
                continue
            if types & DROP_TYPES and not (d == 7 and i == 7):
                continue
            sc = copy.deepcopy(sc)
            if "day" in types:  # reel day card -> chapter card
                sc["say"] = [f"Chapter {NUM[d]}: *{CH[d].lower()}*.", f"चैप्टर {HNUM[d]}: {HCH[d]}।"]
                sc["shots"] = [{"at": 0, "type": "chapter", "n": d, "title": CH[d]}]
                sc["chapter"] = {"n": d, "title": CH[d]}
                if i > 0:  # hook scenes before the card belong to this chapter too
                    first = len(scenes) - i
                    scenes[first]["chapter"] = sc.pop("chapter")
            if (d, i) in EDIT:
                sc["say"] = list(EDIT[(d, i)])
            if d == 7 and i == 7:
                sc["shots"] = [sh for sh in sc["shots"] if sh.get("type") != "pdf"]
            for sh in sc["shots"]:
                if isinstance(sh.get("data"), str):
                    sh["data"] = f"d{d}{sh['data']}"
            sc["say"][1] = clean(sc["say"][1])
            scenes.append(sc)
    # ---------------------------------------------------------------- quiz (new)
    q = lambda question, opts, pick, at=0: {"at": at, "type": "pdf", "question": question, "options": opts, "pick": pick, "label": "Quiz"}
    scenes.append(dict(S("Ab quiz. Teen sawaal. Jawab dene se pehle, khud *socho*.", "अब क्विज़। तीन सवाल। जवाब देने से पहले, ख़ुद सोचो।",
                         [{"at": 0, "type": "chapter", "n": 8, "title": "Quiz"}]), chapter={"n": 8, "title": "Quiz"}))
    scenes += [
        S("Pehla sawaal. Lambi upar wali *wick* kya batati hai? Buyers jeete, ya rejection?",
          "पहला सवाल। लंबी ऊपर वाली विक क्या बताती है? बायर्स जीते, या रिजेक्शन?",
          [q("Lambi upar wali *wick*?", ["A · Buyers jeete", "B · Rejection"], -1)], min=6),
        S("Jawab: *rejection*. Price upar gaya, par sellers ne neeche dhakel diya.",
          "जवाब: रिजेक्शन। प्राइस ऊपर गया, पर सेलर्स ने नीचे धकेल दिया।",
          [q("Lambi upar wali *wick*?", ["A · Buyers jeete", "B · Rejection"], 1)]),
        S("Doosra sawaal. Toota hua support, aksar kya ban jaata hai?",
          "दूसरा सवाल। टूटा हुआ सपोर्ट, अक्सर क्या बन जाता है?",
          [q("Toota hua *support*?", ["A · Naya support", "B · Naya resistance"], -1)], min=6),
        S("Jawab: naya *resistance*. Floor toota, to wahi chhat ban gaya.",
          "जवाब: नया रेज़िस्टेंस। फ़्लोर टूटा, तो वही छत बन गया।",
          [q("Toota hua *support*?", ["A · Naya support", "B · Naya resistance"], 1)]),
        S("Aur teesra. Chapter seven wala chart yaad hai? Breakout asli tha ya *fake*?",
          "और तीसरा। चैप्टर सेवन वाला चार्ट याद है? ब्रेकआउट असली था या फ़ेक?",
          [{"at": 0, "type": "chart", "mode": "custom", "data": "d7Q", "from": 0, "to": 16, "heading": "Asli ya *fake?*", "vol": True,
            "zones": [{"lo": 119.4, "hi": 120.1, "col": "gold"}]}], min=6),
        S("Jawab: *fake*. Volume kam tha, aur price zone ke upar tika hi nahi.",
          "जवाब: फ़ेक। वॉल्यूम कम था, और प्राइस ज़ोन के ऊपर टिका ही नहीं।",
          [q("Asli ya *fake?*", ["A · Asli", "B · Fake"], 1)]),
        S("Teeno sahi? Comment me likho *3 out of 3*.",
          "तीनों सही? कमेंट में लिखो थ्री आउट ऑफ़ थ्री।",
          [T(("Teeno sahi?", "thin"), ("Comment: *3/3*", "big"))]),
    ]
    # ---------------------------------------------------------------- outro (new)
    scenes += [
        S("Ek line yaad rakho. Chart future nahi batata. Chart batata hai, abhi *kaun* jeet raha hai.",
          "एक लाइन याद रखो। चार्ट फ़्यूचर नहीं बताता। चार्ट बताता है, अभी कौन जीत रहा है।",
          [T(("Ek line yaad rakho", "thin"), ("Chart future nahi batata", "big"), ("Abhi *kaun jeet* raha hai", "big"))], min=5.5),
        S("Ye video sirf education ke liye hai. Koi buy ya sell *tip* nahi.",
          "ये वीडियो सिर्फ़ एजुकेशन के लिए है। कोई बाय या सेल टिप नहीं।",
          [T(("Sirf education", "thin"), ("No buy/sell *tips*", "big"))]),
        S("Next video me: candlestick *patterns*. Doji, hammer, engulfing. Subscribe kar lo, miss mat karna.",
          "नेक्स्ट वीडियो में: कैंडलस्टिक पैटर्न्स। डोजी, हैमर, एंगल्फ़िंग। सब्सक्राइब कर लो, मिस मत करना।",
          [T(("Next video", "thin"), ("Candlestick *patterns*", "big"), ("Doji · Hammer · Engulfing", "thin"))], min=5),
    ]
    ep = {"series": "Chart Padhna Seekho", "day": 1, "of": 7, "topic": "Chart Kaise Padhe", "next": "Candlestick Patterns",
          "accent": "gold", "composition": "Long", "voice_engine": "gemini", "data": data, "scenes": scenes, "yt": YT}
    out = os.path.join(HERE, "content/long/week1.json")
    json.dump(ep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    chars = sum(len(s["say"][1]) for s in scenes)
    print(f"{out}: {len(scenes)} scenes, {chars} voice chars")


if __name__ == "__main__":
    build()
