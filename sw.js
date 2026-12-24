const CACHE_NAME = 'legacyos-pwa-v1';
const ASSETS = ['./', './index.html', './manifest.json', './icon.svg', './js-dos.css',
  './icons/icon-192.png', './icons/icon-512.png'];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE_NAME).then(c => c.addAll(ASSETS)).catch(() => {}));
  self.skipWaiting();
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks =>
    Promise.all(ks.filter(k => k !== CACHE_NAME).map(k => caches.delete(k)))));
  self.clients.claim();
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (e.request.mode === 'navigate') {
    // Network-first navigation: never serve a stale app shell when online.
    e.respondWith(fetch(e.request).then(r => {
      if (r && r.status === 200 && r.type === 'basic') {
        const cl = r.clone();
        caches.open(CACHE_NAME).then(c => c.put('./index.html', cl));
      }
      return r;
    }).catch(() => caches.match('./index.html')));
    return;
  }
  // Cache-first for app assets and the js-dos runtime (cross-origin opaque
  // responses included), so the emulator works offline after first load.
  e.respondWith(caches.match(e.request).then(cached => cached || fetch(e.request).then(r => {
    if (r && (r.status === 200 || r.type === 'opaque')) {
      const cl = r.clone();
      caches.open(CACHE_NAME).then(c => c.put(e.request, cl)).catch(() => {});
    }
    return r;
  }).catch(() => cached)));
});
