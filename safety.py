"""SEBI safety gate. Every piece of text that goes into a Reel or caption passes through check().

Rejects (returns a list of reasons; empty list = safe):
  - advice words: buy/sell/target/stop-loss/entry/exit/"ye stock chalega" style lines (Hinglish, English, Hindi)
  - guaranteed-return language, referral/affiliate/broker-link language, tip/call/premium-group language
  - any listed company / stock name (only indices and regulators are allowed)
  - recent dates: any date or year newer than 30 days is treated as live data and rejected
Strict on purpose: when in doubt, the content is thrown away and Gemini is asked again.
"""
import re
import unicodedata
from datetime import date, timedelta

ADVICE = [
    r"\bbuy(ing|s)?\b", r"\bsell(ing|s)?\b", r"\bkharid(o|en|na|lo|le|ne)?\b", r"\bkhareed\w*", r"\bbech(o|en|na|do|de|ne)?\b",
    r"\btargets?\b", r"\bstop[\s-]?loss\b", r"\bsl\b", r"\bentry\b(?! load)", r"\bexit\b(?! load)", r"\baccumulat\w*", r"\bbook profit\w*",
    r"\bmulti[\s-]?bagger\w*", r"\bpenny stock\w*", r"\bchalega\b", r"\bupar jayega\b", r"\bgir(ega|egi)\b", r"\brocket\b",
    r"\bbullish\b", r"\bbearish\b", r"\boutperform\w*", r"\bundervalued\b", r"\bovervalued\b", r"\bbreakout\b",
    r"\btips?\b", r"\btrading call\w*", r"\bintraday call\w*", r"\bcalls? de(te|ta|nge)\b", r"\bsure[\s-]?shot\b",
    r"\bjackpot\b", r"\bnext big\b", r"\babhi (le|lelo|invest kar)\w*", r"\bportfolio me add\b", r"\bhold kar(o|ein|na)\b",
    r"\bavoid kar(o|ein)\b.*\bstock\b", r"\bbest stocks?\b", r"\btop stocks?\b", r"\bstock pick\w*", r"\bshares? lo\b",
    r"खरीद", r"बेच", r"टारगेट", r"स्टॉपलॉस", r"टिप",
]
GUARANTEE = [
    r"\bguarantee\w*", r"\bassured\b", r"\bpakka (return|profit|munafa)\w*", r"\brisk[\s-]?free\b", r"\bno risk\b",
    r"\bzero risk\b", r"\bdouble (your|aapka|apna) (money|paisa)\b", r"\bpaisa double\b", r"\bfixed (profit|return)\w*",
    r"\bguaranteed\b", r"\bkabhi loss nahi\b", r"\bloss nahi hoga\b", r"गारंटी",
]
REFERRAL = [
    r"\breferral\w*", r"\brefer (code|link)\b", r"\baffiliate\w*", r"\bpromo ?code\b", r"\bcoupon\b", r"\bopen (a |your )?demat\b",
    r"\bdemat (khol|open)\w*", r"\blink (in bio )?se (account|demat)\b", r"\bzerodha\b", r"\bgroww\b", r"\bupstox\b",
    r"\bangel ?one\b", r"\bdhan\b", r"\b5paisa\b", r"\bpaytm money\b", r"\bpremium group\b", r"\bpaid group\b",
    r"\bjoin (my|our|hamara) (telegram|whatsapp)\b", r"\bdm for\b", r"\bcourse (le|join|kharid)\w*",
]
# Listed companies people talk about most (NIFTY 50 + popular retail names). Indices/regulators are NOT here.
_multi = ["tech mahindra", "bajaj finance", "bajaj finserv", "bajaj auto", "tata motors", "tata steel", "tata power",
          "tata consumer", "asian paints", "hindustan unilever", "adani ports", "adani enterprises", "coal india",
          "power grid", "bharti airtel", "sun pharma", "dr reddy", "apollo hospitals", "hero motocorp", "jsw steel",
          "sbi life", "hdfc life", "bharat electronics", "yes bank", "vodafone idea", "ola electric", "jio financial",
          "avenue supermarts", "mahindra & mahindra"]
_single = ["reliance", "tcs", "infosys", "infy", "wipro", "hcl", "techm", "hdfc", "icici", "kotak", "indusind",
           "maruti", "tatasteel", "titan", "itc", "hul", "nestle", "britannia", "larsen", "l&t", "adani", "ntpc", "ongc",
           "airtel", "jio", "cipla", "divis", "eicher", "m&m", "ultratech", "grasim", "hindalco", "shriram", "lic",
           "ltimindtree", "trent", "hindustan aeronautics", "zomato", "eternal ltd", "swiggy", "paytm", "nykaa", "irctc", "irfc",
           "suzlon", "rvnl", "dmart", "pidilite", "dabur", "godrej", "vedanta", "bhel", "sail", "polycab", "dixon",
           "axis bank", "sbi"]
STOCK_RE = re.compile(r"(?<![\w&])(" + "|".join(re.escape(s) for s in sorted(_multi + _single, key=len, reverse=True)) + r")(?![\w&])")

MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


def norm(text):
    t = unicodedata.normalize("NFKC", str(text)).lower()
    return re.sub(r"\s+", " ", t)


def _recent_dates(t, today):
    """Any explicit date/year that is less than 30 days old (or in the future) counts as live data."""
    bad = []
    cutoff = today - timedelta(days=30)
    for m in re.finditer(r"\b(19|20)\d{2}\b", t):
        y = int(m.group(0))
        if y > cutoff.year or (y == today.year and today.month == 1):
            bad.append(f"recent year {y}")
    for m in re.finditer(r"\b(\d{1,2})\s*(" + "|".join(MONTHS) + r")[a-z]*\s*,?\s*((?:19|20)\d{2})?", t):
        d, mon, y = int(m.group(1)), MONTHS.index(m.group(2)[:3]) + 1, m.group(3)
        try:
            dt = date(int(y) if y else today.year, mon, d)
        except ValueError:
            continue
        if dt > cutoff:
            bad.append(f"recent date {m.group(0)}")
    for w in ("aaj ka", "today's market", "aaj market", "kal market", "this week", "is hafte", "live price", "current price",
              "abhi ka price", "aaj ke bhav", "abhi nifty", "aaj nifty", "aaj sensex"):
        if w in t:
            bad.append(f"live-market phrase '{w}'")
    return bad


# A scam-alert Reel has to NAME the bait ("guaranteed returns", "tips group") to warn people about it.
SCAM_OK = {r"\btips?\b", r"\bpremium group\b", r"\bpaid group\b", r"\bjoin (my|our|hamara) (telegram|whatsapp)\b",
           r"\bsure[\s-]?shot\b", r"\bjackpot\b", r"\btrading call\w*", r"\bintraday call\w*"} | set(GUARANTEE)


def check(text, today=None, fmt=None, allow_years=False):
    """Returns list of reasons the text is NOT safe. Empty list = safe to publish."""
    today = today or date.today()
    t = norm(text)
    reasons = []
    for group, pats in (("advice", ADVICE), ("guarantee", GUARANTEE), ("referral", REFERRAL)):
        for p in pats:
            if fmt == "scam" and p in SCAM_OK:
                continue
            m = re.search(p, t)
            if m:
                reasons.append(f"{group}: '{m.group(0)}'")
    m = STOCK_RE.search(t)
    if m:
        reasons.append(f"stock name: '{m.group(0)}'")
    if re.search(r"(share|stock) (price|ka bhav|ki keemat)\s*(₹|rs\.?|inr)?\s*\d", t):
        reasons.append("stock price number")
    if not allow_years:
        reasons += _recent_dates(t, today)
    return reasons


def check_all(obj, today=None, fmt=None):
    """Walks dicts/lists/strings and checks every string."""
    out = []
    if isinstance(obj, dict):
        for v in obj.values():
            out += check_all(v, today, fmt)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            out += check_all(v, today, fmt)
    elif isinstance(obj, str):
        out += check(obj, today, fmt)
    return out


if __name__ == "__main__":
    tests = {
        "Reliance 1500 tak jayega, abhi kharid lo": False,
        "SIP me har mahine fixed amount invest hota hai": True,
        "Is stock ka target 500 hai": False,
        "Guaranteed 2% daily returns!": False,
        "Rule of 72: 72 ÷ 8 = 9 saal": True,
        "Mere referral link se demat kholo": False,
        "Nifty 50 me 50 companies hoti hain": True,
        "F&O me zyada traders ko loss hota hai, SEBI study dekho": True,
        "Zerodha pe account kholo": False,
        "TCS ka result aaya": False,
        "Ye stock chalega bhai": False,
        "Aaj Nifty 24000 pe hai": False,
        "Compounding me interest pe bhi interest milta hai": True,
        "Mutual fund me exit load kya hota hai": True,
        "5 second me hal karo": True,
    }
    bad = 0
    for s, ok in tests.items():
        r = check(s)
        got = not r
        flag = "OK " if got == ok else "BUG"
        bad += got != ok
        print(flag, s, r)
    raise SystemExit(1 if bad else 0)
