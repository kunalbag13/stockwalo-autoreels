"""Week 2 (Day 8-14): candle patterns + chart patterns. Run: python tools/week2.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sgen import Series, caption, chart, day_scene, done_scene, episode, pdf_scene, scene, title  # noqa: E402

TAGS = "#PriceAction #CandlestickPatterns #StockMarketIndia #ChartPadhnaSeekho #Stockwalo"


# ---------------------------------------------------------------- Day 8: Doji
def day08():
    s = Series(100, seed=8)
    s.move(9, 108, noise=0.4)
    dj = s.candle(108.1, 109.6, 106.7, 108.15)          # doji at the top of a rally
    s.move(8, 102.5, noise=0.4)
    top = s.data()
    m = Series(100, seed=81)
    m.move(6, 103, noise=0.5)
    mdj = m.candle(103.0, 104.0, 102.0, 103.05)          # doji in the middle of nowhere
    m.move(6, 104.5, noise=0.6)
    mid = m.data()
    one = Series(100, seed=82)
    one.candle(100, 101.6, 98.4, 100.05)
    single = one.data(vol=False)
    data = {"T": top, "M": mid, "O": single}
    sc = [
        scene("Kal ke quiz ka jawab: *B, fake*. Volume gir raha tha, aur breakout ke saath *dum* nahi tha.",
              "[excited] कल के क्विज़ का जवाब: बी, फ़ेक! वॉल्यूम गिर रहा था, और ब्रेकआउट के साथ दम नहीं था।",
              title(("Quiz ka jawab", "label"), ("B · FAKE", "red", 170), ("Volume gir raha tha", "thin")), mn=4.6),
        scene("Ab ye candle dekho. Na upar gayi, na neeche. Ek *plus* jaisi. Iska matlab?",
              "[curious] अब ये कैंडल देखो। ना ऊपर गई, ना नीचे। एक प्लस जैसी। इसका मतलब?",
              chart("O", "Ye *plus* kya hai?", lo=97.8, hi=102.2, callouts=[{"i": 0, "p": 102.0, "text": "OPEN = CLOSE", "col": "gold", "at": 0.6}]),
              mn=4.2),
        day_scene(8, "Doji", "डोजी"),
        scene("Doji tab banta hai jab open aur close *lagbhag barabar* ho. Buyers ne upar dhakela, sellers ne neeche. Koi nahi jeeta.",
              "[warmly] डोजी तब बनता है जब ओपन और क्लोज़ लगभग बराबर हो। बायर्स ने ऊपर धकेला, सेलर्स ने नीचे। कोई नहीं जीता।",
              chart("O", "Open ≈ *Close*", lo=97.8, hi=102.2,
                    hlines=[{"p": 100.02, "col": "gold", "label": "OPEN = CLOSE", "at": 0.5}],
                    callouts=[{"i": 0, "p": 101.95, "text": "BUYERS", "col": "green", "at": 0.6}, {"i": 0, "p": 98.0, "text": "SELLERS", "col": "red", "at": 0.8}])),
        scene("Jaise rassi khench ki ladai, jisme rassi *beech me hi* ruk gayi. Doji matlab confusion.",
              "जैसे रस्सी खींच की लड़ाई, जिसमें रस्सी बीच में ही रुक गई। डोजी मतलब कन्फ़्यूज़न।",
              title(("Rassi khench", "thin"), ("*Barabar*", "acc", 170), ("Doji = confusion", "label"))),
        scene("Ab *jagah* dekho. Lambi teji ke baad top pe doji aaya. Buyers *thak* rahe hain, aur aage price gir gaya.",
              "[serious] अब जगह देखो। लंबी तेज़ी के बाद टॉप पे डोजी आया। बायर्स थक रहे हैं, और आगे प्राइस गिर गया।",
              chart("T", "Top pe doji = *thakaan*", hstyle="big",
                    marks=[{"i": dj, "pos": "h", "text": "DOJI", "col": "gold"}],
                    callouts=[{"i": dj + 5, "p": 101.8, "text": "PHIR GIRA", "col": "red", "at": dj + 5}])),
        scene("Par wahi doji beech me, bina kisi level ke? Uska *koi khaas matlab nahi*. Doji akela signal nahi hai.",
              "[serious] पर वही डोजी बीच में, बिना किसी लेवल के? उसका कोई ख़ास मतलब नहीं। डोजी अकेला सिग्नल नहीं है।",
              chart("M", "Beech ka doji = *shor*", hstyle="red",
                    marks=[{"i": mdj, "pos": "h", "text": "DOJI", "col": "mut"}])),
        scene("Sabse badi galti: doji dekha aur turant ulta trade le liya. Pehle *agli candle* ka confirmation dekho.",
              "[serious] सबसे बड़ी ग़लती: डोजी देखा और तुरंत उल्टा ट्रेड ले लिया। पहले अगली कैंडल का कन्फ़र्मेशन देखो।",
              title(("Galti", "label"), ("Doji = turant *trade*", "big", 92), ("Pehle confirmation", "thin"))),
        pdf_scene("DOJI", "Doji Cheat Sheet", "Saare doji types ki cheat sheet chahiye? Comment karo *DOJI*, PDF DM me bhej denge.",
                  "डोजी के सारे टाइप्स की चीट शीट चाहिए? कमेंट करो डोजी, पी डी एफ़ डी एम में भेज देंगे।"),
        done_scene(8, "Hammer aur Shooting Star", "हैमर और शूटिंग स्टार", "Lambi wick kya bolti hai?", "लंबी विक क्या बोलती है?"),
    ]
    cap = caption("Na upar, na neeche. Ye ek candle kya bol rahi hai? 🤔", 8, "DOJI",
                  ["🧩 Kal ka quiz: jawab B · FAKE (volume gir raha tha)", "➕ Doji = open aur close lagbhag barabar",
                   "🪢 Buyers aur sellers ki ladai barabar = confusion", "📍 Top pe doji = thakaan ka ishaara", "⚠️ Doji akela signal nahi, agli candle ka confirmation dekho"],
                  "DOJI", "Doji cheat sheet chahiye?", "Us dost ko bhejo jo har doji pe ulta trade le leta hai", "Day 09: Hammer aur Shooting Star", TAGS)
    cover = {"title": "Doji", "hook": "Na upar, na neeche", "chart": {"mode": "custom", "data": "T", "f": 400}}
    episode(8, "Doji", "Hammer aur Shooting Star", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 9: Hammer + Shooting Star
def day09():
    s = Series(110, seed=9)
    s.move(9, 101.5, noise=0.4)
    hm = s.candle(101.3, 101.9, 97.6, 101.6, vol=80)     # hammer at the bottom
    s.move(8, 107, noise=0.4)
    ham = s.data()
    t = Series(100, seed=91)
    t.move(9, 108.5, noise=0.4)
    ss = t.candle(108.6, 112.4, 108.2, 108.3, vol=80)     # shooting star at the top
    t.move(8, 103, noise=0.4)
    star = t.data()
    data = {"H": ham, "S": star}
    sc = [
        scene("Share gir raha tha. Phir ek candle aayi, jiski *neeche lambi poonchh* thi. Aur girna ruk gaya. Kyun?",
              "[curious] शेयर गिर रहा था। फिर एक कैंडल आई, जिसकी नीचे लंबी पूँछ थी। और गिरना रुक गया। क्यों?",
              chart("H", "Lambi poonchh = *?*", marks=[{"i": hm, "pos": "l", "text": "?", "col": "gold"}]), mn=4.6),
        scene("Kyunki wick ek *kahani* sunati hai. Aaj seekhenge do sabse kaam ki candles.",
              "क्योंकि विक एक कहानी सुनाती है। आज सीखेंगे दो सबसे काम की कैंडल्स।",
              title(("Wick sunati hai", "thin"), ("*Kahani*", "acc", 170))),
        day_scene(9, "Hammer aur Shooting Star", "हैमर और शूटिंग स्टार"),
        scene("Hammer: chhoti body upar, aur neeche wick body se *kam se kam do guna* lambi. Sellers ne neeche dhakela, buyers ne wapas kheench liya.",
              "[warmly] हैमर: छोटी बॉडी ऊपर, और नीचे विक बॉडी से कम से कम दो गुना लंबी। सेलर्स ने नीचे धकेला, बायर्स ने वापस खींच लिया।",
              chart("H", "*Hammer* = neeche rejection", zoomTo=[hm, 100, 1.5], marks=[{"i": hm, "pos": "l", "text": "HAMMER", "col": "green"}])),
        scene("Ye kaam ka tab hai jab girte market ke *neeche*, support pe aaye. Wahan ye buyers ki wapsi ka ishaara hai.",
              "[confident] ये काम का तब है जब गिरते मार्केट के नीचे, सपोर्ट पे आए। वहाँ ये बायर्स की वापसी का इशारा है।",
              chart("H", "Neeche ka hammer = *wapsi?*", zones=[{"lo": 97.5, "hi": 98.6, "col": "green", "label": "SUPPORT"}],
                    callouts=[{"i": hm + 6, "p": 108.2, "text": "BUYERS WAPAS", "col": "green", "at": hm + 6}])),
        scene("Shooting star bilkul ulta: lambi wick *upar*. Teji ke top pe buyers ne upar dhakela, par sellers ne neeche patak diya.",
              "[serious] शूटिंग स्टार बिल्कुल उल्टा: लंबी विक ऊपर। तेज़ी के टॉप पे बायर्स ने ऊपर धकेला, पर सेलर्स ने नीचे पटक दिया।",
              chart("S", "*Shooting Star* = upar rejection", hstyle="red", marks=[{"i": ss, "pos": "h", "text": "STAR", "col": "red"}],
                    callouts=[{"i": ss + 6, "p": 101.8, "text": "SELLERS HAAVI", "col": "red", "at": ss + 6}])),
        scene("Yaad rakhne ka tareeka: wick jis taraf lambi, price *usi taraf se bhagaya* gaya.",
              "याद रखने का तरीक़ा: विक जिस तरफ़ लंबी, प्राइस उसी तरफ़ से भगाया गया।",
              title(("Ek line yaad rakho", "label"), ("Lambi wick =", "big", 96), ("*Rejection*", "acc", 150))),
        scene("Galti mat karna: hammer beech me, ya bina support ke, kuch nahi kehta. Aur hamesha *agli candle* ka confirmation dekho.",
              "[serious] ग़लती मत करना: हैमर बीच में, या बिना सपोर्ट के, कुछ नहीं कहता। और हमेशा अगली कैंडल का कन्फ़र्मेशन देखो।",
              title(("Jagah", "big", 120), ("+", "thin"), ("*Confirmation*", "acc", 120))),
        pdf_scene("HAMMER", "Hammer & Star Sheet", "Hammer aur shooting star ki cheat sheet chahiye? Comment karo *HAMMER*.",
                  "हैमर और शूटिंग स्टार की चीट शीट चाहिए? कमेंट करो हैमर।"),
        done_scene(9, "Engulfing", "एंगल्फ़िंग", "Jab ek candle doosri ko kha jaaye.", "जब एक कैंडल दूसरी को खा जाए।"),
    ]
    cap = caption("Ek lambi poonchh, aur girna ruk gaya. Kyun? 🔨", 9, "HAMMER AUR SHOOTING STAR",
                  ["🔨 Hammer: neeche lambi wick, girte market ke neeche, support pe", "🌠 Shooting Star: upar lambi wick, teji ke top pe",
                   "🧠 Wick jis taraf lambi, price usi taraf se bhagaya gaya", "⚠️ Jagah + agli candle ka confirmation zaroori"],
                  "HAMMER", "Hammer aur Star ki cheat sheet chahiye?", "Us dost ko bhejo jo wick ko ignore karta hai", "Day 10: Engulfing", TAGS)
    cover = {"title": "Hammer & Shooting Star", "hook": "Lambi wick ka raaz", "chart": {"mode": "custom", "data": "H", "f": 400}}
    episode(9, "Hammer aur Shooting Star", "Engulfing", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 10: Engulfing
def day10():
    s = Series(110, seed=10)
    s.move(9, 102.4, noise=0.35)
    r = s.candle(102.6, 102.9, 101.7, 101.9, vol=45)
    g = s.candle(101.6, 104.1, 101.4, 103.9, vol=95)    # bullish engulfing
    s.move(7, 108, noise=0.4)
    bull = s.data()
    t = Series(100, seed=101)
    t.move(9, 107.6, noise=0.35)
    t.candle(107.4, 108.3, 107.2, 108.1, vol=45)
    br = t.candle(108.4, 108.6, 105.6, 105.9, vol=95)  # bearish engulfing
    t.move(7, 101.5, noise=0.4)
    bear = t.data()
    data = {"B": bull, "R": bear}
    sc = [
        scene("Ek chhoti laal candle. Agle din ek *badi hari* candle, jisne poori laal candle ko dhak liya. Ye kya hua?",
              "[curious] एक छोटी लाल कैंडल। अगले दिन एक बड़ी हरी कैंडल, जिसने पूरी लाल कैंडल को ढक लिया। ये क्या हुआ?",
              chart("B", "Badi candle ne *kha liya*", to=g + 1, zoomTo=[g, 102.8, 1.6]), mn=4.6),
        scene("Isse kehte hain *engulfing*. Matlab nigal jaana.",
              "इसे कहते हैं एंगल्फ़िंग। मतलब निगल जाना।",
              title(("Isse kehte hain", "thin"), ("Engulfing", "acc", 150), ("= nigal jaana", "label"))),
        day_scene(10, "Engulfing", "एंगल्फ़िंग"),
        scene("Bullish engulfing: girte trend me, hari candle ki body pichhli laal body ko *poora dhak* le. Sellers se control buyers ke paas.",
              "[warmly] बुलिश एंगल्फ़िंग: गिरते ट्रेंड में, हरी कैंडल की बॉडी पिछली लाल बॉडी को पूरा ढक ले। सेलर्स से कंट्रोल बायर्स के पास।",
              chart("B", "*Bullish* Engulfing", marks=[{"i": g, "pos": "l", "text": "ENGULF", "col": "green"}],
                    callouts=[{"i": g + 5, "p": 108.6, "text": "CONTROL BADLA", "col": "green", "at": g + 5}])),
        scene("Aur volume dekho. Engulfing wale din volume *zyada* ho, to signal aur mazboot.",
              "[confident] और वॉल्यूम देखो। एंगल्फ़िंग वाले दिन वॉल्यूम ज़्यादा हो, तो सिग्नल और मज़बूत।",
              chart("B", "Volume = *dum*", vol=True, callouts=[{"i": g, "p": 99.0, "text": "VOLUME ZYADA", "col": "green", "at": g + 0.3}])),
        scene("Bearish engulfing ulta hai: teji ke top pe, badi laal candle pichhli hari ko *nigal* jaaye. Ab sellers haavi.",
              "[serious] बेयरिश एंगल्फ़िंग उल्टा है: तेज़ी के टॉप पे, बड़ी लाल कैंडल पिछली हरी को निगल जाए। अब सेलर्स हावी।",
              chart("R", "*Bearish* Engulfing", hstyle="red", marks=[{"i": br, "pos": "h", "text": "ENGULF", "col": "red"}],
                    callouts=[{"i": br + 5, "p": 101.0, "text": "SELLERS HAAVI", "col": "red", "at": br + 5}])),
        scene("Cricket jaisa socho: ek over me pichhle over se *double* run. Match ka mood badal gaya.",
              "क्रिकेट जैसा सोचो: एक ओवर में पिछले ओवर से डबल रन। मैच का मूड बदल गया।",
              title(("Ek over me", "thin"), ("*Double* run", "acc", 150), ("= mood badla", "label"))),
        scene("Par dhyan do: body se body dhakni chahiye, sirf wick nahi. Aur trend ke *end* pe aaye, tabhi matlab hai.",
              "[serious] पर ध्यान दो: बॉडी से बॉडी ढकनी चाहिए, सिर्फ़ विक नहीं। और ट्रेंड के एंड पे आए, तभी मतलब है।",
              title(("Body se body", "big", 110), ("Trend ke *end* pe", "acc", 110))),
        pdf_scene("ENGULF", "Engulfing Cheat Sheet", "Engulfing ki cheat sheet chahiye? Comment karo *ENGULF*, PDF DM me.",
                  "एंगल्फ़िंग की चीट शीट चाहिए? कमेंट करो एंगल्फ़, पी डी एफ़ डी एम में।"),
        done_scene(10, "Inside Bar", "इनसाइड बार", "Market saans le raha hai.", "मार्केट साँस ले रहा है।"),
    ]
    cap = caption("Ek candle ne doosri ko poora nigal liya 😮", 10, "ENGULFING",
                  ["🟩 Bullish engulfing: girte trend ke end pe badi hari body, laal body ko dhak le", "🟥 Bearish engulfing: teji ke top pe badi laal body",
                   "📊 Engulfing wale din volume zyada = signal mazboot", "⚠️ Body se body dhakni chahiye, sirf wick nahi"],
                  "ENGULF", "Engulfing cheat sheet chahiye?", "Us dost ko bhejo jo candle size nahi dekhta", "Day 11: Inside Bar", TAGS)
    cover = {"title": "Engulfing", "hook": "Ek candle ne doosri ko kha liya", "chart": {"mode": "custom", "data": "B", "f": 400}}
    episode(10, "Engulfing", "Inside Bar", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 11: Inside Bar
def day11():
    s = Series(100, seed=11)
    s.move(8, 106, noise=0.4)
    mo = s.candle(105.8, 109.2, 105.4, 108.6, vol=90)    # mother bar
    ib1 = s.candle(108.5, 108.9, 106.6, 107.3, vol=40)    # inside bar
    ib2 = s.candle(107.3, 108.4, 106.9, 108.0, vol=35)    # second inside bar
    bo = s.candle(108.1, 110.6, 107.9, 110.3, vol=85)     # breakout above mother high
    s.move(6, 113, noise=0.4)
    up = s.data()
    f = Series(100, seed=111)
    f.move(8, 106, noise=0.4)
    fmo = f.candle(105.8, 109.2, 105.4, 108.6, vol=90)
    f.candle(108.5, 108.9, 106.6, 107.3, vol=40)
    fbo = f.candle(107.2, 107.4, 104.6, 104.9, vol=80)    # breaks the mother low instead
    f.move(6, 101, noise=0.4)
    dn = f.data()
    data = {"I": up, "F": dn}
    zone = {"lo": 105.4, "hi": 109.2, "col": "gold", "label": "MOTHER BAR"}
    sc = [
        scene("Badi candle ke baad, agli candles uske *andar hi* simat gayi. Market ruk sa gaya. Ye toofan se pehle ki shanti hai?",
              "[curious] बड़ी कैंडल के बाद, अगली कैंडल्स उसके अंदर ही सिमट गईं। मार्केट रुक सा गया। ये तूफ़ान से पहले की शांति है?",
              chart("I", "Andar *simat* gaya", to=ib2 + 1, zones=[dict(zone, label="")], zoomTo=[ib1, 107.5, 1.5]), mn=4.8),
        day_scene(11, "Inside Bar", "इनसाइड बार"),
        scene("Inside bar: wo candle jiska high aur low, pichhli badi candle ke *andar* ho. Us badi candle ko kehte hain mother bar.",
              "[warmly] इनसाइड बार: वो कैंडल जिसका हाई और लो, पिछली बड़ी कैंडल के अंदर हो। उस बड़ी कैंडल को कहते हैं मदर बार।",
              chart("I", "*Mother bar* ke andar", to=ib2 + 1, zones=[zone], marks=[{"i": ib1, "pos": "l", "text": "INSIDE", "col": "gold"}])),
        scene("Matlab market *saans* le raha hai. Na buyers jaldi me, na sellers. Volume bhi kam.",
              "मतलब मार्केट साँस ले रहा है। ना बायर्स जल्दी में, ना सेलर्स। वॉल्यूम भी कम।",
              chart("I", "Market *saans* le raha", to=ib2 + 1, vol=True, zones=[zone],
                    callouts=[{"i": ib2, "p": 103.8, "text": "VOLUME KAM", "col": "mut", "at": ib2 + 0.3}])),
        scene("Phir jab price mother bar ka *high tod* de, to wahi saans ek jhatke me nikalti hai.",
              "[excited] फिर जब प्राइस मदर बार का हाई तोड़ दे, तो वही साँस एक झटके में निकलती है!",
              chart("I", "High toota = *move*", zones=[zone], vol=True, callouts=[{"i": bo, "p": 111.6, "text": "BREAKOUT", "col": "green", "at": bo + 0.2}])),
        scene("Par direction pehle se tay nahi. Yahi setup *neeche* bhi toot sakta hai. Mother bar ka low toota, to girawat.",
              "[serious] पर डायरेक्शन पहले से तय नहीं। यही सेटअप नीचे भी टूट सकता है। मदर बार का लो टूटा, तो गिरावट।",
              chart("F", "Neeche bhi *toot* sakta hai", hstyle="red", zones=[zone], callouts=[{"i": fbo, "p": 103.4, "text": "LOW TOOTA", "col": "red", "at": fbo + 0.2}])),
        scene("Isliye inside bar pe andaaza mat lagao. Dono line likh lo, aur jo pehle toote, *uske saath* chalo.",
              "इसलिए इनसाइड बार पे अंदाज़ा मत लगाओ। दोनों लाइन लिख लो, और जो पहले टूटे, उसके साथ चलो।",
              title(("Andaaza nahi", "big", 110), ("Jo *pehle toote*", "acc", 110), ("uske saath", "thin"))),
        pdf_scene("INSIDE", "Inside Bar Sheet", "Inside bar ki cheat sheet chahiye? Comment karo *INSIDE*.",
                  "इनसाइड बार की चीट शीट चाहिए? कमेंट करो इनसाइड।"),
        done_scene(11, "Double Top aur Bottom", "डबल टॉप और बॉटम", "Do baar same jagah se palta.", "दो बार सेम जगह से पलटा।"),
    ]
    cap = caption("Market ruk gaya. Toofan se pehle ki shanti? 🌪️", 11, "INSIDE BAR",
                  ["📦 Inside bar: high aur low pichhli badi candle (mother bar) ke andar", "😮‍💨 Market saans le raha hai, volume kam",
                   "⬆️ Mother bar ka high toota = upar move", "⬇️ Low toota = neeche move", "🧭 Andaaza nahi, jo pehle toote uske saath"],
                  "INSIDE", "Inside bar cheat sheet chahiye?", "Us dost ko bhejo jo har ruke market me trade ghusa deta hai", "Day 12: Double Top aur Bottom", TAGS)
    cover = {"title": "Inside Bar", "hook": "Toofan se pehle ki shanti", "chart": {"mode": "custom", "data": "I", "f": 400}}
    episode(11, "Inside Bar", "Double Top aur Bottom", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 12: Double Top + Double Bottom
def day12():
    s = Series(100, seed=12)
    s.move(7, 110, noise=0.35)
    t1 = s.i()
    s.move(5, 105, noise=0.35)
    nk = s.i()
    s.move(5, 110.1, noise=0.35)
    t2 = s.i()
    s.move(4, 105.2, noise=0.35)
    s.move(2, 103.6, noise=0.2)
    br = s.i()
    s.move(5, 100.5, noise=0.35)
    top = s.data()
    b = Series(110, seed=121)
    b.move(7, 100, noise=0.35)
    b1 = b.i()
    b.move(5, 105, noise=0.35)
    b.move(5, 100.1, noise=0.35)
    b2 = b.i()
    b.move(4, 104.8, noise=0.35)
    b.move(2, 106.4, noise=0.2)
    bb = b.i()
    b.move(5, 109.5, noise=0.35)
    bot = b.data()
    data = {"T": top, "B": bot}
    sc = [
        scene("Price do baar *110* tak gaya, aur dono baar wahin se gir gaya. Ye ittefaq nahi hai.",
              "[curious] प्राइस दो बार एक सौ दस तक गया, और दोनों बार वहीं से गिर गया। ये इत्तेफ़ाक़ नहीं है।",
              chart("T", "Do baar *wahi* jagah", to=t2 + 3, hlines=[{"p": 110, "col": "red", "at": t2}]), mn=4.6),
        day_scene(12, "Double Top aur Bottom", "डबल टॉप और बॉटम"),
        scene("Double top: price ek high banata hai, girta hai, phir *wahi high* dobara chhoota hai aur fail ho jaata hai. Letter M jaisa.",
              "[warmly] डबल टॉप: प्राइस एक हाई बनाता है, गिरता है, फिर वही हाई दोबारा छूता है और फ़ेल हो जाता है। लेटर एम जैसा।",
              chart("T", "Double top = *M*", to=t2 + 3, zig={"pts": [[0, 100], [t1, 110.4, "TOP 1"], [nk, 104.8], [t2, 110.4, "TOP 2"]], "col": "gold"},
                    hlines=[{"p": 110, "col": "red", "at": t2}])),
        scene("Beech ka low hai *neckline*. Jab tak neckline nahi tooti, pattern poora nahi hua.",
              "[serious] बीच का लो है नेकलाइन। जब तक नेकलाइन नहीं टूटी, पैटर्न पूरा नहीं हुआ।",
              chart("T", "*Neckline* sabse zaroori", hlines=[{"p": 104.9, "col": "gold", "label": "NECKLINE", "at": nk}],
                    callouts=[{"i": br, "p": 101.6, "text": "NECKLINE TOOTI", "col": "red", "at": br + 0.2}])),
        scene("Double bottom iska ulta hai: do baar same support se uchhal, letter W. Neckline upar tooti, to buyers *jeet* gaye.",
              "[excited] डबल बॉटम इसका उल्टा है: दो बार सेम सपोर्ट से उछाल, लेटर डब्ल्यू। नेकलाइन ऊपर टूटी, तो बायर्स जीत गए।",
              chart("B", "Double bottom = *W*", hlines=[{"p": 105.1, "col": "gold", "label": "NECKLINE", "at": b1 + 5}],
                    zig={"pts": [[0, 110], [b1, 99.6, "BOTTOM 1"], [b1 + 5, 105.2], [b2, 99.6, "BOTTOM 2"]], "col": "green"},
                    callouts=[{"i": bb, "p": 108.2, "text": "NECKLINE TOOTI", "col": "green", "at": bb + 0.2}])),
        scene("Ise aise socho: deewar pe do baar sar maara, aur dono baar *wapas* aaye. Teesri baar log koshish hi nahi karte.",
              "इसे ऐसे सोचो: दीवार पे दो बार सर मारा, और दोनों बार वापस आए। तीसरी बार लोग कोशिश ही नहीं करते।",
              title(("Do baar takkar", "thin"), ("*Deewar*", "acc", 170), ("= mazboot level", "label"))),
        scene("Sabse common galti: doosra top banta dekh ke hi trade le lena. *Neckline tootne* ka intezaar karo, warna ye sirf range hai.",
              "[serious] सबसे कॉमन ग़लती: दूसरा टॉप बनता देख के ही ट्रेड ले लेना। नेकलाइन टूटने का इंतज़ार करो, वरना ये सिर्फ़ रेंज है।",
              title(("Galti", "label"), ("Neckline se *pehle*", "big", 100), ("trade lena", "thin"))),
        pdf_scene("DOUBLE", "Double Top & Bottom", "Double top aur bottom ki cheat sheet chahiye? Comment karo *DOUBLE*.",
                  "डबल टॉप और बॉटम की चीट शीट चाहिए? कमेंट करो डबल।"),
        done_scene(12, "Head and Shoulders", "हेड एंड शोल्डर्स", "Trend thakne ka sabse famous signal.", "ट्रेंड थकने का सबसे फ़ेमस सिग्नल।"),
    ]
    cap = caption("Do baar 110 tak gaya, dono baar gira. Ittefaq? 🤔", 12, "DOUBLE TOP AUR BOTTOM",
                  ["Ⓜ️ Double top: do baar same high, fail = letter M", "Ⓦ Double bottom: do baar same support se uchhal = letter W",
                   "📏 Neckline = beech ka low/high, pattern tab poora jab ye toote", "⚠️ Neckline tootne se pehle trade mat lo"],
                  "DOUBLE", "Double top/bottom cheat sheet chahiye?", "Us dost ko bhejo jo doosre top pe hi kood jaata hai", "Day 13: Head and Shoulders", TAGS)
    cover = {"title": "Double Top & Bottom", "hook": "Do baar same jagah se palta", "chart": {"mode": "custom", "data": "T", "f": 400}}
    episode(12, "Double Top aur Bottom", "Head and Shoulders", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 13: Head and Shoulders
def day13():
    s = Series(100, seed=13)
    s.move(5, 106, noise=0.3)
    ls = s.i()
    s.move(3, 103, noise=0.3)
    n1 = s.i()
    s.move(4, 110, noise=0.3)
    hd = s.i()
    s.move(4, 103.2, noise=0.3)
    n2 = s.i()
    s.move(3, 106.2, noise=0.3)
    rs = s.i()
    s.move(3, 103.4, noise=0.3)
    s.move(2, 101.4, noise=0.2)
    br = s.i()
    s.move(5, 97.5, noise=0.35)
    hs = s.data()
    data = {"H": hs}
    zz = {"pts": [[0, 100], [ls, 106.3, "LEFT"], [n1, 102.8], [hd, 110.4, "HEAD"], [n2, 103.0], [rs, 106.5, "RIGHT"]], "col": "gold"}
    sc = [
        scene("Ye chart dhyan se dekho. Ek kandha, ek sar, aur doosra kandha. Ye *insaan* ki shakal kyun bana raha hai?",
              "[curious] ये चार्ट ध्यान से देखो। एक कंधा, एक सर, और दूसरा कंधा। ये इंसान की शक्ल क्यों बना रहा है?",
              chart("H", "Kandha · Sar · *Kandha*", to=rs + 2, zig=zz), mn=4.8),
        day_scene(13, "Head and Shoulders", "हेड एंड शोल्डर्स"),
        scene("Head and shoulders: teen top. Beech wala sabse *ooncha*, yaani head. Dono taraf chhote tops, yaani shoulders.",
              "[warmly] हेड एंड शोल्डर्स: तीन टॉप। बीच वाला सबसे ऊँचा, यानी हेड। दोनों तरफ़ छोटे टॉप्स, यानी शोल्डर्स।",
              chart("H", "*3 top*, beech wala ooncha", to=rs + 2, zig=zz)),
        scene("Iska matlab? Right shoulder pe buyers pichhla high bhi *nahi* tod paaye. Trend ki saans phool rahi hai.",
              "[serious] इसका मतलब? राइट शोल्डर पे बायर्स पिछला हाई भी नहीं तोड़ पाए। ट्रेंड की साँस फूल रही है।",
              chart("H", "Buyers *thak* gaye", to=rs + 2, zig=zz, callouts=[{"i": rs, "p": 109.2, "text": "NAYA HIGH NAHI", "col": "red", "at": rs}])),
        scene("Dono neeche ke points jodo, to milti hai *neckline*. Yahi asli line hai.",
              "दोनों नीचे के पॉइंट्स जोड़ो, तो मिलती है नेकलाइन। यही असली लाइन है।",
              chart("H", "*Neckline*", to=rs + 3, zig=zz, hlines=[{"p": 102.9, "col": "gold", "label": "NECKLINE", "at": n2}])),
        scene("Neckline tooti, to pattern poora. Aksar price, neckline se head ki *doori jitna* neeche ja sakta hai.",
              "[serious] नेकलाइन टूटी, तो पैटर्न पूरा। अक्सर प्राइस, नेकलाइन से हेड की दूरी जितना नीचे जा सकता है।",
              chart("H", "Neckline tooti = *girawat*", hstyle="red", hlines=[{"p": 102.9, "col": "gold", "label": "NECKLINE"}],
                    callouts=[{"i": br, "p": 99.8, "text": "TOOTI", "col": "red", "at": br + 0.2}])),
        scene("Ulta version bhi hota hai: inverse head and shoulders, girte market ke *neeche*. Wo upar jaane ka ishaara hai.",
              "[confident] उल्टा वर्ज़न भी होता है: इनवर्स हेड एंड शोल्डर्स, गिरते मार्केट के नीचे। वो ऊपर जाने का इशारा है।",
              title(("Ulta bhi hota hai", "thin"), ("*Inverse* H&S", "acc", 130), ("= neeche se upar", "label"))),
        scene("Galti: har teen top ko head and shoulders bol dena. Pehle *trend* hona chahiye, aur neckline tootni chahiye.",
              "[serious] ग़लती: हर तीन टॉप को हेड एंड शोल्डर्स बोल देना। पहले ट्रेंड होना चाहिए, और नेकलाइन टूटनी चाहिए।",
              title(("Pehle *trend*", "big", 110), ("Phir *neckline* tooti", "acc", 100))),
        pdf_scene("HEAD", "Head & Shoulders", "Head and shoulders ki cheat sheet chahiye? Comment karo *HEAD*.",
                  "हेड एंड शोल्डर्स की चीट शीट चाहिए? कमेंट करो हेड।"),
        done_scene(13, "Triangle aur Flag", "ट्रायंगल और फ़्लैग", "Price ka spring dab raha hai.", "प्राइस का स्प्रिंग दब रहा है।"),
    ]
    cap = caption("Chart pe insaan ki shakal? Kandha, sar, kandha 👤", 13, "HEAD AND SHOULDERS",
                  ["👤 3 top: beech wala sabse ooncha (head), dono taraf shoulders", "😮‍💨 Right shoulder pe naya high nahi = buyers thak gaye",
                   "📏 Neckline tooti tab pattern poora", "🔄 Inverse H&S: girte market ke neeche, upar ka ishaara", "⚠️ Har 3 top H&S nahi hota"],
                  "HEAD", "H&S cheat sheet chahiye?", "Us dost ko bhejo jo har chart me patterns dhoondhta hai", "Day 14: Triangle aur Flag", TAGS)
    cover = {"title": "Head & Shoulders", "hook": "Trend thakne ka signal", "chart": {"mode": "custom", "data": "H", "to": 22, "zig": zz, "f": 400}}
    episode(13, "Head and Shoulders", "Triangle aur Flag", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 14: Triangle + Flag
def day14():
    s = Series(100, seed=14)
    for hi_, lo_ in [(110, 102), (109.8, 104), (109.9, 105.8), (110.0, 107.3)]:
        s.move(3, hi_, noise=0.2, vol=55)
        s.move(3, lo_, noise=0.2, vol=40)
    s.move(2, 109.6, noise=0.15, vol=35)
    br = s.candle(109.7, 112.3, 109.5, 112.0, vol=110)
    s.move(5, 115, noise=0.35, vol=70)
    tri = s.data()
    f = Series(100, seed=141)
    f.move(6, 112, noise=0.25, vol=95)
    pole = f.i()
    f.move(2, 110.6, noise=0.15, vol=40)
    f.move(2, 111.4, noise=0.15, vol=38)
    f.move(2, 109.8, noise=0.15, vol=36)
    f.move(2, 110.6, noise=0.15, vol=34)
    fb = f.candle(110.7, 113.4, 110.5, 113.1, vol=100)
    f.move(5, 117, noise=0.35, vol=70)
    flag = f.data()
    data = {"T": tri, "F": flag}
    sc = [
        scene("Price ka range har din *chhota* ho raha hai. Upar wahi deewar, neeche har baar ooncha floor. Jaise spring dab raha ho.",
              "[curious] प्राइस का रेंज हर दिन छोटा हो रहा है। ऊपर वही दीवार, नीचे हर बार ऊँचा फ़्लोर। जैसे स्प्रिंग दब रहा हो।",
              chart("T", "Spring *dab* raha hai", to=br, hlines=[{"p": 110.1, "col": "red", "at": 4}]), mn=4.8),
        day_scene(14, "Triangle aur Flag", "ट्रायंगल और फ़्लैग"),
        scene("Ascending triangle: upar flat resistance, neeche *higher lows*. Buyers har baar jaldi aa rahe hain.",
              "[warmly] असेंडिंग ट्रायंगल: ऊपर फ़्लैट रेज़िस्टेंस, नीचे हायर लोज़। बायर्स हर बार जल्दी आ रहे हैं।",
              chart("T", "Ascending *triangle*", to=br, hlines=[{"p": 110.1, "col": "red", "label": "RESISTANCE"}],
                    zig={"pts": [[5, 102], [11, 104], [17, 105.8], [23, 107.3]], "col": "green"})),
        scene("Spring jitna dabega, utna *uchhlega*. Volume sukhta hai, phir breakout pe volume ka dhamaka.",
              "[excited] स्प्रिंग जितना दबेगा, उतना उछलेगा! वॉल्यूम सूखता है, फिर ब्रेकआउट पे वॉल्यूम का धमाका।",
              chart("T", "Breakout = *dhamaka*", vol=True, hlines=[{"p": 110.1, "col": "red"}],
                    callouts=[{"i": br, "p": 113.6, "text": "BREAKOUT", "col": "green", "at": br + 0.2}])),
        scene("Flag: pehle ek tez seedha move, jaise *danda*. Phir chhota sa aaram, jaise jhanda. Phir usi direction me agla move.",
              "[confident] फ़्लैग: पहले एक तेज़ सीधा मूव, जैसे डंडा। फिर छोटा सा आराम, जैसे झंडा। फिर उसी डायरेक्शन में अगला मूव।",
              chart("F", "*Flag* = danda + jhanda", vol=True,
                    zones=[{"lo": 109.6, "hi": 111.6, "col": "gold", "label": "FLAG", "at": pole + 1}],
                    callouts=[{"i": pole - 2, "p": 113.4, "text": "POLE", "col": "green", "at": pole - 1}, {"i": fb, "p": 115.2, "text": "AGLA MOVE", "col": "green", "at": fb + 0.2}])),
        scene("Flag me aaram ke waqt volume *kam* hona chahiye. Aaram me bhaari selling ho, to wo flag nahi, khatra hai.",
              "[serious] फ़्लैग में आराम के वक़्त वॉल्यूम कम होना चाहिए। आराम में भारी सेलिंग हो, तो वो फ़्लैग नहीं, ख़तरा है।",
              title(("Aaram me", "thin"), ("Volume *kam*", "acc", 140), ("warna khatra", "red", 90))),
        scene("Aur breakout se pehle andar ghusna, andaaza hai. Pattern tabhi pakka jab *line toote*.",
              "और ब्रेकआउट से पहले अंदर घुसना, अंदाज़ा है। पैटर्न तभी पक्का जब लाइन टूटे।",
              title(("Pattern pakka", "thin"), ("Jab *line toote*", "acc", 120))),
        pdf_scene("FLAG", "Triangle & Flag Sheet", "Saare chart patterns ki cheat sheet chahiye? Comment karo *FLAG*.",
                  "सारे चार्ट पैटर्न्स की चीट शीट चाहिए? कमेंट करो फ़्लैग।"),
        scene("Aur week two complete! Candle patterns aur chart patterns, dono ho gaye. Saath ho? Comment me likho *DONE*.",
              "[excited] और वीक टू कम्प्लीट! कैंडल पैटर्न्स और चार्ट पैटर्न्स, दोनों हो गए। साथ हो? कमेंट में लिखो डन!",
              title(("Week 2", "big", 140), ("*complete*", "acc", 140), ("Comment: DONE", "label")), mn=3.8),
        done_scene(14, "Moving Average", "मूविंग एवरेज", "Week three: indicators shuru.", "वीक थ्री: इंडिकेटर्स शुरू।"),
    ]
    cap = caption("Range chhota, chhota, chhota… phir dhamaka 💥", 14, "TRIANGLE AUR FLAG",
                  ["🔺 Ascending triangle: flat resistance + higher lows", "🌀 Range dabta hai, volume sukhta hai, phir breakout pe volume ka dhamaka",
                   "🚩 Flag: tez move (pole) + chhota aaram (flag) + agla move", "⚠️ Line tootne se pehle entry = andaaza", "✅ Week 2 complete? Comment me likho DONE"],
                  "FLAG", "Chart patterns cheat sheet chahiye?", "Us dost ko bhejo jo breakout se pehle hi ghus jaata hai", "Day 15: Moving Average", TAGS)
    cover = {"title": "Triangle & Flag", "hook": "Price ka spring dab raha hai", "chart": {"mode": "custom", "data": "T", "f": 400}}
    episode(14, "Triangle aur Flag", "Moving Average", cover, sc, cap, data)


if __name__ == "__main__":
    for fn in (day08, day09, day10, day11, day12, day13, day14):
        fn()
