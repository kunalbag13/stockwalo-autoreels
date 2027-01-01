"""Daily gold & silver rate post (IBJA benchmark rates).

python rates.py out/rates.jpg [--reel]   -> fetches today's IBJA rates, writes the post image + caption + rates.json
                                            --reel also writes rates_reel.mp4 (8 s loop, silent) + rates_reel_cover.jpg
Exit code 2 (and no image) if today's rate is missing or looks wrong: then nothing is posted that day.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile

import requests

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://www.ibjarates.com/"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def _num(s):
    return int(re.sub(r"[^\d]", "", s)) if s and re.search(r"\d", s) else None


def inr(n):
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(([head] if head else []) + parts + [tail])


def fetch():
    h = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=40).text
    lab = {k: re.sub(r"<[^>]+>", "", v).strip() for k, v in re.findall(r'id="(lbl[^"]+)"[^>]*>(.*?)</', h, flags=re.S)}
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", h, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t)
    today = {}
    for sess in ("AM", "PM"):
        g750 = _num(lab.get(f"lblGold750_{sess}"))
        g999, g916, s999 = _num(lab.get(f"lblGold999_{sess}")), _num(lab.get(f"lblGold916_{sess}")), _num(lab.get(f"lblSilver999_{sess}") or lab.get(f"lblSilver_{sess}"))
        if not s999:  # silver label id differs: read it from the "today" table text (AM value, then PM value)
            m = re.search(r"Silver 999 (\d{5,7})(?: (\d{5,7}))? Platinum", t)
            s999 = _num(m.group(1 if sess == "AM" else 2)) if m and m.group(1 if sess == "AM" else 2) else None
        if g999:
            today[sess] = {"g24": g999, "g22": g916, "g18": g750, "silver": s999}
    # previous days: "DD/MM/YYYY 999 995 916 750 585 silver platinum" rows; first block = AM, second = PM
    rows = re.findall(r"(\d{2}/\d{2}/\d{4}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7})", t)
    prev = {}
    for r in rows:
        d = r[0]
        sess = "AM" if d not in prev else "PM"
        prev.setdefault(d, {})[sess] = {"g24": int(r[1]), "g22": int(r[3]), "g18": int(r[4]), "silver": int(r[6])}
    date = re.search(r"Rates? (?:for|on|as on)? ?(\d{2}/\d{2}/\d{4})", t)
    return {"today": today, "prev": prev, "labels": {k: v for k, v in lab.items() if "Gold" in k or "Silver" in k}, "date_text": date.group(1) if date else None}


def rate_day(d, now):
    """The IBJA business day the page's "today" box belongs to, or None if it is not today's.
    The box has no date and keeps the previous day's numbers until the new opening rate (~12 PM IST). The closing
    (PM) rate comes out around 5 PM, so a PM value before 4 PM can only be from the previous business day."""
    if not d["today"]:
        return None
    if "PM" in d["today"] and now.hour < 16:
        return None
    return now.date()


def pick(d, today):
    sess = "PM" if "PM" in d["today"] else "AM"
    cur = d["today"].get(sess)
    if not cur:
        return None
    days = sorted((x for x in d["prev"] if _day(x) < today), key=_day, reverse=True)
    last = (d["prev"][days[0]].get(sess) or d["prev"][days[0]].get("AM")) if days else None
    return {"session": sess, "cur": cur, "last": last, "last_date": days[0] if days else None}


def sane(p):
    c = p["cur"]
    if not (50_000 < (c["g24"] or 0) < 500_000 and c["g22"] and 0.85 < c["g22"] / c["g24"] < 0.95):
        return False
    if c.get("g18") and not 0.70 < c["g18"] / c["g24"] < 0.80:
        return False
    if c["silver"] and not (30_000 < c["silver"] < 800_000):
        return False
    if p["last"] and abs(c["g24"] / p["last"]["g24"] - 1) > 0.08:  # >8% in a day = probably a parsing error
        return False
    return True


MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# One question per weekday (Mon..Sun): gives people a reason to comment or send the post on. Questions only, never advice.
ASKS = [("10 saal pehle kitne me liya tha?", "Comment me rate batao"),
        ("Ghar me shaadi hai?", "Abhi loge ya rukoge?"),
        ("Aapke sheher me aaj kya rate hai?", "Sheher + rate comment karo"),
        ("Kal kya hoga, guess karo", "Sasta ya Mehenga?"),
        ("Jise gold lena hai", "Use abhi bhejo"),
        ("Ek hi cheez chunni ho to", "Sona ya Chandi?"),
        ("Mummy roz rate poochti hain?", "Unhe ye bhej do")]


def _day(s):
    return dt.datetime.strptime(s, "%d/%m/%Y").date()


def hook(p, prev, today):
    """The day's headline, worked out only from the IBJA numbers. dir: -1 cheaper, 1 costlier, 0 flat."""
    if not p["last"]:
        return {"top": "24K, 22K, 18K aur chandi", "big": "Aaj ka rate dekho", "dir": 0}
    now, d = p["cur"]["g24"], p["cur"]["g24"] - p["last"]["g24"]
    if abs(d) < 50:
        return {"top": "Aaj sona", "big": "Lagbhag wahi rate", "dir": 0}
    down = d < 0
    word, sgn = ("SASTA", -1) if down else ("MEHENGA", 1)
    # same session (opening with opening), newest first, only days before today
    hist = [prev[x][p["session"]]["g24"] for x in sorted(prev, key=_day, reverse=True) if _day(x) < today and p["session"] in prev[x]]
    amt = f"₹{inr(abs(d))}"
    streak, cur = 0, now
    for h in hist:
        if (cur < h) if down else (cur > h):
            streak, cur = streak + 1, h
        else:
            break
    if abs(d) >= 1500:
        return {"top": "10 gram pe ek jhatke me", "big": f"{amt} {word}!", "dir": sgn}
    if len(hist) >= 5 and (now < min(hist) if down else now > max(hist)):
        return {"top": f"{amt} {word.lower()}, pichhle {len(hist)} rate me", "big": f"SABSE {word} sona!", "dir": sgn}
    if streak >= 3:
        return {"top": f"Aaj phir {amt} {word.lower()}", "big": f"Lagatar {streak} baar {word}!", "dir": sgn}
    return {"top": "10 gram pe seedha", "big": f"{amt} {word} hua!", "dir": sgn}


def since(last_date, today):
    if not last_date:
        return ""
    d = _day(last_date)
    return "kal se" if (today - d).days == 1 else f"{d.day} {MON[d.month - 1]} se"


def remotion(kind, comp, out, pj, *extra):
    cmd = ["npx", "remotion", kind, "src/index.ts", comp, os.path.abspath(out), f"--props={pj}", "--log=error", *extra]
    if os.environ.get("CHROME_PATH"):
        cmd.append(f"--browser-executable={os.environ['CHROME_PATH']}")
    subprocess.run(cmd, cwd=os.path.join(HERE, "remotion"), check=True)


def main(out_jpg, reel=False):
    d = fetch()
    print("[RATES] labels", d["labels"])
    now = dt.datetime.now(IST)
    if not rate_day(d, now):
        if os.environ.get("RATES_SAMPLE") != "1" or not d["today"]:
            print("[RATES] IBJA has not published today's rate yet, skipping (never post yesterday's as today's)")
            sys.exit(2)
        now = now.replace(hour=18) - dt.timedelta(days={0: 3, 6: 2}.get(now.weekday(), 1))  # sample: label it with its own day
    p = pick(d, now.date())
    if not p or not sane(p):
        print("[RATES] no trustworthy rate today, skipping:", p)
        sys.exit(2)
    props = {"date": now.strftime("%d %b %Y"), "weekday": now.strftime("%A"), "session": p["session"], "cur": p["cur"], "last": p["last"],
             "lastDate": p["last_date"], "since": since(p["last_date"], now.date()) or "pichhle rate se",
             "hook": hook(p, d["prev"], now.date()), "ask": dict(zip(("top", "big"), ASKS[now.weekday()]))}
    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    pj = os.path.join(tempfile.mkdtemp(), "rates.json")
    json.dump(props, open(pj, "w"), ensure_ascii=False)
    jpg = ("--image-format=jpeg", "--jpeg-quality=93")
    remotion("still", "Rates", out_jpg, pj, *jpg)
    if reel:  # a failed reel must not cost the day's post: publish.py then falls back to the image
        base = os.path.splitext(out_jpg)[0] + "_reel"
        try:
            remotion("still", "RatesReel", base + "_cover.jpg", pj, *jpg)
            remotion("render", "RatesReel", base + ".mp4", pj, "--codec=h264", "--crf=19", "--muted")
        except Exception as e:
            print("[RATES] reel render failed:", e)
    json.dump(props, open(os.path.splitext(out_jpg)[0] + ".json", "w"), ensure_ascii=False, indent=1)

    def chg(k):
        if not p["last"] or not p["last"].get(k) or not p["cur"].get(k):
            return ""
        dlt = p["cur"][k] - p["last"][k]
        return f" ({'🔺' if dlt > 0 else '🔻' if dlt < 0 else '➖'} ₹{inr(abs(dlt))})"
    c, h, ask = p["cur"], props["hook"], props["ask"]
    cap = (f"{h['top']} {h['big']}\n"
           f"Gold rate today, {props['date']} (aaj ka sone chandi ka bhav) 🪙\n\n"
           f"🟡 24K Gold (999): ₹{inr(c['g24'])} / 10g{chg('g24')}\n"
           f"🟡 22K Gold (916): ₹{inr(c['g22'])} / 10g{chg('g22')}\n"
           + (f"🟡 18K Gold (750): ₹{inr(c['g18'])} / 10g{chg('g18')}\n" if c.get("g18") else "")
           + (f"⚪ Silver (999): ₹{inr(c['silver'])} / kg{chg('silver')}\n" if c.get("silver") else "")
           + f"\n1 gram: 24K ₹{inr(c['g24'] / 10)} | 22K ₹{inr(c['g22'] / 10)}\nFarak {props['since']}.\n"
           + f"\n💬 {ask['top']} {ask['big']}\n"
           + f"\nSource: IBJA {'closing' if p['session'] == 'PM' else 'opening'} rate. GST aur making charges alag.\n"
           "City aur jeweller ke hisaab se rate thoda alag ho sakta hai.\n\n"
           "🔔 Roz ka rate dekhne ke liye follow karo @stockwalo\n📤 Us dost ko bhejo jo gold khareedne ka soch raha hai\n\n"
           "Sirf jaankari ke liye. Investment advice nahi.\n\n#GoldRate #GoldPriceToday #SilverRate #GoldRateToday #Stockwalo")
    open(os.path.splitext(out_jpg)[0] + "_caption.txt", "w").write(cap)
    print("[RATES] ok", props)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--reel"]
    main(args[0] if args else "out/rates.jpg", reel="--reel" in sys.argv)
