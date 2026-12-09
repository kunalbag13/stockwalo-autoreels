# Stockwalo auto-Reels – STATUS (read this first in every new chat)

Last updated: 8 Dec 2026

## Rules for working with Kunal
- Reply in Hinglish (Roman script). Kunal owns Instagram @stockwalo (~52K, Indian stock market / finance).
- Kunal does NOT want to do setup work: Claude does everything (also through Kunal's Chrome, which is signed in to GitHub and Meta Business Suite). Kunal only types passwords, OTPs, email codes and pastes tokens. Claude never types secrets and never accepts terms/permissions.
- Show 1 sample before anything goes live. Honest only: no fake numbers. Cheapest option first.
- MegaNaukri repo (kunalbag13/meganaukri-autopublisher) is READ-ONLY for this project. The engine was copied from it.

## What runs
| When | What | Code |
|---|---|---|
| Daily 14:00 UTC = 7:30 PM IST (GitHub cron, can start 5-30 min late) | Make 1 Reel and post it to Instagram. Posts ONLY if `config/live_on` exists, otherwise it just makes a sample. | `.github/workflows/daily-reel.yml` → `daily.py` |
| Manual | Actions → "Stockwalo daily Reel" → Run workflow: mode `sample` (video only, copied to the `samples` branch), `test` (uploads to Instagram but does not publish), `post`. Format can be forced. | same |
| Manual | Token check, no posting | `.github/workflows/token-check.yml` |

## Formats (decided 8 Dec: "Top 3 + voiceover")
Week plan in `content.WEEK`: Mon whatif, Tue quiz, Wed scam, Thu whatif, Fri quiz, Sat scam, Sun quiz.
- **whatif** (`whatif.py`, `content/whatif.json`): "1990 me ₹10,000 Sensex jitne badhte toh 2025 ke end tak kitne hote?" No Gemini; all numbers computed from sourced index levels. Only 6 combos before repeats: add more verified start points (with source URL) before going live.
- **quiz** (`content.py` + `reel_engine.quiz`): Gemini writes, a second Gemini call must solve to the same answer.
- **scam** (`content/facts.json` scam items, NSE/SEBI cautions): Gemini writes the script from a verified fact.
- explainer / myth / history also exist (not in the week plan).
- Voiceover `voice.py`: default order (9 Dec) ElevenLabs voice "Aarush" → edge-tts → Piper; clone also available (VOICE_ORDER / workflow input `voice` change it). clone = Chatterbox Multilingual on the free runner CPU with Kunal's own voice from secret VOICE_REF_B64 (never commit the clip, repo is public); ~30-60 s per line, whole job ~7 min. ElevenLabs secrets ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID. Word-by-word captions, music ducked. quiz/scam do not have voice lines yet.

## Safety (`safety.py`, runs on every Gemini output)
Rejects stock/company names, buy/sell/target/stop-loss/tips language, guaranteed-return words, broker/referral names, recent dates (< 30 days, SEBI price-data rule from 1 Jul 2026). Scam format may name the bait ("guaranteed returns"). Explainer/myth/history numbers must come from `content/facts.json`. `python safety.py` runs its self-test.

## Look
`reel_engine.py`: 1080x1920, 30 fps, dark navy + gold, faint grid, slow abstract candles, "Sirf education ke liye · Investment advice nahi" on every frame. Music: `assets/music/TEMP_meganaukri_track02.mp3` is TEMPORARY (MegaNaukri's Pixabay track). Replace with 5-6 Stockwalo tracks.

## Instagram posting (`ig_post.py`)
Resumable upload: MP4 bytes go straight from Actions to Meta (`rupload.facebook.com/ig-api-upload`), no website/public URL needed. Fallback by public URL only if PAGES_BASE is set (not set up). Max 5 hashtags (`cap_tags`). IG account id found from the token (`me/accounts`) or secret IG_USER_ID.

## Accounts / secrets
- Meta business portfolio "kunal" (id 181973955982177). App "MegaNaukri Publisher". System user **Stockwalo Bot** (id 61597360830156) created 8 Dec, app assigned (Develop app).
- GitHub secrets in this repo: GEMINI_API_KEY (NOT yet, 8 Dec), ELEVENLABS_API_KEY + ELEVENLABS_VOICE_ID + VOICE_REF_B64 (added 8 Dec), IG_TOKEN (NOT yet).
- Claude GitHub App has access to this repo (added 8 Dec).

## NEXT (in order)
1. Kunal: Meta Business Suite → kunal → Instagram profiles → Add → log in to @stockwalo. Then Claude assigns @stockwalo (Content) to Stockwalo Bot, opens "Generate token" (app MegaNaukri Publisher, Never, instagram_basic + instagram_content_publish + pages_show_list + business_management) for Kunal to click, and Kunal pastes it as secret IG_TOKEN.
2. Kunal pastes GEMINI_API_KEY (quiz/scam need it). Run `test` mode (uploads but does not publish) to prove token + resumable upload.
3. Kunal OKs a sample of each of the 3 formats → create `config/live_on` → daily posting starts.
4. Voice lines for quiz + scam; trim whatif to 30-40 s; more whatif start points; Stockwalo music tracks.
5. After 2 weeks: check Insights, consider a 2nd daily Reel (12:30 PM) and Trial Reels.
