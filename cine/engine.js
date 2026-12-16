/* Stockwalo cinematic Reel engine: draws one 1080x1920 frame for time t from a timeline (see cine.py).
   Scene types: hook, day, analogy, grid, own, value, market, line, outro. Text marked *like this* is highlighted. */
const W = 1080, H = 1920;
const cv = document.getElementById("c");
const g = cv.getContext("2d");
const COL = { bg: "#04060c", green: "#1fe58f", gold: "#ffc23d", red: "#ff4d5e", blue: "#3db8ff", purple: "#a77bff",
              txt: "#f4f7fb", mut: "#8b95a8", dim: "#4a5366" };
const ACC = { hook: "gold", day: "green", analogy: "gold", grid: "blue", own: "gold", value: "green", market: "purple",
              line: "green", outro: "gold", compare: "blue", steps: "green" };
const cl = (x) => Math.max(0, Math.min(1, x));
const P = (t, a, d) => cl((t - a) / d);
const eo = (x) => 1 - Math.pow(1 - cl(x), 3);
const eb = (x) => { x = cl(x); const c = 1.6; const y = x - 1; return 1 + (c + 1) * y * y * y + c * y * y; };
const eio = (x) => { x = cl(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const lerp = (a, b, k) => a + (b - a) * k;
function rgba(hex, a) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
}
function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }

let TL = null, DUST = [];

window.setup = function (tl) {
  TL = tl;
  const r = rng(tl.seed || 7);
  DUST = Array.from({ length: 70 }, () => ({ x: r() * W, y: r() * H, s: 1 + r() * 3, v: 10 + r() * 30, a: 0.15 + r() * 0.5 }));
  return Promise.all(["900 40px Disp", "800 40px DispX", "700 40px Pop", "500 40px PopM", "600 40px Int"]
    .map((f) => document.fonts.load(f))).then(() => document.fonts.ready).then(() => true);
};

// ------------------------------------------------------------------ text
function font(size, fam = "Disp") { return `${size}px ${fam}`; }
function segs(s) { // "a *b c* d" -> [[text, hi]]
  const out = []; let hi = false;
  for (const part of String(s).split("*")) { if (part) out.push([part, hi]); hi = !hi; }
  return out;
}
function plain(s) { return String(s).replace(/\*/g, ""); }
function rich(s, x, y, o = {}) {
  const size = o.size || 60, fam = o.fam || "Disp", col = o.col || COL.txt, hic = o.hic || COL.gold;
  g.font = font(size, fam);
  g.letterSpacing = (o.ls || 0) + "px";
  const parts = segs(s);
  const wid = parts.reduce((a, [t]) => a + g.measureText(t).width, 0);
  let cx = o.align === "left" ? x : x - wid / 2;
  g.textBaseline = "alphabetic";
  g.textAlign = "left";
  for (const [t, hi] of parts) {
    g.fillStyle = hi ? hic : col;
    if (hi || o.glow) { g.shadowColor = hi ? hic : col; g.shadowBlur = o.glowSize || 28; }
    g.fillText(t, cx, y);
    g.shadowBlur = 0;
    cx += g.measureText(t).width;
  }
  g.letterSpacing = "0px";
  return wid;
}
function fitSize(s, fam, size, maxW, ls = 0) {
  g.font = font(size, fam); g.letterSpacing = ls + "px";
  while (size > 24 && g.measureText(plain(s)).width > maxW) { size -= 2; g.font = font(size, fam); }
  g.letterSpacing = "0px";
  return size;
}
function emoji(e, x, y, size, a = 1) {
  g.save(); g.globalAlpha *= a; g.font = `${size}px "Noto Color Emoji"`; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText(e, x, y); g.restore();
}

// ------------------------------------------------------------------ shapes
function glass(x, y, w, h, acc, a = 1, r = 34) {
  g.save(); g.globalAlpha *= a;
  const gr = g.createLinearGradient(x, y, x, y + h);
  gr.addColorStop(0, "rgba(255,255,255,0.075)"); gr.addColorStop(1, "rgba(255,255,255,0.02)");
  g.fillStyle = gr; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill();
  const st = g.createLinearGradient(x, y, x + w, y + h);
  st.addColorStop(0, rgba(COL[acc] || acc, 0.75)); st.addColorStop(0.5, "rgba(255,255,255,0.08)"); st.addColorStop(1, rgba(COL[acc] || acc, 0.35));
  g.strokeStyle = st; g.lineWidth = 2.5; g.stroke();
  g.restore();
}
function pill(text, x, y, col, o = {}) {
  const size = o.size || 34;
  g.font = font(size, o.fam || "Pop"); g.letterSpacing = (o.ls || 2) + "px";
  const w = g.measureText(text).width + size * 1.3, h = size * 1.75;
  const x0 = o.align === "left" ? x : x - w / 2;
  g.fillStyle = o.solid ? col : rgba(col, 0.16);
  g.strokeStyle = rgba(col, 0.9); g.lineWidth = 2;
  g.beginPath(); g.roundRect(x0, y - h / 2, w, h, h / 2); g.fill(); if (!o.solid) g.stroke();
  g.fillStyle = o.solid ? "#05070d" : col; g.textAlign = "left"; g.textBaseline = "middle";
  g.fillText(text, x0 + size * 0.65 + (o.ls || 2) / 2, y + 2);
  g.letterSpacing = "0px"; g.textBaseline = "alphabetic";
  return w;
}

// ------------------------------------------------------------------ background + chrome
function background(t, acc, acc2, mix) {
  g.fillStyle = COL.bg; g.fillRect(0, 0, W, H);
  const glow = (hex, a) => {
    const x = W * 0.5 + Math.sin(t * 0.35) * 220, y = H * 0.36 + Math.cos(t * 0.27) * 120;
    const r = g.createRadialGradient(x, y, 0, x, y, 900);
    r.addColorStop(0, rgba(hex, 0.2 * a)); r.addColorStop(0.55, rgba(hex, 0.05 * a)); r.addColorStop(1, rgba(hex, 0));
    g.fillStyle = r; g.fillRect(0, 0, W, H);
    const x2 = W * 0.15 + Math.cos(t * 0.21) * 120, y2 = H * 0.86;
    const r2 = g.createRadialGradient(x2, y2, 0, x2, y2, 700);
    r2.addColorStop(0, rgba(hex, 0.13 * a)); r2.addColorStop(1, rgba(hex, 0));
    g.fillStyle = r2; g.fillRect(0, 0, W, H);
  };
  glow(COL[acc], 1 - mix);
  if (mix > 0) glow(COL[acc2], mix);
  // perspective floor grid
  g.save(); g.globalAlpha = 0.22; g.strokeStyle = COL[mix > 0.5 ? acc2 : acc]; g.lineWidth = 1.5;
  const hz = 1280, vx = W / 2;
  for (let i = -12; i <= 12; i++) { g.beginPath(); g.moveTo(vx + i * 18, hz); g.lineTo(vx + i * 260, H); g.stroke(); }
  for (let j = 0; j < 9; j++) {
    const k = ((j + (t * 0.5) % 1) / 9); const y = hz + Math.pow(k, 2.2) * (H - hz);
    g.globalAlpha = 0.22 * k; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke();
  }
  const fade = g.createLinearGradient(0, hz - 10, 0, hz + 260);
  fade.addColorStop(0, COL.bg); fade.addColorStop(1, "rgba(4,6,12,0)");
  g.globalAlpha = 1; g.fillStyle = fade; g.fillRect(0, hz - 10, W, 270);
  g.restore();
  // dust
  for (const d of DUST) {
    const y = ((d.y - t * d.v) % H + H) % H;
    g.fillStyle = `rgba(255,255,255,${d.a * (0.6 + 0.4 * Math.sin(t * 2 + d.x))})`;
    g.beginPath(); g.arc(d.x + Math.sin(t * 0.6 + d.y) * 10, y, d.s, 0, 7); g.fill();
  }
  // vignette
  const v = g.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250);
  v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0,0.6)");
  g.fillStyle = v; g.fillRect(0, 0, W, H);
}
function chrome(t, acc) {
  const tot = TL.total;
  g.fillStyle = "rgba(255,255,255,0.12)"; g.beginPath(); g.roundRect(70, 150, W - 140, 6, 3); g.fill();
  g.fillStyle = COL[acc]; g.shadowColor = COL[acc]; g.shadowBlur = 14;
  g.beginPath(); g.roundRect(70, 150, (W - 140) * cl(t / tot), 6, 3); g.fill(); g.shadowBlur = 0;
  // brand
  const bx = 70, by = 214;
  [16, 26, 38].forEach((h, i) => { g.fillStyle = COL.green; g.beginPath(); g.roundRect(bx + i * 13, by - h, 8, h, 3); g.fill(); });
  rich("STOCKWALO", bx + 52, by, { size: 36, fam: "DispX", align: "left", ls: 3 });
  const dd = String(TL.day).padStart(2, "0"), of = String(TL.of).padStart(2, "0");
  g.font = font(30, "Pop"); g.letterSpacing = "3px"; g.textAlign = "right"; g.fillStyle = COL.mut;
  g.fillText(`DAY ${dd}/${of}`, W - 70, by - 2); g.letterSpacing = "0px"; g.textAlign = "left";
  g.font = font(26, "PopM"); g.letterSpacing = "4px"; g.textAlign = "center"; g.fillStyle = "rgba(255,255,255,0.32)";
  g.fillText(`@STOCKWALO  ·  ${TL.of} DIN  ·  ${TL.of} CONCEPTS  ·  SIRF EDUCATION`, W / 2, 1540);
  g.letterSpacing = "0px"; g.textAlign = "left";
}

// ------------------------------------------------------------------ captions (word by word, keyword in a pill)
function captions(t) {
  const grp = TL.groups.find((q) => t >= q.t0 && t < q.t1);
  if (!grp) return;
  const size = 60;
  g.font = font(size, "Pop");
  const sp = 20, padX = 16;
  const ws = grp.words.map((w) => ({ ...w, wd: g.measureText(w.w).width + (w.hi ? padX * 2 : 0) }));
  const tot = ws.reduce((a, w) => a + w.wd, 0) + sp * (ws.length - 1);
  let x = (W - tot) / 2; const y = 1405;
  const k = eb(P(t, grp.t0, 0.18));
  g.save(); g.translate(W / 2, y); g.scale(0.9 + 0.1 * k, 0.9 + 0.1 * k); g.translate(-W / 2, -y);
  for (const w of ws) {
    const on = t >= w.t0;
    if (w.hi) {
      g.fillStyle = on ? COL.gold : rgba(COL.gold, 0.35);
      g.beginPath(); g.roundRect(x, y - size * 0.86, w.wd, size * 1.16, 14); g.fill();
      g.fillStyle = "#0a0a0a"; g.fillText(w.w, x + padX, y);
    } else {
      g.fillStyle = on ? "#ffffff" : "rgba(255,255,255,0.45)";
      g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 16; g.fillText(w.w, x, y); g.shadowBlur = 0;
    }
    x += w.wd + sp;
  }
  g.restore();
}

// ------------------------------------------------------------------ scenes
const S = {};

S.hook = (s, t, d) => {
  const acc = COL.gold;
  g.font = font(40, "Pop");
  rich(s.top, W / 2, 400, { size: 40, fam: "Pop", col: COL.mut, ls: 5, glow: false });
  const lines = s.big;
  lines.forEach((ln, i) => {
    const k = P(t, 0.25 + i * 0.32, 0.4);
    if (k <= 0) return;
    const size = fitSize(ln, "Disp", 128, 920);
    g.save(); g.globalAlpha = cl(k * 2);
    const y = 560 + i * 140;
    g.translate(W / 2, y); const sc = 0.6 + 0.4 * eb(k); g.scale(sc, sc); g.translate(-W / 2, -y);
    rich(ln, W / 2, y, { size, hic: acc, glowSize: 40 });
    g.restore();
  });
  // share certificate card, floating
  const k = eo(P(t, 0.9, 0.6));
  if (k > 0) {
    const cx = W / 2, cy = 1090 + Math.sin(t * 2) * 10, w = 520, h = 300;
    g.save(); g.globalAlpha = k; g.translate(cx, cy + (1 - k) * 80); g.rotate(Math.sin(t * 1.3) * 0.04);
    g.scale(0.85 + 0.15 * Math.abs(Math.cos(t * 0.9)) , 1);
    g.shadowColor = acc; g.shadowBlur = 60;
    glass(-w / 2, -h / 2, w, h, "gold", 1, 26); g.shadowBlur = 0;
    g.strokeStyle = rgba(acc, 0.5); g.setLineDash([8, 8]); g.beginPath(); g.roundRect(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36, 16); g.stroke(); g.setLineDash([]);
    rich("SHARE", -w / 2 + 50, -h / 2 + 100, { size: 64, align: "left", col: acc, glow: true });
    rich("1 UNIT · OWNERSHIP", -w / 2 + 50, -h / 2 + 150, { size: 28, fam: "Pop", align: "left", col: COL.mut, ls: 3 });
    g.fillStyle = rgba(COL.mut, 0.35);
    for (let i = 0; i < 3; i++) { g.beginPath(); g.roundRect(-w / 2 + 50, -h / 2 + 190 + i * 26, 240 - i * 50, 10, 5); g.fill(); }
    g.beginPath(); g.arc(w / 2 - 100, h / 2 - 95, 58, 0, 7); g.fillStyle = rgba(acc, 0.18); g.fill();
    g.strokeStyle = acc; g.lineWidth = 4; g.stroke();
    emoji("👑", w / 2 - 100, h / 2 - 95, 56);
    g.restore();
  }
};

S.day = (s, t, d) => {
  const acc = COL.green, cx = W / 2, cy = 640, R = 170;
  const k = eio(P(t, 0, 0.9));
  g.save();
  g.strokeStyle = rgba(acc, 0.18); g.lineWidth = 10; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke();
  g.strokeStyle = acc; g.shadowColor = acc; g.shadowBlur = 30; g.lineCap = "round";
  g.beginPath(); g.arc(cx, cy, R, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (k * TL.day / TL.of + 0.02)); g.stroke();
  g.shadowBlur = 0;
  for (let i = 0; i < 60; i++) {
    const a = i / 60 * Math.PI * 2; const on = i / 60 < k;
    g.strokeStyle = on ? rgba(acc, 0.7) : "rgba(255,255,255,0.12)"; g.lineWidth = 3;
    g.beginPath(); g.moveTo(cx + Math.cos(a) * (R + 26), cy + Math.sin(a) * (R + 26)); g.lineTo(cx + Math.cos(a) * (R + (i % 5 ? 36 : 46)), cy + Math.sin(a) * (R + (i % 5 ? 36 : 46))); g.stroke();
  }
  g.restore();
  g.save(); g.globalAlpha = eo(P(t, 0.2, 0.4));
  rich("DAY", cx, cy - 50, { size: 40, fam: "Pop", col: COL.mut, ls: 8 });
  rich(String(TL.day).padStart(2, "0"), cx, cy + 80, { size: 170, col: acc, glow: true, glowSize: 50 });
  g.restore();
  const k2 = eo(P(t, 0.7, 0.5));
  g.save(); g.globalAlpha = k2;
  rich("AAJ KA TOPIC", cx, 990, { size: 34, fam: "Pop", col: COL.mut, ls: 10 });
  const size = fitSize(s.topic, "Disp", 104, 940);
  g.translate(0, (1 - k2) * 40);
  rich(s.topic, cx, 1110, { size, glow: true, glowSize: 18 });
  g.fillStyle = acc; g.beginPath(); g.roundRect(cx - 90 * k2, 1150, 180 * k2, 8, 4); g.fill();
  g.restore();
};

S.analogy = (s, t, d) => {
  const acc = COL.gold, x = 110, y = 380, w = W - 220, h = 760;
  const k = eo(P(t, 0, 0.5));
  g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * 60);
  glass(x, y, w, h, "gold");
  g.restore();
  const ke = eb(P(t, 0.25, 0.5));
  g.save(); g.globalAlpha = cl(ke);
  const ey = y + 210 + Math.sin(t * 2.2) * 6;
  const gl = g.createRadialGradient(W / 2, ey, 0, W / 2, ey, 170); gl.addColorStop(0, rgba(acc, 0.35)); gl.addColorStop(1, rgba(acc, 0));
  g.fillStyle = gl; g.fillRect(W / 2 - 200, ey - 200, 400, 400);
  emoji(s.emoji, W / 2, ey, 150 * (0.5 + 0.5 * ke));
  for (let i = 0; i < 3; i++) { // steam
    const ph = (t * 0.8 + i / 3) % 1;
    g.strokeStyle = `rgba(255,255,255,${0.35 * (1 - ph)})`; g.lineWidth = 5; g.lineCap = "round"; g.beginPath();
    const sx = W / 2 - 40 + i * 40; g.moveTo(sx, ey - 90 - ph * 70);
    g.bezierCurveTo(sx - 18, ey - 110 - ph * 70, sx + 18, ey - 130 - ph * 70, sx, ey - 150 - ph * 70); g.stroke();
  }
  g.restore();
  g.save(); g.globalAlpha = eo(P(t, 0.45, 0.4));
  rich(s.name, W / 2, y + 400, { size: 70, col: acc, glow: true, ls: 4 });
  g.restore();
  const n = s.lines.length, span = Math.max(1.2, d - 1.4);
  s.lines.forEach((ln, i) => {
    const kk = eo(P(t, 0.8 + i * span / n * 0.8, 0.4));
    if (kk <= 0) return;
    const ly = y + 520 + i * 92;
    g.save(); g.globalAlpha = kk; g.translate((1 - kk) * -40, 0);
    const bad = /\*/.test(ln);
    g.beginPath(); g.arc(x + 80, ly - 18, 20, 0, 7); g.fillStyle = rgba(bad ? COL.red : COL.green, 0.2); g.fill();
    g.strokeStyle = bad ? COL.red : COL.green; g.lineWidth = 4; g.stroke();
    rich(bad ? "!" : "✓", x + 80, ly - 5, { size: 30, fam: "Pop", col: bad ? COL.red : COL.green });
    rich(ln, x + 122, ly, { size: 46, fam: "Pop", align: "left", hic: COL.red });
    g.restore();
  });
  if (s.tag) { g.save(); g.globalAlpha = k; pill(s.tag.toUpperCase(), x + w - 60, y + 56, COL.mut, { size: 24, ls: 3 }); g.restore(); }
};

function gridPos(i, cols, size, gap, x0, y0) { return [x0 + (i % cols) * (size + gap), y0 + Math.floor(i / cols) * (size + gap)]; }

S.grid = (s, t, d) => {
  const acc = COL.blue, n = s.n || 100, cols = 10, size = 54, gap = 12;
  const gw = cols * size + (cols - 1) * gap, x0 = (W - gw) / 2, y0 = 450;
  g.save(); g.globalAlpha = eo(P(t, 0, 0.4));
  rich(s.title, W / 2, 400, { size: fitSize(s.title, "Disp", 76, 940, 3), col: COL.txt, ls: 3, glow: true, glowSize: 14 });
  g.restore();
  const pick = 44, kp = P(t, Math.min(2.2, d * 0.5), 0.5);
  for (let i = 0; i < n; i++) {
    const [px, py] = gridPos(i, cols, size, gap, x0, y0);
    const wave = ((i % cols) + Math.floor(i / cols)) / 18;
    const k = eb(P(t, 0.3 + wave * 1.1, 0.35));
    if (k <= 0) continue;
    const isP = i === pick && kp > 0;
    g.save(); g.translate(px + size / 2, py + size / 2); const sc = k * (isP ? 1 + 0.25 * eb(kp) + 0.05 * Math.sin(t * 6) : 1); g.scale(sc, sc);
    g.fillStyle = isP ? COL.gold : rgba(acc, 0.22 + 0.1 * Math.sin(t * 2 + i));
    if (isP) { g.shadowColor = COL.gold; g.shadowBlur = 40; }
    g.strokeStyle = isP ? COL.gold : rgba(acc, 0.7); g.lineWidth = 2;
    g.beginPath(); g.roundRect(-size / 2, -size / 2, size, size, 12); g.fill(); g.stroke();
    g.restore();
  }
  if (kp > 0) {
    const [px, py] = gridPos(pick, cols, size, gap, x0, y0);
    g.save(); g.globalAlpha = eo(kp);
    g.strokeStyle = COL.gold; g.lineWidth = 4; g.setLineDash([10, 10]);
    const ly = y0 + 10 * (size + gap) + 30;
    g.beginPath(); g.moveTo(px + size / 2, py + size + 10); g.lineTo(px + size / 2, ly - 10); g.stroke(); g.setLineDash([]);
    glass(W / 2 - 330, ly, 660, 120, "gold");
    rich(s.label, W / 2, ly + 80, { size: 54, fam: "Disp" });
    g.restore();
  }
};

S.own = (s, t, d) => {
  const acc = COL.gold, cols = 10, size = 30, gap = 8;
  const gw = cols * size + (cols - 1) * gap, x0 = 150, y0 = 480;
  g.save(); g.globalAlpha = eo(P(t, 0, 0.4));
  rich(s.title, W / 2, 400, { size: fitSize(s.title, "Disp", 76, 940, 3), ls: 3, glow: true, glowSize: 14 });
  g.restore();
  const kp = eo(P(t, 0.5, 0.7));
  for (let i = 0; i < 100; i++) {
    const [px, py] = gridPos(i, cols, size, gap, x0, y0);
    const me = i === 0;
    g.save(); g.globalAlpha = eo(P(t, 0.1 + i * 0.004, 0.3));
    let ox = 0, oy = 0, sc = 1;
    if (me) { ox = kp * (760 - px); oy = kp * (660 - py); sc = 1 + kp * 6.2; }
    g.translate(px + size / 2 + ox, py + size / 2 + oy); g.scale(sc, sc);
    g.fillStyle = me ? acc : "rgba(255,255,255,0.12)";
    if (me) { g.shadowColor = acc; g.shadowBlur = 14; }
    g.beginPath(); g.roundRect(-size / 2, -size / 2, size, size, 6); g.fill();
    g.restore();
  }
  if (kp > 0.6) {
    const k = eb(P(t, 1.0, 0.5));
    emoji("👑", 760, 490 + Math.sin(t * 3) * 6, 90 * k);
    g.save(); g.globalAlpha = cl(k);
    rich("TUM", 760, 680, { size: 54, col: "#1a1000", fam: "Disp" });
    g.restore();
  }
  g.save(); g.globalAlpha = eo(P(t, 1.2, 0.4));
  rich("100 HISSE", x0 + gw / 2, y0 + gw + 60, { size: 34, fam: "Pop", col: COL.mut, ls: 4 });
  const pk = P(t, 1.3, 0.8);
  rich(s.pct, W / 2, 1140, { size: 200, col: acc, glow: true, glowSize: 60 });
  rich(s.label, W / 2, 1250, { size: fitSize(s.label, "Pop", 50, 960), fam: "Pop", hic: acc });
  g.restore();
};

S.value = (s, t, d) => {
  const x = 100, y = 380, w = W - 200, h = 800;
  const k = eo(P(t, 0, 0.5));
  g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * 60);
  glass(x, y, w, h, "green");
  rich(s.title, x + 50, y + 90, { size: 44, align: "left", ls: 3 });
  rich("RAJU CHAI · 1 HISSA", x + 50, y + 140, { size: 26, fam: "Pop", align: "left", col: COL.mut, ls: 3 });
  pill("EXAMPLE", x + w - 140, y + 80, COL.mut, { size: 22, ls: 3 });
  // chart area
  const cx0 = x + 50, cy0 = y + 200, cw = w - 100, ch = 470;
  g.strokeStyle = "rgba(255,255,255,0.07)"; g.lineWidth = 2;
  for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(cx0, cy0 + i * ch / 4); g.lineTo(cx0 + cw, cy0 + i * ch / 4); g.stroke(); }
  g.restore();
  // path: rises (munafa) then dips (ghaata) then recovers a bit
  const pts = [];
  const r = rng(11);
  for (let i = 0; i <= 60; i++) {
    const u = i / 60;
    let v = u < 0.55 ? 0.15 + u / 0.55 * 0.7 : 0.85 - (u - 0.55) / 0.3 * 0.45;
    if (u > 0.85) v = 0.4 + (u - 0.85) / 0.15 * 0.08;
    v += (r() - 0.5) * 0.06;
    pts.push([cx0 + u * cw, cy0 + ch - v * ch]);
  }
  const prog = eio(P(t, 0.5, Math.max(1.5, d - 1.4)));
  const m = Math.max(1, Math.floor(prog * (pts.length - 1)));
  const peak = 33;
  g.save(); g.globalAlpha = k; g.lineWidth = 7; g.lineJoin = "round"; g.lineCap = "round";
  for (let i = 1; i <= m; i++) {
    const c = i <= peak ? COL.green : COL.red;
    g.strokeStyle = c; g.shadowColor = c; g.shadowBlur = 18;
    g.beginPath(); g.moveTo(...pts[i - 1]); g.lineTo(...pts[i]); g.stroke();
  }
  g.shadowBlur = 0;
  const [hx, hy] = pts[m]; const hc = m <= peak ? COL.green : COL.red;
  g.fillStyle = hc; g.beginPath(); g.arc(hx, hy, 12 + 3 * Math.sin(t * 8), 0, 7); g.fill();
  g.strokeStyle = rgba(hc, 0.4); g.lineWidth = 3; g.beginPath(); g.arc(hx, hy, 26 + 6 * Math.sin(t * 8), 0, 7); g.stroke();
  g.restore();
  // tags
  const tagUp = P(t, 0.5 + 0.45 * Math.max(1.5, d - 1.4), 0.4), tagDn = P(t, 0.5 + 0.85 * Math.max(1.5, d - 1.4), 0.4);
  if (tagUp > 0) { g.save(); g.globalAlpha = eo(tagUp); pill("▲ " + s.up.toUpperCase(), pts[peak][0] - 40, pts[peak][1] - 60, COL.green, { size: 30 }); g.restore(); }
  if (tagDn > 0) { g.save(); g.globalAlpha = eo(tagDn); pill("▼ " + s.down.toUpperCase(), pts[52][0] - 60, pts[52][1] + 70, COL.red, { size: 30 }); g.restore(); }
  g.save(); g.globalAlpha = k;
  const by = y + h - 70;
  pill("DUKAAN ACHHI = VALUE ▲", x + w / 2 - 205, by, COL.green, { size: 23, ls: 1 });
  pill("DUKAAN KAMZOR = VALUE ▼", x + w / 2 + 205, by, COL.red, { size: 23, ls: 1 });
  g.restore();
};

S.market = (s, t, d) => {
  const acc = COL.purple, cx = W / 2, cy = 820;
  g.save(); g.globalAlpha = eo(P(t, 0, 0.4));
  rich(s.title, cx, 430, { size: fitSize(s.title, "Disp", 110, 880, 2), col: acc, glow: true, glowSize: 40, ls: 2 });
  rich(s.sub, cx, 510, { size: fitSize(s.sub, "Pop", 44, 960), fam: "Pop", col: COL.mut });
  g.restore();
  const k = eb(P(t, 0.4, 0.5));
  // flows
  const r = rng(5);
  for (let i = 0; i < 26; i++) {
    const left = i % 2 === 0, ph = (t * 0.45 + r()) % 1, yy = cy - 160 + r() * 320;
    const sx = left ? 60 : W - 60, x = lerp(sx, cx, eo(ph)), y = lerp(yy, cy, eo(ph));
    g.fillStyle = rgba(left ? COL.green : COL.red, 0.85 * (1 - ph) * cl(k));
    g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill();
  }
  g.save(); g.globalAlpha = cl(k);
  g.font = font(30, "Pop"); g.letterSpacing = "4px"; g.textAlign = "left"; g.fillStyle = COL.green; g.fillText("KHAREEDO", 70, cy - 200);
  g.textAlign = "right"; g.fillStyle = COL.red; g.fillText("BECHO", W - 70, cy - 200); g.letterSpacing = "0px"; g.textAlign = "left";
  const gl = g.createRadialGradient(cx, cy, 0, cx, cy, 220); gl.addColorStop(0, rgba(acc, 0.45)); gl.addColorStop(1, rgba(acc, 0));
  g.fillStyle = gl; g.fillRect(cx - 230, cy - 230, 460, 460);
  g.beginPath(); g.arc(cx, cy, 120 * k, 0, 7); g.fillStyle = "rgba(10,8,20,0.9)"; g.fill(); g.strokeStyle = acc; g.lineWidth = 5; g.stroke();
  emoji("🏛️", cx, cy + 4, 120 * k);
  g.restore();
  (s.chips || []).forEach((c, i) => {
    const kk = eb(P(t, Math.min(d * 0.55, 3.2) + i * 0.25, 0.45));
    if (kk <= 0) return;
    const x = cx + (i ? 190 : -190), y = 1130;
    g.save(); g.translate(x, y); g.scale(kk, kk);
    g.shadowColor = acc; g.shadowBlur = 30; glass(-160, -70, 320, 140, "purple"); g.shadowBlur = 0;
    rich(c, 0, 26, { size: 76, col: COL.txt, glow: true, glowSize: 16 });
    g.restore();
  });
};

S.line = (s, t, d) => {
  const acc = COL.green;
  g.save(); g.globalAlpha = eo(P(t, 0, 0.4));
  emoji("📌", W / 2, 400, 80);
  rich("EK LINE YAAD RAKHO", W / 2, 520, { size: 40, fam: "Pop", col: COL.mut, ls: 8 });
  g.restore();
  const k = eo(P(t, 0.3, 0.5));
  g.save(); g.globalAlpha = k; g.translate(0, (1 - k) * 50);
  glass(90, 590, W - 180, 520, "green");
  g.fillStyle = acc; g.shadowColor = acc; g.shadowBlur = 20; g.beginPath(); g.roundRect(90, 630, 10, 440, 5); g.fill(); g.shadowBlur = 0;
  rich("“", 170, 740, { size: 160, col: rgba(acc, 0.5), align: "left" });
  rich(s.a, W / 2, 770, { size: fitSize(s.a, "Disp", 76, 820), col: COL.txt });
  rich(s.b, W / 2, 870, { size: fitSize(s.b, "Disp", 90, 820), hic: acc, glowSize: 36 });
  g.restore();
  const k2 = eo(P(t, Math.min(1.6, d * 0.55), 0.4));
  if (k2 > 0) {
    g.save(); g.globalAlpha = k2;
    g.font = font(56, "Pop"); const wd0 = g.measureText(plain(s.c)).width;
    emoji("🎟️", W / 2 + 40 - wd0 / 2 - 60, 992, 64);
    const wd = rich(s.c, W / 2 + 40, 1012, { size: 56, fam: "Pop", col: COL.mut });
    const sk = eo(P(t, Math.min(1.6, d * 0.55) + 0.35, 0.35));
    g.strokeStyle = COL.red; g.lineWidth = 7; g.lineCap = "round"; g.shadowColor = COL.red; g.shadowBlur = 14;
    g.beginPath(); g.moveTo(W / 2 + 40 - wd / 2 - 10, 992); g.lineTo(W / 2 + 40 - wd / 2 - 10 + (wd + 20) * sk, 992); g.stroke();
    g.restore();
  }
};

S.outro = (s, t, d) => {
  const acc = COL.gold;
  g.save(); g.globalAlpha = eo(P(t, 0, 0.35));
  rich(s.ask, W / 2, 440, { size: 100, glow: true, glowSize: 20 });
  g.restore();
  // comment box typing
  const k = eo(P(t, 0.4, 0.4));
  g.save(); g.globalAlpha = k;
  const bx = 120, by = 520, bw = W - 240, bh = 120;
  g.fillStyle = "rgba(255,255,255,0.08)"; g.strokeStyle = "rgba(255,255,255,0.25)"; g.lineWidth = 2;
  g.beginPath(); g.roundRect(bx, by, bw, bh, 60); g.fill(); g.stroke();
  g.beginPath(); g.arc(bx + 60, by + 60, 34, 0, 7); g.fillStyle = COL.green; g.fill();
  rich("S", bx + 60, by + 76, { size: 40, col: "#04110a" });
  const full = s.comment, nch = Math.floor(cl((t - 0.7) / 1.0) * [...full].length);
  const typed = [...full].slice(0, nch).join("");
  g.font = font(46, "Pop"); g.fillStyle = typed ? COL.txt : COL.mut; g.textAlign = "left";
  g.fillText(typed || "Add a comment…", bx + 120, by + 76);
  if (Math.floor(t * 2.5) % 2 === 0 && nch < [...full].length) { const tw = g.measureText(typed).width; g.fillRect(bx + 124 + tw, by + 36, 4, 52); }
  const tap = P(t, 1.9, 0.3);
  g.fillStyle = tap > 0 ? COL.blue : rgba(COL.blue, 0.5);
  g.beginPath(); g.roundRect(bx + bw - 170, by + 24, 140, 72, 36); g.fill();
  rich("Post", bx + bw - 100, by + 72, { size: 36, fam: "Pop" });
  g.restore();
  // next day
  const k3 = eb(P(t, Math.min(2.4, d * 0.4), 0.5));
  if (k3 > 0) {
    g.save(); g.globalAlpha = cl(k3);
    rich("KAL MILTE HAIN", W / 2, 790, { size: 40, fam: "Pop", col: COL.mut, ls: 8 });
    g.translate(W / 2, 930); g.scale(k3, k3); g.translate(-W / 2, -930);
    rich(`DAY ${String(TL.day + 1).padStart(2, "0")}`, W / 2, 960, { size: 150, col: acc, glow: true, glowSize: 50 });
    g.restore();
    g.save(); g.globalAlpha = eo(P(t, Math.min(2.4, d * 0.4) + 0.3, 0.4));
    rich(TL.next || "", W / 2, 1050, { size: 56, fam: "Pop" });
    g.restore();
  }
  // follow button
  const k4 = eb(P(t, Math.min(3.4, d * 0.6), 0.45));
  if (k4 > 0) {
    const pressed = P(t, Math.min(3.4, d * 0.6) + 0.9, 0.15) > 0;
    g.save(); g.translate(W / 2, 1190); g.scale(k4 * (pressed ? 0.96 : 1), k4 * (pressed ? 0.96 : 1));
    g.fillStyle = pressed ? "rgba(255,255,255,0.15)" : "#4b5cf0";
    g.beginPath(); g.roundRect(-250, -55, 500, 110, 26); g.fill();
    rich(pressed ? "Following ✓" : "Follow @stockwalo", 0, 16, { size: 44, fam: "Pop" });
    g.restore();
  }
};

// ------------------------------------------------------------------ frame
window.frame = function (t, q = 0.9) {
  const sc = TL.scenes;
  let i = sc.findIndex((s) => t >= s.start && t < s.start + s.dur);
  if (i < 0) i = sc.length - 1;
  const s = sc[i], lt = t - s.start, d = s.dur;
  const acc = ACC[s.type] || "green";
  const prev = i > 0 ? (ACC[sc[i - 1].type] || "green") : acc;
  const mix = 1 - eo(P(lt, 0, 0.6));
  background(t, acc, prev, i > 0 ? mix : 0);
  // scene in/out
  const kin = eo(P(lt, 0, 0.32)), kout = i < sc.length - 1 ? P(lt, d - 0.22, 0.22) : 0;
  g.save();
  g.globalAlpha = kin * (1 - kout);
  const z = 1 + 0.05 * (1 - kin) - 0.03 * kout;
  g.translate(W / 2, H * 0.42); g.scale(z, z); g.translate(-W / 2, -H * 0.42);
  (S[s.type] || (() => {}))(s, lt, d);
  g.restore();
  // flash on cut
  if (lt < 0.12 && i > 0) { g.fillStyle = `rgba(255,255,255,${0.08 * (1 - lt / 0.12)})`; g.fillRect(0, 0, W, H); }
  chrome(t, acc);
  captions(t);
  return cv.toDataURL("image/jpeg", q).split(",")[1];
};
