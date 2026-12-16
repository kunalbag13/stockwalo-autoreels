"""Cheat-sheet carousels for series days 7-30 (Tips template). Run: python tools/carousels2.py
Each one backs a comment keyword PDF and is posted at 10 AM the day after its reel."""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "content", "carousels")
NOTE = "Sirf education ke liye · Koi buy/sell advice nahi · @stockwalo"


def C(what, use, chart="many", tag="RULE"):
    return ("cu", what, use, chart, tag)


def W(wrong, right):
    return ("wr", wrong, right)


def make(name, title, hl, items, question, share, hook, tags, sub="CHEAT SHEET"):
    slides = [{"kind": "cover", "sub": sub, "title": title, "hl": hl, "note": "Swipe karo →", "count": len(items)}]
    for nm, it in items:
        if it[0] == "cu":
            slides.append({"kind": "item", "item": {"name": nm, "tag": it[4], "what": it[1], "use": it[2], "mock": "chart", "chart": it[3]}})
        else:
            slides.append({"kind": "item", "item": {"name": nm, "wrong": it[1], "right": it[2]}})
    slides.append({"kind": "cta", "question": question, "share": share, "note": NOTE})
    cap = f"{hook}\n\nSave karo, chart kholte waqt kaam aayega. 🔖\n\nSirf education ke liye. Koi buy/sell advice nahi.\n\n{tags} #stockmarket #trading #stockwalo #sharemarket"
    json.dump({"caption": cap, "slides": slides, "template": "Tips"}, open(os.path.join(OUT, f"{name}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[CAR]", name, len(slides), "slides")


S = "#technicalanalysis"
ALL = [
    ("breakout4", "*Breakout* asli ya fake? 4 checks", "Level toota… par tika ya nahi?", [
        ("Close dekho", C("Wick se level paar hona breakout nahi hai", "Candle level ke upar CLOSE hui? Tabhi gino")),
        ("Volume saath?", C("Asli breakout pe volume normal se zyada hota hai", "Kam volume ka breakout aksar fail hota hai", "many", "CHECK")),
        ("Retest", W("Toot-te hi kood pade", "Price wapas level pe aa ke tikta hai? Wo safe entry point hai")),
        ("Fakeout ka nishaan", W("Level ke upar gaya = pakka upar jaayega", "Upar ja ke turant wapas level ke neeche close = fakeout")),
    ], "Aapne kabhi *fakeout* pe trade liya?", "Us dost ko bhejo jo har breakout pe kood padta hai", "Breakout asli tha ya fake? Ye 4 checks karo 🚦", f"#breakout {S}"),
    ("doji4", "*Doji* ko kaise padhein", "Open = Close… ab kya?", [
        ("Doji kya hai", C("Open aur close lagbhag same, body bahut patli", "Buyers aur sellers ki ladai barabar")),
        ("Kahan bana?", W("Har doji pe reversal socha", "Trend ke top ya support pe doji = dhyan do, beech me = shor")),
        ("Confirmation", W("Doji dekhte hi trade", "Agli candle direction batati hai, uska wait karo")),
        ("Types", C("Dragonfly: lambi neeche wick, Gravestone: lambi upar wick", "Wick batati hai kis side ko reject kiya gaya", "many", "TYPE")),
    ], "Doji pe aap kya karte the?", "Us dost ko bhejo jo har plus sign pe trade leta hai", "Ek chhota sa plus sign, par bada sawaal ➕", f"#doji #candlestick {S}"),
    ("hammer4", "*Hammer* aur *Shooting Star*", "Lambi poonchh ka matlab", [
        ("Hammer", C("Chhoti body upar, lambi wick neeche (body se 2x)", "Neeche sellers ko reject kiya gaya")),
        ("Shooting Star", C("Chhoti body neeche, lambi wick upar", "Upar buyers ko reject kiya gaya", "many", "PATTERN")),
        ("Location", W("Kahin bhi bana, trade le liya", "Hammer support pe, shooting star resistance pe hi kaam ka")),
        ("Confirmation", W("Pattern bante hi entry", "Agli candle hammer ka high tode, tab confirm")),
    ], "Hammer ya Shooting Star, kaunsa zyada dikhta hai?", "Us dost ko bhejo jo candle ka naam yaad karta hai, jagah nahi", "Lambi poonchh wali candle kya bolti hai? 🔨", f"#hammer #candlestick {S}"),
    ("engulf4", "*Engulfing* pattern cheat sheet", "Badi candle ne chhoti ko kha liya", [
        ("Bullish Engulfing", C("Red candle ke baad badi green candle, poori body dhak le", "Control sellers se buyers ke paas")),
        ("Bearish Engulfing", C("Green ke baad badi red, poori body dhak le", "Control buyers se sellers ke paas", "many", "PATTERN")),
        ("Volume", W("Volume ignore", "Engulfing candle pe volume zyada = zyada dum")),
        ("Location", W("Beech market me engulfing", "Support pe bullish, resistance pe bearish hi kaam ka")),
    ], "Engulfing pe pehle trade kiya hai?", "Us dost ko bhejo jo candle patterns seekh raha hai", "Ek candle ne doosri ko kha liya. Matlab? 🍽️", f"#engulfing #candlestick {S}"),
    ("inside4", "*Inside Bar* ka simple setup", "Toofan se pehle ki shaanti", [
        ("Inside bar kya", C("Candle poori pichhli (mother bar) ke andar", "Market saans le raha hai, faisla baaki")),
        ("Volume kam", C("Inside bar pe aksar volume kam hota hai", "Energy jama ho rahi hai", "many", "SIGN")),
        ("Breakout", W("Andar hi trade le liya", "Mother bar ka high ya low toote, tab direction pata chalti hai")),
        ("Dono taraf", W("Sirf upar ka socha", "Neeche bhi toot sakta hai, plan dono side ka rakho")),
    ], "Inside bar pe aap kya dekhte ho?", "Us dost ko bhejo jo sideways market me pareshaan hai", "Candle andar simat gayi… ab kya? 📦", f"#insidebar {S}"),
    ("double4", "*Double Top* aur *Double Bottom*", "M aur W ka khel", [
        ("Double Top = M", C("Do baar same high, beech me dip", "Upar sellers khade hain")),
        ("Double Bottom = W", C("Do baar same low, beech me uchhaal", "Neeche buyers khade hain", "many", "PATTERN")),
        ("Neckline", W("Doosra top bante hi short", "Pattern tabhi pura jab neckline tootti hai")),
        ("Galti", W("Har do top ko M samjha", "Neckline nahi tooti to wo bas range hai")),
    ], "M ya W, aapne kaunsa dekha hai?", "Us dost ko bhejo jo har do top pe short karta hai", "Chart pe M ya W dikha? Pehle neckline dekho 〰️", f"#doubletop #chartpatterns {S}"),
    ("head4", "*Head & Shoulders* step by step", "Teen pahaad, ek neckline", [
        ("Shape", C("Left shoulder, beech me head (sabse uncha), right shoulder", "Trend ke top pe thakaan ka pattern")),
        ("Neckline", C("Dono shoulders ke neeche ke points ko jodo", "Yahi asli level hai", "many", "STEP")),
        ("Confirmation", W("Head bante hi short", "Neckline tootne pe hi pattern pura")),
        ("Ulta bhi", W("Sirf top pe dhoondha", "Inverse H&S neeche banta hai, upar ka signal")),
    ], "Head & Shoulders kabhi pakda hai?", "Us dost ko bhejo jo chart patterns seekh raha hai", "Teen pahaad, ek neckline ⛰️", f"#headandshoulders #chartpatterns {S}"),
    ("flag4", "*Triangle* aur *Flag* cheat sheet", "Simatna, phir bhaagna", [
        ("Triangle", C("Highs aur lows paas aate jaate hain", "Range chhoti, energy jama")),
        ("Volume", C("Triangle ke andar volume girta hai", "Breakout pe volume badhna chahiye", "many", "SIGN")),
        ("Flag", C("Tez move (pole), phir chhota tircha aaram (flag)", "Aksar agla move pole ki direction me", "many", "PATTERN")),
        ("Galti", W("Line tootne se pehle entry", "Breakout + close ka wait karo, warna andaaza hai")),
    ], "Triangle ya Flag, kaunsa zyada dikhta hai?", "Us dost ko bhejo jo patterns ke naam ratta maarta hai", "Price simat raha hai… toofan aane wala? 🚩", f"#flagpattern #triangle {S}"),
    ("ma4", "*Moving Average* kaise use karein", "Shor me asli direction", [
        ("Kya hai", C("Pichhle N din ke close ka average", "Line chalti rehti hai, isliye moving")),
        ("20 / 50 / 200", C("20 = short term, 50 = medium, 200 = long term", "Bada MA = bada trend", "many", "SETTING")),
        ("Trend filter", W("Har cross pe trade", "Price MA ke upar aur MA upar ja raha = uptrend")),
        ("Late hai", W("MA future batata hai", "MA peeche chalta hai, bas jo hua wo dikhata hai")),
    ], "Aap kaunsa MA use karte ho?", "Us dost ko bhejo jo chart pe 10 lines laga ke baitha hai", "Itna shor? Ek line sab saaf kar deti hai 📈", f"#movingaverage #indicators {S}"),
    ("cross4", "*EMA Crossover* ka sach", "Golden cross, death cross", [
        ("EMA", C("Naye dino ko zyada wazan wala average", "Simple MA se jaldi mudta hai")),
        ("Crossover", C("Chhota EMA bade ko upar se kaate = momentum upar", "Neeche se kaate = momentum neeche", "many", "SIGNAL")),
        ("Golden / Death", C("50 aur 200 ka cross bade timeframe pe", "Golden = upar, Death = neeche", "many", "NAAM")),
        ("Whipsaw", W("Sideways me bhi cross pe trade", "Sideways me cross baar baar jhoothe, pehle trend dekho")),
    ], "Golden cross pe kabhi trade liya?", "Us dost ko bhejo jo har cross pe trade leta hai", "Golden cross dekh ke kharida… aur phir? ✂️", f"#ema #crossover {S}"),
    ("rsi4", "*RSI* ke 4 sach", "Overbought = girega? Nahi", [
        ("Kya hai", C("0 se 100 ka meter, price ki taqat", "Setting aam taur pe 14")),
        ("70 / 30", W("70+ matlab ab girega", "70+ matlab tez chadha, bas itna")),
        ("Strong trend", W("Har 70 pe short", "Strong uptrend me RSI hafton 70+ reh sakta hai")),
        ("Divergence", C("Price naya high, RSI naya high nahi", "Taqat kam ho rahi hai, dhyan do", "many", "USE")),
    ], "RSI ka kaunsa myth aap maante the?", "Us dost ko bhejo jo har 70 pe short karta hai", "RSI 70 ke upar… girega? Myth todo 🚀", f"#rsi #indicators {S}"),
    ("macd4", "*MACD* simple bhasha me", "Momentum ka meter", [
        ("MACD line", C("12 EMA minus 26 EMA", "Fark badha = momentum badha")),
        ("Signal line", C("MACD ka 9 din ka average", "MACD signal ko upar se kaate = momentum upar mud raha", "many", "LINE")),
        ("Histogram", C("Dono lines ka fark, bars me", "Bars lambe = tez, chhote = thak raha", "many", "BARS")),
        ("Late hai", W("MACD cross = pakka signal", "MACD bhi average se bana, late hai, pehle price aur level")),
    ], "MACD aapki screen pe hai?", "Us dost ko bhejo jiski screen pe MACD hai par samajh nahi aata", "Do lines aur bars. Samajh aaye to kaam ka 📊", f"#macd #indicators {S}"),
    ("vwap4", "*VWAP* intraday cheat sheet", "Aaj ka fair price", [
        ("Kya hai", C("Volume weighted average price", "Jis price pe zyada maal bika, use zyada wazan")),
        ("Upar / Neeche", C("Price VWAP ke upar = buyers ka control", "Neeche = sellers ka control", "many", "USE")),
        ("Roz reset", W("Swing trade me VWAP", "VWAP roz subah reset hota hai, sirf intraday")),
        ("Deewar nahi", W("VWAP pe pakka uchhlega", "Strong din me price VWAP se door bhaagta hai")),
    ], "Intraday me VWAP dekhte ho?", "Us dost ko bhejo jo intraday me bina plan ghusta hai", "Bade traders intraday me ek hi line dekhte hain 👀", f"#vwap #intraday {S}"),
    ("bands4", "*Bollinger Bands* cheat sheet", "Volatility ka rubber band", [
        ("Setup", C("Beech me 20 MA, upar-neeche 2 standard deviation", "Bands = kitna uchhal-kood")),
        ("Squeeze", C("Bands sikud gaye = market shaant", "Aksar bade move se pehle", "many", "SIGN")),
        ("Upper band", W("Upper band chhua = becho", "Strong trend me price upper band pe chalta rehta hai")),
        ("Direction", W("Squeeze = upar jaayega", "Squeeze direction nahi batata, breakout dekho")),
    ], "Bollinger bands use karte ho?", "Us dost ko bhejo jo upper band pe bech deta hai", "Bands sikud gaye. Toofan aane wala? 🌀", f"#bollingerbands #indicators {S}"),
    ("gap4", "*Gap Up* / *Gap Down* guide", "Raat bhar me kya badla", [
        ("Gap kya hai", C("Aaj ka open kal ke high se upar ya low se neeche", "Raat bhar ki khabar ka asar")),
        ("Gap tika", C("Price gap ke upar tika raha", "Buyers serious hain", "many", "TYPE")),
        ("Gap fill", C("Price wapas aa ke gap bhar deta hai", "Khulte hi kood pade log phans jaate hain", "many", "TYPE")),
        ("Rule", W("9:15 pe hi trade", "Pehle 15 minute dekho, gap tik raha hai ya nahi")),
    ], "Aap gap up pe kya karte ho?", "Us dost ko bhejo jo 9:15 pe hi kood padta hai", "Kal 103 pe band, aaj 106 pe khula. Ab? 🕳️", f"#gapup #gapdown {S}"),
    ("stoploss4", "*Stop Loss* kahan lagayein", "Paisa bachana pehla kaam", [
        ("Pehle tay karo", W("Trade ke baad sochenge", "Entry se pehle likho: yahan galat hoon")),
        ("Kahan?", C("Support ke thoda neeche (buy ke liye)", "Level toota = trade ka reason khatam", "sr", "RULE")),
        ("Khiskana mat", W("Price paas aaya, SL neeche kar diya", "SL khiskana = umeed, stop loss nahi")),
        ("Chhota loss", W("Wapas aa jayega", "Chhota loss bade loss se bachata hai")),
    ], "Kabhi SL khiskaya hai? Sach batao", "Us dost ko bhejo jo 'wapas aa jayega' bolta hai", "102 pe liya… 95… 90… 'wapas aa jayega' 😶", "#stoploss #riskmanagement"),
    ("rr4", "*Risk Reward* calculator", "Haar ke bhi profit kaise", [
        ("Formula", W("Bas target socha", "Risk = Entry − SL, Reward = Target − Entry")),
        ("1 : 2", W("₹8 risk ke liye ₹4 reward", "Kam se kam 1:2, yani ₹4 risk pe ₹8 reward")),
        ("Maths", W("Zyada trade jeetna zaroori", "10 trade, 4 jeete ×2 = +8, 6 haare ×1 = −6, net +2")),
        ("Pehle hisaab", W("Trade ke baad RR dekha", "Entry se pehle RR nahi bana to trade skip")),
    ], "Aapka average RR kitna hai?", "Us dost ko bhejo jo bina target trade leta hai", "10 me se 6 haare… phir bhi profit? 🤯", "#riskreward #riskmanagement"),
    ("size4", "*Position Size* formula", "Kitne shares lene chahiye", [
        ("1% rule", W("Pura capital ek trade me", "Ek trade me account ka max 1% risk")),
        ("Formula", W("Andaaze se quantity", "Shares = Risk ₹ ÷ (Entry − SL)")),
        ("Example", W("₹1 lakh account, 500 shares le liye", "₹1,000 risk ÷ (200 − 190) = 100 shares")),
        ("Kyun?", W("Confidence zyada to quantity double", "10 galat trade bhi = sirf ~10%, game me bane raho")),
    ], "Aap quantity kaise tay karte ho?", "Us dost ko bhejo jo full capital ek trade me lagata hai", "Same trade, same SL. Fark sirf quantity ka 📏", "#positionsizing #riskmanagement"),
    ("over4", "*Overtrading* rokne ke 4 rules", "Zyada trade ≠ zyada kamaai", [
        ("Max trades", W("Jitne mauke, utne trade", "Din ka max trade pehle tay karo, jaise 2")),
        ("Loss limit", W("Loss cover karne ke liye aur trade", "2 loss ke baad screen band")),
        ("Charges", W("Charges chhote hain", "Har trade pe brokerage, tax, charges kat-te hain")),
        ("Sideways", W("Har chhote move pe trade", "Sideways me setup nahi to trade nahi")),
    ], "Din me kitne trade lete ho?", "Us dost ko bhejo jo din me 20 trade leta hai", "Subah se 15 trade. Shaam ko account neeche 📉", "#overtrading #tradingpsychology"),
    ("fomo4", "*FOMO* aur *Revenge* control", "Dimaag ka sabse bada dushman", [
        ("FOMO", W("Bhaag gaya, abhi le lo", "Chhoot gaya to chhoot gaya, kal naya mauka")),
        ("Group tip", W("Group me sab le rahe, main bhi", "Apna setup nahi to trade nahi")),
        ("Revenge", W("Loss hua, double quantity", "Loss ke baad 15 minute break, screen se door")),
        ("Plan", W("Market me aa ke sochenge", "Likha hua plan, usi se trade")),
    ], "FOMO ya Revenge, aapka dushman kaun?", "Us dost ko bhejo jo group ki tip pe kood padta hai", "Top pe kharida, phir gusse me double? 😤", "#fomo #tradingpsychology"),
    ("journal4", "*Trading Journal* format", "Apni galtiyan pakdo", [
        ("Columns", W("Sirf profit/loss likha", "Date, share, setup, entry, SL, target, result")),
        ("Feeling", W("Emotion ka koi column nahi", "Trade lete waqt: darr, laalach ya bore?")),
        ("Review", W("Likh ke bhool gaye", "Har weekend padho, pattern dhoondo")),
        ("Loss bhi", W("Sirf achhe trade likhe", "Loss wale trade sabse zyada sikhate hain")),
    ], "Aap journal likhte ho?", "Us dost ko bhejo jo har mahine wahi galti karta hai", "Har mahine wahi galti? Likhna shuru karo ✍️", "#tradingjournal #tradingpsychology"),
    ("practice4", "*Backtest* aur *Paper Trade* steps", "Bina paisa lagaye practice", [
        ("Backtest", C("Purana chart, ek ek candle aage badhao", "Har setup pe entry, SL likho, phir dekho", "many", "STEP 1")),
        ("50 examples", W("5 trade dekh ke setup pakka", "Kam se kam 50 examples, tab bharosa")),
        ("Paper trade", W("Seedha asli paisa", "Live market me practice / virtual mode ya notebook")),
        ("Asli paisa", W("Paper me jeete, full quantity", "Paper me darr nahi hota, chhoti quantity se shuru")),
    ], "Aapne backtest kabhi kiya hai?", "Us dost ko bhejo jo pehle din F&O me ghus gaya", "Driving test se pehle highway? Nahi na 🚗", "#backtesting #papertrading"),
    ("scam4", "*Tips Group* scam kaise pakdein", "Sure shot tip? Pehle check", [
        ("Red flags", W("Roz 2% pakka", "Guaranteed return = red flag, market me pakka kuch nahi")),
        ("Kaun de sakta hai", W("Koi bhi Telegram admin", "Paid stock advice sirf SEBI registered IA / RA")),
        ("Check kaise", W("Screenshot pe bharosa", "sebi.gov.in → Recognised Intermediaries me reg. no. + naam match")),
        ("Kabhi mat do", W("Personal UPI pe fees, OTP share", "Registration nahi mila = ek rupaya mat bhejo")),
    ], "Aapko kabhi aisa message aaya hai?", "Us dost ko bhejo jo VIP tips group me paisa dene wala hai", "'Sure shot tip, roz 2% pakka' 🚩 Pehle ye check karo", "#scamalert #sebi"),
    ("checklist7", "Trade se pehle *7 sawaal*", "30 din ka nichod, ek page", [
        ("Trend", C("Bade timeframe pe trend kya hai?", "Trend ke saath chalo", "many", "CHECK")),
        ("Level", C("Support / resistance ke paas ho?", "Beech me trade = andaaza", "sr", "CHECK")),
        ("Candle", W("Bas level dekh ke entry", "Hammer, engulfing ya breakout close se confirm")),
        ("Volume", W("Volume ignore", "Move ke saath volume hai?")),
        ("Stop Loss", W("Baad me sochenge", "Entry se pehle SL tay")),
        ("Risk Reward", W("Jo mile", "Kam se kam 1:2")),
        ("Size + Dimaag", W("FOMO / gusse me full quantity", "Max 1% risk, dimaag shaant, tabhi trade")),
    ], "Kitne sawaal aap pehle se check karte the?", "Ye checklist us dost ko bhejo jise sach me trading seekhni hai", "30 din ka nichod: trade se pehle ye 7 sawaal ✅", "#tradingchecklist #riskmanagement", "SERIES FINALE"),
]

if __name__ == "__main__":
    for a in ALL:
        make(*a)
