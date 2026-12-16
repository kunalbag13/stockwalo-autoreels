"""Week 4 (Day 22-30): risk, psychology, safety + finale. Run: python tools/week4.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sgen import Series, caption, chart, day_scene, done_scene, episode, pdf_scene, scene, title  # noqa: E402

TAGS = "#RiskManagement #TradingPsychology #StockMarketIndia #ChartPadhnaSeekho #Stockwalo"


def hl(p, col, label="", at=0):
    return {"p": p, "col": col, "label": label, "at": at}


def zone(lo, hi, col, label=""):
    return {"lo": lo, "hi": hi, "col": col, "label": label}


# ---------------------------------------------------------------- Day 22: Stop Loss
def day22():
    a = Series(100, seed=22)
    a.move(8, 104, noise=0.5)
    a.move(5, 101.2, noise=0.4)
    e = a.candle(101.0, 102.6, 100.6, 102.4, vol=70)           # entry candle near support
    a.move(3, 101.5, noise=0.3)
    a.move(4, 98.3, noise=0.3)                                  # breaks SL
    a.move(8, 90, noise=0.6)                                    # keeps falling
    data = {"S": a.data()}
    sc = [
        scene("Share *102* pe liya. Socha thoda gira hai, wapas aa jayega. Phir *95*. Phir *90*. Ab kya karoge?",
              "[curious] शेयर एक सौ दो पे लिया। सोचा थोड़ा गिरा है, वापस आ जाएगा। फिर पंचानवे। फिर नब्बे। अब क्या करोगे?",
              chart("S", "Wapas *aa jayega?*", hstyle="red", hlines=[hl(102.4, "gold", "ENTRY", e)]), mn=5.0),
        scene("Week four. Sabse zaroori hafta. Ab chart nahi, *paisa bachana* seekhenge.",
              "[serious] वीक फ़ोर। सबसे ज़रूरी हफ़्ता। अब चार्ट नहीं, पैसा बचाना सीखेंगे।",
              title(("Week 4", "label"), ("Paisa", "big", 130), ("*bachana*", "acc", 140))),
        day_scene(22, "Stop Loss", "स्टॉप लॉस"),
        scene("Stop loss matlab trade lene se *pehle* tay karna: price yahan aaya, to main galat hoon, aur main nikal jaunga.",
              "[warmly] स्टॉप लॉस मतलब ट्रेड लेने से पहले तय करना: प्राइस यहाँ आया, तो मैं ग़लत हूँ, और मैं निकल जाऊँगा।",
              title(("Trade se *pehle*", "acc", 110), ("tay karo:", "thin"), ("Kahan galat hoon?", "big", 96))),
        scene("Kahan lagayein? Random nahi. Support ke *thoda neeche*. Agar support hi toot gaya, to trade ka reason khatam.",
              "[confident] कहाँ लगाएँ? रैंडम नहीं। सपोर्ट के थोड़ा नीचे। अगर सपोर्ट ही टूट गया, तो ट्रेड का रीज़न ख़त्म।",
              chart("S", "Support ke *neeche* SL", to=e + 4, lo=98.5, hi=105.5, zones=[zone(100.6, 101.4, "green", "")],
                    hlines=[hl(102.4, "gold", "ENTRY", e), hl(99.8, "red", "STOP LOSS", e)])),
        scene("Dekho: SL pe nikle, to *chhota* loss. Nahi nikle, to price neeche hi chalta gaya. Chhota loss, bade loss se bachata hai.",
              "[serious] देखो: एस एल पे निकले, तो छोटा लॉस। नहीं निकले, तो प्राइस नीचे ही चलता गया। छोटा लॉस, बड़े लॉस से बचाता है।",
              chart("S", "Chhota loss vs *bada loss*", hstyle="red", zones=[zone(100.6, 101.4, "green", "")],
                    hlines=[hl(102.4, "gold", "ENTRY", e), hl(99.8, "red", "STOP LOSS", e)],
                    callouts=[{"i": e + 15, "p": 94, "text": "BINA SL", "col": "red", "at": e + 12}])),
        scene("Car ka brake socho. Brake isliye nahi hota ki gaadi dheemi chale. Brake hai, isliye tum *tez* chala paate ho.",
              "कार का ब्रेक सोचो। ब्रेक इसलिए नहीं होता कि गाड़ी धीमी चले। ब्रेक है, इसलिए तुम तेज़ चला पाते हो।",
              title(("Stop loss =", "thin"), ("*Brake*", "acc", 170))),
        scene("Sabse badi galti: SL lagaya, price paas aaya, aur SL *neeche khiska* diya. Ye stop loss nahi, umeed hai.",
              "[serious] सबसे बड़ी ग़लती: एस एल लगाया, प्राइस पास आया, और एस एल नीचे खिसका दिया। ये स्टॉप लॉस नहीं, उम्मीद है।",
              title(("SL khiskana", "big", 110), ("= *Umeed*", "red", 130))),
        pdf_scene("STOPLOSS", "Stop Loss Guide", "Stop loss kahan lagayein, uski cheat sheet chahiye? Comment karo *STOPLOSS*.",
                  "स्टॉप लॉस कहाँ लगाएँ, उसकी चीट शीट चाहिए? कमेंट करो स्टॉपलॉस।"),
        done_scene(22, "Risk Reward", "रिस्क रिवॉर्ड", "Aadhe trade haar ke bhi profit kaise?", "आधे ट्रेड हार के भी प्रॉफ़िट कैसे?"),
    ]
    cap = caption("102 pe liya… 95… 90… 'wapas aa jayega' 😶", 22, "STOP LOSS",
                  ["🛑 Stop loss = trade se PEHLE tay karo kahan galat ho", "📍 Random nahi, support ke thoda neeche", "✂️ Chhota loss, bade loss se bachata hai",
                   "🚗 SL = brake. Brake hai isliye tez chala paate ho", "⚠️ SL neeche khiskana = umeed, stop loss nahi"],
                  "STOPLOSS", "Stop loss cheat sheet chahiye?", "Us dost ko bhejo jo 'wapas aa jayega' bolta hai", "Day 23: Risk Reward", TAGS)
    cover = {"title": "Stop Loss", "hook": "Wapas aa jayega? Nahi.", "chart": {"mode": "custom", "data": "S", "hlines": [hl(102.4, "gold", "ENTRY")], "f": 400}}
    episode(22, "Stop Loss", "Risk Reward", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 23: Risk Reward
def day23():
    a = Series(100, seed=23)
    a.move(10, 106, noise=0.5)
    a.move(6, 101.2, noise=0.4)
    e = a.candle(101.0, 102.2, 100.7, 102.0, vol=60)
    a.move(12, 112.5, noise=0.5)
    data = {"R": a.data()}
    rz = [zone(98, 102, "red", "RISK ₹4"), zone(102, 110, "green", "REWARD ₹8")]
    sc = [
        scene("Das me se *chhe* trade haare. Phir bhi account profit me. Ye kaise possible hai?",
              "[curious] दस में से छह ट्रेड हारे। फिर भी अकाउंट प्रॉफ़िट में। ये कैसे पॉसिबल है?",
              title(("10 me se *6* haare", "big", 110), ("Phir bhi *profit?*", "acc", 110)), mn=4.4),
        day_scene(23, "Risk Reward", "रिस्क रिवॉर्ड"),
        scene("Risk matlab SL lagne pe kitna jaayega. Reward matlab target pe kitna aayega. Example: entry *102*, SL *98*, target *110*.",
              "[warmly] रिस्क मतलब एस एल लगने पे कितना जाएगा। रिवॉर्ड मतलब टारगेट पे कितना आएगा। एग्ज़ाम्पल: एंट्री एक सौ दो, एस एल अट्ठानवे, टारगेट एक सौ दस।",
              chart("R", "Risk vs *Reward*", to=e + 1, zones=rz, hlines=[hl(102, "gold", "ENTRY", e)])),
        scene("Risk chaar rupaye, reward aath. Yani ek ke badle *do*. Isse one is to two kehte hain.",
              "[confident] रिस्क चार रुपये, रिवॉर्ड आठ। यानी एक के बदले दो। इसे वन इज़ टू टू कहते हैं।",
              chart("R", "*1 : 2*", zones=rz, hlines=[hl(102, "gold", "ENTRY", e)])),
        scene("Ab maths. Das trade, har trade me risk ek unit. Chaar jeete, har ek pe do unit: *plus aath*. Chhe haare: *minus chhe*.",
              "[excited] अब मैथ्स। दस ट्रेड, हर ट्रेड में रिस्क एक यूनिट। चार जीते, हर एक पे दो यूनिट: प्लस आठ। छह हारे: माइनस छह।",
              title(("4 jeete × 2 = *+8*", "acc", 96), ("6 haare × 1 = −6", "red", 96), ("Net = +2", "big", 120))),
        scene("Haarne se zyada jeete nahi, phir bhi *plus*. Kyunki jeet badi thi, haar chhoti. Cricket me bhi, har ball pe six nahi chahiye.",
              "हारने से ज़्यादा जीते नहीं, फिर भी प्लस। क्योंकि जीत बड़ी थी, हार छोटी। क्रिकेट में भी, हर बॉल पे सिक्स नहीं चाहिए।",
              title(("Jeet *badi*", "acc", 130), ("Haar chhoti", "thin"))),
        scene("Ulta bhi sach hai: risk aath, reward chaar? Phir das me se saat jeet ke bhi *nuksaan* ho sakta hai. Trade se pehle hisaab karo.",
              "[serious] उल्टा भी सच है: रिस्क आठ, रिवॉर्ड चार? फिर दस में से सात जीत के भी नुक़सान हो सकता है। ट्रेड से पहले हिसाब करो।",
              title(("Risk 2, Reward 1?", "big", 96), ("*Jeet ke bhi* loss", "red", 110))),
        pdf_scene("RR", "Risk Reward Sheet", "Risk reward calculator wali cheat sheet chahiye? Comment karo *RR*.",
                  "रिस्क रिवॉर्ड कैलकुलेटर वाली चीट शीट चाहिए? कमेंट करो आर आर।"),
        done_scene(23, "Position Size", "पोज़िशन साइज़", "Kitne shares lene chahiye?", "कितने शेयर्स लेने चाहिए?"),
    ]
    cap = caption("10 me se 6 trade haare… phir bhi profit? 🤯", 23, "RISK REWARD",
                  ["⚖️ Risk = SL pe kitna jaayega, Reward = target pe kitna aayega", "📐 Risk ₹4, reward ₹8 = 1:2",
                   "🧮 10 trades, 4 jeete ×2 = +8, 6 haare ×1 = −6, net +2", "⚠️ Ulta RR me jeet ke bhi loss ho sakta hai", "📝 Trade se PEHLE hisaab karo"],
                  "RR", "Risk reward cheat sheet chahiye?", "Us dost ko bhejo jo bina target trade leta hai", "Day 24: Position Size", TAGS)
    cover = {"title": "Risk Reward", "hook": "Haar ke bhi profit", "chart": {"mode": "custom", "data": "R", "zones": rz, "f": 400}}
    episode(23, "Risk Reward", "Position Size", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 24: Position Size
def day24():
    sc = [
        scene("Do log. Same share, same entry, same stop loss. Ek ka chhota sa loss, doosre ka *aadha account* saaf. Fark kya tha?",
              "[curious] दो लोग। सेम शेयर, सेम एंट्री, सेम स्टॉप लॉस। एक का छोटा सा लॉस, दूसरे का आधा अकाउंट साफ़। फ़र्क़ क्या था?",
              title(("Same trade", "thin"), ("Ek: chhota loss", "big", 96), ("Doosra: *aadha account*", "red", 96)), mn=4.6),
        day_scene(24, "Position Size", "पोज़िशन साइज़"),
        scene("Fark tha *kitne shares* liye. Isse position size kehte hain. Aur ye andaaze se nahi, formula se aata hai.",
              "[warmly] फ़र्क़ था कितने शेयर्स लिए। इसे पोज़िशन साइज़ कहते हैं। और ये अंदाज़े से नहीं, फ़ॉर्मूला से आता है।",
              title(("Kitne shares?", "big", 120), ("= *Position size*", "acc", 110))),
        scene("Pehla rule: ek trade me poore account ka sirf *ek percent* risk. Example: account ek lakh, to ek trade me max hazaar rupaye ka risk.",
              "[confident] पहला रूल: एक ट्रेड में पूरे अकाउंट का सिर्फ़ एक परसेंट रिस्क। एग्ज़ाम्पल: अकाउंट एक लाख, तो एक ट्रेड में मैक्स हज़ार रुपये का रिस्क।",
              title(("₹1,00,000 account", "thin"), ("*1%* risk", "acc", 150), ("= ₹1,000 max", "big", 110))),
        scene("Ab entry do sau, SL ek sau nabbe. Ek share pe risk *das rupaye*. Hazaar ko das se bhaag do: *sau shares*. Bas.",
              "[excited] अब एंट्री दो सौ, एस एल एक सौ नब्बे। एक शेयर पे रिस्क दस रुपये। हज़ार को दस से भाग दो: सौ शेयर्स। बस!",
              title(("Entry 200 − SL 190 = ₹10", "big", 76), ("₹1,000 ÷ ₹10", "thin"), ("= *100 shares*", "acc", 130))),
        scene("Isse kya hua? Lagatar *das* trade bhi galat gaye, to account ka bas das percent gaya. Tum game me bane rahoge.",
              "इससे क्या हुआ? लगातार दस ट्रेड भी ग़लत गए, तो अकाउंट का बस दस परसेंट गया। तुम गेम में बने रहोगे।",
              title(("10 galat trade", "thin"), ("= sirf *~10%*", "acc", 130), ("Game me bane raho", "label"))),
        scene("Galti: SL bada hai, phir bhi utne hi shares. Ya zyada confidence me *double* quantity. Confidence se nahi, formula se lo.",
              "[serious] ग़लती: एस एल बड़ा है, फिर भी उतने ही शेयर्स। या ज़्यादा कॉन्फ़िडेंस में डबल क्वांटिटी। कॉन्फ़िडेंस से नहीं, फ़ॉर्मूला से लो।",
              title(("Confidence ≠", "thin"), ("*Quantity*", "red", 150))),
        scene("Formula yaad rakho: risk rupaye, bhaag, ek share ka risk. *Barabar* kitne shares.",
              "फ़ॉर्मूला याद रखो: रिस्क रुपये, भाग, एक शेयर का रिस्क। बराबर कितने शेयर्स।",
              title(("Shares =", "thin"), ("*Risk ₹ ÷ (Entry − SL)*", "acc", 84))),
        pdf_scene("SIZE", "Position Size Sheet", "Position size calculator ki cheat sheet chahiye? Comment karo *SIZE*.",
                  "पोज़िशन साइज़ कैलकुलेटर की चीट शीट चाहिए? कमेंट करो साइज़।"),
        done_scene(24, "Overtrading", "ओवरट्रेडिंग", "Zyada trade, zyada kamaai?", "ज़्यादा ट्रेड, ज़्यादा कमाई?"),
    ]
    cap = caption("Same trade, same SL. Ek ka chhota loss, doosre ka aadha account saaf 😳", 24, "POSITION SIZE",
                  ["📏 Fark = kitne shares liye (position size)", "1️⃣ Rule: ek trade me account ka max 1% risk",
                   "🧮 Example: ₹1 lakh account, 1% = ₹1,000, entry 200, SL 190 → 100 shares",
                   "🛡️ 10 galat trade bhi = sirf ~10% account", "⚠️ Confidence se nahi, formula se quantity lo"],
                  "SIZE", "Position size calculator sheet chahiye?", "Us dost ko bhejo jo full capital ek trade me lagata hai", "Day 25: Overtrading", TAGS)
    cover = {"title": "Position Size", "hook": "Kitne shares lene chahiye?", "chart": {"mode": "many", "f": 400}}
    episode(24, "Position Size", "Overtrading", cover, sc, cap, {})


# ---------------------------------------------------------------- Day 25: Overtrading
def day25():
    a = Series(100, seed=25)
    for to in (101.6, 99.4, 101.2, 99.0, 101.8, 99.6, 101.0, 99.2, 100.6):
        a.move(3, to, noise=0.6)
    data = {"C": a.data()}
    sc = [
        scene("Subah se *pandrah* trade. Har chhote move pe andar, bahar. Shaam ko dekha, account neeche. Kyun?",
              "[curious] सुबह से पंद्रह ट्रेड। हर छोटे मूव पे अंदर, बाहर। शाम को देखा, अकाउंट नीचे। क्यों?",
              chart("C", "15 trade, *ek din*", tag="SHARE · 5 MIN"), mn=4.4),
        day_scene(25, "Overtrading", "ओवरट्रेडिंग"),
        scene("Overtrading matlab plan se zyada trade lena. Bina setup ke, bas *bore* ho ke ya loss cover karne ke liye.",
              "[warmly] ओवरट्रेडिंग मतलब प्लान से ज़्यादा ट्रेड लेना। बिना सेटअप के, बस बोर हो के या लॉस कवर करने के लिए।",
              title(("Plan se zyada", "thin"), ("*Trade*", "acc", 170))),
        scene("Har trade pe brokerage, tax aur charges kat-te hain. Jitne zyada trade, utna zyada *kharcha*, chahe trade sahi ho ya galat.",
              "[serious] हर ट्रेड पे ब्रोकरेज, टैक्स और चार्जेज़ कटते हैं। जितने ज़्यादा ट्रेड, उतना ज़्यादा ख़र्चा, चाहे ट्रेड सही हो या ग़लत।",
              title(("Har trade =", "thin"), ("*Charges*", "red", 150), ("Brokerage + tax", "label"))),
        scene("Aur sideways market me har chhota move *shor* hai. Har shor pe trade, matlab har baar SL.",
              "और साइडवेज़ मार्केट में हर छोटा मूव शोर है। हर शोर पे ट्रेड, मतलब हर बार एस एल।",
              chart("C", "Sideways = *shor*", hstyle="red", tag="SHARE · 5 MIN", zones=[zone(99.0, 101.8, "red", "NO TRADE ZONE")])),
        scene("SEBI ki apni study: F and O me teen saal me *das me se nau* se zyada individual traders ne loss kiya. Zyada trade, zyada jeet nahi.",
              "[serious] सेबी की अपनी स्टडी: एफ़ एंड ओ में तीन साल में दस में से नौ से ज़्यादा इंडिविजुअल ट्रेडर्स ने लॉस किया। ज़्यादा ट्रेड, ज़्यादा जीत नहीं।",
              title(("SEBI study", "label"), ("*93%*", "red", 190), ("F&O traders ko loss (FY22-24)", "thin", 46))),
        scene("Shikari jaisa socho. Sher har hiran ke peeche nahi bhaagta. Wo *sahi mauke* ka wait karta hai.",
              "शिकारी जैसा सोचो। शेर हर हिरण के पीछे नहीं भागता। वो सही मौक़े का वेट करता है।",
              title(("Har move nahi", "thin"), ("*Sahi mauka*", "acc", 140))),
        scene("Rule: din ka max trade pehle tay karo, jaise do. Aur do loss ke baad, *screen band*.",
              "[confident] रूल: दिन का मैक्स ट्रेड पहले तय करो, जैसे दो। और दो लॉस के बाद, स्क्रीन बंद।",
              title(("Max 2 trade", "big", 120), ("2 loss = *screen band*", "acc", 100))),
        pdf_scene("OVER", "Overtrading Rules", "Overtrading rokne ke rules ki cheat sheet chahiye? Comment karo *OVER*.",
                  "ओवरट्रेडिंग रोकने के रूल्स की चीट शीट चाहिए? कमेंट करो ओवर।"),
        done_scene(25, "FOMO aur Revenge Trading", "फ़ोमो और रिवेंज ट्रेडिंग", "Dimaag ka sabse bada dushman.", "दिमाग़ का सबसे बड़ा दुश्मन।"),
    ]
    cap = caption("Subah se 15 trade. Shaam ko account neeche. Kyun? 📉", 25, "OVERTRADING",
                  ["🔁 Overtrading = plan se zyada trade, bina setup", "💸 Har trade pe brokerage, tax, charges", "〰️ Sideways me har chhota move shor hai",
                   "📊 SEBI study (Sep 2024): FY22-24 me 93% individual F&O traders ko loss", "🦁 Sher har hiran ke peeche nahi bhaagta",
                   "✋ Rule: max 2 trade, 2 loss = screen band"],
                  "OVER", "Overtrading rules sheet chahiye?", "Us dost ko bhejo jo din me 20 trade leta hai", "Day 26: FOMO aur Revenge Trading", TAGS)
    cover = {"title": "Overtrading", "hook": "Zyada trade = zyada kamaai?", "chart": {"mode": "custom", "data": "C", "f": 400}}
    episode(25, "Overtrading", "FOMO aur Revenge Trading", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 26: FOMO + Revenge
def day26():
    a = Series(100, seed=26)
    a.move(10, 101, noise=0.4)
    a.move(6, 112, noise=0.6, vol=110, vnoise=20)
    top = a.i()
    a.move(8, 103, noise=0.6)
    data = {"F": a.data()}
    sc = [
        scene("Share *ten percent* bhaag gaya. Group me sab bol rahe, abhi lo, chhoot jayega. Tumne top pe kharida. Aur phir?",
              "[curious] शेयर टेन परसेंट भाग गया। ग्रुप में सब बोल रहे, अभी लो, छूट जाएगा। तुमने टॉप पे ख़रीदा। और फिर?",
              chart("F", "Abhi lo, *chhoot jayega!*", hstyle="red", vol=True, marks=[{"i": top, "pos": "h", "text": "TUM YAHAN", "col": "red"}]), mn=5.0),
        day_scene(26, "FOMO aur Revenge Trading", "फ़ोमो और रिवेंज ट्रेडिंग"),
        scene("FOMO matlab fear of missing out. Chhootne ka darr. Ye darr tumse *bina plan* ke, upar ke price pe kharidwata hai.",
              "[warmly] फ़ोमो मतलब फ़ियर ऑफ़ मिसिंग आउट। छूटने का डर। ये डर तुमसे बिना प्लान के, ऊपर के प्राइस पे ख़रीदवाता है।",
              title(("FOMO =", "thin"), ("*Chhootne ka darr*", "acc", 110))),
        scene("Bus nikal gayi to peeche *daudte* nahi. Agli bus aayegi. Market me bhi roz naye mauke aate hain.",
              "बस निकल गई तो पीछे दौड़ते नहीं। अगली बस आएगी। मार्केट में भी रोज़ नए मौक़े आते हैं।",
              title(("Bus nikal gayi?", "thin"), ("*Agli aayegi*", "acc", 140))),
        scene("Ab doosra dushman: revenge trading. Loss hua, gussa aaya, turant *badi quantity* me trade, loss wapas lene ke liye.",
              "[serious] अब दूसरा दुश्मन: रिवेंज ट्रेडिंग। लॉस हुआ, ग़ुस्सा आया, तुरंत बड़ी क्वांटिटी में ट्रेड, लॉस वापस लेने के लिए।",
              title(("Loss → Gussa →", "big", 96), ("*Double quantity*", "red", 110))),
        scene("Aur aksar doosra loss pehle se *bada* hota hai. Kyunki ab tum chart nahi, apna gussa trade kar rahe ho.",
              "[serious] और अक्सर दूसरा लॉस पहले से बड़ा होता है। क्योंकि अब तुम चार्ट नहीं, अपना ग़ुस्सा ट्रेड कर रहे हो।",
              title(("Chart nahi,", "thin"), ("*Gussa* trade", "red", 140))),
        scene("Ilaaj simple hai: pehle se likha plan, aur loss ke baad *pandrah minute* ka break. Screen se door, paani piyo.",
              "[confident] इलाज सिंपल है: पहले से लिखा प्लान, और लॉस के बाद पंद्रह मिनट का ब्रेक। स्क्रीन से दूर, पानी पियो।",
              title(("Likha plan", "big", 110), ("+ Loss ke baad *15 min break*", "acc", 76))),
        pdf_scene("FOMO", "FOMO Control Sheet", "FOMO aur revenge trading rokne ki checklist chahiye? Comment karo *FOMO*.",
                  "फ़ोमो और रिवेंज ट्रेडिंग रोकने की चेकलिस्ट चाहिए? कमेंट करो फ़ोमो।"),
        done_scene(26, "Trading Journal", "ट्रेडिंग जर्नल", "Apni galtiyan pakdo.", "अपनी ग़लतियाँ पकड़ो।"),
    ]
    cap = caption("Group me sab bole 'abhi lo'… tumne top pe kharida 😬", 26, "FOMO AUR REVENGE TRADING",
                  ["😰 FOMO = chhootne ka darr, top pe kharidwata hai", "🚌 Bus nikal gayi? Agli aayegi", "😤 Revenge trading = loss ke baad gusse me badi quantity",
                   "📉 Doosra loss aksar pehle se bada", "🧘 Ilaaj: likha plan + loss ke baad 15 min break"],
                  "FOMO", "FOMO control checklist chahiye?", "Us dost ko bhejo jo group ki tip pe kood padta hai", "Day 27: Trading Journal", TAGS)
    cover = {"title": "FOMO & Revenge", "hook": "Dimaag ka dushman", "chart": {"mode": "custom", "data": "F", "f": 400}}
    episode(26, "FOMO aur Revenge Trading", "Trading Journal", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 27: Journal
def day27():
    sc = [
        scene("Har mahine wahi galti. Wahi loss. Par yaad hi nahi rehta ki galti *thi kya*. Kyunki likha hi nahi.",
              "[curious] हर महीने वही ग़लती। वही लॉस। पर याद ही नहीं रहता कि ग़लती थी क्या। क्योंकि लिखा ही नहीं।",
              title(("Har mahine", "thin"), ("*Wahi galti*", "red", 140)), mn=4.2),
        day_scene(27, "Trading Journal", "ट्रेडिंग जर्नल"),
        scene("Trading journal matlab har trade ki *diary*. Ek simple sheet bhi kaafi hai. Koi app zaroori nahi.",
              "[warmly] ट्रेडिंग जर्नल मतलब हर ट्रेड की डायरी। एक सिंपल शीट भी काफ़ी है। कोई ऐप ज़रूरी नहीं।",
              title(("Har trade ki", "thin"), ("*Diary*", "acc", 170))),
        scene("Kya likhna hai? Date, share, setup kya tha, entry, stop loss, target, aur *result*.",
              "[confident] क्या लिखना है? डेट, शेयर, सेटअप क्या था, एंट्री, स्टॉप लॉस, टारगेट, और रिज़ल्ट।",
              title(("Date · Share · Setup", "big", 80), ("Entry · SL · Target", "big", 80), ("*Result*", "acc", 120))),
        scene("Aur ek column jo log bhool jaate hain: *feeling*. Trade lete waqt darr tha, laalach tha, ya bore ho rahe the?",
              "और एक कॉलम जो लोग भूल जाते हैं: फ़ीलिंग। ट्रेड लेते वक़्त डर था, लालच था, या बोर हो रहे थे?",
              title(("+ Ek column:", "thin"), ("*Feeling*", "acc", 160), ("Darr · Laalach · Bore", "label"))),
        scene("Hafte ke end me padho. Pattern dikhega. Jaise, saare loss subah ke pehle pandrah minute me. Ya saare loss *FOMO* wale.",
              "[excited] हफ़्ते के एंड में पढ़ो। पैटर्न दिखेगा। जैसे, सारे लॉस सुबह के पहले पंद्रह मिनट में। या सारे लॉस फ़ोमो वाले।",
              title(("Weekend review", "label"), ("*Pattern* dikhega", "acc", 120))),
        scene("Cricket coach jaisa: match ki video dekh ke batata hai kaunsa shot galat tha. Journal tumhara *video replay* hai.",
              "क्रिकेट कोच जैसा: मैच की वीडियो देख के बताता है कौनसा शॉट ग़लत था। जर्नल तुम्हारा वीडियो रिप्ले है।",
              title(("Journal =", "thin"), ("*Replay*", "acc", 170))),
        scene("Galti: sirf profit wale trade likhna. Loss wale trade hi sabse *zyada sikhate* hain.",
              "[serious] ग़लती: सिर्फ़ प्रॉफ़िट वाले ट्रेड लिखना। लॉस वाले ट्रेड ही सबसे ज़्यादा सिखाते हैं।",
              title(("Loss wale trade", "big", 110), ("*Sabse zyada* sikhate", "acc", 100))),
        pdf_scene("JOURNAL", "Trading Journal Format", "Ready made journal format chahiye? Comment karo *JOURNAL*.",
                  "रेडी मेड जर्नल फ़ॉर्मेट चाहिए? कमेंट करो जर्नल।"),
        done_scene(27, "Paper Trading aur Backtest", "पेपर ट्रेडिंग और बैकटेस्ट", "Bina paisa lagaye practice.", "बिना पैसा लगाए प्रैक्टिस।"),
    ]
    cap = caption("Har mahine wahi galti, wahi loss. Kyunki likha hi nahi ✍️", 27, "TRADING JOURNAL",
                  ["📒 Journal = har trade ki diary, simple sheet kaafi hai", "🧾 Date, share, setup, entry, SL, target, result",
                   "💭 Ek column feeling ka: darr, laalach, bore", "🔍 Weekend pe padho, pattern dikhega", "⚠️ Loss wale trade zaroor likho"],
                  "JOURNAL", "Ready-made journal format chahiye?", "Us dost ko bhejo jo har mahine wahi galti karta hai", "Day 28: Paper Trading aur Backtest", TAGS)
    cover = {"title": "Trading Journal", "hook": "Apni galtiyan pakdo", "chart": {"mode": "many", "f": 400}}
    episode(27, "Trading Journal", "Paper Trading aur Backtest", cover, sc, cap, {})


# ---------------------------------------------------------------- Day 28: Practice
def day28():
    a = Series(100, seed=28)
    a.move(10, 103, noise=0.5)
    a.move(5, 100.6, noise=0.4)
    a.move(5, 104.8, noise=0.4)
    a.move(4, 103.2, noise=0.4)
    a.move(8, 109, noise=0.5)
    data = {"P": a.data()}
    half = 16
    sc = [
        scene("Driving test se pehle koi highway pe gaadi nahi chalata. Par trading me log *pehle din* asli paisa laga dete hain.",
              "[curious] ड्राइविंग टेस्ट से पहले कोई हाईवे पे गाड़ी नहीं चलाता। पर ट्रेडिंग में लोग पहले दिन असली पैसा लगा देते हैं।",
              title(("Pehle din", "thin"), ("*Asli paisa?*", "red", 140)), mn=4.4),
        day_scene(28, "Paper Trading aur Backtest", "पेपर ट्रेडिंग और बैकटेस्ट"),
        scene("Backtest matlab purane chart pe apna setup *check* karna. Chart ko peeche le jao, aur ek ek candle aage badhao.",
              "[warmly] बैकटेस्ट मतलब पुराने चार्ट पे अपना सेटअप चेक करना। चार्ट को पीछे ले जाओ, और एक एक कैंडल आगे बढ़ाओ।",
              chart("P", "Purana chart, *ek ek candle*", to=half)),
        scene("Har baar setup dikhe, likho: entry yahan, SL yahan. Phir aage badha ke dekho, kya hua. *Imaandari* se.",
              "[confident] हर बार सेटअप दिखे, लिखो: एंट्री यहाँ, एस एल यहाँ। फिर आगे बढ़ा के देखो, क्या हुआ। ईमानदारी से।",
              chart("P", "Entry, SL, *phir dekho*", hlines=[hl(101.2, "gold", "ENTRY", 16), hl(99.9, "red", "SL", 16)],
                    callouts=[{"i": 30, "p": 109.6, "text": "LIKHO", "col": "green", "at": 28}])),
        scene("Kam se kam *pachaas* example. Tab pata chalega ye setup kitni baar chalta hai, aur average risk reward kya hai.",
              "कम से कम पचास एग्ज़ाम्पल। तब पता चलेगा ये सेटअप कितनी बार चलता है, और एवरेज रिस्क रिवॉर्ड क्या है।",
              title(("Min *50* examples", "acc", 110), ("Kitni baar chala?", "thin"))),
        scene("Paper trading matlab live market me, par *bina paisa*. Kai platforms pe practice ya virtual mode milta hai. Ya ek notebook.",
              "[warmly] पेपर ट्रेडिंग मतलब लाइव मार्केट में, पर बिना पैसा। कई प्लेटफ़ॉर्म्स पे प्रैक्टिस या वर्चुअल मोड मिलता है। या एक नोटबुक।",
              title(("Live market,", "thin"), ("*Bina paisa*", "acc", 150))),
        scene("Par yaad rakho, paper me darr nahi hota. Isliye asli paise pe aao to *chhoti quantity* se shuru karo.",
              "[serious] पर याद रखो, पेपर में डर नहीं होता। इसलिए असली पैसे पे आओ तो छोटी क्वांटिटी से शुरू करो।",
              title(("Paper me", "thin"), ("*Darr nahi*", "red", 140), ("Asli me: chhoti quantity", "label"))),
        pdf_scene("PRACTICE", "Backtest Sheet", "Backtest karne ka step by step format chahiye? Comment karo *PRACTICE*.",
                  "बैकटेस्ट करने का स्टेप बाय स्टेप फ़ॉर्मेट चाहिए? कमेंट करो प्रैक्टिस।"),
        done_scene(28, "Tips Group Scam", "टिप्स ग्रुप स्कैम", "Sure shot tip? Pehle ye check karo.", "श्योर शॉट टिप? पहले ये चेक करो।"),
    ]
    cap = caption("Driving test se pehle highway? Trading me log yahi karte hain 🚗", 28, "PAPER TRADING AUR BACKTEST",
                  ["⏪ Backtest = purane chart pe ek ek candle aage badha ke setup check", "📝 Har setup pe entry, SL likho, phir dekho kya hua",
                   "🔢 Min 50 examples, tab pata chalega setup kaisa hai", "📄 Paper trading = live market, bina paisa",
                   "⚠️ Paper me darr nahi hota, asli me chhoti quantity se shuru"],
                  "PRACTICE", "Backtest format chahiye?", "Us dost ko bhejo jo pehle din F&O me ghus gaya", "Day 29: Tips Group Scam", TAGS)
    cover = {"title": "Paper Trading & Backtest", "hook": "Bina paisa practice", "chart": {"mode": "custom", "data": "P", "f": 400}}
    episode(28, "Paper Trading aur Backtest", "Tips Group Scam", cover, sc, cap, data)


# ---------------------------------------------------------------- Day 29: Tips scam
def day29():
    sc = [
        scene("Telegram pe message: *sure shot* tip, roz ka do percent pakka, VIP group sirf paanch hazaar me. Kya karoge?",
              "[curious] टेलीग्राम पे मैसेज: श्योर शॉट टिप, रोज़ का दो परसेंट पक्का, वी आई पी ग्रुप सिर्फ़ पाँच हज़ार में। क्या करोगे?",
              title(("*Sure shot* tip", "red", 110), ("Roz 2% pakka", "big", 100), ("VIP group ₹5,000", "label")), mn=4.8),
        day_scene(29, "Tips Group Scam", "टिप्स ग्रुप स्कैम"),
        scene("Pehla sach: market me *pakka* kuch nahi hota. Jo guaranteed return bole, wo ya to jhooth bol raha hai, ya tumhe bech raha hai.",
              "[serious] पहला सच: मार्केट में पक्का कुछ नहीं होता। जो गारंटीड रिटर्न बोले, वो या तो झूठ बोल रहा है, या तुम्हें बेच रहा है।",
              title(("Guaranteed return", "big", 100), ("= *Red flag*", "red", 140))),
        scene("Red flags: pakka profit, sirf winning trades ke screenshot, jaldi karo offer, aur paisa *UPI pe personal* account me.",
              "[confident] रेड फ़्लैग्स: पक्का प्रॉफ़िट, सिर्फ़ विनिंग ट्रेड्स के स्क्रीनशॉट, जल्दी करो ऑफ़र, और पैसा यू पी आई पे पर्सनल अकाउंट में।",
              title(("Pakka profit", "red", 84), ("Sirf winning screenshot", "red", 84), ("Jaldi karo offer", "red", 84), ("*Personal UPI*", "red", 84))),
        scene("Kaam ki baat: India me paise le ke stock advice sirf SEBI registered investment adviser ya *research analyst* de sakta hai.",
              "[warmly] काम की बात: इंडिया में पैसे ले के स्टॉक एडवाइस सिर्फ़ सेबी रजिस्टर्ड इन्वेस्टमेंट एडवाइज़र या रिसर्च एनालिस्ट दे सकता है।",
              title(("Paid advice =", "thin"), ("*SEBI registered*", "acc", 110), ("IA ya RA", "label"))),
        scene("Check kaise karein? SEBI ki website pe recognised intermediaries list hai. Unka *registration number* dalo, naam match karo.",
              "[confident] चेक कैसे करें? सेबी की वेबसाइट पे रिकग्नाइज़्ड इंटरमीडियरीज़ लिस्ट है। उनका रजिस्ट्रेशन नंबर डालो, नाम मैच करो।",
              title(("sebi.gov.in", "label"), ("Recognised *Intermediaries*", "acc", 84), ("Reg. no. + naam match", "thin"))),
        scene("Registration number nahi diya, ya list me nahi mila? *Ek rupaya* mat bhejo. Aur group me kisi ko OTP ya app access kabhi mat do.",
              "[serious] रजिस्ट्रेशन नंबर नहीं दिया, या लिस्ट में नहीं मिला? एक रुपया मत भेजो। और ग्रुप में किसी को ओ टी पी या ऐप एक्सेस कभी मत दो।",
              title(("List me nahi?", "thin"), ("*Ek rupaya mat bhejo*", "red", 100))),
        scene("Aur haan, Stockwalo bhi koi tip nahi deta. Hum sirf *chart padhna* sikhate hain, taaki tumhe kisi ki tip ki zaroorat hi na pade.",
              "और हाँ, स्टॉकवालो भी कोई टिप नहीं देता। हम सिर्फ़ चार्ट पढ़ना सिखाते हैं, ताकि तुम्हें किसी की टिप की ज़रूरत ही ना पड़े।",
              title(("No tips.", "big", 120), ("Sirf *chart padhna*", "acc", 110))),
        pdf_scene("SCAM", "Scam Check Sheet", "SEBI registration check karne ke steps chahiye? Comment karo *SCAM*.",
                  "सेबी रजिस्ट्रेशन चेक करने के स्टेप्स चाहिए? कमेंट करो स्कैम।"),
        done_scene(29, "Poori Checklist", "पूरी चेकलिस्ट", "Aakhri din. Sab ek jagah.", "आख़िरी दिन। सब एक जगह।"),
    ]
    cap = caption("'Sure shot tip, roz 2% pakka, VIP group ₹5,000' 🚩", 29, "TIPS GROUP SCAM",
                  ["❌ Market me guaranteed return nahi hota", "🚩 Red flags: pakka profit, sirf winning screenshots, jaldi karo, personal UPI",
                   "🪪 Paid stock advice sirf SEBI registered IA/RA de sakta hai", "🔍 sebi.gov.in → Recognised Intermediaries me reg. no. check karo",
                   "🔐 OTP / app access kabhi kisi ko mat do", "📚 Stockwalo tip nahi deta, chart padhna sikhata hai"],
                  "SCAM", "SEBI check steps chahiye?", "Us dost ko bhejo jo VIP tips group me paisa dene wala hai", "Day 30: Poori Checklist", TAGS)
    cover = {"title": "Tips Group Scam", "hook": "Sure shot tip? Pehle check", "chart": {"mode": "many", "f": 400}}
    episode(29, "Tips Group Scam", "Poori Checklist", cover, sc, cap, {})


# ---------------------------------------------------------------- Day 30: Checklist finale
def day30():
    a = Series(100, seed=30)
    a.move(10, 106, noise=0.5)
    a.move(5, 102.4, noise=0.4)
    h = a.candle(102.0, 103.4, 100.9, 103.1, vol=80)
    a.move(10, 110, noise=0.5)
    data = {"C": a.data()}
    sc = [
        scene("Tees din. Candle se le ke stop loss tak. Aaj sab kuch *ek checklist* me. Trade se pehle bas ye padho.",
              "[excited] तीस दिन। कैंडल से ले के स्टॉप लॉस तक। आज सब कुछ एक चेकलिस्ट में। ट्रेड से पहले बस ये पढ़ो।",
              title(("30 din", "big", 150), ("*Ek checklist*", "acc", 130)), mn=4.4),
        day_scene(30, "Poori Checklist", "पूरी चेकलिस्ट"),
        scene("Ek: *trend* kya hai? Bade timeframe pe higher highs, ya lower lows. Trend ke saath chalo.",
              "[confident] एक: ट्रेंड क्या है? बड़े टाइमफ़्रेम पे हायर हाईज़, या लोअर लोज़। ट्रेंड के साथ चलो।",
              chart("C", "1 · *Trend*", to=h - 5)),
        scene("Do: *level* kahan hai? Support ya resistance ke paas ho, beech me nahi.",
              "दो: लेवल कहाँ है? सपोर्ट या रेज़िस्टेंस के पास हो, बीच में नहीं।",
              chart("C", "2 · *Level*", to=h, zones=[zone(100.9, 102.2, "green", "SUPPORT")])),
        scene("Teen: *candle* confirm kar rahi hai? Hammer, engulfing, ya breakout. Aur chaar: *volume* saath hai?",
              "[excited] तीन: कैंडल कन्फ़र्म कर रही है? हैमर, एनगल्फ़िंग, या ब्रेकआउट। और चार: वॉल्यूम साथ है?",
              chart("C", "3 · *Candle* · 4 · *Volume*", to=h + 1, vol=True, zones=[zone(100.9, 102.2, "green", "SUPPORT")],
                    marks=[{"i": h, "pos": "l", "text": "CONFIRM", "col": "green"}])),
        scene("Paanch: stop loss kahan? Chhe: risk reward kam se kam *ek is to do*? Saat: position size, account ka max *ek percent* risk.",
              "[serious] पाँच: स्टॉप लॉस कहाँ? छह: रिस्क रिवॉर्ड कम से कम वन इज़ टू टू? सात: पोज़िशन साइज़, अकाउंट का मैक्स एक परसेंट रिस्क।",
              chart("C", "5 SL · 6 *1:2* · 7 *1%*", zones=[zone(99.8, 103.1, "red", "RISK"), zone(103.1, 109.7, "green", "REWARD")])),
        scene("Aur aakhri: aaj *dimaag* theek hai? FOMO, gussa, ya bore? To trade nahi. Saaton haan, tabhi trade.",
              "और आख़िरी: आज दिमाग़ ठीक है? फ़ोमो, ग़ुस्सा, या बोर? तो ट्रेड नहीं। सातों हाँ, तभी ट्रेड।",
              title(("Saaton *haan*", "acc", 130), ("tabhi trade", "big", 110))),
        pdf_scene("CHECKLIST", "Trade Checklist", "Poori checklist ek page pe chahiye, phone me save karne ke liye? Comment karo *CHECKLIST*.",
                  "पूरी चेकलिस्ट एक पेज पे चाहिए, फ़ोन में सेव करने के लिए? कमेंट करो चेकलिस्ट।"),
        scene("Tees din, tees concept. Agar tum yahan tak saath the, comment me likho *THIRTY*. Aur ye series us dost ko bhejo jise sach me trading seekhni hai.",
              "[excited] तीस दिन, तीस कॉन्सेप्ट। अगर तुम यहाँ तक साथ थे, कमेंट में लिखो थर्टी! और ये सीरीज़ उस दोस्त को भेजो जिसे सच में ट्रेडिंग सीखनी है।",
              title(("30/30", "big", 170), ("*complete*", "acc", 140), ("Comment: THIRTY", "label")), mn=5.0),
        scene("Chart Padhna Seekho, complete. Practice jaari rakho. Follow kar lo, agli series jaldi.",
              "[warmly] चार्ट पढ़ना सीखो, कम्प्लीट। प्रैक्टिस जारी रखो। फ़ॉलो कर लो, अगली सीरीज़ जल्दी।",
              {"type": "done"}, mn=5.0),
    ]
    cap = caption("30 din, 30 concepts. Trade se pehle bas ye 7 sawaal ✅", 30, "POORI CHECKLIST",
                  ["1️⃣ Trend kya hai?", "2️⃣ Level (support/resistance) ke paas ho?", "3️⃣ Candle confirm kar rahi hai?", "4️⃣ Volume saath hai?",
                   "5️⃣ Stop loss kahan? 6️⃣ Risk reward min 1:2?", "7️⃣ Position size: max 1% risk", "🧠 Dimaag theek? FOMO/gussa = no trade",
                   "🏁 30/30 complete? Comment me likho THIRTY"],
                  "CHECKLIST", "Poori checklist ek page pe chahiye?", "Ye series us dost ko bhejo jise sach me trading seekhni hai", "nayi series", TAGS)
    cover = {"title": "Poori Checklist", "hook": "Trade se pehle 7 sawaal", "chart": {"mode": "custom", "data": "C", "f": 400}}
    cap = cap.replace("➡️ Follow karo, kal nayi series", "➡️ Follow karo, agli series jaldi")
    episode(30, "Poori Checklist", "Complete", cover, sc, cap, data)


if __name__ == "__main__":
    for fn in (day22, day23, day24, day25, day26, day27, day28, day29, day30):
        fn()
