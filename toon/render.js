// node toon/render.js <content.json> <outDir> [--stills] [--only slug,slug] [--workers 4]
// Per slide: slideNN.jpg (first frame) and slideNN.mp4 (6 s, silent; music is added when posting).
const fs = require('fs'), path = require('path'), {spawn} = require('child_process');
const {chromium} = (() => { try { return require('playwright-core'); } catch { return require('playwright'); } })();
const [src, out, ...f] = process.argv.slice(2), opt = (k) => (f.includes(k) ? f[f.indexOf(k) + 1] : null);
const stills = f.includes('--stills'), only = opt('--only')?.split(','), W = +(opt('--workers') || 4), FPS = 12, SEC = 6;
(async () => {
  const cars = JSON.parse(fs.readFileSync(src, 'utf8')).filter((c) => !only || only.includes(c.slug));
  const jobs = cars.flatMap((c) => c.slides.map((s, i) => ({c, s: {...s, theme: c.theme, mood: c.mood, i, n: c.slides.length}, i})));
  let bad = 0;
  await Promise.all(Array.from({length: W}, async () => {
    const b = await chromium.launch({executablePath: process.env.TOON_CHROME || undefined}), p = await b.newPage({viewport: {width: 1080, height: 1350}});
    p.on('pageerror', (e) => { bad++; console.log('PAGE ERROR', e.message); });
    await p.goto('file://' + path.join(__dirname, 'toon.html'));
    for (let j; (j = jobs.shift());) {
      const d = path.join(out, j.c.slug), n = String(j.i + 1).padStart(2, '0'), base = path.join(d, `slide${n}`);
      fs.mkdirSync(d, {recursive: true});
      if (!stills && fs.existsSync(base + '.mp4') && fs.existsSync(base + '.jpg')) continue; // resumable
      try {
        const r = await p.evaluate((s) => setSlide(s), j.s);
        if (r.over) console.log(`TIGHT ${j.c.slug} ${n} text ${r.H}px, drawing ${Math.round(r.k * 100)}%`);
        await p.screenshot({path: base + '.jpg', type: 'jpeg', quality: 88});
        if (stills) continue;
        const N = SEC * FPS, cyc = (j.i === 0 ? 3 : 2) * FPS; // the drawing's own wobble repeats every 3 s / 2 s
        const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'fps=24,format=yuv420p',
          '-c:v', 'libx264', '-preset', 'medium', '-tune', 'animation', '-crf', '25', '-movflags', '+faststart', '-threads', '1', base + '.tmp.mp4'], {stdio: ['pipe', 'inherit', 'inherit']});
        for (let k = 0; k < N; k++) { await p.evaluate(([s, d, u]) => play(s, d, u), [k / FPS, SEC, (k % cyc) / cyc]); ff.stdin.write(await p.screenshot({type: 'jpeg', quality: 90})); }
        ff.stdin.end();
        const code = await new Promise((ok) => ff.on('close', ok));
        if (code) throw new Error('ffmpeg ' + code);
        fs.renameSync(base + '.tmp.mp4', base + '.mp4');
      } catch (e) { bad++; console.log('FAIL', j.c.slug, n, e.message); }
    }
    await b.close();
  }));
  console.log(`done: ${cars.length} carousels, ${bad} errors`);
  process.exit(bad ? 1 : 0);
})();
