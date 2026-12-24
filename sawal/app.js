{
const $ = i => document.getElementById(i), W = 1080, FPS = 30, DAY0 = new Date(2026, 11, 17);
const now = new Date(), today = Math.round((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - DAY0) / 864e5);
const LIST = CONCEPTS, start = today >= 0 && today <= 30 ? [...LIST].reverse().find(c => c.day <= today) || LIST[0] : LIST[Math.abs(today) % LIST.length];
const mem = (() => { try { return JSON.parse(localStorage.getItem('sawal') || '{}'); } catch { return {}; } })();
const st = { id: start.id, out: 'n', seed: 1 + (Math.abs(today) * 7) % 90, theme: mem.theme || 'teal', reveal: mem.reveal || 'end', fmt: mem.fmt || 'reel', snd: mem.snd ?? 1, hook: '', a: '', b: '', cap: null, pin: null, i: 0 };
let P, T0 = 0, playing = 0, raf, AC, src, blob, busy = 0, dl = null, db = null; const done = {};
const con = () => LIST.find(c => c.id === st.id), two = n => String(n).padStart(2, '0');
const H = { reel: 1920, story: 1920, carousel: 1350 };

// ------------------------------------------------ words for the post
const series = c => today < 0 ? '' : c.day === today ? `Poora concept aaj raat 7:30 ki reel mein: Day ${two(c.day)}, ${c.name}.` : c.day < today ? `Is concept ki poori reel profile pe hai: Day ${two(c.day)}, ${c.name}.` : `Ye concept Day ${two(c.day)} pe aa raha hai. Follow karke rakho.`;
function caption() { const c = con(), how = st.fmt === 'carousel' ? 'Pehle comment mein A ya B likho, phir swipe karke jawab dekho 👉' : st.reveal === 'end' ? 'Pehle comment mein A ya B likho, phir jawab dekho 👇' : 'Comment mein A ya B likho 👇 Jawab pinned comment mein hai.';
  return [P.hook, '', `A) ${P.opt[0]}`, `B) ${P.opt[1]}`, '', how, '', series(c), `Us dost ko bhejo jo ${c.share}.`, '', 'Practice ke liye banaya hua chart hai, kisi asli share ka nahi. Sirf education ke liye, koi buy/sell advice nahi.', '', ['stockmarketindia', 'tradingforbeginners', ...c.tag, 'stockwalo'].map(t => '#' + t).join(' ')].filter((l, i, a) => l || a[i - 1]).join('\n'); }
function pinned() { return st.fmt !== 'carousel' && st.reveal !== 'end' ? `Jawab: ${'AB'[P.s.ans]}) ${P.opt[P.s.ans]} ✅\n${P.s.why}\n${P.s.rule}` : 'A ya B? Saath mein apna reason bhi likho 👇'; }
// Same red lines as safety.py in the repo
const STOCKS = 'reliance|tcs|infosys|infy|wipro|hcl|hdfc|icici|kotak|indusind|maruti|tata \\w+|titan|itc|hul|nestle|adani|ntpc|ongc|airtel|jio|cipla|ultratech|zomato|swiggy|paytm|nykaa|irctc|irfc|suzlon|rvnl|dmart|vedanta|bhel|sail|sbi|axis bank|yes bank|vodafone idea|bajaj \\w+|coal india|asian paints|sun pharma|lic|trent|polycab|dixon';
const RULES = [[/\b(buy(ing)?|sell(ing)?|kharid(o|lo|na)?|khareed\w*|bech(o|do|na)|targets?|stop[\s-]?loss|sl|entry|exit|sure[\s-]?shot|multi[\s-]?bagger|jackpot|tips?|calls? (lo|join))\b/i, 'Buy/sell ya tip jaisa shabd'], [/\b(guarantee\w*|assured|risk[\s-]?free|zero risk|no risk|paisa double|double (your|apna) (money|paisa)|pakka (profit|return|munafa)|fixed (profit|return)\w*)\b/i, 'Guarantee wali baat'], [/\b(referral\w*|affiliate|promo ?code|coupon|demat|zerodha|groww|upstox|angel ?one|5paisa|premium group|paid group|dm (me|karo|for))\b/i, 'Referral, broker ya DM wali baat'], [new RegExp(`\\b(${STOCKS})\\b`, 'i'), 'Asli company ka naam'], [/\b(aaj ka (nifty|sensex|bhav)|live price|current price|abhi (nifty|sensex)|aaj (nifty|sensex)|kal market)\b/i, 'Live market ki baat (SEBI: 30 din purana data)'], [/[\u0900-\u097F]/, 'Devanagari script (post mein font nahi hai)']];
function check() { const q = [P.hook, ...P.opt, $('cap').value, $('pin').value].join('\n').replace(/koi buy\/sell (advice|tip|call) nahi/gi, ''), bad = RULES.map(([r, m]) => { const z = q.match(r); return z && `${m}: "${z[0]}"`; }).filter(Boolean), tags = ($('cap').value.match(/#\w+/g) || []).length; if (tags > 5) bad.push(`${tags} hashtags hain, Instagram ki limit 5 hai`); if (P.hook.length > 44) bad.push('Hook lamba hai, 44 letters ke andar rakho');
  $('chk').className = bad.length ? 'bad' : 'ok'; $('chk').replaceChildren(...(bad.length ? bad : ['Rules check: sab saaf hai']).map(m => Object.assign(document.createElement('li'), { textContent: m }))); }

// ------------------------------------------------ drawing
const cv = $('cv'), cx = cv.getContext('2d');
function paint() { if (cv.height !== H[st.fmt]) { cv.width = W; cv.height = H[st.fmt]; } if (st.fmt === 'reel') Sawal.reel(cx, P, T0); else if (st.fmt === 'story') Sawal.story(cx, P); else Sawal.slide(cx, P, st.i);
  $('seek').max = P.tl.dur; $('seek').value = T0; $('tm').textContent = `${T0.toFixed(0)} / ${P.tl.dur.toFixed(0)} sec`; }
const tmp = document.createElement('canvas'); tmp.width = W;
function thumbs() { if (st.fmt !== 'carousel') return; tmp.height = 1350; const g = tmp.getContext('2d'); document.querySelectorAll('#th canvas').forEach((c, i) => { Sawal.slide(g, P, i); c.width = 216; c.height = 270; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(tmp, 0, 0, 216, 270); c.parentNode.setAttribute('aria-pressed', i === st.i); }); }
function strip() { $('st').replaceChildren(...LIST.map(c => { const b = document.createElement('button'), k = document.createElement('canvas'); b.type = 'button'; b.id = 'c-' + c.id; k.width = 264; k.height = 128; const s = Sawal.build(c.id, 'y', 1), t = { ...Sawal.T.teal, panel: '#0a3f4a' }; Sawal.chart(k.getContext('2d'), s, { x: 0, y: 0, w: 264, h: 128 }, t, { upto: 99, rev: 1, q: 0, bare: 1 });
    const d = document.createElement('small'), n = document.createElement('b'); d.textContent = `Day ${c.day}` + (c.day === today ? ', aaj' : ''); n.textContent = c.short || c.name; b.append(k, d, n); b.onclick = () => { Object.assign(st, { id: c.id, hook: '', a: '', b: '', cap: null, pin: null, i: 0 }); all(1); }; return b; })); marks(); }
function marks() { LIST.forEach(c => { const b = $('c-' + c.id), n = done[c.id + '-y'] || done[c.id + '-n']; if (b) { b.setAttribute('aria-pressed', c.id === st.id); b.classList.toggle('done', !!n); } }); const v = done[st.id + '-' + st.out]; $('done').checked = !!v; $('dn').textContent = v && v.on ? `Post ho gaya (${v.on})` : 'Post ho gaya'; }
function all(reset) { stop(); if (reset) T0 = 0; blob = null; P = Sawal.post({ id: st.id, out: st.out, seed: st.seed, theme: st.theme, reveal: st.reveal, hook: st.hook, a: st.a, b: st.b }); T0 = Math.min(T0, P.tl.dur);
  for (const [i, v] of [['hook', P.hook], ['oa', P.opt[0]], ['ob', P.opt[1]], ['cap', st.cap ?? caption()], ['pin', st.pin ?? pinned()]]) if (document.activeElement !== $(i)) $(i).value = v;
  $('rA').textContent = 'A) ' + P.opt[0]; $('rB').textContent = 'B) ' + P.opt[1];
  for (const n of ['fmt', 'out', 'theme', 'reveal']) document.querySelectorAll(`[data-${n}]`).forEach(b => b.setAttribute('aria-pressed', b.dataset[n] === st[n])); $('snd').checked = !!st.snd;
  document.body.dataset.f = st.fmt; $('why').textContent = `Jawab ${'AB'[P.s.ans]}: ${P.s.why}`; $('pl').textContent = `Poll sticker mein likho: ${P.opt[0]} / ${P.opt[1]}`; label(); paint(); thumbs(); check(); marks();
  try { localStorage.setItem('sawal', JSON.stringify({ theme: st.theme, reveal: st.reveal, fmt: st.fmt, snd: st.snd })); } catch {} }
const label = () => { if (!busy) $('go').textContent = blob ? 'Save karo' : { reel: 'Reel banao (MP4)', carousel: 'Charon slides download karo', story: 'Story download karo' }[st.fmt]; };

// ------------------------------------------------ preview player
function stop() { playing = 0; cancelAnimationFrame(raf); try { src && src.stop(); } catch {} src = null; $('play').textContent = 'Play'; }
async function play() { if (playing) return stop(); if (T0 >= P.tl.dur - .05) T0 = 0; playing = 1; $('play').textContent = 'Pause'; const p = P; let t = performance.now(), b = T0, clock = () => b + (performance.now() - t) / 1000;
  if (st.snd) try { AC ||= new AudioContext(); AC.resume(); const buf = await Sawal.sound(p); if (!playing || P !== p) return; src = AC.createBufferSource(); src.buffer = buf; src.connect(AC.destination); const a = AC.currentTime + .05; src.start(a, b); clock = () => b + Math.max(0, AC.currentTime - a); } catch { t = performance.now(); }
  const f = () => { if (!playing) return; T0 = Math.min(clock(), P.tl.dur); paint(); T0 >= P.tl.dur ? stop() : raf = requestAnimationFrame(f); }; f(); }

// ------------------------------------------------ files
const name = x => `stockwalo-sawal-${st.id}-${st.out === 'y' ? 'a' : 'b'}-${x}`, msg = (t, e) => { $('msg').textContent = t; $('msg').className = e ? 'bad' : ''; };
async function save(filename, data) { if (dl) return dl.save({ filename, data }); if (window.claude) throw { code: 'none' }; const a = document.createElement('a'); a.href = URL.createObjectURL(data); a.download = filename; a.click(); }
const jpg = c => new Promise(r => c.toBlob(r, 'image/jpeg', .94));
async function slideBlob(i) { tmp.height = 1350; Sawal.slide(tmp.getContext('2d'), P, i); return jpg(tmp); }
function zip(files) { const tb = Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? n >>> 1 ^ 0xEDB88320 : n >>> 1; return n >>> 0; }), crc = d => { let c = -1; for (const b of d) c = tb[(c ^ b) & 255] ^ c >>> 8; return (c ^ -1) >>> 0; }, u = (...a) => { const o = []; for (const [v, n] of a) for (let i = 0; i < n; i++) o.push(v >>> i * 8 & 255); return new Uint8Array(o); }, A = [], C = []; let at = 0, cs = 0;
  for (const [n, d] of files) { const nm = new TextEncoder().encode(n), h = [[20, 2], [0, 2], [0, 2], [0, 2], [0x5C21, 2], [crc(d), 4], [d.length, 4], [d.length, 4], [nm.length, 2], [0, 2]]; A.push(u([0x04034b50, 4], ...h), nm, d); C.push(u([0x02014b50, 4], [20, 2], ...h, [0, 2], [0, 2], [0, 2], [0, 4], [at, 4]), nm); at += 30 + nm.length + d.length; cs += 46 + nm.length; }
  return new Blob([...A, ...C, u([0x06054b50, 4], [0, 2], [0, 2], [files.length, 2], [files.length, 2], [cs, 4], [at, 4], [0, 2])], { type: 'application/zip' }); }
async function mp4(p, snd, tick, stopNow = () => 0) { if (!('VideoEncoder' in window)) throw { code: 'h264' };
  const base = { width: W, height: 1920, bitrate: 9e6, framerate: FPS, avc: { format: 'avc' } }; let cfg; for (const codec of ['avc1.640028', 'avc1.4d0028', 'avc1.42e028', 'avc1.42002a', 'avc1.640032']) { try { const s = await VideoEncoder.isConfigSupported({ ...base, codec }); if (s.supported) { cfg = { ...base, codec }; break; } } catch {} } if (!cfg) throw { code: 'h264' };
  const ac = { codec: 'mp4a.40.2', sampleRate: 48000, numberOfChannels: 1, bitrate: 128000 }; let au = snd && 'AudioEncoder' in window; if (au) try { au = (await AudioEncoder.isConfigSupported(ac)).supported; } catch { au = false; }
  const target = new Mp4Muxer.ArrayBufferTarget(), mx = new Mp4Muxer.Muxer({ target, fastStart: 'in-memory', firstTimestampBehavior: 'offset', video: { codec: 'avc', width: W, height: 1920, frameRate: FPS }, ...(au ? { audio: { codec: 'aac', numberOfChannels: 1, sampleRate: 48000 } } : {}) }); let err;
  const v = new VideoEncoder({ output: (c, m) => mx.addVideoChunk(c, m), error: e => err = e }); v.configure(cfg); const c = document.createElement('canvas'); c.width = W; c.height = 1920; const g = c.getContext('2d', { alpha: false }), N = Math.round(p.tl.dur * FPS);
  for (let i = 0; i < N; i++) { if (err) throw err; if (stopNow()) { v.close(); throw { code: 'stop' }; } Sawal.reel(g, p, i / FPS); const f = new VideoFrame(c, { timestamp: Math.round(i * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); v.encode(f, { keyFrame: i % 60 === 0 }); f.close(); while (v.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 4)); if (i % 6 === 0) { tick(i / N); await new Promise(r => setTimeout(r)); } } await v.flush(); v.close();
  if (au) { const b = await Sawal.sound(p), d = b.getChannelData(0), a = new AudioEncoder({ output: (q, m) => mx.addAudioChunk(q, m), error: e => err = e }); a.configure(ac); for (let i = 0; i < d.length; i += 4800) { const s = d.slice(i, i + 4800), q = new AudioData({ format: 'f32-planar', sampleRate: 48000, numberOfFrames: s.length, numberOfChannels: 1, timestamp: Math.round(i / 48000 * 1e6), data: s }); a.encode(q); q.close(); } await a.flush(); a.close(); }
  if (err) throw err; mx.finalize(); return { blob: new Blob([target.buffer], { type: 'video/mp4' }), audio: !!au }; }
let halt = 0;
async function go() { if (busy) { halt = 1; return; } stop(); msg('');
  try { if (!blob) { busy = 1; halt = 0; if (st.fmt === 'reel') { const p = P, r = await mp4(p, st.snd, k => { $('go').textContent = `Ban raha hai ${Math.round(k * 100)}%. Rokne ke liye dabao`; $('go').style.setProperty('--k', k); }, () => halt || P !== p); blob = [name('reel.mp4'), r.blob]; if (st.snd && !r.audio) msg('Is browser mein awaaz nahi jud paayi. Instagram mein music laga dena.'); }
      else if (st.fmt === 'story') { tmp.height = 1920; Sawal.story(tmp.getContext('2d'), P); blob = [name('story.jpg'), await jpg(tmp)]; }
      else { const f = []; for (let i = 0; i < 4; i++) f.push([name(`slide${i + 1}.jpg`), new Uint8Array(await (await slideBlob(i)).arrayBuffer())]); blob = [name('carousel.zip'), zip(f)]; } busy = 0; label(); }
    await save(...blob); if (!$('msg').textContent) msg(`${blob[0]} save ho gaya.`); }
  catch (e) { busy = 0; const c = e && e.code; msg(c === 'stop' ? 'Rok diya.' : c === 'h264' ? 'Ye browser MP4 nahi bana sakta. Computer pe Chrome ya Edge mein kholo.' : blob ? 'File ready hai. "Save karo" dabao aur poochhe to Allow karo.' : 'File nahi bani. Ek baar phir dabao.', c !== 'stop'); }
  busy = 0; $('go').style.removeProperty('--k'); label(); }
async function copy(i, b) { const t = b.textContent; try { await navigator.clipboard.writeText($(i).value); b.textContent = 'Copy ho gaya'; } catch { $(i).select(); b.textContent = 'Ctrl+C dabao'; } setTimeout(() => b.textContent = t, 1600); }

// ------------------------------------------------ events
document.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; for (const n of ['fmt', 'out', 'theme', 'reveal']) if (b.dataset[n]) { st[n] = b.dataset[n]; if (n !== 'theme') st.cap = st.pin = null; all(n !== 'theme'); } });
$('go').onclick = go; $('play').onclick = play; $('seek').oninput = e => { stop(); T0 = +e.target.value; paint(); };
$('new').onclick = () => { st.seed = st.seed % 900 + 1; all(1); };
$('nh').onclick = () => { const q = con().q; st.hook = q[(q.indexOf(P.hook) + 1) % q.length]; st.cap = null; all(1); };
for (const [i, k] of [['hook', 'hook'], ['oa', 'a'], ['ob', 'b']]) $(i).oninput = e => { st[k] = e.target.value.trim(); st.cap = st.pin = null; all(1); };
for (const [i, k] of [['cap', 'cap'], ['pin', 'pin']]) $(i).oninput = e => { st[k] = e.target.value; check(); };
$('snd').onchange = e => { st.snd = +e.target.checked; stop(); blob = null; label(); }; $('cc').onclick = e => copy('cap', e.target); $('cp').onclick = e => copy('pin', e.target);
document.querySelectorAll('#th button').forEach((b, i) => b.onclick = () => { st.i = i; paint(); thumbs(); });
$('one').onclick = async () => { try { await save(name(`slide${st.i + 1}.jpg`), await slideBlob(st.i)); msg(`Slide ${st.i + 1} save ho gayi.`); } catch { msg('Save nahi hua. Phir se dabao aur Allow karo.', 1); } };
$('done').onchange = async e => { const k = st.id + '-' + st.out, v = e.target.checked, old = done[k]; const on = new Date().toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }); v ? done[k] = { on } : delete done[k]; marks(); if (db) try { v ? await db.doc('posted/' + k).set({ on, fmt: st.fmt }) : await db.doc('posted/' + k).delete(); } catch { old ? done[k] = old : delete done[k]; marks(); msg('Tick save nahi hua. Phir se karo.', 1); } };

// ------------------------------------------------ start
const boot = async d => { if (d && d.st) Object.assign(st, d.st); const F = ['600 20px "Barlow Condensed"', '800 20px "Barlow Condensed"', '500 20px Barlow', '700 20px Barlow']; try { await Promise.race([Promise.all(F.map(f => document.fonts.load(f, 'Aa1?'))), new Promise(r => setTimeout(r, 4000))]); } catch {} strip(); all(1); const b = $('c-' + st.id); $('st').scrollLeft = b.offsetLeft - $('st').clientWidth / 2 + b.offsetWidth / 2; window.READY = 1; };
const hot = window.claude && window.claude.hot; if (hot && hot.snapshot) hot.snapshot(() => ({ st })); hot && hot.ready ? hot.ready(boot) : boot((hot && hot.data) || {});
window.__sawal = { st, all, mp4, post: () => P };
if (window.claude && claude.use) { claude.use('downloads').then(x => { dl = x; }).catch(() => {}); claude.use('db').then(x => { if (!x) return; db = x; db.collection('posted').onSnapshot(s => { for (const k in done) delete done[k]; s.docs.forEach(q => done[q.id] = q.data()); marks(); }, () => {}); }).catch(() => {}); }
}
