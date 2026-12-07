const C='amazonia-v11';
self.addEventListener('install',e=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{ const r=e.request; if(r.method!=='GET'||new URL(r.url).origin!==location.origin) return;
  const fresh=r.mode==='navigate'||/\/(index\.html)?$/.test(new URL(r.url).pathname);
  e.respondWith(fetch(fresh?new Request(r,{cache:'no-cache'}):r).then(res=>{ const cp=res.clone(); caches.open(C).then(c=>c.put(r,cp)).catch(()=>{}); return res; }).catch(()=>caches.match(r))); });
self.addEventListener('notificationclick',e=>{ e.notification.close(); const g=e.notification.data&&e.notification.data.gid;
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(L=>{ const c=L[0]; if(c){ c.focus(); if(g) c.postMessage({amOpen:g}); return; } return self.clients.openWindow('./'); })); });
