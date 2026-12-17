"""Builds long-form YouTube episodes (content/long/<name>.json) from the 30-day series reels.

Each video = new intro + reel scenes regrouped as chapters (day card -> chapter card; comment/PDF/follow
scenes removed) + quiz + outro. Voice: Gemini TTS, one chunk per chapter (chapter_chunks), so a chapter
voiced once is reused for free by every other video that contains it (e.g. the full course).

python tools/long_build.py week2 week3 week4 full
"""
import copy, json, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = lambda roman, hindi, shots, **kw: dict(say=[roman, hindi], shots=shots, **kw)
T = lambda *lines, at=0: {"at": at, "type": "title", "lines": [dict(t=l[0], s=l[1]) if isinstance(l, tuple) else dict(t=l) for l in lines]}
Q = lambda question, opts, pick: {"at": 0, "type": "pdf", "question": question, "options": opts, "pick": pick, "label": "Quiz"}
DROP_TYPES = {"pdf", "done"}
# reel scenes that only make sense inside the daily series
SKIP = {(7, 8), (7, 9), (8, 0), (14, 8), (21, 8), (30, 8)}
HTOPIC = {}  # Devanagari topic names for the chapter card line, read from each day's own card line


def clean(h):
    return re.sub(r"\[[^\]]*\]\s*", "", h).strip()


def chapters(days, start_n=1):
    data, scenes = {}, []
    for n, d in enumerate(days, start_n):
        ep = json.load(open(os.path.join(HERE, f"content/series30/day{d:02d}.json"), encoding="utf-8"))
        for k, v in (ep.get("data") or {}).items():
            data[f"d{d}{k}"] = v
        topic = ep["topic"]
        first = len(scenes)
        for i, sc in enumerate(ep["scenes"]):
            types = {sh.get("type") for sh in sc["shots"]}
            if (d, i) in SKIP:
                continue
            if types & DROP_TYPES and d != 7:
                continue
            sc = copy.deepcopy(sc)
            if d == 7 and i == 7:  # quiz chart stays, its comment card goes; answer comes in the video quiz
                sc["shots"] = [sh for sh in sc["shots"] if sh.get("type") != "pdf"]
                sc["say"] = ["Ab aapki baari. Is chart me breakout *asli* hai ya *fake*? Socho. Jawab quiz me.",
                             "अब आपकी बारी। इस चार्ट में ब्रेकआउट असली है या फ़ेक? सोचो। जवाब क्विज़ में।"]
            elif types & DROP_TYPES:
                continue
            if "day" in types:
                hin = clean(sc["say"][1]).split(":")[-1].strip(" ।.")
                sc["say"] = [f"Chalo samajhte hain: *{topic.lower()}*.", f"चलो, समझते हैं: {hin}।"]
                sc["shots"] = [{"at": 0, "type": "chapter", "n": n, "title": topic}]
            for sh in sc["shots"]:
                if isinstance(sh.get("data"), str):
                    sh["data"] = f"d{d}{sh['data']}"
            sc["say"][1] = clean(sc["say"][1])
            scenes.append(sc)
        scenes[first]["chapter"] = {"n": n, "title": topic}
    return data, scenes


def intro(hook_r, hook_h, hook_shot, items, promise_r, promise_h, n_concepts):
    return [
        S(hook_r, hook_h, [hook_shot], min=4.5, chapter={"n": 0, "title": "Intro"}),
        S(promise_r, promise_h, [T(("Is ek video me", "thin"), (f"*{n_concepts}* concepts", "big"))]),
        S("Har ek, *real* chart ke saath. Aur end me ek chhota sa quiz.", "हर एक, रियल चार्ट के साथ। और एंड में एक छोटा सा क्विज़।",
          [{"at": 0, "type": "roadmap", "heading": f"Aaj ke *{n_concepts}* concepts", "items": items}], min=7),
        S("Video kaam ki lage, to channel *subscribe* kar lo. Chalo, shuru karte hain.",
          "वीडियो काम की लगे, तो चैनल सब्सक्राइब कर लो। चलो, शुरू करते हैं।", [T(("Chalo", "thin"), ("*Shuru* karte hain", "big"))]),
    ]


def quiz(n, qs):
    out = [S("Ab quiz. Teen sawaal. Jawab dene se pehle, khud *socho*.", "अब क्विज़। तीन सवाल। जवाब देने से पहले, ख़ुद सोचो।",
             [{"at": 0, "type": "chapter", "n": n, "title": "Quiz"}], chapter={"n": n, "title": "Quiz"})]
    for qr, qh, ar, ah, head, opts, pick in qs:
        out += [S(qr, qh, [Q(head, opts, -1)], min=6), S(ar, ah, [Q(head, opts, pick)])]
    out.append(S("Teeno sahi? Comment me likho *3 out of 3*.", "तीनों सही? कमेंट में लिखो थ्री आउट ऑफ़ थ्री।",
                 [T(("Teeno sahi?", "thin"), ("Comment: *3/3*", "big"))]))
    return out


def outro(line_r, line_h, line_shot, next_r, next_h, next_shot):
    return [
        S(line_r, line_h, [line_shot], min=5.5),
        S("Ye video sirf education ke liye hai. Koi buy ya sell *tip* nahi.", "ये वीडियो सिर्फ़ एजुकेशन के लिए है। कोई बाय या सेल टिप नहीं।",
          [T(("Sirf education", "thin"), ("No buy/sell *tips*", "big"))]),
        S(next_r, next_h, [next_shot], min=5),
    ]


DISCLAIMER = ("Disclaimer: Ye video sirf education ke liye hai. Hum SEBI registered investment adviser nahi hain. Koi buy/sell tip ya "
              "recommendation nahi. Market me risk hota hai, apna research khud karo.")


def desc(summary, pdf_kw, tags_line):
    return (summary + "\n\nChapters:\n{CHAPTERS}\n\n"
            f"Free cheat sheet PDF: Instagram @stockwalo pe kisi bhi reel pe {pdf_kw} comment karo, DM me aa jayegi.\n"
            "Roz ek naya concept, 30 din: Instagram @stockwalo\n\n" + DISCLAIMER + "\n\n" + tags_line)


SPECS = {}

# ------------------------------------------------------------------ Video 2: candlestick + chart patterns (week 2)
def week2():
    data, ch = chapters(range(8, 15))
    sc = intro("Chart pe kuch shapes *baar baar* bante hain. Jo inhe pehchaan leta hai, wo market ka mood padh leta hai.",
               "चार्ट पे कुछ शेप्स बार बार बनते हैं। जो इन्हें पहचान लेता है, वो मार्केट का मूड पढ़ लेता है।",
               {"at": 0, "type": "chart", "mode": "many", "heading": "Ye shapes kya *bolte* hain?"},
               [{"w": "01 · 02", "t": "Doji + Hammer", "d": "Ek candle ka ishaara"},
                {"w": "03 · 04", "t": "Engulfing + Inside Bar", "d": "Do candles ki kahani"},
                {"w": "05 · 06", "t": "Double Top + Head & Shoulders", "d": "Trend thak raha hai?"},
                {"w": "07", "t": "Triangle + Flag", "d": "Spring dab raha hai"}],
               "Aaj saat patterns. Pehle candle patterns, phir *chart* patterns.",
               "आज सात पैटर्न्स। पहले कैंडल पैटर्न्स, फिर चार्ट पैटर्न्स।", 7)
    sc += ch
    sc += quiz(8, [
        ("Pehla sawaal. Doji candle kya batati hai? Buyers jeete, ya confusion?",
         "पहला सवाल। डोजी कैंडल क्या बताती है? बायर्स जीते, या कन्फ़्यूज़न?",
         "Jawab: *confusion*. Open aur close lagbhag barabar. Koi nahi jeeta.",
         "जवाब: कन्फ़्यूज़न। ओपन और क्लोज़ लगभग बराबर। कोई नहीं जीता।",
         "*Doji* kya batati hai?", ["A · Buyers jeete", "B · Confusion"], 1),
        ("Doosra. Hammer sabse zyada kaam ka kahan hai? Girte market ke neeche support pe, ya beech me kahin bhi?",
         "दूसरा। हैमर सबसे ज़्यादा काम का कहाँ है? गिरते मार्केट के नीचे सपोर्ट पे, या बीच में कहीं भी?",
         "Jawab: girte market ke neeche, *support* pe. Beech me hammer kuch nahi kehta.",
         "जवाब: गिरते मार्केट के नीचे, सपोर्ट पे। बीच में हैमर कुछ नहीं कहता।",
         "*Hammer* kahan?", ["A · Support pe", "B · Kahin bhi"], 0),
        ("Teesra. Head and shoulders poora kab hota hai? Right shoulder bante hi, ya neckline tootne pe?",
         "तीसरा। हेड एंड शोल्डर्स पूरा कब होता है? राइट शोल्डर बनते ही, या नेकलाइन टूटने पे?",
         "Jawab: *neckline* tootne pe. Usse pehle pattern adhoora hai.",
         "जवाब: नेकलाइन टूटने पे। उससे पहले पैटर्न अधूरा है।",
         "Pattern *poora* kab?", ["A · Right shoulder pe", "B · Neckline tootne pe"], 1)])
    sc += outro("Ek line yaad rakho. Koi pattern *guarantee* nahi deta. Pattern + level + confirmation, tabhi socho.",
                "एक लाइन याद रखो। कोई पैटर्न गारंटी नहीं देता। पैटर्न, लेवल, और कन्फ़र्मेशन, तभी सोचो।",
                T(("Ek line yaad rakho", "thin"), ("Pattern + Level", "big"), ("+ *Confirmation*", "big")),
                "Next video me: indicators. Moving average, RSI, MACD, VWAP. Subscribe kar lo, miss mat karna.",
                "नेक्स्ट वीडियो में: इंडिकेटर्स। मूविंग एवरेज, आर एस आई, एम ए सी डी, वी वैप। सब्सक्राइब कर लो, मिस मत करना।",
                T(("Next video", "thin"), ("*Indicators*", "big"), ("MA · RSI · MACD · VWAP", "thin")))
    yt = {"title": "Candlestick Patterns Hindi Mein | Chart Patterns Complete Guide",
          "description": desc("Candlestick patterns aur chart patterns, Hindi mein, real chart ke saath. Doji, hammer, shooting star, "
                              "engulfing, inside bar, double top, double bottom, head and shoulders, triangle aur flag pattern: beginners "
                              "ke liye complete guide.", "DOJI", "#CandlestickPatterns #ChartPatterns #StockMarketHindi"),
          "tags": ["candlestick patterns", "candlestick patterns in hindi", "candlestick patterns for beginners in hindi", "chart patterns hindi",
                   "chart pattern in hindi", "doji candle", "hammer candlestick", "engulfing pattern", "head and shoulders pattern",
                   "double top double bottom", "flag pattern", "technical analysis hindi", "stockwalo"],
          "thumbs": [{"variant": 1, "big": "7 Patterns|Jo Har|Trader Dekhe", "small": "Doji se Flag tak · Hindi", "tag": "CANDLESTICK"},
                     {"variant": 2, "big": "Chart|Patterns|Hindi", "small": "Candle + Chart patterns · 1 video", "tag": "COMPLETE GUIDE"},
                     {"variant": 3, "big": "Ye Candle|Dikhi?|Ruko!", "small": "Pattern samjho, phir trade", "tag": "BEGINNERS"}]}
    return data, sc, yt, "Candlestick + Chart Patterns", "Indicators"


# ------------------------------------------------------------------ Video 3: indicators (week 3)
def week3():
    data, ch = chapters(range(15, 22))
    sc = intro("Har trader ki screen pe lines aur meter hote hain. Par zyada tar log inhe *galat* padhte hain.",
               "हर ट्रेडर की स्क्रीन पे लाइन्स और मीटर होते हैं। पर ज़्यादातर लोग इन्हें ग़लत पढ़ते हैं।",
               {"at": 0, "type": "chart", "mode": "many", "heading": "Indicators *galat* padhte ho?"},
               [{"w": "01 · 02", "t": "Moving Average + EMA", "d": "Trend ki line"},
                {"w": "03 · 04", "t": "RSI + MACD", "d": "Taqat aur momentum"},
                {"w": "05 · 06", "t": "VWAP + Bollinger", "d": "Fair price aur volatility"},
                {"w": "07", "t": "Gap Up + Gap Down", "d": "Raat bhar me kya badla"}],
               "Aaj saat indicators aur concepts. Seedhi bhasha me, *myth* tod ke.",
               "आज सात इंडिकेटर्स और कॉन्सेप्ट्स। सीधी भाषा में, मिथ तोड़ के।", 7)
    sc += ch
    sc += quiz(8, [
        ("Pehla sawaal. RSI seventy ke upar gaya. Matlab price ab girega?",
         "पहला सवाल। आर एस आई सेवेंटी के ऊपर गया। मतलब प्राइस अब गिरेगा?",
         "Jawab: *nahi*. Matlab bas itna ki price tez chadha. Strong trend me RSI hafton tak upar reh sakta hai.",
         "जवाब: नहीं। मतलब बस इतना कि प्राइस तेज़ चढ़ा। स्ट्रॉंग ट्रेंड में आर एस आई हफ़्तों तक ऊपर रह सकता है।",
         "RSI *70+* = girega?", ["A · Haan, girega", "B · Nahi, bas tez chadha"], 1),
        ("Doosra. VWAP kis ke liye hai? Intraday, ya swing trading?",
         "दूसरा। वी वैप किसके लिए है? इंट्राडे, या स्विंग ट्रेडिंग?",
         "Jawab: *intraday*. VWAP har subah zero se shuru hota hai.",
         "जवाब: इंट्राडे। वी वैप हर सुबह ज़ीरो से शुरू होता है।",
         "*VWAP* kiske liye?", ["A · Intraday", "B · Swing"], 0),
        ("Teesra. Moving average aage ka batata hai, ya peeche ka?",
         "तीसरा। मूविंग एवरेज आगे का बताता है, या पीछे का?",
         "Jawab: *peeche* ka. Average hamesha late chalta hai. Ye trend dikhata hai, future nahi.",
         "जवाब: पीछे का। एवरेज हमेशा लेट चलता है। ये ट्रेंड दिखाता है, फ़्यूचर नहीं।",
         "Moving average?", ["A · Aage ka", "B · Peeche ka"], 1)])
    sc += outro("Ek line yaad rakho. Indicator price se *banta* hai. Pehle price aur level, phir indicator.",
                "एक लाइन याद रखो। इंडिकेटर प्राइस से बनता है। पहले प्राइस और लेवल, फिर इंडिकेटर।",
                T(("Ek line yaad rakho", "thin"), ("Pehle *price*", "big"), ("Phir indicator", "big")),
                "Next video me: sabse zaroori cheez. Stop loss, risk reward, aur trading psychology. Subscribe kar lo.",
                "नेक्स्ट वीडियो में: सबसे ज़रूरी चीज़। स्टॉप लॉस, रिस्क रिवॉर्ड, और ट्रेडिंग साइकोलॉजी। सब्सक्राइब कर लो।",
                T(("Next video", "thin"), ("Risk + *Psychology*", "big"), ("Stop loss · Position size · FOMO", "thin")))
    yt = {"title": "RSI, MACD, Moving Average Hindi Mein | Indicators Complete Guide",
          "description": desc("Technical indicators Hindi mein, seedhi bhasha me: moving average, EMA crossover (golden cross, death cross), "
                              "RSI, MACD, VWAP, Bollinger Bands aur gap up gap down. Beginners ke liye indicators ka complete guide, myths ke saath.",
                              "RSI", "#RSI #MACD #TechnicalAnalysisHindi"),
          "tags": ["rsi indicator", "rsi indicator in hindi", "macd indicator in hindi", "moving average kya hai", "ema crossover",
                   "golden cross death cross", "vwap indicator hindi", "bollinger bands hindi", "gap up gap down", "technical indicators hindi",
                   "technical analysis for beginners", "stockwalo"],
          "thumbs": [{"variant": 1, "big": "RSI 70 =|Girega?|Galat!", "small": "RSI · MACD · MA · VWAP · Hindi", "tag": "INDICATORS"},
                     {"variant": 2, "big": "Indicators|Sahi Se|Padho", "small": "7 indicators · 1 video", "tag": "COMPLETE GUIDE"},
                     {"variant": 3, "big": "Indicator|Ka Sach|Jaano", "small": "Kab kaam karta, kab nahi", "tag": "BEGINNERS"}]}
    return data, sc, yt, "Indicators", "Risk + Psychology"


# ------------------------------------------------------------------ Video 4: risk + psychology (week 4)
def week4():
    data, ch = chapters(range(22, 31))
    sc = intro("Chart padhna aadha kaam hai. Asli game hai, *paisa bachana*.",
               "चार्ट पढ़ना आधा काम है। असली गेम है, पैसा बचाना।",
               {"at": 0, "type": "chart", "mode": "many", "heading": "Asli game: *paisa bachana*"},
               [{"w": "01 · 02 · 03", "t": "Stop Loss + Risk Reward + Size", "d": "Har trade ka hisaab"},
                {"w": "04 · 05", "t": "Overtrading + FOMO", "d": "Dimaag ke dushman"},
                {"w": "06 · 07", "t": "Journal + Practice", "d": "Galti pakdo, bina paisa"},
                {"w": "08 · 09", "t": "Scam + Checklist", "d": "Bacho, aur trade se pehle"}],
               "Aaj nau concepts. Risk management, aur trading *psychology*.",
               "आज नौ कॉन्सेप्ट्स। रिस्क मैनेजमेंट, और ट्रेडिंग साइकोलॉजी।", 9)
    sc += ch
    sc += quiz(10, [
        ("Pehla sawaal. Price stop loss ke paas aaya. Stop loss neeche khiska dein?",
         "पहला सवाल। प्राइस स्टॉप लॉस के पास आया। स्टॉप लॉस नीचे खिसका दें?",
         "Jawab: *nahi*. Khiskaya hua stop loss, stop loss nahi, umeed hai.",
         "जवाब: नहीं। खिसकाया हुआ स्टॉप लॉस, स्टॉप लॉस नहीं, उम्मीद है।",
         "SL *khiskayein*?", ["A · Haan", "B · Nahi"], 1),
        ("Doosra. Account ek lakh, risk ek percent. Ek trade me max kitna risk?",
         "दूसरा। अकाउंट एक लाख, रिस्क एक परसेंट। एक ट्रेड में मैक्स कितना रिस्क?",
         "Jawab: *hazaar* rupaye. Ek lakh ka ek percent.",
         "जवाब: हज़ार रुपये। एक लाख का एक परसेंट।",
         "1 lakh ka *1%*?", ["A · ₹1,000", "B · ₹10,000"], 0),
        ("Teesra. WhatsApp pe sure shot tip aayi. Sabse pehle kya karein?",
         "तीसरा। व्हाट्सऐप पे श्योर शॉट टिप आई। सबसे पहले क्या करें?",
         "Jawab: SEBI pe *registration* check karo. Guaranteed return ka waada hi sabse bada red flag hai.",
         "जवाब: सेबी पे रजिस्ट्रेशन चेक करो। गारंटीड रिटर्न का वादा ही सबसे बड़ा रेड फ़्लैग है।",
         "Sure shot *tip*?", ["A · Turant trade", "B · SEBI check"], 1)])
    sc += outro("Ek line yaad rakho. Market me sabse pehle *bache* raho. Kamaai uske baad aati hai.",
                "एक लाइन याद रखो। मार्केट में सबसे पहले बचे रहो। कमाई उसके बाद आती है।",
                T(("Ek line yaad rakho", "thin"), ("Pehle *bache raho*", "big"), ("Kamaai baad me", "big")),
                "Agli video me: share market kaise sikhe, poora course ek video me. Subscribe kar lo, miss mat karna.",
                "अगली वीडियो में: शेयर मार्केट कैसे सीखें, पूरा कोर्स एक वीडियो में। सब्सक्राइब कर लो, मिस मत करना।",
                T(("Next video", "thin"), ("*Full course*", "big"), ("Share market kaise sikhe", "thin")))
    yt = {"title": "Stop Loss, Risk Management aur Trading Psychology Hindi Mein",
          "description": desc("Risk management aur trading psychology Hindi mein: stop loss kahan lagayein, risk reward, position size "
                              "formula, overtrading, FOMO aur revenge trading, trading journal, paper trading, tips group scam se kaise bachein, "
                              "aur trade se pehle ki poori checklist. SEBI study ke saath.", "STOPLOSS",
                              "#StopLoss #RiskManagement #TradingPsychology"),
          "tags": ["stop loss kya hai in hindi", "stop loss kaise lagaye", "risk management trading hindi", "trading psychology hindi",
                   "risk reward ratio hindi", "position sizing hindi", "overtrading", "fomo trading", "revenge trading",
                   "trading journal hindi", "share market scam", "stockwalo"],
          "thumbs": [{"variant": 1, "big": "Paisa|Bachana|Seekho", "small": "Stop loss · Risk · Psychology", "tag": "RISK MANAGEMENT"},
                     {"variant": 2, "big": "90% Log|Yahan|Haarte", "small": "SEBI study · Hindi", "tag": "MUST WATCH"},
                     {"variant": 3, "big": "Stop Loss|Kahan|Lagaye?", "small": "Risk ka simple formula", "tag": "BEGINNERS"}]}
    return data, sc, yt, "Risk + Psychology", "Full Course"


def write(name, fn):
    data, scenes, yt, topic, nxt = fn()
    ep = {"series": "Chart Padhna Seekho", "day": 1, "of": 7, "topic": topic, "next": nxt, "accent": "gold", "composition": "Long",
          "voice_engine": "gemini", "chapter_chunks": True, "data": data, "scenes": scenes, "yt": yt}
    out = os.path.join(HERE, f"content/long/{name}.json")
    json.dump(ep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{out}: {len(scenes)} scenes, {sum(len(s['say'][1]) for s in scenes)} voice chars, "
          f"chapters {[s['chapter']['title'] for s in scenes if 'chapter' in s]}")


SPECS.update(week2=week2, week3=week3, week4=week4)

if __name__ == "__main__":
    for n in sys.argv[1:] or SPECS:
        write(n, SPECS[n])
