// 一度開いたら、この端末でオフラインでも開けるようにする（SAE v0.53「一度鳴らした音を端末に保存」と同じ考え方）。
// ページ（index.html）に楽譜・ピアノ・SAE の機材がすべて入っているので、ページだけを持てば足りる。
// 新しい版が出ていればそちらを使い（ネットワーク優先）、つながらない時は保存した版を出す。
const CACHE = "sound-archeology-v6";
const FILES = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./logo.svg", "./links.html", "./home.html"];
self.addEventListener("install", (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== location.origin) return;
  e.respondWith(fetch(e.request).then((r) => { if (r.ok) { const copy = r.clone(); caches.open(CACHE).then((c) => c.put(e.request, copy)); } return r; })
    .catch(() => caches.match(e.request).then((r) => r || caches.match("./index.html"))));
});
