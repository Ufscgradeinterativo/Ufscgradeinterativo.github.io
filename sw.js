// Service worker da Grade Interativa: permite instalar como app e abrir sem internet.
const CACHE = "grade-ufsc-v40";
const SHELL = ["./og-image.png", "./", "./index.html", "./unilux.svg", "./campus-ufsc.webp", "./campus-udesc.webp", "./campus-uffs.webp", "./manifest.webmanifest", "./logo-192.png", "./logo-512.png", "./logo.svg", "./logo-apple.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request;
  if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  if (r.mode === "navigate") {
    // Página: sempre tenta a versão mais nova; sem internet, usa a salva.
    // O mapa (/ ou index.html) fica guardado como ./index.html; as outras páginas (cursos/...) com o próprio endereço.
    const mapa = /\/(index\.html)?$/.test(new URL(r.url).pathname) && new URL("./", location).pathname === new URL(r.url).pathname.replace(/index\.html$/, "");
    e.respondWith(fetch(r).then(res => { if (res.ok) { const c = res.clone(); caches.open(CACHE).then(x => x.put(mapa ? "./index.html" : r, c)); } return res; })
      .catch(() => (mapa ? caches.match("./index.html") : caches.match(r, { ignoreSearch: true }).then(hit => hit || caches.match("./index.html")))));
    return;
  }
  if (new URL(r.url).pathname.includes("/oferta/")) {
    // Turmas do semestre: sempre tenta a versão mais nova; sem internet, usa a salva.
    e.respondWith(fetch(r).then(res => { if (res.ok) { const c = res.clone(); caches.open(CACHE).then(x => x.put(r, c)); } return res; })
      .catch(() => caches.match(r, { ignoreSearch: true })));
    return;
  }
  e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => { if (res.ok) { const c = res.clone(); caches.open(CACHE).then(x => x.put(r, c)); } return res; })));
});
