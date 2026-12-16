"""Week 3 (Day 15-21): indicators + gaps. Run: python tools/week3.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sgen import Series, boll, caption, chart, day_scene, done_scene, ema, episode, macd, pdf_scene, rsi, scene, sma, title  # noqa: E402

TAGS = "#Indicators #TechnicalAnalysis #StockMarketIndia #ChartPadhnaSeekho #Stockwalo"


def tail(vals, k):
    return vals[-k:]


# ---------------------------------------------------------------- Day 15: Moving Average
def day15():
    s = Series(100, seed=15)
    s.move(8, 104, noise=1.4)
    s.move(8, 101.5, noise=1.4)
    s.move(10, 109, noise=1.4)
    s.move(8, 106, noise=1.4)
    s.move(10, 113, noise=1.4)
    c = s.c
    m20 = sma(c, 20)
    K = 30
    data = {"P": {"c": c[-K:], "o0": c[-K - 1], "v": s.v[-K:]}}
    ma = tail(m20, K)
    t = Series(110, seed=151)
    t.move(10, 112, noise=1.3)
    t.move(12, 106, noise=1.3)
    t.move(12, 100, noise=1.3)
    t.move(6, 101, noise=1.3)
    tc = t.c
    data["D"] = {"c": tc[-K:], "o0": tc[-K - 1]}
    dma = tail(sma(tc, 20), K)
    sc = [
        scene("Ye chart dekho. Upar, neeche, upar. Itna *shor* hai ki asli direction samajh hi nahi aati.",
              "[curious] ये चार्ट देखो। ऊपर, नीचे, ऊपर। इतना शोर है कि असली डायरेक्शन समझ ही नहीं आती।",
              chart("P", "Itna *shor*?"), mn=4.4),
        scene("Ek line is shor ko *saaf* kar deti hai. Week three, indicators shuru.",
              "[excited] एक लाइन इस शोर को साफ़ कर देती है। वीक थ्री, इंडिकेटर्स शुरू!",
              title(("Week 3", "label"), ("Ek line", "big", 110), ("shor *saaf*", "acc", 130))),
        day_scene(15, "Moving Average", "मूविंग एवरेज"),
        scene("Moving average matlab pichhle kuch dino ka *average* close. Twenty day average: last bees din ke close jodo, aur bees se bhaag do.",
              "[warmly] मूविंग एवरेज मतलब पिछले कुछ दिनों का एवरेज क्लोज़। ट्वेंटी डे एवरेज: लास्ट बीस दिन के क्लोज़ जोड़ो, और बीस से भाग दो।",
              chart("P", "*20 din* ka average", lines=[{"vals": ma, "col": "gold", "label": "20 MA"}])),
        scene("Har naye din purana din hat-ta hai, naya judta hai. Isliye line *chalti* rehti hai. Isliye naam moving.",
              "हर नए दिन पुराना दिन हटता है, नया जुड़ता है। इसलिए लाइन चलती रहती है। इसलिए नाम मूविंग।",
              title(("Naya din judta", "thin"), ("Line *chalti* hai", "acc", 120), ("= Moving", "label"))),
        scene("Seedha use: price line ke *upar* aur line upar ja rahi, to trend upar. Line ke neeche aur line neeche, to trend neeche.",
              "[confident] सीधा यूज़: प्राइस लाइन के ऊपर और लाइन ऊपर जा रही, तो ट्रेंड ऊपर। लाइन के नीचे और लाइन नीचे, तो ट्रेंड नीचे।",
              chart("P", "Upar = *uptrend*", lines=[{"vals": ma, "col": "gold", "label": "20 MA"}]),
              chart("D", "Neeche = *downtrend*", hstyle="red", lines=[{"vals": dma, "col": "gold", "label": "20 MA"}], at=0.5)),
        scene("Bus ki tarah socho: average line bus hai, price passenger. Passenger idhar udhar chalta hai, par bus ki *direction* ek hai.",
              "बस की तरह सोचो: एवरेज लाइन बस है, प्राइस पैसेंजर। पैसेंजर इधर उधर चलता है, पर बस की डायरेक्शन एक है।",
              title(("Price = passenger", "thin"), ("MA = *bus*", "acc", 150))),
        scene("Lekin yaad rakho, average hamesha *peeche* chalta hai. Ye bata deta hai kya hua, aage kya hoga ye pakka nahi.",
              "[serious] लेकिन याद रखो, एवरेज हमेशा पीछे चलता है। ये बता देता है क्या हुआ, आगे क्या होगा ये पक्का नहीं।",
              title(("MA hamesha", "thin"), ("*Peeche* chalta hai", "red", 110))),
        pdf_scene("MA", "Moving Average Sheet", "20, 50, 200 day average kab use karein? Cheat sheet ke liye comment karo *MA*.",
                  "ट्वेंटी, फ़िफ़्टी, टू हंड्रेड डे एवरेज कब यूज़ करें? चीट शीट के लिए कमेंट करो एम ए।"),
        done_scene(15, "EMA Crossover", "ई एम ए क्रॉसओवर", "Golden cross aur death cross.", "गोल्डन क्रॉस और डेथ क्रॉस।"),
    ]
    cap = caption("Itna shor? Ek line sab saaf kar deti hai 📈", 15, "MOVING AVERAGE",
                  ["📏 20 MA = last 20 din ke close ka average", "🚌 MA = bus ki direction, price = passenger", "⬆️ Price upar + line upar = uptrend",
                   "⬇️ Price neeche + line neeche = downtrend", "⚠️ MA peeche chalta hai, future nahi batata"],
                  "MA", "20/50/200 MA cheat sheet chahiye?", "Us dost ko bhejo jo har candle pe ghabra jaata hai", "Day 16: EMA Crossover", TAGS)
    cover = {"title": "Moving Average", "hook": "Shor ke beech asli direction", "chart": {"mode": "custom", "data": "P", "lines": [{"vals": ma, "col": "gold"}], "f": 400}}
    episode(15, "Moving Average", "EMA Crossover", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 16: EMA crossover
def day16():
    s = Series(110, seed=16)
    s.move(14, 100, noise=0.8)
    s.move(6, 99, noise=0.8)
    s.move(20, 112, noise=0.8)
    c = s.c
    e9, e21 = ema(c, 9), ema(c, 21)
    K = 26
    data = {"G": {"c": c[-K:], "o0": c[-K - 1], "v": s.v[-K:]}}
    f9, f21 = tail(e9, K), tail(e21, K)
    gx = next(i for i in range(1, K) if f9[i] is not None and f21[i] is not None and f9[i] > f21[i] and f9[i - 1] <= f21[i - 1])
    w = Series(100, seed=161)
    w.move(10, 104, noise=0.9)
    w.move(8, 101, noise=0.9)
    w.move(8, 104, noise=0.9)
    w.move(8, 100.5, noise=0.9)
    w.move(8, 103.5, noise=0.9)
    wc = w.c
    data["W"] = {"c": wc[-K:], "o0": wc[-K - 1]}
    w9, w21 = tail(ema(wc, 9), K), tail(ema(wc, 21), K)
    L = lambda a, b: [{"vals": a, "col": "green", "label": "9 EMA"}, {"vals": b, "col": "red", "label": "21 EMA"}]
    sc = [
        scene("Do lines. Ek tez, ek dheemi. Jab tez wali dheemi ko *upar se kaat* de, log kehte hain golden cross. Par kya ye kaam karta hai?",
              "[curious] दो लाइन्स। एक तेज़, एक धीमी। जब तेज़ वाली धीमी को ऊपर से काट दे, लोग कहते हैं गोल्डन क्रॉस। पर क्या ये काम करता है?",
              chart("G", "Golden *cross?*", lines=L(f9, f21), marks=[{"i": gx, "pos": "l", "text": "CROSS", "col": "gold"}]), mn=5.0),
        day_scene(16, "EMA Crossover", "ई एम ए क्रॉसओवर"),
        scene("EMA bhi average hai, par *naye* dino ko zyada wazan deta hai. Isliye ye simple average se jaldi mudta hai.",
              "[warmly] ई एम ए भी एवरेज है, पर नए दिनों को ज़्यादा वज़न देता है। इसलिए ये सिंपल एवरेज से जल्दी मुड़ता है।",
              title(("EMA =", "thin"), ("*Naye* din, zyada wazan", "acc", 96))),
        scene("Ek chhota EMA lo, jaise nine. Ek bada, jaise twenty one. Chhota upar se kaate, to momentum *upar* ki taraf.",
              "[confident] एक छोटा ई एम ए लो, जैसे नाइन। एक बड़ा, जैसे ट्वेंटी वन। छोटा ऊपर से काटे, तो मोमेंटम ऊपर की तरफ़।",
              chart("G", "9 ne 21 ko *kaata*", lines=L(f9, f21), marks=[{"i": gx, "pos": "l", "text": "BULLISH", "col": "green"}])),
        scene("Neeche se kaate, to momentum *neeche*. Bade timeframe pe fifty aur two hundred ka cross, golden cross aur death cross kehlata hai.",
              "[serious] नीचे से काटे, तो मोमेंटम नीचे। बड़े टाइमफ़्रेम पे फ़िफ़्टी और टू हंड्रेड का क्रॉस, गोल्डन क्रॉस और डेथ क्रॉस कहलाता है।",
              title(("50 × 200", "label"), ("*Golden* cross", "acc", 110), ("Death cross", "red", 110))),
        scene("Ab sach: sideways market me ye lines baar baar katti hain, aur har cross *jhootha* nikalta hai. Isse whipsaw kehte hain.",
              "[serious] अब सच: साइडवेज़ मार्केट में ये लाइन्स बार बार कटती हैं, और हर क्रॉस झूठा निकलता है। इसे व्हिपसॉ कहते हैं।",
              chart("W", "Sideways = *whipsaw*", hstyle="red", lines=L(w9, w21))),
        scene("Isliye crossover trend wale market me kaam ka hai. Pehle dekho trend hai ya nahi, phir *cross* pe dhyan do.",
              "इसलिए क्रॉसओवर ट्रेंड वाले मार्केट में काम का है। पहले देखो ट्रेंड है या नहीं, फिर क्रॉस पे ध्यान दो।",
              title(("Pehle *trend*", "big", 120), ("phir cross", "thin"))),
        pdf_scene("CROSS", "EMA Crossover Sheet", "EMA settings aur crossover ki cheat sheet chahiye? Comment karo *CROSS*.",
                  "ई एम ए सेटिंग्स और क्रॉसओवर की चीट शीट चाहिए? कमेंट करो क्रॉस।"),
        done_scene(16, "RSI", "आर एस आई", "Overbought matlab girega? Ye myth todenge.", "ओवरबॉट मतलब गिरेगा? ये मिथ तोड़ेंगे।"),
    ]
    cap = caption("Golden cross dekh ke kharida… aur phir? ✂️", 16, "EMA CROSSOVER",
                  ["⚡ EMA naye dino ko zyada wazan deta hai, jaldi mudta hai", "🟩 Chhota EMA bade ko upar se kaate = momentum upar",
                   "🟥 Neeche se kaate = momentum neeche", "🏆 50 × 200: golden cross / death cross", "⚠️ Sideways market me cross baar baar jhoothe (whipsaw)"],
                  "CROSS", "EMA crossover cheat sheet chahiye?", "Us dost ko bhejo jo har cross pe trade leta hai", "Day 17: RSI", TAGS)
    cover = {"title": "EMA Crossover", "hook": "Golden cross ka sach", "chart": {"mode": "custom", "data": "G", "lines": L(f9, f21), "f": 400}}
    episode(16, "EMA Crossover", "RSI", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 17: RSI
def day17():
    s = Series(100, seed=17)
    s.move(10, 98, noise=0.7)
    s.move(16, 116, noise=0.5)
    s.move(6, 119, noise=0.5)
    s.move(8, 124, noise=0.5)
    c = s.c
    r = rsi(c)
    K = 28
    rr = tail(r, K)
    data = {"R": {"c": c[-K:], "o0": c[-K - 1]}}
    t = Series(100, seed=171)
    t.move(12, 104, noise=0.9)
    t.move(10, 110, noise=0.4)
    t.move(10, 103, noise=0.6)
    t.move(8, 100, noise=0.7)
    tc = t.c
    tr = tail(rsi(tc), K)
    data["T"] = {"c": tc[-K:], "o0": tc[-K - 1]}
    osc = lambda v: {"vals": v, "lo": 0, "hi": 100, "label": "RSI 14", "levels": [{"p": 70, "col": "red", "label": "70"}, {"p": 30, "col": "green", "label": "30"}]}
    sc = [
        scene("RSI seventy ke upar. Sab ne kaha overbought, ab *girega*. Aur share upar chalta gaya. Galti kahan hui?",
              "[curious] आर एस आई सेवेंटी के ऊपर। सब ने कहा ओवरबॉट, अब गिरेगा। और शेयर ऊपर चलता गया। ग़लती कहाँ हुई?",
              chart("R", "Overbought = *girega?*", osc=osc(rr)), mn=4.8),
        day_scene(17, "RSI", "आर एस आई"),
        scene("RSI ek meter hai, zero se sau tak. Ye batata hai haal ke dino me price kitni *taqat* se upar ya neeche gaya.",
              "[warmly] आर एस आई एक मीटर है, ज़ीरो से सौ तक। ये बताता है हाल के दिनों में प्राइस कितनी ताक़त से ऊपर या नीचे गया।",
              chart("T", "RSI = *speed meter*", osc=osc(tr))),
        scene("Seventy ke upar matlab bahut tez chadha. Thirty ke neeche matlab bahut tez gira. Bas itna. Ye *ulta signal* nahi hai.",
              "[confident] सेवेंटी के ऊपर मतलब बहुत तेज़ चढ़ा। थर्टी के नीचे मतलब बहुत तेज़ गिरा। बस इतना। ये उल्टा सिग्नल नहीं है।",
              title(("70+ = tez chadha", "big", 90), ("30- = tez gira", "big", 90), ("*Ulta signal nahi*", "red", 90))),
        scene("Strong uptrend me RSI hafton tak seventy ke upar reh sakta hai. Jo har seventy pe short karta hai, wo *trend se ladta* hai.",
              "[serious] स्ट्रॉन्ग अपट्रेंड में आर एस आई हफ़्तों तक सेवेंटी के ऊपर रह सकता है। जो हर सेवेंटी पे शॉर्ट करता है, वो ट्रेंड से लड़ता है।",
              chart("R", "Strong trend me *70+ tikta*", hstyle="red", osc=osc(rr))),
        scene("Speedometer jaisa socho: gaadi sau ki speed pe hai, iska matlab ye nahi ki abhi *ruk* jayegi.",
              "स्पीडोमीटर जैसा सोचो: गाड़ी सौ की स्पीड पे है, इसका मतलब ये नहीं कि अभी रुक जाएगी।",
              title(("100 ki speed", "thin"), ("≠ *ruk jayegi*", "acc", 130))),
        scene("Kaam ka use: price naya high banaye, par RSI *naya high na* banaye. Isse divergence kehte hain. Taqat kam ho rahi hai.",
              "[confident] काम का यूज़: प्राइस नया हाई बनाए, पर आर एस आई नया हाई ना बनाए। इसे डाइवर्जेंस कहते हैं। ताक़त कम हो रही है।",
              title(("Price: naya high", "big", 90), ("RSI: *nahi*", "acc", 110), ("= Divergence", "label"))),
        pdf_scene("RSI", "RSI Cheat Sheet", "RSI settings aur divergence ki cheat sheet chahiye? Comment karo *RSI*.",
                  "आर एस आई सेटिंग्स और डाइवर्जेंस की चीट शीट चाहिए? कमेंट करो आर एस आई।"),
        done_scene(17, "MACD", "मैक डी", "Momentum ka meter.", "मोमेंटम का मीटर।"),
    ]
    cap = caption("RSI 70 ke upar, sab ne kaha girega… aur share chadhta gaya 🚀", 17, "RSI",
                  ["🎚️ RSI = 0 se 100 ka meter, taqat batata hai", "📈 70+ = tez chadha, 📉 30- = tez gira", "❌ Overbought ka matlab 'abhi girega' nahi",
                   "🏎️ Strong trend me RSI hafton 70+ reh sakta hai", "🔍 Kaam ka use: divergence (price naya high, RSI nahi)"],
                  "RSI", "RSI cheat sheet chahiye?", "Us dost ko bhejo jo har 70 pe short karta hai", "Day 18: MACD", TAGS)
    cover = {"title": "RSI", "hook": "Overbought = girega? Myth", "chart": {"mode": "custom", "data": "R", "osc": osc(rr), "f": 400}}
    episode(17, "RSI", "MACD", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 18: MACD
def day18():
    s = Series(108, seed=18)
    s.move(22, 110, noise=0.6)
    s.move(14, 100, noise=0.6)
    s.move(8, 100.5, noise=0.6)
    s.move(16, 112, noise=0.6)
    s.move(6, 110.5, noise=0.6)
    c = s.c
    m, sg, h = macd(c)
    K = 34
    data = {"M": {"c": c[-K:], "o0": c[-K - 1]}}
    mm, ss, hh = tail(m, K), tail(sg, K), tail(h, K)
    lo, hi = min(x for x in mm + ss + hh if x is not None), max(x for x in mm + ss + hh if x is not None)
    pad = (hi - lo) * 0.1
    osc_lines = {"vals": mm, "vals2": ss, "col": "gold", "col2": "txt", "lo": lo - pad, "hi": hi + pad, "label": "MACD",
                 "levels": [{"p": 0, "col": "mut", "label": "0"}]}
    hb = max(abs(x) for x in hh if x is not None) * 1.15
    osc_bars = {"vals": hh, "bars": True, "lo": -hb, "hi": hb, "label": "HISTOGRAM", "levels": [{"p": 0, "col": "mut"}]}
    x = next((i for i in range(1, K) if None not in (mm[i], ss[i], mm[i - 1], ss[i - 1]) and mm[i] > ss[i] and mm[i - 1] <= ss[i - 1]), None)
    if x is None:
        x = min((i for i in range(K) if hh[i] is not None), key=lambda i: hh[i]) + 2
    print("  day18 cross at", x)
    sc = [
        scene("Neeche do lines aur kuch bars. Har trader ki screen pe hota hai, par *kam* log samajhte hain. Aaj simple bhasha me.",
              "[curious] नीचे दो लाइन्स और कुछ बार्स। हर ट्रेडर की स्क्रीन पे होता है, पर कम लोग समझते हैं। आज सिंपल भाषा में।",
              chart("M", "Ye *MACD* kya hai?", osc=osc_lines), mn=4.8),
        day_scene(18, "MACD", "मैक डी"),
        scene("MACD line: do EMA ka fark, twelve aur twenty six. Fark badh raha, to momentum *badh* raha.",
              "[warmly] मैक डी लाइन: दो ई एम ए का फ़र्क़, ट्वेल्व और ट्वेंटी सिक्स। फ़र्क़ बढ़ रहा, तो मोमेंटम बढ़ रहा।",
              chart("M", "MACD = *12 − 26* EMA", osc=osc_lines)),
        scene("Doosri line, signal line, MACD ka hi average hai. MACD signal ko *upar se kaate*, to momentum upar mud raha hai.",
              "[confident] दूसरी लाइन, सिग्नल लाइन, मैक डी का ही एवरेज है। मैक डी सिग्नल को ऊपर से काटे, तो मोमेंटम ऊपर मुड़ रहा है।",
              chart("M", "Signal line *cross*", osc=osc_lines)),
        scene("Aur bars? Histogram dono lines ka fark hai. Bars *lambe* ho rahe, momentum tez. Chhote ho rahe, momentum thak raha.",
              "[excited] और बार्स? हिस्टोग्राम दोनों लाइन्स का फ़र्क़ है। बार्स लंबे हो रहे, मोमेंटम तेज़। छोटे हो रहे, मोमेंटम थक रहा।",
              chart("M", "Bars = *momentum*", osc=osc_bars)),
        scene("Cycle chalane jaisa: pedal tez maaro, speed badhti hai. Pedal dheema, to gaadi ruki nahi, par *dheemi* ho rahi hai.",
              "साइकिल चलाने जैसा: पैडल तेज़ मारो, स्पीड बढ़ती है। पैडल धीमा, तो गाड़ी रुकी नहीं, पर धीमी हो रही है।",
              title(("Bars chhote", "thin"), ("= *dheema*, ruka nahi", "acc", 100))),
        scene("Galti: MACD bhi average se bana hai, to ye bhi *late* hai. Sideways market me iske cross bhi jhoothe. Price aur level pehle dekho.",
              "[serious] ग़लती: मैक डी भी एवरेज से बना है, तो ये भी लेट है। साइडवेज़ मार्केट में इसके क्रॉस भी झूठे। प्राइस और लेवल पहले देखो।",
              title(("MACD bhi", "thin"), ("*Late* hai", "red", 140), ("Pehle price + level", "label"))),
        pdf_scene("MACD", "MACD Cheat Sheet", "MACD padhne ki cheat sheet chahiye? Comment karo *MACD*.",
                  "मैक डी पढ़ने की चीट शीट चाहिए? कमेंट करो मैक डी।"),
        done_scene(18, "VWAP", "वी वैप", "Intraday ka fair price.", "इंट्राडे का फ़ेयर प्राइस।"),
    ]
    cap = caption("Do lines aur kuch bars. Sab ki screen pe, samajhte kam log 👀", 18, "MACD",
                  ["📏 MACD line = 12 EMA − 26 EMA", "〰️ Signal line = MACD ka average, cross = momentum mud raha",
                   "📊 Histogram lambe = momentum tez, chhote = thak raha", "⚠️ MACD bhi late hai, sideways me jhoothe cross"],
                  "MACD", "MACD cheat sheet chahiye?", "Us dost ko bhejo jiski screen pe MACD hai par samajh nahi aata", "Day 19: VWAP", TAGS)
    cover = {"title": "MACD", "hook": "Momentum ka meter", "chart": {"mode": "custom", "data": "M", "osc": osc_bars, "f": 400}}
    episode(18, "MACD", "VWAP", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 19: VWAP
def vwap(c, v, o0):
    out, pv, vv, prev = [], 0.0, 0.0, o0
    for x, vol in zip(c, v):
        typ = (x + prev) / 2
        pv += typ * vol
        vv += vol
        out.append(round(pv / vv, 2))
        prev = x
    return out


def day19():
    s = Series(500, seed=19)
    s.move(5, 506, noise=1.2, vol=120, vnoise=30)
    s.move(8, 499, noise=1.2, vol=70, vnoise=15)
    s.move(8, 503, noise=1.2, vol=60, vnoise=15)
    s.move(9, 510, noise=1.2, vol=90, vnoise=25)
    c, v = s.c, s.v
    vw = vwap(c, v, 500)
    data = {"V": {"c": c, "o0": 500, "v": v}}
    t = Series(500, seed=191)
    t.move(4, 508, noise=1.0, vol=130, vnoise=30)
    t.move(10, 498, noise=1.1, vol=80, vnoise=15)
    t.move(16, 492, noise=1.1, vol=70, vnoise=15)
    tvw = vwap(t.c, t.v, 500)
    data["D"] = {"c": t.c, "o0": 500, "v": t.v}
    L = lambda a: [{"vals": a, "col": "gold", "label": "VWAP", "w": 5}]
    sc = [
        scene("Intraday me har bada trader ek hi line dekhta hai. Ye line batati hai aaj ka *fair price* kya hai.",
              "[curious] इंट्राडे में हर बड़ा ट्रेडर एक ही लाइन देखता है। ये लाइन बताती है आज का फ़ेयर प्राइस क्या है।",
              chart("V", "Aaj ka *fair price?*", tag="SHARE · 5 MIN", lines=L(vw)), mn=4.4),
        day_scene(19, "VWAP", "वी वैप"),
        scene("VWAP matlab volume weighted average price. Jis price pe zyada shares bike, us price ko *zyada wazan*.",
              "[warmly] वी वैप मतलब वॉल्यूम वेटेड एवरेज प्राइस। जिस प्राइस पे ज़्यादा शेयर्स बिके, उस प्राइस को ज़्यादा वज़न।",
              chart("V", "Volume ka *wazan*", tag="SHARE · 5 MIN", vol=True, lines=L(vw))),
        scene("Sabzi mandi jaisa: aaj tamatar kis bhaav pe sabse zyada bike? Wahi aaj ka *asli bhaav*. VWAP wahi batata hai.",
              "सब्ज़ी मंडी जैसा: आज टमाटर किस भाव पे सबसे ज़्यादा बिके? वही आज का असली भाव। वी वैप वही बताता है।",
              title(("Mandi ka", "thin"), ("*Asli bhaav*", "acc", 150), ("= VWAP", "label"))),
        scene("Price VWAP ke upar, to aaj buyers ka *control*. Neeche, to sellers ka. Bahut se traders isi side me trade dhoondhte hain.",
              "[confident] प्राइस वी वैप के ऊपर, तो आज बायर्स का कंट्रोल। नीचे, तो सेलर्स का। बहुत से ट्रेडर्स इसी साइड में ट्रेड ढूँढते हैं।",
              chart("V", "Upar = *buyers*", tag="SHARE · 5 MIN", lines=L(vw)),
              chart("D", "Neeche = *sellers*", hstyle="red", tag="SHARE · 5 MIN", lines=L(tvw), at=0.5)),
        scene("Ek baat zaroori: VWAP *har din subah* zero se shuru hota hai. Isliye ye sirf intraday ke liye hai, swing ke liye nahi.",
              "[serious] एक बात ज़रूरी: वी वैप हर दिन सुबह ज़ीरो से शुरू होता है। इसलिए ये सिर्फ़ इंट्राडे के लिए है, स्विंग के लिए नहीं।",
              title(("Roz subah", "thin"), ("*Reset*", "acc", 170), ("Sirf intraday", "label"))),
        scene("Galti: VWAP ko deewar samajhna. Strong din me price VWAP se door bhaagta hai aur *wapas nahi* aata.",
              "[serious] ग़लती: वी वैप को दीवार समझना। स्ट्रॉन्ग दिन में प्राइस वी वैप से दूर भागता है और वापस नहीं आता।",
              title(("VWAP ≠", "thin"), ("*Deewar*", "red", 170))),
        pdf_scene("VWAP", "VWAP Cheat Sheet", "VWAP use karne ki cheat sheet chahiye? Comment karo *VWAP*.",
                  "वी वैप यूज़ करने की चीट शीट चाहिए? कमेंट करो वी वैप।"),
        done_scene(19, "Bollinger Bands", "बोलिंजर बैंड्स", "Volatility ka rubber band.", "वोलैटिलिटी का रबर बैंड।"),
    ]
    cap = caption("Intraday me bade traders ek hi line dekhte hain 👀", 19, "VWAP",
                  ["⚖️ VWAP = volume weighted average price, aaj ka fair price", "🍅 Mandi jaisa: jis bhaav pe sabse zyada bika, wahi asli bhaav",
                   "⬆️ Price VWAP ke upar = buyers ka control, neeche = sellers ka", "🌅 Roz subah reset, sirf intraday ke liye", "⚠️ VWAP deewar nahi hai"],
                  "VWAP", "VWAP cheat sheet chahiye?", "Us dost ko bhejo jo intraday me bina plan ghusta hai", "Day 20: Bollinger Bands", TAGS)
    cover = {"title": "VWAP", "hook": "Intraday ka fair price", "chart": {"mode": "custom", "data": "V", "lines": L(vw), "f": 400}}
    episode(19, "VWAP", "Bollinger Bands", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 20: Bollinger Bands
def day20():
    s = Series(100, seed=20)
    s.move(12, 104, noise=1.5)
    s.move(10, 101, noise=1.5)
    s.move(12, 102.2, noise=0.25)          # squeeze
    s.move(10, 111, noise=0.6)             # expansion
    c = s.c
    up, mid, dn = boll(c)
    K = 32
    data = {"B": {"c": c[-K:], "o0": c[-K - 1]}}
    u, m, d = tail(up, K), tail(mid, K), tail(dn, K)
    L = [{"vals": u, "col": "txt", "w": 3, "label": "UPPER"}, {"vals": m, "col": "gold", "w": 3, "dash": True}, {"vals": d, "col": "txt", "w": 3, "label": "LOWER"}]
    sq = min(range(8, 24), key=lambda i: (u[i] - d[i]) if u[i] and d[i] else 99)
    t2 = Series(98, seed=202)
    t2.move(18, 108, noise=0.4)
    t2.move(14, 115, noise=0.4)
    t2.move(10, 121, noise=0.4)
    tc = t2.c
    tu, tm, td = boll(tc)
    data["W"] = {"c": tc[-K:], "o0": tc[-K - 1]}
    LW = [{"vals": tail(tu, K), "col": "txt", "w": 3, "label": "UPPER"}, {"vals": tail(tm, K), "col": "gold", "w": 3, "dash": True}, {"vals": tail(td, K), "col": "txt", "w": 3}]
    sc = [
        scene("Price ke dono taraf do lines. Kabhi *chaudi*, kabhi bilkul *sikud* jaati hain. Ye sikudna kya bata raha hai?",
              "[curious] प्राइस के दोनों तरफ़ दो लाइन्स। कभी चौड़ी, कभी बिल्कुल सिकुड़ जाती हैं। ये सिकुड़ना क्या बता रहा है?",
              chart("B", "Kabhi chaudi, kabhi *patli*", lines=L), mn=4.6),
        day_scene(20, "Bollinger Bands", "बोलिंजर बैंड्स"),
        scene("Beech me twenty day average. Upar aur neeche do bands, jo batate hain price kitna *uchhal-kood* kar raha hai. Isse volatility kehte hain.",
              "[warmly] बीच में ट्वेंटी डे एवरेज। ऊपर और नीचे दो बैंड्स, जो बताते हैं प्राइस कितना उछल कूद कर रहा है। इसे वोलैटिलिटी कहते हैं।",
              chart("B", "Bands = *volatility*", lines=L)),
        scene("Jab bands *sikud* jaate hain, market shaant hai. Ye squeeze hai. Aur shaanti ke baad aksar bada move aata hai.",
              "[confident] जब बैंड्स सिकुड़ जाते हैं, मार्केट शांत है। ये स्क्वीज़ है। और शांति के बाद अक्सर बड़ा मूव आता है।",
              chart("B", "*Squeeze* = shaanti", lines=L, callouts=[{"i": sq, "p": max(x for x in u if x) + 0.2, "text": "SQUEEZE", "col": "gold", "at": sq}])),
        scene("Rubber band khincho, chhodo, to wo *zor se* bhaagta hai. Squeeze ke baad bands phir chaude hote hain.",
              "[excited] रबर बैंड खींचो, छोड़ो, तो वो ज़ोर से भागता है! स्क्वीज़ के बाद बैंड्स फिर चौड़े होते हैं।",
              title(("Rubber band", "thin"), ("Squeeze → *Move*", "acc", 120))),
        scene("Sabse badi galti: upper band chhua, to bech do. Strong trend me price upper band pe *chalta* rehta hai, hafton tak.",
              "[serious] सबसे बड़ी ग़लती: अपर बैंड छुआ, तो बेच दो। स्ट्रॉन्ग ट्रेंड में प्राइस अपर बैंड पे चलता रहता है, हफ़्तों तक।",
              chart("W", "Upper band = *bechna?* Nahi", hstyle="red", lines=LW)),
        scene("Aur squeeze direction nahi batata. Move upar bhi ho sakta hai, neeche bhi. Direction ke liye *breakout* dekho.",
              "और स्क्वीज़ डायरेक्शन नहीं बताता। मूव ऊपर भी हो सकता है, नीचे भी। डायरेक्शन के लिए ब्रेकआउट देखो।",
              title(("Squeeze", "big", 110), ("direction *nahi* batata", "thin"))),
        pdf_scene("BANDS", "Bollinger Sheet", "Bollinger bands ki cheat sheet chahiye? Comment karo *BANDS*.",
                  "बोलिंजर बैंड्स की चीट शीट चाहिए? कमेंट करो बैंड्स।"),
        done_scene(20, "Gap Up aur Gap Down", "गैप अप और गैप डाउन", "Raat bhar me kya badla?", "रात भर में क्या बदला?"),
    ]
    cap = caption("Bands sikud gaye. Toofan aane wala hai? 🌀", 20, "BOLLINGER BANDS",
                  ["📏 Beech me 20 MA, upar-neeche bands = volatility", "🤏 Squeeze = market shaant, aksar bade move se pehle",
                   "🎯 Rubber band: khincho, chhodo, zor se bhaagta hai", "⚠️ Upper band chhua = bechna nahi, strong trend me band pe chalta hai",
                   "🧭 Squeeze direction nahi batata"],
                  "BANDS", "Bollinger cheat sheet chahiye?", "Us dost ko bhejo jo upper band pe bech deta hai", "Day 21: Gap Up aur Gap Down", TAGS)
    cover = {"title": "Bollinger Bands", "hook": "Volatility ka rubber band", "chart": {"mode": "custom", "data": "B", "lines": L, "f": 400}}
    episode(20, "Bollinger Bands", "Gap Up aur Gap Down", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 21: Gaps
def day21():
    s = Series(100, seed=21)
    s.move(8, 103, noise=0.4)
    g = s.candle(106.2, 108.4, 105.8, 107.9, vol=120)     # gap up that holds
    s.move(6, 111, noise=0.4)
    hold = s.data()
    f = Series(100, seed=211)
    f.move(8, 103, noise=0.4)
    fg = f.candle(106.0, 106.5, 104.2, 104.5, vol=110)    # gap up that fills
    f.move(3, 103.1, noise=0.3)
    f.move(4, 101.8, noise=0.4)
    fill = f.data()
    d = Series(110, seed=212)
    d.move(8, 107, noise=0.4)
    dg = d.candle(103.5, 104.1, 102.2, 102.6, vol=120)    # gap down
    d.move(6, 99, noise=0.4)
    down = d.data()
    data = {"U": hold, "F": fill, "D": down}
    zone = lambda lo, hi, cc, lb="GAP": {"lo": lo, "hi": hi, "col": cc, "label": lb}
    sc = [
        scene("Kal share *103* pe band hua. Aaj seedha *106* pe khula. Beech ke teen rupaye kahan gaye?",
              "[curious] कल शेयर एक सौ तीन पे बंद हुआ। आज सीधा एक सौ छह पे खुला। बीच के तीन रुपये कहाँ गए?",
              chart("U", "Beech me *khaali* jagah?", to=g + 1, zoomTo=[g, 104.5, 1.5]), mn=4.6),
        day_scene(21, "Gap Up aur Gap Down", "गैप अप और गैप डाउन"),
        scene("Ye hai *gap*. Market band hone ke baad raat bhar khabrein aati hain: result, global market, koi bada announcement. Subah price seedha naye level pe khulta hai.",
              "[warmly] ये है गैप। मार्केट बंद होने के बाद रात भर ख़बरें आती हैं: रिज़ल्ट, ग्लोबल मार्केट, कोई बड़ा अनाउंसमेंट। सुबह प्राइस सीधा नए लेवल पे खुलता है।",
              chart("U", "Gap = *raat ki khabar*", to=g + 1, zones=[zone(103, 106.2, "gold")])),
        scene("Gap up: aaj ka open kal ke high se upar. Gap down: kal ke low se *neeche*.",
              "[confident] गैप अप: आज का ओपन कल के हाई से ऊपर। गैप डाउन: कल के लो से नीचे।",
              chart("U", "*Gap up*", zones=[zone(103, 106.2, "green")]),
              chart("D", "*Gap down*", hstyle="red", zones=[zone(103.5, 107, "red")], at=0.5)),
        scene("Ab asli sawaal: gap *tika* ya *bhara*? Agar price gap ke upar tika, to buyers serious hain.",
              "[excited] अब असली सवाल: गैप टिका या भरा? अगर प्राइस गैप के ऊपर टिका, तो बायर्स सीरियस हैं।",
              chart("U", "Gap *tika*", zones=[zone(103, 106.2, "green")], vol=True,
                    callouts=[{"i": g + 4, "p": 112, "text": "TIKA", "col": "green", "at": g + 4}])),
        scene("Par kai baar price wapas aa ke gap ko *bhar* deta hai. Jo khulte hi kood pade, wo phans gaye. Isse gap fill kehte hain.",
              "[serious] पर कई बार प्राइस वापस आ के गैप को भर देता है। जो खुलते ही कूद पड़े, वो फँस गए। इसे गैप फ़िल कहते हैं।",
              chart("F", "Gap *bhar* gaya", hstyle="red", zones=[zone(103, 106, "red")],
                    callouts=[{"i": fg + 4, "p": 100.6, "text": "GAP FILL", "col": "red", "at": fg + 4}])),
        scene("Isliye rule: khulte hi pehle pandrah minute *jaldi mat* karo. Dekho gap tik raha hai ya nahi.",
              "इसलिए रूल: खुलते ही पहले पंद्रह मिनट जल्दी मत करो। देखो गैप टिक रहा है या नहीं।",
              title(("Pehle 15 min", "big", 120), ("*Jaldi mat* karo", "acc", 110))),
        pdf_scene("GAP", "Gap Trading Sheet", "Gap ke types ki cheat sheet chahiye? Comment karo *GAP*.",
                  "गैप के टाइप्स की चीट शीट चाहिए? कमेंट करो गैप।"),
        scene("Aur week three complete! Indicators ho gaye. Ab aakhri hafta, sabse zaroori. Saath ho? Comment me likho *DONE*.",
              "[excited] और वीक थ्री कम्प्लीट! इंडिकेटर्स हो गए। अब आख़िरी हफ़्ता, सबसे ज़रूरी। साथ हो? कमेंट में लिखो डन!",
              title(("Week 3", "big", 140), ("*complete*", "acc", 140), ("Comment: DONE", "label")), mn=3.8),
        done_scene(21, "Stop Loss", "स्टॉप लॉस", "Week four: paisa bachana.", "वीक फ़ोर: पैसा बचाना।"),
    ]
    cap = caption("Kal 103 pe band, aaj 106 pe khula. Beech ke ₹3 kahan gaye? 🕳️", 21, "GAP UP AUR GAP DOWN",
                  ["🌙 Gap = raat bhar ki khabar (result, global market, announcement)", "⬆️ Gap up: open kal ke high se upar, ⬇️ Gap down: kal ke low se neeche",
                   "✅ Gap tika = buyers serious", "🔄 Gap fill = price wapas aa ke gap bhar deta hai", "⏱️ Pehle 15 minute jaldi mat karo",
                   "✅ Week 3 complete? Comment me likho DONE"],
                  "GAP", "Gap types cheat sheet chahiye?", "Us dost ko bhejo jo 9:15 pe hi kood padta hai", "Day 22: Stop Loss", TAGS)
    cover = {"title": "Gap Up & Gap Down", "hook": "Raat bhar me kya badla?", "chart": {"mode": "custom", "data": "U", "f": 400}}
    episode(21, "Gap Up aur Gap Down", "Stop Loss", cover, sc, cap, data)


if __name__ == "__main__":
    for fn in (day15, day16, day17, day18, day19, day20, day21):
        fn()
