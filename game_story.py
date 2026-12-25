"""Daily story for the 60 Second Trading Challenge: a 1080x1920 picture of that day's real opening chart.

    python game_story.py OUT.jpg [YYYY-MM-DD]

Draws game/index.html itself (same chart players get that day), so it never runs out and needs no queue.
The Graph API cannot add a link sticker, so the picture says where the link is (bio).
"""
import asyncio
import os
import sys
from datetime import date, datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(HERE, "game", "index.html")
FIRST = date(2026, 12, 26)  # challenge #1, same as in game/index.html
LINES = [("Upar jayega", "ya neeche?"), ("Tum hote to", "BUY ya SELL?"), ("60 second mein", "kitna bana loge?"),
         ("Yahan se", "kya karoge?"), ("Profit ya loss?", "Khel ke dekho."), ("Ye chart", "kahan jayega?"),
         ("Kal se better", "kar paoge?")]
PAGE = """<!DOCTYPE html><meta charset=utf-8><style>
@font-face{font-family:Mk;font-weight:500 700;src:url(fonts/inter.woff2)}
@font-face{font-family:Mk;font-weight:500 700;src:url(fonts/inter-x.woff2);unicode-range:U+20B9}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:#fff;color:#111418;font:500 40px/1.2 Mk;text-align:center;position:relative;overflow:hidden}
.n{position:absolute;top:240px;width:100%%;color:#6a717b;font-size:40px}
h1{position:absolute;top:304px;width:100%%;font-size:104px;line-height:1.08;letter-spacing:-.02em}
.p{position:absolute;left:215px;top:575px;width:650px;height:900px;border:4px solid #111418;border-radius:56px;overflow:hidden}
iframe{position:absolute;left:0;top:0;border:0;width:396px;height:552px;transform:scale(1.6212);transform-origin:0 0}
.b{position:absolute;top:1512px;width:100%%;font-size:54px;font-weight:700}
.s{position:absolute;top:1590px;width:100%%;color:#6a717b;font-size:30px}
</style><p class=n>60 Second Trading Challenge #%d</p><h1>%s<br>%s</h1><div class=p><iframe src=index.html></iframe></div>
<p class=b>Khelo, link bio mein hai</p><p class=s>Naqli paisa, banawati chart. Sirf practice.</p>"""


async def render(out, day):
    from playwright.async_api import async_playwright
    no = (day - FIRST).days + 1
    tmp = os.path.join(HERE, "game", "_story.html")
    open(tmp, "w", encoding="utf-8").write(PAGE % ((no,) + LINES[(no - 1) % len(LINES)]))
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            pg = await b.new_page(viewport={"width": 1080, "height": 1920})
            # the game picks its chart from the clock: show it noon of the wanted day
            await pg.add_init_script("{const D=Date,t=new D(%d,%d,%d,12).getTime();Date=class extends D{constructor(...a){a.length?super(...a):super(t)}static now(){return t}}}"
                                     % (day.year, day.month - 1, day.day))
            await pg.goto("file://" + tmp)
            f = next(x for x in pg.frames if x.url.endswith("index.html"))
            await f.evaluate("async()=>{await document.fonts.ready;__spd=0;document.getElementById('go').click();"
                             "__t.G.t=.8*(10+__t.G.day%5)}")  # 10-14 candles in: enough to have an opinion
            await pg.wait_for_timeout(500)
            shown = await f.evaluate("__t.G.day")
            if shown != no:
                raise RuntimeError(f"game shows #{shown}, wanted #{no}")
            await pg.screenshot(path=out, type="jpeg", quality=93)
            await b.close()
    finally:
        os.remove(tmp)
    return out


def make(out, day):
    return asyncio.run(render(out, date.fromisoformat(day)))


if __name__ == "__main__":
    ist = datetime.now(timezone(timedelta(hours=5, minutes=30))).strftime("%Y-%m-%d")
    print(make(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ist))
