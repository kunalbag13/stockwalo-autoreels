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
            "Free cheat sheet PDFs: https://kunalbag13.github.io/stockwalo-autoreels/\n"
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


def write(name, fn):
    data, scenes, yt, topic, nxt = fn()
    ep = {"series": "Chart Padhna Seekho", "day": 1, "of": 7, "topic": topic, "next": nxt, "accent": "gold", "composition": "Long",
          "voice_engine": "gemini", "chapter_chunks": True, "data": data, "scenes": scenes, "yt": yt}
    out = os.path.join(HERE, f"content/long/{name}.json")
    json.dump(ep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{out}: {len(scenes)} scenes, {sum(len(s['say'][1]) for s in scenes)} voice chars, "
          f"chapters {[s['chapter']['title'] for s in scenes if 'chapter' in s]}")


SPECS.update(week2=week2, week3=week3, week4=week4, roadmap5=roadmap5)

if __name__ == "__main__":
    for n in sys.argv[1:] or SPECS:
        write(n, SPECS[n])
