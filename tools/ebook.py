"""One free PDF ebook "Chart Padhna Seekho: 30 Din ka Poora Course" from all keyword cheat sheets, in day order.

python tools/ebook.py <dir with the cheat-sheet PDFs> <out.pdf>
Pages are the carousel slides (1080x1350) plus a cover, a contents page and a closing page.
"""
import json, os, sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, "assets", "fonts", n), s)
BG, TXT, MUT, GOLD = (5, 7, 10), (244, 241, 234), (142, 138, 130), (246, 183, 60)
W, H = 1080, 1350


def page():
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for y in range(0, 520):  # soft gold glow at the top
        a = int(34 * (1 - y / 520) ** 2)
        d.line([(0, y), (W, y)], fill=(5 + a, 7 + int(a * 0.7), 10))
    return im, d


def cover():
    im, d = page()
    d.text((90, 150), "STOCKWALO", font=F("InterDisplay-SemiBold.otf", 34), fill=MUT)
    d.text((90, 330), "CHART", font=F("InterDisplay-Black.otf", 150), fill=TXT)
    d.text((90, 490), "PADHNA", font=F("InterDisplay-Black.otf", 150), fill=TXT)
    d.text((90, 650), "SEEKHO", font=F("InterDisplay-Black.otf", 150), fill=GOLD)
    d.rectangle([90, 850, 270, 858], fill=GOLD)
    d.text((90, 900), "30 Din ka Poora Course", font=F("InterDisplay-Bold.otf", 58), fill=TXT)
    d.text((90, 985), "Candle se Checklist tak · Free PDF", font=F("Inter-Medium.otf", 38), fill=MUT)
    d.text((90, 1230), "@stockwalo  ·  Sirf education, koi buy/sell tip nahi", font=F("Inter-Medium.otf", 30), fill=MUT)
    return im


def contents(rows):
    im, d = page()
    d.text((90, 120), "ANDAR KYA HAI", font=F("InterDisplay-SemiBold.otf", 34), fill=GOLD)
    y = 210
    for wk, items in rows:
        d.text((90, y), wk, font=F("InterDisplay-Bold.otf", 40), fill=TXT); y += 62
        for it in items:
            d.text((120, y), ("•  " if it is items[0] else "    ") + it, font=F("Inter-Medium.otf", 30), fill=MUT); y += 44
        y += 22
    return im


def closing():
    im, d = page()
    d.text((90, 420), "Practice jaari rakho.", font=F("InterDisplay-Bold.otf", 70), fill=TXT)
    d.text((90, 520), "Backtest + journal + checklist.", font=F("InterDisplay-Bold.otf", 52), fill=GOLD)
    for i, t in enumerate(["Roz naya concept: Instagram @stockwalo", "Poori videos: YouTube @stockwalo.official",
                           "Updates: Telegram channel Stock Walo"]):
        d.text((90, 700 + i * 60), t, font=F("Inter-Medium.otf", 36), fill=TXT)
    d.text((90, 1120), "Ye PDF sirf education ke liye hai. Hum SEBI registered", font=F("Inter-Medium.otf", 28), fill=MUT)
    d.text((90, 1160), "investment adviser nahi hain. Koi buy/sell tip nahi.", font=F("Inter-Medium.otf", 28), fill=MUT)
    return im


def main(src, out):
    import pymupdf as fitz  # read the cheat-sheet pages as images
    kw = json.load(open(os.path.join(HERE, "content", "series30", "keywords.json"), encoding="utf-8"))
    order, seen = [], set()
    for k, v in sorted(((k, v) for k, v in kw.items() if isinstance(v, dict) and v.get("pdf")), key=lambda x: x[1].get("day", 99)):
        if v["pdf"] not in seen:
            seen.add(v["pdf"]); order.append((v.get("day", 0), v["pdf"]))
    topics = {}
    for d in range(1, 31):
        p = os.path.join(HERE, "content", "series30", f"day{d:02d}.json")
        if os.path.exists(p):
            topics[d] = json.load(open(p, encoding="utf-8"))["topic"]
    weeks = [("Week 1 · Chart basics", range(1, 8)), ("Week 2 · Patterns", range(8, 15)),
             ("Week 3 · Indicators", range(15, 22)), ("Week 4 · Risk + psychology", range(22, 31))]
    rows = [(w, [", ".join(topics[d] for d in r if d in topics)]) for w, r in weeks]
    import textwrap
    rows = [(w, textwrap.wrap(t, 50)[:4]) for w, (t,) in rows]
    pages = [cover(), contents(rows)]
    for day, pdf in order:
        p = os.path.join(src, pdf)
        if not os.path.exists(p):
            print("missing", pdf); continue
        for pg in fitz.open(p):
            pix = pg.get_pixmap(dpi=96)
            pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples).resize((W, H)))
    pages.append(closing())
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=96, quality=75)
    print(f"[EBOOK] {out}: {len(pages)} pages from {len(order)} cheat sheets")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
