/* El Reyadi service worker: cache the shell, network-first for data */
const CACHE = 'elreyadi-v8';
const SHELL = ['./', './index.html', './style.css', './app.js', './manifest.webmanifest',
               './icon-192.png', './icon-512.png', './icon-header.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  if (url.pathname.endsWith('data.json') || url.pathname.endsWith('fixtures.json')) {
    e.respondWith(
      fetch(e.request)
        .then(res => {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(url.pathname.endsWith('fixtures.json') ? 'fixtures.json' : 'data.json', copy));
          return res;
        })
        .catch(() => caches.match(url.pathname.endsWith('fixtures.json') ? 'fixtures.json' : 'data.json'))
    );
    return;
  }
  // the shell goes network-first so a new design shows up on the next open,
  // and falls back to the cache when the phone is offline
  const shell = e.request.mode === 'navigate' || /\.(html|js|css|webmanifest)$/.test(url.pathname) || url.pathname === '/';
  if (shell) {
    e.respondWith(
      fetch(e.request)
        .then(res => {
          const copy = res.clone();
          caches.open(CACHE).then(c => c.put(e.request, copy));
          return res;
        })
        .catch(() => caches.match(e.request).then(hit => hit || caches.match('./index.html')))
    );
    return;
  }
  e.respondWith(caches.match(e.request).then(hit => hit || fetch(e.request)));
});
