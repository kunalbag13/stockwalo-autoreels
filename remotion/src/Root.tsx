import React from 'react';
import {Composition, Still} from 'remotion';
import {Cover} from './Cover';
import {Episode, Timeline} from './Episode';

const demo: Timeline = {fps: 30, total: 4, day: 1, of: 30, series: 'Chart Padhna Seekho', topic: 'Candlestick', next: 'Support',
  accent: 'gold', scenes: [{start: 0, dur: 4, shots: [{at: 0, type: 'title', lines: [{t: 'demo', s: 'big'}]}]}], groups: []};

export const Root: React.FC = () => (
  <>
  <Still id="Cover" component={Cover} width={1080} height={1920}
    defaultProps={{day: 2, of: 30, topic: 'Support', hook: '3 baar ₹100… 3 baar bounce', chart: {mode: 'sr', to: 21, notes: ['zone', 'touches']}}} />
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
  </>
);
