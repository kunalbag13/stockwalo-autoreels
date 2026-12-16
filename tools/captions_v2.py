"""Caption v2 (Dec 2026 research): search keywords in the first lines, easy-answer comment question, max 5 niche hashtags,
plus a short Threads text (one topic tag, <500 chars) and a YouTube Shorts title.

Writes, for each series day, captions into content/series30/dayNN.json and returns per-day dicts for the queue.
Run: python tools/captions_v2.py  (updates the episode JSONs and content/carousels/*.json captions)"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SER = os.path.join(HERE, "content", "series30")
CAR = os.path.join(HERE, "content", "carousels")
DISC = "Sirf education ke liye. Investment advice nahi. Example prices hain."
BASE = ["#tradingforbeginners", "#stockmarketindia"]

# day: (search phrase for title, SEO sentence, comment question, options, 3 topic hashtags)
META = {
    0: ("Chart padhna seekho Hindi mein: 30 din ka plan", "Stock market chart kaise padhe, beginners ke liye bilkul zero se, Hindi mein: candlestick, support resistance, indicators aur risk management.",
        None, None, ["#chartreading", "#technicalanalysis", "#sharemarket"]),
    1: ("Candlestick kya hai? Candle padhna Hindi mein", "Candlestick chart kaise padhe: open, high, low, close, body aur wick ka matlab, beginners ke liye Hindi mein.",
        "Aap chart pe pehle kya dekhte ho?", "Colour | Body | Wick", ["#candlestick", "#priceaction", "#technicalanalysis"]),
    2: ("Support kya hai? Support level Hindi mein", "Support level kya hota hai aur chart pe support zone kaise dhoondhe, price action basics Hindi mein.",
        "Support ko aap kya maante the?", "Ek line | Ek zone | Pata nahi tha", ["#supportandresistance", "#priceaction", "#technicalanalysis"]),
    3: ("Resistance kya hai? Resistance level Hindi mein", "Resistance level kya hota hai, resistance support kaise banta hai (role reversal), price action Hindi mein.",
        "Toota resistance support banta hai, pehle pata tha?", "Haan | Nahi | Aaj pata chala", ["#supportandresistance", "#priceaction", "#technicalanalysis"]),
    4: ("Trend kaise pehchane? Uptrend downtrend Hindi mein", "Uptrend, downtrend aur sideways market kaise pehchane: higher high higher low, market structure Hindi mein.",
        "Aapka favourite market kaunsa?", "Uptrend | Downtrend | Sideways", ["#trendtrading", "#marketstructure", "#priceaction"]),
    5: ("Timeframe kaunsa le? Multi timeframe analysis Hindi mein", "Kaunsa timeframe use kare: 5 minute, 1 hour ya daily chart, multi timeframe analysis beginners ke liye Hindi mein.",
        "Aap kaunsa timeframe dekhte ho?", "5 min | 1 hour | Daily", ["#timeframe", "#multitimeframeanalysis", "#priceaction"]),
    6: ("Volume analysis kaise kare? Hindi mein", "Volume analysis kaise kare: price aur volume saath kaise padhe, breakout pe volume ka matlab, Hindi mein.",
        "Aap volume dekhte ho chart pe?", "Hamesha | Kabhi kabhi | Kabhi nahi", ["#volumeanalysis", "#priceaction", "#technicalanalysis"]),
    7: ("Breakout ya fakeout? Asli breakout kaise pehchane", "Breakout vs fakeout: asli breakout ki pehchaan, volume aur retest, breakout trading Hindi mein.",
        None, None, ["#breakouttrading", "#priceaction", "#technicalanalysis"]),
    8: ("Doji candle kya hai? Doji pattern Hindi mein", "Doji candlestick pattern kya hai, dragonfly aur gravestone doji ka matlab, kab kaam ka hai, Hindi mein.",
        "Doji pe aap kya karte the?", "Trade le leta | Ignore | Wait karta", ["#doji", "#candlestickpatterns", "#priceaction"]),
    9: ("Hammer aur Shooting Star candle Hindi mein", "Hammer candlestick aur shooting star pattern kaise pehchane, support resistance pe reversal candle, Hindi mein.",
        "Kaunsa pattern zyada dikhta hai aapko?", "Hammer | Shooting Star | Dono", ["#hammer", "#candlestickpatterns", "#priceaction"]),
    10: ("Engulfing pattern kya hai? Bullish bearish engulfing Hindi mein", "Bullish engulfing aur bearish engulfing candlestick pattern kaise pehchane, volume aur location ke saath, Hindi mein.",
         "Engulfing pe pehle trade kiya hai?", "Haan, kaam kiya | Haan, fail hua | Nahi", ["#engulfing", "#candlestickpatterns", "#priceaction"]),
    11: ("Inside bar kya hai? Inside bar strategy Hindi mein", "Inside bar pattern kya hai, mother bar aur breakout kaise padhe, price action Hindi mein.",
         "Sideways market me aap kya karte ho?", "Trade | Wait | Screen band", ["#insidebar", "#priceaction", "#candlestickpatterns"]),
    12: ("Double top double bottom pattern Hindi mein", "Double top (M) aur double bottom (W) chart pattern, neckline breakout kaise confirm kare, Hindi mein.",
         "Chart pe aapne pehle kaunsa dekha?", "M (top) | W (bottom) | Dono", ["#doubletop", "#chartpatterns", "#priceaction"]),
    13: ("Head and shoulders pattern Hindi mein", "Head and shoulders chart pattern aur inverse head and shoulders, neckline kaise khinche, Hindi mein.",
         "Head and shoulders kabhi pakda hai?", "Haan | Nahi | Ab pakdunga", ["#headandshoulders", "#chartpatterns", "#priceaction"]),
    14: ("Triangle aur flag pattern Hindi mein", "Triangle pattern aur flag pattern kya hai, consolidation ke baad breakout kaise padhe, Hindi mein.",
         "Kaunsa pattern zyada dikhta hai?", "Triangle | Flag | Dono", ["#flagpattern", "#chartpatterns", "#priceaction"]),
    15: ("Moving average kya hai? 20 50 200 MA Hindi mein", "Moving average kya hai, 20, 50 aur 200 day moving average kaise use kare, trend filter Hindi mein.",
         "Aap kaunsa moving average use karte ho?", "20 | 50 | 200 | Koi nahi", ["#movingaverage", "#indicators", "#technicalanalysis"]),
    16: ("EMA crossover strategy ka sach: golden cross Hindi mein", "EMA crossover kya hai, golden cross aur death cross ka matlab, sideways me whipsaw, Hindi mein.",
         "Aap kaunsa EMA pair use karte ho?", "9/21 | 20/50 | 50/200 | Koi nahi", ["#ema", "#movingaverage", "#indicators"]),
    17: ("RSI indicator kya hai? Overbought ka sach Hindi mein", "RSI indicator kya hai, RSI kaise use kare, overbought oversold ka sahi matlab aur RSI divergence, Hindi mein.",
         "Aap RSI 70 pe kya karte the?", "Bech deta | Short karta | Kuch nahi", ["#rsi", "#indicators", "#technicalanalysis"]),
    18: ("MACD indicator kaise use kare? Hindi mein", "MACD indicator kya hai, MACD line, signal line aur histogram kaise padhe, Hindi mein.",
         "MACD aapki screen pe hai?", "Haan | Nahi | Ab lagaunga", ["#macd", "#indicators", "#technicalanalysis"]),
    19: ("VWAP kya hai? Intraday ka fair price Hindi mein", "VWAP indicator kya hai, intraday trading me VWAP kaise use kare, Hindi mein.",
         "Aap intraday karte ho?", "Roz | Kabhi kabhi | Nahi, swing", ["#vwap", "#intradaytrading", "#indicators"]),
    20: ("Bollinger bands kya hai? Squeeze Hindi mein", "Bollinger bands indicator kya hai, Bollinger squeeze aur volatility kaise padhe, Hindi mein.",
         "Upper band chhune pe aap kya karte the?", "Bech deta | Hold | Pata nahi tha", ["#bollingerbands", "#indicators", "#technicalanalysis"]),
    21: ("Gap up gap down kya hai? Gap fill Hindi mein", "Gap up aur gap down kya hota hai, gap fill kyun hota hai, opening ke 15 minute ka rule, Hindi mein.",
         "Gap up pe aap kya karte ho?", "9:15 pe kharid | 15 min wait | Kuch nahi", ["#gapup", "#intradaytrading", "#priceaction"]),
    22: ("Stop loss kahan lagaye? Stop loss Hindi mein", "Stop loss kya hai aur stop loss kahan lagaye, support ke neeche SL, risk management Hindi mein.",
         "Kabhi SL neeche khiskaya hai? Sach batao", "Haan | Nahi | SL lagata hi nahi", ["#stoploss", "#riskmanagement", "#tradingpsychology"]),
    23: ("Risk reward ratio kya hai? 1:2 Hindi mein", "Risk reward ratio kya hai, 1:2 RR se haar ke bhi profit kaise, risk management Hindi mein.",
         "Aapka average RR kitna hai?", "1:1 | 1:2 | 1:3+ | Pata nahi", ["#riskreward", "#riskmanagement", "#tradingpsychology"]),
    24: ("Position size kaise nikale? 1% rule Hindi mein", "Position sizing kya hai, kitne shares lene chahiye, 1% risk rule ka formula, Hindi mein.",
         "Aap quantity kaise tay karte ho?", "Andaaze se | Formula se | Full capital", ["#positionsizing", "#riskmanagement", "#tradingpsychology"]),
    25: ("Overtrading kya hai? Overtrading kaise roke", "Overtrading kya hai aur kaise roke, trading charges, SEBI F&O study, trading discipline Hindi mein.",
         "Din me kitne trade lete ho?", "1-2 | 3-5 | 5+", ["#overtrading", "#tradingpsychology", "#riskmanagement"]),
    26: ("FOMO aur revenge trading kaise roke? Hindi mein", "FOMO trading aur revenge trading kya hai, trading psychology aur emotions control kaise kare, Hindi mein.",
         "Aapka sabse bada dushman kaun?", "FOMO | Revenge | Dono", ["#fomo", "#tradingpsychology", "#riskmanagement"]),
    27: ("Trading journal kaise banaye? Format Hindi mein", "Trading journal kya hai aur kaise likhe, trading journal format, apni galtiyan kaise pakde, Hindi mein.",
         "Aap trading journal likhte ho?", "Haan | Nahi | Aaj se", ["#tradingjournal", "#tradingpsychology", "#riskmanagement"]),
    28: ("Paper trading aur backtesting kaise kare? Hindi mein", "Backtesting kaise kare aur paper trading kya hai, bina paisa lagaye trading practice, Hindi mein.",
         "Aapne backtest kabhi kiya hai?", "Haan | Nahi | Aaj se", ["#backtesting", "#papertrading", "#tradingpsychology"]),
    29: ("Tips group scam kaise pakde? SEBI registration check", "Stock market tips group scam kaise pakde, SEBI registered investment adviser ya research analyst kaise check kare, Hindi mein.",
         "Aapko kabhi aisa message aaya hai?", "Haan | Nahi | Group me hoon", ["#scamalert", "#sebi", "#investorawareness"]),
    30: ("Trading checklist: trade se pehle 7 sawaal", "Trading checklist beginners ke liye: trend, level, candle, volume, stop loss, risk reward, position size, Hindi mein.",
         "Kitne sawaal aap pehle se check karte the?", "0-2 | 3-5 | Saaton", ["#tradingchecklist", "#riskmanagement", "#priceaction"]),
}


def parts(old):
    """Pull hook, bullets, keyword line, share line and next-day line out of a v1 caption."""
    lines = old.split("\n")
    hook = lines[0].strip()
    body, kw, share, nxt = [], None, None, None
    for l in lines[1:]:
        s = l.strip()
        if not s or s.startswith("DAY ") or s.startswith("#") or s.startswith("Sirf education") or s.startswith("🔖") \
                or s.startswith("Chart padhna seekho, 30 din") or s.startswith("Koi tip nahi"):
            continue
        if s.startswith("📄") or s.startswith("💬"):
            kw = s
        elif s.startswith("📤"):
            share = s
        elif s.startswith("➡️") or s.startswith("Kal Day"):
            nxt = s
        elif s.startswith("✅ Week") or s.startswith("🏁"):
            body.append(s)
        else:
            body.append(s)
    return hook, body, kw, share, nxt


def keyword_of(ep):
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            if sh.get("type") == "pdf":
                return sh["keyword"]
    return None


KW_PDF = {k for k, v in json.load(open(os.path.join(SER, "keywords.json"), encoding="utf-8")).items() if isinstance(v, dict) and v.get("pdf")}


def build(n, ep, old):
    title, seo, q, opts, tags = META[n]
    hook, body, kwline, share, nxt = parts(old)
    kw = keyword_of(ep)
    if kw not in KW_PDF:
        kw = None
    topic = ep.get("topic", "")
    nxt_topic = ep.get("next", "")
    out = [hook, "", f"Day {n:02d} of 30 · Chart Padhna Seekho", f"Aaj samjho: {topic} 👇" if n else "Aaj se 30 din, roz ek concept 👇", ""]
    out += body + [""]
    out += [seo, "🔖 Save kar lo, chart dekhte waqt kaam aayega.", ""]
    if q:
        out += [f"💬 {q} Comment karo 👇", opts, ""]
    if kw and n:
        out.append(f"📄 Cheat sheet PDF chahiye? Comment karo \"{kw}\", DM me bhej denge.")
    elif kwline:
        out.append(kwline)
    if share:
        out.append(share)
    if n < 30:
        out.append(f"🔔 Follow @stockwalo, kal Day {n + 1:02d}: {nxt_topic}")
    else:
        out.append("🔔 Follow @stockwalo, agli series jaldi")
    out += ["", DISC, "", " ".join(BASE + tags)]
    cap = "\n".join(out)
    assert len(re.findall(r"#\w+", cap)) <= 5, n
    # Threads: short, one topic tag (Threads uses a single tag per post).
    th = [hook, "", f"Day {n:02d}/30: {topic}" if n else "Chart Padhna Seekho: 30 din, 30 concepts"]
    th += [b for b in body if not b.startswith("✅ Week")][:3]
    if q:
        th += ["", f"{q} {opts}"]
    th += ["", "#StockMarket"]
    thr = "\n".join(th)
    while len(thr) > 490 and len(th) > 4:
        th.pop(3)
        thr = "\n".join(th)
    yt = {"title": f"{title} | Day {n:02d}/30"[:95], "tags": [t[1:] for t in BASE + tags] + ["stockwalo", "chart padhna seekho", "share market hindi"]}
    return cap, thr[:500], yt


CAR_TAGS = {"breakout4": ["#breakouttrading", "#priceaction", "#technicalanalysis"], "doji4": ["#doji", "#candlestickpatterns", "#priceaction"],
            "hammer4": ["#hammer", "#candlestickpatterns", "#priceaction"], "engulf4": ["#engulfing", "#candlestickpatterns", "#priceaction"],
            "inside4": ["#insidebar", "#priceaction", "#candlestickpatterns"], "double4": ["#doubletop", "#chartpatterns", "#priceaction"],
            "head4": ["#headandshoulders", "#chartpatterns", "#priceaction"], "flag4": ["#flagpattern", "#chartpatterns", "#priceaction"],
            "ma4": ["#movingaverage", "#indicators", "#technicalanalysis"], "cross4": ["#ema", "#movingaverage", "#indicators"],
            "rsi4": ["#rsi", "#indicators", "#technicalanalysis"], "macd4": ["#macd", "#indicators", "#technicalanalysis"],
            "vwap4": ["#vwap", "#intradaytrading", "#indicators"], "bands4": ["#bollingerbands", "#indicators", "#technicalanalysis"],
            "gap4": ["#gapup", "#intradaytrading", "#priceaction"], "stoploss4": ["#stoploss", "#riskmanagement", "#tradingpsychology"],
            "rr4": ["#riskreward", "#riskmanagement", "#tradingpsychology"], "size4": ["#positionsizing", "#riskmanagement", "#tradingpsychology"],
            "over4": ["#overtrading", "#tradingpsychology", "#riskmanagement"], "fomo4": ["#fomo", "#tradingpsychology", "#riskmanagement"],
            "journal4": ["#tradingjournal", "#tradingpsychology", "#riskmanagement"], "practice4": ["#backtesting", "#papertrading", "#tradingpsychology"],
            "scam4": ["#scamalert", "#sebi", "#investorawareness"], "checklist7": ["#tradingchecklist", "#riskmanagement", "#priceaction"],
            "tools5": ["#tradingtools", "#technicalanalysis", "#sharemarket"], "galtiyan5": ["#tradingmistakes", "#tradingpsychology", "#sharemarket"],
            "sr5": ["#supportandresistance", "#priceaction", "#technicalanalysis"], "trend4": ["#trendtrading", "#marketstructure", "#priceaction"],
            "timeframe3": ["#timeframe", "#multitimeframeanalysis", "#priceaction"], "volume4": ["#volumeanalysis", "#priceaction", "#technicalanalysis"],
            "recap_week1": ["#chartreading", "#technicalanalysis", "#sharemarket"], "candle5": ["#candlestick", "#priceaction", "#technicalanalysis"]}


def carousel_caption(name, car, kw):
    """Hook + search line + save + easy comment question + keyword PDF + 5 tags."""
    cov = car["slides"][0]
    cta = car["slides"][-1]
    t = re.sub(r"\*", "", cov.get("title", ""))
    old_first = car.get("caption", "").split("\n")[0].strip()
    tags = BASE + CAR_TAGS.get(name, ["#technicalanalysis", "#priceaction", "#sharemarket"])
    out = [old_first, "", f"{t}: ek page me, simple Hinglish me, beginners ke liye. Swipe karo 👉", "",
           "🔖 Save kar lo, chart kholte waqt kaam aayega.", f"💬 {cta.get('question', 'Kaunsa point naya tha?').replace('*', '')} Comment me batao 👇"]
    if kw:
        out.append(f"📄 Is cheat sheet ki PDF chahiye? Comment karo \"{kw}\", DM me bhej denge.")
    if cta.get("share"):
        out.append(f"📤 {cta['share']}")
    disc = next((l for l in car["caption_v1"].split("\n") if "partnership" in l), "Sirf education ke liye. Koi buy/sell advice nahi.")
    out += ["", disc, "", " ".join(tags)]
    thr = "\n".join([old_first, "", f"{t}: ek page me. Swipe karo 👉", "", "#StockMarket"])
    return "\n".join(out), thr[:500]


def main():
    kws = json.load(open(os.path.join(SER, "keywords.json"), encoding="utf-8"))
    pdf2kw = {}
    for k, v in kws.items():
        if isinstance(v, dict) and v.get("pdf"):
            pdf2kw.setdefault(v["pdf"][:-4], k)
    res = {"reels": {}, "carousels": {}}
    for n in range(31):
        p = os.path.join(SER, f"day{n:02d}.json")
        ep = json.load(open(p, encoding="utf-8"))
        old = ep.get("caption_v1") or ep["caption"]
        cap, thr, yt = build(n, ep, old)
        ep["caption_v1"], ep["caption"], ep["caption_threads"], ep["yt"] = old, cap, thr, yt
        json.dump(ep, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(p, "a").write("\n")
        res["reels"][f"day{n:02d}"] = {"caption": cap, "threads": thr, "yt": yt}
    for f in sorted(os.listdir(CAR)):
        if not f.endswith(".json") or f == "order.json":
            continue
        name = f[:-5]
        p = os.path.join(CAR, f)
        car = json.load(open(p, encoding="utf-8"))
        if "caption_v1" not in car:
            car["caption_v1"] = car.get("caption", "")
        car["caption"] = car["caption_v1"]
        cap, thr = carousel_caption(name, car, pdf2kw.get(name))
        car["caption"], car["caption_threads"] = cap, thr
        json.dump(car, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        res["carousels"][name] = {"caption": cap, "threads": thr}
    return res


if __name__ == "__main__":
    r = main()
    print(r["reels"]["day17"]["caption"], "\n-----\n", r["reels"]["day17"]["threads"], "\n-----\n", r["reels"]["day17"]["yt"])
    print("=====\n", r["carousels"]["rsi4"]["caption"])
    print("reels", len(r["reels"]), "carousels", len(r["carousels"]))
