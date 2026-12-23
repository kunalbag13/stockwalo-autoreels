import React from 'react';
import {Composition, Still} from 'remotion';
import {Cover} from './Cover';
import {Rates, RatesReel, REEL_FRAMES} from './Rates';
import {Slide} from './Slide';
import {Tips} from './Tips';
import {Banner} from './Banner';
import {Logo} from './Logo';
import {Episode, Timeline} from './Episode';
import {Long, Thumb} from './Long';
import {StyleDemo, DEMO_FRAMES} from './StyleDemo';

const demo: Timeline = {fps: 30, total: 4, day: 1, of: 30, series: 'Chart Padhna Seekho', topic: 'Candlestick', next: 'Support',
  accent: 'gold', scenes: [{start: 0, dur: 4, shots: [{at: 0, type: 'title', lines: [{t: 'demo', s: 'big'}]}]}], groups: []};

const ratesDemo = {date: '16 Dec 2026', weekday: 'Wednesday', session: 'AM', cur: {g24: 125211, g22: 114693, g18: 93908, silver: 146767},
  last: {g24: 125956, g22: 115376, g18: 94467, silver: 148001}, since: 'kal se', hook: {top: '10 gram pe seedha', big: '₹745 SASTA hua!', dir: -1},
  ask: {top: 'Ghar me shaadi hai?', big: 'Abhi loge ya rukoge?'}};

export const Root: React.FC = () => (
  <>
  <Still id="Cover" component={Cover} width={1080} height={1920}
    defaultProps={{day: 2, of: 30, topic: 'Support', hook: '3 baar ₹100… 3 baar bounce', chart: {mode: 'sr', to: 21, notes: ['zone', 'touches']}}} />
  <Still id="Rates" component={Rates} width={1080} height={1350} defaultProps={ratesDemo} />
  <Composition id="RatesReel" component={RatesReel} width={1080} height={1920} fps={30} durationInFrames={REEL_FRAMES} defaultProps={ratesDemo} />
  <Still id="Slide" component={Slide} width={1080} height={1350}
    defaultProps={{kind: 'cover', day: 4, topic: 'Trend', idx: 0, of: 7}} />
  <Still id="Tips" component={Tips} width={1080} height={1350} defaultProps={{kind: 'cover', idx: 0, of: 7, title: 'demo'}} />
  <Still id="Banner" component={Banner} width={2560} height={1440} />
  <Still id="Logo" component={Logo} width={1080} height={1080} defaultProps={{variant: 1}} />
  <Composition id="StyleDemo" component={StyleDemo} width={1080} height={1920} fps={30} durationInFrames={DEMO_FRAMES} />
  <Composition
    id="Episode"
    component={Episode}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={120}
    defaultProps={{tl: demo}}
    calculateMetadata={({props}) => ({durationInFrames: Math.round((props as any).tl.total * 30)})}
  />
  <Composition
    id="Long"
    component={Long as any}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={120}
    defaultProps={{tl: {...demo, chapters: [{t0: 0, t1: 4, n: 1, title: 'Demo'}]}}}
    calculateMetadata={({props}) => ({durationInFrames: Math.round((props as any).tl.total * 30)})}
  />
  <Still id="Thumb" component={Thumb as any} width={1280} height={720} defaultProps={{variant: 1, big: 'Chart|Kaise|Padhe?', small: 'Zero se · 7 concepts · Hindi', tag: 'BEGINNERS'}} />
  </>
);
