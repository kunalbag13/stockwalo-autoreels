// stockwalo.pages.dev: the game is served as plain files. /course is the lesson site, fetched here from where it is
// rebuilt every night, with every address in it rewritten to this domain.
const USER = "kunalbag13", REPO = "stockwalo-autoreels";
const SITE = `https://${USER}.github.io/${REPO}/`, RAW = `https://raw.githubusercontent.com/${USER}/${REPO}/`;
const ROUTES = [
  [/^\/course\/$/, () => [SITE, "text/html; charset=utf-8", 300]],
  [/^\/course\/(day\d\d)(?:\.html)?$/, m => [`${SITE}${m[1]}.html`, "text/html; charset=utf-8", 300]],
  [/^\/course\/pdf\/([\w-]+\.pdf)$/, m => [`${RAW}pdfs/${m[1]}`, "application/pdf", 3600]],
  [/^\/course\/img\/(\d{4}-\d\d-\d\d)\.jpg$/, m => [`${RAW}queue/${m[1]}/cover.jpg`, "image/jpeg", 86400]],
];
const clean = h => h
  .replaceAll(`${RAW}pdfs/`, "/course/pdf/")
  .replace(new RegExp(`${RAW.replaceAll(".", "\\.")}queue/(\\d{4}-\\d\\d-\\d\\d)/cover\\.jpg`, "g"), "/course/img/$1.jpg")
  .replaceAll(SITE, "/course/")
  .replace("</title>", '</title><meta name="referrer" content="strict-origin-when-cross-origin">');
const sorry = () => new Response('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Stockwalo</title><p style="font:18px system-ui;padding:30px">Yeh page abhi nahi khula. <a href="/course/">Course par jao</a></p>',
  { status: 404, headers: { "content-type": "text/html; charset=utf-8" } });

export default {
  async fetch(req, env) {
    const { pathname, origin } = new URL(req.url);
    if (pathname === "/course") return Response.redirect(`${origin}/course/`, 301);
    if (!pathname.startsWith("/course/")) return env.ASSETS.fetch(req);
    for (const [re, to] of ROUTES) {
      const m = re.exec(pathname);
      if (!m) continue;
      const [url, type, ttl] = to(m);
      const r = await fetch(url, { cf: { cacheTtl: ttl, cacheEverything: true } }).catch(() => null);
      if (!r || !r.ok) return sorry();
      const body = type.startsWith("text/html") ? clean(await r.text()) : r.body;
      // a fresh set of headers, so nothing about the source is passed on
      return new Response(body, { headers: { "content-type": type, "cache-control": `public, max-age=${ttl}`, "x-content-type-options": "nosniff" } });
    }
    return sorry();
  },
};
