const C='feiyang-v1';
const URLS=['/','/index.html','/test.html','/history.html','/game.html','/today.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(URLS).catch(()=>{})).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>e.waitUntil(clients.claim()));
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  e.respondWith(fetch(e.request).then(r=>{
    const cp=r.clone();caches.open(C).then(c=>c.put(e.request,cp));return r;
  }).catch(()=>caches.match(e.request).then(r=>r||caches.match('/'))));
});
