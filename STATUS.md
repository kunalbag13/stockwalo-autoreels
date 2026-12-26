# Stockwalo auto-posting – STATUS (read this first in every new chat)

Last updated: 16 Dec 2026 (live from 17 Dec)

## Rules for working with Kunal
- Reply in Hinglish (Roman script). Kunal owns Instagram @stockwalo (~52K, Indian stock market education).
- Claude does the setup (also through Kunal's Chrome). Kunal only types passwords, OTPs and pastes tokens. Claude never types secrets and never accepts terms.
- 1 sample first, live only after Kunal's OK. No fake numbers. Cheapest option first. Education only: no buy/sell tips, targets or guaranteed returns.
- Carousels: English/Hinglish Roman text only (no Devanagari font). Devanagari only in voice lines.
- Repo is PUBLIC: never commit recordings or secrets. MegaNaukri repo is READ-ONLY.

## What is live
Series **"Chart Padhna Seekho · 30 Din"** (Day 0 on 17 Dec 2026, Day 30 on 16 Jan 2027, checklist carousel 17 Jan).
| IST | What | Where |
|---|---|---|
| 10:00 | Cartoon psychology carousel, animated slides + music on IG, stills elsewhere (26 Dec 2026 to 4 Apr 2027) | IG, FB, Telegram, Threads |
| 12:30 | Gold & silver rate post (IBJA, made live; skipped if data is missing or not sane) | IG, FB, Telegram, Threads |
| 09:00 | 60 Second Trading Challenge story, that day's chart (`game_story.py`) | IG, FB stories |
| 17:00 | Extra one-off reel, only if `<date>/extra/` is in the `queue` branch (`publish.py extra`) | IG, FB, Telegram, Threads, YouTube Shorts |
| 19:30 | Series reel | IG, FB, Telegram, Threads, YouTube Shorts |
| 20:00 | Story (reel cover) | IG, FB |
| every 15 min | Auto-DM: comment keyword → PDF cheat sheet (private reply) | IG |

- Posting: `.github/workflows/schedule.yml` → `publish.py` reads the `queue` branch (`<date>/reel.mp4, cover.jpg, story.jpg, carousel/*.jpg, *_caption*.txt, reel_meta.json`).
- Live only when `config/live_on` exists AND the run is on `main` (claude/* runs are dry).
- Auto-DM: `dm_bot.py`, keywords in `content/series30/keywords.json`, PDFs on the public `pdfs` branch (`pdfs-tips.yml`), state on `dm-state`.

- Public addresses: use https://stockwalo.pages.dev/ (game) and https://stockwalo.pages.dev/course/ (lesson site, PDFs at /course/pdf/<name>.pdf) in anything people see, never the github.io address. `cloudflare/_worker.js` fetches the nightly site and rewrites its links. To update: zip the contents of `game/` + `cloudflare/` together and upload as a new deployment of the Cloudflare Pages project `stockwalo`.
- Game: `game/` (60 Second Trading Challenge, made-up chart). Live at https://stockwalo.pages.dev/ (Cloudflare Pages project `stockwalo`, direct upload: zip the contents of `game/` and upload it as a new deployment). The chart changes by date on its own (#1 = 26 Dec 2026).

## Making content
- Episodes: `content/series30/dayNN.json`, written by `tools/week2.py`, `week3.py`, `week4.py` with helpers in `tools/sgen.py` (chart data, MA/EMA/RSI/MACD/Bollinger).
- Render: `series-reel.yml` (dispatch only, from main; checks ElevenLabs credits first) → `cine.py` (ElevenLabs "Aarush", eleven_v4, voice 13) + Remotion (`remotion/`) → additive `samples` branch.
- Carousels: `content/carousels/<name>.json` (Tips template), day 7-30 written by `tools/carousels2.py`; render with `carousel.py <name> out`.
- Cartoon carousels: text in `content/toon/set*.txt` → `node toon/build.js` → `toon.json`; dates in `content/toon/schedule.json` (`python toonday.py plan <start>` rewrites it). `publish.py` renders the day's carousel at posting time (`toonday.py`, about 40 s); if that fails it posts the queue's carousel. To skip a day, delete its line from `schedule.json`.
- Captions v2: `tools/captions_v2.py` (search keywords up top, easy comment question, max 5 hashtags, Threads short text, YouTube title/tags). `recaption.yml` rewrites queued captions.
- Queue: add `content/schedule/<name>.json` (date → reel + carousel) and push → `enqueue.yml` (only new/changed schedule files). The reels must be in `samples` at that time.
- Local preview: `CHROME_PATH=<chromium>` + `npx remotion still`.

## Accounts / secrets (all set by Kunal)
- Meta: portfolio "kunal" 181973955982177, system user Stockwalo Bot, Page 242580462278339, IG 17841465033661320. Secret IG_TOKEN (never expires).
- Telegram: TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL.
- Threads: app "Stockwalo Threads", THREADS_TOKEN (60 days, made ~16 Dec → **refresh before ~14 Feb 2027**).
- YouTube: channel "Stockwalo" @stockwalo.official (Brand Account under planmyhome.studio), YT_CLIENT_ID/SECRET/REFRESH_TOKEN. **Uploads stay private until the YouTube API audit** (unverified GCP project "stockwalo-uploader").
- ElevenLabs Starter (ELEVENLABS_API_KEY, ELEVENLABS_VOICE_ID); key can't read the credit balance.
- GEMINI_API_KEY (old formats / review).

## NEXT
1. 17 Dec: check the first live runs (carousel 10:00, gold 12:30, reel 19:30, story 20:00) and the DM bot.
2. Before ~14 Feb 2027: new Threads token (Kunal logs in, Claude sets it up).
3. YouTube API audit form, so Shorts can be public.
4. Next series after 17 Jan: more story/analogy reels (they far outperform plain concept reels on 121pips). Plan + content for Kunal's review in the first week of Jan.
5. Long YouTube videos (weekly compilation, 16:9) with Kunal's own cloned voice (Chatterbox, free): remind Kunal and ask for a 30-60 s recording then.
6. Kunal: accept the YouTube Manager invite in his Gmail.
