// content/toon/set*.txt -> content/toon/toon.json (slides + captions, in posting order). Fails on unknown scenes/poses/faces or unsafe text.
// Text format: "# slug || theme || mood || caption hook || question || share-with" then slide lines
//   C kicker || headline || scene k=v.. || label~label      (cover)
//   B headline || sub || scene k=v.. || labels               (body)      Q headline || sub || scene || labels   (closing line)
// *word* = highlight, | = line break inside labels. The share/comment slide is added automatically.
const fs = require('fs'), path = require('path'), L = require('./lib.js');
const D = path.join(__dirname, '..', 'content', 'toon'), files = fs.readdirSync(D).filter((f) => /^set\d+\.txt$/.test(f)).sort((a, b) => a.match(/\d+/) - b.match(/\d+/));
const TAGS = [['#stockmarketindia', '#tradingpsychology', '#sharemarket', '#tradingforbeginners', '#moneymindset'], ['#sharemarketindia', '#tradingmistakes', '#stockmarketindia', '#financialeducation', '#traderlife'], ['#tradingpsychology', '#stockmarketindia', '#personalfinanceindia', '#investingforbeginners', '#hinglish']];
const FACES = 'happy sad cry shock angry smug calm greed dead worry sleepy neutral'.split(' '), CV = ['dost', 'girl', 'papa', 'boss', 'dost', 'maa'];
const BAD = /\b(guaranteed?|sure ?shot|multibagger|buy now|abhi kharido|target price|double your|join (our|my)|premium group join)\b/i;
const err = [], out = [], seen = new Set();
const plain = (s) => s.replace(/\*/g, '').replace(/\|/g, ' ');
for (const f of files) for (const [ln, raw] of fs.readFileSync(path.join(D, f), 'utf8').split('\n').entries()) {
  const line = raw.trimEnd(), at = `${f}:${ln + 1}`;
  if (!line) continue;
  const p = line.slice(2).split('||').map((s) => s.trim());
  if (/[\u0900-\u097f\u2014]/.test(line)) err.push(`${at} Devanagari or em dash`);
  if (line[0] === '#') {
    const [slug, theme, mood, hook, q, who] = p;
    if (!who) err.push(`${at} header needs 6 fields`);
    if (seen.has(slug)) err.push(`${at} duplicate slug ${slug}`); seen.add(slug);
    if (!['paper', 'legal', 'night', 'sky', 'red'].includes(theme)) err.push(`${at} theme ${theme}`);
    out.push({slug, theme, moodRaw: mood.split(',').map(Number), hook, q, who, slides: []});
    continue;
  }
  const c = out[out.length - 1], cover = line[0] === 'C';
  if (!'CBQ'.includes(line[0]) || line[1] !== ' ') { err.push(`${at} bad line`); continue; }
  const [k, h, sub, sc, lab] = cover ? [p[0], p[1], '', p[2], p[3]] : ['', p[0], p[1], p[2], p[3]];
  const [scene, ...kv] = (sc || 'none').split(/\s+/), o = Object.fromEntries(kv.map((x) => x.split('=')));
  if (!L.scenes.includes(scene)) err.push(`${at} scene ${scene}`);
  for (const x of ['pose', 'p2']) if (o[x] && !L.poses.includes(o[x])) err.push(`${at} pose ${o[x]}`);
  for (const x of ['f', 'f2']) if (o[x] && !FACES.includes(o[x])) err.push(`${at} face ${o[x]}`);
  for (const x of ['c', 'c2']) if (o[x] && !L.chars.includes(o[x])) err.push(`${at} char ${o[x]}`);
  if (BAD.test(line)) err.push(`${at} unsafe words: ${line.match(BAD)[0]}`);
  c.slides.push({kind: cover ? 'c' : line[0].toLowerCase(), k, h, sub, scene, o, a: lab ? lab.split('~').map((s) => s.trim()) : []});
}
out.forEach((c, i) => {
  if (c.slides[0]?.kind !== 'c') err.push(`${c.slug}: no cover`);
  if (c.slides.length < 6 || c.slides.length > 9) err.push(`${c.slug}: ${c.slides.length} slides`);
  c.slides.push({kind: 'b', h: `Ye us dost ko bhejo *${c.who}*`, sub: `${c.q}. Comment mein likho.`.replace('?.', '?'), scene: 'send', o: {c2: CV[i % CV.length]}, a: [['Ye toh|mai hu!', 'Tujhe kaise|pata?', 'Relatable...', 'Seedha dil|pe laga'][i % 4]]});
  const n = c.slides.length, m = c.moodRaw;
  c.mood = Array.from({length: n + 1}, (_, k) => { const u = k / n * (m.length - 1), j = Math.min(m.length - 2, Math.floor(u)); return +(m[j] + (m[j + 1] - m[j]) * (u - j)).toFixed(2); });
  const b = c.slides.filter((s) => s.kind === 'q')[0] || c.slides[n - 2], tags = TAGS[i % 3].join(' ');
  c.caption = `${c.hook}\n\n${plain(b.h)}\n\n👉 Poora swipe karo, aakhri slide miss mat karna.\n\n💬 ${c.q}\n📤 Us dost ko bhejo ${c.who}\n🔖 Save kar lo, agli baar kaam aayega\n\nRoz aisa ek carousel: @stockwalo\nSirf education ke liye. Koi buy/sell advice nahi.\n\n${tags}`;
  c.caption_threads = `${c.hook}\n\n${plain(b.h)}\n\n${c.q}\n\n#StockMarket`;
  delete c.moodRaw;
});
if (err.length) { console.error(err.join('\n')); process.exit(1); }
fs.writeFileSync(path.join(D, 'toon.json'), JSON.stringify(out, null, 1));
console.log(out.length, 'carousels,', out.reduce((q, c) => q + c.slides.length, 0), 'slides');
