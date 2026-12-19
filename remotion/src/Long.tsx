import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig, Img, staticFile} from 'remotion';
import {MONT} from './fonts';
import {Background, COL, ShotView, Words, Timeline, Shot, prog, clamp} from './Episode';
import {Explain, SidePops, Pop} from './Pop';

// Long-form YouTube lesson, 1920x1080. Reuses the reel shots: charts are cut out of the 1080x1920 reel stage
// through a "window" on the right, text moves to a left panel, title shots fill the frame.
export type Chapter = {t0: number; t1: number; n: number; title: string};
export type LongTimeline = Timeline & {chapters: Chapter[]};

const W = 1920, H = 1080;
// which part of the 1080x1920 reel stage to show for each shot kind: [y0, y1]
const WIN: Record<string, [number, number]> = {chart: [440, 1380], roadmap: [520, 1400], pdf: [600, 1200]};

const Window: React.FC<{shot: Shot; f: number; dur: number; tl: Timeline; kind: string}> = ({shot, f, dur, tl, kind}) => {
  const [y0, y1] = WIN[kind];
  const s = Math.min(860 / (y1 - y0), 1000 / 1080), boxW = 1080 * s, boxH = (y1 - y0) * s;
  return (
    <div style={{position: 'absolute', left: W - 70 - boxW, top: 70 + (860 - boxH) / 2, width: boxW, height: boxH, overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${s}) translateY(${-y0}px)`, transformOrigin: 'top left'}}>
        <ShotView shot={{...shot, heading: undefined, sub: undefined, question: undefined}} f={f} dur={dur} tl={tl} />
      </div>
    </div>
  );
};

const LeftPanel: React.FC<{f: number; label?: string; heading?: string; sub?: string; hstyle?: string; high?: boolean}> = ({f, label, heading, sub, hstyle, high}) => (
  <div style={{position: 'absolute', left: 90, width: 700, top: high ? 200 : 0, bottom: high ? undefined : 150, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
    {label && <div style={{color: COL.gold, fontWeight: 700, fontSize: 24, letterSpacing: 8, marginBottom: 22, opacity: prog(f, 0, 10), textTransform: 'uppercase'}}>{label}</div>}
    {heading && <Words text={heading} f={f} style={hstyle || 'big'} size={hstyle === 'red' && !high ? 96 : 72} align="flex-start" />}
    {sub && <div style={{marginTop: 22}}><Words text={sub} f={f} style="thin" size={34} delay={6} align="flex-start" /></div>}
  </div>
);

const ChapterCard: React.FC<{f: number; n: number; title: string}> = ({f, n, title}) => {
  const k = prog(f, 2, 14);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', top: -40}}>
      <Words text={`Chapter ${String(n).padStart(2, '0')}`} f={f} style="thin" size={44} />
      <div style={{height: 5, width: 360 * prog(f, 8, 14), background: COL.gold, boxShadow: `0 0 20px ${COL.gold}`, borderRadius: 3, margin: '24px 0 30px'}} />
      <div style={{opacity: k, transform: `scale(${0.9 + 0.1 * k})`, filter: `blur(${(1 - k) * 10}px)`}}>
        <Words text={`*${title}*`} f={f} style="acc" size={150} delay={6} />
      </div>
    </AbsoluteFill>
  );
};

const LongShot: React.FC<{shot: Shot; f: number; dur: number; tl: LongTimeline; chap?: Chapter; pops?: Pop[]; t: number}> = ({shot, f, dur, tl, chap, pops, t}) => {
  const label = chap ? `Chapter ${String(chap.n).padStart(2, '0')} · ${chap.title}` : undefined;
  const hasPops = !!(pops && pops.length);
  if (shot.type === 'explain') return <Explain f={f} label={label} heading={shot.heading || ''} hstyle={shot.hstyle} pops={pops || []} now={t} fps={tl.fps} />;
  if (shot.type === 'chapter' || shot.type === 'day') return <ChapterCard f={f} n={shot.n ?? chap?.n ?? 1} title={shot.title || chap?.title || tl.topic} />;
  if (shot.type === 'chart') return (<>
    <LeftPanel f={f} label={label} heading={shot.heading} sub={hasPops ? undefined : shot.sub} hstyle={shot.hstyle} high={hasPops} />
    <Window shot={shot} f={f} dur={dur} tl={tl} kind="chart" />
    {hasPops && <SidePops pops={pops!.filter((p) => p.t >= t - f / tl.fps - 0.05)} now={t} fps={tl.fps} />}
  </>);
  if (shot.type === 'roadmap') return (<>
    <LeftPanel f={f} label={label} heading={shot.heading} sub={shot.sub} />
    <Window shot={shot} f={f} dur={dur} tl={tl} kind="roadmap" />
  </>);
  if (shot.type === 'pdf') return (<>
    <LeftPanel f={f} label={shot.label || 'Quiz time'} heading={shot.question} sub={shot.hint} />
    <Window shot={{...shot, keyword: shot.keyword || ' '}} f={f} dur={dur} tl={tl} kind="pdf" />
  </>);
  if (shot.type === 'title') {
    const lines = shot.lines || [];
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', padding: '0 220px', top: -50}}>
        {lines.map((l, i) => (
          <div key={i} style={{marginTop: i ? (l.s === 'thin' || l.s === 'label' ? 22 : 8) : 0}}>
            <Words text={l.t} f={f} style={l.s || 'big'} size={l.size ? l.size * 0.95 : undefined} delay={l.delay ?? i * 6} strike={l.strike} />
          </div>
        ))}
      </AbsoluteFill>
    );
  }
  return <ShotView shot={shot} f={f} dur={dur} tl={tl} />;
};

const Captions: React.FC<{tl: Timeline; t: number}> = ({tl, t}) => {
  const g = tl.groups.find((q) => t >= q.t0 && t < q.t1);
  if (!g) return null;
  const k = interpolate(t - g.t0, [0, 0.12], [0, 1], clamp);
  return (
    <div style={{position: 'absolute', top: 955, left: 80, right: 80, display: 'flex', justifyContent: 'center', gap: 14, fontFamily: MONT,
      opacity: k, transform: `translateY(${(1 - k) * 10}px)`}}>
      {g.words.map((w, i) => {
        const on = t >= w.t0;
        return w.hi ? (
          <span key={i} style={{background: on ? COL.gold : '#f6b73c66', color: '#140e03', fontWeight: 800, fontSize: 40, padding: '1px 14px', borderRadius: 10}}>{w.w}</span>
        ) : (
          <span key={i} style={{color: on ? COL.txt : 'rgba(244,241,234,.45)', fontWeight: 800, fontSize: 40, textShadow: '0 3px 14px rgba(0,0,0,.95)'}}>{w.w}</span>
        );
      })}
    </div>
  );
};

export const Long: React.FC<{tl: LongTimeline}> = ({tl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const shots: {s: Shot; start: number; end: number; pops?: Pop[]}[] = [];
  tl.scenes.forEach((sc: any) => sc.shots.forEach((s: Shot) => shots.push({s, start: sc.start + s.at * sc.dur, end: 0, pops: sc.pops})));
  shots.forEach((x, i) => (x.end = i < shots.length - 1 ? shots[i + 1].start : tl.total));
  let i = shots.findIndex((x) => t >= x.start && t < x.end);
  if (i < 0) i = shots.length - 1;
  const chapAt = (tt: number) => tl.chapters.find((c) => tt >= c.t0 && tt < c.t1);
  const TR = 9;
  const view = (idx: number, mode: 'in' | 'out') => {
    const x = shots[idx];
    const f = frame - Math.round(x.start * fps);
    const dur = Math.round((x.end - x.start) * fps);
    let op = 1, sc = 1 + 0.025 * f / Math.max(1, dur), bl = 0;
    if (mode === 'in' && idx > 0) { const k = prog(f, 0, TR); op = k; sc *= 0.97 + 0.03 * k; bl = (1 - k) * 12; }
    if (mode === 'out') { const k = prog(frame - Math.round(x.end * fps), 0, TR); op = 1 - k; sc *= 1 + 0.05 * k; bl = k * 14; }
    return (
      <AbsoluteFill key={`${idx}${mode}`} style={{opacity: op, transform: `scale(${sc})`, filter: bl > 0.2 ? `blur(${bl}px)` : undefined}}>
        <LongShot shot={x.s} f={f} dur={dur} tl={tl} chap={chapAt(x.start + 0.01)} pops={x.pops} t={t} />
      </AbsoluteFill>
    );
  };
  const prevOut = i > 0 && frame - Math.round(shots[i].start * fps) < TR;
  const cur = chapAt(t);
  return (
    <AbsoluteFill style={{fontFamily: MONT}}>
      <Background f={frame} accent={COL.gold} w={W} h={H} />
      {prevOut && view(i - 1, 'out')}
      {view(i, 'in')}
      <div style={{position: 'absolute', top: 30, left: 70, right: 70, display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        fontWeight: 600, fontSize: 20, letterSpacing: 7, color: 'rgba(244,241,234,.38)'}}>
        <span style={{display: 'flex', alignItems: 'center', gap: 14}}>
          <Img src={staticFile('logo.jpg')} style={{width: 34, height: 34, borderRadius: 17, opacity: 0.85}} />STOCKWALO
        </span>
        <span>{cur ? `${String(cur.n).padStart(2, '0')} · ${cur.title.toUpperCase()}` : tl.series.toUpperCase()}</span>
      </div>
      <Captions tl={tl} t={t} />
      <div style={{position: 'absolute', left: 70, right: 70, bottom: 26, height: 6, display: 'flex', gap: 6}}>
        {tl.chapters.map((c) => {
          const k = Math.max(0, Math.min(1, (t - c.t0) / (c.t1 - c.t0)));
          return <div key={c.n} style={{flex: c.t1 - c.t0, background: 'rgba(255,255,255,.12)', borderRadius: 3, overflow: 'hidden'}}>
            <div style={{width: `${k * 100}%`, height: '100%', background: COL.gold, boxShadow: `0 0 10px ${COL.gold}`}} />
          </div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

// Thumbnail 1280x720: 2-4 big words, one chart, logo.
export const Thumb: React.FC<{variant: number; big: string; small: string; tag: string}> = ({variant, big, small, tag}) => {
  const words = big.split('|');
  if (variant === 3) return <Thumb3 words={words} small={small} tag={tag} />;
  return (
    <AbsoluteFill style={{fontFamily: MONT, background: COL.bg, overflow: 'hidden'}}>
      <Background f={60} accent={variant === 2 ? COL.green : COL.gold} w={1280} h={720} />
      <div style={{position: 'absolute', right: -40, top: 60, width: 1080, height: 1920, transform: 'scale(0.62)', transformOrigin: 'top right'}}>
        <div style={{position: 'absolute', inset: 0, transform: 'translateY(-420px)'}}>
          <ShotView shot={{at: 0, type: 'chart', mode: 'many'} as any} f={400} dur={240}
            tl={{fps: 30, total: 10, day: 1, of: 30, series: '', topic: '', next: '', accent: 'gold', scenes: [], groups: []}} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: 760, background: 'linear-gradient(90deg, rgba(5,7,10,.96) 60%, transparent)'}} />
      <div style={{position: 'absolute', left: 60, top: 70, width: 720}}>
        <div style={{display: 'inline-block', background: COL.red, color: '#fff', fontWeight: 800, fontSize: 30, padding: '8px 20px', borderRadius: 10,
          letterSpacing: 3, boxShadow: `0 0 30px ${COL.red}88`}}>{tag}</div>
        {words.map((w, i) => (
          <div key={i} style={{fontWeight: 900, fontSize: i === words.length - 1 ? 128 : 104, lineHeight: 1.0, marginTop: i ? 4 : 26,
            color: i === words.length - 1 ? COL.gold : COL.txt, textTransform: 'uppercase',
            textShadow: i === words.length - 1 ? `0 0 40px ${COL.gold}66` : '0 6px 30px rgba(0,0,0,.8)'}}>{w}</div>
        ))}
        <div style={{color: COL.txt, fontWeight: 700, fontSize: 36, marginTop: 26, opacity: 0.85}}>{small}</div>
      </div>
      <Img src={staticFile('logo.jpg')} style={{position: 'absolute', right: 40, bottom: 36, width: 96, height: 96, borderRadius: 48,
        border: `4px solid ${COL.gold}`}} />
    </AbsoluteFill>
  );
};

// Variant 3 (for YouTube Test & Compare): mirrored, red mood, chart on the left, words right-aligned.
const Thumb3: React.FC<{words: string[]; small: string; tag: string}> = ({words, small, tag}) => (
  <AbsoluteFill style={{fontFamily: MONT, background: COL.bg, overflow: 'hidden'}}>
    <Background f={90} accent={COL.red} w={1280} h={720} />
    <div style={{position: 'absolute', left: -40, top: 60, width: 1080, height: 1920, transform: 'scale(0.62)', transformOrigin: 'top left'}}>
      <div style={{position: 'absolute', inset: 0, transform: 'translateY(-420px)'}}>
        <ShotView shot={{at: 0, type: 'chart', mode: 'many'} as any} f={400} dur={240}
          tl={{fps: 30, total: 10, day: 1, of: 30, series: '', topic: '', next: '', accent: 'red', scenes: [], groups: []}} />
      </div>
    </div>
    <div style={{position: 'absolute', right: 0, top: 0, bottom: 0, width: 780, background: 'linear-gradient(270deg, rgba(5,7,10,.97) 62%, transparent)'}} />
    <div style={{position: 'absolute', right: 60, top: 70, width: 720, textAlign: 'right'}}>
      <div style={{display: 'inline-block', background: COL.gold, color: '#111', fontWeight: 800, fontSize: 30, padding: '8px 20px', borderRadius: 10,
        letterSpacing: 3}}>{tag}</div>
      {words.map((w, i) => (
        <div key={i} style={{fontWeight: 900, fontSize: i === words.length - 1 ? 128 : 104, lineHeight: 1.0, marginTop: i ? 4 : 26,
          color: i === words.length - 1 ? COL.red : COL.txt, textTransform: 'uppercase',
          textShadow: i === words.length - 1 ? `0 0 40px ${COL.red}88` : '0 6px 30px rgba(0,0,0,.8)'}}>{w}</div>
      ))}
      <div style={{color: COL.txt, fontWeight: 700, fontSize: 36, marginTop: 26, opacity: 0.85}}>{small}</div>
    </div>
    <Img src={staticFile('logo.jpg')} style={{position: 'absolute', left: 40, bottom: 36, width: 96, height: 96, borderRadius: 48,
      border: `4px solid ${COL.red}`}} />
  </AbsoluteFill>
);
