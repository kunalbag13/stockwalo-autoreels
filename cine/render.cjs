// node cine/render.cjs timeline.json  -> JPEG frames on stdout (for ffmpeg -f image2pipe)
// node cine/render.cjs timeline.json --stills 1.0,5.2 outdir  -> PNG/JPEG stills for checking
const fs = require("fs");
const path = require("path");
let chromium;
try { ({ chromium } = require("playwright")); } catch (e) { ({ chromium } = require(path.join(process.env.PW_DIR || "", "playwright"))); }

(async () => {
  const tl = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
  const opts = { args: ["--allow-file-access-from-files", "--disable-web-security"] };
  if (process.env.CHROMIUM_PATH) opts.executablePath = process.env.CHROMIUM_PATH;
  const browser = await chromium.launch(opts);
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on("console", (m) => process.stderr.write("[page] " + m.text() + "\n"));
  page.on("pageerror", (e) => process.stderr.write("[page error] " + e.message + "\n"));
  await page.goto("file://" + path.resolve(__dirname, "player.html"));
  await page.evaluate((t) => window.setup(t), tl);
  if (process.argv[3] === "--stills") {
    const out = process.argv[5];
    for (const s of process.argv[4].split(",")) {
      const b64 = await page.evaluate((t) => window.frame(t, 0.85), parseFloat(s));
      fs.writeFileSync(path.join(out, `still_${s}.jpg`), Buffer.from(b64, "base64"));
    }
  } else {
    const n = Math.round(tl.total * tl.fps);
    for (let i = 0; i < n; i++) {
      const b64 = await page.evaluate((t) => window.frame(t), i / tl.fps);
      if (!process.stdout.write(Buffer.from(b64, "base64"))) await new Promise((r) => process.stdout.once("drain", r));
      if (i % 150 === 0) process.stderr.write(`[cine] frame ${i}/${n}\n`);
    }
  }
  await browser.close();
})().catch((e) => { process.stderr.write(String(e.stack || e) + "\n"); process.exit(1); });
