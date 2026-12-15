// 一度開いたら、この端末でオフラインでも開けるようにする（SAE v0.53「一度鳴らした音を端末に保存」と同じ考え方）。
// ページ（index.html）に楽譜・ピアノ・SAE の機材がすべて入っているので、ページだけを持てば足りる。
// 新しい版が出ていればそちらを使い（ネットワーク優先）、つながらない時は保存した版を出す。
// Keep v6 material already downloaded by the musician. Only this app's earlier
// caches can be removed. Other apps share the same GitHub Pages origin.
const VERSION = 6;
const CACHE = "sound-archeology-v" + VERSION;
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./logo.svg", "./links.html", "./home.html"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => {
  e.waitUntil((async () => {
    for (const key of await caches.keys()) {
      const match = /^sound-archeology-v(\d+)$/.exec(key);
      if (match && Number(match[1]) < VERSION) await caches.delete(key);
    }
    await self.clients.claim();
  })());
});
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || !u.href.startsWith(self.registration.scope)) return;
  if (e.request.headers.has("Range")) return;
  const network = fetch(e.request);
  // A missing score or instrument must remain a failed load, never index.html.
  e.respondWith(network.catch(async () => {
    const cache = await caches.open(CACHE);
    const hit = await cache.match(e.request);
    if (hit) return hit;
    if (e.request.mode === "navigate") {
      return (await cache.match("./index.html")) || Response.error();
    }
    return Response.error();
  }));
  e.waitUntil(network.then((response) => {
    if (response.status !== 200 || response.redirected) return;
    const copy = response.clone();
    return caches.open(CACHE).then(cache => cache.put(e.request, copy));
  }).catch(() => {}));
});
