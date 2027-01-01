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
            "Free cheat sheet PDFs: https://stockwalo.pages.dev/course/\n"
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


# ------------------------------------------------------------------ Video 5: share market kaise sikhe (beginner roadmap, new script)
E = lambda heading, hstyle=None, at=0: dict({"at": at, "type": "explain", "heading": heading}, **({"hstyle": hstyle} if hstyle else {}))
C = lambda n, title, at=0: {"at": at, "type": "chapter", "n": n, "title": title}
def P(on, icon=None, chip=None, col="gold", **kw):
    d = {"on": on, "col": col}
    if icon: d["icon"] = icon
    if chip: d["chip"] = chip
    d.update(kw)
    return d


def roadmap5():
    d4 = json.load(open(os.path.join(HERE, "content/series30/day04.json"), encoding="utf-8"))
    data = {"d4U": d4["data"]["U"]}
    trend = next(sh for sc in d4["scenes"] for sh in sc["shots"] if sh.get("type") == "chart" and "HH" in sh.get("heading", ""))
    trend = dict(copy.deepcopy(trend), data="d4U", at=0, heading="*HH + HL* = Uptrend")
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("Share market seekhna hai, par shuru *kahan se* karein? YouTube pe hazaar videos, Telegram pe tips, aur sab alag baat bolte hain.",
          "शेयर मार्केट सीखना है, पर शुरू कहाँ से करें? यूट्यूब पे हज़ार वीडियोज़, टेलीग्राम पे टिप्स, और सब अलग बात बोलते हैं।",
          [{"at": 0, "type": "chart", "mode": "many", "heading": "Shuru *kahan se?*"}], min=4.5, chapter=ch(0, "Intro"),
          pops=[P("youtube", "video_camera", "1000 VIDEOS", "red"), P("telegram", "speech_balloon", "TIPS", "blue"), P("alag", "thinking_face", "SAB ALAG", "gold")]),
        S("Aaj ek seedha *roadmap*. Zero se shuru, step by step. Har step pe kya seekhna hai, aur kya nahi.",
          "आज एक सीधा रोडमैप। ज़ीरो से शुरू, स्टेप बाय स्टेप। हर स्टेप पे क्या सीखना है, और क्या नहीं।",
          [{"at": 0, "type": "roadmap", "heading": "Zero se *6 steps*", "items": [
              {"w": "01", "t": "Account", "d": "Demat + trading"}, {"w": "02 · 03", "t": "Chart + Indicators", "d": "Price padhna"},
              {"w": "04", "t": "Risk", "d": "Pehle bachna"}, {"w": "05 · 06", "t": "Practice + Chhota start", "d": "Bina paisa, phir thoda"}]}], min=7),
        S("Is video me koi tip nahi, koi \"ye share lo\" nahi. Sirf seekhne ka *sahi raasta*.",
          "इस वीडियो में कोई टिप नहीं, कोई \"ये शेयर लो\" नहीं। सिर्फ़ सीखने का सही रास्ता।",
          [E("Sirf *sahi raasta*")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("seekhne", "motorway", "SAHI RAASTA", "green")]),
        S("Video kaam ki lage, to channel *subscribe* kar lo. Chalo, shuru karte hain.",
          "वीडियो काम की लगे, तो चैनल सब्सक्राइब कर लो। चलो, शुरू करते हैं।",
          [E("Chalo *shuru*")], pops=[P("subscribe", "bell", "SUBSCRIBE", "red"), P("shuru", "rocket", "SHURU", "gold")]),
        # 1 basics
        S("Pehle basics. Share matlab company ka ek chhota *hissa*. Share liya, matlab tum us company ke chhote se maalik.",
          "पहले बेसिक्स। शेयर मतलब कंपनी का एक छोटा हिस्सा। शेयर लिया, मतलब तुम उस कंपनी के छोटे से मालिक।",
          [C(1, "Share Market Kya Hai"), E("Share = company ka *hissa*", at=0.3)], chapter=ch(1, "Share Market Kya Hai"),
          pops=[P("company", "classical_building", "COMPANY", "blue"), P("hissa", "puzzle_piece", "CHHOTA HISSA", "gold"), P("maalik", "trophy", "TUM MAALIK", "green")]),
        S("Jaise ek dukaan ke sau hisse hon, aur tumne ek liya. Dukaan *badhi*, to hisse ki keemat bhi badh sakti hai.",
          "जैसे एक दुकान के सौ हिस्से हों, और तुमने एक लिया। दुकान बढ़ी, तो हिस्से की कीमत भी बढ़ सकती है।",
          [E("Dukaan *badhi*, hissa badha")], pops=[P("dukaan", "convenience_store", "1 DUKAAN", "gold", big=True), P("sau", "puzzle_piece", "100 HISSE", "blue"), P("badh", "chart_up", "KEEMAT ↑", "green")]),
        S("Ye hisse kharidne bechne ki jagah hai *stock exchange*. India me do bade exchange hain: NSE aur BSE.",
          "ये हिस्से ख़रीदने बेचने की जगह है स्टॉक एक्सचेंज। इंडिया में दो बड़े एक्सचेंज हैं: एन एस ई और बी एस ई।",
          [E("Stock *exchange*")], pops=[P("exchange", "classical_building", "STOCK EXCHANGE", "gold"), P("nse", "check", "NSE", "blue"), P("bse", "check", "BSE", "blue")]),
        S("Market subah nau baj ke pandrah minute pe khulta hai, aur dopahar saadhe teen baje *band*. Somvar se Shukravar.",
          "मार्केट सुबह नौ बज के पंद्रह मिनट पे खुलता है, और दोपहर साढ़े तीन बजे बंद। सोमवार से शुक्रवार।",
          [E("*9:15* se *3:30*")], pops=[P("subah", "sun", "9:15 AM KHULA", "green"), P("band", "crescent_moon", "3:30 PM BAND", "red"), P("somvar", "calendar", "MON – FRI", "blue")]),
        S("Price kyun badalta hai? Kharidne wale zyada, to price *upar*. Bechne wale zyada, to price neeche.",
          "प्राइस क्यों बदलता है? ख़रीदने वाले ज़्यादा, तो प्राइस ऊपर। बेचने वाले ज़्यादा, तो प्राइस नीचे।",
          [{"at": 0, "type": "chart", "mode": "pair", "heading": "Buyers vs *Sellers*"}],
          pops=[P("kharidne", "chart_up", "BUYERS ZYADA = ↑", "green"), P("bechne", "chart_down", "SELLERS ZYADA = ↓", "red")]),
        # 2 account
        S("Step one: *account*. Shares rakhne ke liye demat account chahiye, aur kharidne bechne ke liye trading account.",
          "स्टेप वन: अकाउंट। शेयर्स रखने के लिए डीमैट अकाउंट चाहिए, और ख़रीदने बेचने के लिए ट्रेडिंग अकाउंट।",
          [C(2, "Step 1: Account"), E("*Demat* + Trading", at=0.3)], chapter=ch(2, "Step 1: Account"),
          pops=[P("demat", "bank", "DEMAT = RAKHO", "gold"), P("trading", "mobile_phone", "TRADING = KHARIDO/BECHO", "blue")]),
        S("Demat matlab shares ka *locker*. Shares electronic form me CDSL ya NSDL ke paas safe rehte hain.",
          "डीमैट मतलब शेयर्स का लॉकर। शेयर्स इलेक्ट्रॉनिक फ़ॉर्म में सी डी एस एल या एन एस डी एल के पास सेफ़ रहते हैं।",
          [E("Demat = *locker*")], pops=[P("locker", "locked", "SHARES KA LOCKER", "gold", big=True), P("cdsl", "shield", "CDSL / NSDL", "green")]),
        S("Account hamesha *SEBI registered* broker se kholo. KYC me PAN, Aadhaar aur bank account lagta hai.",
          "अकाउंट हमेशा सेबी रजिस्टर्ड ब्रोकर से खोलो। के वाई सी में पैन, आधार और बैंक अकाउंट लगता है।",
          [E("*SEBI registered* broker")], pops=[P("sebi", "shield", "SEBI REGISTERED", "green"), P("kyc", "identification_card", "KYC: PAN + AADHAAR", "blue"), P("bank", "bank", "BANK ACCOUNT", "gold")]),
        S("Aur ek rule: apna password aur OTP kabhi kisi ko *mat do*. Koi bole \"main tumhara account chala dunga\", to mana karo.",
          "और एक रूल: अपना पासवर्ड और ओ टी पी कभी किसी को मत दो। कोई बोले \"मैं तुम्हारा अकाउंट चला दूँगा\", तो मना करो।",
          [E("OTP kisi ko *mat do*", "red")], pops=[P("password", "key", "PASSWORD", "red"), P("otp", "locked", "OTP", "red"), P("mana", "stop_sign", "MANA KARO", "red")]),
        # 3 investing vs trading
        S("Ab sabse zaroori sawaal: tumhe investing seekhni hai ya *trading*? Dono alag game hain.",
          "अब सबसे ज़रूरी सवाल: तुम्हें इन्वेस्टिंग सीखनी है या ट्रेडिंग? दोनों अलग गेम हैं।",
          [C(3, "Investing vs Trading"), E("Investing vs *Trading*", at=0.3)], chapter=ch(3, "Investing vs Trading"),
          pops=[P("investing", "seedling", "INVESTING", "green"), P("trading", "stopwatch", "TRADING", "blue"), P("alag", "question", "ALAG GAME", "gold")]),
        S("Investing matlab achhi company me *saalon* ke liye paisa lagana. Yahan company ka business sabse important hai.",
          "इन्वेस्टिंग मतलब अच्छी कंपनी में सालों के लिए पैसा लगाना। यहाँ कंपनी का बिज़नेस सबसे इम्पॉर्टेंट है।",
          [E("Investing = *saalon* ka game")], pops=[P("saalon", "calendar", "SAALON KE LIYE", "green"), P("business", "classical_building", "BUSINESS DEKHO", "gold")]),
        S("Trading matlab din, hafte ya mahine ke price move se kamaana. Yahan chart, risk aur *discipline* sabse important hain.",
          "ट्रेडिंग मतलब दिन, हफ़्ते या महीने के प्राइस मूव से कमाना। यहाँ चार्ट, रिस्क और डिसिप्लिन सबसे इम्पॉर्टेंट हैं।",
          [E("Trading = *price move*")], pops=[P("din", "stopwatch", "DIN · HAFTA · MAHINA", "blue"), P("chart", "bar_chart", "CHART", "gold"), P("risk", "shield", "RISK", "red"), P("discipline", "brain", "DISCIPLINE", "green")]),
        S("Aam ke ped jaisa socho: investor ped lagata hai aur saalon phal khata hai. Trader roz *mandi* me aam khareedta bechta hai.",
          "आम के पेड़ जैसा सोचो: इन्वेस्टर पेड़ लगाता है और सालों फल खाता है। ट्रेडर रोज़ मंडी में आम ख़रीदता बेचता है।",
          [E("Ped vs *mandi*")], pops=[P("ped", "deciduous_tree", "INVESTOR = PED", "green", big=True), P("mandi", "shopping_cart", "TRADER = MANDI", "blue"), P("aam", "mango", "ROZ KHAREED-BECH", "gold")]),
        S("Beginner ho, to pehle dono ke basics seekho. Phir decide karo, tumhara time aur *nature* kis game me fit hai.",
          "बिगिनर हो, तो पहले दोनों के बेसिक्स सीखो। फिर डिसाइड करो, तुम्हारा टाइम और नेचर किस गेम में फ़िट है।",
          [E("Pehle basics, phir *decide*")], pops=[P("basics", "books", "PEHLE BASICS", "gold"), P("time", "alarm_clock", "TUMHARA TIME", "blue"), P("nature", "brain", "TUMHARA NATURE", "green")]),
        # 4 charts
        S("Step two: *chart* padhna. Investing ho ya trading, price ka chart padhna aana chahiye.",
          "स्टेप टू: चार्ट पढ़ना। इन्वेस्टिंग हो या ट्रेडिंग, प्राइस का चार्ट पढ़ना आना चाहिए।",
          [C(4, "Step 2: Chart Padhna"), {"at": 0.3, "type": "chart", "mode": "many", "heading": "Chart *padhna*"}], chapter=ch(4, "Step 2: Chart Padhna"),
          pops=[P("chart", "bar_chart", "CHART PADHO", "gold")]),
        S("Shuru karo *candlestick* se. Har candle batati hai open, high, low aur close. Hari matlab upar band, laal matlab neeche.",
          "शुरू करो कैंडलस्टिक से। हर कैंडल बताती है ओपन, हाई, लो और क्लोज़। हरी मतलब ऊपर बंद, लाल मतलब नीचे।",
          [{"at": 0, "type": "chart", "mode": "pair", "heading": "*Candle* = OHLC"}],
          pops=[P("open", "check", "OPEN · HIGH · LOW · CLOSE", "blue"), P("hari", "chart_up", "HARI = UPAR", "green"), P("laal", "chart_down", "LAAL = NEECHE", "red")]),
        S("Phir *support* aur resistance. Wo levels jahan price baar baar rukta hai, ya mudta hai.",
          "फिर सपोर्ट और रेज़िस्टेंस। वो लेवल्स जहाँ प्राइस बार बार रुकता है, या मुड़ता है।",
          [{"at": 0, "type": "chart", "mode": "sr", "from": 0, "to": 21, "notes": ["line", "touches"], "heading": "*Support* + Resistance"}],
          pops=[P("support", "brick", "SUPPORT", "green"), P("rukta", "stop_sign", "BAAR BAAR RUKTA", "gold")]),
        S("Phir *trend*. Higher highs matlab uptrend, lower lows matlab downtrend. Trend ke saath chalna seekho.",
          "फिर ट्रेंड। हायर हाइज़ मतलब अपट्रेंड, लोअर लोज़ मतलब डाउनट्रेंड। ट्रेंड के साथ चलना सीखो।",
          [trend], pops=[P("higher", "chart_up", "HH = UPTREND", "green"), P("lower", "chart_down", "LL = DOWNTREND", "red")]),
        S("Ye sab hamari pehli do videos me *detail* me hai. Link description me hai.",
          "ये सब हमारी पहली दो वीडियोज़ में डिटेल में है। लिंक डिस्क्रिप्शन में है।",
          [E("Detail: *Video 1 + 2*")], pops=[P("videos", "video_camera", "VIDEO 1 + 2", "gold"), P("link", "arrow_right", "LINK DESCRIPTION ME", "blue")]),
        # 5 indicators
        S("Step three: *indicators*. Moving average, RSI, MACD. Ye price se hi bante hain, price ke helper hain.",
          "स्टेप थ्री: इंडिकेटर्स। मूविंग एवरेज, आर एस आई, एम ए सी डी। ये प्राइस से ही बनते हैं, प्राइस के हेल्पर हैं।",
          [C(5, "Step 3: Indicators"), E("Indicator = *helper*", at=0.3)], chapter=ch(5, "Step 3: Indicators"),
          pops=[P("moving", "chart_up", "MA", "gold"), P("rsi", "stopwatch", "RSI", "blue"), P("macd", "bar_chart", "MACD", "green"), P("helper", "puzzle_piece", "PRICE KE HELPER", "gold")]),
        S("Galti: das indicators ek saath laga dena. Itni lines me asli *price* hi dikhna band ho jaata hai.",
          "ग़लती: दस इंडिकेटर्स एक साथ लगा देना। इतनी लाइन्स में असली प्राइस ही दिखना बंद हो जाता है।",
          [E("10 indicators = *confusion*", "red")], pops=[P("das", "spiral", "10 INDICATORS", "red"), P("price", "eyes", "PRICE GAAYAB", "red")]),
        S("Do ya teen kaafi hain. Pehle price aur level, phir indicator se *confirm*. Detail video three me.",
          "दो या तीन काफ़ी हैं। पहले प्राइस और लेवल, फिर इंडिकेटर से कन्फ़र्म। डिटेल वीडियो थ्री में।",
          [E("2-3 kaafi, phir *confirm*")], pops=[P("teen", "check", "2-3 KAAFI", "green"), P("pehle", "bullseye", "PEHLE PRICE + LEVEL", "gold"), P("video", "video_camera", "VIDEO 3", "blue")]),
        # 6 risk
        S("Step four, sabse zaroori: *risk management*. Yahi wo cheez hai jo zyada tar log skip kar dete hain.",
          "स्टेप फ़ोर, सबसे ज़रूरी: रिस्क मैनेजमेंट। यही वो चीज़ है जो ज़्यादा तर लोग स्किप कर देते हैं।",
          [C(6, "Step 4: Risk Management"), E("Sabse zaroori: *risk*", at=0.3)], chapter=ch(6, "Step 4: Risk Management"),
          pops=[P("risk", "shield", "RISK MANAGEMENT", "green", big=True), P("skip", "warning", "LOG SKIP KARTE", "red")]),
        S("Har trade se pehle *stop loss* tay karo. Matlab, price yahan aaya to main galat hoon, aur nikal jaunga.",
          "हर ट्रेड से पहले स्टॉप लॉस तय करो। मतलब, प्राइस यहाँ आया तो मैं ग़लत हूँ, और निकल जाऊँगा।",
          [E("Pehle *stop loss*")], pops=[P("stop", "stop_sign", "STOP LOSS PEHLE", "red"), P("galat", "cross", "YAHAN = MAIN GALAT", "red"), P("nikal", "arrow_right", "NIKAL JAUNGA", "gold")]),
        S("Ek trade me account ka sirf *ek percent* risk. Ek lakh ka account, to ek trade me max hazaar rupaye ka risk.",
          "एक ट्रेड में अकाउंट का सिर्फ़ एक परसेंट रिस्क। एक लाख का अकाउंट, तो एक ट्रेड में मैक्स हज़ार रुपये का रिस्क।",
          [E("Max *1%* risk")], pops=[P("percent", "shield", "1% RISK", "green", big=True), P("lakh", "money_bag", "₹1,00,000", "blue"), P("hazaar", "check", "MAX ₹1,000", "gold")]),
        S("SEBI ki apni study: F and O me teen saal me das me se *nau* se zyada individual traders ne loss kiya.",
          "सेबी की अपनी स्टडी: एफ़ एंड ओ में तीन साल में दस में से नौ से ज़्यादा इंडिविजुअल ट्रेडर्स ने लॉस किया।",
          [E("SEBI study: *9/10* loss", "red")], pops=[P("sebi", "magnifier", "SEBI STUDY · F&O", "blue"), P("nau", "chart_down", "9/10+ LOSS", "red", big=True)]),
        S("Isliye pehle *bachna* seekho, kamaana baad me. Poori baat video four me hai.",
          "इसलिए पहले बचना सीखो, कमाना बाद में। पूरी बात वीडियो फ़ोर में है।",
          [E("Pehle *bachna*")], pops=[P("bachna", "shield", "PEHLE BACHO", "green"), P("kamaana", "money_bag", "PHIR KAMAAO", "gold"), P("video", "video_camera", "VIDEO 4", "blue")]),
        # 7 practice
        S("Step five: practice, *bina paisa*. Purane chart pe apna setup check karo. Isse backtest kehte hain.",
          "स्टेप फ़ाइव: प्रैक्टिस, बिना पैसा। पुराने चार्ट पे अपना सेटअप चेक करो। इसे बैकटेस्ट कहते हैं।",
          [C(7, "Step 5: Practice"), E("Practice, *bina paisa*", at=0.3)], chapter=ch(7, "Step 5: Practice"),
          pops=[P("bina", "shield", "BINA PAISA", "green"), P("purane", "rewind", "PURANA CHART", "blue"), P("backtest", "magnifier", "BACKTEST", "gold")]),
        S("Phir *paper trading*: live market me trade likho, par paisa mat lagao. Ek notebook bhi kaafi hai.",
          "फिर पेपर ट्रेडिंग: लाइव मार्केट में ट्रेड लिखो, पर पैसा मत लगाओ। एक नोटबुक भी काफ़ी है।",
          [E("*Paper* trading")], pops=[P("live", "chart_up", "LIVE MARKET", "blue"), P("paisa", "cross", "PAISA NAHI", "red", strike=True), P("notebook", "notebook", "NOTEBOOK KAAFI", "gold")]),
        S("Har trade *journal* me likho: setup, entry, stop loss, result, aur us waqt ki feeling.",
          "हर ट्रेड जर्नल में लिखो: सेटअप, एंट्री, स्टॉप लॉस, रिज़ल्ट, और उस वक़्त की फ़ीलिंग।",
          [E("Har trade *journal* me")], pops=[P("journal", "notebook", "JOURNAL", "gold"), P("setup", "clipboard", "SETUP · ENTRY · SL", "blue"), P("result", "check", "RESULT", "green"), P("feeling", "brain", "FEELING", "gold")]),
        S("Driving jaisa: pehle khaali ground me practice, phir *highway*.",
          "ड्राइविंग जैसा: पहले ख़ाली ग्राउंड में प्रैक्टिस, फिर हाईवे।",
          [E("Pehle ground, phir *highway*")], pops=[P("driving", "racing_car", "DRIVING", "gold", big=True), P("ground", "footprints", "PEHLE PRACTICE", "green"), P("highway", "motorway", "PHIR HIGHWAY", "blue")]),
        # 8 small start
        S("Step six: asli paisa, par *chhota*. Utna hi lagao jitna jaane pe tumhari zindagi pe asar na pade.",
          "स्टेप सिक्स: असली पैसा, पर छोटा। उतना ही लगाओ जितना जाने पे तुम्हारी ज़िंदगी पे असर न पड़े।",
          [C(8, "Step 6: Chhote Se Shuru"), E("Asli paisa, par *chhota*", at=0.3)], chapter=ch(8, "Step 6: Chhote Se Shuru"),
          pops=[P("chhota", "seedling", "CHHOTA PAISA", "green", big=True), P("zindagi", "shield", "ZINDAGI PE ASAR NAHI", "gold")]),
        S("*Loan* le ke, ya ghar ke zaroori kharche ka paisa, market me kabhi mat lagao.",
          "लोन ले के, या घर के ज़रूरी ख़र्चे का पैसा, मार्केट में कभी मत लगाओ।",
          [E("Loan ka paisa: *kabhi nahi*", "red")], pops=[P("loan", "money_with_wings", "LOAN", "red", strike=True), P("ghar", "convenience_store", "GHAR KA KHARCHA", "red", strike=True), P("kabhi", "stop_sign", "KABHI NAHI", "red")]),
        S("Shuru me *F and O* se door raho. Pehle cash market me chhoti quantity se process seekho.",
          "शुरू में एफ़ एंड ओ से दूर रहो। पहले कैश मार्केट में छोटी क्वांटिटी से प्रोसेस सीखो।",
          [E("Pehle *cash*, F&O baad me")], pops=[P("door", "warning", "F&O SE DOOR", "red"), P("cash", "money_bag", "CASH MARKET", "green"), P("process", "clipboard", "PROCESS SEEKHO", "gold")]),
        S("Pehle teen mahine ka goal profit nahi, *rules* follow karna hai. Rules aa gaye, to baaki dheere aata hai.",
          "पहले तीन महीने का गोल प्रॉफ़िट नहीं, रूल्स फ़ॉलो करना है। रूल्स आ गए, तो बाक़ी धीरे आता है।",
          [E("Goal = *rules*")], pops=[P("profit", "money_bag", "PROFIT", "red", strike=True), P("rules", "clipboard", "RULES FOLLOW", "green", big=True), P("dheere", "turtle", "BAAKI DHEERE", "blue")]),
        # 9 mistakes
        S("Ab wo *galtiyan* jo almost har beginner karta hai.",
          "अब वो ग़लतियाँ जो ऑलमोस्ट हर बिगिनर करता है।",
          [C(9, "Beginner Galtiyan"), E("4 *galtiyan*", "red", at=0.35)], chapter=ch(9, "Beginner Galtiyan"), min=4,
          pops=[P("galtiyan", "warning", "4 GALTIYAN", "red", big=True)]),
        S("Ek: Telegram ya WhatsApp ki *tips* pe trade. Jo \"pakka profit\" bole, wo red flag hai.",
          "एक: टेलीग्राम या व्हाट्सऐप की टिप्स पे ट्रेड। जो \"पक्का प्रॉफ़िट\" बोले, वो रेड फ़्लैग है।",
          [E("1. *Tips* pe trade", "red")], pops=[P("telegram", "speech_balloon", "TELEGRAM / WHATSAPP", "blue"), P("pakka", "police_car_light", "PAKKA PROFIT = RED FLAG", "red")]),
        S("Paise le ke stock advice sirf *SEBI registered* investment adviser ya research analyst de sakta hai. SEBI website pe registration check karo.",
          "पैसे ले के स्टॉक एडवाइस सिर्फ़ सेबी रजिस्टर्ड इन्वेस्टमेंट एडवाइज़र या रिसर्च एनालिस्ट दे सकता है। सेबी वेबसाइट पे रजिस्ट्रेशन चेक करो।",
          [E("Advice = *SEBI registered*")], pops=[P("sebi", "shield", "SEBI RA / IA", "green"), P("website", "magnifier", "SEBI WEBSITE", "blue"), P("registration", "receipt", "REG. CHECK", "gold")]),
        S("Do: roz trade karna zaroori samajhna. Achha setup nahi, to *trade nahi*. Ye bhi ek decision hai.",
          "दो: रोज़ ट्रेड करना ज़रूरी समझना। अच्छा सेटअप नहीं, तो ट्रेड नहीं। ये भी एक डिसीज़न है।",
          [E("2. Roz trade *zaroori nahi*", "red")], pops=[P("roz", "calendar", "ROZ TRADE?", "red", strike=True), P("setup", "cross", "SETUP NAHI = TRADE NAHI", "gold"), P("decision", "check", "YE BHI DECISION", "green")]),
        S("Teen: loss ke baad turant badi quantity se recover karne ki koshish. Isse *revenge trading* kehte hain.",
          "तीन: लॉस के बाद तुरंत बड़ी क्वांटिटी से रिकवर करने की कोशिश। इसे रिवेंज ट्रेडिंग कहते हैं।",
          [E("3. *Revenge* trading", "red")], pops=[P("loss", "chart_down", "LOSS", "red"), P("badi", "warning", "BADI QUANTITY", "red"), P("revenge", "fire", "REVENGE", "red")]),
        S("Chaar: jaldi *ameer* banne ki umeed. Market seekhne me mahine lagte hain, din nahi.",
          "चार: जल्दी अमीर बनने की उम्मीद। मार्केट सीखने में महीने लगते हैं, दिन नहीं।",
          [E("4. Jaldi *ameer*?", "red")], pops=[P("ameer", "money_with_wings", "JALDI AMEER?", "red"), P("mahine", "calendar", "MAHINE LAGTE HAIN", "gold")]),
        # 10 plan
        S("Ab poora roadmap ek *plan* me. Pehle tees din: basics, account, candlestick, support resistance aur trend.",
          "अब पूरा रोडमैप एक प्लान में। पहले तीस दिन: बेसिक्स, अकाउंट, कैंडलस्टिक, सपोर्ट रेज़िस्टेंस और ट्रेंड।",
          [C(10, "90 Din Ka Plan"), E("Din *1-30*", at=0.3)], chapter=ch(10, "90 Din Ka Plan"),
          pops=[P("tees", "calendar", "DIN 1-30", "blue"), P("basics", "books", "BASICS + ACCOUNT", "gold"), P("candlestick", "bar_chart", "CANDLE · S/R · TREND", "green")]),
        S("Agle tees din: indicators, risk reward, position size, aur purane chart pe kam se kam *pachaas* example ka backtest.",
          "अगले तीस दिन: इंडिकेटर्स, रिस्क रिवॉर्ड, पोज़िशन साइज़, और पुराने चार्ट पे कम से कम पचास एग्ज़ाम्पल का बैकटेस्ट।",
          [E("Din *31-60*")], pops=[P("indicators", "stopwatch", "INDICATORS", "blue"), P("risk", "balance_scale", "RISK REWARD + SIZE", "gold"), P("pachaas", "hundred_points", "50 BACKTEST", "green")]),
        S("Aakhri tees din: paper trading aur journal. Rules follow ho rahe hain, tabhi *chhote* paise se shuru.",
          "आख़िरी तीस दिन: पेपर ट्रेडिंग और जर्नल। रूल्स फ़ॉलो हो रहे हैं, तभी छोटे पैसे से शुरू।",
          [E("Din *61-90*")], pops=[P("paper", "notebook", "PAPER + JOURNAL", "gold"), P("rules", "check", "RULES OK?", "green"), P("chhote", "seedling", "TABHI CHHOTA START", "green")]),
        S("Roz sirf *tees minute*. Ek concept, ek chart. Instagram pe hamari tees din wali series bhi isi raaste pe chalti hai.",
          "रोज़ सिर्फ़ तीस मिनट। एक कॉन्सेप्ट, एक चार्ट। इंस्टाग्राम पे हमारी तीस दिन वाली सीरीज़ भी इसी रास्ते पे चलती है।",
          [E("Roz *30 minute*")], pops=[P("tees", "alarm_clock", "ROZ 30 MIN", "gold", big=True), P("concept", "light_bulb", "1 CONCEPT · 1 CHART", "blue"), P("instagram", "mobile_phone", "30 DIN SERIES", "green")]),
    ]
    sc += quiz(11, [
        ("Pehla sawaal. Shares kis account me rakhe jaate hain?", "पहला सवाल। शेयर्स किस अकाउंट में रखे जाते हैं?",
         "Jawab: *demat* account. Shares ka locker.", "जवाब: डीमैट अकाउंट। शेयर्स का लॉकर।",
         "Shares *kahan* rehte hain?", ["A · Demat", "B · Bank savings"], 0),
        ("Doosra. Ek lakh ke account me, ek trade pe max kitna risk?", "दूसरा। एक लाख के अकाउंट में, एक ट्रेड पे मैक्स कितना रिस्क?",
         "Jawab: *hazaar* rupaye. Yani ek percent.", "जवाब: हज़ार रुपये। यानी एक परसेंट।",
         "₹1 lakh: max *risk*?", ["A · ₹1,000", "B · ₹10,000"], 0),
        ("Teesra. Telegram pe \"pakka profit\" wali tip aayi. Sabse pehle kya karoge?",
         "तीसरा। टेलीग्राम पे \"पक्का प्रॉफ़िट\" वाली टिप आई। सबसे पहले क्या करोगे?",
         "Jawab: SEBI pe *registration* check. Guaranteed return ka waada hi sabse bada red flag hai.",
         "जवाब: सेबी पे रजिस्ट्रेशन चेक। गारंटीड रिटर्न का वादा ही सबसे बड़ा रेड फ़्लैग है।",
         "*Pakka profit* tip?", ["A · Turant trade", "B · SEBI check"], 1)])
    sc += outro("Ek line yaad rakho. Market me *jaldi* nahi, sahi raasta jeetata hai.",
                "एक लाइन याद रखो। मार्केट में जल्दी नहीं, सही रास्ता जीतता है।",
                T(("Ek line yaad rakho", "thin"), ("Jaldi nahi,", "big"), ("*Sahi raasta*", "big")),
                "Pehli chaar videos description me hain. Wahan se step by step shuru karo. Subscribe kar lo.",
                "पहली चार वीडियोज़ डिस्क्रिप्शन में हैं। वहाँ से स्टेप बाय स्टेप शुरू करो। सब्सक्राइब कर लो।",
                T(("Ab shuru karo", "thin"), ("*Video 1* se", "big"), ("Subscribe", "thin")))
    links = ("Step by step videos:\n1. Chart Kaise Padhe: https://youtu.be/bqnS5rEyjdc\n2. Candlestick + Chart Patterns: https://youtu.be/f8E16RGRRJg\n"
             "3. Indicators (RSI, MACD, MA): https://youtu.be/AFbdEFmfaGg\n4. Stop Loss + Risk Management: https://youtu.be/CE47VUrtB8o")
    yt = {"title": "Share Market Kaise Sikhe? Zero Se Beginner Roadmap (Hindi, Step by Step)",
          "description": desc("Share market kaise sikhe, zero se: share kya hai, demat account, investing vs trading, chart padhna, indicators, "
                              "risk management, paper trading aur 90 din ka plan. Beginners ke liye seedha roadmap, bina kisi tip ke.\n\n" + links,
                              "ROADMAP", "#ShareMarketKaiseSikhe #StockMarketForBeginners #ShareMarketHindi"),
          "tags": ["share market kaise sikhe", "share market for beginners in hindi", "stock market kaise seekhe", "share market basics hindi",
                   "trading kaise sikhe", "demat account kya hai", "investing vs trading hindi", "technical analysis for beginners",
                   "risk management hindi", "share market roadmap", "stockwalo"],
          "thumbs": [{"variant": 1, "big": "Zero Se|Share|Market", "small": "6 steps · 90 din plan", "tag": "BEGINNER ROADMAP"},
                     {"variant": 2, "big": "Share Market|Kaise|Sikhe?", "small": "Step by step · Hindi", "tag": "90 DIN PLAN"},
                     {"variant": 3, "big": "Pehle|Ye|Seekho", "small": "Tips nahi, sahi raasta", "tag": "BEGINNERS"}]}
    return data, sc, yt, "Share Market Kaise Sikhe", "Next"


# ------------------------------------------------------------------ Video 6: Fibonacci + 4 new chart patterns (new script, Kunal OK 24 Dec)
def _path(anchors, seed, noise=0.35):
    """Example closes through (index, price) anchors with small deterministic wiggles (charts say EXAMPLE)."""
    import random
    rnd, out = random.Random(seed), []
    for (i0, p0), (i1, p1) in zip(anchors, anchors[1:]):
        for i in range(i0, i1):
            out.append(round(p0 + (p1 - p0) * (i - i0) / (i1 - i0) + rnd.uniform(-noise, noise), 2))
    out.append(anchors[-1][1])
    return {"c": out, "o0": round(anchors[0][1] - 0.4, 2)}


def fib6():
    data = {
        "fib": _path([(0, 100), (14, 120), (22, 107.8), (34, 131)], 61, 0.45),
        "cup": _path([(0, 120), (6, 113), (12, 108), (18, 109), (24, 114), (30, 119.5), (33, 117.5), (36, 119), (40, 124)], 62, 0.4),
        "rw": _path([(0, 100), (5, 105), (8, 102.5), (13, 107), (16, 105.5), (20, 108.2), (22, 107.3), (24, 108.6), (30, 101)], 63, 0.25),
        "rect": _path([(0, 100), (4, 110), (8, 100.6), (12, 109.6), (16, 100.8), (20, 109.8), (24, 101), (28, 109.5), (32, 116)], 64, 0.35),
        "pen": _path([(0, 100), (8, 115), (11, 112.5), (13, 114.2), (15, 113), (17, 113.8), (22, 121)], 65, 0.25),
    }
    lo, hi = 100, 120
    lv = lambda r: round(hi - (hi - lo) * r, 2)
    fibl = [{"p": lv(r), "col": c, "label": f"{r * 100:.1f}%".replace(".0%", "%"), "dash": True}
            for r, c in [(0.236, "blue"), (0.382, "green"), (0.5, "gold"), (0.618, "gold"), (0.786, "red")]]
    FIB = lambda heading, frm=0, to=22, at=0, **kw: dict({"at": at, "type": "chart", "mode": "custom", "data": "fib", "from": frm, "to": to,
                                                       "heading": heading, "hlines": fibl}, **kw)
    CH = lambda d, heading, frm=0, to=None, at=0, **kw: dict({"at": at, "type": "chart", "mode": "custom", "data": d, "from": frm,
                                                            "to": len(data[d]["c"]) - 1 if to is None else to, "heading": heading}, **kw)
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("Price upar gaya, phir thoda gira, aur ek line pe aake *ruk* gaya. Log kehte hain, ye 61.8 percent wali line hai. Ye kya hai?",
          "प्राइस ऊपर गया, फिर थोड़ा गिरा, और एक लाइन पे आके रुक गया। लोग कहते हैं, ये इकसठ पॉइंट आठ परसेंट वाली लाइन है। ये क्या है?",
          [FIB("Ye line *kya hai?*", 0, 22, hlines=[fibl[3]])], min=5, chapter=ch(0, "Intro"),
          pops=[P("upar", "chart_up", "UPAR", "green"), P("ruk", "stop_sign", "YAHAN RUKA", "gold"), P("61", "question", "61.8%?", "gold")]),
        S("Aaj do cheezein. Pehle *Fibonacci*, phir chaar naye chart patterns.", "आज दो चीज़ें। पहले फ़िबोनाची, फिर चार नए चार्ट पैटर्न्स।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj *Fibonacci* + 4 patterns", "items": [
              {"w": "01 · 02", "t": "Fibonacci levels", "d": "Retracement, kaise lagaye"}, {"w": "03", "t": "Extension + galtiyan", "d": "Kahan tak, kya nahi"},
              {"w": "04 · 05", "t": "Cup and Handle + Wedge", "d": "Naye patterns"}, {"w": "06 · 07", "t": "Rectangle + Pennant", "d": "Range aur jhanda"}]}], min=7),
        S("Har cheez seedhi bhasha me, *chart* ke saath. Aur end me ek chhota sa quiz.", "हर चीज़ सीधी भाषा में, चार्ट के साथ। और एंड में एक छोटा सा क्विज़।",
          [E("Seedhi bhasha, *real chart*")], pops=[P("seedhi", "light_bulb", "SEEDHI BHASHA", "green"), P("chart", "bar_chart", "CHART KE SAATH", "blue"), P("quiz", "question", "END ME QUIZ", "gold")]),
        S("Video kaam ki lage, to channel *subscribe* kar lo. Chalo, shuru karte hain.", "वीडियो काम की लगे, तो चैनल सब्सक्राइब कर लो। चलो, शुरू करते हैं।",
          [E("Chalo *shuru*")], pops=[P("subscribe", "bell", "SUBSCRIBE", "red"), P("shuru", "rocket", "SHURU", "gold")]),
        # 1 what is fib
        S("*Fibonacci* ek number series hai. Zero, ek, ek, do, teen, paanch, aath, terah. Har number pichhle do numbers ka jod hai.",
          "फ़िबोनाची एक नंबर सीरीज़ है। ज़ीरो, एक, एक, दो, तीन, पाँच, आठ, तेरह। हर नंबर पिछले दो नंबर्स का जोड़ है।",
          [C(1, "Fibonacci Kya Hai"), E("0, 1, 1, 2, 3, *5, 8, 13*", at=0.3)], chapter=ch(1, "Fibonacci Kya Hai"),
          pops=[P("series", "abacus", "NUMBER SERIES", "blue"), P("paanch", "plus", "2 + 3 = 5", "gold"), P("jod", "plus", "PICHHLE 2 KA JOD", "green")]),
        S("Is series me ek number ko agle number se bhaag do, to lagbhag 0.618 aata hai. Isse *golden ratio* kehte hain.",
          "इस सीरीज़ में एक नंबर को अगले नंबर से भाग दो, तो लगभग ज़ीरो पॉइंट छह एक आठ आता है। इसे गोल्डन रेशियो कहते हैं।",
          [E("*0.618* = golden ratio")], pops=[P("bhaag", "divide", "55 ÷ 89", "blue"), P("0", "abacus", "≈ 0.618", "gold", big=True), P("golden", "sparkles", "GOLDEN RATIO", "gold")]),
        S("Ye ratio phoolon, shankh aur buildings ke design me bhi dikhta hai. Isliye log ise *market* pe bhi lagate hain.",
          "ये रेशियो फूलों, शंख और बिल्डिंग्स के डिज़ाइन में भी दिखता है। इसलिए लोग इसे मार्केट पे भी लगाते हैं।",
          [E("Nature se *market* tak")], pops=[P("phoolon", "seedling", "PHOOL", "green"), P("shankh", "spiral", "SHANKH", "blue"), P("buildings", "classical_building", "BUILDINGS", "gold"), P("market", "chart_up", "MARKET", "green")]),
        S("Par yaad rakho, market koi phool nahi. Fibonacci sirf levels dikhata hai, *guarantee* nahi deta.",
          "पर याद रखो, मार्केट कोई फूल नहीं। फ़िबोनाची सिर्फ़ लेवल्स दिखाता है, गारंटी नहीं देता।",
          [E("Levels haan, *guarantee* nahi", "red")], pops=[P("levels", "straight_ruler", "SIRF LEVELS", "blue"), P("guarantee", "cross", "GUARANTEE", "red", strike=True)]),
        # 2 retracement
        S("Market seedha nahi chalta. Upar jaata hai, phir thoda wapas aata hai. Is wapas aane ko *retracement* kehte hain.",
          "मार्केट सीधा नहीं चलता। ऊपर जाता है, फिर थोड़ा वापस आता है। इस वापस आने को रिट्रेसमेंट कहते हैं।",
          [C(2, "Retracement Levels"), CH("fib", "Wapas aana = *retracement*", 0, 22, at=0.3, hlines=[])], chapter=ch(2, "Retracement Levels"),
          pops=[P("upar", "chart_up", "UPAR", "green"), P("wapas", "rewind", "THODA WAPAS", "red"), P("retracement", "magnifier", "RETRACEMENT", "gold")]),
        S("Sawaal ye hai: wapas *kitna* aayega? Fibonacci kuch levels deta hai jahan log dhyan dete hain.",
          "सवाल ये है: वापस कितना आएगा? फ़िबोनाची कुछ लेवल्स देता है जहाँ लोग ध्यान देते हैं।",
          [FIB("Wapas *kitna?*", 0, 16)], pops=[P("kitna", "question", "KITNA WAPAS?", "gold"), P("levels", "straight_ruler", "FIB LEVELS", "blue")]),
        S("Main levels hain: 23.6, 38.2, 50, 61.8 aur 78.6 *percent*.", "मेन लेवल्स हैं: तेईस पॉइंट छह, अड़तीस पॉइंट दो, पचास, इकसठ पॉइंट आठ और अठहत्तर पॉइंट छह परसेंट।",
          [FIB("5 main *levels*", 0, 16)], min=6, pops=[P("main", "straight_ruler", "23.6 · 38.2 · 50", "blue"), P("aur", "straight_ruler", "61.8 · 78.6", "gold")]),
        S("38.2 matlab move ka thoda sa hissa wapas. Strong trend me aksar itna hi *pullback* hota hai.",
          "अड़तीस पॉइंट दो मतलब मूव का थोड़ा सा हिस्सा वापस। स्ट्रॉन्ग ट्रेंड में अक्सर इतना ही पुलबैक होता है।",
          [FIB("38.2% = *halka* pullback", 0, 17, hlines=[fibl[1]])], pops=[P("thoda", "check", "THODA WAPAS", "green"), P("strong", "rocket", "STRONG TREND", "green")]),
        S("50 percent asal me Fibonacci number *nahi* hai. Par traders ise itna dekhte hain ki ye bhi list me aa gaya.",
          "पचास परसेंट असल में फ़िबोनाची नंबर नहीं है। पर ट्रेडर्स इसे इतना देखते हैं कि ये भी लिस्ट में आ गया।",
          [FIB("50% = *Fibonacci nahi*", 0, 20, hlines=[fibl[2]])], pops=[P("50", "cross", "50% FIB NAHI", "red"), P("traders", "eyes", "PAR SAB DEKHTE", "gold")]),
        S("61.8 ko *golden level* kehte hain. Bahut se traders yahan buyers ka wait karte hain.",
          "इकसठ पॉइंट आठ को गोल्डन लेवल कहते हैं। बहुत से ट्रेडर्स यहाँ बायर्स का वेट करते हैं।",
          [FIB("61.8% = *golden level*", 0, 24, hlines=[fibl[3]])], pops=[P("golden", "sparkles", "GOLDEN LEVEL", "gold", big=True), P("buyers", "eyes", "BUYERS KA WAIT", "green")]),
        S("Seedhi chadhai socho: beech ki seedhi pe ruk ke saans lena normal hai. Neeche tak gir jaana, wo *khatra* hai.",
          "सीढ़ी चढ़ाई सोचो: बीच की सीढ़ी पे रुक के साँस लेना नॉर्मल है। नीचे तक गिर जाना, वो ख़तरा है।",
          [E("Seedhi pe *saans* lo")], pops=[P("seedhi", "classical_building", "SEEDHI", "gold", big=True), P("saans", "check", "RUKNA = NORMAL", "green"), P("khatra", "warning", "NEECHE GIRNA = KHATRA", "red")]),
        # 3 how to draw
        S("Fibonacci lagane ke liye do points chahiye: ek *swing low*, ek swing high.",
          "फ़िबोनाची लगाने के लिए दो पॉइंट्स चाहिए: एक स्विंग लो, एक स्विंग हाई।",
          [C(3, "Chart Pe Kaise Lagaye"), CH("fib", "*Swing low* → swing high", 0, 14, at=0.3, marks=[{"i": 0, "pos": "below", "text": "SWING LOW"}, {"i": 14, "pos": "above", "text": "SWING HIGH"}])],
          chapter=ch(3, "Chart Pe Kaise Lagaye"), pops=[P("low", "chart_down", "SWING LOW", "red"), P("high", "chart_up", "SWING HIGH", "green")]),
        S("Uptrend me swing low se swing high tak tool *kheencho*. Levels apne aap ban jaate hain.",
          "अपट्रेंड में स्विंग लो से स्विंग हाई तक टूल खींचो। लेवल्स अपने आप बन जाते हैं।",
          [FIB("Low → high *kheencho*", 0, 14)], pops=[P("uptrend", "chart_up", "UPTREND", "green"), P("kheencho", "writing_hand", "TOOL KHEENCHO", "gold"), P("levels", "straight_ruler", "LEVELS READY", "blue")]),
        S("Downtrend me *ulta*: swing high se swing low tak.", "डाउनट्रेंड में उल्टा: स्विंग हाई से स्विंग लो तक।",
          [E("Downtrend: *high → low*")], pops=[P("downtrend", "chart_down", "DOWNTREND", "red"), P("ulta", "rewind", "HIGH → LOW", "gold")]),
        S("Sabse zaroori: swing *saaf* hona chahiye. Chhote chhote hil dul pe Fibonacci lagaoge, to har jagah line hi line hogi.",
          "सबसे ज़रूरी: स्विंग साफ़ होना चाहिए। छोटे छोटे हिल डुल पे फ़िबोनाची लगाओगे, तो हर जगह लाइन ही लाइन होगी।",
          [E("Swing *saaf* chahiye")], pops=[P("saaf", "sparkles", "SAAF SWING", "green"), P("hil", "spiral", "HIL-DUL", "red", strike=True), P("har", "warning", "LINE HI LINE", "red")]),
        S("Bade timeframe pe lagao, jaise *daily*. Wahan levels zyada log dekhte hain.", "बड़े टाइमफ़्रेम पे लगाओ, जैसे डेली। वहाँ लेवल्स ज़्यादा लोग देखते हैं।",
          [E("Pehle *daily* chart")], pops=[P("daily", "calendar", "DAILY CHART", "gold"), P("zyada", "eyes", "ZYADA LOG DEKHTE", "blue")]),
        # 4 extension
        S("Retracement batata hai price kitna wapas aaya. *Extension* batata hai pichhla high todne ke baad move kahan tak gaya.",
          "रिट्रेसमेंट बताता है प्राइस कितना वापस आया। एक्सटेंशन बताता है पिछला हाई तोड़ने के बाद मूव कहाँ तक गया।",
          [C(4, "Extension"), CH("fib", "High ke paar = *extension*", 0, 34, at=0.3,
                                  hlines=[{"p": 120, "col": "blue", "label": "PICHHLA HIGH", "dash": True}])], chapter=ch(4, "Extension"),
          pops=[P("retracement", "rewind", "RETRACEMENT = WAPAS", "blue"), P("extension", "rocket", "EXTENSION = AAGE", "green")]),
        S("Common extension levels hain 127.2 aur *161.8* percent.", "कॉमन एक्सटेंशन लेवल्स हैं एक सौ सत्ताईस पॉइंट दो और एक सौ इकसठ पॉइंट आठ परसेंट।",
          [CH("fib", "*127.2%* · *161.8%*", 0, 34, lo=98, hi=134, hlines=[{"p": round(lo + (hi - lo) * 1.272, 2), "col": "blue", "label": "127.2%", "dash": True},
                                                        {"p": round(lo + (hi - lo) * 1.618, 2), "col": "gold", "label": "161.8%", "dash": True}])],
          min=5, pops=[P("127", "straight_ruler", "127.2%", "blue"), P("161", "straight_ruler", "161.8%", "gold")]),
        S("Bahut se traders in levels pe dekhte hain ki move *thak* raha hai ya nahi.", "बहुत से ट्रेडर्स इन लेवल्स पे देखते हैं कि मूव थक रहा है या नहीं।",
          [E("Move *thak* raha?")], pops=[P("traders", "eyes", "TRADERS DEKHTE", "blue"), P("thak", "zzz", "MOVE THAKA?", "gold")]),
        S("Par ye *bhavishyavani* nahi hai. Price 161.8 ke paar bhi ja sakta hai, aur pehle bhi ruk sakta hai.",
          "पर ये भविष्यवाणी नहीं है। प्राइस एक सौ इकसठ पॉइंट आठ के पार भी जा सकता है, और पहले भी रुक सकता है।",
          [E("*Bhavishyavani* nahi", "red")], pops=[P("bhavishyavani", "crystal", "BHAVISHYAVANI", "red", strike=True), P("paar", "chart_up", "PAAR BHI JA SAKTA", "green"), P("pehle", "stop_sign", "PEHLE BHI RUK SAKTA", "red")]),
        # 5 mistakes
        S("Pehli galti: har level pe *trade* lena. Paanch levels hain, to koi na koi to chhoo hi jayega.",
          "पहली ग़लती: हर लेवल पे ट्रेड लेना। पाँच लेवल्स हैं, तो कोई न कोई तो छू ही जाएगा।",
          [C(5, "Fibonacci Galtiyan"), E("1. Har level pe *trade*", "red", at=0.3)], chapter=ch(5, "Fibonacci Galtiyan"),
          pops=[P("har", "cross", "HAR LEVEL PE TRADE", "red", strike=True), P("paanch", "straight_ruler", "5 LEVELS", "gold"), P("chhoo", "warning", "KOI NA KOI CHHOOYEGA", "red")]),
        S("Doosri galti: galat swing chun-na, phir levels ko sahi saabit karne ke liye baar baar line *hilana*.",
          "दूसरी ग़लती: ग़लत स्विंग चुनना, फिर लेवल्स को सही साबित करने के लिए बार बार लाइन हिलाना।",
          [E("2. Line *hilana*", "red")], pops=[P("galat", "cross", "GALAT SWING", "red"), P("hilana", "spiral", "LINE HILANA", "red")]),
        S("Teesri galti: *sirf* Fibonacci dekhna. Level tab kaam ka hai jab wahan support, candle ya volume bhi saath ho.",
          "तीसरी ग़लती: सिर्फ़ फ़िबोनाची देखना। लेवल तब काम का है जब वहाँ सपोर्ट, कैंडल या वॉल्यूम भी साथ हो।",
          [E("3. *Sirf* Fibonacci", "red")], pops=[P("sirf", "cross", "SIRF FIB", "red", strike=True), P("support", "brick", "SUPPORT", "green"), P("candle", "bar_chart", "CANDLE", "gold"), P("volume", "bar_chart", "VOLUME", "blue")]),
        S("Isse *confluence* kehte hain. Ek jagah do teen reason, tabhi level strong.", "इसे कॉन्फ़्लुएंस कहते हैं। एक जगह दो तीन रीज़न, तभी लेवल स्ट्रॉन्ग।",
          [E("*Confluence* = strong")], pops=[P("confluence", "bullseye", "CONFLUENCE", "gold", big=True), P("teen", "check", "2-3 REASON", "green")]),
        # 6 cup and handle
        S("Ab chart patterns. Pehla: *cup and handle*.", "अब चार्ट पैटर्न्स। पहला: कप एंड हैंडल।",
          [C(6, "Cup and Handle"), CH("cup", "*Cup and Handle*", 0, 30, at=0.3)], chapter=ch(6, "Cup and Handle"), min=4,
          pops=[P("cup", "trophy", "CUP AND HANDLE", "gold")]),
        S("Price dheere dheere gira, *gol* bottom banaya, aur wapas upar aaya. Ye bana cup.",
          "प्राइस धीरे धीरे गिरा, गोल बॉटम बनाया, और वापस ऊपर आया। ये बना कप।",
          [CH("cup", "Gol bottom = *cup*", 0, 30)], pops=[P("gira", "chart_down", "DHEERE GIRA", "red"), P("gol", "spiral", "GOL BOTTOM", "gold"), P("upar", "chart_up", "WAPAS UPAR", "green")]),
        S("Phir upar pahunch ke thoda sa neeche aaya, chhota sa. Ye bana *handle*.", "फिर ऊपर पहुँच के थोड़ा सा नीचे आया, छोटा सा। ये बना हैंडल।",
          [CH("cup", "Chhota dip = *handle*", 0, 36)], pops=[P("neeche", "chart_down", "CHHOTA DIP", "red"), P("handle", "check", "HANDLE", "gold")]),
        S("Chai ke cup jaisa: gol *katori*, aur side me chhota handle.", "चाय के कप जैसा: गोल कटोरी, और साइड में छोटा हैंडल।",
          [E("Chai ka *cup*")], pops=[P("chai", "trophy", "CHAI KA CUP", "gold", big=True), P("katori", "spiral", "GOL KATORI", "blue"), P("handle", "check", "CHHOTA HANDLE", "green")]),
        S("Pattern tab poora hota hai jab price cup ke upar wale *kinare* ko todta hai. Usse pehle bas shape hai.",
          "पैटर्न तब पूरा होता है जब प्राइस कप के ऊपर वाले किनारे को तोड़ता है। उससे पहले बस शेप है।",
          [CH("cup", "Kinara toota = *poora*", 0, 40, hlines=[{"p": 120, "col": "gold", "label": "KINARA", "dash": True}])],
          pops=[P("kinare", "collision", "KINARA TOOTA", "green"), P("shape", "question", "PEHLE = BAS SHAPE", "gold")]),
        # 7 wedge
        S("Doosra pattern: *wedge*. Do lines, jo dheere dheere paas aati hain, aur dono ek hi taraf jhuki hoti hain.",
          "दूसरा पैटर्न: वेज। दो लाइन्स, जो धीरे धीरे पास आती हैं, और दोनों एक ही तरफ़ झुकी होती हैं।",
          [C(7, "Wedge"), CH("rw", "*Wedge* = do jhuki lines", 0, 24, at=0.3)], chapter=ch(7, "Wedge"),
          pops=[P("wedge", "straight_ruler", "WEDGE", "gold"), P("paas", "arrow_right", "LINES PAAS", "blue"), P("jhuki", "chart_up", "EK HI TARAF JHUKI", "green")]),
        S("Rising wedge: dono lines upar jaa rahi, par upar wali dheemi. Price chadh raha hai, par *taqat* kam ho rahi hai.",
          "राइज़िंग वेज: दोनों लाइन्स ऊपर जा रहीं, पर ऊपर वाली धीमी। प्राइस चढ़ रहा है, पर ताक़त कम हो रही है।",
          [CH("rw", "Rising wedge: *taqat kam*", 0, 24)], pops=[P("rising", "chart_up", "RISING WEDGE", "green"), P("dheemi", "turtle", "UPAR WALI DHEEMI", "blue"), P("taqat", "hourglass_not_done", "TAQAT KAM", "red")]),
        S("Rising wedge aksar *neeche* toot-ta hai. Aksar, hamesha nahi.", "राइज़िंग वेज अक्सर नीचे टूटता है। अक्सर, हमेशा नहीं।",
          [CH("rw", "Aksar *neeche* toota", 0, 30, hstyle="red")], pops=[P("neeche", "chart_down", "AKSAR NEECHE", "red"), P("hamesha", "cross", "HAMESHA NAHI", "gold")]),
        S("Falling wedge iska *ulta*. Dono lines neeche, aur aksar upar ki taraf toot-ta hai.", "फ़ॉलिंग वेज इसका उल्टा। दोनों लाइन्स नीचे, और अक्सर ऊपर की तरफ़ टूटता है।",
          [E("Falling wedge = *ulta*")], pops=[P("falling", "chart_down", "FALLING WEDGE", "red"), P("upar", "chart_up", "AKSAR UPAR", "green")]),
        S("Galti: wedge ke andar hi andaza laga ke kood jaana. *Breakout* ka wait karo.", "ग़लती: वेज के अंदर ही अंदाज़ा लगा के कूद जाना। ब्रेकआउट का वेट करो।",
          [E("Pehle *breakout*", "red")], pops=[P("andaza", "thinking_face", "ANDAZA", "red", strike=True), P("breakout", "collision", "BREAKOUT KA WAIT", "green")]),
        # 8 rectangle
        S("Teesra pattern: *rectangle*. Price ek seedhe upar aur seedhe neeche level ke beech ghoomta rehta hai.",
          "तीसरा पैटर्न: रेक्टेंगल। प्राइस एक सीधे ऊपर और सीधे नीचे लेवल के बीच घूमता रहता है।",
          [C(8, "Rectangle"), CH("rect", "*Rectangle* = range", 0, 28, at=0.3, zones=[{"lo": 100.3, "hi": 110.1, "col": "blue"}])], chapter=ch(8, "Rectangle"),
          pops=[P("rectangle", "straight_ruler", "RECTANGLE", "gold"), P("ghoomta", "spiral", "RANGE ME GHOOMTA", "blue")]),
        S("Upar resistance, neeche support. Beech me buyers aur sellers ki *rassa kashi*.", "ऊपर रेज़िस्टेंस, नीचे सपोर्ट। बीच में बायर्स और सेलर्स की रस्सा कशी।",
          [CH("rect", "Buyers vs sellers *rassa kashi*", 0, 28, hlines=[{"p": 110, "col": "red", "label": "RESISTANCE"}, {"p": 100.4, "col": "green", "label": "SUPPORT"}])],
          pops=[P("resistance", "brick", "RESISTANCE", "red"), P("support", "brick", "SUPPORT", "green"), P("rassa", "balance_scale", "RASSA KASHI", "gold")]),
        S("Jab price kisi ek side ko *volume* ke saath todta hai, tab rectangle ka faisla hota hai.", "जब प्राइस किसी एक साइड को वॉल्यूम के साथ तोड़ता है, तब रेक्टेंगल का फ़ैसला होता है।",
          [CH("rect", "Volume + toota = *faisla*", 0, 32, hlines=[{"p": 110, "col": "gold", "label": "RESISTANCE"}])],
          pops=[P("volume", "bar_chart", "VOLUME SAATH", "blue"), P("faisla", "collision", "FAISLA", "green")]),
        S("Beech me hi trade lena sabse *risky* hai. Wahan direction pata hi nahi.", "बीच में ही ट्रेड लेना सबसे रिस्की है। वहाँ डायरेक्शन पता ही नहीं।",
          [E("Beech me = *risky*", "red")], pops=[P("beech", "warning", "BEECH ME TRADE", "red"), P("direction", "question", "DIRECTION?", "gold")]),
        # 9 pennant
        S("Chautha pattern: *pennant*. Pehle ek tez move, jaise ek lamba danda.", "चौथा पैटर्न: पेनेंट। पहले एक तेज़ मूव, जैसे एक लंबा डंडा।",
          [C(9, "Pennant"), CH("pen", "Pehle *danda*", 0, 8, at=0.3)], chapter=ch(9, "Pennant"),
          pops=[P("pennant", "straight_ruler", "PENNANT", "gold"), P("tez", "rocket", "TEZ MOVE", "green"), P("danda", "straight_ruler", "DANDA", "blue")]),
        S("Phir chhota sa triangle, jahan price thoda *aaram* karta hai. Ye hai jhanda.", "फिर छोटा सा ट्रायंगल, जहाँ प्राइस थोड़ा आराम करता है। ये है झंडा।",
          [CH("pen", "Phir chhota *jhanda*", 0, 17)], pops=[P("triangle", "straight_ruler", "CHHOTA TRIANGLE", "blue"), P("aaram", "zzz", "AARAM", "gold"), P("jhanda", "check", "JHANDA", "green")]),
        S("Flag me lines parallel hoti hain. Pennant me lines *paas* aati hain. Bas itna fark.", "फ़्लैग में लाइन्स पैरेलल होती हैं। पेनेंट में लाइन्स पास आती हैं। बस इतना फ़र्क।",
          [E("Flag vs *Pennant*")], pops=[P("flag", "straight_ruler", "FLAG = PARALLEL", "blue"), P("paas", "arrow_right", "PENNANT = PAAS", "gold")]),
        S("Pennant chhota hota hai, kuch hi candles ka. Bahut *lamba* chale, to wo pennant nahi raha.", "पेनेंट छोटा होता है, कुछ ही कैंडल्स का। बहुत लंबा चले, तो वो पेनेंट नहीं रहा।",
          [CH("pen", "Chhota = *pennant*", 0, 22)], pops=[P("chhota", "check", "KUCH CANDLES", "green"), P("lamba", "cross", "LAMBA = PENNANT NAHI", "red")]),
        # 10 combine
        S("Ab dono ko saath *jodo*. Pattern shape dikhata hai, Fibonacci level dikhata hai.", "अब दोनों को साथ जोड़ो। पैटर्न शेप दिखाता है, फ़िबोनाची लेवल दिखाता है।",
          [C(10, "Pattern + Fibonacci"), E("Pattern + *Fibonacci*", at=0.3)], chapter=ch(10, "Pattern + Fibonacci"),
          pops=[P("pattern", "puzzle_piece", "PATTERN = SHAPE", "blue"), P("fibonacci", "straight_ruler", "FIB = LEVEL", "gold")]),
        S("Jaise handle ka neeche wala point 38.2 ya 50 ke paas ho, to wo level aur bhi *dhyan* dene layak.",
          "जैसे हैंडल का नीचे वाला पॉइंट अड़तीस पॉइंट दो या पचास के पास हो, तो वो लेवल और भी ध्यान देने लायक।",
          [E("Handle + Fib = *dhyan do*")], pops=[P("handle", "trophy", "HANDLE", "gold"), P("38", "straight_ruler", "38.2 / 50", "blue"), P("dhyan", "eyes", "DHYAN DO", "green")]),
        S("Checklist: trend kya hai? Pattern poora hua? Level pe confluence hai? *Volume* saath hai?",
          "चेकलिस्ट: ट्रेंड क्या है? पैटर्न पूरा हुआ? लेवल पे कॉन्फ़्लुएंस है? वॉल्यूम साथ है?",
          [E("*Checklist*")], pops=[P("trend", "chart_up", "1. TREND", "green"), P("pattern", "check", "2. PATTERN POORA", "gold"), P("confluence", "bullseye", "3. CONFLUENCE", "blue"), P("volume", "bar_chart", "4. VOLUME", "green")]),
        S("Aur sabse pehle: *stop loss* kahan, aur risk kitna. Ye video four me detail me hai.", "और सबसे पहले: स्टॉप लॉस कहाँ, और रिस्क कितना। ये वीडियो फ़ोर में डिटेल में है।",
          [E("Pehle *stop loss*")], pops=[P("stop", "stop_sign", "STOP LOSS", "red"), P("risk", "shield", "RISK KITNA", "gold"), P("video", "video_camera", "VIDEO 4", "blue")]),
    ]
    sc += quiz(11, [
        ("Pehla sawaal. Golden ratio kaunsa level hai? 50, ya 61.8?", "पहला सवाल। गोल्डन रेशियो कौनसा लेवल है? पचास, या इकसठ पॉइंट आठ?",
         "Jawab: *61.8*. 50 asal me Fibonacci number hi nahi hai.", "जवाब: इकसठ पॉइंट आठ। पचास असल में फ़िबोनाची नंबर ही नहीं है।",
         "*Golden* level?", ["A · 50%", "B · 61.8%"], 1),
        ("Doosra. Rising wedge aksar kis taraf toot-ta hai?", "दूसरा। राइज़िंग वेज अक्सर किस तरफ़ टूटता है?",
         "Jawab: *neeche*. Par aksar, hamesha nahi. Breakout ka wait karo.", "जवाब: नीचे। पर अक्सर, हमेशा नहीं। ब्रेकआउट का वेट करो।",
         "*Rising wedge* kidhar?", ["A · Upar", "B · Neeche"], 1),
        ("Teesra. Cup and handle poora kab hota hai? Handle bante hi, ya kinara tootne pe?",
         "तीसरा। कप एंड हैंडल पूरा कब होता है? हैंडल बनते ही, या किनारा टूटने पे?",
         "Jawab: *kinara* tootne pe. Usse pehle bas shape hai.", "जवाब: किनारा टूटने पे। उससे पहले बस शेप है।",
         "Cup and handle *poora* kab?", ["A · Handle bante hi", "B · Kinara tootne pe"], 1)])
    sc += outro("Ek line yaad rakho. Fibonacci ya pattern *akele* kuch nahi. Level, pattern aur risk, teeno saath.",
                "एक लाइन याद रखो। फ़िबोनाची या पैटर्न अकेले कुछ नहीं। लेवल, पैटर्न और रिस्क, तीनों साथ।",
                T(("Ek line yaad rakho", "thin"), ("Level + Pattern", "big"), ("+ *Risk*", "big")),
                "Pehli paanch videos description me hain. Subscribe kar lo, agli video miss mat karna.",
                "पहली पाँच वीडियोज़ डिस्क्रिप्शन में हैं। सब्सक्राइब कर लो, अगली वीडियो मिस मत करना।",
                T(("Pehli 5 videos", "thin"), ("*Description* me", "big"), ("Subscribe", "thin")))
    links = ("Step by step videos:\n1. Chart Kaise Padhe: https://youtu.be/bqnS5rEyjdc\n2. Candlestick + Chart Patterns: https://youtu.be/f8E16RGRRJg\n"
             "3. Indicators (RSI, MACD, MA): https://youtu.be/AFbdEFmfaGg\n4. Stop Loss + Risk Management: https://youtu.be/CE47VUrtB8o\n"
             "5. Share Market Kaise Sikhe (Roadmap): https://youtu.be/1Ybhqu36gi4")
    yt = {"title": "Fibonacci Retracement Hindi Mein + 4 Chart Patterns (Cup and Handle, Wedge, Rectangle, Pennant)",
          "description": desc("Fibonacci retracement Hindi mein: golden ratio 61.8, levels kaise lagaye, extension 161.8, aur common galtiyan. "
                              "Saath me 4 chart patterns: cup and handle, rising aur falling wedge, rectangle aur pennant. Beginners ke liye, real chart ke saath.\n\n" + links,
                              "FIBONACCI", "#Fibonacci #ChartPatterns #TechnicalAnalysisHindi"),
          "tags": ["fibonacci retracement in hindi", "fibonacci kaise lagaye", "golden ratio trading", "fibonacci extension", "cup and handle pattern",
                   "rising wedge falling wedge", "rectangle pattern", "pennant pattern", "chart patterns hindi", "technical analysis hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "61.8% Ka|Raaz|Fibonacci", "small": "Fibonacci + 4 patterns · Hindi", "tag": "GOLDEN RATIO"},
                     {"variant": 2, "big": "Fibonacci|Hindi|Mein", "small": "Cup · Wedge · Rectangle · Pennant", "tag": "4 PATTERNS"},
                     {"variant": 3, "big": "Ye Line|Dekhi?|61.8%", "small": "Retracement simple bhasha me", "tag": "BEGINNERS"}]}
    return data, sc, yt, "Fibonacci + Chart Patterns", "Next"


# ------------------------------------------------------------------ Video 7: market kyu gir raha hai (2026 story)
# Facts (checked 24 Dec 2026): marketcalls.in 2026 year in review (data to 22 Dec): Nifty 2025 close 26,129.60, only record close
# 2 Jan 2026, low 22,231.80 on 8 Oct (-15.56% from peak), 25,465.20 on 22 Dec (-2.54% YTD); FII net -Rs 3,15,168.8 cr (sold on 152 of
# 241 sessions), DII +Rs 6,79,787.2 cr (bought on 147 of those 152 days), November FII +Rs 1.36 lakh cr.
# kalingatv.com 22 Dec 2026: US 10-year yield back above 5%, Brent $85-90, West Asia / Hormuz tension, year-end selling, new listings.
# newkerala.com 12 Dec 2026 (AMFI): November SIP inflow Rs 31,965 crore.
def crash7():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("2 January 2026. Nifty record pe tha. Aur 8 October tak wahi Nifty *pandrah percent* se zyada gir chuka tha.",
          "दो जनवरी दो हज़ार छब्बीस। निफ़्टी रिकॉर्ड पे था। और आठ अक्टूबर तक वही निफ़्टी पंद्रह परसेंट से ज़्यादा गिर चुका था।",
          [E("2026: Nifty *-15%*", "red")], min=5, chapter=ch(0, "Intro"),
          pops=[P("january", "trophy", "2 JAN: RECORD", "green"), P("october", "calendar", "8 OCT", "blue"), P("pandrah", "chart_down", "-15.6%", "red", big=True)]),
        S("Phir November me thoda sambhla, aur December me phir girne laga. Sab pooch rahe hain: *market kyu gir raha hai?*",
          "फिर नवंबर में थोड़ा संभला, और दिसंबर में फिर गिरने लगा। सब पूछ रहे हैं: मार्केट क्यों गिर रहा है?",
          [E("Market *kyu gir raha hai?*")], pops=[P("november", "chart_up", "NOV: SAMBHLA", "green"), P("december", "chart_down", "DEC: PHIR GIRA", "red"), P("kyu", "question", "KYU?", "gold")]),
        S("Aaj poori kahani, *asli numbers* ke saath. Kaun bech raha hai, kyu bech raha hai, aur market ko kisne sambhala.",
          "आज पूरी कहानी, असली नंबर्स के साथ। कौन बेच रहा है, क्यों बेच रहा है, और मार्केट को किसने संभाला।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj ki *kahani*", "items": [
              {"w": "01", "t": "2026 ki timeline", "d": "Record se -15% tak"}, {"w": "02 · 03", "t": "FII + US bond yield", "d": "Paisa bahar kyu gaya"},
              {"w": "04", "t": "Crude oil + tension", "d": "Tel ka bill"}, {"w": "05 · 06", "t": "SIP ne sambhala", "d": "Aur aapke liye matlab"}]}], min=7),
        S("Koi tip nahi, koi prediction nahi. Sirf samajh. Video kaam ki lage, to *subscribe* kar lo.",
          "कोई टिप नहीं, कोई प्रेडिक्शन नहीं। सिर्फ़ समझ। वीडियो काम की लगे, तो सब्सक्राइब कर लो।",
          [E("Sirf *samajh*")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("prediction", "crystal", "NO PREDICTION", "red", strike=True), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1 timeline
        S("Pehle timeline. 2025 ke end me Nifty lagbhag *26,130* pe band hua tha.",
          "पहले टाइमलाइन। दो हज़ार पच्चीस के एंड में निफ़्टी लगभग छब्बीस हज़ार एक सौ तीस पे बंद हुआ था।",
          [C(1, "2026 Ki Timeline"), E("Start: *26,130*", at=0.3)], chapter=ch(1, "2026 Ki Timeline"),
          pops=[P("2025", "calendar", "31 DEC 2025", "blue"), P("26", "bar_chart", "NIFTY 26,130", "gold", big=True)]),
        S("2 January ko record close aaya. Aur dhyan do, poore saal me ye *ek hi* record close tha.",
          "दो जनवरी को रिकॉर्ड क्लोज़ आया। और ध्यान दो, पूरे साल में ये एक ही रिकॉर्ड क्लोज़ था।",
          [E("Saal ka *ek hi* record")], pops=[P("record", "trophy", "2 JAN RECORD", "green"), P("ek", "warning", "SIRF 1 BAAR", "gold")]),
        S("Phir girawat shuru. 8 October ko Nifty *22,232* tak aa gaya. Peak se lagbhag saadhe pandrah percent neeche.",
          "फिर गिरावट शुरू। आठ अक्टूबर को निफ़्टी बाईस हज़ार दो सौ बत्तीस तक आ गया। पीक से लगभग साढ़े पंद्रह परसेंट नीचे।",
          [E("8 Oct: *22,232*", "red")], pops=[P("girawat", "chart_down", "GIRAWAT", "red"), P("22", "bar_chart", "22,232", "red", big=True), P("peak", "chart_down", "PEAK SE -15.6%", "red")]),
        S("November me foreign investors ne achhi kharidaari ki, aur market *sambhla*.",
          "नवंबर में फ़ॉरेन इन्वेस्टर्स ने अच्छी ख़रीदारी की, और मार्केट संभला।",
          [E("November: *sambhla*")], pops=[P("november", "calendar", "NOVEMBER", "blue"), P("kharidaari", "money_bag", "FII BUY ₹1.36 LAKH CR", "green"), P("sambhla", "chart_up", "RECOVERY", "green")]),
        S("Aur 22 December ko Nifty *25,465* pe tha. Yani saal shuru hone se abhi bhi lagbhag dhai percent neeche.",
          "और बाईस दिसंबर को निफ़्टी पच्चीस हज़ार चार सौ पैंसठ पे था। यानी साल शुरू होने से अभी भी लगभग ढाई परसेंट नीचे।",
          [E("22 Dec: *25,465*")], pops=[P("22", "calendar", "22 DEC", "blue"), P("25", "bar_chart", "25,465", "gold", big=True), P("dhai", "chart_down", "YTD -2.5%", "red")]),
        S("Matlab saal bhar ka hisaab: pehle bada *gadda*, phir aadha bhara, aur abhi phir hil raha hai.",
          "मतलब साल भर का हिसाब: पहले बड़ा गड्ढा, फिर आधा भरा, और अभी फिर हिल रहा है।",
          [E("Gadda, *recovery*, phir hilna")], pops=[P("gadda", "collision", "BADA GADDA", "red"), P("bhara", "chart_up", "AADHA BHARA", "green"), P("hil", "spiral", "PHIR HIL RAHA", "gold")]),
        # 2 FII
        S("Ab sabse bada reason: *FII*. Matlab foreign institutional investors, videsh ke bade funds.",
          "अब सबसे बड़ा रीज़न: एफ़ आई आई। मतलब फ़ॉरेन इंस्टिट्यूशनल इन्वेस्टर्स, विदेश के बड़े फ़ंड्स।",
          [C(2, "Reason 1: FII Selling"), E("*FII* = videsh ke funds", at=0.3)], chapter=ch(2, "Reason 1: FII Selling"),
          pops=[P("fii", "world_map", "FII", "blue", big=True), P("videsh", "bank", "VIDESH KE FUNDS", "gold")]),
        S("2026 me 22 December tak FII ne cash market me lagbhag *3.15 lakh crore* rupaye ke shares net beche.",
          "दो हज़ार छब्बीस में बाईस दिसंबर तक एफ़ आई आई ने कैश मार्केट में लगभग तीन पॉइंट एक पाँच लाख करोड़ रुपये के शेयर्स नेट बेचे।",
          [E("FII: *-₹3.15 lakh cr*", "red")], pops=[P("2026", "calendar", "1 JAN – 22 DEC", "blue"), P("3", "money_with_wings", "-₹3.15 LAKH CR", "red", big=True)]),
        S("241 trading dino me se *152 din* wo bechne wale side pe the.",
          "दो सौ इकतालीस ट्रेडिंग दिनों में से एक सौ बावन दिन वो बेचने वाले साइड पे थे।",
          [E("*152 / 241* din bechna")], pops=[P("241", "calendar", "241 DIN", "blue"), P("152", "chart_down", "152 DIN SELL", "red", big=True)]),
        S("Jab itna bada khiladi baar baar bechta hai, to price pe *dabaav* aata hi hai. Bechne wale zyada, price neeche.",
          "जब इतना बड़ा खिलाड़ी बार बार बेचता है, तो प्राइस पे दबाव आता ही है। बेचने वाले ज़्यादा, प्राइस नीचे।",
          [E("Bechne wale zyada = *dabaav*")], pops=[P("khiladi", "person", "BADA KHILADI", "blue"), P("dabaav", "chart_down", "DABAAV", "red"), P("price", "chart_down", "PRICE ↓", "red")]),
        # 3 US yields
        S("Par FII bech kyu rahe hain? Ek bada kaaran: America me *bond yield*.",
          "पर एफ़ आई आई बेच क्यों रहे हैं? एक बड़ा कारण: अमेरिका में बॉन्ड यील्ड।",
          [C(3, "Reason 2: US Bond Yield"), E("Kaaran: *US bond yield*", at=0.3)], chapter=ch(3, "Reason 2: US Bond Yield"),
          pops=[P("kyu", "question", "KYU BECH RAHE?", "gold"), P("bond", "bank", "US BOND YIELD", "blue", big=True)]),
        S("Bond yield matlab sarkar ko udhaar dene pe milne wala byaaj. December me America ka 10 saal ka yield phir *5 percent* ke upar gaya.",
          "बॉन्ड यील्ड मतलब सरकार को उधार देने पे मिलने वाला ब्याज। दिसंबर में अमेरिका का दस साल का यील्ड फिर पाँच परसेंट के ऊपर गया।",
          [E("US 10Y yield *> 5%*")], pops=[P("byaaj", "money_bag", "BYAAJ", "gold"), P("10", "calendar", "10 SAAL", "blue"), P("5", "chart_up", "> 5%", "red", big=True)]),
        S("Socho, ghar ke paas bank *safe* 5 percent de raha hai. To door ke risky bazaar me paisa kyu rakhoge?",
          "सोचो, घर के पास बैंक सेफ़ पाँच परसेंट दे रहा है। तो दूर के रिस्की बाज़ार में पैसा क्यों रखोगे?",
          [E("Ghar pe *safe* 5%")], pops=[P("bank", "bank", "GHAR PE SAFE 5%", "green", big=True), P("risky", "warning", "DOOR KA RISKY BAZAAR", "red")]),
        S("Bade funds bhi yahi sochte hain. Isliye US yield badhta hai, to paisa emerging markets se *wapas* America jaata hai.",
          "बड़े फ़ंड्स भी यही सोचते हैं। इसलिए यू एस यील्ड बढ़ता है, तो पैसा इमर्जिंग मार्केट्स से वापस अमेरिका जाता है।",
          [E("Paisa *wapas* America")], pops=[P("yield", "chart_up", "YIELD ↑", "red"), P("wapas", "arrow_right", "PAISA WAPAS US", "blue"), P("america", "world_map", "AMERICA", "gold")]),
        S("Aur jab dollar mazboot hota hai, to videshi investor ke liye rupee me kamaai *kam* dikhti hai. Ek aur wajah bechne ki.",
          "और जब डॉलर मज़बूत होता है, तो विदेशी इन्वेस्टर के लिए रुपये में कमाई कम दिखती है। एक और वजह बेचने की।",
          [E("Dollar *mazboot*")], pops=[P("dollar", "money_bag", "DOLLAR MAZBOOT", "green"), P("kam", "chart_down", "RUPEE KAMAAI KAM", "red")]),
        # 4 oil
        S("Teesra reason: *crude oil*. India apna zyada tar tel bahar se khareedta hai.",
          "तीसरा रीज़न: क्रूड ऑयल। इंडिया अपना ज़्यादा तर तेल बाहर से ख़रीदता है।",
          [C(4, "Reason 3: Crude Oil"), E("Reason 3: *crude oil*", at=0.3)], chapter=ch(4, "Reason 3: Crude Oil"),
          pops=[P("crude", "droplet", "CRUDE OIL", "gold", big=True), P("bahar", "world_map", "ZYADA TAR IMPORT", "blue")]),
        S("2026 me West Asia me tension rahi. Tel ke raaste pe khatre ki khabron se crude kai baar *100 dollar* ke paar gaya.",
          "दो हज़ार छब्बीस में वेस्ट एशिया में टेंशन रही। तेल के रास्ते पे ख़तरे की ख़बरों से क्रूड कई बार सौ डॉलर के पार गया।",
          [E("Crude *$100+*", "red")], pops=[P("tension", "warning", "WEST ASIA TENSION", "red"), P("raaste", "newspaper", "TEL KA RAASTA", "gold"), P("100", "chart_up", "$100+", "red", big=True)]),
        S("Tel mehnga matlab petrol, transport, sab mehnga. Companies ka kharcha badhta hai, aur *mehngai* ka darr bhi.",
          "तेल महँगा मतलब पेट्रोल, ट्रांसपोर्ट, सब महँगा। कंपनीज़ का ख़र्चा बढ़ता है, और महँगाई का डर भी।",
          [E("Tel mehnga = *sab mehnga*")], pops=[P("petrol", "racing_car", "PETROL", "red"), P("companies", "classical_building", "KHARCHA ↑", "red"), P("mehngai", "fire", "MEHNGAI KA DARR", "red")]),
        S("Ghar ka budget jaisa socho: gas cylinder mehnga hua, to baaki kharche *kaatne* padte hain. Company ke saath bhi yahi.",
          "घर का बजट जैसा सोचो: गैस सिलेंडर महँगा हुआ, तो बाक़ी ख़र्चे काटने पड़ते हैं। कंपनी के साथ भी यही।",
          [E("Ghar ka *budget*")], pops=[P("budget", "receipt", "GHAR KA BUDGET", "gold", big=True), P("kaatne", "cross", "BAAKI KHARCHE KAATO", "red")]),
        # 5 other
        S("Aur kuch chhote kaaran bhi. Saal ke end me videshi funds *chhuttiyon* se pehle position kam karte hain.",
          "और कुछ छोटे कारण भी। साल के एंड में विदेशी फ़ंड्स छुट्टियों से पहले पोज़िशन कम करते हैं।",
          [C(5, "Aur Kaaran"), E("Year-end *selling*", at=0.3)], chapter=ch(5, "Aur Kaaran"),
          pops=[P("chhuttiyon", "calendar", "CHHUTTIYAN", "blue"), P("position", "chart_down", "POSITION KAM", "red")]),
        S("November ki tezi ke baad *profit booking* bhi hui. Jo chadha, usme se log munafa nikaalte hain.",
          "नवंबर की तेज़ी के बाद प्रॉफ़िट बुकिंग भी हुई। जो चढ़ा, उसमें से लोग मुनाफ़ा निकालते हैं।",
          [E("*Profit booking*")], pops=[P("tezi", "chart_up", "NOV TEZI", "green"), P("profit", "money_bag", "PROFIT BOOKING", "gold")]),
        S("Aur bahut saare naye *IPO* aaye. Naye shares me paisa lagta hai, to purane shares se kuch paisa nikalta hai.",
          "और बहुत सारे नए आई पी ओ आए। नए शेयर्स में पैसा लगता है, तो पुराने शेयर्स से कुछ पैसा निकलता है।",
          [E("Naye *IPO* = paisa bata")], pops=[P("ipo", "rocket", "NAYE IPO", "blue"), P("purane", "arrow_right", "PAISA BATA", "gold")]),
        # 6 who held
        S("Ab kahani ka doosra hissa. Itni bikwaali ke baad bhi market *toota* kyu nahi?",
          "अब कहानी का दूसरा हिस्सा। इतनी बिकवाली के बाद भी मार्केट टूटा क्यों नहीं?",
          [C(6, "Market Ko Kisne Sambhala"), E("Market *toota* kyu nahi?", at=0.3)], chapter=ch(6, "Market Ko Kisne Sambhala"),
          pops=[P("bikwaali", "chart_down", "ITNI BIKWAALI", "red"), P("toota", "shield", "PHIR BHI TIKA", "green")]),
        S("Jawab: *DII*. Matlab Indian institutions, jaise mutual funds aur insurance companies.",
          "जवाब: डी आई आई। मतलब इंडियन इंस्टिट्यूशन्स, जैसे म्यूचुअल फ़ंड्स और इंश्योरेंस कंपनीज़।",
          [E("*DII* = desi funds")], pops=[P("dii", "shield", "DII", "green", big=True), P("mutual", "bank", "MUTUAL FUNDS", "blue"), P("insurance", "shield", "INSURANCE", "gold")]),
        S("2026 me DII ne lagbhag *6.8 lakh crore* rupaye ke shares net kharide. FII ki bikwaali se double se bhi zyada.",
          "दो हज़ार छब्बीस में डी आई आई ने लगभग छह पॉइंट आठ लाख करोड़ रुपये के शेयर्स नेट ख़रीदे। एफ़ आई आई की बिकवाली से डबल से भी ज़्यादा।",
          [E("DII: *+₹6.8 lakh cr*")], pops=[P("dii", "money_bag", "+₹6.8 LAKH CR", "green", big=True), P("double", "balance_scale", "FII SELL KA 2x+", "gold")]),
        S("Aur jin 152 dino me FII beche, unme se *147 din* DII khareed rahe the.",
          "और जिन एक सौ बावन दिनों में एफ़ आई आई बेचे, उनमें से एक सौ सैंतालीस दिन डी आई आई ख़रीद रहे थे।",
          [E("*147 / 152* din DII ne khareeda")], pops=[P("152", "chart_down", "152 DIN FII SELL", "red"), P("147", "shield", "147 DIN DII BUY", "green", big=True)]),
        S("Ye paisa aaya kahan se? Aap jaise logon ki *SIP* se. November me hi SIP se lagbhag 31,965 crore rupaye aaye.",
          "ये पैसा आया कहाँ से? आप जैसे लोगों की एस आई पी से। नवंबर में ही एस आई पी से लगभग इकतीस हज़ार नौ सौ पैंसठ करोड़ रुपये आए।",
          [E("Har mahine *SIP*")], pops=[P("sip", "seedling", "AAPKI SIP", "green", big=True), P("november", "calendar", "NOV SIP ₹31,965 CR", "gold")]),
        S("Deewar jaisa socho: bahar se paani ka dhakka aaya, aur har mahine ki SIP ki *eenton* ne deewar khadi rakhi.",
          "दीवार जैसा सोचो: बाहर से पानी का धक्का आया, और हर महीने की एस आई पी की ईंटों ने दीवार खड़ी रखी।",
          [E("SIP ki *deewar*")], pops=[P("paani", "droplet", "FII KA DHAKKA", "red"), P("eenton", "brick", "SIP KI EENTEIN", "green", big=True)]),
        # 7 what it means
        S("To aapke liye iska matlab kya? Pehli baat: *girawat* market ka normal hissa hai.",
          "तो आपके लिए इसका मतलब क्या? पहली बात: गिरावट मार्केट का नॉर्मल हिस्सा है।",
          [C(7, "Aapke Liye Matlab"), E("Girawat = *normal*", at=0.3)], chapter=ch(7, "Aapke Liye Matlab"),
          pops=[P("matlab", "question", "AAPKE LIYE?", "gold"), P("girawat", "chart_down", "GIRAWAT NORMAL", "blue")]),
        S("Doosri: koi nahi jaanta kal kya hoga. Jo pakka bole \"ab upar\" ya \"ab neeche\", uski baat pe *sawaal* uthao.",
          "दूसरी: कोई नहीं जानता कल क्या होगा। जो पक्का बोले \"अब ऊपर\" या \"अब नीचे\", उसकी बात पे सवाल उठाओ।",
          [E("Pakka koi *nahi jaanta*")], pops=[P("kal", "crystal", "KAL? PATA NAHI", "gold"), P("pakka", "police_car_light", "PAKKA BOLE = RED FLAG", "red")]),
        S("Teesri: darr me liya faisla aksar *galat* hota hai. Plan pehle banao, girawat me nahi.",
          "तीसरी: डर में लिया फ़ैसला अक्सर ग़लत होता है। प्लान पहले बनाओ, गिरावट में नहीं।",
          [E("Darr me *faisla* nahi")], pops=[P("darr", "face_screaming_in_fear", "DARR", "red"), P("plan", "clipboard", "PLAN PEHLE", "green")]),
        S("Aur trading karte ho, to *stop loss* aur position size, ye girawat me hi kaam aate hain. Poori baat video four me.",
          "और ट्रेडिंग करते हो, तो स्टॉप लॉस और पोज़िशन साइज़, ये गिरावट में ही काम आते हैं। पूरी बात वीडियो फ़ोर में।",
          [E("Risk rules = *shield*")], pops=[P("stop", "stop_sign", "STOP LOSS", "red"), P("position", "shield", "POSITION SIZE", "green"), P("video", "video_camera", "VIDEO 4", "blue")]),
    ]
    sc += quiz(8, [
        ("Pehla sawaal. 2026 me sabse zyada bechne wala kaun tha? FII ya DII?", "पहला सवाल। दो हज़ार छब्बीस में सबसे ज़्यादा बेचने वाला कौन था? एफ़ आई आई या डी आई आई?",
         "Jawab: *FII*. Lagbhag 3.15 lakh crore ki net bikwaali.", "जवाब: एफ़ आई आई। लगभग तीन पॉइंट एक पाँच लाख करोड़ की नेट बिकवाली।",
         "2026 ka *seller*?", ["A · FII", "B · DII"], 0),
        ("Doosra. US bond yield badhe, to videshi paisa aksar kidhar jaata hai?", "दूसरा। यू एस बॉन्ड यील्ड बढ़े, तो विदेशी पैसा अक्सर किधर जाता है?",
         "Jawab: wapas *America*. Ghar pe safe byaaj mil raha ho, to risk kam lete hain.", "जवाब: वापस अमेरिका। घर पे सेफ़ ब्याज मिल रहा हो, तो रिस्क कम लेते हैं।",
         "Yield ↑, paisa *kidhar*?", ["A · India me aur", "B · Wapas America"], 1),
        ("Teesra. Market ko girne se kisne sambhala?", "तीसरा। मार्केट को गिरने से किसने संभाला?",
         "Jawab: *DII*, aur unke peeche aap jaise logon ki SIP.", "जवाब: डी आई आई, और उनके पीछे आप जैसे लोगों की एस आई पी।",
         "Market ko *kisne* sambhala?", ["A · DII + SIP", "B · FII"], 0)])
    sc += outro("Ek line yaad rakho. Market ki khabar samjho, par faisla *darr* me nahi, plan se.",
                "एक लाइन याद रखो। मार्केट की ख़बर समझो, पर फ़ैसला डर में नहीं, प्लान से।",
                T(("Ek line yaad rakho", "thin"), ("Khabar samjho,", "big"), ("Faisla *plan* se", "big")),
                "Kal ki video: SIP loss me hai, band karein ya chalu rakhein? Subscribe kar lo, miss mat karna.",
                "कल की वीडियो: एस आई पी लॉस में है, बंद करें या चालू रखें? सब्सक्राइब कर लो, मिस मत करना।",
                T(("Kal ki video", "thin"), ("*SIP loss* me?", "big"), ("Subscribe", "thin")))
    yt = {"title": "Share Market Kyu Gir Raha Hai? 2026 Ki Poori Kahani (FII, US Yield, Crude, SIP)",
          "description": desc("Share market 2026 me kyu gira: Nifty 2 January ke record se 8 October tak 15% se zyada neeche, FII ki 3.15 lakh crore "
                              "ki bikwaali, US bond yield 5% ke upar, crude oil aur West Asia tension. Aur market ko DII aur SIP ne kaise sambhala. "
                              "Sirf samajh, koi tip ya prediction nahi.\n\nSources: marketcalls.in 2026 year in review (data 22 Dec 2026), AMFI November 2026 SIP data.",
                              "CRASH", "#StockMarketCrash #NiftyFall #ShareMarketHindi"),
          "tags": ["share market kyu gir raha hai", "why stock market is falling", "nifty fall 2026", "stock market crash 2026", "fii selling",
                   "us bond yield", "crude oil impact market", "sip inflow", "dii buying", "share market news hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "Market|Kyu Gir|Raha Hai?", "small": "2026 ki poori kahani · Hindi", "tag": "NIFTY -15%"},
                     {"variant": 2, "big": "₹3.15 Lakh Cr|Kisne|Beche?", "small": "FII vs SIP · 2026", "tag": "FII SELLING"},
                     {"variant": 3, "big": "2026|Crash Ki|Kahani", "small": "US yield · crude · FII", "tag": "MARKET NEWS"}]}
    return {}, sc, yt, "Market Kyu Gir Raha Hai", "SIP Loss"


# ------------------------------------------------------------------ Video 8: SIP loss me hai, band karein ya chalu rakhein?
# Facts (checked 25 Dec 2026): upstox.com (updated 14 Dec 2026, AMFI Nov 2026): 50.87 lakh SIPs discontinued/matured, 49.62 lakh new,
# stoppage ratio 102.52% (Oct 116.65%), SIP inflow Rs 31,965 cr, avg instalment ~Rs 3,200. outlookmoney.com 11 Dec 2026: SIP accounts ~9.99 crore,
# new registrations down from 66.40 lakh in August. Nifty 2026 low 22,231.80 on 8 Oct (marketcalls.in). Nifty 23 Mar 2020 close 7,610.25,
# 31 Dec 2020 close 13,981.75 (NSE history). Rupee-cost example below is plain arithmetic with assumed NAVs (said as "maan lo").
def sip8():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("Aapki SIP ki app kholi, aur upar *laal* number. Paanch hazaar laga diye, aur dikh raha hai minus.",
          "आपकी एस आई पी की ऐप खोली, और ऊपर लाल नंबर। पाँच हज़ार लगा दिए, और दिख रहा है माइनस।",
          [E("SIP me *laal* number", "red")], min=5, chapter=ch(0, "Intro"),
          pops=[P("app", "mobile_phone", "SIP APP", "blue"), P("laal", "chart_down", "- RETURN", "red", big=True)]),
        S("Dil karta hai: *band* kar do. Aur aap akele nahi ho.",
          "दिल करता है: बंद कर दो। और आप अकेले नहीं हो।",
          [E("Band kar *doon?*")], pops=[P("band", "stop_sign", "BAND KARU?", "red"), P("akele", "person", "AKELE NAHI", "gold")]),
        S("Sirf November 2026 me lagbhag *50.87 lakh* SIP band hui ya poori hui. Aur nayi shuru hui usse kam, 49.62 lakh.",
          "सिर्फ़ नवंबर दो हज़ार छब्बीस में लगभग पचास पॉइंट आठ सात लाख एस आई पी बंद हुई या पूरी हुई। और नई शुरू हुई उससे कम, उनचास पॉइंट छह दो लाख।",
          [E("Nov: *50.87 lakh* SIP band", "red")], pops=[P("november", "calendar", "NOV 2026", "blue"), P("50", "stop_sign", "50.87 LAKH BAND", "red", big=True), P("nayi", "seedling", "49.62 LAKH NAYI", "green")]),
        S("Aaj seedha jawab: SIP loss me ho, to kya karein. Kab chalu rakhna samajhdari hai, aur kab *rokna* sahi ho sakta hai.",
          "आज सीधा जवाब: एस आई पी लॉस में हो, तो क्या करें। कब चालू रखना समझदारी है, और कब रोकना सही हो सकता है।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj ka *jawab*", "items": [
              {"w": "01", "t": "Log SIP kyu rok rahe", "d": "Nov 2026 data"}, {"w": "02", "t": "Loss asli ya kaagzi?", "d": "Bechoge tab loss"},
              {"w": "03", "t": "Girawat me SIP ka jaadu", "d": "Zyada units"}, {"w": "04 · 05", "t": "Kab rokna sahi + checklist", "d": "Aapka faisla"}]}], min=7),
        S("Koi fund ka naam nahi, koi tip nahi. Sirf samajh. Kaam ki lage to *subscribe* kar lo.",
          "कोई फ़ंड का नाम नहीं, कोई टिप नहीं। सिर्फ़ समझ। काम की लगे तो सब्सक्राइब कर लो।",
          [E("Sirf *samajh*")], pops=[P("fund", "cross", "NO FUND NAAM", "red", strike=True), P("tip", "cross", "NO TIPS", "red", strike=True), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1 data
        S("Pehle data. AMFI ke hisaab se November me SIP *stoppage ratio* 102.5 percent tha.",
          "पहले डेटा। ए एम एफ़ आई के हिसाब से नवंबर में एस आई पी स्टॉपेज रेशियो एक सौ दो पॉइंट पाँच परसेंट था।",
          [C(1, "Log SIP Kyu Rok Rahe"), E("Stoppage ratio *102.5%*", "red", at=0.3)], chapter=ch(1, "Log SIP Kyu Rok Rahe"),
          pops=[P("amfi", "classical_building", "AMFI DATA", "blue"), P("stoppage", "stop_sign", "102.5%", "red", big=True)]),
        S("Matlab har sau nayi SIP ke saamne lagbhag *102* band ya poori hui. October me ye aur zyada tha, 116 percent.",
          "मतलब हर सौ नई एस आई पी के सामने लगभग एक सौ दो बंद या पूरी हुई। अक्टूबर में ये और ज़्यादा था, एक सौ सोलह परसेंट।",
          [E("100 nayi, *102* band")], pops=[P("sau", "seedling", "100 NAYI", "green"), P("102", "stop_sign", "102 BAND", "red"), P("october", "calendar", "OCT: 116%", "red")]),
        S("Kyu? 2026 me Nifty 2 January ke record se 8 October tak *pandrah percent* se zyada gira. Purani SIP laal ho gayi.",
          "क्यों? दो हज़ार छब्बीस में निफ़्टी दो जनवरी के रिकॉर्ड से आठ अक्टूबर तक पंद्रह परसेंट से ज़्यादा गिरा। पुरानी एस आई पी लाल हो गई।",
          [E("Nifty *-15.6%*", "red")], pops=[P("nifty", "bar_chart", "NIFTY 2026", "blue"), P("pandrah", "chart_down", "-15.6%", "red", big=True), P("laal", "warning", "SIP LAAL", "red")]),
        S("Par dhyan do: band hone wali SIP me wo bhi hain jo apne time pe *poori* hui. Har band SIP darr wali nahi.",
          "पर ध्यान दो: बंद होने वाली एस आई पी में वो भी हैं जो अपने टाइम पे पूरी हुई। हर बंद एस आई पी डर वाली नहीं।",
          [E("Band = darr *ya* poori")], pops=[P("poori", "check", "POORI HUI", "green"), P("darr", "face_screaming_in_fear", "DARR SE BAND", "red")]),
        S("Aur phir bhi November me SIP se lagbhag *31,965 crore* aaye. Yani crore log abhi bhi har mahine laga rahe hain.",
          "और फिर भी नवंबर में एस आई पी से लगभग इकतीस हज़ार नौ सौ पैंसठ करोड़ आए। यानी करोड़ों लोग अभी भी हर महीने लगा रहे हैं।",
          [E("Phir bhi *₹31,965 cr*")], pops=[P("31", "money_bag", "₹31,965 CR / MONTH", "green", big=True), P("crore", "person", "~10 CR SIP ACCOUNTS", "blue")]),
        # 2 paper loss
        S("Ab sabse zaroori baat. Aapka loss abhi *kaagzi* hai.",
          "अब सबसे ज़रूरी बात। आपका लॉस अभी काग़ज़ी है।",
          [C(2, "Loss Asli Ya Kaagzi?"), E("Loss abhi *kaagzi*", at=0.3)], chapter=ch(2, "Loss Asli Ya Kaagzi?"),
          pops=[P("kaagzi", "receipt", "KAAGZI LOSS", "gold", big=True)]),
        S("Ghar ka example lo. Aapne flat liya, aur aas paas rate kam ho gaye. Jab tak *bechoge* nahi, loss pakka nahi hua.",
          "घर का एग्ज़ाम्पल लो। आपने फ़्लैट लिया, और आस पास रेट कम हो गए। जब तक बेचोगे नहीं, लॉस पक्का नहीं हुआ।",
          [E("Ghar ka *rate* gira")], pops=[P("flat", "classical_building", "AAPKA FLAT", "blue"), P("rate", "chart_down", "RATE ↓", "red"), P("bechoge", "locked", "BECHA? TABHI LOSS", "gold")]),
        S("Mutual fund me bhi units aapke paas hi hain. NAV gira hai, *units* nahi.",
          "म्यूचुअल फ़ंड में भी यूनिट्स आपके पास ही हैं। एन ए वी गिरा है, यूनिट्स नहीं।",
          [E("NAV gira, *units* nahi")], pops=[P("nav", "chart_down", "NAV ↓", "red"), P("units", "brick", "UNITS SAME", "green", big=True)]),
        S("Par darr me SIP band ki, aur units bech di, to wahi kaagzi loss *asli* ban jaata hai.",
          "पर डर में एस आई पी बंद की, और यूनिट्स बेच दी, तो वही काग़ज़ी लॉस असली बन जाता है।",
          [E("Becha = loss *pakka*", "red")], pops=[P("darr", "face_screaming_in_fear", "DARR", "red"), P("asli", "money_with_wings", "LOSS PAKKA", "red", big=True)]),
        # 3 rupee cost averaging
        S("Teesri baat, aur yahi SIP ka asli jaadu hai. Girawat me aapko *sasta* maal milta hai.",
          "तीसरी बात, और यही एस आई पी का असली जादू है। गिरावट में आपको सस्ता माल मिलता है।",
          [C(3, "Girawat Me SIP Ka Jaadu"), E("Girawat = *sasta* maal", at=0.3)], chapter=ch(3, "Girawat Me SIP Ka Jaadu"),
          pops=[P("jaadu", "sparkles", "SIP KA JAADU", "gold"), P("sasta", "shopping_cart", "SASTA MAAL", "green", big=True)]),
        S("Aam ka example. Har mahine sau rupaye ke aam lete ho. Jis mahine aam *saste*, us mahine thaili me zyada aam.",
          "आम का एग्ज़ाम्पल। हर महीने सौ रुपये के आम लेते हो। जिस महीने आम सस्ते, उस महीने थैली में ज़्यादा आम।",
          [E("₹100 ke *aam*")], pops=[P("aam", "mango", "₹100 KE AAM", "gold", big=True), P("saste", "shopping_cart", "SASTE = ZYADA AAM", "green")]),
        S("Ab SIP. Maan lo har mahine ek hazaar lagate ho. Pehle mahine NAV sau tha, to *das* units mile.",
          "अब एस आई पी। मान लो हर महीने एक हज़ार लगाते हो। पहले महीने एन ए वी सौ था, तो दस यूनिट्स मिले।",
          [E("Maan lo: NAV 100 → *10 units*")], pops=[P("hazaar", "money_bag", "₹1,000 / MONTH", "gold"), P("sau", "bar_chart", "NAV 100", "blue"), P("das", "brick", "10 UNITS", "green")]),
        S("Doosre mahine market gira, NAV assi. Ab usi hazaar me *saadhe baarah* units.",
          "दूसरे महीने मार्केट गिरा, एन ए वी अस्सी। अब उसी हज़ार में साढ़े बारह यूनिट्स।",
          [E("NAV 80 → *12.5 units*")], pops=[P("assi", "chart_down", "NAV 80", "red"), P("baarah", "brick", "12.5 UNITS", "green", big=True)]),
        S("Teesre mahine NAV wapas sau, aur phir das units. Teen hazaar lagaye, kul units hue *saadhe battees*.",
          "तीसरे महीने एन ए वी वापस सौ, और फिर दस यूनिट्स। तीन हज़ार लगाए, कुल यूनिट्स हुए साढ़े बत्तीस।",
          [E("Kul *32.5 units*")], pops=[P("sau", "chart_up", "NAV 100", "green"), P("teen", "money_bag", "₹3,000 LAGAYE", "gold"), P("battees", "brick", "32.5 UNITS", "green", big=True)]),
        S("Ab dekho. NAV sirf wahin wapas aaya jahan se shuru hua tha. Par aapke units ki value hai *3,250* rupaye.",
          "अब देखो। एन ए वी सिर्फ़ वहीं वापस आया जहाँ से शुरू हुआ था। पर आपके यूनिट्स की वैल्यू है तीन हज़ार दो सौ पचास रुपये।",
          [E("Value *₹3,250*")], pops=[P("wahin", "rewind", "NAV WAPAS 100", "blue"), P("3", "trophy", "₹3,250", "green", big=True)]),
        S("Market wahin ka wahin, aur aap *250 rupaye* upar. Kyunki girawat wale mahine me zyada units mile. Isko rupee cost averaging kehte hain.",
          "मार्केट वहीं का वहीं, और आप दो सौ पचास रुपये ऊपर। क्योंकि गिरावट वाले महीने में ज़्यादा यूनिट्स मिले। इसको रुपी कॉस्ट एवरेजिंग कहते हैं।",
          [E("*Rupee cost* averaging")], pops=[P("250", "money_bag", "+₹250", "green", big=True), P("rupee", "balance_scale", "RUPEE COST AVG", "gold")]),
        S("Aur jisne girawat wale mahine me SIP *band* kar di? Usne wahi saste units chhod diye.",
          "और जिसने गिरावट वाले महीने में एस आई पी बंद कर दी? उसने वही सस्ते यूनिट्स छोड़ दिए।",
          [E("Band ki = sasta maal *chhoda*", "red")], pops=[P("band", "stop_sign", "SIP BAND", "red"), P("chhod", "cross", "SASTE UNITS MISS", "red")]),
        S("Ek purana example. 23 March 2020, COVID ke darr me Nifty *7,610* pe band hua.",
          "एक पुराना एग्ज़ाम्पल। तेईस मार्च दो हज़ार बीस, कोविड के डर में निफ़्टी सात हज़ार छह सौ दस पे बंद हुआ।",
          [E("23 Mar 2020: *7,610*", "red")], pops=[P("march", "calendar", "23 MAR 2020", "blue"), P("7", "chart_down", "NIFTY 7,610", "red", big=True)]),
        S("Aur usi saal 31 December ko Nifty *13,982* pe tha. Jo us darr me rukke, unhe sabse saste units mile. Par yaad rakho, purana record aage ki guarantee nahi.",
          "और उसी साल इकतीस दिसंबर को निफ़्टी तेरह हज़ार नौ सौ बयासी पे था। जो उस डर में रुके, उन्हें सबसे सस्ते यूनिट्स मिले। पर याद रखो, पुराना रिकॉर्ड आगे की गारंटी नहीं।",
          [E("31 Dec 2020: *13,982*")], pops=[P("december", "calendar", "31 DEC 2020", "blue"), P("13", "chart_up", "NIFTY 13,982", "green", big=True), P("guarantee", "warning", "NO GUARANTEE", "red")]),
        # 4 when stopping is fine
        S("Ab imaandari wali baat. Har baar SIP chalu rakhna *zaroori* nahi. Kuch situation me rokna sahi ho sakta hai.",
          "अब ईमानदारी वाली बात। हर बार एस आई पी चालू रखना ज़रूरी नहीं। कुछ सिचुएशन में रोकना सही हो सकता है।",
          [C(4, "Kab Rokna Sahi Ho Sakta Hai"), E("Kab rokna *sahi*", at=0.3)], chapter=ch(4, "Kab Rokna Sahi Ho Sakta Hai"),
          pops=[P("imaandari", "balance_scale", "IMAANDARI SE", "gold"), P("rokna", "stop_sign", "KAB ROKNA SAHI?", "blue")]),
        S("Ek: ghar me paise ki *zaroorat* aa gayi. Naukri gayi, ya EMI bhaari ho gayi. Ghar pehle, SIP baad me.",
          "एक: घर में पैसे की ज़रूरत आ गई। नौकरी गई, या ई एम आई भारी हो गई। घर पहले, एस आई पी बाद में।",
          [E("1. Ghar ki *zaroorat*")], pops=[P("zaroorat", "receipt", "PAISE KI ZAROORAT", "red"), P("emi", "money_with_wings", "EMI BHAARI", "red"), P("ghar", "shield", "GHAR PEHLE", "green")]),
        S("Aise time ke liye kai fund houses SIP *pause* ka option dete hain. Band karne se pehle app me ye dekh lo.",
          "ऐसे टाइम के लिए कई फ़ंड हाउसेज़ एस आई पी पॉज़ का ऑप्शन देते हैं। बंद करने से पहले ऐप में ये देख लो।",
          [E("Band nahi, *pause*")], pops=[P("pause", "hourglass_not_done", "PAUSE OPTION", "gold", big=True), P("app", "mobile_phone", "APP ME DEKHO", "blue")]),
        S("Do: aapka goal *paas* aa gaya. Ek do saal me paisa chahiye, to dheere dheere safe jagah shift karna samajhdari hai.",
          "दो: आपका गोल पास आ गया। एक दो साल में पैसा चाहिए, तो धीरे धीरे सेफ़ जगह शिफ़्ट करना समझदारी है।",
          [E("2. Goal *paas*")], pops=[P("goal", "bullseye", "GOAL PAAS", "gold", big=True), P("safe", "shield", "SAFE JAGAH", "green")]),
        S("Teen: fund khud *kamzor* hai. Sirf market ki wajah se nahi, balki saalon tak apne jaise funds se peeche.",
          "तीन: फ़ंड ख़ुद कमज़ोर है। सिर्फ़ मार्केट की वजह से नहीं, बल्कि सालों तक अपने जैसे फ़ंड्स से पीछे।",
          [E("3. Fund *kamzor*")], pops=[P("kamzor", "turtle", "FUND KAMZOR", "red"), P("saalon", "calendar", "SAALON TAK PEECHE", "red")]),
        S("Tab SIP band nahi, fund *badalna* sochte hain. Aur ye check ek ya do saal pe karo, har hafte nahi.",
          "तब एस आई पी बंद नहीं, फ़ंड बदलना सोचते हैं। और ये चेक एक या दो साल पे करो, हर हफ़्ते नहीं।",
          [E("Band nahi, *badlo*")], pops=[P("badalna", "arrow_right", "FUND BADLO", "blue"), P("saal", "calendar", "1-2 SAAL PE CHECK", "gold")]),
        S("Aur sirf ek wajah galat hai: \"market gir raha hai, *darr* lag raha hai\". Yahi wo time hai jab SIP sabse zyada kaam karti hai.",
          "और सिर्फ़ एक वजह ग़लत है: \"मार्केट गिर रहा है, डर लग रहा है\"। यही वो टाइम है जब एस आई पी सबसे ज़्यादा काम करती है।",
          [E("Sirf *darr* = galat wajah", "red")], pops=[P("darr", "face_screaming_in_fear", "SIRF DARR", "red", strike=True), P("zyada", "sparkles", "SIP KA TIME", "green")]),
        # 5 checklist
        S("To band karne se pehle, ye *paanch* sawaal khud se poochho.",
          "तो बंद करने से पहले, ये पाँच सवाल ख़ुद से पूछो।",
          [C(5, "5 Sawaal Checklist"), E("*5 sawaal*", at=0.3)], chapter=ch(5, "5 Sawaal Checklist"),
          pops=[P("paanch", "clipboard", "5 SAWAAL", "gold", big=True)]),
        S("Ek: ye paisa mujhe kab chahiye? Paanch saal se zyada door hai, to aaj ka laal number *utna* maayne nahi rakhta.",
          "एक: ये पैसा मुझे कब चाहिए? पाँच साल से ज़्यादा दूर है, तो आज का लाल नंबर उतना मायने नहीं रखता।",
          [E("1. Paisa *kab* chahiye?")], pops=[P("kab", "alarm_clock", "KAB CHAHIYE?", "gold"), P("paanch", "calendar", "5+ SAAL", "green")]),
        S("Do: kya mera emergency fund hai? Teen se chhe mahine ka kharcha *alag* rakha hai?",
          "दो: क्या मेरा इमरजेंसी फ़ंड है? तीन से छह महीने का ख़र्चा अलग रखा है?",
          [E("2. *Emergency* fund?")], pops=[P("emergency", "police_car_light", "EMERGENCY FUND", "red"), P("alag", "shield", "3-6 MAHINE KHARCHA", "green")]),
        S("Teen: kya SIP ki rakam meri jeb pe *bhaari* hai? To band ki jagah amount kam karo.",
          "तीन: क्या एस आई पी की रक़म मेरी जेब पे भारी है? तो बंद की जगह अमाउंट कम करो।",
          [E("3. Rakam *bhaari*?")], pops=[P("bhaari", "brick", "BHAARI?", "red"), P("kam", "chart_down", "AMOUNT KAM KARO", "gold")]),
        S("Chaar: fund kamzor hai, ya poora market gira hai? Poora market gira, to fund ki *galti* nahi.",
          "चार: फ़ंड कमज़ोर है, या पूरा मार्केट गिरा है? पूरा मार्केट गिरा, तो फ़ंड की ग़लती नहीं।",
          [E("4. Fund ya *market*?")], pops=[P("kamzor", "magnifier", "FUND YA MARKET?", "blue"), P("galti", "check", "FUND KI GALTI NAHI", "green")]),
        S("Paanch: main ye faisla *darr* me le raha hoon, ya plan se? Agar darr hai, to ek hafta ruk ke socho.",
          "पाँच: मैं ये फ़ैसला डर में ले रहा हूँ, या प्लान से? अगर डर है, तो एक हफ़्ता रुक के सोचो।",
          [E("5. Darr ya *plan*?")], pops=[P("darr", "face_screaming_in_fear", "DARR?", "red"), P("plan", "clipboard", "PLAN?", "green"), P("hafta", "hourglass_not_done", "1 HAFTA RUKO", "gold")]),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. November 2026 me SIP stoppage ratio kitna tha?", "पहला सवाल। नवंबर दो हज़ार छब्बीस में एस आई पी स्टॉपेज रेशियो कितना था?",
         "Jawab: lagbhag *102.5 percent*. Nayi SIP se zyada band ya poori hui.", "जवाब: लगभग एक सौ दो पॉइंट पाँच परसेंट। नई एस आई पी से ज़्यादा बंद या पूरी हुई।",
         "Nov *stoppage* ratio?", ["A · 52%", "B · 102.5%"], 1),
        ("Doosra. Market gire, to usi SIP amount me units kya hote hain?", "दूसरा। मार्केट गिरे, तो उसी एस आई पी अमाउंट में यूनिट्स क्या होते हैं?",
         "Jawab: *zyada* units. Yahi rupee cost averaging hai.", "जवाब: ज़्यादा यूनिट्स। यही रुपी कॉस्ट एवरेजिंग है।",
         "Girawat me *units*?", ["A · Zyada", "B · Kam"], 0),
        ("Teesra. Ghar me paise ki tangi hai, to band karne se pehle kya dekhein?", "तीसरा। घर में पैसे की तंगी है, तो बंद करने से पहले क्या देखें?",
         "Jawab: *pause* ya amount kam karne ka option.", "जवाब: पॉज़ या अमाउंट कम करने का ऑप्शन।",
         "Tangi me *pehle*?", ["A · Units bech do", "B · Pause / amount kam"], 1)])
    sc += outro("Ek line yaad rakho. Laal number kaagzi hai, jab tak darr me *bechte* nahi.",
                "एक लाइन याद रखो। लाल नंबर काग़ज़ी है, जब तक डर में बेचते नहीं।",
                T(("Ek line yaad rakho", "thin"), ("Laal number kaagzi,", "big"), ("Darr me *mat becho*", "big")),
                "Kal ki video: sona 1.81 lakh se 1.18 lakh kaise aaya? Subscribe kar lo, miss mat karna.",
                "कल की वीडियो: सोना एक पॉइंट आठ एक लाख से एक पॉइंट एक आठ लाख कैसे आया? सब्सक्राइब कर लो, मिस मत करना।",
                T(("Kal ki video", "thin"), ("*Sona* kaise gira?", "big"), ("Subscribe", "thin")))
    yt = {"title": "SIP Loss Me Hai? Band Karein Ya Chalu Rakhein | 5 Sawaal Checklist (Hindi)",
          "description": desc("SIP loss me hai to kya karein? November 2026 me 50.87 lakh SIP band ya poori hui, stoppage ratio 102.5%. "
                              "Is video me: kaagzi loss vs asli loss, girawat me rupee cost averaging ka simple example, kab SIP rokna sahi ho sakta hai, "
                              "aur band karne se pehle 5 sawaal. Koi fund ka naam ya tip nahi.\n\nSources: AMFI November 2026 data (Upstox, Outlook Money), NSE Nifty history.",
                              "SIP", "#SIP #MutualFunds #SIPLoss"),
          "tags": ["sip loss me hai kya kare", "sip band kare ya nahi", "sip stop karna chahiye", "sip loss", "mutual fund loss", "sip stoppage ratio",
                   "rupee cost averaging hindi", "sip pause", "mutual fund hindi", "sip kya hai", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "SIP Loss Me?|Band Karu|Ya Nahi?", "small": "5 sawaal checklist · Hindi", "tag": "SIP LOSS"},
                     {"variant": 2, "big": "50 Lakh SIP|Band!|Aap Bhi?", "small": "Nov 2026 AMFI data", "tag": "SIP STOP"},
                     {"variant": 3, "big": "Laal SIP|Ka Asli|Sach", "small": "Kaagzi loss vs asli loss", "tag": "MUTUAL FUND"}]}
    return {}, sc, yt, "SIP Loss Me Hai", "Sona"

# ------------------------------------------------------------------ Video 9: sona 1.81 lakh se 1.18 lakh kaise aaya
# Facts (checked 26 Dec 2026): businesstoday.in 11 Dec 2026: domestic ~Rs 1.81 lakh/10g at the January peak -> ~Rs 1.18 lakh (~35% range);
# Moody's: -25% from Jan peak incl. -12% in November; international record $5,608/oz -> ~$3,425 in November; Fed hiked 25 bp in December;
# gold ETF net inflow Nov Rs 9,077 cr (+161% vs Oct Rs 3,474 cr); SGB 2.5% interest. utkarsh.com + observervoice.com 20 Nov 2026: first Fed hike
# since 2023, US 10Y ~5.10%, dollar index at 18-month high, US-Iran conflict pushed crude above $120, central banks bought 321 t in Q3.
def gold9():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("January 2026. Das gram sona lagbhag *1.81 lakh* rupaye. Sab bol rahe the, sona to bas upar hi jaata hai.",
          "जनवरी दो हज़ार छब्बीस। दस ग्राम सोना लगभग एक पॉइंट आठ एक लाख रुपये। सब बोल रहे थे, सोना तो बस ऊपर ही जाता है।",
          [E("Jan 2026: *₹1.81 lakh*")], min=5, chapter=ch(0, "Intro"),
          pops=[P("january", "calendar", "JAN 2026", "blue"), P("1", "trophy", "₹1.81 LAKH / 10g", "gold", big=True)]),
        S("December aate aate wahi sona lagbhag *1.18 lakh*. Peak se kareeb 35 percent neeche.",
          "दिसंबर आते आते वही सोना लगभग एक पॉइंट एक आठ लाख। पीक से क़रीब पैंतीस परसेंट नीचे।",
          [E("Dec: *₹1.18 lakh*", "red")], pops=[P("december", "calendar", "DEC 2026", "blue"), P("1", "chart_down", "₹1.18 LAKH", "red", big=True), P("35", "chart_down", "~ -35%", "red")]),
        S("Jo sona \"safe\" maana jaata hai, wo ek saal me itna kaise *gira*? Aaj poori kahani.",
          "जो सोना \"सेफ़\" माना जाता है, वो एक साल में इतना कैसे गिरा? आज पूरी कहानी।",
          [{"at": 0, "type": "roadmap", "heading": "Sone ki *kahani*", "items": [
              {"w": "01", "t": "2026 ki timeline", "d": "Record se girawat"}, {"w": "02", "t": "Byaaj ka khel", "d": "Fed + US yield"},
              {"w": "03", "t": "Dollar aur profit booking", "d": "Aur kaaran"}, {"w": "04 · 05", "t": "Kaun khareed raha + seekh", "d": "Aapke liye"}]}], min=7),
        S("Koi tip nahi, koi prediction nahi ki sona ab kidhar jayega. Sirf samajh. Kaam ki lage to *subscribe* kar lo.",
          "कोई टिप नहीं, कोई प्रेडिक्शन नहीं कि सोना अब किधर जाएगा। सिर्फ़ समझ। काम की लगे तो सब्सक्राइब कर लो।",
          [E("Sirf *samajh*")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("prediction", "crystal", "NO PREDICTION", "red", strike=True), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1 timeline
        S("Pehle duniya ka bhaav. International market me sona ek ounce ke *5,608 dollar* ke record tak gaya.",
          "पहले दुनिया का भाव। इंटरनेशनल मार्केट में सोना एक औंस के पाँच हज़ार छह सौ आठ डॉलर के रिकॉर्ड तक गया।",
          [C(1, "2026 Ki Timeline"), E("Record *$5,608*/oz", at=0.3)], chapter=ch(1, "2026 Ki Timeline"),
          pops=[P("international", "world_map", "DUNIYA KA BHAAV", "blue"), P("5", "trophy", "$5,608 / OZ", "gold", big=True)]),
        S("Aur November tak wahi sona lagbhag *3,425 dollar* pe aa gaya.",
          "और नवंबर तक वही सोना लगभग तीन हज़ार चार सौ पच्चीस डॉलर पे आ गया।",
          [E("Nov: *$3,425*", "red")], pops=[P("november", "calendar", "NOVEMBER", "blue"), P("3", "chart_down", "$3,425", "red", big=True)]),
        S("India me Moody's ke hisaab se sirf November me hi sona lagbhag *12 percent* gira.",
          "इंडिया में मूडीज़ के हिसाब से सिर्फ़ नवंबर में ही सोना लगभग बारह परसेंट गिरा।",
          [E("Sirf Nov: *-12%*", "red")], pops=[P("moody", "classical_building", "MOODY'S", "blue"), P("12", "chart_down", "NOV -12%", "red", big=True)]),
        S("Socho, kisi ne shaadi ke liye January me sona liya. Kaagaz pe uski value ek tihaai *kam* ho gayi.",
          "सोचो, किसी ने शादी के लिए जनवरी में सोना लिया। काग़ज़ पे उसकी वैल्यू एक तिहाई कम हो गई।",
          [E("Kaagaz pe *-1/3*")], pops=[P("shaadi", "sparkles", "SHAADI KA SONA", "gold"), P("kam", "chart_down", "VALUE ~1/3 KAM", "red")]),
        S("Par India me girawat dollar wale bhaav se thodi *kam* dikhi. Kyunki rupee ka bhaav, import duty aur local premium bhi daam me judte hain.",
          "पर इंडिया में गिरावट डॉलर वाले भाव से थोड़ी कम दिखी। क्योंकि रुपये का भाव, इम्पोर्ट ड्यूटी और लोकल प्रीमियम भी दाम में जुड़ते हैं।",
          [E("India ka daam = *dollar* + rupee + duty")], pops=[P("rupee", "money_bag", "RUPEE", "blue"), P("import", "receipt", "IMPORT DUTY", "gold"), P("local", "convenience_store", "LOCAL PREMIUM", "gold")]),
        # 2 interest
        S("Ab sabse bada kaaran: *byaaj*. Sone pe koi byaaj nahi milta.",
          "अब सबसे बड़ा कारण: ब्याज। सोने पे कोई ब्याज नहीं मिलता।",
          [C(2, "Byaaj Ka Khel"), E("Sone pe *byaaj* zero", at=0.3)], chapter=ch(2, "Byaaj Ka Khel"),
          pops=[P("byaaj", "money_bag", "BYAAJ", "gold", big=True), P("nahi", "cross", "SONA = 0% BYAAJ", "red")]),
        S("Jab bank ya bond *zyada* byaaj dene lagte hain, to bade investors sochte hain: sona kyu rakhein, jab bond se kamaai ho rahi hai?",
          "जब बैंक या बॉन्ड ज़्यादा ब्याज देने लगते हैं, तो बड़े इन्वेस्टर्स सोचते हैं: सोना क्यों रखें, जब बॉन्ड से कमाई हो रही है?",
          [E("Bond ka byaaj *↑* = sona *↓*")], pops=[P("zyada", "chart_up", "BOND BYAAJ ↑", "green"), P("sona", "chart_down", "SONA KYU?", "red")]),
        S("2026 me America ke Fed ne 2023 ke baad *pehli baar* byaaj badhaya. Aur December me phir 25 basis point.",
          "दो हज़ार छब्बीस में अमेरिका के फ़ेड ने दो हज़ार तेईस के बाद पहली बार ब्याज बढ़ाया। और दिसंबर में फिर पच्चीस बेसिस पॉइंट।",
          [E("Fed: *rate hike*")], pops=[P("fed", "bank", "US FED", "blue", big=True), P("pehli", "warning", "2023 KE BAAD PEHLI HIKE", "red"), P("december", "chart_up", "DEC +0.25%", "red")]),
        S("Aur America ka 10 saal ka bond yield lagbhag *5.1 percent* tak gaya. Ghar baithe safe kamaai.",
          "और अमेरिका का दस साल का बॉन्ड यील्ड लगभग पाँच पॉइंट एक परसेंट तक गया। घर बैठे सेफ़ कमाई।",
          [E("US 10Y *~5.1%*")], pops=[P("10", "calendar", "10 SAAL BOND", "blue"), P("5", "chart_up", "~5.1%", "red", big=True)]),
        S("Byaaj kyu badha? US Iran tension me ek waqt crude *120 dollar* ke paar gaya. Tel mehnga, mehngai ka darr, to byaaj upar.",
          "ब्याज क्यों बढ़ा? यू एस ईरान टेंशन में एक वक़्त क्रूड एक सौ बीस डॉलर के पार गया। तेल महँगा, महँगाई का डर, तो ब्याज ऊपर।",
          [E("Crude *$120+* → mehngai → byaaj")], pops=[P("tension", "warning", "US-IRAN TENSION", "red"), P("120", "droplet", "CRUDE $120+", "red", big=True), P("mehngai", "fire", "MEHNGAI KA DARR", "red")]),
        S("Kai log sochte hain, tension badhe to sona *badhta* hai. Is baar tension ne byaaj badhaya, aur byaaj ne sona giraya.",
          "कई लोग सोचते हैं, टेंशन बढ़े तो सोना बढ़ता है। इस बार टेंशन ने ब्याज बढ़ाया, और ब्याज ने सोना गिराया।",
          [E("Is baar *ulta*")], pops=[P("badhta", "thinking_face", "TENSION = SONA ↑ ?", "gold"), P("giraya", "chart_down", "IS BAAR ULTA", "red")]),
        # 3 dollar + profit booking
        S("Teesra kaaran: *dollar*. Dollar index 18 mahine ke sabse upar wale level pe gaya.",
          "तीसरा कारण: डॉलर। डॉलर इंडेक्स अठारह महीने के सबसे ऊपर वाले लेवल पे गया।",
          [C(3, "Dollar + Profit Booking"), E("Dollar *18 mahine* ka high", at=0.3)], chapter=ch(3, "Dollar + Profit Booking"),
          pops=[P("dollar", "money_bag", "DOLLAR ↑", "green", big=True), P("18", "calendar", "18 MAHINE KA HIGH", "blue")]),
        S("Sona duniya bhar me dollar me bikta hai. Dollar mazboot, to baaki deshon ke liye sona *mehnga*, aur demand kam.",
          "सोना दुनिया भर में डॉलर में बिकता है। डॉलर मज़बूत, तो बाक़ी देशों के लिए सोना महँगा, और डिमांड कम।",
          [E("Dollar *↑* = demand *↓*")], pops=[P("duniya", "world_map", "DOLLAR ME BIKTA", "blue"), P("mehnga", "chart_up", "BAAKI DESH: MEHNGA", "red"), P("demand", "chart_down", "DEMAND ↓", "red")]),
        S("Chautha: *profit booking*. Sona pehle bahut tezi se chadha tha. Jinhe munafa tha, unhone becha.",
          "चौथा: प्रॉफ़िट बुकिंग। सोना पहले बहुत तेज़ी से चढ़ा था। जिन्हें मुनाफ़ा था, उन्होंने बेचा।",
          [E("*Profit booking*")], pops=[P("profit", "money_bag", "PROFIT BOOKING", "gold", big=True), P("tezi", "rocket", "PEHLE TEZ CHADHA", "green")]),
        S("Seedhi baat: jo cheez bahut tez *chadhti* hai, wo gir bhi tez sakti hai. Sona bhi isse bahar nahi.",
          "सीधी बात: जो चीज़ बहुत तेज़ चढ़ती है, वो गिर भी तेज़ सकती है। सोना भी इससे बाहर नहीं।",
          [E("Tez chadha, *tez gira*")], pops=[P("chadhti", "rocket", "TEZ CHADHA", "green"), P("gir", "collision", "TEZ GIRA", "red")]),
        # 4 who is buying
        S("Ab doosra pehlu. Girawat me *kaun* khareed raha hai?",
          "अब दूसरा पहलू। गिरावट में कौन ख़रीद रहा है?",
          [C(4, "Kaun Khareed Raha Hai"), E("*Kaun* khareed raha?", at=0.3)], chapter=ch(4, "Kaun Khareed Raha Hai"),
          pops=[P("kaun", "magnifier", "KAUN KHAREED RAHA?", "gold")]),
        S("Duniya ke central banks ne teesri timahi me lagbhag *321 tonne* sona khareeda.",
          "दुनिया के सेंट्रल बैंक्स ने तीसरी तिमाही में लगभग तीन सौ इक्कीस टन सोना ख़रीदा।",
          [E("Central banks: *321 tonne*")], pops=[P("central", "bank", "CENTRAL BANKS", "blue"), P("321", "brick", "321 TONNE (Q3)", "gold", big=True)]),
        S("Aur India me November me gold ETF me *9,077 crore* aaye. October ke 3,474 crore se lagbhag dhai guna.",
          "और इंडिया में नवंबर में गोल्ड ई टी एफ़ में नौ हज़ार सतहत्तर करोड़ आए। अक्टूबर के तीन हज़ार चार सौ चौहत्तर करोड़ से लगभग ढाई गुना।",
          [E("Gold ETF: *₹9,077 cr*")], pops=[P("etf", "bar_chart", "GOLD ETF", "blue"), P("9", "money_bag", "₹9,077 CR (NOV)", "green", big=True), P("dhai", "chart_up", "~2.6x OCT", "green")]),
        S("Matlab jahan kuch log darr me bech rahe the, wahin kuch log girawat me *khareed* rahe the. Kaun sahi, ye waqt batayega.",
          "मतलब जहाँ कुछ लोग डर में बेच रहे थे, वहीं कुछ लोग गिरावट में ख़रीद रहे थे। कौन सही, ये वक़्त बताएगा।",
          [E("Koi becha, koi *khareeda*")], pops=[P("bech", "chart_down", "DARR ME BECHA", "red"), P("khareed", "shopping_cart", "GIRAWAT ME KHAREEDA", "green"), P("waqt", "hourglass_not_done", "WAQT BATAYEGA", "gold")]),
        # 5 lessons
        S("To aapke liye seekh kya? Ek: sona bhi *risk* wala asset hai. Safe ka matlab ye nahi ki girega nahi.",
          "तो आपके लिए सीख क्या? एक: सोना भी रिस्क वाला एसेट है। सेफ़ का मतलब ये नहीं कि गिरेगा नहीं।",
          [C(5, "Aapke Liye Seekh"), E("Sona bhi *risk*", at=0.3)], chapter=ch(5, "Aapke Liye Seekh"),
          pops=[P("seekh", "light_bulb", "SEEKH", "gold"), P("risk", "warning", "SONA BHI RISK", "red", big=True)]),
        S("Do: saara paisa *ek* jagah mat rakho. Kuch FD, kuch equity, kuch sona. Jab ek girta hai, doosra sambhal sakta hai.",
          "दो: सारा पैसा एक जगह मत रखो। कुछ एफ़ डी, कुछ इक्विटी, कुछ सोना। जब एक गिरता है, दूसरा संभाल सकता है।",
          [E("Sab *ek jagah* nahi")], pops=[P("ek", "cross", "SAB EK JAGAH ✗", "red"), P("fd", "bank", "FD", "blue"), P("equity", "chart_up", "EQUITY", "green"), P("sona", "trophy", "SONA", "gold")]),
        S("Teen: khareedna ho to ek saath nahi, *thoda thoda*. SIP jaisa. Isse sahi time pakadne ka tension kam hota hai.",
          "तीन: ख़रीदना हो तो एक साथ नहीं, थोड़ा थोड़ा। एस आई पी जैसा। इससे सही टाइम पकड़ने का टेंशन कम होता है।",
          [E("*Thoda thoda* khareedo")], pops=[P("ek", "cross", "EK SAATH ✗", "red"), P("thoda", "footprints", "THODA THODA", "green", big=True)]),
        S("Chaar: zevar aur investment *alag* hain. Zevar me making charge lagta hai, jo bechte waqt wapas nahi milta.",
          "चार: ज़ेवर और इन्वेस्टमेंट अलग हैं। ज़ेवर में मेकिंग चार्ज लगता है, जो बेचते वक़्त वापस नहीं मिलता।",
          [E("Zevar ≠ *investment*")], pops=[P("zevar", "sparkles", "ZEVAR", "gold"), P("making", "receipt", "MAKING CHARGE", "red")]),
        S("Sona khareedne ke tareeke, jaise ETF, gold fund aur digital gold, inki poori video jald aa rahi hai. Bell daba do.",
          "सोना ख़रीदने के तरीक़े, जैसे ई टी एफ़, गोल्ड फ़ंड और डिजिटल गोल्ड, इनकी पूरी वीडियो जल्द आ रही है। बेल दबा दो।",
          [E("Agli video: *kaise khareedein*")], pops=[P("etf", "bar_chart", "ETF", "blue"), P("digital", "mobile_phone", "DIGITAL GOLD", "gold"), P("bell", "bell", "BELL DABAO", "gold")]),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. Sone pe har saal kitna byaaj milta hai?", "पहला सवाल। सोने पे हर साल कितना ब्याज मिलता है?",
         "Jawab: *zero*. Isliye bond ka byaaj badhe, to sona kam pasand aata hai.", "जवाब: ज़ीरो। इसलिए बॉन्ड का ब्याज बढ़े, तो सोना कम पसंद आता है।",
         "Sone pe *byaaj*?", ["A · 0%", "B · 7%"], 0),
        ("Doosra. Dollar mazboot ho, to duniya me sone ki demand pe kya asar?", "दूसरा। डॉलर मज़बूत हो, तो दुनिया में सोने की डिमांड पे क्या असर?",
         "Jawab: demand aksar *kam*, kyunki baaki deshon ke liye sona mehnga.", "जवाब: डिमांड अक्सर कम, क्योंकि बाक़ी देशों के लिए सोना महँगा।",
         "Dollar ↑, *demand*?", ["A · Badhti", "B · Ghatti"], 1),
        ("Teesra. Kya sona kabhi nahi girta?", "तीसरा। क्या सोना कभी नहीं गिरता?",
         "Jawab: *galat*. 2026 me hi peak se lagbhag 35 percent ka farak aaya.", "जवाब: ग़लत। दो हज़ार छब्बीस में ही पीक से लगभग पैंतीस परसेंट का फ़र्क़ आया।",
         "Sona *kabhi* nahi girta?", ["A · Sahi", "B · Galat"], 1)])
    sc += outro("Ek line yaad rakho. Safe ka matlab ye nahi ki girega nahi. *Baant* ke rakho.",
                "एक लाइन याद रखो। सेफ़ का मतलब ये नहीं कि गिरेगा नहीं। बाँट के रखो।",
                T(("Ek line yaad rakho", "thin"), ("Safe ≠ girega nahi", "big"), ("*Baant* ke rakho", "big")),
                "Kal ki video: ek chhoti si company Zerodha, India ka sabse bada broker kaise bani? Subscribe kar lo.",
                "कल की वीडियो: एक छोटी सी कंपनी ज़ेरोधा, इंडिया का सबसे बड़ा ब्रोकर कैसे बनी? सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("*Zerodha* ki kahani", "big"), ("Subscribe", "thin")))
    yt = {"title": "Sona ₹1.81 Lakh Se ₹1.18 Lakh Kaise Aaya? Gold Crash 2026 Ki Poori Kahani",
          "description": desc("Gold price 2026 me kyu gira: January me 10 gram ₹1.81 lakh, December me lagbhag ₹1.18 lakh. International $5,608 record se "
                              "November me $3,425. Fed rate hike, US bond yield 5.1%, dollar mazboot, profit booking. Aur kaun khareed raha hai: central "
                              "banks 321 tonne, gold ETF ₹9,077 crore (Nov). Sirf samajh, koi tip ya prediction nahi.\n\nSources: Business Today (11 Dec 2026), "
                              "Moody's via Business Today, Observer Voice / Utkarsh (20 Nov 2026).", "GOLD", "#GoldPrice #GoldCrash #SonaKaBhaav"),
          "tags": ["gold price fall 2026", "sona kyu gir raha hai", "gold rate down", "gold crash 2026", "sone ka bhav", "gold price hindi",
                   "gold etf", "fed rate hike gold", "dollar index gold", "gold investment hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "₹1.81L →|₹1.18L|Kaise?", "small": "Gold 2026 ki kahani · Hindi", "tag": "GOLD CRASH"},
                     {"variant": 2, "big": "Sona|Safe|Nahi?", "small": "2026 me -35% kyu", "tag": "GOLD 2026"},
                     {"variant": 3, "big": "Sona Kyu|Gira?", "small": "Fed · dollar · byaaj", "tag": "SONA KA BHAAV"}]}
    return {}, sc, yt, "Sona Kaise Gira", "Zerodha"

# ------------------------------------------------------------------ Video 10: Zerodha ki kahani
# Facts (checked 27 Dec 2026): en.wikipedia.org/wiki/Zerodha: founded Aug 2010 Bengaluru by Nithin + Nikhil Kamath, 6 employees, Rs 2 cr seed from
# savings + a friend, name = zero + rodha (barrier), delivery commission-free, flat up to Rs 20, largest by active clients 2019 (overtook ICICI
# Securities), ~1.3M customers early 2020 -> ~10M end 2022, Kamath family 100%, 2020 ESOP buyback ~$1 bn valuation, Rainmatter 2014, SEBI F&O
# changes 2024 (Kamath: revenue could fall 30-50%), Kite outages on busy days. pagetwentyone.com (9 Nov 2026): FY24 revenue Rs 9,973 cr / profit
# Rs 5,495 cr; FY26 revenue Rs 7,464 cr / profit Rs 4,283 cr; FY26 brokerage Rs 2,738 cr, interest income Rs 2,269 cr, MTF+DPC Rs 448 cr, AMC Rs 180 cr;
# NSE ~72.6 lakh active users (~15.8%).
def zerodha10():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("2010, Bengaluru. Do bhai, chhe log, aur lagbhag *do crore* rupaye. Na koi bada investor, na koi bada office.",
          "दो हज़ार दस, बेंगलुरु। दो भाई, छह लोग, और लगभग दो करोड़ रुपये। न कोई बड़ा इन्वेस्टर, न कोई बड़ा ऑफ़िस।",
          [E("2010: *6 log*, ₹2 crore")], min=5, chapter=ch(0, "Intro"),
          pops=[P("2010", "calendar", "AUG 2010", "blue"), P("chhe", "person", "6 LOG", "gold"), P("do", "money_bag", "₹2 CRORE", "green", big=True)]),
        S("Aaj wahi company Zerodha, India ke sabse bade brokers me se ek. FY 2024 me iska profit tha lagbhag *5,495 crore*.",
          "आज वही कंपनी ज़ेरोधा, इंडिया के सबसे बड़े ब्रोकर्स में से एक। एफ़ वाई दो हज़ार चौबीस में इसका प्रॉफ़िट था लगभग पाँच हज़ार चार सौ पचानवे करोड़।",
          [E("FY24 profit *₹5,495 cr*")], pops=[P("zerodha", "rocket", "ZERODHA", "blue", big=True), P("5", "trophy", "FY24 PROFIT ₹5,495 CR", "green")]),
        S("Aur sawaal ye hai: jo broker delivery pe *zero* brokerage leta hai, wo itna kamaata kaise hai?",
          "और सवाल ये है: जो ब्रोकर डिलीवरी पे ज़ीरो ब्रोकरेज लेता है, वो इतना कमाता कैसे है?",
          [E("Zero brokerage, *phir kamaai?*")], pops=[P("zero", "cross", "₹0 DELIVERY", "gold"), P("kamaata", "question", "KAMAAI KAISE?", "gold")]),
        S("Aaj poori kahani. Shuruaat, wo ek idea jisne game badla, paisa kahan se aata hai, aur 2024 ke baad kya hua.",
          "आज पूरी कहानी। शुरुआत, वो एक आइडिया जिसने गेम बदला, पैसा कहाँ से आता है, और दो हज़ार चौबीस के बाद क्या हुआ।",
          [{"at": 0, "type": "roadmap", "heading": "Zerodha ki *kahani*", "items": [
              {"w": "01", "t": "Shuruaat", "d": "2 bhai, ₹2 crore"}, {"w": "02", "t": "Game badalne wala idea", "d": "Flat ₹20"},
              {"w": "03", "t": "Paisa kahan se aata", "d": "Asli business model"}, {"w": "04 · 05", "t": "2024 ka jhatka + seekh", "d": "SEBI rules"}]}], min=7),
        S("Ye koi promotion nahi hai, aur koi broker recommend nahi kar rahe. Sirf ek business ki kahani. Pasand aaye to *subscribe*.",
          "ये कोई प्रमोशन नहीं है, और कोई ब्रोकर रिकमेंड नहीं कर रहे। सिर्फ़ एक बिज़नेस की कहानी। पसंद आए तो सब्सक्राइब।",
          [E("Sirf *business* ki kahani")], pops=[P("promotion", "cross", "NO PROMOTION", "red", strike=True), P("kahani", "books", "BUSINESS STORY", "blue"), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1 start
        S("Nithin aur Nikhil Kamath. Dono bhai khud trader the, aur dono ko ek cheez bahut *chubhti* thi.",
          "नितिन और निखिल कामथ। दोनों भाई ख़ुद ट्रेडर थे, और दोनों को एक चीज़ बहुत चुभती थी।",
          [C(1, "Shuruaat"), E("2 bhai, *khud trader*", at=0.3)], chapter=ch(1, "Shuruaat"),
          pops=[P("nithin", "person", "NITHIN", "blue"), P("nikhil", "person", "NIKHIL", "blue"), P("chubhti", "warning", "EK PROBLEM", "red")]),
        S("Us time zyada tar brokers har trade pe *percent* me brokerage lete the. Jitna bada trade, utni badi fees.",
          "उस टाइम ज़्यादा तर ब्रोकर्स हर ट्रेड पे परसेंट में ब्रोकरेज लेते थे। जितना बड़ा ट्रेड, उतनी बड़ी फ़ीस।",
          [E("Fees = trade ka *percent*")], pops=[P("percent", "receipt", "% BROKERAGE", "red", big=True), P("bada", "chart_up", "BADA TRADE = BADI FEES", "red")]),
        S("Aur naam me hi unka iraada tha. *Zerodha* matlab zero plus rodha. Rodha matlab rukawat. Yani zero rukawat.",
          "और नाम में ही उनका इरादा था। ज़ेरोधा मतलब ज़ीरो प्लस रोधा। रोधा मतलब रुकावट। यानी ज़ीरो रुकावट।",
          [E("Zero + rodha = *zero rukawat*")], pops=[P("zerodha", "light_bulb", "ZERO + RODHA", "gold", big=True), P("rukawat", "brick", "RODHA = RUKAWAT", "blue")]),
        S("August 2010 me shuruaat. Chhe employees, aur lagbhag do crore ka paisa, jo Nithin ki *bachat* aur ek dost se aaya.",
          "अगस्त दो हज़ार दस में शुरुआत। छह एम्प्लॉयीज़, और लगभग दो करोड़ का पैसा, जो नितिन की बचत और एक दोस्त से आया।",
          [E("Bachat se *shuruaat*")], pops=[P("august", "calendar", "AUG 2010", "blue"), P("bachat", "money_bag", "APNI BACHAT", "green", big=True), P("dost", "speech_balloon", "+ EK DOST", "gold")]),
        S("Aur aaj tak company ka maalikana lagbhag poora Kamath family ke paas hai. Startup duniya me ye *bahut kam* dekhne ko milta hai.",
          "और आज तक कंपनी का मालिकाना लगभग पूरा कामथ फ़ैमिली के पास है। स्टार्टअप दुनिया में ये बहुत कम देखने को मिलता है।",
          [E("Bina bade *investor* ke")], pops=[P("maalikana", "key", "100% FAMILY", "gold", big=True), P("kam", "sparkles", "BAHUT RARE", "blue")]),
        # 2 idea
        S("Ab wo idea jisne game badal diya: *flat fee*. Trade chhota ho ya bada, ek fixed fees.",
          "अब वो आइडिया जिसने गेम बदल दिया: फ़्लैट फ़ी। ट्रेड छोटा हो या बड़ा, एक फ़िक्स्ड फ़ीस।",
          [C(2, "Game Badalne Wala Idea"), E("*Flat fee*", at=0.3)], chapter=ch(2, "Game Badalne Wala Idea"),
          pops=[P("flat", "straight_ruler", "FLAT FEE", "gold", big=True), P("fixed", "locked", "FIXED", "blue")]),
        S("Intraday aur F&O me har order pe *zyada se zyada 20 rupaye*. Aur delivery wale shares pe brokerage zero.",
          "इंट्राडे और एफ़ एंड ओ में हर ऑर्डर पे ज़्यादा से ज़्यादा बीस रुपये। और डिलीवरी वाले शेयर्स पे ब्रोकरेज ज़ीरो।",
          [E("Max *₹20* / order")], pops=[P("intraday", "stopwatch", "INTRADAY + F&O", "blue"), P("20", "receipt", "MAX ₹20", "green", big=True), P("delivery", "check", "DELIVERY ₹0", "green")]),
        S("Restaurant jaisa socho. Ek dhaba plate ke hisaab se *percent* leta hai, doosra bolta hai jitna khao, fixed bill. Bade khane wale kahan jayenge?",
          "रेस्टोरेंट जैसा सोचो। एक ढाबा प्लेट के हिसाब से परसेंट लेता है, दूसरा बोलता है जितना खाओ, फ़िक्स्ड बिल। बड़े खाने वाले कहाँ जाएँगे?",
          [E("Fixed *bill* wala dhaba")], pops=[P("dhaba", "convenience_store", "DHABA 1: %", "red"), P("fixed", "receipt", "DHABA 2: FIXED", "green", big=True)]),
        S("Phir aaya *Kite*, ek simple trading app. Aur Varsity, jahan share market free me seekh sakte ho.",
          "फिर आया काइट, एक सिंपल ट्रेडिंग ऐप। और वर्सिटी, जहाँ शेयर मार्केट फ़्री में सीख सकते हो।",
          [E("*Kite* + Varsity")], pops=[P("kite", "mobile_phone", "KITE APP", "blue", big=True), P("varsity", "graduation_cap", "VARSITY: FREE SEEKHO", "gold")]),
        S("Shuruaat 2020 me lagbhag *13 lakh* customers the. 2022 ke end tak kareeb ek crore.",
          "शुरुआत दो हज़ार बीस में लगभग तेरह लाख कस्टमर्स थे। दो हज़ार बाईस के एंड तक क़रीब एक करोड़।",
          [E("13 lakh → *~1 crore*")], pops=[P("2020", "calendar", "EARLY 2020", "blue"), P("13", "person", "13 LAKH", "gold"), P("crore", "rocket", "~1 CRORE (2022)", "green", big=True)]),
        S("Lockdown me bahut log ghar baithe market me aaye. Aur 2019 me hi Zerodha active clients me ICICI Securities ko peeche chhod ke *number one* ban chuka tha.",
          "लॉकडाउन में बहुत लोग घर बैठे मार्केट में आए। और दो हज़ार उन्नीस में ही ज़ेरोधा एक्टिव क्लाइंट्स में आई सी आई सी आई सिक्योरिटीज़ को पीछे छोड़ के नंबर वन बन चुका था।",
          [E("2019: *No. 1* broker")], pops=[P("lockdown", "locked", "LOCKDOWN", "blue"), P("2019", "calendar", "2019", "blue"), P("number", "trophy", "NO. 1 ACTIVE CLIENTS", "gold", big=True)]),
        S("2020 me employees se shares wapas khareede gaye, aur us hisaab se company ki value lagbhag *1 billion dollar* lagi. Bina bahar ke investor ke unicorn.",
          "दो हज़ार बीस में एम्प्लॉयीज़ से शेयर्स वापस ख़रीदे गए, और उस हिसाब से कंपनी की वैल्यू लगभग एक बिलियन डॉलर लगी। बिना बाहर के इन्वेस्टर के यूनिकॉर्न।",
          [E("~*$1 billion* (2020)")], pops=[P("employees", "person", "ESOP BUYBACK", "blue"), P("1", "sparkles", "~$1 BILLION", "gold", big=True)]),
        # 3 money
        S("Ab asli sawaal. Zero aur 20 rupaye me paisa *kahan* se aata hai? Chalo FY 2026 ka hisaab dekhte hain.",
          "अब असली सवाल। ज़ीरो और बीस रुपये में पैसा कहाँ से आता है? चलो एफ़ वाई दो हज़ार छब्बीस का हिसाब देखते हैं।",
          [C(3, "Paisa Kahan Se Aata Hai"), E("FY26 ka *hisaab*", at=0.3)], chapter=ch(3, "Paisa Kahan Se Aata Hai"),
          pops=[P("kahan", "magnifier", "PAISA KAHAN SE?", "gold"), P("2026", "clipboard", "FY26 HISAAB", "blue")]),
        S("Sabse bada hissa: *brokerage*, lagbhag 2,738 crore. Ek ek order ke 20 rupaye, crore order, aur bada paisa.",
          "सबसे बड़ा हिस्सा: ब्रोकरेज, लगभग दो हज़ार सात सौ अड़तीस करोड़। एक एक ऑर्डर के बीस रुपये, करोड़ों ऑर्डर, और बड़ा पैसा।",
          [E("Brokerage *₹2,738 cr*")], pops=[P("brokerage", "receipt", "BROKERAGE ₹2,738 CR", "green", big=True), P("crore", "bar_chart", "CRORE ORDERS", "blue")]),
        S("Doosra bada hissa: *byaaj*, lagbhag 2,269 crore. Customers ka jo paisa account me pada rehta hai, us pe byaaj.",
          "दूसरा बड़ा हिस्सा: ब्याज, लगभग दो हज़ार दो सौ उनहत्तर करोड़। कस्टमर्स का जो पैसा अकाउंट में पड़ा रहता है, उस पे ब्याज।",
          [E("Byaaj *₹2,269 cr*")], pops=[P("byaaj", "bank", "INTEREST ₹2,269 CR", "green", big=True), P("pada", "hourglass_not_done", "PADA HUA PAISA", "gold")]),
        S("Aur chhote hisse: margin trading aur late payment se lagbhag 448 crore, aur demat ke *saalana charge* se 180 crore.",
          "और छोटे हिस्से: मार्जिन ट्रेडिंग और लेट पेमेंट से लगभग चार सौ अड़तालीस करोड़, और डीमैट के सालाना चार्ज से एक सौ अस्सी करोड़।",
          [E("MTF *₹448 cr* · AMC ₹180 cr")], pops=[P("margin", "money_with_wings", "MTF ₹448 CR", "gold"), P("saalana", "calendar", "AMC ₹180 CR", "blue")]),
        S("Matlab \"zero\" ka matlab muft nahi. Company ka business *volume* pe chalta hai: crore log, chhota chhota charge.",
          "मतलब \"ज़ीरो\" का मतलब मुफ़्त नहीं। कंपनी का बिज़नेस वॉल्यूम पे चलता है: करोड़ों लोग, छोटा छोटा चार्ज।",
          [E("Zero ≠ *muft*")], pops=[P("muft", "cross", "MUFT NAHI", "red", strike=True), P("volume", "bar_chart", "VOLUME BUSINESS", "green", big=True)]),
        S("Aur dhyan do: brokerage ka bada hissa F&O traders se aata hai. Wahi F&O jahan, SEBI ke data ke hisaab se, zyada tar log *paisa ganwate* hain.",
          "और ध्यान दो: ब्रोकरेज का बड़ा हिस्सा एफ़ एंड ओ ट्रेडर्स से आता है। वही एफ़ एंड ओ जहाँ, सेबी के डेटा के हिसाब से, ज़्यादा तर लोग पैसा गँवाते हैं।",
          [E("F&O = *zyada tar loss*", "red")], pops=[P("f", "chart_down", "F&O TRADERS", "blue"), P("sebi", "classical_building", "SEBI DATA", "blue"), P("ganwate", "money_with_wings", "ZYADA TAR LOSS", "red", big=True)]),
        # 4 2024 shock
        S("Phir aaya *jhatka*. 2024 ke end me SEBI ne F&O ke rules sakht kiye.",
          "फिर आया झटका। दो हज़ार चौबीस के एंड में सेबी ने एफ़ एंड ओ के रूल्स सख़्त किए।",
          [C(4, "2024 Ka Jhatka"), E("SEBI ke *naye rules*", at=0.3)], chapter=ch(4, "2024 Ka Jhatka"),
          pops=[P("jhatka", "collision", "JHATKA", "red", big=True), P("sebi", "classical_building", "SEBI F&O RULES", "blue")]),
        S("Weekly expiry kam hui, contract ka size bada hua, options pe tax *badha*. Aur exchange se milne wali chhoot band.",
          "वीकली एक्सपायरी कम हुई, कॉन्ट्रैक्ट का साइज़ बड़ा हुआ, ऑप्शन्स पे टैक्स बढ़ा। और एक्सचेंज से मिलने वाली छूट बंद।",
          [E("4 *badlaav*")], pops=[P("weekly", "calendar", "EXPIRY KAM", "red"), P("contract", "brick", "LOT BADA", "red"), P("tax", "receipt", "TAX ↑", "red"), P("chhoot", "cross", "REBATE BAND", "red")]),
        S("Nithin Kamath ne khud kaha tha ki revenue 30 se 50 percent tak gir sakta hai. Aur hua bhi. FY 2024 me revenue *9,973 crore*, FY 2026 me 7,464 crore.",
          "नितिन कामथ ने ख़ुद कहा था कि रेवेन्यू तीस से पचास परसेंट तक गिर सकता है। और हुआ भी। एफ़ वाई दो हज़ार चौबीस में रेवेन्यू नौ हज़ार नौ सौ तिहत्तर करोड़, एफ़ वाई दो हज़ार छब्बीस में सात हज़ार चार सौ चौंसठ करोड़।",
          [E("Revenue: *₹9,973* → ₹7,464 cr", "red")], pops=[P("30", "warning", "-30 SE -50%?", "red"), P("9", "bar_chart", "FY24 ₹9,973 CR", "blue"), P("7", "chart_down", "FY26 ₹7,464 CR", "red", big=True)]),
        S("Profit bhi 5,495 crore se ghat ke lagbhag *4,283 crore* pe aaya. Phir bhi, chhe logon se shuru hui company ke liye bahut bada number.",
          "प्रॉफ़िट भी पाँच हज़ार चार सौ पचानवे करोड़ से घट के लगभग चार हज़ार दो सौ तिरासी करोड़ पे आया। फिर भी, छह लोगों से शुरू हुई कंपनी के लिए बहुत बड़ा नंबर।",
          [E("Profit *₹4,283 cr* (FY26)")], pops=[P("5", "bar_chart", "FY24 ₹5,495 CR", "blue"), P("4", "money_bag", "FY26 ₹4,283 CR", "green", big=True)]),
        S("Aur competition bhi aaya. NSE ke data me abhi Zerodha ke paas lagbhag *72 lakh* active users, kareeb 16 percent hissa. Number one ki kursi ab pakki nahi.",
          "और कॉम्पिटिशन भी आया। एन एस ई के डेटा में अभी ज़ेरोधा के पास लगभग बहत्तर लाख एक्टिव यूज़र्स, क़रीब सोलह परसेंट हिस्सा। नंबर वन की कुर्सी अब पक्की नहीं।",
          [E("~*72 lakh* active users")], pops=[P("competition", "racing_car", "COMPETITION", "red"), P("72", "person", "~72 LAKH USERS", "blue", big=True), P("16", "bar_chart", "~16% SHARE", "gold")]),
        # 5 lessons
        S("To is kahani se *seekh* kya hai? Teen baatein.",
          "तो इस कहानी से सीख क्या है? तीन बातें।",
          [C(5, "Kahani Ki Seekh"), E("*3 seekh*", at=0.3)], chapter=ch(5, "Kahani Ki Seekh"),
          pops=[P("seekh", "light_bulb", "3 SEEKH", "gold", big=True)]),
        S("Ek: business ke liye hamesha bada funding *zaroori* nahi. Ek asli problem pakdo, aur use sasta aur simple hal karo.",
          "एक: बिज़नेस के लिए हमेशा बड़ा फ़ंडिंग ज़रूरी नहीं। एक असली प्रॉब्लम पकड़ो, और उसे सस्ता और सिंपल हल करो।",
          [E("1. Asli *problem* pakdo")], pops=[P("funding", "money_bag", "BADI FUNDING?", "gold", strike=True), P("problem", "puzzle_piece", "ASLI PROBLEM", "green", big=True)]),
        S("Do: koi bhi \"free\" service ho, to poochho, ye *kamaate* kaise hain? Jawab samajh aaya, to aap behtar customer ban jaate ho.",
          "दो: कोई भी \"फ़्री\" सर्विस हो, तो पूछो, ये कमाते कैसे हैं? जवाब समझ आया, तो आप बेहतर कस्टमर बन जाते हो।",
          [E("2. Free hai to *kamaai kahan?*")], pops=[P("free", "question", "FREE?", "gold"), P("kamaate", "magnifier", "KAMAAI KAHAN?", "blue", big=True)]),
        S("Teen: sasta brokerage ka matlab ye nahi ki *zyada* trade karo. Kam fees me bhi galat trade, galat hi rehta hai.",
          "तीन: सस्ता ब्रोकरेज का मतलब ये नहीं कि ज़्यादा ट्रेड करो। कम फ़ीस में भी ग़लत ट्रेड, ग़लत ही रहता है।",
          [E("3. Sasta ≠ *zyada trade*", "red")], pops=[P("sasta", "receipt", "SASTI FEES", "green"), P("zyada", "warning", "ZYADA TRADE ✗", "red", big=True)]),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. Zerodha naam me rodha ka matlab kya hai?", "पहला सवाल। ज़ेरोधा नाम में रोधा का मतलब क्या है?",
         "Jawab: *rukawat*. Zero plus rodha, yani zero rukawat.", "जवाब: रुकावट। ज़ीरो प्लस रोधा, यानी ज़ीरो रुकावट।",
         "Rodha = *?*", ["A · Rukawat", "B · Raasta"], 0),
        ("Doosra. FY 2026 me brokerage ke baad Zerodha ki sabse badi kamaai kahan se thi?", "दूसरा। एफ़ वाई दो हज़ार छब्बीस में ब्रोकरेज के बाद ज़ेरोधा की सबसे बड़ी कमाई कहाँ से थी?",
         "Jawab: *byaaj*, lagbhag 2,269 crore.", "जवाब: ब्याज, लगभग दो हज़ार दो सौ उनहत्तर करोड़।",
         "No. 2 *kamaai*?", ["A · Ads", "B · Byaaj"], 1),
        ("Teesra. 2024 ke SEBI F&O rules ke baad Zerodha ka revenue badha ya ghata?", "तीसरा। दो हज़ार चौबीस के सेबी एफ़ एंड ओ रूल्स के बाद ज़ेरोधा का रेवेन्यू बढ़ा या घटा?",
         "Jawab: *ghata*. 9,973 crore se 7,464 crore.", "जवाब: घटा। नौ हज़ार नौ सौ तिहत्तर करोड़ से सात हज़ार चार सौ चौंसठ करोड़।",
         "Revenue *?*", ["A · Badha", "B · Ghata"], 1)])
    sc += outro("Ek line yaad rakho. Free kuch nahi hota. Pehle samjho, *kamaai kahan* se hai.",
                "एक लाइन याद रखो। फ़्री कुछ नहीं होता। पहले समझो, कमाई कहाँ से है।",
                T(("Ek line yaad rakho", "thin"), ("Free kuch nahi hota", "big"), ("*Kamaai kahan* se?", "big")),
                "Kal ki video: 1 January 2027 se paise ke naye rules. Subscribe kar lo, miss mat karna.",
                "कल की वीडियो: एक जनवरी दो हज़ार सत्ताईस से पैसे के नए रूल्स। सब्सक्राइब कर लो, मिस मत करना।",
                T(("Kal ki video", "thin"), ("*1 Jan 2027* ke rules", "big"), ("Subscribe", "thin")))
    yt = {"title": "Zerodha Ki Kahani: ₹2 Crore Se ₹4,283 Crore Profit | Zero Brokerage Se Kamaai Kaise?",
          "description": desc("Zerodha success story Hindi me: 2010 me Bengaluru, 2 bhai, 6 log, ₹2 crore. Flat ₹20 aur zero delivery brokerage ka idea, "
                              "Kite, Varsity, 2019 me no. 1 broker. Zerodha paisa kaise kamata hai (FY26: brokerage ₹2,738 cr, byaaj ₹2,269 cr), aur 2024 ke "
                              "SEBI F&O rules ke baad revenue ₹9,973 cr se ₹7,464 cr. Ye promotion nahi, sirf business story.\n\nSources: Wikipedia (Zerodha), "
                              "pagetwentyone.com FY26 analysis (Nov 2026), NSE data.", "ZERODHA", "#Zerodha #BusinessStory #NithinKamath"),
          "tags": ["zerodha ki kahani", "zerodha success story hindi", "zerodha business model", "zerodha kaise paisa kamata hai", "nithin kamath",
                   "zero brokerage", "business case study hindi", "startup story hindi", "sebi f&o rules", "stock broker india", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "₹2 Crore Se|₹4,283 Cr|Profit!", "small": "Zerodha ki kahani · Hindi", "tag": "BUSINESS STORY"},
                     {"variant": 2, "big": "Zero Fees|Phir Kamaai|Kaise?", "small": "Zerodha business model", "tag": "ZERODHA"},
                     {"variant": 3, "big": "2 Bhai|6 Log|No. 1 Broker", "small": "2010 se 2026", "tag": "STARTUP STORY"}]}
    return {}, sc, yt, "Zerodha Ki Kahani", "Naye Rules"

# ------------------------------------------------------------------ Video 11: 1 January 2027 se paise ke naye rules
# Facts (checked 28 Dec 2026): bharatsamachar.com explainer (21 Dec 2026) citing RBI Responsible Business Conduct (Third Amendment) Directions
# 2026 (24 Jun 2026): SMS alerts mandatory only above Rs 500, optional (free) at or below, email for all; fraud liability zero if bank's fault,
# zero for third-party breach if reported within 5 calendar days; small-fraud compensation 85% of net loss or Rs 25,000 (lower), once in a
# lifetime; mis-selling directions (15 Jun 2026): explicit per-product consent, default "No", full refund; recovery agents (6 Aug 2026):
# 8 am-7 pm, calls recorded, financed phone lock not before 30 days overdue; DoT SIM binding for new WhatsApp/Telegram/Signal accounts
# (clarified 12 Dec 2026); Consumer Protection (E-Commerce) (Amendment) Rules 2026: "prior price" = lowest of previous 30 days;
# Income Tax s.234-I: revising AY 2026-27 return 1 Jan-31 Mar 2027 costs Rs 1,000 (income up to Rs 5 lakh) / Rs 5,000, free till 31 Dec;
# KCC Directions 2026: six-year composite facility for loans from 1 Jan 2027. dailypioneer.com (17 Dec 2026) confirms SMS + KCC items,
# HDFC SMS change from 1 Jan, ICICI from 7 Jan.
def rules11():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("1 January 2027 se aapke bank, phone aur online shopping ke kuch rules *badal* rahe hain. Aur ek kaam aisa hai jo 31 December se pehle karna hai.",
          "एक जनवरी दो हज़ार सत्ताईस से आपके बैंक, फ़ोन और ऑनलाइन शॉपिंग के कुछ रूल्स बदल रहे हैं। और एक काम ऐसा है जो इकतीस दिसंबर से पहले करना है।",
          [E("1 Jan 2027: *naye rules*")], min=5, chapter=ch(0, "Intro"),
          pops=[P("1", "calendar", "1 JAN 2027", "blue", big=True), P("badal", "spiral", "RULES BADLE", "gold"), P("31", "alarm_clock", "31 DEC DEADLINE", "red")]),
        S("Aaj *nau* badlaav, simple bhasha me. Kaunsa aapke liye fayde ka hai, aur kahan dhyan rakhna hai.",
          "आज नौ बदलाव, सिंपल भाषा में। कौनसा आपके लिए फ़ायदे का है, और कहाँ ध्यान रखना है।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj *9 badlaav*", "items": [
              {"w": "01", "t": "Bank SMS + fraud", "d": "₹500 ka rule, 5 din"}, {"w": "02", "t": "Mis-selling + recovery", "d": "Aapki suraksha"},
              {"w": "03", "t": "Phone + shopping", "d": "SIM, discount"}, {"w": "04", "t": "Tax + kisan", "d": "31 Dec deadline"}]}], min=7),
        S("Ye official circulars aur news reports pe based hai. Apne bank ke message bhi zaroor padhna. Kaam ki lage to *subscribe* kar lo.",
          "ये ऑफ़िशियल सर्कुलर्स और न्यूज़ रिपोर्ट्स पे बेस्ड है। अपने बैंक के मैसेज भी ज़रूर पढ़ना। काम की लगे तो सब्सक्राइब कर लो।",
          [E("Apne *bank* ka message padho")], pops=[P("official", "classical_building", "RBI · DoT · TAX DEPT", "blue"), P("bank", "bank", "BANK KA MESSAGE", "gold"), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1 SMS
        S("Pehla badlaav: bank ka *SMS*. Ab 500 rupaye se upar ke electronic transaction pe SMS zaroori hai.",
          "पहला बदलाव: बैंक का एस एम एस। अब पाँच सौ रुपये से ऊपर के इलेक्ट्रॉनिक ट्रांज़ैक्शन पे एस एम एस ज़रूरी है।",
          [C(1, "Bank SMS + Fraud"), E("SMS: *₹500 se upar*", at=0.3)], chapter=ch(1, "Bank SMS + Fraud"),
          pops=[P("sms", "mobile_phone", "BANK SMS", "blue", big=True), P("500", "receipt", "> ₹500 = SMS ZAROORI", "green")]),
        S("500 ya usse kam ke payment pe SMS ab *optional* hai. Bank chahe to bheje, par iske liye charge nahi le sakta. Email alert sab pe milta rahega.",
          "पाँच सौ या उससे कम के पेमेंट पे एस एम एस अब ऑप्शनल है। बैंक चाहे तो भेजे, पर इसके लिए चार्ज नहीं ले सकता। ईमेल अलर्ट सब पे मिलता रहेगा।",
          [E("≤ ₹500: SMS *optional*")], pops=[P("optional", "question", "≤ ₹500 OPTIONAL", "gold"), P("charge", "cross", "NO CHARGE", "green"), P("email", "speech_balloon", "EMAIL: SAB PE", "blue")]),
        S("Reports ke hisaab se HDFC 1 January se aur ICICI 7 January se chhote UPI payment ke SMS band kar rahe hain. To chhote kharche ka hisaab *app* me check karte raho.",
          "रिपोर्ट्स के हिसाब से एच डी एफ़ सी एक जनवरी से और आई सी आई सी आई सात जनवरी से छोटे यू पी आई पेमेंट के एस एम एस बंद कर रहे हैं। तो छोटे ख़र्चे का हिसाब ऐप में चेक करते रहो।",
          [E("Chhote kharche: *app* me check")], pops=[P("hdfc", "bank", "HDFC: 1 JAN", "blue"), P("icici", "bank", "ICICI: 7 JAN", "blue"), P("app", "mobile_phone", "APP ME CHECK", "gold", big=True)]),
        S("Doosra, *fraud* ka rule. Galti bank ki hai, to aapki zimmedari zero.",
          "दूसरा, फ़्रॉड का रूल। ग़लती बैंक की है, तो आपकी ज़िम्मेदारी ज़ीरो।",
          [E("Bank ki galti = *zero* loss")], pops=[P("fraud", "police_car_light", "FRAUD RULE", "red", big=True), P("zero", "shield", "AAPKA LOSS ₹0", "green")]),
        S("Aur kisi bahar wale ne gadbad ki, to bhi zimmedari zero, par sirf tab jab aap *5 din* ke andar bank ko bata do.",
          "और किसी बाहर वाले ने गड़बड़ की, तो भी ज़िम्मेदारी ज़ीरो, पर सिर्फ़ तब जब आप पाँच दिन के अंदर बैंक को बता दो।",
          [E("Report *5 din* ke andar", "red")], pops=[P("bahar", "person", "THIRD PARTY", "blue"), P("5", "alarm_clock", "5 DIN ME REPORT", "red", big=True)]),
        S("Par agar aapne khud OTP ya PIN de diya, yani *laaparwahi* aapki, to loss aapka. Isliye OTP kabhi kisi ko nahi.",
          "पर अगर आपने ख़ुद ओ टी पी या पिन दे दिया, यानी लापरवाही आपकी, तो लॉस आपका। इसलिए ओ टी पी कभी किसी को नहीं।",
          [E("OTP diya = *loss aapka*", "red")], pops=[P("otp", "key", "OTP / PIN", "gold"), P("laaparwahi", "warning", "LAAPARWAHI", "red"), P("kabhi", "locked", "OTP KISI KO NAHI", "green", big=True)]),
        S("Teesra, chhote fraud ka *muavza*. Net loss ka 85 percent ya 25,000 rupaye, jo bhi kam ho. Zindagi me ek baar.",
          "तीसरा, छोटे फ़्रॉड का मुआवज़ा। नेट लॉस का पचासी परसेंट या पच्चीस हज़ार रुपये, जो भी कम हो। ज़िंदगी में एक बार।",
          [E("85% ya *₹25,000*")], pops=[P("muavza", "money_bag", "MUAVZA", "green", big=True), P("85", "bar_chart", "85% / ₹25,000", "gold"), P("ek", "check", "EK BAAR", "blue")]),
        # 2 mis-selling + recovery
        S("Chautha, *mis-selling* pe rok. Loan lene gaye aur zabardasti insurance ya card chipka diya? Ab ye nahi chalega.",
          "चौथा, मिस सेलिंग पे रोक। लोन लेने गए और ज़बरदस्ती इंश्योरेंस या कार्ड चिपका दिया? अब ये नहीं चलेगा।",
          [C(2, "Mis-selling + Recovery"), E("*Mis-selling* pe rok", at=0.3)], chapter=ch(2, "Mis-selling + Recovery"),
          pops=[P("mis", "stop_sign", "MIS-SELLING BAN", "red", big=True), P("insurance", "shield", "ZABARDASTI INSURANCE", "red", strike=True)]),
        S("Har product ke liye aapki *alag* haan chahiye. Aur default jawab \"No\" maana jayega. Mis-selling saabit hui, to poora paisa wapas.",
          "हर प्रोडक्ट के लिए आपकी अलग हाँ चाहिए। और डिफ़ॉल्ट जवाब \"नो\" माना जाएगा। मिस सेलिंग साबित हुई, तो पूरा पैसा वापस।",
          [E("Default = *No*")], pops=[P("alag", "check", "HAR PRODUCT: ALAG HAAN", "green"), P("default", "cross", "DEFAULT: NO", "gold", big=True), P("wapas", "money_bag", "FULL REFUND", "green")]),
        S("Paanchva, *recovery agent*. Call ya visit sirf subah 8 se shaam 7 baje tak. Calls record hongi, aur dhamki band.",
          "पाँचवा, रिकवरी एजेंट। कॉल या विज़िट सिर्फ़ सुबह आठ से शाम सात बजे तक। कॉल्स रिकॉर्ड होंगी, और धमकी बंद।",
          [E("Recovery: *8 AM – 7 PM*")], pops=[P("recovery", "person", "RECOVERY AGENT", "blue"), P("8", "alarm_clock", "8 AM – 7 PM", "gold", big=True), P("dhamki", "stop_sign", "DHAMKI BAN", "red")]),
        S("Aur EMI pe liya phone, kist chhooti to bhi 30 din se pehle *lock* nahi kar sakte. Wo bhi tab, jab contract me likha ho.",
          "और ई एम आई पे लिया फ़ोन, किस्त छूटी तो भी तीस दिन से पहले लॉक नहीं कर सकते। वो भी तब, जब कॉन्ट्रैक्ट में लिखा हो।",
          [E("Phone lock: *30 din* se pehle nahi")], pops=[P("emi", "mobile_phone", "EMI PHONE", "blue"), P("30", "calendar", "30 DIN TAK NO LOCK", "green", big=True)]),
        # 3 phone + shopping
        S("Chhatta, *WhatsApp* aur Telegram. Naya account banane ke liye wahi SIM phone me hona chahiye.",
          "छठा, व्हाट्सऐप और टेलीग्राम। नया अकाउंट बनाने के लिए वही सिम फ़ोन में होना चाहिए।",
          [C(3, "Phone + Shopping"), E("Naya account = *SIM* zaroori", at=0.3)], chapter=ch(3, "Phone + Shopping"),
          pops=[P("whatsapp", "speech_balloon", "WHATSAPP · TELEGRAM", "green", big=True), P("sim", "identification_card", "SIM ZAROORI", "blue")]),
        S("Purane users ek dam log out nahi honge. Checks dheere dheere background me chalenge. Iska maksad *fake* account aur fraud kam karna hai.",
          "पुराने यूज़र्स एक दम लॉग आउट नहीं होंगे। चेक्स धीरे धीरे बैकग्राउंड में चलेंगे। इसका मक़सद फ़ेक अकाउंट और फ़्रॉड कम करना है।",
          [E("Maksad: *fake* account kam")], pops=[P("purane", "check", "PURANE USERS SAFE", "green"), P("fake", "police_car_light", "FAKE ACCOUNT ↓", "red")]),
        S("Saatva, online *discount*. Ab \"pehle ka price\" matlab pichhle 30 din ka sabse kam price.",
          "सातवाँ, ऑनलाइन डिस्काउंट। अब \"पहले का प्राइस\" मतलब पिछले तीस दिन का सबसे कम प्राइस।",
          [E("Prior price = *30 din ka lowest*")], pops=[P("discount", "shopping_cart", "ONLINE DISCOUNT", "gold", big=True), P("30", "calendar", "30 DIN KA LOWEST", "blue")]),
        S("Yani sale se pehle price badha ke \"70 percent off\" wala *khel* mushkil. Aur sponsored product pe label lagana padega.",
          "यानी सेल से पहले प्राइस बढ़ा के \"सत्तर परसेंट ऑफ़\" वाला खेल मुश्किल। और स्पॉन्सर्ड प्रोडक्ट पे लेबल लगाना पड़ेगा।",
          [E("Nakli *discount* ka khel band")], pops=[P("70", "receipt", "\"70% OFF\"?", "red", strike=True), P("sponsored", "eyes", "SPONSORED LABEL", "gold")]),
        # 4 tax + KCC
        S("Aathva, aur ye sabse *urgent* hai. Income tax return me galti hai aur revise karna hai, to 31 December tak free hai.",
          "आठवाँ, और ये सबसे अर्जेंट है। इनकम टैक्स रिटर्न में ग़लती है और रिवाइज़ करना है, तो इकतीस दिसंबर तक फ़्री है।",
          [C(4, "Tax + Kisan"), E("ITR revise: *31 Dec* tak free", "red", at=0.3)], chapter=ch(4, "Tax + Kisan"),
          pops=[P("urgent", "alarm_clock", "URGENT", "red", big=True), P("revise", "writing_hand", "ITR REVISE", "blue"), P("31", "calendar", "31 DEC: FREE", "green")]),
        S("1 January se 31 March 2027 ke beech revise kiya, to fees lagegi: income 5 lakh tak ho to *1,000* rupaye, usse zyada ho to 5,000.",
          "एक जनवरी से इकतीस मार्च दो हज़ार सत्ताईस के बीच रिवाइज़ किया, तो फ़ीस लगेगी: इनकम पाँच लाख तक हो तो एक हज़ार रुपये, उससे ज़्यादा हो तो पाँच हज़ार।",
          [E("Baad me: *₹1,000* / ₹5,000", "red")], pops=[P("january", "calendar", "1 JAN – 31 MAR", "blue"), P("1", "receipt", "≤ ₹5L: ₹1,000", "red"), P("5", "receipt", "> ₹5L: ₹5,000", "red", big=True)]),
        S("Ye AY 2026-27 wale return ke liye hai. Shak ho, to apne CA ya tax portal pe *aaj hi* check karo.",
          "ये ए वाई दो हज़ार छब्बीस सत्ताईस वाले रिटर्न के लिए है। शक हो, तो अपने सी ए या टैक्स पोर्टल पे आज ही चेक करो।",
          [E("*Aaj hi* check karo")], pops=[P("ay", "clipboard", "AY 2026-27", "blue"), P("aaj", "alarm_clock", "AAJ HI CHECK", "gold", big=True)]),
        S("Nauva, kisanon ke liye. 1 January ke baad manzoor hone wale *Kisan Credit Card* loan ab chhe saal ki ek hi facility honge.",
          "नौवाँ, किसानों के लिए। एक जनवरी के बाद मंज़ूर होने वाले किसान क्रेडिट कार्ड लोन अब छह साल की एक ही फ़ैसिलिटी होंगे।",
          [E("KCC: *6 saal* facility")], pops=[P("kisan", "seedling", "KISAN CREDIT CARD", "green", big=True), P("chhe", "calendar", "6 SAAL", "blue")]),
        S("Ghar me koi kisan hai, to unhe ye video *bhej* do. Purane loan pe purane rules hi chalenge.",
          "घर में कोई किसान है, तो उन्हें ये वीडियो भेज दो। पुराने लोन पे पुराने रूल्स ही चलेंगे।",
          [E("Ghar ke kisan ko *bhejo*")], pops=[P("kisan", "deciduous_tree", "GHAR KE KISAN", "green"), P("bhej", "arrow_right", "VIDEO BHEJO", "gold")]),
        S("To jaldi se yaad karo: SMS 500 se upar, fraud 5 din me report, OTP kisi ko nahi, ITR revise 31 December tak free, aur discount ka *30 din* wala rule.",
          "तो जल्दी से याद करो: एस एम एस पाँच सौ से ऊपर, फ़्रॉड पाँच दिन में रिपोर्ट, ओ टी पी किसी को नहीं, आई टी आर रिवाइज़ इकतीस दिसंबर तक फ़्री, और डिस्काउंट का तीस दिन वाला रूल।",
          [{"at": 0, "type": "roadmap", "heading": "Jaldi *recap*", "items": [
              {"w": "01", "t": "SMS > ₹500", "d": "Chhote kharche app me"}, {"w": "02", "t": "Fraud: 5 din", "d": "OTP kisi ko nahi"},
              {"w": "03", "t": "ITR revise", "d": "31 Dec tak free"}, {"w": "04", "t": "Discount", "d": "30 din ka lowest"}]}], min=7),
    ]
    sc += quiz(5, [
        ("Pehla sawaal. 1 January 2027 se kitne rupaye se upar ke transaction pe bank SMS zaroori hai?", "पहला सवाल। एक जनवरी दो हज़ार सत्ताईस से कितने रुपये से ऊपर के ट्रांज़ैक्शन पे बैंक एस एम एस ज़रूरी है?",
         "Jawab: *500 rupaye* se upar.", "जवाब: पाँच सौ रुपये से ऊपर।", "SMS *kab* zaroori?", ["A · > ₹500", "B · > ₹5,000"], 0),
        ("Doosra. Bahar wale ke fraud me zero loss ke liye kitne din me bank ko batana hai?", "दूसरा। बाहर वाले के फ़्रॉड में ज़ीरो लॉस के लिए कितने दिन में बैंक को बताना है?",
         "Jawab: *5 din* ke andar.", "जवाब: पाँच दिन के अंदर।", "Fraud report *kitne din*?", ["A · 30 din", "B · 5 din"], 1),
        ("Teesra. ITR free me revise karne ki aakhri tareekh?", "तीसरा। आई टी आर फ़्री में रिवाइज़ करने की आख़िरी तारीख़?",
         "Jawab: *31 December*. Uske baad fees.", "जवाब: इकतीस दिसंबर। उसके बाद फ़ीस।", "Free revise *kab tak*?", ["A · 31 Dec", "B · 31 Mar"], 0)])
    sc += outro("Ek line yaad rakho. Naya rule tabhi kaam ka, jab aapko *pata* ho.",
                "एक लाइन याद रखो। नया रूल तभी काम का, जब आपको पता हो।",
                T(("Ek line yaad rakho", "thin"), ("Rule tabhi kaam ka,", "big"), ("Jab *pata* ho", "big")),
                "Kal ki video: 2027 ke 7 money rules, jo pura saal kaam aayenge. Subscribe kar lo.",
                "कल की वीडियो: दो हज़ार सत्ताईस के सात मनी रूल्स, जो पूरा साल काम आएँगे। सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("2027 ke *7 money rules*", "big"), ("Subscribe", "thin")))
    yt = {"title": "1 January 2027 Se Naye Rules: Bank SMS, Fraud, WhatsApp SIM, ITR Revise Fees (Hindi)",
          "description": desc("1 January 2027 se kya badal raha hai: bank SMS sirf ₹500 se upar zaroori, fraud me 5 din me report to zero liability, "
                              "chhote fraud pe 85% ya ₹25,000 muavza, mis-selling ban, recovery agent 8 AM-7 PM, WhatsApp/Telegram SIM binding, "
                              "online discount ka 30-din rule, ITR revise 31 Dec tak free (baad me ₹1,000/₹5,000), Kisan Credit Card 6 saal.\n\n"
                              "Sources: RBI directions 2026 (via bharatsamachar.com explainer, 21 Dec 2026), dailypioneer.com (17 Dec 2026). "
                              "Apne bank aur official portal se zaroor confirm karein.", "RULES", "#NewRules2027 #BankRules #ITR"),
          "tags": ["new rules from 1 january 2027", "1 january 2027 new rules", "rbi new rules 2027", "bank sms alert rule", "itr revise last date",
                   "whatsapp sim binding", "upi new rules", "kisan credit card new rules", "money rules hindi", "naye niyam 2027", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "1 Jan 2027|Se Naye|Rules!", "small": "Bank · WhatsApp · ITR", "tag": "NEW RULES"},
                     {"variant": 2, "big": "31 Dec Se|Pehle Ye|Kaam Karo", "small": "ITR revise free", "tag": "DEADLINE"},
                     {"variant": 3, "big": "Bank SMS|Band?", "small": "₹500 ka naya rule", "tag": "RBI RULE"}]}
    return {}, sc, yt, "Naye Rules 2027", "7 Money Rules"

# ------------------------------------------------------------------ Video 12: 2027 ke 7 money rules
# Facts (checked 29 Dec 2026): bajajfinservmarkets.in credit card interest page: India cards ~3-4% per month (~36-48% a year), e.g. SBI Card
# 3.35-3.5%/month (40.2-42%), Kotak 3.5-3.75% (42-45%); paying only minimum due -> interest on unpaid part, and carrying any balance loses the
# interest-free period (interest from transaction date on all purchases). 2026 examples from earlier videos: Nifty -15.56% (2 Jan peak to
# 8 Oct low, marketcalls.in); gold ~Rs 1.81 lakh -> ~1.18 lakh (Business Today 11 Dec 2026). RBI 2027 fraud rule: report within 5 days.
# National cyber crime helpline 1930 / cybercrime.gov.in. Thumb rules (emergency fund 3-6 months, term cover 10-15x income) said as thumb rules.
def money12():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("2026 ne sabko ek baat sikhaayi. Share market *15 percent* se zyada gira, aur \"safe\" sona bhi peak se lagbhag 35 percent neeche aaya.",
          "दो हज़ार छब्बीस ने सबको एक बात सिखाई। शेयर मार्केट पंद्रह परसेंट से ज़्यादा गिरा, और \"सेफ़\" सोना भी पीक से लगभग पैंतीस परसेंट नीचे आया।",
          [E("2026: *sabak* ka saal", "red")], min=5, chapter=ch(0, "Intro"),
          pops=[P("share", "chart_down", "NIFTY -15.6%", "red"), P("sona", "chart_down", "SONA ~-35%", "red", big=True)]),
        S("To 2027 me paisa kaise sambhalein? Aaj *7 money rules*. Simple, aur har salary wale ke kaam ke.",
          "तो दो हज़ार सत्ताईस में पैसा कैसे संभालें? आज सात मनी रूल्स। सिंपल, और हर सैलरी वाले के काम के।",
          [{"at": 0, "type": "roadmap", "heading": "2027 ke *7 rules*", "items": [
              {"w": "01 · 02", "t": "Pehle bachat + emergency fund", "d": "Neev"}, {"w": "03 · 04", "t": "Credit card + insurance", "d": "Suraksha"},
              {"w": "05 · 06", "t": "Baant ke rakho + scam se bacho", "d": "Risk"}, {"w": "07", "t": "Har saal review", "d": "Badhte raho"}]}], min=7),
        S("Koi stock tip nahi, koi product bechna nahi. Sirf aadatein. Video kaam ki lage to *subscribe* kar lo.",
          "कोई स्टॉक टिप नहीं, कोई प्रोडक्ट बेचना नहीं। सिर्फ़ आदतें। वीडियो काम की लगे तो सब्सक्राइब कर लो।",
          [E("Sirf *aadatein*")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("aadatein", "seedling", "AADATEIN", "green"), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # rule 1
        S("Rule ek: *pehle khud ko pay karo*. Salary aate hi pehle bachat alag, phir kharcha.",
          "रूल एक: पहले ख़ुद को पे करो। सैलरी आते ही पहले बचत अलग, फिर ख़र्चा।",
          [C(1, "Rule 1: Pehle Bachat"), E("*Pehle* bachat, phir kharcha", at=0.3)], chapter=ch(1, "Rule 1: Pehle Bachat"),
          pops=[P("pehle", "trophy", "PEHLE KHUD KO PAY", "gold", big=True), P("bachat", "money_bag", "BACHAT ALAG", "green")]),
        S("Zyada tar log ulta karte hain. Mahine bhar kharcha, aur jo *bacha*, wo bachat. Aksar kuch bachta hi nahi.",
          "ज़्यादा तर लोग उल्टा करते हैं। महीने भर ख़र्चा, और जो बचा, वो बचत। अक्सर कुछ बचता ही नहीं।",
          [E("Ulta tareeka = *zero* bachat", "red")], pops=[P("ulta", "spiral", "ULTA TAREEKA", "red"), P("bacha", "cross", "KUCH NAHI BACHA", "red")]),
        S("Tareeka: salary wale din hi *auto debit* set karo. SIP ho ya RD, paisa khud kat jaye. Jo dikhega nahi, wo kharch nahi hoga.",
          "तरीक़ा: सैलरी वाले दिन ही ऑटो डेबिट सेट करो। एस आई पी हो या आर डी, पैसा ख़ुद कट जाए। जो दिखेगा नहीं, वो ख़र्च नहीं होगा।",
          [E("*Auto debit* = auto bachat")], pops=[P("auto", "calendar", "SALARY DAY AUTO DEBIT", "blue", big=True), P("dikhega", "eyes", "NAHI DIKHA = NAHI KHARCHA", "green")]),
        # rule 2
        S("Rule do: *emergency fund*. Teen se chhe mahine ka zaroori kharcha, alag aur aasani se nikalne wali jagah.",
          "रूल दो: इमरजेंसी फ़ंड। तीन से छह महीने का ज़रूरी ख़र्चा, अलग और आसानी से निकलने वाली जगह।",
          [C(2, "Rule 2: Emergency Fund"), E("*3-6 mahine* ka kharcha", at=0.3)], chapter=ch(2, "Rule 2: Emergency Fund"),
          pops=[P("emergency", "police_car_light", "EMERGENCY FUND", "red", big=True), P("teen", "calendar", "3-6 MAHINE", "blue")]),
        S("Kyu? Kyunki naukri jaana, bimari, ya ghar ki marammat, ye *bata ke* nahi aate.",
          "क्यों? क्योंकि नौकरी जाना, बीमारी, या घर की मरम्मत, ये बता के नहीं आते।",
          [E("Musibat *bata ke* nahi aati")], pops=[P("naukri", "identification_card", "NAUKRI GAYI", "red"), P("bimari", "warning", "BIMARI", "red"), P("marammat", "brick", "MARAMMAT", "gold")]),
        S("Aur 2026 me humne dekha. Jinke paas ye fund nahi tha, unhe girawat me SIP *todni* padi, ya loan lena pada.",
          "और दो हज़ार छब्बीस में हमने देखा। जिनके पास ये फ़ंड नहीं था, उन्हें गिरावट में एस आई पी तोड़नी पड़ी, या लोन लेना पड़ा।",
          [E("Fund nahi = SIP *todni* padi", "red")], pops=[P("2026", "calendar", "2026", "blue"), P("todni", "collision", "SIP TODI", "red", big=True)]),
        # rule 3
        S("Rule teen: credit card ka *poora bill* bharo. Sirf minimum due nahi.",
          "रूल तीन: क्रेडिट कार्ड का पूरा बिल भरो। सिर्फ़ मिनिमम ड्यू नहीं।",
          [C(3, "Rule 3: Credit Card"), E("*Poora* bill bharo", at=0.3)], chapter=ch(3, "Rule 3: Credit Card"),
          pops=[P("credit", "identification_card", "CREDIT CARD", "blue"), P("poora", "check", "POORA BILL", "green", big=True), P("minimum", "cross", "SIRF MIN DUE ✗", "red")]),
        S("India me credit card ka byaaj aam taur pe mahine ka *3 se 4 percent* hota hai. Yani saal ka lagbhag 36 se 48 percent.",
          "इंडिया में क्रेडिट कार्ड का ब्याज आम तौर पे महीने का तीन से चार परसेंट होता है। यानी साल का लगभग छत्तीस से अड़तालीस परसेंट।",
          [E("Saal ka *36-48%*", "red")], pops=[P("3", "receipt", "3-4% / MAHINA", "red"), P("36", "fire", "36-48% / SAAL", "red", big=True)]),
        S("Aur jaal ye hai: bill ka thoda bhi baaki raha, to interest-free period *khatam*. Phir byaaj nayi kharidari pe bhi, transaction ke din se.",
          "और जाल ये है: बिल का थोड़ा भी बाक़ी रहा, तो इंटरेस्ट फ़्री पीरियड ख़त्म। फिर ब्याज नई ख़रीदारी पे भी, ट्रांज़ैक्शन के दिन से।",
          [E("Thoda baaki = *free period khatam*", "red")], pops=[P("jaal", "spiral", "MIN DUE KA JAAL", "red"), P("khatam", "hourglass_not_done", "FREE PERIOD ✗", "red", big=True)]),
        S("Socho, koi share market me saal ka 40 percent pakka de, to sab pagal ho jayenge. Card ka byaaj *ulta* aapse itna le raha hai.",
          "सोचो, कोई शेयर मार्केट में साल का चालीस परसेंट पक्का दे, तो सब पागल हो जाएँगे। कार्ड का ब्याज उल्टा आपसे इतना ले रहा है।",
          [E("Card *aapse* le raha ~40%")], pops=[P("40", "thinking_face", "40% PAKKA?", "gold"), P("ulta", "money_with_wings", "AAPSE LE RAHA", "red", big=True)]),
        # rule 4
        S("Rule chaar: investment se pehle *insurance*. Term insurance aur health insurance.",
          "रूल चार: इन्वेस्टमेंट से पहले इंश्योरेंस। टर्म इंश्योरेंस और हेल्थ इंश्योरेंस।",
          [C(4, "Rule 4: Insurance Pehle"), E("Pehle *insurance*", at=0.3)], chapter=ch(4, "Rule 4: Insurance Pehle"),
          pops=[P("insurance", "shield", "INSURANCE PEHLE", "green", big=True), P("term", "shield", "TERM", "blue"), P("health", "shield", "HEALTH", "blue")]),
        S("Ek aam thumb rule: term cover saalana income ka *10 se 15 guna*. Aur sirf office wale health cover pe poora bharosa mat karo, naukri badli to wo bhi gaya.",
          "एक आम थम्ब रूल: टर्म कवर सालाना इनकम का दस से पंद्रह गुना। और सिर्फ़ ऑफ़िस वाले हेल्थ कवर पे पूरा भरोसा मत करो, नौकरी बदली तो वो भी गया।",
          [E("Thumb rule: *10-15x* income")], pops=[P("thumb", "light_bulb", "THUMB RULE", "gold"), P("10", "shield", "10-15x INCOME", "green", big=True), P("office", "classical_building", "SIRF OFFICE COVER?", "red")]),
        S("Aur insurance ko *investment* mat samjho. Bima suraksha ke liye, bachat alag. Dono ko milaane se aksar dono kamzor hote hain.",
          "और इंश्योरेंस को इन्वेस्टमेंट मत समझो। बीमा सुरक्षा के लिए, बचत अलग। दोनों को मिलाने से अक्सर दोनों कमज़ोर होते हैं।",
          [E("Bima ≠ *investment*")], pops=[P("investment", "cross", "BIMA ≠ INVESTMENT", "red"), P("suraksha", "shield", "BIMA = SURAKSHA", "green")]),
        # rule 5
        S("Rule paanch: *baant ke rakho*. 2026 ne dikhaya, share bhi girta hai, sona bhi girta hai.",
          "रूल पाँच: बाँट के रखो। दो हज़ार छब्बीस ने दिखाया, शेयर भी गिरता है, सोना भी गिरता है।",
          [C(5, "Rule 5: Baant Ke Rakho"), E("*Baant* ke rakho", at=0.3)], chapter=ch(5, "Rule 5: Baant Ke Rakho"),
          pops=[P("baant", "puzzle_piece", "BAANT KE RAKHO", "gold", big=True), P("share", "chart_down", "SHARE ↓", "red"), P("sona", "chart_down", "SONA ↓", "red")]),
        S("Isliye thoda FD ya safe jagah, thoda equity, thoda sona. Kitna kahan, ye aapki *umar* aur goal pe depend karta hai.",
          "इसलिए थोड़ा एफ़ डी या सेफ़ जगह, थोड़ा इक्विटी, थोड़ा सोना। कितना कहाँ, ये आपकी उमर और गोल पे डिपेंड करता है।",
          [E("Umar + goal = *mix*")], pops=[P("fd", "bank", "FD", "blue"), P("equity", "chart_up", "EQUITY", "green"), P("sona", "trophy", "SONA", "gold"), P("umar", "person", "UMAR + GOAL", "blue")]),
        S("Ek tokri me saare ande mat rakho. Tokri giri, to sab *toot* jayenge.",
          "एक टोकरी में सारे अंडे मत रखो। टोकरी गिरी, तो सब टूट जाएँगे।",
          [E("Ek tokri, *saare ande*?", "red")], pops=[P("tokri", "shopping_cart", "EK TOKRI ✗", "red"), P("toot", "collision", "SAB TOOTA", "red", big=True)]),
        # rule 6
        S("Rule chhe: *scam* se bacho. 2027 me naye rules aa rahe hain, par sabse badi suraksha aap khud ho.",
          "रूल छह: स्कैम से बचो। दो हज़ार सत्ताईस में नए रूल्स आ रहे हैं, पर सबसे बड़ी सुरक्षा आप ख़ुद हो।",
          [C(6, "Rule 6: Scam Se Bacho"), E("*Scam* se bacho", "red", at=0.3)], chapter=ch(6, "Rule 6: Scam Se Bacho"),
          pops=[P("scam", "police_car_light", "SCAM ALERT", "red", big=True), P("khud", "shield", "AAP KHUD", "green")]),
        S("OTP aur PIN kisi ko nahi. \"Pakka double paisa\" ya \"guaranteed return\" bole, to samajh lo *khatra* hai.",
          "ओ टी पी और पिन किसी को नहीं। \"पक्का डबल पैसा\" या \"गारंटीड रिटर्न\" बोले, तो समझ लो ख़तरा है।",
          [E("Guaranteed return = *khatra*", "red")], pops=[P("otp", "locked", "OTP KISI KO NAHI", "green"), P("double", "money_with_wings", "DOUBLE PAISA?", "red"), P("khatra", "warning", "KHATRA", "red", big=True)]),
        S("Fraud ho gaya, to der mat karo. *1930* cyber helpline pe call karo, aur bank ko 5 din ke andar batao.",
          "फ़्रॉड हो गया, तो देर मत करो। उन्नीस सौ तीस साइबर हेल्पलाइन पे कॉल करो, और बैंक को पाँच दिन के अंदर बताओ।",
          [E("Helpline *1930*")], pops=[P("1930", "mobile_phone", "CYBER HELPLINE 1930", "red", big=True), P("5", "alarm_clock", "BANK: 5 DIN", "gold")]),
        # rule 7
        S("Rule saat: har saal *review*. Salary badhi, to SIP bhi badhao.",
          "रूल सात: हर साल रिव्यू। सैलरी बढ़ी, तो एस आई पी भी बढ़ाओ।",
          [C(7, "Rule 7: Har Saal Review"), E("Har saal *review*", at=0.3)], chapter=ch(7, "Rule 7: Har Saal Review"),
          pops=[P("review", "clipboard", "SAALANA REVIEW", "blue", big=True), P("sip", "chart_up", "SIP STEP-UP", "green")]),
        S("Saal me ek din fix karo. Jaise 1 January. Bachat kitni, karza kitna, insurance chalu hai ya nahi, goal *kitna* paas aaya.",
          "साल में एक दिन फ़िक्स करो। जैसे एक जनवरी। बचत कितनी, क़र्ज़ा कितना, इंश्योरेंस चालू है या नहीं, गोल कितना पास आया।",
          [{"at": 0, "type": "roadmap", "heading": "1 Jan *checklist*", "items": [
              {"w": "01", "t": "Bachat kitni?", "d": "Pichhle saal se"}, {"w": "02", "t": "Karza kitna?", "d": "Card, loan"},
              {"w": "03", "t": "Insurance chalu?", "d": "Term + health"}, {"w": "04", "t": "Goal kitna paas?", "d": "Plan update"}]}], min=7),
        S("Aur review ka matlab roz portfolio dekhna nahi. Roz dekhoge, to roz *darr* lagega.",
          "और रिव्यू का मतलब रोज़ पोर्टफ़ोलियो देखना नहीं। रोज़ देखोगे, तो रोज़ डर लगेगा।",
          [E("Roz dekhna = roz *darr*")], pops=[P("roz", "eyes", "ROZ PORTFOLIO?", "red"), P("darr", "face_screaming_in_fear", "ROZ DARR", "red", big=True)]),
    ]
    sc += quiz(8, [
        ("Pehla sawaal. Salary aate hi pehla kaam?", "पहला सवाल। सैलरी आते ही पहला काम?",
         "Jawab: *bachat* alag karna. Pehle khud ko pay karo.", "जवाब: बचत अलग करना। पहले ख़ुद को पे करो।",
         "Salary ka *pehla* kaam?", ["A · Shopping", "B · Bachat alag"], 1),
        ("Doosra. Credit card ka sirf minimum due bharne se kya hota hai?", "दूसरा। क्रेडिट कार्ड का सिर्फ़ मिनिमम ड्यू भरने से क्या होता है?",
         "Jawab: *byaaj* lagta hai, saal ka lagbhag 36 se 48 percent tak.", "जवाब: ब्याज लगता है, साल का लगभग छत्तीस से अड़तालीस परसेंट तक।",
         "Sirf *min due*?", ["A · Koi byaaj nahi", "B · Bhaari byaaj"], 1),
        ("Teesra. Cyber fraud ki helpline number?", "तीसरा। साइबर फ़्रॉड की हेल्पलाइन नंबर?",
         "Jawab: *1930*.", "जवाब: उन्नीस सौ तीस।", "Cyber *helpline*?", ["A · 1930", "B · 100"], 0)])
    sc += outro("Ek line yaad rakho. Paisa kamaana ek hunar hai, *sambhalna* doosra.",
                "एक लाइन याद रखो। पैसा कमाना एक हुनर है, संभालना दूसरा।",
                T(("Ek line yaad rakho", "thin"), ("Kamaana ek hunar,", "big"), ("*Sambhalna* doosra", "big")),
                "Kal ki video: salary aate hi ye 5 kaam karo. Subscribe kar lo, aur Happy New Year!",
                "कल की वीडियो: सैलरी आते ही ये पाँच काम करो। सब्सक्राइब कर लो, और हैप्पी न्यू ईयर!",
                T(("Kal ki video", "thin"), ("Salary ke *5 kaam*", "big"), ("Happy New Year", "thin")))
    yt = {"title": "2027 Ke 7 Money Rules: Bachat, Credit Card, Insurance, Scam (Hindi) | 2026 Se Seekh",
          "description": desc("2027 me paisa kaise sambhalein: 7 simple money rules. Pehle khud ko pay karo, 3-6 mahine ka emergency fund, credit card ka "
                              "poora bill (byaaj ~36-48% saal), investment se pehle term + health insurance, baant ke rakho (2026 me share aur sona dono gire), "
                              "scam se bacho (helpline 1930), har saal review. Koi tip nahi, sirf aadatein.\n\nSources: Bajaj Finserv Markets credit card "
                              "interest data, marketcalls.in (Nifty 2026), Business Today (gold 2026).", "RULES", "#MoneyRules #PersonalFinance #NewYear2027"),
          "tags": ["money rules 2027", "personal finance hindi", "paisa kaise bachaye", "emergency fund kya hai", "credit card minimum due",
                   "term insurance kitna lena chahiye", "financial planning hindi", "new year money resolution", "cyber fraud helpline 1930", "saving tips hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "2027 Ke|7 Money|Rules", "small": "2026 se seekh · Hindi", "tag": "MONEY RULES"},
                     {"variant": 2, "big": "Credit Card|40% Byaaj?", "small": "Rule 3 · min due ka jaal", "tag": "PAISA"},
                     {"variant": 3, "big": "Naye Saal|Me Ye|7 Kaam", "small": "Bachat · insurance · scam", "tag": "NEW YEAR"}]}
    return {}, sc, yt, "2027 Ke 7 Money Rules", "Salary Ke 5 Kaam"

# ------------------------------------------------------------------ Video 13: salary aate hi ye 5 kaam
# Facts (checked 30 Dec 2026): upstox.com (14 Dec 2026, AMFI Nov 2026): average SIP instalment ~Rs 3,200. bajajfinservmarkets.in: card interest
# ~3-4% a month (~36-48% a year). RBI 2027 fraud rule (report within 5 days, bharatsamachar 21 Dec 2026). Everything else = habits/thumb rules,
# with example salary figures said as "maan lo".
def salary13():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("Mahine ki pehli tareekh. Phone pe message aata hai: *salary credited*. Aur dus din baad sawaal: paisa gaya kahan?",
          "महीने की पहली तारीख़। फ़ोन पे मैसेज आता है: सैलरी क्रेडिटेड। और दस दिन बाद सवाल: पैसा गया कहाँ?",
          [E("Salary aayi, *gayi kahan?*")], min=5, chapter=ch(0, "Intro"),
          pops=[P("salary", "mobile_phone", "SALARY CREDITED", "green", big=True), P("kahan", "question", "GAYA KAHAN?", "red")]),
        S("Agar ye aapki kahani hai, to aaj ki video aapke liye hai. Salary aate hi, pehle *48 ghante* me, ye 5 kaam karo.",
          "अगर ये आपकी कहानी है, तो आज की वीडियो आपके लिए है। सैलरी आते ही, पहले अड़तालीस घंटे में, ये पाँच काम करो।",
          [{"at": 0, "type": "roadmap", "heading": "Salary ke *5 kaam*", "items": [
              {"w": "01", "t": "Bachat pehle kaato", "d": "Auto debit"}, {"w": "02", "t": "Zaroori bill + EMI", "d": "Late fee nahi"},
              {"w": "03", "t": "Card ka poora bill", "d": "Byaaj ka jaal"}, {"w": "04 · 05", "t": "Emergency + kharche ki limit", "d": "Mazaa bhi, hisaab bhi"}]}], min=7),
        S("Naye saal ki shuruaat hai. Isse achha time nahi. Video kaam ki lage to *subscribe* kar lo.",
          "नए साल की शुरुआत है। इससे अच्छा टाइम नहीं। वीडियो काम की लगे तो सब्सक्राइब कर लो।",
          [E("Naya saal, *nayi aadat*")], pops=[P("naye", "sparkles", "NAYA SAAL 2027", "gold"), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1
        S("Kaam ek: *bachat pehle kaato*. Salary aate hi, kharche se pehle.",
          "काम एक: बचत पहले काटो। सैलरी आते ही, ख़र्चे से पहले।",
          [C(1, "Kaam 1: Bachat Pehle"), E("Bachat *pehle*", at=0.3)], chapter=ch(1, "Kaam 1: Bachat Pehle"),
          pops=[P("bachat", "money_bag", "BACHAT PEHLE", "green", big=True)]),
        S("Maan lo salary 30,000 hai. Shuruaat me sirf *10 percent*, yani 3,000. Itna to ho hi sakta hai.",
          "मान लो सैलरी तीस हज़ार है। शुरुआत में सिर्फ़ दस परसेंट, यानी तीन हज़ार। इतना तो हो ही सकता है।",
          [E("Maan lo: ₹30,000 → *₹3,000*")], pops=[P("30", "receipt", "SALARY ₹30,000", "blue"), P("10", "bar_chart", "10% = ₹3,000", "green", big=True)]),
        S("Aur dilchasp baat: India me SIP ki average kist abhi lagbhag *3,200 rupaye* hai. Yani crore log isi range se shuru karte hain.",
          "और दिलचस्प बात: इंडिया में एस आई पी की एवरेज किस्त अभी लगभग तीन हज़ार दो सौ रुपये है। यानी करोड़ों लोग इसी रेंज से शुरू करते हैं।",
          [E("Avg SIP *~₹3,200*")], pops=[P("average", "bar_chart", "AVG SIP ~₹3,200", "gold", big=True), P("crore", "person", "CRORE LOG", "blue")]),
        S("Tareeka: salary ke agle din ka *auto debit*. Haath me aane se pehle hi paisa kat jaye. Phir bhoolna mushkil.",
          "तरीक़ा: सैलरी के अगले दिन का ऑटो डेबिट। हाथ में आने से पहले ही पैसा कट जाए। फिर भूलना मुश्किल।",
          [E("*Auto debit* set karo")], pops=[P("auto", "calendar", "AUTO DEBIT", "blue", big=True), P("kat", "check", "KHUD KAT GAYA", "green")]),
        S("Har saal salary badhe, to bachat ka percent bhi *ek do* point badhao. Dheere dheere, bina dard ke.",
          "हर साल सैलरी बढ़े, तो बचत का परसेंट भी एक दो पॉइंट बढ़ाओ। धीरे धीरे, बिना दर्द के।",
          [E("Salary ↑ = bachat *↑*")], pops=[P("salary", "chart_up", "SALARY ↑", "green"), P("ek", "footprints", "+1-2% HAR SAAL", "gold")]),
        # 2
        S("Kaam do: *zaroori bill aur EMI*. Kiraya, bijli, phone, loan ki kist. Ye pehle hafte me hi.",
          "काम दो: ज़रूरी बिल और ई एम आई। किराया, बिजली, फ़ोन, लोन की किस्त। ये पहले हफ़्ते में ही।",
          [C(2, "Kaam 2: Bill + EMI"), E("Zaroori *bill pehle*", at=0.3)], chapter=ch(2, "Kaam 2: Bill + EMI"),
          pops=[P("zaroori", "receipt", "ZAROORI BILL", "blue", big=True), P("emi", "calendar", "EMI", "red"), P("kiraya", "classical_building", "KIRAYA", "gold")]),
        S("Kyu? Kyunki late fees aur penalty *bina wajah* ka kharcha hai. Aur EMI chhooti, to credit score pe daag.",
          "क्यों? क्योंकि लेट फ़ीस और पेनल्टी बिना वजह का ख़र्चा है। और ई एम आई छूटी, तो क्रेडिट स्कोर पे दाग़।",
          [E("Late fee = *faltu* kharcha", "red")], pops=[P("late", "alarm_clock", "LATE FEE", "red"), P("credit", "chart_down", "CREDIT SCORE ↓", "red", big=True)]),
        S("Sabko ek jagah likh lo. Kaunsa bill kis tareekh ko. Jitne ho sake, *auto pay* pe daal do.",
          "सबको एक जगह लिख लो। कौनसा बिल किस तारीख़ को। जितने हो सके, ऑटो पे पे डाल दो।",
          [E("Ek list, *auto pay*")], pops=[P("likh", "notebook", "BILL LIST", "blue"), P("auto", "check", "AUTO PAY", "green", big=True)]),
        # 3
        S("Kaam teen: *credit card ka poora bill*. Sirf minimum due nahi.",
          "काम तीन: क्रेडिट कार्ड का पूरा बिल। सिर्फ़ मिनिमम ड्यू नहीं।",
          [C(3, "Kaam 3: Card Ka Poora Bill"), E("Card ka *poora* bill", at=0.3)], chapter=ch(3, "Kaam 3: Card Ka Poora Bill"),
          pops=[P("credit", "identification_card", "CREDIT CARD", "blue"), P("poora", "check", "POORA BILL", "green", big=True)]),
        S("Card ka byaaj mahine ka lagbhag *3 se 4 percent*. Saal ka 36 se 48 percent. Koi bachat itna nahi deti, jitna ye le leta hai.",
          "कार्ड का ब्याज महीने का लगभग तीन से चार परसेंट। साल का छत्तीस से अड़तालीस परसेंट। कोई बचत इतना नहीं देती, जितना ये ले लेता है।",
          [E("Byaaj *36-48%* / saal", "red")], pops=[P("3", "receipt", "3-4% / MAHINA", "red"), P("36", "fire", "36-48% / SAAL", "red", big=True)]),
        S("Agar card ka bill itna bada ho gaya ki ek baar me nahi bhar sakte, to pehla kaam: card *rok do*. Naya kharcha band, purana dheere dheere khatam.",
          "अगर कार्ड का बिल इतना बड़ा हो गया कि एक बार में नहीं भर सकते, तो पहला काम: कार्ड रोक दो। नया ख़र्चा बंद, पुराना धीरे धीरे ख़त्म।",
          [E("Bada bill? Card *rok do*")], pops=[P("bada", "warning", "BADA BILL", "red"), P("rok", "stop_sign", "CARD ROKO", "red", big=True), P("dheere", "footprints", "DHEERE KHATAM", "green")]),
        # 4
        S("Kaam chaar: *emergency fund* me thoda daalo. Jab tak 3 se 6 mahine ka kharcha jama na ho jaye.",
          "काम चार: इमरजेंसी फ़ंड में थोड़ा डालो। जब तक तीन से छह महीने का ख़र्चा जमा न हो जाए।",
          [C(4, "Kaam 4: Emergency Fund"), E("*Emergency fund* top-up", at=0.3)], chapter=ch(4, "Kaam 4: Emergency Fund"),
          pops=[P("emergency", "police_car_light", "EMERGENCY FUND", "red", big=True), P("3", "calendar", "3-6 MAHINE", "blue")]),
        S("Maan lo mahine ka zaroori kharcha 20,000 hai. To target 60,000 se 1,20,000. Ek mahine me nahi, *thoda thoda* karke.",
          "मान लो महीने का ज़रूरी ख़र्चा बीस हज़ार है। तो टारगेट साठ हज़ार से एक लाख बीस हज़ार। एक महीने में नहीं, थोड़ा थोड़ा करके।",
          [E("Maan lo: target *₹60K – 1.2L*")], pops=[P("20", "receipt", "KHARCHA ₹20,000", "blue"), P("60", "bullseye", "TARGET ₹60K-1.2L", "gold", big=True), P("thoda", "footprints", "THODA THODA", "green")]),
        S("Aur ye paisa share market me nahi, aisi jagah jahan se *turant* nikal sako. Jaise savings account ya FD.",
          "और ये पैसा शेयर मार्केट में नहीं, ऐसी जगह जहाँ से तुरंत निकाल सको। जैसे सेविंग्स अकाउंट या एफ़ डी।",
          [E("*Turant* nikalne wali jagah")], pops=[P("share", "cross", "SHARE MARKET ✗", "red", strike=True), P("turant", "bank", "SAVINGS / FD", "green", big=True)]),
        # 5
        S("Kaam paanch: *kharche ki limit* tay karo. Mazaa bhi zaroori hai, par hisaab ke saath.",
          "काम पाँच: ख़र्चे की लिमिट तय करो। मज़ा भी ज़रूरी है, पर हिसाब के साथ।",
          [C(5, "Kaam 5: Kharche Ki Limit"), E("Mazaa, *hisaab ke saath*", at=0.3)], chapter=ch(5, "Kaam 5: Kharche Ki Limit"),
          pops=[P("limit", "straight_ruler", "KHARCHE KI LIMIT", "gold", big=True), P("mazaa", "sparkles", "MAZAA BHI", "green")]),
        S("Ek simple tareeka: bachat aur bill ke baad jo bacha, uska ek hissa *alag account* ya wallet me daal do. Bas wahi kharch karo.",
          "एक सिंपल तरीक़ा: बचत और बिल के बाद जो बचा, उसका एक हिस्सा अलग अकाउंट या वॉलेट में डाल दो। बस वही ख़र्च करो।",
          [E("Kharche ka *alag wallet*")], pops=[P("alag", "money_bag", "KHARCHA WALLET", "blue", big=True), P("bas", "check", "BAS WAHI", "green")]),
        S("Aur dhyan rakho: jab salary badhti hai, to kharche bhi chupke se badh jaate hain. Naya phone, bada order. Isko *lifestyle inflation* kehte hain.",
          "और ध्यान रखो: जब सैलरी बढ़ती है, तो ख़र्चे भी चुपके से बढ़ जाते हैं। नया फ़ोन, बड़ा ऑर्डर। इसको लाइफ़स्टाइल इन्फ़्लेशन कहते हैं।",
          [E("*Lifestyle inflation*", "red")], pops=[P("salary", "chart_up", "SALARY ↑", "green"), P("kharche", "shopping_cart", "KHARCHE ↑", "red"), P("lifestyle", "warning", "LIFESTYLE INFLATION", "red", big=True)]),
        S("Aur chhote UPI kharche ka SMS ab har bank nahi bhejega. To hafte me ek baar *app* me hisaab dekh lo.",
          "और छोटे यू पी आई ख़र्चे का एस एम एस अब हर बैंक नहीं भेजेगा। तो हफ़्ते में एक बार ऐप में हिसाब देख लो।",
          [E("Hafte me ek baar *app* check")], pops=[P("upi", "mobile_phone", "CHHOTE UPI", "blue"), P("app", "eyes", "HAFTE ME CHECK", "gold", big=True)]),
        S("Jaldi recap: bachat pehle, bill aur EMI, card ka poora bill, emergency fund, aur kharche ki *limit*.",
          "जल्दी रीकैप: बचत पहले, बिल और ई एम आई, कार्ड का पूरा बिल, इमरजेंसी फ़ंड, और ख़र्चे की लिमिट।",
          [{"at": 0, "type": "roadmap", "heading": "Jaldi *recap*", "items": [
              {"w": "01", "t": "Bachat pehle", "d": "Auto debit"}, {"w": "02", "t": "Bill + EMI", "d": "Auto pay"},
              {"w": "03", "t": "Card poora", "d": "Min due nahi"}, {"w": "04 · 05", "t": "Emergency + limit", "d": "Hisaab se mazaa"}]}], min=7),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. Salary aate hi sabse pehle kya kaatna hai?", "पहला सवाल। सैलरी आते ही सबसे पहले क्या काटना है?",
         "Jawab: *bachat*. Kharche se pehle.", "जवाब: बचत। ख़र्चे से पहले।", "Sabse *pehle*?", ["A · Bachat", "B · Shopping"], 0),
        ("Doosra. Emergency fund kahan rakhna theek hai?", "दूसरा। इमरजेंसी फ़ंड कहाँ रखना ठीक है?",
         "Jawab: aisi jagah jahan se *turant* nikle, jaise savings ya FD.", "जवाब: ऐसी जगह जहाँ से तुरंत निकले, जैसे सेविंग्स या एफ़ डी।",
         "Emergency fund *kahan*?", ["A · Savings / FD", "B · Share market"], 0),
        ("Teesra. Salary badhne ke saath kharche chupke se badh jayein, ise kya kehte hain?", "तीसरा। सैलरी बढ़ने के साथ ख़र्चे चुपके से बढ़ जाएँ, इसे क्या कहते हैं?",
         "Jawab: *lifestyle inflation*.", "जवाब: लाइफ़स्टाइल इन्फ़्लेशन।", "Iska *naam*?", ["A · Lifestyle inflation", "B · Bonus"], 0)])
    sc += outro("Ek line yaad rakho. Salary aapke account me aati hai, par *rukti* tab hai jab aap plan karte ho.",
                "एक लाइन याद रखो। सैलरी आपके अकाउंट में आती है, पर रुकती तब है जब आप प्लान करते हो।",
                T(("Ek line yaad rakho", "thin"), ("Salary aati hai,", "big"), ("Plan se *rukti* hai", "big")),
                "Kal ki video: paper trading. Bina paisa lagaye trading kaise seekhein? Subscribe kar lo.",
                "कल की वीडियो: पेपर ट्रेडिंग। बिना पैसा लगाए ट्रेडिंग कैसे सीखें? सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("*Paper trading*", "big"), ("Subscribe", "thin")))
    yt = {"title": "Salary Aate Hi Ye 5 Kaam Karo | Salary Kaise Manage Karein (Hindi) 2027",
          "description": desc("Salary aate hi pehle 48 ghante me 5 kaam: bachat pehle (auto debit), zaroori bill aur EMI, credit card ka poora bill "
                              "(byaaj ~36-48% saal), emergency fund (3-6 mahine), aur kharche ki limit + lifestyle inflation se bacho. Koi tip nahi, sirf aadatein.\n\n"
                              "Sources: AMFI Nov 2026 SIP data (Upstox), Bajaj Finserv Markets credit card interest data.", "SALARY", "#Salary #MoneyManagement #Bachat"),
          "tags": ["salary kaise manage kare", "salary aate hi kya kare", "salary management hindi", "paise kaise bachaye", "budget kaise banaye",
                   "emergency fund", "credit card bill", "lifestyle inflation", "saving tips hindi", "personal finance hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "Salary Aate|Hi Ye|5 Kaam", "small": "Salary management · Hindi", "tag": "SALARY"},
                     {"variant": 2, "big": "Salary|Gayi|Kahan?", "small": "48 ghante ka plan", "tag": "PAISA"},
                     {"variant": 3, "big": "Pehle Bachat|Phir|Kharcha", "small": "5 simple kaam", "tag": "BACHAT"}]}
    return {}, sc, yt, "Salary Ke 5 Kaam", "Paper Trading"

# ------------------------------------------------------------------ Video 14: paper trading
# Facts (checked 30 Dec 2026): businesstoday.in (14 Nov 2026): 87.7% of F&O traders lost money in FY26 (SEBI). moneylife.in (11 Aug 2026,
# govt Rajya Sabha reply, top-15 brokers): FY26 retail net loss Rs 91,685 cr, average loss Rs 1,16,654, 78.6 lakh traders (from 98.1 lakh).
# morungexpress.com: 88.5% of traders under 30 lost money in FY26 (SEBI study). Rest = method (virtual money practice, journal, rules),
# 1% risk rule from our video 4.
def paper14():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("SEBI ke hisaab se FY 2026 me F&O karne wale *har 10 me se lagbhag 9* logon ko loss hua. Aur average loss, lagbhag 1.17 lakh rupaye.",
          "सेबी के हिसाब से एफ़ वाई दो हज़ार छब्बीस में एफ़ एंड ओ करने वाले हर दस में से लगभग नौ लोगों को लॉस हुआ। और एवरेज लॉस, लगभग एक पॉइंट एक सात लाख रुपये।",
          [E("10 me se *~9* ko loss", "red")], min=5, chapter=ch(0, "Intro"),
          pops=[P("sebi", "classical_building", "SEBI FY26", "blue"), P("10", "chart_down", "87.7% LOSS", "red", big=True), P("average", "money_with_wings", "AVG -₹1.17 LAKH", "red")]),
        S("Zyada tar log seekhne ki *fees* asli paise se bharte hain. Aaj ek tareeka, jisme seekhne ki fees lagbhag zero hai: paper trading.",
          "ज़्यादा तर लोग सीखने की फ़ीस असली पैसे से भरते हैं। आज एक तरीक़ा, जिसमें सीखने की फ़ीस लगभग ज़ीरो है: पेपर ट्रेडिंग।",
          [E("Seekhne ki fees: *zero*")], pops=[P("fees", "receipt", "SEEKHNE KI FEES", "red"), P("paper", "notebook", "PAPER TRADING", "green", big=True)]),
        S("Paper trading kya hai, kaise karein, kitne din, aur iski *kamzori* kya hai. Sab aaj.",
          "पेपर ट्रेडिंग क्या है, कैसे करें, कितने दिन, और इसकी कमज़ोरी क्या है। सब आज।",
          [{"at": 0, "type": "roadmap", "heading": "Aaj *paper trading*", "items": [
              {"w": "01", "t": "Kya hai", "d": "Nakli paisa, asli market"}, {"w": "02", "t": "Kaise karein", "d": "Rules + journal"},
              {"w": "03", "t": "Kitne din", "d": "30 trades ka test"}, {"w": "04 · 05", "t": "Kamzori + asli paisa", "d": "Chhota shuru"}]}], min=7),
        S("Koi tip nahi, koi stock nahi. Sirf seekhne ka tareeka. Kaam ki lage to *subscribe* kar lo.",
          "कोई टिप नहीं, कोई स्टॉक नहीं। सिर्फ़ सीखने का तरीक़ा। काम की लगे तो सब्सक्राइब कर लो।",
          [E("Sirf *seekhne* ka tareeka")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1
        S("Paper trading matlab: market *asli*, paisa nakli. Aap trade lete ho, par sirf likh ke ya practice account me.",
          "पेपर ट्रेडिंग मतलब: मार्केट असली, पैसा नक़ली। आप ट्रेड लेते हो, पर सिर्फ़ लिख के या प्रैक्टिस अकाउंट में।",
          [C(1, "Paper Trading Kya Hai"), E("Market asli, *paisa nakli*", at=0.3)], chapter=ch(1, "Paper Trading Kya Hai"),
          pops=[P("asli", "bar_chart", "ASLI MARKET", "blue"), P("nakli", "money_bag", "NAKLI PAISA", "gold", big=True)]),
        S("Cricket jaisa socho. Match se pehle *nets* me practice. Wahan out hue, to score card pe kuch nahi likha jaata.",
          "क्रिकेट जैसा सोचो। मैच से पहले नेट्स में प्रैक्टिस। वहाँ आउट हुए, तो स्कोर कार्ड पे कुछ नहीं लिखा जाता।",
          [E("Match se pehle *nets*")], pops=[P("cricket", "cricket_game", "CRICKET", "green"), P("nets", "bullseye", "NETS PRACTICE", "gold", big=True)]),
        S("Kai charting platforms me paper trading ka feature hota hai. Aur nahi bhi ho, to ek *notebook* kaafi hai.",
          "कई चार्टिंग प्लैटफ़ॉर्म्स में पेपर ट्रेडिंग का फ़ीचर होता है। और नहीं भी हो, तो एक नोटबुक काफ़ी है।",
          [E("App ya *notebook*")], pops=[P("charting", "bar_chart", "PRACTICE ACCOUNT", "blue"), P("notebook", "notebook", "YA NOTEBOOK", "gold", big=True)]),
        S("Paper trading ka maksad paisa kamaana nahi. Maksad hai *process* seekhna: entry, stop loss, target, aur apni galtiyan.",
          "पेपर ट्रेडिंग का मक़सद पैसा कमाना नहीं। मक़सद है प्रोसेस सीखना: एंट्री, स्टॉप लॉस, टारगेट, और अपनी ग़लतियाँ।",
          [E("Maksad: *process*")], pops=[P("maksad", "cross", "PAISA KAMAANA ✗", "red", strike=True), P("process", "puzzle_piece", "PROCESS SEEKHO", "green", big=True)]),
        # 2
        S("Ab kaise karein. Step ek: apna *capital* tay karo, jitna aap asli me laga sakte ho. Maan lo 50,000.",
          "अब कैसे करें। स्टेप एक: अपना कैपिटल तय करो, जितना आप असली में लगा सकते हो। मान लो पचास हज़ार।",
          [C(2, "Kaise Karein"), E("Maan lo: *₹50,000*", at=0.3)], chapter=ch(2, "Kaise Karein"),
          pops=[P("capital", "money_bag", "CAPITAL", "gold"), P("50", "receipt", "MAAN LO ₹50,000", "blue", big=True)]),
        S("Nakli 10 lakh se mat khelo. Kyunki 10 lakh pe jo trade aasaan lagta hai, wo 50,000 pe *bilkul alag* lagta hai.",
          "नक़ली दस लाख से मत खेलो। क्योंकि दस लाख पे जो ट्रेड आसान लगता है, वो पचास हज़ार पे बिल्कुल अलग लगता है।",
          [E("Nakli 10 lakh *nahi*", "red")], pops=[P("10", "cross", "NAKLI ₹10 LAKH ✗", "red", strike=True), P("alag", "balance_scale", "ASLI JAISA RAKHO", "green")]),
        S("Step do: *risk rule*. Ek trade me capital ka 1 percent se zyada risk nahi. 50,000 pe matlab 500 rupaye. Video four yaad hai?",
          "स्टेप दो: रिस्क रूल। एक ट्रेड में कैपिटल का एक परसेंट से ज़्यादा रिस्क नहीं। पचास हज़ार पे मतलब पाँच सौ रुपये। वीडियो फ़ोर याद है?",
          [E("Risk: *1%* = ₹500")], pops=[P("risk", "shield", "1% RISK RULE", "green", big=True), P("500", "receipt", "₹500 MAX", "gold"), P("video", "video_camera", "VIDEO 4", "blue")]),
        S("Step teen: trade lene se *pehle* likho. Kyu le raha hoon, entry kahan, stop loss kahan, target kahan.",
          "स्टेप तीन: ट्रेड लेने से पहले लिखो। क्यों ले रहा हूँ, एंट्री कहाँ, स्टॉप लॉस कहाँ, टारगेट कहाँ।",
          [{"at": 0, "type": "roadmap", "heading": "Trade se *pehle* likho", "items": [
              {"w": "01", "t": "Kyu?", "d": "Setup ka naam"}, {"w": "02", "t": "Entry", "d": "Kis price pe"},
              {"w": "03", "t": "Stop loss", "d": "Galat hua to kahan niklunga"}, {"w": "04", "t": "Target", "d": "Kahan profit"}]}], min=7),
        S("Step chaar: trade ke *baad* likho. Kya hua, rule toda ya nahi, aur kaisa mehsoos hua. Isko trading journal kehte hain.",
          "स्टेप चार: ट्रेड के बाद लिखो। क्या हुआ, रूल तोड़ा या नहीं, और कैसा महसूस हुआ। इसको ट्रेडिंग जर्नल कहते हैं।",
          [E("*Trading journal*")], pops=[P("baad", "writing_hand", "BAAD ME LIKHO", "blue"), P("rule", "straight_ruler", "RULE TODA?", "red"), P("journal", "notebook", "TRADING JOURNAL", "gold", big=True)]),
        S("Aur sabse zaroori: paper me bhi *imaandari*. Stop loss hit hua, to loss likho. Mann me \"ye to nahi ginega\" nahi chalega.",
          "और सबसे ज़रूरी: पेपर में भी ईमानदारी। स्टॉप लॉस हिट हुआ, तो लॉस लिखो। मन में \"ये तो नहीं गिनेगा\" नहीं चलेगा।",
          [E("Paper me bhi *imaandari*")], pops=[P("imaandari", "balance_scale", "IMAANDARI", "gold", big=True), P("loss", "chart_down", "LOSS BHI LIKHO", "red")]),
        # 3
        S("Kitne din? Din nahi, *trades* gino. Kam se kam 30 trades, aur ek do mahine.",
          "कितने दिन? दिन नहीं, ट्रेड्स गिनो। कम से कम तीस ट्रेड्स, और एक दो महीने।",
          [C(3, "Kitne Din"), E("Kam se kam *30 trades*", at=0.3)], chapter=ch(3, "Kitne Din"),
          pops=[P("trades", "bar_chart", "TRADES GINO", "blue"), P("30", "hundred_points", "30 TRADES", "gold", big=True)]),
        S("Kyu 30? Kyunki 3 trade me koi bhi *lucky* ho sakta hai. 30 me pata chalta hai ki aapka tareeka sach me chalta hai ya nahi.",
          "क्यों तीस? क्योंकि तीन ट्रेड में कोई भी लकी हो सकता है। तीस में पता चलता है कि आपका तरीक़ा सच में चलता है या नहीं।",
          [E("3 = luck, *30* = sach")], pops=[P("lucky", "sparkles", "3 TRADES = LUCK", "gold"), P("30", "magnifier", "30 = SACH", "green", big=True)]),
        S("30 trades ke baad teen sawaal: jeet kitne percent? Average jeet, average haar se *badi* hai? Aur rule kitni baar toda?",
          "तीस ट्रेड्स के बाद तीन सवाल: जीत कितने परसेंट? एवरेज जीत, एवरेज हार से बड़ी है? और रूल कितनी बार तोड़ा?",
          [E("*3 sawaal* journal se")], pops=[P("jeet", "trophy", "JEET %", "green"), P("badi", "balance_scale", "AVG JEET > AVG HAAR?", "gold"), P("rule", "straight_ruler", "RULE TODE?", "red")]),
        S("Agar paper me hi paisa ghat raha hai, ya rule baar baar toot rahe hain, to asli paisa abhi *mat* lagao. Pehle tareeka theek karo.",
          "अगर पेपर में ही पैसा घट रहा है, या रूल बार बार टूट रहे हैं, तो असली पैसा अभी मत लगाओ। पहले तरीक़ा ठीक करो।",
          [E("Paper me loss = asli *mat*", "red")], pops=[P("ghat", "chart_down", "PAPER ME LOSS", "red"), P("mat", "stop_sign", "ASLI PAISA RUKO", "red", big=True)]),
        # 4
        S("Ab imaandari se *kamzori* bhi. Paper trading me darr aur laalach nahi hota.",
          "अब ईमानदारी से कमज़ोरी भी। पेपर ट्रेडिंग में डर और लालच नहीं होता।",
          [C(4, "Paper Trading Ki Kamzori"), E("Darr aur laalach *nahi*", at=0.3)], chapter=ch(4, "Paper Trading Ki Kamzori"),
          pops=[P("kamzori", "warning", "KAMZORI", "red", big=True), P("darr", "face_screaming_in_fear", "DARR NAHI", "gold")]),
        S("Asli paisa laga, to 500 ka loss bhi *dil* pe lagta hai. Aur wahi darr galat faisle karwata hai. Paper ye nahi sikha sakta.",
          "असली पैसा लगा, तो पाँच सौ का लॉस भी दिल पे लगता है। और वही डर ग़लत फ़ैसले करवाता है। पेपर ये नहीं सिखा सकता।",
          [E("Asli loss *dil* pe")], pops=[P("500", "money_with_wings", "₹500 LOSS", "red"), P("dil", "brain", "DIL PE LAGTA", "red", big=True)]),
        S("Aur asli market me order kabhi kabhi aapke price pe nahi lagta. Thoda upar neeche, aur brokerage aur tax bhi. Paper me ye *chhoot* jaata hai.",
          "और असली मार्केट में ऑर्डर कभी कभी आपके प्राइस पे नहीं लगता। थोड़ा ऊपर नीचे, और ब्रोकरेज और टैक्स भी। पेपर में ये छूट जाता है।",
          [E("Asli me *kharcha* bhi")], pops=[P("order", "receipt", "PRICE UPAR-NEECHE", "gold"), P("brokerage", "receipt", "BROKERAGE + TAX", "red"), P("chhoot", "cross", "PAPER ME MISS", "red")]),
        S("Isliye paper ke results me thoda *kharcha* ghata ke dekho. Agar phir bhi plus hai, tabhi aage badho.",
          "इसलिए पेपर के रिज़ल्ट्स में थोड़ा ख़र्चा घटा के देखो। अगर फिर भी प्लस है, तभी आगे बढ़ो।",
          [E("Kharcha ghata ke *phir* dekho")], pops=[P("kharcha", "receipt", "KHARCHA GHATAO", "gold"), P("plus", "check", "PHIR BHI PLUS?", "green", big=True)]),
        # 5
        S("Paper ke baad asli paisa? Haan, par *chhota*. Socha tha 50,000, to shuru 5,000 se.",
          "पेपर के बाद असली पैसा? हाँ, पर छोटा। सोचा था पचास हज़ार, तो शुरू पाँच हज़ार से।",
          [C(5, "Phir Asli Paisa"), E("*Chhota* shuru", at=0.3)], chapter=ch(5, "Phir Asli Paisa"),
          pops=[P("chhota", "seedling", "CHHOTA SHURU", "green", big=True), P("5", "receipt", "₹50K NAHI, ₹5K", "gold")]),
        S("Wahi rules, wahi journal. Bas ab darr bhi saath hai. Ye *doosri* practice hai.",
          "वही रूल्स, वही जर्नल। बस अब डर भी साथ है। ये दूसरी प्रैक्टिस है।",
          [E("Wahi rules, *wahi journal*")], pops=[P("rules", "straight_ruler", "WAHI RULES", "blue"), P("journal", "notebook", "WAHI JOURNAL", "gold")]),
        S("Aur yaad rakho: SEBI data me 30 saal se kam umar wale traders me bhi lagbhag *88.5 percent* ko loss hua. Jaldi ameer banne ki jaldi, sabse mehngi padti hai.",
          "और याद रखो: सेबी डेटा में तीस साल से कम उमर वाले ट्रेडर्स में भी लगभग साढ़े अठासी परसेंट को लॉस हुआ। जल्दी अमीर बनने की जल्दी, सबसे महँगी पड़ती है।",
          [E("Under 30: *88.5%* loss", "red")], pops=[P("30", "person", "UNDER 30", "blue"), P("88", "chart_down", "88.5% LOSS", "red", big=True), P("jaldi", "dashing_away", "JALDI = MEHNGI", "red")]),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. SEBI ke hisaab se FY 2026 me kitne percent F&O traders ko loss hua?", "पहला सवाल। सेबी के हिसाब से एफ़ वाई दो हज़ार छब्बीस में कितने परसेंट एफ़ एंड ओ ट्रेडर्स को लॉस हुआ?",
         "Jawab: lagbhag *87.7 percent*.", "जवाब: लगभग सत्तासी पॉइंट सात परसेंट।", "F&O *loss* %?", ["A · 87.7%", "B · 27%"], 0),
        ("Doosra. Paper trading kitne trades ke baad parkhein?", "दूसरा। पेपर ट्रेडिंग कितने ट्रेड्स के बाद परखें?",
         "Jawab: kam se kam *30 trades*.", "जवाब: कम से कम तीस ट्रेड्स।", "Kitne *trades*?", ["A · 3", "B · 30+"], 1),
        ("Teesra. Paper trading kya nahi sikha sakti?", "तीसरा। पेपर ट्रेडिंग क्या नहीं सिखा सकती?",
         "Jawab: asli paise ka *darr* aur laalach.", "जवाब: असली पैसे का डर और लालच।", "Paper me kya *nahi*?", ["A · Chart padhna", "B · Asli darr"], 1)])
    sc += outro("Ek line yaad rakho. Galti paper pe karo, *paise* pe nahi.",
                "एक लाइन याद रखो। ग़लती पेपर पे करो, पैसे पे नहीं।",
                T(("Ek line yaad rakho", "thin"), ("Galti paper pe,", "big"), ("*Paise* pe nahi", "big")),
                "Kal ki video: DMart ki kahani. Itna sasta bech ke bhi profit kaise? Subscribe kar lo.",
                "कल की वीडियो: डी मार्ट की कहानी। इतना सस्ता बेच के भी प्रॉफ़िट कैसे? सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("*DMart* ki kahani", "big"), ("Subscribe", "thin")))
    yt = {"title": "Paper Trading Kaise Karein? Bina Paisa Lagaye Trading Seekho (Hindi) | 30 Trades Rule",
          "description": desc("Paper trading Hindi me: asli market, nakli paisa. SEBI FY26 data: 87.7% F&O traders ko loss, average loss ~₹1.17 lakh. "
                              "Is video me: paper trading kya hai, kaise karein (capital, 1% risk, journal), kitne din (30 trades), iski kamzori (darr nahi, "
                              "kharcha nahi), aur asli paisa chhote se kaise shuru karein. Koi tip nahi.\n\nSources: SEBI FY26 study (Business Today 14 Nov 2026), "
                              "govt data (Moneylife 11 Aug 2026), Morung Express.", "PAPER", "#PaperTrading #TradingForBeginners #ShareMarketHindi"),
          "tags": ["paper trading kaise kare", "paper trading hindi", "trading kaise sikhe", "bina paise trading", "trading journal", "f&o loss sebi",
                   "trading for beginners hindi", "virtual trading", "risk management hindi", "share market sikhe", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "Paper|Trading|Kaise?", "small": "Bina paisa lagaye seekho", "tag": "PAPER TRADING"},
                     {"variant": 2, "big": "10 Me Se 9|Ko Loss!", "small": "SEBI FY26 · F&O", "tag": "SEBI DATA"},
                     {"variant": 3, "big": "Galti|Paper Pe|Karo", "small": "30 trades rule", "tag": "TRADING"}]}
    return {}, sc, yt, "Paper Trading", "DMart"

# ------------------------------------------------------------------ Video 15: DMart ki kahani
# Facts (checked 1 Jan 2027): insights.dsij.in (4 May 2026, consolidated FY26 results): revenue from operations Rs 68,820.74 cr (FY25
# Rs 59,358.05 cr, +15.9%), net profit Rs 2,969.86 cr (FY25 Rs 2,707.45 cr, +9.7%). capitalvia.com (10 Nov 2026, standalone FY26): 500 stores
# at 31 Mar 2026 (415 a year before), retail area 20.6 million sq ft, revenue per sq ft Rs 33,422, gross margin 14.3%, EBITDA margin 7.85%,
# days payable 7.2, days inventory 33.2, EDLC-EDLP, conceived 2000 by Radhakishan Damani, first store Powai (Mumbai) 2002, listed 21 Mar 2017
# raising Rs 1,870 cr, mostly owned stores (68 on long lease per management).
def dmart15():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("DMart me jaao, to lagta hai sab kuch *sasta* hai. Aur phir bhi FY 2026 me company ka profit tha lagbhag 2,970 crore rupaye.",
          "डी मार्ट में जाओ, तो लगता है सब कुछ सस्ता है। और फिर भी एफ़ वाई दो हज़ार छब्बीस में कंपनी का प्रॉफ़िट था लगभग दो हज़ार नौ सौ सत्तर करोड़ रुपये।",
          [E("Sasta maal, *₹2,970 cr* profit")], min=5, chapter=ch(0, "Intro"),
          pops=[P("dmart", "shopping_cart", "DMART", "green", big=True), P("sasta", "receipt", "SASTA", "gold"), P("2", "money_bag", "FY26 PROFIT ₹2,970 CR", "green")]),
        S("Sasta bech ke itna *profit* kaise? Iska jawab ek share market wale ke dimaag me hai.",
          "सस्ता बेच के इतना प्रॉफ़िट कैसे? इसका जवाब एक शेयर मार्केट वाले के दिमाग़ में है।",
          [E("Sasta + *profit* = kaise?")], pops=[P("profit", "question", "PROFIT KAISE?", "gold"), P("share", "bar_chart", "SHARE MARKET WALA", "blue")]),
        S("Aaj DMart ki poori kahani. Shuruaat, chaar raaz, aur aapke liye seekh.",
          "आज डी मार्ट की पूरी कहानी। शुरुआत, चार राज़, और आपके लिए सीख।",
          [{"at": 0, "type": "roadmap", "heading": "DMart ki *kahani*", "items": [
              {"w": "01", "t": "Shuruaat", "d": "Damani + Powai 2002"}, {"w": "02 · 03", "t": "4 raaz", "d": "Apni dukaan, jaldi payment"},
              {"w": "04", "t": "Numbers", "d": "500 stores, ₹68,821 cr"}, {"w": "05", "t": "Seekh", "d": "Business aur aapke liye"}]}], min=7),
        S("Ye promotion nahi, aur koi share recommend nahi kar rahe. Sirf business ki kahani. Pasand aaye to *subscribe*.",
          "ये प्रमोशन नहीं, और कोई शेयर रिकमेंड नहीं कर रहे। सिर्फ़ बिज़नेस की कहानी। पसंद आए तो सब्सक्राइब।",
          [E("Sirf *business* story")], pops=[P("promotion", "cross", "NO PROMOTION", "red", strike=True), P("share", "cross", "NO STOCK TIP", "red", strike=True), P("subscribe", "bell", "SUBSCRIBE", "gold")]),
        # 1
        S("Radhakishan Damani. Pehle share market ke bade investor. Safed shirt, kam bolna, aur lambi *soch*.",
          "राधाकिशन दमानी। पहले शेयर मार्केट के बड़े इन्वेस्टर। सफ़ेद शर्ट, कम बोलना, और लंबी सोच।",
          [C(1, "Shuruaat"), E("Radhakishan *Damani*", at=0.3)], chapter=ch(1, "Shuruaat"),
          pops=[P("damani", "person", "R. K. DAMANI", "blue", big=True), P("investor", "bar_chart", "INVESTOR", "gold"), P("soch", "brain", "LAMBI SOCH", "green")]),
        S("Saal 2000 me unhone supermarket ka idea socha. Aur 2002 me Mumbai ke *Powai* me pehla DMart khula.",
          "साल दो हज़ार में उन्होंने सुपरमार्केट का आइडिया सोचा। और दो हज़ार दो में मुंबई के पवई में पहला डी मार्ट खुला।",
          [E("2002: *Powai*, Mumbai")], pops=[P("2000", "light_bulb", "IDEA: 2000", "gold"), P("powai", "convenience_store", "PEHLA STORE: POWAI 2002", "green", big=True)]),
        S("Share market ka ek sabak unhone dukaan me lagaya: *jaldi* mat karo. Pehle model pakka, phir dheere dheere badhao.",
          "शेयर मार्केट का एक सबक उन्होंने दुकान में लगाया: जल्दी मत करो। पहले मॉडल पक्का, फिर धीरे धीरे बढ़ाओ।",
          [E("*Jaldi* mat karo")], pops=[P("sabak", "books", "MARKET KA SABAK", "blue"), P("jaldi", "turtle", "DHEERE DHEERE", "green", big=True)]),
        S("2017 me company share market me list hui, aur IPO se lagbhag *1,870 crore* jutaaye.",
          "दो हज़ार सत्रह में कंपनी शेयर मार्केट में लिस्ट हुई, और आई पी ओ से लगभग एक हज़ार आठ सौ सत्तर करोड़ जुटाए।",
          [E("2017 IPO: *₹1,870 cr*")], pops=[P("2017", "calendar", "MARCH 2017", "blue"), P("1", "rocket", "IPO ₹1,870 CR", "gold", big=True)]),
        # 2 secrets
        S("Ab pehla raaz: *apni dukaan*. Zyada tar stores kiraye pe nahi, company ke apne.",
          "अब पहला राज़: अपनी दुकान। ज़्यादा तर स्टोर्स किराए पे नहीं, कंपनी के अपने।",
          [C(2, "4 Raaz"), E("Raaz 1: *apni dukaan*", at=0.3)], chapter=ch(2, "4 Raaz"),
          pops=[P("raaz", "key", "RAAZ 1", "gold"), P("apni", "classical_building", "APNA STORE", "green", big=True)]),
        S("Socho, do dukaan wale. Ek har mahine *kiraya* bharta hai, jo har saal badhta hai. Doosre ki dukaan apni. Kaun sasta bech sakta hai?",
          "सोचो, दो दुकान वाले। एक हर महीने किराया भरता है, जो हर साल बढ़ता है। दूसरे की दुकान अपनी। कौन सस्ता बेच सकता है?",
          [E("Kiraya *zero* = sasta maal")], pops=[P("kiraya", "receipt", "KIRAYA ↑", "red"), P("apni", "key", "APNI DUKAAN", "green", big=True)]),
        S("Doosra raaz: supplier ko *jaldi paisa*. FY 2026 me DMart ne supplier ko average lagbhag 7 din me payment kiya.",
          "दूसरा राज़: सप्लायर को जल्दी पैसा। एफ़ वाई दो हज़ार छब्बीस में डी मार्ट ने सप्लायर को एवरेज लगभग सात दिन में पेमेंट किया।",
          [E("Raaz 2: *~7 din* me payment")], pops=[P("supplier", "person", "SUPPLIER", "blue"), P("7", "stopwatch", "~7 DIN ME PAYMENT", "green", big=True)]),
        S("Jaldi paisa milta hai, to supplier *discount* deta hai. Wahi discount grahak ko sasta daam ban ke milta hai.",
          "जल्दी पैसा मिलता है, तो सप्लायर डिस्काउंट देता है। वही डिस्काउंट ग्राहक को सस्ता दाम बन के मिलता है।",
          [E("Jaldi payment → *discount*")], pops=[P("discount", "money_bag", "SUPPLIER DISCOUNT", "gold", big=True), P("grahak", "shopping_cart", "GRAHAK KO SASTA", "green")]),
        S("Teesra raaz: *kam kharcha, kam daam*. Isko EDLC aur EDLP kehte hain. Roz kam kharcha, roz kam daam. Fancy sale ka drama nahi.",
          "तीसरा राज़: कम ख़र्चा, कम दाम। इसको ई डी एल सी और ई डी एल पी कहते हैं। रोज़ कम ख़र्चा, रोज़ कम दाम। फ़ैंसी सेल का ड्रामा नहीं।",
          [E("Raaz 3: *roz kam daam*")], pops=[P("kam", "chart_down", "KAM KHARCHA", "green"), P("edlc", "receipt", "EDLC + EDLP", "gold", big=True), P("drama", "cross", "NO SALE DRAMA", "red", strike=True)]),
        S("Chautha raaz: maal *tezi* se bikta hai. Saaman store me average lagbhag 33 din hi rukta hai.",
          "चौथा राज़: माल तेज़ी से बिकता है। सामान स्टोर में एवरेज लगभग तैंतीस दिन ही रुकता है।",
          [E("Raaz 4: *~33 din* me maal bika")], pops=[P("tezi", "dashing_away", "TEZ BIKRI", "green"), P("33", "calendar", "~33 DIN INVENTORY", "blue", big=True)]),
        S("Chaaron ko jodo: kiraya kam, supplier se discount, kharcha kam, maal tez. Margin chhota, par *volume* bahut bada.",
          "चारों को जोड़ो: किराया कम, सप्लायर से डिस्काउंट, ख़र्चा कम, माल तेज़। मार्जिन छोटा, पर वॉल्यूम बहुत बड़ा।",
          [E("Margin chhota, *volume* bada")], pops=[P("margin", "chart_down", "CHHOTA MARGIN", "gold"), P("volume", "bar_chart", "BADA VOLUME", "green", big=True)]),
        # 3 numbers
        S("Ab numbers. March 2026 tak DMart ke *500 stores* the. Ek saal pehle 415.",
          "अब नंबर्स। मार्च दो हज़ार छब्बीस तक डी मार्ट के पाँच सौ स्टोर्स थे। एक साल पहले चार सौ पंद्रह।",
          [C(3, "Numbers"), E("*500* stores", at=0.3)], chapter=ch(3, "Numbers"),
          pops=[P("500", "convenience_store", "500 STORES", "green", big=True), P("415", "calendar", "1 SAAL PEHLE: 415", "blue")]),
        S("FY 2026 me kul revenue lagbhag *68,821 crore*. Pichhle saal se lagbhag 16 percent zyada.",
          "एफ़ वाई दो हज़ार छब्बीस में कुल रेवेन्यू लगभग अड़सठ हज़ार आठ सौ इक्कीस करोड़। पिछले साल से लगभग सोलह परसेंट ज़्यादा।",
          [E("Revenue *₹68,821 cr*")], pops=[P("68", "bar_chart", "REVENUE ₹68,821 CR", "green", big=True), P("16", "chart_up", "+16%", "green")]),
        S("Par profit 2,970 crore. Yani har *100 rupaye* ki bikri pe lagbhag 4 rupaye 30 paise ka munafa.",
          "पर प्रॉफ़िट दो हज़ार नौ सौ सत्तर करोड़। यानी हर सौ रुपये की बिक्री पे लगभग चार रुपये तीस पैसे का मुनाफ़ा।",
          [E("₹100 bikri = *~₹4.30* munafa")], pops=[P("100", "receipt", "₹100 BIKRI", "blue"), P("4", "money_bag", "~₹4.30 MUNAFA", "gold", big=True)]),
        S("Aur har square foot jagah se saal me lagbhag *33,422 rupaye* ki bikri. Chhoti jagah, bhari bheed.",
          "और हर स्क्वेयर फ़ुट जगह से साल में लगभग तैंतीस हज़ार चार सौ बाईस रुपये की बिक्री। छोटी जगह, भारी भीड़।",
          [E("₹33,422 / *sq ft*")], pops=[P("square", "straight_ruler", "PER SQ FT", "blue"), P("33", "bar_chart", "₹33,422 / SAAL", "green", big=True)]),
        S("Aur ab competition bhi tez hai. 10 minute delivery wale apps ke zamaane me DMart ka model bhi *test* pe hai.",
          "और अब कॉम्पिटिशन भी तेज़ है। दस मिनट डिलीवरी वाले ऐप्स के ज़माने में डी मार्ट का मॉडल भी टेस्ट पे है।",
          [E("Model *test* pe")], pops=[P("competition", "racing_car", "COMPETITION", "red"), P("10", "stopwatch", "10 MIN DELIVERY", "red"), P("test", "magnifier", "MODEL TEST PE", "gold", big=True)]),
        # 4 lessons
        S("To seekh kya? Ek: *chhota margin* bhi bada business bana sakta hai, agar kharcha control me ho.",
          "तो सीख क्या? एक: छोटा मार्जिन भी बड़ा बिज़नेस बना सकता है, अगर ख़र्चा कंट्रोल में हो।",
          [C(4, "Seekh"), E("1. Kharcha *control*", at=0.3)], chapter=ch(4, "Seekh"),
          pops=[P("chhota", "seedling", "CHHOTA MARGIN", "green"), P("kharcha", "straight_ruler", "KHARCHA CONTROL", "gold", big=True)]),
        S("Do: *jaldi* mat karo. DMart ne 2002 se 2017 tak, pandrah saal, list hone ka intezaar kiya.",
          "दो: जल्दी मत करो। डी मार्ट ने दो हज़ार दो से दो हज़ार सत्रह तक, पंद्रह साल, लिस्ट होने का इंतज़ार किया।",
          [E("2. *15 saal* ka sabar")], pops=[P("jaldi", "turtle", "JALDI NAHI", "green"), P("pandrah", "hourglass_not_done", "15 SAAL SABAR", "gold", big=True)]),
        S("Teen, aapke liye: jo company achhi lagti hai, zaroori nahi uska share har daam pe achha ho. Business aur *share ka daam*, do alag cheezein hain.",
          "तीन, आपके लिए: जो कंपनी अच्छी लगती है, ज़रूरी नहीं उसका शेयर हर दाम पे अच्छा हो। बिज़नेस और शेयर का दाम, दो अलग चीज़ें हैं।",
          [E("Achha business ≠ *har daam* pe achha share", "red")], pops=[P("company", "classical_building", "ACHHI COMPANY", "green"), P("share", "warning", "SHARE KA DAAM ALAG", "red", big=True)]),
    ]
    sc += quiz(5, [
        ("Pehla sawaal. Pehla DMart kahan khula?", "पहला सवाल। पहला डी मार्ट कहाँ खुला?",
         "Jawab: *Powai*, Mumbai, 2002 me.", "जवाब: पवई, मुंबई, दो हज़ार दो में।", "Pehla *store*?", ["A · Powai", "B · Pune"], 0),
        ("Doosra. DMart supplier ko lagbhag kitne din me payment karta hai?", "दूसरा। डी मार्ट सप्लायर को लगभग कितने दिन में पेमेंट करता है?",
         "Jawab: lagbhag *7 din*. Isi se discount milta hai.", "जवाब: लगभग सात दिन। इसी से डिस्काउंट मिलता है।", "Payment *kitne din*?", ["A · ~7 din", "B · ~90 din"], 0),
        ("Teesra. DMart ke zyada tar stores kaise hain?", "तीसरा। डी मार्ट के ज़्यादा तर स्टोर्स कैसे हैं?",
         "Jawab: company ke *apne*, kiraye ke nahi.", "जवाब: कंपनी के अपने, किराए के नहीं।", "Stores *kaise*?", ["A · Kiraye pe", "B · Apne"], 1)])
    sc += outro("Ek line yaad rakho. Bada business shor se nahi, *kharche ke control* se banta hai.",
                "एक लाइन याद रखो। बड़ा बिज़नेस शोर से नहीं, ख़र्चे के कंट्रोल से बनता है।",
                T(("Ek line yaad rakho", "thin"), ("Shor se nahi,", "big"), ("*Control* se", "big")),
                "Kal ki video: Harshad Mehta. 1992 ka wo scam jisne market badal diya. Subscribe kar lo.",
                "कल की वीडियो: हर्षद मेहता। उन्नीस सौ बानवे का वो स्कैम जिसने मार्केट बदल दिया। सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("*Scam 1992*", "big"), ("Subscribe", "thin")))
    yt = {"title": "DMart Ki Kahani: Sasta Bech Ke ₹2,970 Crore Profit Kaise? | DMart Business Model (Hindi)",
          "description": desc("DMart success story Hindi me: Radhakishan Damani, 2002 me Powai me pehla store, 2017 IPO. 4 raaz: apne stores, supplier "
                              "ko ~7 din me payment, EDLC-EDLP, tez bikri. FY26: 500 stores, revenue ₹68,821 cr, profit ₹2,970 cr. Ye promotion ya stock tip nahi.\n\n"
                              "Sources: DSIJ (FY26 results, 4 May 2026), CapitalVia (10 Nov 2026).", "DMART", "#DMart #BusinessStory #RadhakishanDamani"),
          "tags": ["dmart ki kahani", "dmart business model", "dmart success story hindi", "radhakishan damani", "avenue supermarts",
                   "dmart kaise paisa kamata hai", "business case study hindi", "retail business india", "edlp edlc", "business story hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "Sasta Bech Ke|₹2,970 Cr|Profit?", "small": "DMart ki kahani · Hindi", "tag": "BUSINESS STORY"},
                     {"variant": 2, "big": "DMart Ke|4 Raaz", "small": "Damani ka model", "tag": "DMART"},
                     {"variant": 3, "big": "1 Store Se|500 Stores", "small": "Powai 2002 se 2026", "tag": "RETAIL"}]}
    return {}, sc, yt, "DMart Ki Kahani", "Harshad Mehta"


# ------------------------------------------------------------------ Video 16: Harshad Mehta, Scam 1992
# Facts (checked 1 Jan 2027): en.wikipedia.org/wiki/Harshad_Mehta: born 29 Jul 1954 (Paneli Moti, Gujarat), B.Com 1976, early jobs (New India
# Assurance sales, clerical job at a broking firm), "Big Bull" 1990-91, exposed by Sucheta Dalal in The Times of India on 23 Apr 1992, died
# 31 Dec 2001 aged 47 (Thane, in custody). en.wikipedia.org/wiki/1992_Indian_stock_market_scam: ~Rs 5,000 cr scam (banks lost ~Rs 4,000 cr),
# fake bank receipts in ready-forward deals, ACC ~Rs 200 -> ~Rs 9,000, Sensex fell 4,500 -> 2,500, arrested by CBI 9 Nov 1992, 72 criminal
# offences + 600+ civil suits, Bombay HC convicted him Sep 1999 (5 yrs), Janakiraman committee, NSE formed, SEBI oversight strengthened.
def harshad16():
    ch = lambda n, t: {"n": n, "title": t}
    sc = [
        S("23 April 1992. Times of India me ek column chhapta hai. Aur share market ka *Big Bull* ek hi din me shak ke ghere me aa jaata hai.",
          "तेईस अप्रैल उन्नीस सौ बानवे। टाइम्स ऑफ़ इंडिया में एक कॉलम छपता है। और शेयर मार्केट का बिग बुल एक ही दिन में शक के घेरे में आ जाता है।",
          [E("23 April *1992*", "red")], min=5, chapter=ch(0, "Intro"),
          pops=[P("23", "calendar", "23 APR 1992", "blue"), P("times", "newspaper", "TIMES OF INDIA", "gold"), P("big", "lion", "BIG BULL", "red", big=True)]),
        S("Naam Harshad Mehta. Aur scam lagbhag *5,000 crore* rupaye ka. 1992 me ye raqam socho.",
          "नाम हर्षद मेहता। और स्कैम लगभग पाँच हज़ार करोड़ रुपये का। उन्नीस सौ बानवे में ये रक़म सोचो।",
          [E("Scam *~₹5,000 cr*", "red")], pops=[P("harshad", "person", "HARSHAD MEHTA", "blue", big=True), P("5", "money_with_wings", "~₹5,000 CR", "red")]),
        S("Aaj poori kahani. Aam ladka Big Bull kaise bana, paisa aaya kahan se, pakda kaise gaya, aur is scam ne aapka *market* kaise badla.",
          "आज पूरी कहानी। आम लड़का बिग बुल कैसे बना, पैसा आया कहाँ से, पकड़ा कैसे गया, और इस स्कैम ने आपका मार्केट कैसे बदला।",
          [{"at": 0, "type": "roadmap", "heading": "Scam 1992 ki *kahani*", "items": [
              {"w": "01", "t": "Big Bull ka safar", "d": "Clerk se star"}, {"w": "02", "t": "Paisa kahan se", "d": "Bank ka jugaad"},
              {"w": "03", "t": "Pardafaash + crash", "d": "4,500 se 2,500"}, {"w": "04 · 05", "t": "Kya badla + seekh", "d": "Aaj ka market"}]}], min=7),
        S("Koi tip nahi. Sirf itihaas, aur usse *sabak*. Kaam ki lage to subscribe kar lo.",
          "कोई टिप नहीं। सिर्फ़ इतिहास, और उससे सबक़। काम की लगे तो सब्सक्राइब कर लो।",
          [E("Itihaas se *sabak*")], pops=[P("tip", "cross", "NO TIPS", "red", strike=True), P("itihaas", "books", "ITIHAAS", "blue"), P("sabak", "light_bulb", "SABAK", "gold")]),
        # 1
        S("29 July 1954, Gujarat me janm. 1976 me B.Com. Phir insurance me *salesman* ki naukri.",
          "उनतीस जुलाई उन्नीस सौ चौवन, गुजरात में जन्म। उन्नीस सौ छिहत्तर में बी कॉम। फिर इंश्योरेंस में सेल्समैन की नौकरी।",
          [C(1, "Big Bull Ka Safar"), E("Salesman se *shuruaat*", at=0.3)], chapter=ch(1, "Big Bull Ka Safar"),
          pops=[P("1954", "calendar", "JANM 1954", "blue"), P("salesman", "identification_card", "SALESMAN", "gold", big=True)]),
        S("Phir ek broker ke yahan *clerk*. Wahan se market ko andar se dekha, aur khud broker ban gaye.",
          "फिर एक ब्रोकर के यहाँ क्लर्क। वहाँ से मार्केट को अंदर से देखा, और ख़ुद ब्रोकर बन गए।",
          [E("Clerk → *broker*")], pops=[P("clerk", "notebook", "CLERK", "blue"), P("broker", "bar_chart", "BROKER", "green", big=True)]),
        S("1990 aate aate media unhe *Big Bull* bulane laga. Jis share ko chhoo lein, wo upar.",
          "उन्नीस सौ नब्बे आते आते मीडिया उन्हें बिग बुल बुलाने लगा। जिस शेयर को छू लें, वो ऊपर।",
          [E("*Big Bull*")], pops=[P("1990", "calendar", "1990-91", "blue"), P("big", "lion", "BIG BULL", "gold", big=True), P("upar", "rocket", "SHARE UPAR", "green")]),
        S("Sabse mashhoor example: cement company ACC ka share lagbhag *200 rupaye* se kareeb 9,000 tak pahunch gaya.",
          "सबसे मशहूर एग्ज़ाम्पल: सीमेंट कंपनी ए सी सी का शेयर लगभग दो सौ रुपये से क़रीब नौ हज़ार तक पहुँच गया।",
          [E("ACC: *₹200 → ₹9,000*")], pops=[P("acc", "brick", "ACC", "blue"), P("200", "bar_chart", "₹200", "gold"), P("9", "rocket", "~₹9,000", "green", big=True)]),
        S("Kya company ka business itna badha tha? Nahi. Daam business se nahi, *paise ke dhakke* se badh raha tha.",
          "क्या कंपनी का बिज़नेस इतना बढ़ा था? नहीं। दाम बिज़नेस से नहीं, पैसे के धक्के से बढ़ रहा था।",
          [E("Business nahi, *paise ka dhakka*", "red")], pops=[P("business", "cross", "BUSINESS ITNA NAHI", "red"), P("dhakke", "collision", "PAISE KA DHAKKA", "red", big=True)]),
        # 2
        S("To itna paisa aaya *kahan* se? Yahan kahani bank ki taraf mudti hai.",
          "तो इतना पैसा आया कहाँ से? यहाँ कहानी बैंक की तरफ़ मुड़ती है।",
          [C(2, "Paisa Kahan Se"), E("Paisa *kahan* se?", at=0.3)], chapter=ch(2, "Paisa Kahan Se"),
          pops=[P("kahan", "question", "PAISA KAHAN SE?", "gold"), P("bank", "bank", "BANK", "blue", big=True)]),
        S("Us time bank aapas me sarkari bond ka chhote time ka len-den karte the. Isko *ready forward* deal kehte the.",
          "उस टाइम बैंक आपस में सरकारी बॉन्ड का छोटे टाइम का लेन देन करते थे। इसको रेडी फ़ॉरवर्ड डील कहते थे।",
          [E("*Ready forward* deal")], pops=[P("bank", "bank", "BANK ↔ BANK", "blue"), P("bond", "receipt", "SARKARI BOND", "gold"), P("ready", "arrow_right", "READY FORWARD", "blue", big=True)]),
        S("In deals me ek kaagaz chalta tha: *bank receipt*, yani BR. Matlab, bond hamare paas hai, bharosa rakho.",
          "इन डील्स में एक काग़ज़ चलता था: बैंक रिसीट, यानी बी आर। मतलब, बॉन्ड हमारे पास है, भरोसा रखो।",
          [E("*BR* = bharose ka kaagaz")], pops=[P("bank", "receipt", "BANK RECEIPT (BR)", "gold", big=True), P("bharosa", "shield", "BHAROSA", "green")]),
        S("Aarop ye tha ki fake BR aur andar ke logon ki madad se bank ka paisa, bond ki jagah, *share market* me pahunch gaya.",
          "आरोप ये था कि फ़ेक बी आर और अंदर के लोगों की मदद से बैंक का पैसा, बॉन्ड की जगह, शेयर मार्केट में पहुँच गया।",
          [E("Bank ka paisa → *share market*", "red")], pops=[P("fake", "police_car_light", "FAKE BR", "red", big=True), P("andar", "person", "ANDAR KE LOG", "red"), P("share", "bar_chart", "SHARE MARKET", "blue")]),
        S("Jab tak market upar, sab theek. Paisa wapas aa jaata. Par jis din market *ruka*, poora khel khul gaya.",
          "जब तक मार्केट ऊपर, सब ठीक। पैसा वापस आ जाता। पर जिस दिन मार्केट रुका, पूरा खेल खुल गया।",
          [E("Market ruka = *khel khula*")], pops=[P("upar", "chart_up", "MARKET ↑ = SAB THEEK", "green"), P("ruka", "stop_sign", "MARKET RUKA", "red", big=True)]),
        # 3
        S("23 April 1992. Patrakar *Sucheta Dalal* ne Times of India me ye gadbad saamne rakhi.",
          "तेईस अप्रैल उन्नीस सौ बानवे। पत्रकार सुचेता दलाल ने टाइम्स ऑफ़ इंडिया में ये गड़बड़ सामने रखी।",
          [C(3, "Pardafaash + Crash"), E("*Sucheta Dalal*", at=0.3)], chapter=ch(3, "Pardafaash + Crash"),
          pops=[P("sucheta", "writing_hand", "SUCHETA DALAL", "gold", big=True), P("times", "newspaper", "TIMES OF INDIA", "blue")]),
        S("Banks ne paisa wapas maanga, aur bechne ki hod lag gayi. Sensex lagbhag *4,500 se 2,500* tak aa gaya.",
          "बैंक्स ने पैसा वापस माँगा, और बेचने की होड़ लग गई। सेंसेक्स लगभग चार हज़ार पाँच सौ से दो हज़ार पाँच सौ तक आ गया।",
          [E("Sensex *4,500 → 2,500*", "red")], pops=[P("banks", "bank", "PAISA WAPAS DO", "red"), P("4", "chart_down", "4,500 → 2,500", "red", big=True)]),
        S("Aur jinhone Big Bull ke naam pe upar ke daam pe share liye the, unka paisa *doob* gaya. Girawat ka daur lagbhag do saal chala.",
          "और जिन्होंने बिग बुल के नाम पे ऊपर के दाम पे शेयर लिए थे, उनका पैसा डूब गया। गिरावट का दौर लगभग दो साल चला।",
          [E("Aam investor ka *paisa dooba*", "red")], pops=[P("naam", "lion", "BIG BULL KE NAAM PE", "gold"), P("doob", "droplet", "PAISA DOOBA", "red", big=True), P("do", "calendar", "~2 SAAL GIRAWAT", "red")]),
        S("9 November 1992 ko CBI ne unhe *giraftaar* kiya. Unpar 72 criminal aur 600 se zyada civil case chale.",
          "नौ नवंबर उन्नीस सौ बानवे को सी बी आई ने उन्हें गिरफ़्तार किया। उनपर बहत्तर क्रिमिनल और छह सौ से ज़्यादा सिविल केस चले।",
          [E("9 Nov 1992: *giraftaari*")], pops=[P("9", "calendar", "9 NOV 1992", "blue"), P("giraftaar", "locked", "CBI ARREST", "red", big=True), P("72", "clipboard", "72 + 600 CASES", "gold")]),
        S("1999 me Bombay High Court ne ek case me paanch saal ki saza sunaai. Aur 31 December 2001 ko, 47 saal ki umar me, hirasat me unki *maut* ho gayi.",
          "उन्नीस सौ निन्यानवे में बॉम्बे हाई कोर्ट ने एक केस में पाँच साल की सज़ा सुनाई। और इकतीस दिसंबर दो हज़ार एक को, सैंतालीस साल की उमर में, हिरासत में उनकी मौत हो गई।",
          [E("31 Dec *2001*")], pops=[P("1999", "classical_building", "1999: 5 SAAL SAZA", "blue"), P("31", "calendar", "31 DEC 2001", "gold")]),
        # 4 changes
        S("Par is scam ne market ko *badal* diya. Aaj aap jo system use karte ho, uski kai jadein yahin hain.",
          "पर इस स्कैम ने मार्केट को बदल दिया। आज आप जो सिस्टम यूज़ करते हो, उसकी कई जड़ें यहीं हैं।",
          [C(4, "Kya Badla"), E("Scam ne *system* badla", at=0.3)], chapter=ch(4, "Kya Badla"),
          pops=[P("badal", "spiral", "SYSTEM BADLA", "gold", big=True)]),
        S("SEBI ki nigraani aur *taakat* badhi. Bank ke bond len-den ke rules Janakiraman committee ke baad sakht hue.",
          "सेबी की निगरानी और ताक़त बढ़ी। बैंक के बॉन्ड लेन देन के रूल्स जानकीरमन कमेटी के बाद सख़्त हुए।",
          [E("SEBI *mazboot*")], pops=[P("sebi", "classical_building", "SEBI MAZBOOT", "green", big=True), P("janakiraman", "clipboard", "JANAKIRAMAN COMMITTEE", "blue")]),
        S("Aur NSE bana, jahan computer screen pe *trading* hone lagi. Aaj aap phone se trade karte ho, wo usi raaste ki agli manzil hai.",
          "और एन एस ई बना, जहाँ कंप्यूटर स्क्रीन पे ट्रेडिंग होने लगी। आज आप फ़ोन से ट्रेड करते हो, वो उसी रास्ते की अगली मंज़िल है।",
          [E("*NSE* + screen trading")], pops=[P("nse", "classical_building", "NSE", "blue", big=True), P("computer", "mobile_phone", "SCREEN TRADING", "green")]),
        # 5 lessons
        S("Ab aapke liye *3 sabak*. Ek: daam business se tez bhaage, to poochho kyu.",
          "अब आपके लिए तीन सबक़। एक: दाम बिज़नेस से तेज़ भागे, तो पूछो क्यों।",
          [C(5, "3 Sabak"), E("1. Daam tez, *kyu?*", at=0.3)], chapter=ch(5, "3 Sabak"),
          pops=[P("sabak", "light_bulb", "3 SABAK", "gold"), P("kyu", "question", "KYU?", "red", big=True)]),
        S("Do: kisi *bade naam* ke peeche aankh band karke mat bhaago. Big Bull bhi insaan tha.",
          "दो: किसी बड़े नाम के पीछे आँख बंद करके मत भागो। बिग बुल भी इंसान था।",
          [E("2. *Bade naam* ke peeche nahi")], pops=[P("bade", "lion", "BADA NAAM", "gold"), P("aankh", "eyes", "AANKH KHOLO", "green", big=True)]),
        S("Teen: aaj ke tip wale groups bhi yahi karte hain. \"Ye share 10 guna hoga\". Jahan *pakka* bola, wahan ruko.",
          "तीन: आज के टिप वाले ग्रुप्स भी यही करते हैं। \"ये शेयर दस गुना होगा\"। जहाँ पक्का बोला, वहाँ रुको।",
          [E("3. *Pakka* bola = ruko", "red")], pops=[P("tip", "speech_balloon", "TIP GROUPS", "red"), P("10", "rocket", "\"10 GUNA\"?", "red"), P("pakka", "stop_sign", "PAKKA = RUKO", "red", big=True)]),
    ]
    sc += quiz(6, [
        ("Pehla sawaal. Scam ko Times of India me kisne saamne rakha?", "पहला सवाल। स्कैम को टाइम्स ऑफ़ इंडिया में किसने सामने रखा?",
         "Jawab: *Sucheta Dalal*, 23 April 1992.", "जवाब: सुचेता दलाल, तेईस अप्रैल उन्नीस सौ बानवे।", "Pardafaash *kisne*?", ["A · Sucheta Dalal", "B · SEBI"], 0),
        ("Doosra. Scam me kaunsa kaagaz istemal hua?", "दूसरा। स्कैम में कौनसा काग़ज़ इस्तेमाल हुआ?",
         "Jawab: *bank receipt*, yani BR.", "जवाब: बैंक रिसीट, यानी बी आर।", "Kaunsa *kaagaz*?", ["A · Share certificate", "B · Bank receipt"], 1),
        ("Teesra. Scam ke baad Sensex lagbhag kahan tak gira?", "तीसरा। स्कैम के बाद सेंसेक्स लगभग कहाँ तक गिरा?",
         "Jawab: 4,500 se lagbhag *2,500*.", "जवाब: चार हज़ार पाँच सौ से लगभग दो हज़ार पाँच सौ।", "Sensex *kahan tak*?", ["A · 2,500", "B · 4,000"], 0)])
    sc += outro("Ek line yaad rakho. Jo daam *business* se tez bhaage, wo kabhi na kabhi rukta hai.",
                "एक लाइन याद रखो। जो दाम बिज़नेस से तेज़ भागे, वो कभी न कभी रुकता है।",
                T(("Ek line yaad rakho", "thin"), ("Daam business se tez?", "big"), ("*Rukega*", "big")),
                "Kal ki video: SIP ka compounding kab dikhta hai? Subscribe kar lo.",
                "कल की वीडियो: एस आई पी का कंपाउंडिंग कब दिखता है? सब्सक्राइब कर लो।",
                T(("Kal ki video", "thin"), ("*Compounding* kab?", "big"), ("Subscribe", "thin")))
    yt = {"title": "Harshad Mehta Scam 1992 Ki Poori Kahani | Big Bull Kaise Pakda Gaya? (Hindi)",
          "description": desc("Harshad Mehta scam 1992 Hindi me: salesman se Big Bull, ACC ₹200 se ~₹9,000, bank receipt (BR) aur ready forward deal, "
                              "23 April 1992 Sucheta Dalal ka column, Sensex 4,500 se 2,500, 9 Nov 1992 CBI arrest, aur scam ke baad SEBI, NSE aur naye rules. "
                              "Aaj ke investors ke liye 3 sabak. Koi tip nahi.\n\nSources: Wikipedia (Harshad Mehta; 1992 Indian stock market scam).",
                              "SCAM", "#HarshadMehta #Scam1992 #StockMarketHistory"),
          "tags": ["harshad mehta scam", "scam 1992", "harshad mehta story hindi", "big bull", "sucheta dalal", "1992 stock market scam",
                   "bank receipt scam", "stock market history india", "sebi history", "share market scam hindi", "stockwalo"],
          "thumb_pick": 1,
          "thumbs": [{"variant": 1, "big": "Big Bull|Kaise|Pakda Gaya?", "small": "Scam 1992 ki kahani · Hindi", "tag": "SCAM 1992"},
                     {"variant": 2, "big": "₹5,000 Crore|Ka Scam", "small": "Harshad Mehta · 1992", "tag": "MARKET HISTORY"},
                     {"variant": 3, "big": "ACC ₹200 →|₹9,000?", "small": "Paisa kahan se aaya", "tag": "HARSHAD MEHTA"}]}
    return {}, sc, yt, "Scam 1992", "Compounding"

# one Gemini TTS call per chapter (cache reuse for the full course) only for these; newer videos use ~850-char
# chunks so a video fits the free tier (~10 TTS calls/day): fib6 with 12 chapter calls needed two days.
OLD_CHUNKS = {"week2", "week3", "week4", "full", "roadmap5", "fib6"}


def write(name, fn):
    data, scenes, yt, topic, nxt = fn()
    ep = {"series": "Chart Padhna Seekho", "day": 1, "of": 7, "topic": topic, "next": nxt, "accent": "gold", "composition": "Long",
          "voice_engine": "gemini", "chapter_chunks": name in OLD_CHUNKS, "data": data, "scenes": scenes, "yt": yt}
    out = os.path.join(HERE, f"content/long/{name}.json")
    json.dump(ep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{out}: {len(scenes)} scenes, {sum(len(s['say'][1]) for s in scenes)} voice chars, "
          f"chapters {[s['chapter']['title'] for s in scenes if 'chapter' in s]}")


SPECS.update(week2=week2, week3=week3, week4=week4, roadmap5=roadmap5, fib6=fib6, crash7=crash7, sip8=sip8, gold9=gold9, zerodha10=zerodha10, rules11=rules11, money12=money12, salary13=salary13, paper14=paper14, dmart15=dmart15, harshad16=harshad16)

if __name__ == "__main__":
    for n in sys.argv[1:] or SPECS:
        write(n, SPECS[n])
