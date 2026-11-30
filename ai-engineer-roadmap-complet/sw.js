/* Cache version: bump this identifier whenever shipped assets change. */
const CACHE_VERSION = 'ai-engineer-roadmap-v1';
const PRECACHE = CACHE_VERSION + '-precache';
const RUNTIME = CACHE_VERSION + '-runtime';
const ASSETS = [
  "ai-engineer-roadmap.html",
  "part-01-math.html",
  "part-02-prog.html",
  "part-03-data.html",
  "part-04-ml.html",
  "part-05-dl.html",
  "part-06-nlp.html",
  "part-07-genai.html",
  "part-08-mlops.html",
  "part-09-se.html",
  "part-10-ethics.html",
  "manifest.webmanifest",
  "pwa.js",
  "offline.html",
  "icon-192.png",
  "icon-512.png",
  "icon-maskable-512.png",
  "apple-touch-icon.png",
  "favicon-32.png"
];
const absolute = path => new URL(path, self.registration.scope).href;
self.addEventListener('install', event => {
  event.waitUntil(caches.open(PRECACHE).then(cache => cache.addAll(ASSETS.map(absolute))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', event => {
  event.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(key => key.startsWith('ai-engineer-roadmap-') && key !== PRECACHE && key !== RUNTIME).map(key => caches.delete(key)))).then(() => self.clients.claim()));
});
async function networkFirst(request) {
  const cache = await caches.open(PRECACHE);
  try { const response = await fetch(request); if (response && response.ok) cache.put(request, response.clone()); return response; }
  catch (_) { return (await caches.match(request, {ignoreSearch:true})) || (await caches.match(absolute('offline.html'))); }
}
async function cacheFirst(request) {
  const cached = await caches.match(request); if (cached) return cached;
  const response = await fetch(request);
  if (response && (response.ok || response.type === 'opaque')) { const cache = await caches.open(RUNTIME); cache.put(request, response.clone()); }
  return response;
}
async function staleWhileRevalidate(request) {
  const cache = await caches.open(RUNTIME); const cached = await cache.match(request);
  const update = fetch(request).then(response => { if (response && (response.ok || response.type === 'opaque')) cache.put(request, response.clone()); return response; }).catch(() => null);
  return cached || (await update) || Response.error();
}
self.addEventListener('fetch', event => {
  const request = event.request; if (request.method !== 'GET') return;
  const url = new URL(request.url);
  if (request.mode === 'navigate') { event.respondWith(networkFirst(request)); return; }
  if (url.origin !== self.location.origin) { event.respondWith(staleWhileRevalidate(request)); return; }
  event.respondWith(cacheFirst(request));
});
