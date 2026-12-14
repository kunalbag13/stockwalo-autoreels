"""Stockwalo daily run (GitHub Actions, 7:30 PM IST).

MODE (env):
  sample  -> write + render the Reel, save it as a GitHub Actions artifact, post nothing (default until live)
  test    -> sample + upload to Instagram WITHOUT publishing (checks token + upload path)
  post    -> write + render + publish. Only works when the file config/live_on exists (Kunal's OK).
FORMAT (env, optional): whatif / quiz / scam (also explainer / myth / history). Empty = weekday plan (content.WEEK).
"""
import json
import os
import sys
from datetime import datetime, timedelta, timezone

import content
import ig_post
import reel_engine
import sayer
import whatif

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
OUT = os.path.join(HERE, "out")
NOW = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {"reel_no": 0}


def main():
    mode = (os.environ.get("MODE") or "sample").strip().lower()
    live = os.path.exists(os.path.join(HERE, "config", "live_on"))
    if mode == "post" and not live:
        print("[STOP] config/live_on missing: Kunal has not approved live posting yet. Running as sample.")
        mode = "sample"
    fmt = (os.environ.get("FORMAT") or "").strip().lower() or content.WEEK[NOW.weekday()]
    st = load_state()
    os.makedirs(OUT, exist_ok=True)
    order = [fmt] + [f for f in ("whatif", "quiz", "scam") if f != fmt]  # if a format fails, fall back
    data = meta = None
    script = (os.environ.get("SCRIPT") or "").strip()
    if script:  # hand-written sample script (content/samples/<name>.json), still safety-checked
        import safety
        sj = json.load(open(os.path.join(HERE, "content", "samples", script + ".json"), encoding="utf-8"))
        fmt = sj["format"]
        data = sj.get("data") or {k: v for k, v in sj.items() if k not in ("format", "_note", "voice_env", "fact_id")}
        bad = safety.check_all({k: v for k, v in data.items() if k != "say"}, NOW.date(), fmt)
        if bad:
            sys.exit(f"sample script failed safety: {bad}")
        meta = {"model": "hand-written sample", "tries": 1, "topic": script}
        for k, v in (sj.get("voice_env") or {}).items():  # e.g. more energetic ElevenLabs settings for this sample
            os.environ[k] = str(v)
        order = []
    for f in order:
        try:
            if f == "whatif":
                data, meta = whatif.build(st, NOW.toordinal())
                meta.setdefault("model", "template")
                meta.setdefault("tries", 1)
                meta.setdefault("topic", "whatif")
            else:
                data, meta = content.write(f, st, NOW.date())
            fmt = f
            break
        except Exception as e:
            print(f"[WARN] {f} failed: {e}")
    if not data:
        sys.exit("No safe content today, nothing posted.")
    if fmt in ("scam", "quiz"):
        sayer.add_say(fmt, data)
    no = st.get("reel_no", 0) + 1
    seed = NOW.toordinal()
    path = os.path.join(OUT, f"stockwalo_{NOW:%Y%m%d}_{fmt}.mp4")
    info = reel_engine.make(fmt, data, path, seed=seed, number=no if fmt == "quiz" else None)
    cap = whatif.caption(data, reel_engine.HANDLE) if fmt == "whatif" else content.caption(fmt, data, reel_engine.HANDLE)
    open(path.replace(".mp4", "_caption.txt"), "w", encoding="utf-8").write(cap)
    json.dump({"format": fmt, "data": data, "meta": {k: v for k, v in meta.items() if k != "fact" and isinstance(v, (str, int, float, list))}, "video": info},
              open(path.replace(".mp4", ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"[REEL] {fmt} #{no} | {info} | by {meta['model']} in {meta['tries']} tries | topic: {meta['topic']}")
    print(cap)
    if mode in ("test", "post"):
        pages = os.environ.get("PAGES_BASE", "").rstrip("/")
        url = f"{pages}/{os.path.basename(path)}" if pages else None
        ok, res = ig_post.post_reel(path, cap, public_url=url, publish=(mode == "post"))
        print(f"[IG] {'OK' if ok else 'FAILED'}: {res}")
        if not ok:
            sys.exit(1)
    if mode == "post":
        st["reel_no"] = no
        st.setdefault("log", []).append(f"{NOW:%Y-%m-%d} {fmt} {meta['topic']}")
        st["log"] = st["log"][-60:]
    if mode != "sample" or os.environ.get("SAVE_STATE_IN_SAMPLE"):
        json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        print(ig_post.check_token())
    else:
        main()
