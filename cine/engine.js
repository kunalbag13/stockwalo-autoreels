/* Stockwalo series engine v2: minimal, chart-driven trading-education Reels.
   One frame per call: window.frame(t). Timeline comes from cine.py (scenes with start/dur, caption groups).
   A scene = { text: [{t, s, at, y, strike}], viz: "<name>", ...params }.
   Text styles (s): thin, label, big, acc, red, green, body, huge. *word* inside t = accent colour. */
const W = 1080, H = 1920;
const cv = document.getElementById("c");
const g = cv.getContext("2d");
const C = { bg: "#070605", txt: "#f3efe6", mut: "#8d867a", dim: "#3a352d", gold: "#f2b43a", green: "#2fd38b",
            red: "#ff4b55", blue: "#4ea8ff" };
let ACC = C.gold;
const cl = (x) => Math.max(0, Math.min(1, x));
const P = (t, a, d) => cl((t - a) / d);
const eo = (x) => 1 - Math.pow(1 - cl(x), 3);
const eb = (x) => { x = cl(x); const c = 1.5, y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const eio = (x) => { x = cl(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const lerp = (a, b, k) => a + (b - a) * k;
function rgba(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; }
function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

let TL = null, DUST = [], DAYPATH = [], CANDLES = [];

// ------------------------------------------------------------------ data
const X0 = 150, X1 = 930, Y0 = 640, Y1 = 1180;     // chart box
const PMIN = 97.6, PMAX = 104.8;
const py = (p) => Y1 - (p - PMIN) / (PMAX - PMIN) * (Y1 - Y0);
const OHLC = { o: 100, h: 104, l: 98.5, c: 103 };
function buildDayPath() {
  const keys = [100, 101.4, 100.7, 102.6, 104, 102.8, 101.2, 99.6, 98.5, 99.7, 101.5, 102.1, 101.7, 103];
  const r = rng(21), pts = [];
  const n = 150;
  for (let i = 0; i <= n; i++) {
    const u = i / n * (keys.length - 1), k = Math.floor(u), f = u - k;
    const a = keys[k], b = keys[Math.min(k + 1, keys.length - 1)];
    let p = lerp(a, b, (1 - Math.cos(f * Math.PI)) / 2);
    if (i > 0 && i < n && Math.abs(p - 104) > 0.15 && Math.abs(p - 98.5) > 0.15) p += (r() - 0.5) * 0.35;
    pts.push(p);
  }
  return pts;
}
function buildCandles(n, seed) {
  const r = rng(seed), out = [];
  let p = 100;
  for (let i = 0; i < n; i++) {
    const drift = Math.sin(i / 5) * 0.6 + 0.25;
    const o = p, c = o + drift + (r() - 0.5) * 2.2;
    const h = Math.max(o, c) + r() * 0.9, l = Math.min(o, c) - r() * 0.9;
    out.push({ o, h, l, c }); p = c;
  }
  return out;
}

window.setup = function (tl) {
  TL = tl;
  ACC = C[tl.accent] || C.gold;
  const r = rng(tl.seed || 7);
  DUST = Array.from({ length: 40 }, () => ({ x: r() * W, y: r() * H, s: 0.8 + r() * 1.8, v: 6 + r() * 16, a: 0.08 + r() * 0.25 }));
  DAYPATH = buildDayPath();
  CANDLES = buildCandles(30, 5);
  return Promise.all(["40px DThin", "40px DLight", "40px DSemi", "40px DBold", "40px DBlack", "40px IMed", "40px Pop", "40px PopM"]
    .map((f) => document.fonts.load(f))).then(() => document.fonts.ready).then(() => true);
};

// ------------------------------------------------------------------ text
const ST = {
  thin:  { fam: "DLight", size: 58, ls: 12, col: () => C.mut, up: true },
  label: { fam: "IMed", size: 30, ls: 9, col: () => C.mut, up: true },
  big:   { fam: "DSemi", size: 116, ls: 2, col: () => C.txt, up: true },
  acc:   { fam: "DSemi", size: 116, ls: 2, col: () => ACC, up: true, glow: 34 },
  red:   { fam: "DBold", size: 120, ls: 2, col: () => C.red, up: true, glow: 40 },
  green: { fam: "DBold", size: 120, ls: 2, col: () => C.green, up: true, glow: 34 },
  body:  { fam: "DLight", size: 60, ls: 0, col: () => C.txt, up: false },
  huge:  { fam: "DThin", size: 300, ls: 0, col: () => C.txt, up: true },
};
function segs(s) { const out = []; let hi = false; for (const p of String(s).split("*")) { if (p) out.push([p, hi]); hi = !hi; } return out; }
function plain(s) { return String(s).replace(/\*/g, ""); }
function measure(s, st, size) { g.font = `${size}px ${st.fam}`; g.letterSpacing = st.ls + "px"; const w = g.measureText(st.up ? plain(s).toUpperCase() : plain(s)).width; g.letterSpacing = "0px"; return w; }
function text(s, x, y, styleName, o = {}) {
  const st = ST[styleName] || ST.big;
  let size = o.size || st.size;
  while (size > 26 && measure(s, st, size) > (o.maxW || 920)) size -= 2;
  g.font = `${size}px ${st.fam}`; g.letterSpacing = st.ls + "px"; g.textBaseline = "alphabetic"; g.textAlign = "left";
  const parts = segs(st.up ? String(s).toUpperCase() : s);
  const wid = parts.reduce((a, [t]) => a + g.measureText(t).width, 0) - st.ls;
  let cx = o.align === "left" ? x : x - wid / 2;
  for (const [t, hi] of parts) {
    const col = hi ? ACC : (o.col || st.col());
    g.fillStyle = col;
    if (st.glow || hi) { g.shadowColor = col; g.shadowBlur = st.glow || 26; }
    g.fillText(t, cx, y); g.shadowBlur = 0;
    cx += g.measureText(t).width;
  }
  g.letterSpacing = "0px";
  return { w: wid, size, x0: o.align === "left" ? x : x - wid / 2 };
}
const LINEH = { thin: 1.5, label: 1.9, big: 1.12, acc: 1.12, red: 1.12, green: 1.12, body: 1.35, huge: 1.0 };
function drawTexts(items, lt, y0) {
  let y = y0;
  for (const it of items || []) {
    const st = ST[it.s || "big"];
    const size = it.size || st.size;
    if (it.y) y = it.y; else y += size * (LINEH[it.s || "big"] || 1.2) * (it.gap || 1);
    const k = P(lt, it.at || 0, 0.45);
    if (k <= 0) continue;
    g.save(); g.globalAlpha *= eo(k);
    const rise = (1 - eo(k)) * 26;
    let r;
    if (it.s === "red") { // shake in
      const sh = (1 - cl(k * 1.6)) * Math.sin(lt * 70) * 14;
      r = text(it.t, W / 2 + sh, y + rise, "red", it);
    } else r = text(it.t, W / 2, y + rise, it.s || "big", it);
    if (it.strike !== undefined) {
      const sk = eo(P(lt, it.strike, 0.35));
      if (sk > 0) {
        g.strokeStyle = C.red; g.lineWidth = Math.max(4, r.size * 0.06); g.lineCap = "round"; g.shadowColor = C.red; g.shadowBlur = 16;
        g.beginPath(); g.moveTo(r.x0 - 10, y - r.size * 0.34); g.lineTo(r.x0 - 10 + (r.w + 20) * sk, y - r.size * 0.34); g.stroke(); g.shadowBlur = 0;
      }
    }
    g.restore();
  }
}

// ------------------------------------------------------------------ background + chrome + captions
function background(t) {
  g.fillStyle = C.bg; g.fillRect(0, 0, W, H);
  const gx = W / 2 + Math.sin(t * 0.25) * 140;
  const r1 = g.createRadialGradient(gx, 260, 0, gx, 260, 1100);
  r1.addColorStop(0, rgba(ACC, 0.11)); r1.addColorStop(0.5, rgba(ACC, 0.03)); r1.addColorStop(1, rgba(ACC, 0));
  g.fillStyle = r1; g.fillRect(0, 0, W, H);
  g.strokeStyle = "rgba(255,240,220,0.028)"; g.lineWidth = 1;
  for (let y = 0; y < H; y += 80) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  for (let x = 60; x < W; x += 80) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
  for (const d of DUST) {
    const y = ((d.y - t * d.v) % H + H) % H;
    g.fillStyle = rgba(ACC, d.a * (0.6 + 0.4 * Math.sin(t * 1.7 + d.x)));
    g.beginPath(); g.arc(d.x, y, d.s, 0, 7); g.fill();
  }
  const v = g.createRadialGradient(W / 2, H * 0.45, 420, W / 2, H * 0.45, 1250);
  v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.7)");
  g.fillStyle = v; g.fillRect(0, 0, W, H);
}
function chrome(t) {
  g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, 0, W, 5);
  g.fillStyle = ACC; g.fillRect(0, 0, W * cl(t / TL.total), 5);
  g.font = "24px IMed"; g.letterSpacing = "7px"; g.fillStyle = "rgba(243,239,230,0.28)";
  g.textAlign = "left"; g.fillText("STOCKWALO", 70, 190);
  g.textAlign = "right"; g.fillText(`DAY ${String(TL.day).padStart(2, "0")}`, W - 70, 190);
  g.textAlign = "center"; g.fillStyle = "rgba(243,239,230,0.2)"; g.font = "22px IMed";
  g.fillText(`${TL.of} DIN · ${TL.of} CONCEPTS · SIRF EDUCATION`, W / 2, 1560);
  g.letterSpacing = "0px"; g.textAlign = "left";
}
function captions(t) {
  const grp = TL.groups.find((q) => t >= q.t0 && t < q.t1);
  if (!grp) return;
  const size = 50, sp = 16, pad = 14, y = 1440;
  g.font = `${size}px Pop`;
  const ws = grp.words.map((w) => ({ ...w, wd: g.measureText(w.w).width + (w.hi ? pad * 2 : 0) }));
  const tot = ws.reduce((a, w) => a + w.wd, 0) + sp * (ws.length - 1);
  let x = (W - tot) / 2;
  const k = eo(P(t, grp.t0, 0.15));
  g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * 10);
  for (const w of ws) {
    const on = t >= w.t0;
    if (w.hi) {
      g.fillStyle = on ? ACC : rgba(ACC, 0.4);
      g.beginPath(); g.roundRect(x, y - size * 0.88, w.wd, size * 1.2, 12); g.fill();
      g.fillStyle = "#120d04"; g.fillText(w.w, x + pad, y);
    } else {
      g.fillStyle = on ? C.txt : "rgba(243,239,230,0.4)";
      g.shadowColor = "rgba(0,0,0,0.95)"; g.shadowBlur = 14; g.fillText(w.w, x, y); g.shadowBlur = 0;
    }
    x += w.wd + sp;
  }
  g.restore();
}

// ------------------------------------------------------------------ chart pieces
function guide(p, label, col, k, side = "left", value = true) {
  const y = py(p);
  g.save(); g.globalAlpha *= k;
  g.strokeStyle = rgba(col, 0.55); g.lineWidth = 2; g.setLineDash([6, 10]);
  g.beginPath(); g.moveTo(X0 - 30, y); g.lineTo(X0 - 30 + (X1 - X0 + 60) * eo(k), y); g.stroke(); g.setLineDash([]);
  g.font = "26px IMed"; g.letterSpacing = "5px"; g.fillStyle = col;
  const s = label + (value ? `  ₹${p}` : "");
  if (side === "left") { g.textAlign = "left"; g.fillText(s, X0 - 30, y - 14); } else { g.textAlign = "right"; g.fillText(s, X1 + 30, y - 14); }
  g.letterSpacing = "0px"; g.textAlign = "left";
  g.restore();
}
function linePath(pts, upto, col = C.txt, width = 5, xs = X0, xe = X1) {
  const n = pts.length - 1, m = Math.max(1, Math.floor(upto * n));
  g.save(); g.lineJoin = "round"; g.lineCap = "round"; g.lineWidth = width; g.strokeStyle = col; g.shadowColor = col; g.shadowBlur = 14;
  g.beginPath();
  for (let i = 0; i <= m; i++) { const x = lerp(xs, xe, i / n), y = py(pts[i]); i ? g.lineTo(x, y) : g.moveTo(x, y); }
  g.stroke(); g.shadowBlur = 0;
  const hx = lerp(xs, xe, m / n), hy = py(pts[m]);
  g.fillStyle = col; g.beginPath(); g.arc(hx, hy, 9, 0, 7); g.fill();
  g.strokeStyle = rgba(col.startsWith("#") ? col : "#ffffff", 0.35); g.lineWidth = 2; g.beginPath(); g.arc(hx, hy, 20, 0, 7); g.stroke();
  g.restore();
  return [hx, hy];
}
function candle(x, c, w, k = 1, glow = true, alpha = 1) {
  const up = c.c >= c.o, col = up ? C.green : C.red;
  const yo = py(c.o), yc = py(c.c), yh = py(c.h), yl = py(c.l);
  const mid = (yo + yc) / 2;
  g.save(); g.globalAlpha *= alpha;
  g.strokeStyle = col; g.lineWidth = Math.max(3, w * 0.09);
  if (glow) { g.shadowColor = col; g.shadowBlur = 24; }
  g.beginPath(); g.moveTo(x, lerp(mid, yh, k)); g.lineTo(x, lerp(mid, yl, k)); g.stroke();
  g.fillStyle = col;
  const top = lerp(mid, Math.min(yo, yc), k), bot = lerp(mid, Math.max(yo, yc), k);
  g.beginPath(); g.roundRect(x - w / 2, top, w, Math.max(4, bot - top), Math.min(8, w * 0.12)); g.fill();
  g.restore();
}
function axisTimes(k) {
  g.save(); g.globalAlpha *= k * 0.8; g.font = "26px IMed"; g.letterSpacing = "4px"; g.fillStyle = C.mut;
  g.fillText("9:15", X0 - 10, Y1 + 70); g.textAlign = "right"; g.fillText("3:30", X1 + 10, Y1 + 70);
  g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; g.beginPath(); g.moveTo(X0, Y1 + 30); g.lineTo(X1, Y1 + 30); g.stroke();
  g.restore(); g.letterSpacing = "0px"; g.textAlign = "left";
}
function tag(textS, x, y, col, k = 1) {
  g.save(); g.globalAlpha *= k;
  g.font = "28px IMed"; g.letterSpacing = "5px";
  const w = g.measureText(textS).width + 40;
  g.fillStyle = rgba(col, 0.14); g.strokeStyle = rgba(col, 0.8); g.lineWidth = 2;
  g.beginPath(); g.roundRect(x - w / 2, y - 30, w, 60, 10); g.fill(); g.stroke();
  g.fillStyle = col; g.textAlign = "center"; g.fillText(textS, x + 2, y + 10);
  g.restore(); g.letterSpacing = "0px"; g.textAlign = "left";
}

// ------------------------------------------------------------------ visuals
const V = {};

// hook: price line racing through the day, then collapses into one candle
V.hookline = (s, t, d) => {
  const draw = eio(P(t, 0.0, Math.max(1.2, d * 0.55)));
  const col = eo(P(t, d * 0.62, 0.5));
  if (col < 1) { g.save(); g.globalAlpha *= 1 - col; linePath(DAYPATH, draw, C.txt, 5, lerp(X0, W / 2, col), lerp(X1, W / 2, col)); g.restore(); }
  if (col > 0) candle(W / 2, OHLC, 120, eb(col));
};

V.pricepath = (s, t, d) => {
  const span = Math.max(2, d - 1.0);
  const draw = eio(P(t, 0.2, span));
  axisTimes(eo(P(t, 0, 0.4)));
  linePath(DAYPATH, draw);
  const n = DAYPATH.length - 1;
  const iH = DAYPATH.indexOf(Math.max(...DAYPATH)), iL = DAYPATH.indexOf(Math.min(...DAYPATH));
  guide(OHLC.o, "OPEN", C.txt, P(t, 0.2, 0.4));
  if (draw * n >= iH) guide(OHLC.h, "HIGH", C.green, P(t, 0.2 + span * iH / n, 0.4), "right");
  if (draw * n >= iL) guide(OHLC.l, "LOW", C.red, P(t, 0.2 + span * iL / n, 0.4), "right");
  if (draw >= 0.999) guide(OHLC.c, "CLOSE", ACC, P(t, 0.2 + span, 0.4), "right");
};

V.candleform = (s, t, d) => {
  const k = eio(P(t, 0.1, 1.2));
  g.save(); g.globalAlpha *= 1 - k;
  linePath(DAYPATH, 1, C.txt, 5, lerp(X0, W / 2, k), lerp(X1, W / 2, k));
  g.restore();
  const kb = eo(P(t, Math.min(2.2, d * 0.45), 0.4)), kw = eo(P(t, Math.min(2.9, d * 0.62), 0.4));
  const gk = 1 - 0.8 * Math.max(kb, kw);
  for (const [p, l, c] of [[OHLC.o, "OPEN", C.txt], [OHLC.h, "HIGH", C.green], [OHLC.l, "LOW", C.red], [OHLC.c, "CLOSE", ACC]]) guide(p, l, c, gk, l === "OPEN" ? "left" : "right");
  const kc = eb(P(t, 0.9, 0.6));
  if (kc > 0) candle(W / 2, OHLC, 130, kc);
  if (kb > 0) { // body bracket
    g.save(); g.globalAlpha *= kb; g.strokeStyle = C.green; g.lineWidth = 3;
    const x = W / 2 - 120, a = py(OHLC.c), b = py(OHLC.o);
    g.beginPath(); g.moveTo(x + 20, a); g.lineTo(x, a); g.lineTo(x, b); g.lineTo(x + 20, b); g.stroke();
    g.beginPath(); g.moveTo(x, b); g.lineTo(x, Y1 + 50); g.stroke();
    g.restore(); tag("BODY = ASLI MOVE", W / 2 - 150, Y1 + 90, C.green, kb);
  }
  if (kw > 0) {
    g.save(); g.globalAlpha *= kw; g.strokeStyle = ACC; g.lineWidth = 3;
    const y = (py(OHLC.h) + py(OHLC.c)) / 2;
    g.beginPath(); g.moveTo(W / 2 + 20, y); g.lineTo(W / 2 + 160, y); g.lineTo(W / 2 + 160, py(OHLC.h) - 60); g.stroke(); g.restore();
    tag("WICK = REJECTION", W / 2 + 160, py(OHLC.h) - 90, ACC, kw);
  }
};

V.pair = (s, t, d) => {
  const kg = eb(P(t, 0.3, 0.6)), kr = eb(P(t, Math.min(2.0, d * 0.45), 0.6));
  const G = { o: 100, h: 104, l: 98.5, c: 103 }, R = { o: 103, h: 104, l: 98.5, c: 100 };
  if (kg > 0) {
    candle(W / 2 - 220, G, 130, kg);
    tag("CLOSE > OPEN", W / 2 - 220, Y1 + 40, C.green, cl(kg));
    g.save(); g.globalAlpha *= cl(kg); text("BUYERS JEETE", W / 2 - 220, Y1 + 130, "label", { col: C.green, maxW: 420 }); g.restore();
  }
  if (kr > 0) {
    candle(W / 2 + 220, R, 130, kr);
    tag("CLOSE < OPEN", W / 2 + 220, Y1 + 40, C.red, cl(kr));
    g.save(); g.globalAlpha *= cl(kr); text("SELLERS JEETE", W / 2 + 220, Y1 + 130, "label", { col: C.red, maxW: 420 }); g.restore();
  }
};

V.myth = (s, t, d) => {
  const k = eb(P(t, 0.2, 0.6));
  const big = { o: 98.2, h: 104.3, l: 97.9, c: 104 };
  candle(W / 2 - 120, big, 140, k);
  // the "future" zone: dotted box with ?
  const kf = eo(P(t, 0.8, 0.5));
  g.save(); g.globalAlpha *= kf; g.strokeStyle = rgba(C.txt, 0.4); g.lineWidth = 3; g.setLineDash([10, 12]);
  g.beginPath(); g.roundRect(W / 2 + 30, Y0 + 40, 300, Y1 - Y0 - 80, 20); g.stroke(); g.setLineDash([]);
  text("KAL?", W / 2 + 180, (Y0 + Y1) / 2 + 30, "thin", { size: 70, col: C.mut, maxW: 280 });
  g.restore();
};

V.wick = (s, t, d) => {
  const R = { o: 100.4, h: 104.5, l: 100, c: 101 };
  const span = Math.max(1.4, d * 0.4);
  const up = eio(P(t, 0.2, span * 0.5)), dn = eio(P(t, 0.2 + span * 0.5, span * 0.5));
  const cur = lerp(lerp(R.o, R.h, up), R.c, dn);
  const hi = lerp(R.o, R.h, up);
  const x = W / 2;
  // live candle while price moves
  const live = { o: R.o, h: hi, l: R.l, c: cur };
  candle(x, live, 130, 1);
  if (dn > 0.05) { // ghost of where it went
    g.save(); g.globalAlpha *= 0.35 * (1 - dn * 0.4); g.setLineDash([8, 10]); g.strokeStyle = C.red; g.lineWidth = 3;
    g.beginPath(); g.moveTo(x - 90, py(R.h)); g.lineTo(x + 90, py(R.h)); g.stroke(); g.restore();
  }
  const ka = eo(P(t, 0.2 + span + 0.1, 0.4));
  if (ka > 0) {
    g.save(); g.globalAlpha *= ka; g.strokeStyle = C.red; g.fillStyle = C.red; g.lineWidth = 6; g.shadowColor = C.red; g.shadowBlur = 20;
    const ax = x + 150, a0 = py(R.h) - 10, a1 = py(R.h) + 170 * ka;
    g.beginPath(); g.moveTo(ax, a0); g.lineTo(ax, a1); g.stroke();
    g.beginPath(); g.moveTo(ax - 22, a1 - 26); g.lineTo(ax, a1 + 6); g.lineTo(ax + 22, a1 - 26); g.fill();
    g.restore();
    tag("SELLERS NE DHAKKA DIYA", x + 80, py(R.h) - 70, C.red, ka);
  }
};

V.chart = (s, t, d) => {
  const n = CANDLES.length, k = P(t, 0.2, Math.max(1.5, d - 1.2));
  const lo = Math.min(...CANDLES.map((c) => c.l)), hi = Math.max(...CANDLES.map((c) => c.h));
  const map = (c) => ({ o: PMIN + (c.o - lo) / (hi - lo) * (PMAX - PMIN), h: PMIN + (c.h - lo) / (hi - lo) * (PMAX - PMIN),
                        l: PMIN + (c.l - lo) / (hi - lo) * (PMAX - PMIN), c: PMIN + (c.c - lo) / (hi - lo) * (PMAX - PMIN) });
  const step = (X1 - X0) / n;
  for (let i = 0; i < n; i++) {
    const kk = cl(k * n - i);
    if (kk <= 0) break;
    candle(X0 + step * (i + 0.5), map(CANDLES[i]), step * 0.62, eb(kk), i === Math.floor(k * n));
  }
};

V.pdf = (s, t, d) => {
  const k = eb(P(t, 0.3, 0.6));
  const cx = W / 2, cy = 900 + Math.sin(t * 1.6) * 8, w = 400, h = 520;
  g.save(); g.translate(cx, cy + (1 - cl(k)) * 80); g.rotate(-0.05 + Math.sin(t * 1.1) * 0.015); g.globalAlpha *= cl(k);
  g.shadowColor = rgba(ACC, 0.6); g.shadowBlur = 60;
  g.fillStyle = "#17130c"; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, 18); g.fill(); g.shadowBlur = 0;
  g.strokeStyle = rgba(ACC, 0.9); g.lineWidth = 3; g.stroke();
  g.fillStyle = ACC; g.beginPath(); g.roundRect(-w / 2 + 28, -h / 2 + 28, 92, 40, 8); g.fill();
  g.fillStyle = "#120d04"; g.font = "24px Pop"; g.fillText("PDF", -w / 2 + 48, -h / 2 + 57);
  g.fillStyle = C.txt; g.font = "48px DSemi"; g.letterSpacing = "2px";
  (s.pdf || "CHEAT SHEET").split("\n").forEach((ln, i) => g.fillText(ln.toUpperCase(), -w / 2 + 28, -h / 2 + 140 + i * 56));
  g.letterSpacing = "0px";
  const mini = [{ o: 100, h: 104, l: 98.5, c: 103 }, { o: 103, h: 104, l: 98.5, c: 100 }, { o: 100.4, h: 104.5, l: 100, c: 101 }, { o: 101, h: 101.4, l: 98, c: 101.2 }];
  g.save(); g.translate(0, 20); g.scale(0.42, 0.42); g.translate(-W / 2, -py(101.3));
  mini.forEach((c, i) => candle(W / 2 - 330 + i * 220, c, 90, 1, false));
  g.restore();
  g.fillStyle = rgba(C.mut, 0.4);
  for (let i = 0; i < 3; i++) { g.beginPath(); g.roundRect(-w / 2 + 28, h / 2 - 120 + i * 30, 300 - i * 60, 12, 6); g.fill(); }
  g.restore();
  // comment box typing the keyword
  const kb = eo(P(t, 1.1, 0.4));
  if (kb > 0) {
    g.save(); g.globalAlpha *= kb;
    const bx = 150, by = 1230, bw = W - 300, bh = 96;
    g.fillStyle = "rgba(255,255,255,0.06)"; g.strokeStyle = "rgba(255,255,255,0.22)"; g.lineWidth = 2;
    g.beginPath(); g.roundRect(bx, by, bw, bh, 48); g.fill(); g.stroke();
    const word = s.keyword || "CANDLE", nch = Math.floor(cl((t - 1.4) / 0.9) * word.length);
    g.font = "40px Pop"; g.fillStyle = nch ? C.txt : C.mut;
    g.fillText(nch ? word.slice(0, nch) : "Add a comment…", bx + 44, by + 62);
    if (nch < word.length && Math.floor(t * 3) % 2 === 0) g.fillRect(bx + 48 + g.measureText(word.slice(0, nch)).width, by + 26, 3, 46);
    const sent = P(t, 2.5, 0.2) > 0;
    g.fillStyle = sent ? ACC : rgba(ACC, 0.35); g.beginPath(); g.roundRect(bx + bw - 150, by + 18, 126, 60, 30); g.fill();
    g.fillStyle = "#120d04"; g.font = "30px Pop"; g.fillText("Post", bx + bw - 120, by + 59);
    g.restore();
  }
};

V.daytitle = (s, t, d) => {
  const k = eo(P(t, 0, 0.5));
  g.save(); g.globalAlpha *= k;
  text("LEARNING", W / 2, 700, "thin");
  g.restore();
  const k2 = eo(P(t, 0.2, 0.6));
  g.save(); g.globalAlpha *= k2; g.translate(0, (1 - k2) * 30);
  text(`DAY ${String(TL.day).padStart(2, "0")}`, W / 2, 870, "big", { size: 170 });
  g.fillStyle = ACC; g.shadowColor = ACC; g.shadowBlur = 16; g.fillRect(W / 2 - 120 * k2, 920, 240 * k2, 4); g.shadowBlur = 0;
  g.restore();
  const k3 = eo(P(t, 0.7, 0.5));
  g.save(); g.globalAlpha *= k3;
  text(s.topic || TL.topic, W / 2, 1040, "acc", { size: 96 });
  text(`${TL.series}`, W / 2, 1120, "label");
  g.restore();
};

V.daydone = (s, t, d) => {
  const k = eo(P(t, 0, 0.4));
  g.save(); g.globalAlpha *= k * (1 - eo(P(t, 1.6, 0.4)) * 0.75);
  const r = text(`DAY ${String(TL.day).padStart(2, "0")}`, W / 2 - 50, 760, "thin", { size: 120 });
  const ck = eo(P(t, 0.4, 0.4));
  g.strokeStyle = ACC; g.lineWidth = 9; g.lineCap = "round"; g.lineJoin = "round"; g.shadowColor = ACC; g.shadowBlur = 20;
  const cx = r.x0 + r.w + 70, cy = 720;
  g.beginPath(); g.moveTo(cx - 30, cy); g.lineTo(cx - 30 + 22 * cl(ck * 2), cy + 22 * cl(ck * 2));
  if (ck > 0.5) g.lineTo(cx - 8 + 50 * (ck - 0.5) * 2, cy + 22 - 54 * (ck - 0.5) * 2);
  g.stroke(); g.restore();
  const k2 = eo(P(t, 1.7, 0.5));
  if (k2 > 0) {
    g.save(); g.globalAlpha *= k2; g.translate(0, (1 - k2) * 30);
    text(`LEARNING DAY ${String(TL.day + 1).padStart(2, "0")}`, W / 2, 950, "thin", { size: 52 });
    text(TL.next || "", W / 2, 1075, "acc", { size: 110 });
    // tiny zig-zag preview that bounces off a floor (support)
    g.strokeStyle = C.txt; g.lineWidth = 4; g.shadowColor = C.txt; g.shadowBlur = 10; g.beginPath();
    const pts = [[-260, -40], [-170, 60], [-90, -20], [-10, 60], [80, -60], [160, 60], [260, -90]];
    const m = Math.floor(eo(P(t, 2.0, 1.2)) * (pts.length - 1));
    pts.slice(0, m + 1).forEach(([x, y], i) => (i ? g.lineTo(W / 2 + x, 1220 + y) : g.moveTo(W / 2 + x, 1220 + y)));
    g.stroke(); g.shadowBlur = 0;
    g.strokeStyle = rgba(ACC, 0.7); g.setLineDash([8, 10]); g.beginPath(); g.moveTo(W / 2 - 300, 1282); g.lineTo(W / 2 + 300, 1282); g.stroke(); g.setLineDash([]);
    g.restore();
  }
};

// ------------------------------------------------------------------ frame
window.frame = function (t, q = 0.9) {
  const sc = TL.scenes;
  let i = sc.findIndex((s) => t >= s.start && t < s.start + s.dur);
  if (i < 0) i = sc.length - 1;
  const s = sc[i], lt = t - s.start, d = s.dur;
  background(t);
  const kin = eo(P(lt, 0, 0.28)), kout = i < sc.length - 1 ? P(lt, d - 0.2, 0.2) : 0;
  g.save();
  g.globalAlpha = kin * (1 - kout);
  const z = 1.0 + 0.012 * lt / d + 0.03 * (1 - kin);   // slow push-in
  g.translate(W / 2, 900); g.scale(z, z); g.translate(-W / 2, -900);
  if (s.viz && V[s.viz]) V[s.viz](s, lt, d);
  drawTexts(s.text, lt, s.ty || 300);
  g.restore();
  chrome(t);
  captions(t);
  return cv.toDataURL("image/jpeg", q).split(",")[1];
};
