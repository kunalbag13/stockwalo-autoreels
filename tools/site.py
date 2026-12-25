"""Free lesson website for GitHub Pages: one page per series day that has already been posted, plus an index.

python tools/site.py <out_dir> [YYYY-MM-DD]   (date = today IST by default; days after it are left out)

Text comes from the approved series files (content/series30/dayNN.json): the Roman voice lines and the caption
bullets, so the site says nothing the reels did not. Images and PDFs are linked from the public branches.
"""
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("GITHUB_REPOSITORY", "kunalbag13/stockwalo-autoreels")
RAW = f"https://raw.githubusercontent.com/{REPO}"
IST = timezone(timedelta(hours=5, minutes=30))
LINKS = [("Instagram", "https://www.instagram.com/stockwalo/"), ("YouTube", "https://www.youtube.com/@stockwalo.official"),
         ("Telegram", "https://t.me/stockwalo")]
# game/ is a standalone page (intraday practice game). It lives at stockwalo.pages.dev; /trade/ only forwards there.
GAME = ('<a class="game" href="https://stockwalo.pages.dev/"><b>60 Second Trading Challenge</b><span>₹1,00,000 naqli paisa. BUY, SELL, EXIT. Kitna bana loge?</span></a>')
CSS = """
*{box-sizing:border-box}body{margin:0;background:#05070a;color:#f4f1ea;font:18px/1.65 Inter,system-ui,sans-serif}
a{color:#f6b73c}main{max-width:760px;margin:auto;padding:28px 20px 60px}header a{color:#8e8a82;text-decoration:none;font-weight:600;letter-spacing:2px}
h1{font-size:34px;line-height:1.2;margin:18px 0 6px}h2{font-size:22px;margin:34px 0 8px;color:#f6b73c}.muted{color:#8e8a82}
.card{display:block;padding:16px 18px;border:1px solid #1d2230;border-radius:14px;margin:10px 0;color:#f4f1ea;text-decoration:none}
.card:hover{border-color:#f6b73c}.day{color:#f6b73c;font-weight:700;margin-right:8px}img{max-width:100%;border-radius:14px;margin:12px 0}
ul{padding-left:22px}.game{display:block;background:#f6b73c;color:#05070a;border-radius:16px;padding:20px 22px;margin:22px 0 30px;text-decoration:none}.game b{display:block;font-size:28px;line-height:1.2;margin-bottom:4px}.cta{background:#111622;border-radius:14px;padding:16px 18px;margin-top:30px}footer{margin-top:40px;font-size:14px;color:#8e8a82}
"""


def clean(t):
    return re.sub(r"\s+", " ", t.replace("*", "")).strip()


def page(title, desc, body, canonical=""):
    return f"""<!DOCTYPE html><html lang="hi-Latn"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc[:155])}"><style>{CSS}</style></head><body><main>
<header><a href="./">STOCKWALO · CHART PADHNA SEEKHO</a></header>{body}
<div class="cta">Roz naya concept: {' · '.join(f'<a href="{u}">{n}</a>' for n, u in LINKS)}</div>
<footer>Sirf education ke liye. Hum SEBI registered investment adviser nahi hain. Koi buy/sell tip ya target nahi.</footer>
</main></body></html>"""


def dates():
    out = {}
    for f in ("week1.json", "weeks2-4.json"):
        p = os.path.join(HERE, "content", "schedule", f)
        if os.path.exists(p):
            for d, v in json.load(open(p, encoding="utf-8")).items():
                if isinstance(v, dict) and v.get("reel"):
                    out[v["reel"]] = d
    return out


def main(out, today):
    os.makedirs(out, exist_ok=True)
    kw = json.load(open(os.path.join(HERE, "content", "series30", "keywords.json"), encoding="utf-8"))
    pdf_by_day = {v["day"]: (k, v["pdf"]) for k, v in kw.items() if isinstance(v, dict) and v.get("pdf") and v.get("day")}
    when = dates()
    cards, pdfs = [], []
    for n in range(0, 31):
        name = f"day{n:02d}"
        p = os.path.join(HERE, "content", "series30", name + ".json")
        if not os.path.exists(p) or when.get(name, "9999") > today:
            continue
        ep = json.load(open(p, encoding="utf-8"))
        title = ep.get("yt", {}).get("title") or f"Day {n:02d}: {ep['topic']}"
        lines = [clean(s["say"][0]) for s in ep["scenes"] if s.get("say")]
        cap = ep.get("caption", "")
        bullets = [clean(re.sub(r"^\W+", "", l)) for l in cap.splitlines() if re.match(r"^[^\w\s#@]", l.strip() or "a") and len(l) > 12
               and not re.search(r"save kar|comment|bhejo|follow|share", l, re.I)][:6]
        seo = next((l for l in cap.splitlines() if "hindi" in l.lower() or "kya hota" in l.lower()), "")
        body = f'<h1>{html.escape(title)}</h1><p class="muted">Day {n:02d} of 30 · {html.escape(ep["topic"])}</p>'
        body += f'<img src="{RAW}/queue/{when[name]}/cover.jpg" alt="{html.escape(ep["topic"])}" loading="lazy">'
        if bullets:
            body += "<h2>Ek nazar me</h2><ul>" + "".join(f"<li>{html.escape(b)}</li>" for b in bullets) + "</ul>"
        body += "<h2>Poora lesson</h2>" + "".join(f"<p>{html.escape(l)}</p>" for l in lines)
        if n in pdf_by_day:
            k, pdf = pdf_by_day[n]
            pdfs.append(f'<a class="card" href="{RAW}/pdfs/{pdf}"><span class="day">Day {n:02d}</span>{html.escape(ep["topic"])} cheat sheet '
                        f'<span class="muted">({k})</span> ⬇</a>')
            body += f'<h2>Cheat sheet</h2><p><a href="{RAW}/pdfs/{pdf}">Free PDF download</a> · ya Instagram reel pe <b>{k}</b> comment karo.</p>'
        if ep.get("next"):
            body += f'<p class="muted">Kal (Day {n + 1:02d}): {html.escape(ep["next"])}</p>'
        open(os.path.join(out, name + ".html"), "w", encoding="utf-8").write(page(title, clean(seo) or title, body))
        cards.append(f'<a class="card" href="{name}.html"><span class="day">Day {n:02d}</span>{html.escape(ep["topic"])}</a>')
    intro = ('<h1>Chart Padhna Seekho · 30 Din</h1><p>Share market chart padhna zero se, simple Hinglish me. Roz ek concept: '
             'candlestick, support, resistance, trend, volume, patterns, indicators aur risk management.</p>'
             '<h2>Free PDFs</h2><p class="muted">Reel pe jo word comment karne ko bola tha, uski PDF yahan hai. Seedha download karo.</p>'
             f'<a class="card" href="{RAW}/pdfs/course30.pdf"><span class="day">📘 COURSE</span>Poore 30 din ka course (ek PDF) ⬇</a>')
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
        page("Chart Padhna Seekho: Share Market Chart Hindi Me | Stockwalo", "Share market chart kaise padhe, Hindi/Hinglish me free 30 din ka course.",
             GAME + intro + "".join(reversed(pdfs)) + "<h2>Lessons</h2>" + "".join(cards)))
    os.makedirs(os.path.join(out, "trade"), exist_ok=True)
    open(os.path.join(out, "trade", "index.html"), "w", encoding="utf-8").write(
        '<!DOCTYPE html><meta charset="utf-8"><title>60 Second Trading Challenge</title><meta http-equiv="refresh" content="0;url=https://stockwalo.pages.dev/">'
        '<a href="https://stockwalo.pages.dev/">Game yahan hai</a>')
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"[SITE] {len(cards)} lessons -> {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else datetime.now(IST).strftime("%Y-%m-%d"))
