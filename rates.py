"""Daily gold & silver rate post (IBJA benchmark rates).

python rates.py out/rates.jpg   -> fetches today's IBJA rates, writes the post image + caption + rates.json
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
        g999, g916, s999 = _num(lab.get(f"lblGold999_{sess}")), _num(lab.get(f"lblGold916_{sess}")), _num(lab.get(f"lblSilver999_{sess}") or lab.get(f"lblSilver_{sess}"))
        if not s999:  # silver label id differs: read it from the "today" table text (AM value, then PM value)
            m = re.search(r"Silver 999 (\d{5,7})(?: (\d{5,7}))? Platinum", t)
            s999 = _num(m.group(1 if sess == "AM" else 2)) if m and m.group(1 if sess == "AM" else 2) else None
        if g999:
            today[sess] = {"g24": g999, "g22": g916, "silver": s999}
    # previous days: "DD/MM/YYYY 999 995 916 750 585 silver platinum" rows; first block = AM, second = PM
    rows = re.findall(r"(\d{2}/\d{2}/\d{4}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7}) (\d{4,7})", t)
    prev = {}
    for r in rows:
        d = r[0]
        sess = "AM" if d not in prev else "PM"
        prev.setdefault(d, {})[sess] = {"g24": int(r[1]), "g22": int(r[3]), "silver": int(r[6])}
    date = re.search(r"Rates? (?:for|on|as on)? ?(\d{2}/\d{2}/\d{4})", t)
    return {"today": today, "prev": prev, "labels": {k: v for k, v in lab.items() if "Gold" in k or "Silver" in k}, "date_text": date.group(1) if date else None}


def pick(d):
    sess = "PM" if "PM" in d["today"] else "AM"
    cur = d["today"].get(sess)
    if not cur:
        return None
    days = sorted(d["prev"], key=lambda s: dt.datetime.strptime(s, "%d/%m/%Y"), reverse=True)
    last = next((d["prev"][x].get(sess) or d["prev"][x].get("AM") for x in days), None)
    return {"session": sess, "cur": cur, "last": last, "last_date": days[0] if days else None}


def sane(p):
    c = p["cur"]
    if not (50_000 < (c["g24"] or 0) < 500_000 and c["g22"] and 0.85 < c["g22"] / c["g24"] < 0.95):
        return False
    if c["silver"] and not (30_000 < c["silver"] < 800_000):
        return False
    if p["last"] and abs(c["g24"] / p["last"]["g24"] - 1) > 0.08:  # >8% in a day = probably a parsing error
        return False
    return True


def main(out_jpg):
    d = fetch()
    print("[RATES] labels", d["labels"])
    p = pick(d)
    if not p or not sane(p):
        print("[RATES] no trustworthy rate today, skipping:", p)
        sys.exit(2)
    now = dt.datetime.now(IST)
    props = {"date": now.strftime("%d %b %Y"), "weekday": now.strftime("%A"), "session": p["session"], "cur": p["cur"], "last": p["last"],
             "lastDate": p["last_date"]}
    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    pj = os.path.join(tempfile.mkdtemp(), "rates.json")
    json.dump(props, open(pj, "w"), ensure_ascii=False)
    cmd = ["npx", "remotion", "still", "src/index.ts", "Rates", os.path.abspath(out_jpg), f"--props={pj}", "--log=error", "--image-format=jpeg", "--jpeg-quality=93"]
    if os.environ.get("CHROME_PATH"):
        cmd.append(f"--browser-executable={os.environ['CHROME_PATH']}")
    subprocess.run(cmd, cwd=os.path.join(HERE, "remotion"), check=True)
    json.dump(props, open(os.path.splitext(out_jpg)[0] + ".json", "w"), ensure_ascii=False, indent=1)

    def chg(k):
        if not p["last"] or not p["last"].get(k) or not p["cur"].get(k):
            return ""
        dlt = p["cur"][k] - p["last"][k]
        return f" ({'🔺' if dlt > 0 else '🔻' if dlt < 0 else '➖'} ₹{inr(abs(dlt))})"
    c = p["cur"]
    cap = (f"Aaj ka Gold & Silver rate, {props['date']} 🪙\n\n"
           f"🟡 24K Gold (999): ₹{inr(c['g24'])} / 10g{chg('g24')}\n"
           f"🟡 22K Gold (916): ₹{inr(c['g22'])} / 10g{chg('g22')}\n"
           + (f"⚪ Silver (999): ₹{inr(c['silver'])} / kg{chg('silver')}\n" if c.get("silver") else "")
           + f"\nSource: IBJA {'closing' if p['session'] == 'PM' else 'opening'} rate. GST aur making charges alag.\n"
           "City aur jeweller ke hisaab se rate thoda alag ho sakta hai.\n\n"
           "🔔 Roz ka rate dekhne ke liye follow karo @stockwalo\n📤 Us dost ko bhejo jo gold khareedne ka soch raha hai\n\n"
           "Sirf jaankari ke liye. Investment advice nahi.\n\n#GoldRate #GoldPriceToday #SilverRate #GoldRateToday #Stockwalo")
    open(os.path.splitext(out_jpg)[0] + "_caption.txt", "w").write(cap)
    print("[RATES] ok", props)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out/rates.jpg")
