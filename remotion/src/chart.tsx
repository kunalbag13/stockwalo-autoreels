import React from 'react';
import {interpolate, Easing, random} from 'remotion';
import {MONT} from './fonts';

const C = {txt: '#f4f1ea', mut: '#8e8a82', gold: '#f6b73c', green: '#2bd48f', red: '#ff4d5a'};
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.22, 1, 0.36, 1);
const prog = (f: number, a: number, d: number) => interpolate(f, [a, a + d], [0, 1], {...clamp, easing: ease});
const lin = (f: number, a: number, d: number) => interpolate(f, [a, a + d], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export type ChartShot = {mode: string; notes?: string[]; focus?: string; labels?: boolean; tag?: string; from?: number; to?: number};

const CW = 900, CH = 660, PMIN = 97.3, PMAX = 105.2, X0 = 70, X1 = 830;
const y = (p: number) => 600 - (p - PMIN) / (PMAX - PMIN) * 500;
const OHLC = {o: 100, h: 104, l: 98.5, c: 103};

const DAY = (() => {
  const keys = [100, 101.4, 100.7, 102.6, 104, 102.8, 101.2, 99.6, 98.5, 99.7, 101.5, 102.1, 101.7, 103];
  const n = 160, pts: number[] = [];
  for (let i = 0; i <= n; i++) {
    const u = (i / n) * (keys.length - 1), k = Math.floor(u), fr = u - k;
    const a = keys[k], b = keys[Math.min(k + 1, keys.length - 1)];
    let p = lerp(a, b, (1 - Math.cos(fr * Math.PI)) / 2);
    if (i > 0 && i < n && Math.abs(p - 104) > 0.2 && Math.abs(p - 98.5) > 0.2) p += (random(`p${i}`) - 0.5) * 0.4;
    pts.push(p);
  }
  return pts;
})();
const MANY = (() => {
  const out: {o: number; h: number; l: number; c: number}[] = [];
  let p = 99;
  for (let i = 0; i < 34; i++) {
    const o = p, c = o + Math.sin(i / 4.5) * 0.55 + 0.12 + (random(`m${i}`) - 0.5) * 1.1;
    out.push({o, c, h: Math.max(o, c) + random(`h${i}`) * 0.5, l: Math.min(o, c) - random(`l${i}`) * 0.5});
    p = c;
  }
  const lo = Math.min(...out.map((c) => c.l)), hi = Math.max(...out.map((c) => c.h));
  const m = (v: number) => 98 + (v - lo) / (hi - lo) * 6.5;
  return out.map((c) => ({o: m(c.o), h: m(c.h), l: m(c.l), c: m(c.c)}));
})();


// Day 2: one share that bounces off ₹100 three times, then breaks it and retests it from below.
// Closes are hand-placed; touch candles get long lower wicks (buyers defending the level).
const SR_TOUCH = [5, 12, 19], SR_BREAK = 24, SR_RETEST = 29, SR_LVL = 100, SR_ZONE = [99.7, 100.4];
const SR = (() => {
  const closes = [104.3, 103.6, 102.7, 101.9, 101.0, 100.6, 101.7, 102.9, 103.6, 102.8, 101.9, 101.0, 100.7, 101.9, 103.1, 104.2, 103.3,
    102.2, 101.2, 100.7, 101.6, 102.1, 101.4, 100.6, 98.7, 98.2, 98.6, 99.2, 99.7, 99.5, 98.8, 98.1, 97.9, 97.7];
  let prev = 104.8;
  return closes.map((c, i) => {
    const o = prev;
    prev = c;
    let h = Math.max(o, c) + 0.15 + random(`sh${i}`) * 0.35, l = Math.min(o, c) - 0.15 - random(`sl${i}`) * 0.35;
    if (SR_TOUCH.includes(i)) { l = 99.78 + random(`st${i}`) * 0.12; }
    if (i === SR_RETEST) { h = 100.25; }
    return {o, h, l, c};
  });
})();


// ------------------------------------------------------------------ data-driven chart for any episode
// shot.data = {c: closes[], o0?: first open, hl?: {"i": [high, low]}, v?: volume[]}; overlays appear when candle index `at` is drawn.
type Ov = {at?: number; col?: string; label?: string};
type Line = {vals: (number | null)[]; col?: string; label?: string; w?: number; dash?: boolean};
type Osc = {vals: (number | null)[]; lo: number; hi: number; col?: string; label?: string; bars?: boolean; vals2?: (number | null)[]; col2?: string;
  levels?: {p: number; col?: string; label?: string}[]};
export type CustomShot = ChartShot & {data?: {c: number[]; o0?: number; og?: Record<string, number>; hl?: Record<string, number[]>; v?: number[]}; lo?: number; hi?: number;
  lines?: Line[]; osc?: Osc;
  hlines?: (Ov & {p: number; dash?: boolean})[]; zones?: (Ov & {lo: number; hi: number})[]; marks?: (Ov & {i: number; pos?: string; text: string})[];
  callouts?: (Ov & {i: number; p: number; text: string})[]; zig?: (Ov & {pts: [number, number, string?][]}); vol?: boolean; zoomTo?: [number, number, number]};
const COLS: Record<string, string> = {green: C.green, red: C.red, gold: C.gold, txt: C.txt, mut: C.mut};
const col = (c?: string, d = C.gold) => (c ? COLS[c] || c : d);

export function customCandles(d: NonNullable<CustomShot['data']>) {
  let prev = d.o0 ?? d.c[0];
  return d.c.map((c, i) => {
    const o = d.og?.[String(i)] ?? prev;
    prev = c;
    const span = Math.max(0.6, Math.abs(c - o));
    const fix = d.hl?.[String(i)];
    return {o, c, h: fix ? fix[0] : Math.max(o, c) + span * (0.15 + random(`ch${i}`) * 0.35), l: fix ? fix[1] : Math.min(o, c) - span * (0.15 + random(`cl${i}`) * 0.35)};
  });
}

function customBody(shot: CustomShot, f: number, dur: number) {
  const d = shot.data!;
  const cs = customCandles(d);
  const n = cs.length, step = (X1 - X0) / n;
  const lo = shot.lo ?? Math.min(...cs.map((c) => c.l)) - 0.5, hi = shot.hi ?? Math.max(...cs.map((c) => c.h)) + 0.5;
  const top = 80, bot = shot.vol || shot.osc ? 470 : 600;
  const Y = (p: number) => bot - (p - lo) / (hi - lo) * (bot - top);
  const from = shot.from ?? 0, to = shot.to ?? n;
  const k = lin(f, 2, Math.max(24, dur * 0.8));
  const shown = from + (to - from) * k;
  const cx = (i: number) => X0 + step * (i + 0.5);
  const kat = (at?: number) => (at === undefined ? prog(f, 6, 12) : Math.max(0, Math.min(1, (shown - at) * 1.5)));
  const vmax = d.v ? Math.max(...d.v) : 1;
  const body = (<>
    {(shot.zones || []).map((z, j) => { const kk = kat(z.at); const cc = col(z.col, C.green); return kk > 0 && <g key={'z' + j} opacity={kk}>
      <rect x={X0 - 20} y={Y(z.hi)} width={(X1 - X0 + 40) * kk} height={Y(z.lo) - Y(z.hi)} fill={cc} fillOpacity={0.15} />
      <line x1={X0 - 20} x2={X1 + 20} y1={Y(z.hi)} y2={Y(z.hi)} stroke={cc} strokeOpacity={0.55} strokeWidth={2} />
      <line x1={X0 - 20} x2={X1 + 20} y1={Y(z.lo)} y2={Y(z.lo)} stroke={cc} strokeOpacity={0.55} strokeWidth={2} />
      {z.label && <text x={X0 - 8} y={(Y(z.lo) + Y(z.hi)) / 2 + 8} fill={cc} fontSize={22} fontFamily={MONT} fontWeight={800} letterSpacing={5}>{z.label}</text>}
    </g>; })}
    {(shot.hlines || []).map((h, j) => { const kk = kat(h.at); const cc = col(h.col, C.txt); return kk > 0 && <g key={'h' + j} opacity={kk}>
      <line x1={X0 - 20} x2={lerp(X0 - 20, X1 + 20, kk)} y1={Y(h.p)} y2={Y(h.p)} stroke={cc} strokeOpacity={0.8} strokeWidth={3} strokeDasharray={h.dash === false ? undefined : '10 10'} />
      {h.label && <text x={X0 - 8} y={Y(h.p) - 14} fill={cc} fontSize={22} fontFamily={MONT} fontWeight={800} letterSpacing={5}>{h.label}</text>}
    </g>; })}
    {cs.map((c, i) => {
      const kk = Math.max(0, Math.min(1, shown - i));
      if (kk <= 0) return null;
      const cc = c.c >= c.o ? C.green : C.red, mid = (Y(c.o) + Y(c.c)) / 2;
      const t = lerp(mid, Math.min(Y(c.o), Y(c.c)), kk), b = lerp(mid, Math.max(Y(c.o), Y(c.c)), kk), w = Math.min(step * 0.62, 120);
      return <g key={i} filter={i === Math.floor(shown) ? 'url(#glow)' : undefined}>
        <line x1={cx(i)} x2={cx(i)} y1={lerp(mid, Y(c.h), kk)} y2={lerp(mid, Y(c.l), kk)} stroke={cc} strokeWidth={Math.min(9, Math.max(2.5, w * 0.09))} strokeLinecap="round" />
        <rect x={cx(i) - w / 2} y={t} width={w} height={Math.max(3, b - t)} rx={Math.min(6, w * 0.12)} fill={cc} />
        {shot.vol && d.v && <rect x={cx(i) - w / 2} y={610 - (d.v[i] / vmax) * 110 * kk} width={w} height={(d.v[i] / vmax) * 110 * kk} rx={3}
          fill={cc} fillOpacity={d.v[i] > vmax * 0.6 ? 0.95 : 0.4} />}
      </g>;
    })}
    {shot.vol && <text x={X0 - 8} y={500} fill={C.mut} fontSize={20} fontFamily={MONT} fontWeight={700} letterSpacing={5}>VOLUME</text>}
    {shot.zig && (() => { const pts = shot.zig.pts.filter((q) => q[0] <= shown); if (pts.length < 2) return null; const cc = col(shot.zig.col, C.gold);
      return <g filter="url(#glow)">
        <path d={pts.map((q, j) => `${j ? 'L' : 'M'}${cx(q[0])},${Y(q[1])}`).join('')} fill="none" stroke={cc} strokeWidth={4} strokeLinejoin="round" />
        {pts.map((q, j) => q[2] ? <text key={j} x={cx(q[0])} y={Y(q[1]) + (q[2].endsWith('L') ? 46 : -22)} textAnchor="middle" fill={q[2].endsWith('L') ? C.green : C.gold}
          fontSize={26} fontFamily={MONT} fontWeight={800}>{q[2]}</text> : null)}
      </g>; })()}
    {(shot.lines || []).map((ln, j) => { const cc = col(ln.col, C.gold); let dd = '', started = false, lx = 0, ly = 0;
      ln.vals.forEach((v, i) => { if (v === null || v === undefined || i > shown) return; dd += `${started ? 'L' : 'M'}${cx(i).toFixed(1)},${Y(v).toFixed(1)}`; started = true; lx = cx(i); ly = Y(v); });
      return started && <g key={'ln' + j} filter="url(#glow)">
        <path d={dd} fill="none" stroke={cc} strokeWidth={ln.w ?? 4} strokeLinejoin="round" strokeDasharray={ln.dash ? '10 8' : undefined} />
        {ln.label && <text x={Math.min(X1 - 10, lx + 12)} y={ly - 14} fill={cc} fontSize={22} fontFamily={MONT} fontWeight={800} letterSpacing={3} textAnchor={lx > X1 - 160 ? 'end' : 'start'}>{ln.label}</text>}
      </g>; })}
    {shot.osc && (() => { const o = shot.osc; const OY = (v: number) => 615 - (v - o.lo) / (o.hi - o.lo) * 120; const cc = col(o.col, C.gold);
      const pth = (vals: (number | null)[]) => { let dd = '', st = false; vals.forEach((v, i) => { if (v === null || v === undefined || i > shown) return; dd += `${st ? 'L' : 'M'}${cx(i).toFixed(1)},${OY(v).toFixed(1)}`; st = true; }); return dd; };
      return <g>
        <rect x={X0 - 20} y={490} width={X1 - X0 + 40} height={130} fill="#ffffff06" />
        {(o.levels || []).map((l, j) => <g key={'lv' + j}><line x1={X0 - 20} x2={X1 + 20} y1={OY(l.p)} y2={OY(l.p)} stroke={col(l.col, C.mut)} strokeOpacity={0.7} strokeWidth={2} strokeDasharray="8 8" />
          {l.label && <text x={X1 + 18} y={OY(l.p) - 6} textAnchor="end" fill={col(l.col, C.mut)} fontSize={18} fontFamily={MONT} fontWeight={800} letterSpacing={3}>{l.label}</text>}</g>)}
        {o.bars ? o.vals.map((v, i) => v === null || v === undefined || i > shown ? null : <rect key={'ob' + i} x={cx(i) - step * 0.3} width={step * 0.6}
            y={Math.min(OY(v), OY(0))} height={Math.abs(OY(v) - OY(0))} fill={v >= 0 ? C.green : C.red} fillOpacity={0.75} />)
          : <path d={pth(o.vals)} fill="none" stroke={cc} strokeWidth={4} filter="url(#glow)" />}
        {o.vals2 && <path d={pth(o.vals2)} fill="none" stroke={col(o.col2, C.txt)} strokeWidth={3} />}
        {o.label && <text x={X0 - 8} y={510} fill={C.mut} fontSize={20} fontFamily={MONT} fontWeight={700} letterSpacing={5}>{o.label}</text>}
      </g>; })()}
    {(shot.marks || []).map((m, j) => { const kk = Math.max(0, Math.min(1, (shown - m.i - 0.6) * 1.6)); if (kk <= 0) return null; const cc = col(m.col);
      const c = cs[m.i], yy = m.pos === 'h' ? Y(c.h) : Y(c.l);
      return <g key={'m' + j} opacity={kk}>
        <circle cx={cx(m.i)} cy={yy} r={24 * (1 + 0.25 * (1 - kk))} fill="none" stroke={cc} strokeWidth={4} filter="url(#glow)" />
        <text x={cx(m.i)} y={yy + (m.pos === 'h' ? -40 : 64)} textAnchor="middle" fill={cc} fontSize={34} fontFamily={MONT} fontWeight={800}>{m.text}</text>
      </g>; })}
    {(shot.callouts || []).map((q, j) => <Callout key={'c' + j} x={Math.min(X1 - 120, Math.max(X0 + 120, cx(q.i)))} y={Y(q.p)} text={q.text} col={col(q.col)}
      k={q.at === undefined ? prog(f, 10, 10) : Math.max(0, Math.min(1, (shown - q.at) * 1.5))} />)}
  </>);
  let zoom = 1, zx = CW / 2, zy = CH / 2;
  if (shot.zoomTo) { zoom = 1 + (shot.zoomTo[2] - 1) * prog(f, 4, 30); zx = cx(shot.zoomTo[0]); zy = Y(shot.zoomTo[1]); }
  return {body, zoom, zx, zy, last: cs[Math.min(n - 1, Math.max(0, Math.floor(shown)))].c};
}

const Candle: React.FC<{x: number; c: {o: number; h: number; l: number; c: number}; w: number; k?: number; glow?: boolean; op?: number}> = ({x, c, w, k = 1, glow = true, op = 1}) => {
  const col = c.c >= c.o ? C.green : C.red;
  const mid = (y(c.o) + y(c.c)) / 2;
  const top = lerp(mid, Math.min(y(c.o), y(c.c)), k), bot = lerp(mid, Math.max(y(c.o), y(c.c)), k);
  return (
    <g opacity={op} filter={glow ? 'url(#glow)' : undefined}>
      <line x1={x} x2={x} y1={lerp(mid, y(c.h), k)} y2={lerp(mid, y(c.l), k)} stroke={col} strokeWidth={Math.max(3, w * 0.08)} strokeLinecap="round" />
      <rect x={x - w / 2} y={top} width={w} height={Math.max(4, bot - top)} rx={Math.min(8, w * 0.1)} fill={col} />
    </g>
  );
};

const Guide: React.FC<{p: number; label: string; col: string; k: number; right?: boolean}> = ({p, label, col, k, right}) => (
  <g opacity={k}>
    <line x1={X0 - 20} x2={lerp(X0 - 20, X1 + 20, k)} y1={y(p)} y2={y(p)} stroke={col} strokeOpacity={0.55} strokeWidth={2} strokeDasharray="6 10" />
    <text x={right ? X1 + 20 : X0 - 20} y={y(p) - 14} fill={col} fontSize={24} fontFamily={MONT} fontWeight={600} letterSpacing={5}
      textAnchor={right ? 'end' : 'start'}>{label} ₹{p}</text>
  </g>
);

const Callout: React.FC<{x: number; y: number; text: string; col: string; k: number}> = ({x, y: yy, text, col, k}) => {
  const w = text.length * 17 + 44;
  return (
    <g opacity={k} transform={`translate(${x},${yy + (1 - k) * 16})`}>
      <rect x={-w / 2} y={-28} width={w} height={56} rx={10} fill={col} fillOpacity={0.15} stroke={col} strokeWidth={2} />
      <text x={0} y={9} textAnchor="middle" fill={col} fontSize={25} fontFamily={MONT} fontWeight={800} letterSpacing={3}>{text}</text>
    </g>
  );
};

function pathD(pts: number[], upto: number, xs = X0, xe = X1) {
  const n = pts.length - 1, m = Math.max(1, Math.floor(upto * n));
  let d = '';
  for (let i = 0; i <= m; i++) d += `${i ? 'L' : 'M'}${lerp(xs, xe, i / n).toFixed(1)},${y(pts[i]).toFixed(1)}`;
  return {d, hx: lerp(xs, xe, m / n), hy: y(pts[m])};
}

export const Chart: React.FC<{shot: ChartShot; f: number; dur: number; bare?: boolean}> = ({shot, f, dur, bare}) => {
  const enter = prog(f, 0, 14);
  const mode = shot.mode;
  let body: React.ReactNode = null;
  let zoom = 1, zx = CW / 2, zy = CH / 2;
  if (mode === 'line') {
    const p = lin(f, 4, Math.max(20, dur - 14));
    const {d, hx, hy} = pathD(DAY, p);
    const n = DAY.length - 1, iH = DAY.indexOf(Math.max(...DAY)), iL = DAY.indexOf(Math.min(...DAY));
    const at = (i: number) => 4 + (Math.max(20, dur - 14) * i) / n;
    body = (<>
      <path d={d} fill="none" stroke={C.txt} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" filter="url(#glow)" />
      <circle cx={hx} cy={hy} r={10} fill={C.txt} /><circle cx={hx} cy={hy} r={20 + 4 * Math.sin(f / 3)} fill="none" stroke="#fff6" strokeWidth={2} />
      {shot.labels !== false && <>
        <Guide p={OHLC.o} label="OPEN" col={C.txt} k={prog(f, 4, 10)} />
        {p * n >= iH && <Guide p={OHLC.h} label="HIGH" col={C.green} k={prog(f, at(iH), 10)} right />}
        {p * n >= iL && <Guide p={OHLC.l} label="LOW" col={C.red} k={prog(f, at(iL), 10)} right />}
        {p >= 0.999 && <Guide p={OHLC.c} label="CLOSE" col={C.gold} k={prog(f, at(n), 10)} right />}
      </>}
      <text x={X0} y={640} fill={C.mut} fontSize={22} fontFamily={MONT} fontWeight={600} letterSpacing={4}>9:15</text>
      <text x={X1} y={640} fill={C.mut} fontSize={22} fontFamily={MONT} fontWeight={600} letterSpacing={4} textAnchor="end">3:30</text>
    </>);
  } else if (mode === 'collapse') {
    const k = prog(f, 2, 18), k2 = prog(f, 12, 16);
    const {d} = pathD(DAY, 1, lerp(X0, CW / 2, k), lerp(X1, CW / 2, k));
    body = (<>
      <path d={d} fill="none" stroke={C.txt} strokeWidth={5} opacity={1 - k} filter="url(#glow)" />
      {[[OHLC.o, 'OPEN', C.txt], [OHLC.h, 'HIGH', C.green], [OHLC.l, 'LOW', C.red], [OHLC.c, 'CLOSE', C.gold]].map(([p, l, c]) =>
        <Guide key={l as string} p={p as number} label={l as string} col={c as string} k={1} right={l !== 'OPEN'} />)}
      {k2 > 0 && <Candle x={CW / 2} c={OHLC} w={140} k={k2} />}
    </>);
    zoom = 1 + 0.08 * prog(f, 14, 30);
  } else if (mode === 'candle') {
    const notes = shot.notes || [];
    const kb = notes.includes('body') ? prog(f, 6, 12) : 0, kw = notes.includes('wick') ? prog(f, notes.includes('body') ? 26 : 6, 12) : 0;
    const gk = 1 - 0.85 * Math.max(kb, kw);
    body = (<>
      {[[OHLC.o, 'OPEN', C.txt], [OHLC.h, 'HIGH', C.green], [OHLC.l, 'LOW', C.red], [OHLC.c, 'CLOSE', C.gold]].map(([p, l, c]) =>
        <Guide key={l as string} p={p as number} label={l as string} col={c as string} k={gk} right={l !== 'OPEN'} />)}
      <Candle x={CW / 2} c={OHLC} w={140} />
      {kb > 0 && <g opacity={kb}>
        <path d={`M${CW / 2 - 110},${y(OHLC.c)} h-22 V${y(OHLC.o)} h22`} fill="none" stroke={C.green} strokeWidth={3} />
        <Callout x={CW / 2 - 235} y={(y(OHLC.c) + y(OHLC.o)) / 2} text="BODY = ASLI MOVE" col={C.green} k={kb} />
      </g>}
      {kw > 0 && <g opacity={kw}>
        <path d={`M${CW / 2 + 16},${y(103.5)} H${CW / 2 + 150} V${y(104) - 50}`} fill="none" stroke={C.gold} strokeWidth={3} />
        <Callout x={CW / 2 + 160} y={y(104) - 80} text="WICK = REJECTION" col={C.gold} k={kw} />
      </g>}
    </>);
    if (shot.focus === 'body') { zoom = 1 + 0.12 * prog(f, 4, 24); zx = CW / 2 - 120; zy = (y(OHLC.c) + y(OHLC.o)) / 2; }
    if (shot.focus === 'wick') { zoom = 1 + 0.15 * prog(f, 4, 24); zx = CW / 2 + 60; zy = y(104); }
  } else if (mode === 'pair') {
    const G = {o: 100, h: 104, l: 98.5, c: 103}, R = {o: 103, h: 104, l: 98.5, c: 100};
    const kg = prog(f, 4, 14), kr = prog(f, shot.notes?.includes('red') ? 4 : 9999, 14);
    body = (<>
      <Candle x={shot.notes?.includes('red') ? CW / 2 - 200 : CW / 2} c={G} w={140} k={kg} op={shot.notes?.includes('red') ? 0.35 + 0.65 * (1 - kr) : 1} />
      {!shot.notes?.includes('red') && <Callout x={CW / 2} y={630} text="CLOSE > OPEN = BUYERS JEETE" col={C.green} k={prog(f, 12, 10)} />}
      {shot.notes?.includes('red') && <>
        <Candle x={CW / 2 + 200} c={R} w={140} k={kr} />
        <Callout x={CW / 2 + 120} y={630} text="CLOSE < OPEN = SELLERS JEETE" col={C.red} k={prog(f, 12, 10)} />
      </>}
    </>);
  } else if (mode === 'wick') {
    const R = {o: 100.4, h: 104.6, l: 100, c: 101};
    const up = lin(f, 4, 26), dn = lin(f, 32, 24);
    const hi = lerp(R.o, R.h, up), cur = lerp(hi, R.c, dn);
    const ka = prog(f, 58, 12);
    body = (<>
      {dn > 0 && <line x1={CW / 2 - 110} x2={CW / 2 + 110} y1={y(R.h)} y2={y(R.h)} stroke={C.red} strokeOpacity={0.5} strokeWidth={3} strokeDasharray="8 10" />}
      <Candle x={CW / 2} c={{o: R.o, h: hi, l: R.l, c: cur}} w={140} />
      {ka > 0 && <g opacity={ka} filter="url(#glow)">
        <line x1={CW / 2 + 150} x2={CW / 2 + 150} y1={y(R.h)} y2={y(R.h) + 190 * ka} stroke={C.red} strokeWidth={7} strokeLinecap="round" />
        <path d={`M${CW / 2 + 126},${y(R.h) + 190 * ka - 24} L${CW / 2 + 150},${y(R.h) + 190 * ka + 8} L${CW / 2 + 174},${y(R.h) + 190 * ka - 24} Z`} fill={C.red} />
      </g>}
      <Callout x={CW / 2} y={y(R.h) - 60} text="SELLERS NE DHAKKA DIYA" col={C.red} k={ka} />
    </>);
    zoom = 1 + 0.12 * prog(f, 0, 50);
    zy = y(103);
  } else if (mode === 'future') {
    const big = {o: 98.2, h: 104.4, l: 97.9, c: 104.1};
    const kf = prog(f, 14, 12);
    body = (<>
      <Candle x={CW / 2 - 150} c={big} w={150} k={prog(f, 2, 14)} />
      <g opacity={kf}>
        <rect x={CW / 2 + 20} y={100} width={280} height={480} rx={20} fill="none" stroke="#f4f1ea66" strokeWidth={3} strokeDasharray="12 12" />
        <text x={CW / 2 + 160} y={360} textAnchor="middle" fill={C.mut} fontSize={64} fontFamily={MONT} fontWeight={300} letterSpacing={6}>KAL?</text>
      </g>
    </>);
  } else if (mode === 'sr') {
    const notes = shot.notes || [];
    const n = SR.length, step = (X1 - X0) / n;
    const from = shot.from ?? 0, to = shot.to ?? n;
    const k = lin(f, 2, Math.max(24, dur * 0.8));
    const shown = from + (to - from) * k;
    const cx = (i: number) => X0 + step * (i + 0.5);
    const broken = notes.includes('broken') || (notes.includes('break') && shown > SR_BREAK + 0.6);
    const flip = notes.includes('flip') && shown > SR_RETEST + 0.6;
    const zc = flip ? C.red : broken ? C.red : C.green;
    const kz = notes.includes('zone') ? prog(f, from >= 20 ? 0 : 10, 14) : 0;
    const kl = notes.includes('line') ? prog(f, 6, 14) : 0;
    const lab = flip ? 'RESISTANCE' : 'SUPPORT';
    body = (<>
      {kz > 0 && <g opacity={kz}>
        <rect x={X0 - 20} y={y(SR_ZONE[1])} width={(X1 - X0 + 40) * kz} height={y(SR_ZONE[0]) - y(SR_ZONE[1])} fill={zc} fillOpacity={0.16} />
        <line x1={X0 - 20} x2={X0 - 20 + (X1 - X0 + 40) * kz} y1={y(SR_ZONE[1])} y2={y(SR_ZONE[1])} stroke={zc} strokeOpacity={0.6} strokeWidth={2} />
        <line x1={X0 - 20} x2={X0 - 20 + (X1 - X0 + 40) * kz} y1={y(SR_ZONE[0])} y2={y(SR_ZONE[0])} stroke={zc} strokeOpacity={0.6} strokeWidth={2} />
        <text x={X0 - 8} y={(y(SR_ZONE[0]) + y(SR_ZONE[1])) / 2 + 8} fill={zc} fontSize={22} fontFamily={MONT} fontWeight={800} letterSpacing={5}>{lab} ZONE</text>
      </g>}
      {kl > 0 && kz === 0 && <g opacity={kl}>
        <line x1={X0 - 20} x2={lerp(X0 - 20, X1 + 20, kl)} y1={y(SR_LVL)} y2={y(SR_LVL)} stroke={zc} strokeOpacity={0.8} strokeWidth={3} strokeDasharray="10 10" filter="url(#glow)" />
        <text x={X0 - 20} y={y(SR_LVL) + 38} fill={zc} fontSize={24} fontFamily={MONT} fontWeight={700} letterSpacing={5}>{lab} ₹100</text>
      </g>}
      {SR.map((c, i) => {
        const kk = Math.max(0, Math.min(1, shown - i));
        return kk > 0 ? <Candle key={i} x={cx(i)} c={c} w={step * 0.62} k={kk} glow={i === Math.floor(shown) || (i === SR_BREAK && broken)} /> : null;
      })}
      {notes.includes('touches') && SR_TOUCH.map((ti, j) => {
        const kt = Math.max(0, Math.min(1, (shown - ti - 0.6) * 1.6));
        if (kt <= 0) return null;
        const pulse = 1 + 0.25 * Math.max(0, 1 - (shown - ti - 0.6) * 1.2);
        return <g key={ti} opacity={kt}>
          <circle cx={cx(ti)} cy={y(SR[ti].l)} r={26 * pulse} fill="none" stroke={C.gold} strokeWidth={4} filter="url(#glow)" />
          <text x={cx(ti)} y={y(SR[ti].l) + 70} textAnchor="middle" fill={C.gold} fontSize={40} fontFamily={MONT} fontWeight={800}>{j + 1}</text>
        </g>;
      })}
      {notes.includes('buyers') && SR_TOUCH.map((ti, j) => {
        const kb = prog(f, 8 + j * 9, 12);
        const tip = y(SR[ti].l) + 34 + (1 - kb) * 40;
        return <g key={'b' + ti} opacity={kb} filter="url(#glow)">
          <line x1={cx(ti)} x2={cx(ti)} y1={y(SR[ti].l) + 104} y2={tip + 26} stroke={C.green} strokeWidth={7} strokeLinecap="round" />
          <path d={`M${cx(ti) - 18},${tip + 30} L${cx(ti)},${tip} L${cx(ti) + 18},${tip + 30} Z`} fill={C.green} />
        </g>;
      })}
      {notes.includes('buyers') && <Callout x={cx(12)} y={y(SR_LVL) + 128} text="BUYERS YAHAN KHAREEDTE HAIN" col={C.green} k={prog(f, 30, 12)} />}
      {notes.includes('break') && <Callout x={cx(SR_BREAK) - 30} y={y(97.6) + 10} text="SUPPORT TOOTA" col={C.red} k={shown > SR_BREAK + 0.6 ? prog(f, 2 + (SR_BREAK + 0.6 - from) / (to - from) * Math.max(24, dur * 0.8), 10) : 0} />}
      {notes.includes('flip') && <Callout x={cx(SR_RETEST) - 110} y={y(SR_ZONE[1]) - 60} text="SUPPORT → RESISTANCE" col={C.red} k={flip ? prog(f, 2 + (SR_RETEST + 0.6 - from) / (to - from) * Math.max(24, dur * 0.8), 10) : 0} />}
    </>);
    if (to <= 22) { zoom = 1.15; zx = X0 - 20; zy = y(SR_LVL); }
  } else if (mode === 'ball') {
    // analogy: a ball falls on a floor and bounces back; the floor glows like a support zone
    const fy = y(SR_LVL), r = 34, t = Math.max(0, f - 30) / 30;
    const T = [0.75, 0.62, 0.5, 0.4];  // shrinking bounce periods (seconds)
    let acc = 0, h = 0, seg = 0;
    while (seg < T.length && t > acc + T[seg]) { acc += T[seg]; seg++; }
    const top = 430;
    if (seg < T.length) {
      const u = (t - acc) / T[seg], amp = seg === 0 ? 1 : Math.pow(0.62, seg);
      h = seg === 0 ? top * (1 - u * u) : top * amp * 4 * u * (1 - u);
    }
    const hitK = seg > 0 && seg < T.length ? Math.max(0, 1 - (t - acc) * 6) : 0;
    const bx = lerp(CW / 2 - 200, CW / 2 + 200, Math.min(1, t / 2.3));
    const sq = hitK > 0 ? 1 - 0.25 * hitK : 1;
    body = (<>
      <rect x={X0 - 20} y={fy} width={X1 - X0 + 40} height={44} fill={C.green} fillOpacity={0.16 + 0.25 * hitK} />
      <line x1={X0 - 20} x2={X1 + 20} y1={fy} y2={fy} stroke={C.green} strokeWidth={4} filter="url(#glow)" />
      <text x={X0 - 8} y={fy + 32} fill={C.green} fontSize={22} fontFamily={MONT} fontWeight={800} letterSpacing={5}>FLOOR = SUPPORT</text>
      <ellipse cx={bx} cy={fy - r * sq - h} rx={r * (2 - sq)} ry={r * sq} fill={C.gold} filter="url(#glow)" />
      <ellipse cx={bx} cy={fy + 6} rx={r * (1.2 - 0.6 * h / top)} ry={6} fill="#000" opacity={0.5} />
      {hitK > 0 && <circle cx={bx} cy={fy} r={30 + 70 * (1 - hitK)} fill="none" stroke={C.green} strokeWidth={4} opacity={hitK} />}
    </>);
  } else if (mode === 'custom' && (shot as CustomShot).data) {
    const r = customBody(shot as CustomShot, f, dur);
    body = r.body; zoom = r.zoom; zx = r.zx; zy = r.zy;
  } else if (mode === 'many') {
    const n = MANY.length, k = lin(f, 2, Math.max(30, dur - 10));
    const step = (X1 - X0) / n;
    body = (<>
      {MANY.map((c, i) => {
        const kk = Math.max(0, Math.min(1, k * n - i));
        return kk > 0 ? <Candle key={i} x={X0 + step * (i + 0.5)} c={c} w={step * 0.6} k={kk} glow={i === Math.floor(k * n)} /> : null;
      })}
    </>);
    zoom = 1.18 - 0.18 * prog(f, 0, dur);
    zx = lerp(X0, CW / 2, prog(f, 0, dur));
  }
  // live price counter for the line chart (big thin numbers, like a ticker)
  let ticker: React.ReactNode = null;
  if (!bare && (mode === 'line' || mode === 'sr')) {
    let cur: number, base: number;
    if (mode === 'sr') {
      const k = lin(f, 2, Math.max(24, dur * 0.8)), from = shot.from ?? 0, to = shot.to ?? SR.length;
      cur = SR[Math.min(SR.length - 1, Math.max(0, Math.floor(from + (to - from) * k)))].c; base = SR_LVL;
    } else {
      const p = lin(f, 4, Math.max(20, dur - 14));
      cur = DAY[Math.max(0, Math.floor(p * (DAY.length - 1)))]; base = OHLC.o;
    }
    const up = cur >= base;
    ticker = (
      <div style={{position: 'absolute', right: 70, top: 470, textAlign: 'right', fontFamily: MONT, opacity: prog(f, 4, 10)}}>
        <div style={{fontSize: 96, fontWeight: 300, color: up ? C.green : C.red, letterSpacing: 1,
          textShadow: `0 0 30px ${up ? C.green : C.red}66`}}>₹{cur.toFixed(1)}</div>
        <div style={{fontSize: 22, fontWeight: 600, letterSpacing: 6, color: C.mut}}>{mode === 'sr' ? (up ? 'SUPPORT KE UPAR' : 'SUPPORT KE NEECHE') : <>{up ? '▲' : '▼'} {Math.abs(((cur - base) / base) * 100).toFixed(2)}%</>}</div>
      </div>
    );
  }
  const S = 1.2;
  return (
    <>
      {ticker}
      <div style={{position: 'absolute', left: 0, top: 560, width: CW * S, height: CH * S, opacity: enter,
        transform: `translateY(${(1 - enter) * 60}px) scale(${0.94 + 0.06 * enter})`, filter: `blur(${(1 - enter) * 10}px)`}}>
        {!bare && <div style={{position: 'absolute', left: 64, top: 6, fontFamily: MONT, fontWeight: 600, fontSize: 20, letterSpacing: 6, color: '#8e8a82'}}>
          <span style={{color: C.gold}}>●</span>&nbsp; {shot.tag || 'SHARE · 1D'} · EXAMPLE
        </div>}
        <svg width={CW * S} height={CH * S} viewBox={`0 0 ${CW} ${CH}`} style={{position: 'absolute', inset: 0}}>
          <defs>
            <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur stdDeviation="7" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
          </defs>
          {[0, 1, 2, 3, 4, 5].map((i) => <line key={i} x1={0} x2={CW} y1={100 + i * 100} y2={100 + i * 100} stroke="#ffffff0d" strokeWidth={1.2} />)}
          {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => <line key={'v' + i} x1={50 + i * 100} x2={50 + i * 100} y1={60} y2={620} stroke="#ffffff08" strokeWidth={1.2} />)}
          <g transform={`translate(${zx},${zy}) scale(${zoom}) translate(${-zx},${-zy})`}>{body}</g>
        </svg>
      </div>
    </>
  );
};
