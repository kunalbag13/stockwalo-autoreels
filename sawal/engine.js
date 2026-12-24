// Chart Sawal engine: builds the made-up candles for a question and draws every post on a canvas.
// Pure canvas code (no DOM), so the page, the MP4 export and render.py all give the same picture.
(() => {
const G = typeof window !== 'undefined' ? window : globalThis;
const rng = s => { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => 1 - Math.pow(1 - clamp(k), 3);
const avg = a => a.reduce((x, y) => x + y, 0) / a.length;

// ---------------------------------------------------------------- data
function candles(d, r) {
  const n = d.pts.at(-1)[0] + 1, out = [], fix = d.fix || {}, noise = d.noise ?? 1;
  let prev = d.pts[0][1] - (d.pts[1][1] - d.pts[0][1]) / d.pts[1][0];
  for (let i = 0; i < n; i++) {
    const k = d.pts.findIndex(p => p[0] >= i), b = d.pts[k], a = d.pts[Math.max(0, k - 1)], f = fix[i] || {};
    let c = b[0] === a[0] ? b[1] : lerp(a[1], b[1], (i - a[0]) / (b[0] - a[0]));
    if (i !== b[0]) c += (r() - .5) * 1.7 * noise;
    c = f.c ?? c;
    if (d.touchMA === i) c = (out.slice(-19).reduce((s, x) => s + x.c, 0) / 20 + 1.3) / .95;
    if (d.hi && i >= d.hi[1] && i <= d.hi[2]) c = Math.min(c, d.hi[0] - .25);
    if (d.lo && i >= d.lo[1] && i <= d.lo[2]) c = Math.max(c, d.lo[0] + .25);
    const o = f.o ?? prev + (r() - .5) * .16;
    let h = f.h ?? Math.max(o, c) + .12 + r() * .75, l = f.l ?? Math.min(o, c) - .12 - r() * .75;
    if (d.touchMA === i) l = (out.slice(-19).reduce((s, x) => s + x.c, 0) + c) / 20 - .5;
    if (d.hi && i >= d.hi[1] && i <= d.hi[2] && f.h == null) h = Math.min(h, d.hi[0]);
    if (d.lo && i >= d.lo[1] && i <= d.lo[2] && f.l == null) l = Math.max(l, d.lo[0]);
    h = Math.max(h, o, c); l = Math.min(l, o, c);
    const v = f.v ?? (d.vol ? d.vol(i) * (.88 + r() * .24) : .72 + r() * .56);
    out.push({ o, h, l, c, v }); prev = c;
  }
  return out;
}
const sma = (c, n) => c.map((_, i) => i < n - 1 ? null : avg(c.slice(i - n + 1, i + 1).map(x => x.c)));
const ema = (c, n) => { const k = 2 / (n + 1); let e = c[0].c; return c.map(x => e = x.c * k + e * (1 - k)); };
function rsi(c, n = 14) {
  let g = 0, l = 0; return c.map((x, i) => { if (!i) return null; const d = x.c - c[i - 1].c, u = Math.max(d, 0), w = Math.max(-d, 0);
    if (i <= n) { g += u / n; l += w / n; return i < n ? null : 100 - 100 / (1 + g / (l || 1e-9)); }
    g = (g * (n - 1) + u) / n; l = (l * (n - 1) + w) / n; return 100 - 100 / (1 + g / (l || 1e-9)); });
}
// Builds a question; tries seeds until the drawn data really says what the answer text says.
function build(id, out, seed) {
  const con = G.CONCEPTS.find(c => c.id === id), sc = con[out];
  for (let t = 0; t < 400; t++) {
    const r = rng(seed * 1009 + t * 7919 + con.day * 31 + (out === 'y' ? 1 : 2)), d = sc.make(r), all = candles(d, r), off = d.off || 0;
    const s = { id, out, seed, con, sc, d, all, off, cut: d.cut - off, c: all.slice(off), ans: out === 'y' ? 0 : 1, x: '' };
    s.ma = (d.ma || []).map(n => ({ n, v: (d.ema ? ema(all, n) : sma(all, n)).slice(off) }));
    if (d.rsi) s.rsi = rsi(all).slice(off);
    s.key = d.key.map(i => i - off); s.after = s.c.length - s.cut;
    const S = all, K = d.key[1], pre = S.slice(0, d.cut), last = S.at(-1).c, end = S[d.cut - 1].c;
    let ok = true, up = null;
    if (d.volx) { const x = S[d.volx].v / avg(S.slice(Math.max(0, d.volx - 20), d.volx).map(q => q.v)); s.x = x.toFixed(1).replace('.0', ''); ok = ok && (S[d.volx].v > 1 ? x >= 1.8 : x <= .75); }
    if (d.retr) { const [a, b] = d.retr, lo = Math.min(...S.slice(a - 2, a + 1).map(q => q.l)), hi = Math.max(...S.slice(b - 1, b + 2).map(q => q.h)), dip = Math.min(...S.slice(b + 1, d.cut).map(q => q.l));
      const x = Math.round((hi - dip) / (hi - lo) * 100); s.x = String(x); ok = ok && (out === 'y' ? x <= 38 : x >= 55 && x < 80); }
    if (d.tl) { const v = d.tl[1].map(i => S[i][d.tl[0]]); ok = ok && (d.tl[0] === 'l' ? v[0] < v[1] - .8 && v[1] < v[2] - .8 : v[0] > v[1] + .8 && v[1] > v[2] + .8); }
    if (d.levelAt) { const [k, i, name] = d.levelAt; s.level = [Math.min(...S.slice(i - 1, i + 2).map(q => q[k])), name]; ok = ok && S[K].c < s.level[0] - .5; } else if (d.level) s.level = d.level;
    if (d.peaks) { const R = rsi(all), [a, b] = d.peaks, pk = i => Math.max(...R.slice(i - 1, i + 2)), ph = i => Math.max(...S.slice(i - 1, i + 2).map(q => q.h));
      s.pk = d.peaks.map(i => i - off); ok = ok && ph(b) > ph(a) + 1 && ph(b) >= Math.max(...pre.map(q => q.h)) - .01 && (d.want === 'div' ? pk(b) < pk(a) - 6 : pk(b) > pk(a) + 3); }
    if (d.crossCut || d.want === 'many') { const [f, w] = s.ma.map(m => m.v), X = []; for (let i = 1; i < s.cut; i++) if ((f[i] > w[i]) !== (f[i - 1] > w[i - 1])) X.push([i, f[i] > w[i]]);
      const L = X.at(-1); s.cross = L && L[0]; s.x = String(X.length); ok = ok && L && L[1] && s.cut - L[0] <= 3 && (d.want === 'many' ? X.length >= 3 && X.length <= 6 : X.length === 1);
      if (ok) s.key = d.want === 'many' ? [X[0][0], L[0]] : [L[0], L[0]]; }
    if (id === 'ma') { const m = s.ma[0].v, a = m[s.cut - 11], b = m[s.cut - 1]; ok = ok && (out === 'y' ? b - a > 2.5 && S[K].l < b && S[K].c > b : Math.abs(b - a) < .9); }
    if (id === 'hammer' && out === 'n') ok = ok && pre.slice(0, 18).every(q => q.l > S[20].l + 1.5);
    if (id === 'volume') { const v = pre.map(q => q.v), a = avg(v.slice(0, 8)), b = avg(v.slice(-8)); ok = ok && (out === 'y' ? b > a * 1.6 : b < a * .6); }
    // the part after the question must agree with the answer
    up = { support: [1, 0], resistance: [0, 1], trend: [1, 0], volume: [1, 0], breakout: [1, 0], doji: [0, 1], hammer: [1, 0], engulf: [0, 2], inside: [1, 0], double: [0, 1], hs: [0, 1], flag: [1, 0], ma: [1, 0], cross: [1, 0], rsi: [0, 1], gap: [0, 1] }[id][s.ans];
    ok = ok && (up === 2 ? Math.abs(last - end) < 4 : up ? last > end + 3 : last < end - 3);
    s.ok = !!ok; if (ok || t === 399) { s.tries = t + 1; const f = q => q.replaceAll('{x}', s.x); s.clue = f(sc.clue); s.why = f(sc.why); s.rule = f(sc.rule); return s; }
  }
}

// ---------------------------------------------------------------- look
const T = {
  teal: { name: 'Teal', bg: '#0c4550', panel: '#083740', ink: '#ffffff', mut: '#a9cdd1', acc: '#ffc94d', onAcc: '#1d1500', up: '#5cf0a4', dn: '#ff7a6b', grid: 'rgba(255,255,255,.09)', chip: '#135a66', fut: 'rgba(255,255,255,.06)', ok: '#5cf0a4', onOk: '#04271a', bad: '#ff7a6b' },
  dark: { name: 'Dark', bg: '#121413', panel: '#1c1f1e', ink: '#f6f4ec', mut: '#aaa89f', acc: '#f6c445', onAcc: '#1a1300', up: '#2bd48f', dn: '#ff5d5d', grid: 'rgba(243,241,232,.08)', chip: '#2a2e2c', fut: 'rgba(243,241,232,.06)', ok: '#2bd48f', onOk: '#04211a', bad: '#ff5d5d' },
  white: { name: 'White', bg: '#ffffff', panel: '#edf4f4', ink: '#0a2f37', mut: '#50727a', acc: '#0f6672', onAcc: '#ffffff', up: '#0f9d58', dn: '#e0383e', grid: 'rgba(10,47,55,.09)', chip: '#ddeaeb', fut: 'rgba(15,102,114,.09)', ok: '#0f9d58', onOk: '#ffffff', bad: '#e0383e' }
};
const HF = '"Barlow Condensed","Arial Narrow",sans-serif', BF = 'Barlow,Arial,sans-serif';
const font = (ctx, w, s, f = HF) => { ctx.font = `${w} ${s}px ${f}`; };
function wrap(ctx, t, w) { const L = []; let l = ''; for (const x of t.split(/\s+/)) { const q = l ? l + ' ' + x : x; if (l && ctx.measureText(q).width > w) { L.push(l); l = x; } else l = q; } if (l) L.push(l); return L; }
// Largest size that fits width w in at most n lines, balanced so that no line holds one lonely word.
function fit(ctx, t, w, n, max, min, wt = 800, f = HF) {
  let s = max, L; for (; s >= min; s -= 2) { font(ctx, wt, s, f); L = wrap(ctx, t, w); if (L.length <= n && L.every(q => ctx.measureText(q).width <= w)) break; }
  if (L.length > 1) for (let q = w; q > w * .5; q -= 16) { const M = wrap(ctx, t, q); if (M.length > L.length || M.some(z => ctx.measureText(z).width > w)) break; L = M; }
  return { s: Math.max(s, min), L };
}
function text(ctx, t, x, y, o) { // returns the height used
  const { s, L } = fit(ctx, t, o.w, o.n || 1, o.max, o.min || 30, o.wt, o.f), lh = s * (o.lh || 1.02);
  font(ctx, o.wt || 800, s, o.f); ctx.fillStyle = o.col; ctx.textAlign = o.al || 'left'; ctx.textBaseline = 'alphabetic';
  L.forEach((q, i) => ctx.fillText(q, x, y + s * .8 + i * lh)); return s * .8 + (L.length - 1) * lh + s * .22;
}
const rr = (ctx, x, y, w, h, r) => { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); };
function brand(ctx, x, y, h, t, al = 'left') {
  ctx.save(); font(ctx, 800, h); const w = ctx.measureText('STOCKWALO').width, m = h * 1.35; if (al === 'center') x -= (w + m + h * .3) / 2; if (al === 'right') x -= w + m + h * .3;
  ctx.strokeStyle = t.acc; ctx.fillStyle = t.acc; ctx.lineWidth = h * .17; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const P = [[0, .78], [.42, .12], [.78, .62], [1.18, .1]].map(([a, b]) => [x + a * h, y + b * h]);
  ctx.beginPath(); P.forEach((p, i) => i ? ctx.lineTo(...p) : ctx.moveTo(...p)); ctx.stroke();
  const e = P[3]; ctx.beginPath(); ctx.moveTo(e[0] + h * .14, e[1] - h * .16); ctx.lineTo(e[0] - h * .34, e[1] - h * .04); ctx.lineTo(e[0] + h * .04, e[1] + h * .34); ctx.closePath(); ctx.fill();
  ctx.fillStyle = t.ink; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillText('STOCKWALO', x + m + h * .3, y + h * .76); ctx.restore();
}

// ---------------------------------------------------------------- chart
// o: upto = candles shown (may be fractional), rev = 0..1 how far the view has opened to the future, clue = 0..1, q = 0..1 question mark, bare = no volume
function chart(ctx, s, B, t, o) {
  const { x, y, w, h } = B, sm = w < 500, pad = sm ? 14 : 26, sub = o.bare ? 0 : h * (s.rsi ? .26 : .17), ph = h - sub - (sub ? pad * .9 : 0);
  ctx.save(); rr(ctx, x, y, w, h, sm ? 18 : 30); ctx.fillStyle = t.panel; ctx.fill(); ctx.clip();
  const rev = o.rev || 0, reserve = o.res ?? 8, slots = lerp(s.cut + reserve, s.c.length + 1.2, rev), sw = (w - pad * 2) / slots, X = i => x + pad + (i + .5) * sw;
  const rg = (a, b) => { const q = s.c.slice(a, b), m = s.ma.flatMap(z => z.v.slice(a, b)).filter(z => z != null); return [Math.min(...q.map(z => z.l), ...m), Math.max(...q.map(z => z.h), ...m)]; };
  const A = rg(0, s.cut), F = rg(0, s.c.length), sp = A[1] - A[0], hd = s.d.marks ? .24 : o.label ? .2 : .13, tagLow = !sm && s.level && s.c.slice(0, 9).filter(z => z.l > s.level[0]).length > 4, ld = tagLow ? .24 : .12; // the closed view never hints at where price goes next
  const lo = lerp(A[0] - sp * ld, F[0] - sp * (tagLow ? .2 : .1), rev), hi = lerp(A[1] + sp * hd, F[1] + sp * hd, rev), Y = p => y + pad * .5 + (hi - p) / (hi - lo) * (ph - pad * .5);
  ctx.strokeStyle = t.grid; ctx.lineWidth = 2; for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(x, y + ph * i / 5); ctx.lineTo(x + w, y + ph * i / 5); ctx.stroke(); }
  const tags = [], n = Math.min(o.upto ?? s.cut, s.c.length), fx = X(s.cut) - sw * .5;
  if (o.q !== 0) { ctx.globalAlpha = (o.q ?? 1) * (1 - rev); ctx.fillStyle = t.fut; ctx.fillRect(fx, y, x + w - fx, h); ctx.fillStyle = t.acc; font(ctx, 800, Math.min(ph * .42, (x + w - fx) * 1.15)); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('?', (fx + x + w) / 2, y + ph * .5); ctx.globalAlpha = 1; if (!rev) tags.push([(fx + x + w) / 2 - 70, y + ph * .5 - 110, 140, 220]); }
  const L = sm ? 4 : 5, fs = sm ? 24 : 34;
  if (s.level && o.level !== 0) { const p = Y(s.level[0]); ctx.globalAlpha = o.level ?? 1; ctx.strokeStyle = t.acc; ctx.lineWidth = L; ctx.setLineDash([sm ? 12 : 20, sm ? 9 : 13]); ctx.beginPath(); ctx.moveTo(x + pad * .4, p); ctx.lineTo(x + w - pad * .4, p); ctx.stroke(); ctx.setLineDash([]);
    if (!sm) { font(ctx, 600, fs); const lw = ctx.measureText(s.level[1]).width + 24, neck = s.level[1] === 'Neckline', ty = tagLow || neck ? p + 10 : p - fs - 18, tx = neck ? X(9) : x + pad; ctx.fillStyle = t.acc; rr(ctx, tx, ty, lw, fs + 10, 8); ctx.fill(); ctx.fillStyle = t.onAcc; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s.level[1], tx + 12, ty + fs * .5 + 6); tags.push([tx, ty, lw, fs + 10]); } ctx.globalAlpha = 1; }
  if (s.d.gap && n > s.d.gap) { const i = s.d.gap, a = Math.max(...s.c.slice(i - 3, i).map(z => z.h)), b = s.c[i].l; ctx.fillStyle = t.acc; ctx.globalAlpha = .24; ctx.fillRect(X(i - 3), Y(b), x + w - X(i - 3), Y(a) - Y(b)); ctx.globalAlpha = 1; if (!sm) { font(ctx, 600, fs); ctx.fillStyle = t.acc; ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText('Gap', X(i - 3) - 10, (Y(a) + Y(b)) / 2); tags.push([X(i - 3) - 80, Y(b), 80 + sw * 6, Y(a) - Y(b)]); } }
  s.ma.forEach((m, k) => { ctx.strokeStyle = k || s.ma.length < 2 ? t.acc : t.ink; ctx.lineWidth = L; ctx.lineJoin = 'round'; ctx.beginPath(); let st = 0; for (let i = 0; i < Math.floor(n); i++) if (m.v[i] != null) { ctx[st++ ? 'lineTo' : 'moveTo'](X(i), Y(m.v[i])); } ctx.stroke(); });
  for (let i = 0; i < Math.ceil(n); i++) { const q = s.c[i], k = clamp(n - i), c = lerp(q.o, q.c, ease(k)), col = q.c >= q.o ? t.up : t.dn, cw = Math.max(sw * .64, 3); ctx.fillStyle = col; ctx.strokeStyle = col; ctx.lineWidth = Math.max(sw * .12, 2);
    ctx.beginPath(); ctx.moveTo(X(i), Y(lerp(q.o, q.h, k))); ctx.lineTo(X(i), Y(lerp(q.o, q.l, k))); ctx.stroke(); const a = Y(Math.max(q.o, c)), b = Y(Math.min(q.o, c)); ctx.fillRect(X(i) - cw / 2, a, cw, Math.max(b - a, L * .8)); }
  const by = y + h - pad * .5, vm = Math.max(...s.c.slice(0, s.cut).map(z => z.v), rev ? Math.max(...s.c.map(z => z.v)) * rev : 0), cl = o.clue || 0;
  if (sub && !s.rsi) for (let i = 0; i < Math.ceil(n); i++) { const q = s.c[i], k = clamp(n - i), vh = q.v / vm * (sub - pad * .4) * k, on = s.d.keyVol && i >= s.key[0] && i <= s.key[1]; ctx.globalAlpha = on ? lerp(.5, 1, cl) : .5; ctx.fillStyle = on && cl > .3 ? t.acc : q.c >= q.o ? t.up : t.dn; ctx.fillRect(X(i) - sw * .32, by - vh, sw * .64, vh); } ctx.globalAlpha = 1;
  if (sub && !sm) { font(ctx, 600, 26); ctx.fillStyle = t.mut; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; ctx.fillText(s.rsi ? 'RSI 14' : 'Volume', x + pad, y + ph + (s.rsi ? 24 : 14)); }
  let RY; if (sub && s.rsi) { const a = y + ph + 34, b = by - 4, vis = s.rsi.filter(z => z != null), l0 = Math.min(...vis) - 4, h0 = Math.max(...vis) + 6; RY = v => b - (v - l0) / (h0 - l0) * (b - a); ctx.strokeStyle = t.ink; ctx.lineWidth = L; ctx.beginPath(); let st = 0; for (let i = 0; i < Math.floor(n); i++) if (s.rsi[i] != null) ctx[st++ ? 'lineTo' : 'moveTo'](X(i), RY(s.rsi[i])); ctx.stroke(); }
  if (s.d.marks && !sm) for (const [i, m] of s.d.marks) if (n > i + 1) { font(ctx, 600, 30); ctx.fillStyle = t.ink; ctx.textAlign = 'center'; ctx.textBaseline = 'alphabetic'; ctx.fillText(m, X(i), Y(Math.max(...s.c.slice(i - 1, i + 2).map(z => z.h), s.level && s.d.hi ? s.d.hi[0] : 0)) - 14); }
  if (s.ma.length && !sm) { font(ctx, 600, 28); let mx = x + pad; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; s.ma.forEach((m, k) => { const q = (s.d.ema ? 'EMA ' : 'MA ') + m.n; ctx.fillStyle = k || s.ma.length < 2 ? t.acc : t.ink; ctx.fillRect(mx, y + 38, 34, 6); ctx.fillText(q, mx + 44, y + 42); mx += 70 + ctx.measureText(q).width; }); }
  // clue: what to look at, drawn on the chart itself
  if (cl > 0) { ctx.globalAlpha = clamp(cl * 1.6); ctx.strokeStyle = t.acc; ctx.lineWidth = L + 2; ctx.lineCap = 'round'; const [a, b] = s.key; let ax, ay;
    if (s.d.tl) { const [k, I] = s.d.tl, g = k === 'l' ? 1 : -1, P = I.map(i => [X(i - s.off), Y(s.all[i][k]) + g * 14]); ctx.beginPath(); ctx.moveTo(...P[0]); ctx.lineTo(lerp(P[0][0], P[2][0], ease(cl)), lerp(P[0][1], P[2][1], ease(cl))); ctx.stroke(); P.forEach(p => { ctx.beginPath(); ctx.arc(p[0], p[1], sm ? 7 : 11, 0, 7); ctx.fillStyle = t.acc; ctx.fill(); }); ax = P[1][0]; ay = P[1][1]; }
    else if (s.pk) { const [p, q] = s.pk, hp = i => { let m = i; for (let z = i - 1; z <= i + 1; z++) if (s.c[z].h > s.c[m].h) m = z; return m; }, rp = i => { let m = i; for (let z = i - 1; z <= i + 1; z++) if (s.rsi[z] > s.rsi[m]) m = z; return m; };
      for (const [P, Q] of [[[X(hp(p)), Y(s.c[hp(p)].h) - 10], [X(hp(q)), Y(s.c[hp(q)].h) - 10]], RY ? [[X(rp(p)), RY(s.rsi[rp(p)]) - 8], [X(rp(q)), RY(s.rsi[rp(q)]) - 8]] : null].filter(Boolean)) { ctx.beginPath(); ctx.moveTo(...P); ctx.lineTo(lerp(P[0], Q[0], ease(cl)), lerp(P[1], Q[1], ease(cl))); ctx.stroke(); tags.push([P[0], Math.min(P[1], Q[1]) - 6, Q[0] - P[0], Math.abs(P[1] - Q[1]) + 12]); } ax = X((p + q) / 2); ay = Y(s.c[hp(q)].h) + 30; }
    else if (s.d.keyVol && !s.level && !s.d.gap) { rr(ctx, X(a) - sw * .7, by - sub + pad * .1, X(b) - X(a) + sw * 1.4, sub + 4, 12); ctx.stroke(); ax = X((a + b) / 2); ay = by - sub; }
    else { const q = s.c.slice(a, b + 1), T0 = Y(Math.max(...q.map(z => z.h))) - 12, B0 = Y(Math.min(...q.map(z => z.l))) + 12, g = sm ? 5 : 9; rr(ctx, X(a) - sw * .5 - g, T0, X(b) - X(a) + sw + g * 2, B0 - T0, 14); ctx.stroke(); ax = X((a + b) / 2); ay = (T0 + B0) / 2; }
    if (o.label) { font(ctx, 600, 40); const lw = ctx.measureText(s.clue).width + 44, lh = 64, lx = clamp(ax - lw / 2, x + 14, x + w - lw - 14), need = i => X(i) > lx - sw && X(i) < lx + lw + sw; let best = null; // emptiest strip of the price area
      for (let ty = y + 12; ty < y + ph - lh - 4; ty += 12) { let hit = 0; for (let i = 0; i < Math.ceil(n); i++) if (need(i)) { const a0 = Y(s.c[i].h), b0 = Y(s.c[i].l); hit += Math.max(0, Math.min(b0, ty + lh + 8) - Math.max(a0, ty - 8)); } for (const g of tags) if (lx < g[0] + g[2] && lx + lw > g[0] && ty < g[1] + g[3] + 6 && ty + lh > g[1] - 6) hit += 90; if (s.ma.length && ty < y + 70) hit += 60; if (s.d.marks) for (const [i] of s.d.marks) if (need(i)) { const my = Y(Math.max(s.c[i].h, s.d.hi ? s.d.hi[0] : 0)) - 40; if (ty < my + 40 && ty + lh > my) hit += 160; } const sc = hit * 3 + Math.abs(ty + lh / 2 - ay) * .35; if (!best || sc < best[0]) best = [sc, ty]; }
      const ty = best[1], cy = ty + lh / 2; ctx.lineWidth = 4; ctx.beginPath(); const px = clamp(ax, lx + 24, lx + lw - 24); if (Math.abs(cy - ay) > lh) { ctx.moveTo(px, cy > ay ? ty : ty + lh); ctx.lineTo(ax, s.d.tl ? ay : cy > ay ? Math.min(ay + 60, ty) : Math.max(ay - 60, ty + lh)); ctx.stroke(); }
      ctx.fillStyle = t.acc; rr(ctx, lx, ty, lw, lh, 14); ctx.fill(); ctx.fillStyle = t.onAcc; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(s.clue, lx + lw / 2, ty + lh / 2 + 2); }
    ctx.globalAlpha = 1; }
  ctx.restore();
}

// ---------------------------------------------------------------- pieces shared by the formats
function options(ctx, p, x, y, w, h, t, o = {}) { // o.in = 0..1 entry, o.ans = 0..1 reveal
  const g = 24, bw = (w - g) / 2, a = o.ans || 0;
  p.opt.forEach((q, i) => { const k = ease((o.in ?? 1) * 1.5 - i * .35), right = i === p.s.ans, bx = x + i * (bw + g), by = y + (1 - k) * 60; ctx.save(); ctx.globalAlpha = k * (a && !right ? lerp(1, .38, a) : 1);
    rr(ctx, bx, by, bw, h, 26); ctx.fillStyle = a && right ? t.ok : t.chip; ctx.fill(); const c = a && right ? t.onOk : t.ink, r = h * .29;
    ctx.beginPath(); ctx.arc(bx + r + 24, by + h / 2, r, 0, 7); ctx.fillStyle = a && right ? t.onOk : t.acc; ctx.fill(); ctx.textBaseline = 'middle'; ctx.textAlign = 'center';
    if (a && right) { ctx.strokeStyle = t.ok; ctx.lineWidth = r * .26; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(bx + 24 + r * .52, by + h / 2 + r * .04); ctx.lineTo(bx + 24 + r * .86, by + h / 2 + r * .38); ctx.lineTo(bx + 24 + r * 1.5, by + h / 2 - r * .36); ctx.stroke(); }
    else { font(ctx, 800, r * 1.35); ctx.fillStyle = t.onAcc; ctx.fillText('AB'[i], bx + r + 24, by + h / 2 + 3); }
    const tx = bx + r * 2 + 46, tw = bw - r * 2 - 66, mx = Math.min(66, h * .46), one = fit(ctx, q, tw, 1, mx, 48), f = one.L.length > 1 || ctx.measureText(q).width > tw ? fit(ctx, q, tw, 2, mx, 34) : one, lh = f.s; ctx.fillStyle = c; ctx.textAlign = 'left'; font(ctx, 800, f.s); f.L.forEach((l, j) => ctx.fillText(l, tx, by + h / 2 + 3 + (j - (f.L.length - 1) / 2) * lh)); ctx.restore(); });
}
const foot = (ctx, x, y, t, al = 'left', q = 'Practice chart, asli share nahi') => { font(ctx, 500, 28, BF); ctx.fillStyle = t.mut; ctx.textAlign = al; ctx.textBaseline = 'alphabetic'; ctx.fillText(q, x, y); };
const bg = (ctx, W, H, t) => { ctx.fillStyle = t.bg; ctx.fillRect(0, 0, W, H); };

// ---------------------------------------------------------------- carousel, 1080 x 1350
function slide(ctx, p, i) {
  const t = T[p.theme], s = p.s, W = 1080, M = 56, w = W - M * 2; bg(ctx, W, 1350, t); brand(ctx, M, 48, 42, t);
  font(ctx, 600, 34); ctx.fillStyle = t.mut; ctx.textAlign = 'right'; ctx.textBaseline = 'alphabetic'; ctx.fillText(['Chart sawal', 'Hint', 'Jawab', 'Save karne layak'][i], W - M, 80);
  if (i === 0) { const h = text(ctx, p.hook, M, 128, { w, n: 2, max: 138, min: 70, col: t.ink }), y = 128 + h + 22; chart(ctx, s, { x: M, y, w, h: 1088 - y }, t, {}); options(ctx, p, M, 1112, w, 132, t); foot(ctx, M, 1300, t); font(ctx, 800, 40); ctx.fillStyle = t.acc; ctx.textAlign = 'right'; ctx.fillText('Pehle A ya B likho, phir swipe', W - M, 1302); }
  if (i === 1) { const h = text(ctx, 'Ruko, ye dekha?', M, 128, { w, n: 1, max: 138, min: 70, col: t.ink }), y = 128 + h + 22; chart(ctx, s, { x: M, y, w, h: 1230 - y }, t, { clue: 1, label: 1 }); foot(ctx, M, 1300, t); font(ctx, 800, 40); ctx.fillStyle = t.acc; ctx.textAlign = 'right'; ctx.fillText('Jawab badalna hai? Swipe', W - M, 1302); }
  if (i === 2) { const h = text(ctx, `Jawab: ${'AB'[s.ans]}) ${p.opt[s.ans]}`, M, 128, { w, n: 1, max: 126, min: 60, col: t.ok }), y = 128 + h + 22; chart(ctx, s, { x: M, y, w, h: 1044 - y }, t, { upto: 99, rev: 1, q: 0, clue: 1, label: 1 }); text(ctx, s.why, M, 1076, { w, n: 3, max: 50, min: 38, wt: 500, f: BF, col: t.ink, lh: 1.24 }); foot(ctx, M, 1300, t); }
  if (i === 3) { const h = text(ctx, 'Farak yaad rakhna', M, 128, { w, n: 1, max: 138, min: 70, col: t.ink }), y = 128 + h + 26, g = 24, bw = (w - g) / 2, two = [p.s.ans ? p.alt : p.s, p.s.ans ? p.s : p.alt];
    two.forEach((q, k) => { const x = M + k * (bw + g); chart(ctx, q, { x, y, w: bw, h: 474 }, t, { upto: 99, rev: 1, q: 0, clue: 1, bare: !(q.rsi || q.d.keyVol || q.d.retr) }); const h2 = text(ctx, p.opt[k], x, y + 496, { w: bw, n: 2, max: 60, min: 40, col: t.ink }); text(ctx, q.clue, x, y + 496 + h2 + 8, { w: bw, n: 2, max: 40, min: 32, wt: 500, f: BF, col: t.mut, lh: 1.2 }); });
    rr(ctx, M, 984, w, 180, 30); ctx.fillStyle = t.acc; ctx.fill(); const f = fit(ctx, p.rule, w - 76, 2, 66, 40), lh = f.s * 1.04; ctx.fillStyle = t.onAcc; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; f.L.forEach((l, j) => { font(ctx, 800, f.s); ctx.fillText(l, M + 38, 1076 + (j - (f.L.length - 1) / 2) * lh); });
    text(ctx, `Us dost ko bhejo jo ${p.s.con.share}`, M, 1190, { w, n: 2, max: 40, min: 30, wt: 700, f: BF, col: t.ink, lh: 1.2 }); foot(ctx, M, 1300, t, 'left', 'Har baar aisa nahi hota. Chart chance batata hai, guarantee nahi.'); }
}
// ---------------------------------------------------------------- story, 1080 x 1920 (room for a poll sticker)
const STICKER = { x: 140, y: 1330, w: 800, h: 250 };
function story(ctx, p) { const t = T[p.theme], M = 64, w = 1080 - M * 2; bg(ctx, 1080, 1920, t); brand(ctx, 540, 190, 46, t, 'center'); const h = text(ctx, p.hook, 540, 270, { w, n: 2, max: 146, min: 76, col: t.ink, al: 'center' }), y = 270 + h + 30; chart(ctx, p.s, { x: M, y, w, h: 1270 - y }, t, {}); foot(ctx, 540, 1650, t, 'center'); }

// ---------------------------------------------------------------- reel, 1080 x 1920
function timeline(p) { const s = p.s, end = p.reveal === 'end', b = { hook: 1.3 }; b.build = b.hook + 3.2; b.opt = b.build + .5; b.cd = b.opt + .7; b.ans = b.cd + p.secs; if (!end) { b.dur = b.ans + 2.4; return b; } b.play = b.ans + .5; b.clue = b.play + 2.4; b.rule = b.clue + 4.4; b.dur = b.rule + 3; return b; }
function reel(ctx, p, tm) {
  const t = T[p.theme], s = p.s, b = p.tl, M = 64, w = 1080 - M * 2, end = p.reveal === 'end', H0 = 236; bg(ctx, 1080, 1920, t);
  // progress line
  ctx.fillStyle = t.chip; ctx.fillRect(0, 0, 1080, 10); ctx.fillStyle = t.acc; ctx.fillRect(0, 0, 1080 * clamp(tm / b.dur), 10);
  brand(ctx, M, 156, 46, t);
  const R = end ? tm - b.ans : -1, C = end ? tm - b.clue : -1, Z = end ? tm - b.rule : -1;
  const head = Z >= 0 ? null : R >= 0 ? `Jawab: ${p.opt[s.ans]}` : p.hook, k0 = tm < b.hook ? 1 + .035 * Math.sin(clamp(tm / b.hook) * Math.PI) : 1;
  ctx.save(); ctx.translate(M, H0); ctx.scale(k0, k0); let hh = fitH(ctx, p.hook, w, 150, 80);
  if (head) { const pop = R >= 0 ? ease(R / .3) : 1; ctx.globalAlpha = pop; ctx.translate(0, (1 - pop) * 40); text(ctx, head, 0, 0, { w: w / k0, n: 2, max: 150, min: 80, col: R >= 0 ? t.ok : t.ink }); } ctx.restore();
  const cy = H0 + hh + 34, ch = 1232 - cy, sweep = clamp((tm - b.hook) / (b.build - b.hook)), first = tm < b.hook;
  const up = first ? s.cut : R >= .5 ? lerp(s.cut, s.c.length, clamp((tm - b.play) / 2.2)) : lerp(3, s.cut, 1 - Math.pow(1 - sweep, 1.35));
  if (Z < 0) chart(ctx, s, { x: M, y: cy, w, h: ch }, t, { upto: up, rev: R >= .5 ? ease((tm - b.play) / 1.1) : 0, q: first ? 1 : tm < b.build ? .35 : R >= 0 ? 1 - clamp(R / .4) : .78 + .22 * Math.sin((tm - b.build) * 5), clue: C >= 0 ? clamp(C / .6) : 0, label: 1 });
  if (Z < 0) { const oy = 1262, inn = first ? 0 : clamp((tm - b.opt) / .7);
    if (C < 0) { if (first) { text(ctx, 'Chart banne do, phir jawab dena', M, oy + 34, { w, n: 1, max: 70, min: 40, col: t.acc }); }
      else if (inn > 0) options(ctx, p, M, oy, w, 150, t, { in: inn, ans: R >= 0 ? ease(R / .35) : 0 });
      const cd = tm - b.cd; if (cd >= 0 && R < 0 && tm < b.ans) { const k = cd / p.secs, n = Math.ceil(p.secs - cd); font(ctx, 800, 64); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = t.ink; ctx.fillText('Comment karo: A ya B', M, 1482); const cx = 1080 - M - 130, r = 46; ctx.lineWidth = 11; ctx.strokeStyle = t.chip; ctx.beginPath(); ctx.arc(cx, 1480, r, 0, 7); ctx.stroke(); ctx.strokeStyle = t.acc; ctx.beginPath(); ctx.arc(cx, 1480, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * (1 - k)); ctx.stroke(); ctx.textAlign = 'center'; font(ctx, 800, 58); ctx.fillText(n, cx, 1484); }
      if (!end && tm >= b.ans) { font(ctx, 800, 64); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = t.acc; ctx.fillText('Jawab pinned comment mein', M, 1482); } }
    else { const k = ease(C / .5); ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * 40); text(ctx, s.why, M, oy + 6, { w: w - 60, n: 5, max: 54, min: 42, wt: 700, f: BF, col: t.ink, lh: 1.24 }); ctx.restore(); }
    if (R < 0) foot(ctx, M, 1580, t); }
  if (Z >= 0) { const k = ease(Z / .45); ctx.save(); ctx.globalAlpha = k; ctx.translate(0, (1 - k) * 60); const f = fit(ctx, p.rule, w, 5, 150, 80), H0 = 236 + Math.max(0, (1300 - 434 - f.s * f.L.length * 1.02) / 2); text(ctx, 'Yaad rakhna', M, H0 + 20, { w, n: 1, max: 96, min: 60, col: t.acc }); text(ctx, p.rule, M, H0 + 150, { w, n: 5, max: 150, min: 80, col: t.ink }); const y2 = H0 + 150 + f.s * f.L.length * 1.02 + 60; rr(ctx, M, y2, w, 170, 30); ctx.fillStyle = t.acc; ctx.fill(); font(ctx, 800, 68); ctx.fillStyle = t.onAcc; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('Tumhara jawab sahi tha?', M + 40, y2 + 62); font(ctx, 600, 50); ctx.fillText('Roz ek chart sawal: @stockwalo', M + 40, y2 + 122); foot(ctx, M, y2 + 240, t, 'left', 'Har baar aisa nahi hota. Chart chance batata hai, guarantee nahi.'); foot(ctx, M, y2 + 284, t, 'left', 'Sirf education. Practice chart, asli share nahi.'); ctx.restore(); }
}
const fitH = (ctx, q, w, max, min) => { const f = fit(ctx, q, w, 2, max, min); return f.s * .8 + (f.L.length - 1) * f.s * 1.02 + f.s * .22; };

// ---------------------------------------------------------------- sound: every candle is a note, higher price = higher note
async function sound(p, rate = 48000) {
  const b = p.tl, s = p.s, A = new OfflineAudioContext(1, Math.ceil(rate * b.dur), rate), out = A.createDynamicsCompressor(); out.connect(A.destination);
  const lo = Math.min(...s.c.map(q => q.l)), hi = Math.max(...s.c.map(q => q.h)), SC = [0, 2, 4, 7, 9], note = v => { const k = Math.round((v - lo) / (hi - lo) * 14); return 220 * Math.pow(2, (Math.floor(k / 5) * 12 + SC[k % 5]) / 12); };
  const blip = (at, f, d, g, type = 'triangle', f2) => { if (at < 0 || at >= b.dur) return; const o = A.createOscillator(), v = A.createGain(); o.type = type; o.frequency.setValueAtTime(f, at); if (f2) o.frequency.exponentialRampToValueAtTime(f2, at + d); v.gain.setValueAtTime(0, at); v.gain.linearRampToValueAtTime(g, at + .006); v.gain.exponentialRampToValueAtTime(.0008, at + d); o.connect(v).connect(out); o.start(at); o.stop(at + d + .02); };
  blip(.02, 130, .5, .5, 'sine', 48); blip(.02, 660, .18, .12);
  for (let i = 3; i < s.cut; i++) { const k = 1 - Math.pow(1 - (i - 3) / (s.cut - 3), 1 / 1.35); blip(b.hook + k * (b.build - b.hook), note(s.c[i].c), .16, .2); }
  blip(b.build + .1, 392, .35, .14); blip(b.opt + .05, 523, .12, .16); blip(b.opt + .25, 659, .12, .16);
  for (let i = 0; i < p.secs; i++) { blip(b.cd + i, 1050, .05, .2, 'square'); blip(b.cd + i + .5, 790, .04, .07, 'square'); }
  if (p.reveal === 'end') { [523, 659, 784, 1047].forEach((f, i) => blip(b.ans + i * .07, f, .5, .2)); blip(b.ans, 110, .6, .5, 'sine', 45); for (let i = s.cut; i < s.c.length; i++) blip(b.play + (i - s.cut) / s.after * 2.2, note(s.c[i].c), .2, .22); blip(b.clue, 880, .25, .16); blip(b.rule, 523, .5, .16); blip(b.rule + .1, 784, .6, .16); }
  return A.startRendering();
}
// one post = everything the drawing code needs
function post(o) { const s = build(o.id, o.out, o.seed), c = s.con, p = { s, alt: build(o.id, o.out === 'y' ? 'n' : 'y', o.seed), hook: o.hook || c.q[0], opt: [o.a || c.opt[0], o.b || c.opt[1]], rule: s.rule, theme: o.theme || 'teal', reveal: o.reveal || 'end', secs: o.secs || 5 }; p.tl = timeline(p); return p; }
G.Sawal = { build, post, chart, slide, story, reel, sound, timeline, T, STICKER, rng };
})();
