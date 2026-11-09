const KEY='aquasight-shell-v7';
self.addEventListener('install',e=>{e.waitUntil(caches.open(KEY).then(c=>c.addAll(['/','/assets/style.css','/assets/app.js','/favicon.svg','/manifest.webmanifest'])));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==KEY).map(k=>caches.delete(k)))));self.clients.claim()});
self.addEventListener('fetch',e=>{const url=new URL(e.request.url);if(e.request.method!=='GET'||(url.pathname.startsWith('/api/')||url.pathname.startsWith('/health')))return;e.respondWith(fetch(e.request).then(r=>{if(r.ok&&url.origin===location.origin){const copy=r.clone();caches.open(KEY).then(c=>c.put(e.request,copy))}return r}).catch(()=>caches.match(e.request).then(v=>v||caches.match('/'))))});
