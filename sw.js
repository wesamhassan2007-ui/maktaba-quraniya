/* Service worker — المكتبة القرآنية
   - هيكل التطبيق يُخزَّن مسبقًا فيعمل بلا إنترنت
   - نصوص السور (API) والخطوط: الشبكة أولًا مع الرجوع إلى المخزَّن
   - ملفات الصوت MP3 لا تُخزَّن (كبيرة وتعتمد على طلبات Range) */
const VER = "maktaba-v39";
const KEEP = ["maktaba-offline"]; // المحتوى الذي ينزّله المستخدم يبقى بعد التحديث
const SHELL = ["./", "index.html", "manifest.webmanifest", "icon-192.png", "icon-512.png", "icon-maskable-512.png", "og-image.png", "rajab.html"];
const RUNTIME_HOSTS = ["api.alquran.cloud", "cdn.jsdelivr.net", "fonts.googleapis.com", "fonts.gstatic.com", "api.aladhan.com"];

// كروم يُبلغ عن cache:"no-store" بقيمة "reload"، فنفحص الاثنتين
const skipStore = req => req.cache === "no-store" || req.cache === "reload";

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VER).then(c => c.addAll(SHELL.map(u => new Request(u, { cache: "reload" })))).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VER && !KEEP.includes(k)).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  if (req.headers.has("range") || /\.mp3(\?|$)/i.test(req.url)) return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {
    // الصفحة: الشبكة أولًا حتى تصل التحديثات، ثم المخزَّن
      // صفحة رجب (داخل إطار) تُحفظ وتُسترجع باسمها، لا index.html، وإلا ظهر التطبيق كله داخل الإطار بلا إنترنت
    if (req.mode === "navigate") {
      // cache:"no-cache" يتجاوز ذاكرة المتصفح المؤقتة (GitHub Pages تخزّن ١٠ دقائق) فتصل النسخة الجديدة فورًا
      e.respondWith(fetch(req.url, { cache: "no-cache", credentials: "same-origin" }).then(r => { if (r.ok) { const c = r.clone(); caches.open(VER).then(x => x.put(url.pathname.endsWith("rajab.html") ? "rajab.html" : "index.html", c)); } return r; }).catch(() => caches.match(req, { ignoreSearch: true }).then(h => h || caches.match(url.pathname.endsWith("rajab.html") ? "rajab.html" : "index.html"))));
      return;
    }
    // طلبات صفحة «بلا إنترنت» (cache:no-store) تُحفظ في مخزن التنزيل وحده، فلا تتكرّر هنا وتأخذ ضعف المساحة
    e.respondWith(caches.match(req).then(h => h || fetch(req).then(r => { if (!skipStore(req)) { const c = r.clone(); caches.open(VER).then(x => x.put(req, c)); } return r; })));
    return;
  }
  if (RUNTIME_HOSTS.includes(url.hostname)) {
    e.respondWith(fetch(req).then(r => { if ((r.ok || r.type === "opaque") && !skipStore(req)) { const c = r.clone(); caches.open(VER).then(x => x.put(req, c)); } return r; }).catch(() => caches.match(req)));
  }
});
