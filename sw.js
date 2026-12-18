// network first, cached copy when offline
self.addEventListener('fetch',e=>{if(e.request.method!='GET'||new URL(e.request.url).origin!=location.origin||new URL(e.request.url).pathname.startsWith('/yt-'))return;
  e.respondWith(fetch(e.request).then(r=>{const c=r.clone();if(r.ok)caches.open('ms').then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request)))});
