/* Labenergy service worker. Built by assemble.py from parts_offline.py: do not edit by hand. */
const LIBS=[
 "https://fonts.googleapis.com/css2?family=Russo+One&family=Rubik:wght@400;500;600;700&display=swap",
 "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css",
 "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js",
 "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js",
 "https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js",
 "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js",
 "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"
];
const STYLES=[
 "https://fonts.googleapis.com/css2?family=Russo+One&family=Rubik:wght@400;500;600;700&display=swap",
 "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css"
];
const APP='labenergy-app',LIB='labenergy-lib-cae580ed';
const PAGE=new URL('./',self.location).href;
const SHELL=[PAGE].concat(['manifest.webmanifest','icons/icon-192.png','icons/icon-512.png'].map(p=>new URL(p,PAGE).href));
const FONTS=STYLES.map(u=>new URL('fonts/',u).href).concat('https://fonts.gstatic.com/');
const isLib=u=>LIBS.includes(u)||FONTS.some(f=>u.startsWith(f));

/* a library file: from the cache, otherwise from the network into the cache */
async function lib(url){
  const c=await caches.open(LIB),hit=await c.match(url,{ignoreVary:true});if(hit)return hit;
  const r=await fetch(url,{mode:'cors',credentials:'omit'});
  if(r.ok)await c.put(url,r.clone());
  return r;
}
/* everything the page needs offline, the fonts of the stylesheets included; true when nothing is missing */
async function fill(){
  const need=async u=>{const r=await lib(u);if(!r.ok)throw new Error(u+' '+r.status);return r;};
  const res=await Promise.allSettled(LIBS.map(async u=>{
    const r=await need(u);if(!STYLES.includes(u))return;
    const css=await r.clone().text(),f=[...new Set([...css.matchAll(/url\(["']?([^"')]+\.woff2)["']?\)/g)].map(m=>new URL(m[1],u).href))];
    await Promise.all(f.map(need));
  }));
  return res.every(x=>x.status==='fulfilled')&&!!(await caches.match(PAGE,{cacheName:APP}));
}
/* the site's own file: fresh from the network while there is one, the saved copy otherwise */
async function own(req,key,ev){
  const c=await caches.open(APP);
  const net=fetch(req,{cache:'no-cache'}).then(async r=>{if(r.ok&&r.type==='basic'&&!r.redirected)await c.put(key,r.clone());return r;});
  ev.waitUntil(net.catch(()=>{}));
  const hit=await c.match(key,{ignoreVary:true});if(!hit)return net;
  const slow=new Promise(ok=>setTimeout(ok,4000,null));
  try{const r=await Promise.race([net,slow]);return r&&r.status<500?r:hit;}catch(e){return hit;}
}
self.addEventListener('install',e=>e.waitUntil((async()=>{
  const c=await caches.open(APP);await c.addAll(SHELL.map(u=>new Request(u,{cache:'no-cache'})));
  await fill().catch(()=>{});await self.skipWaiting();
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  // other sites of the same github.io address keep their own caches
  for(const k of await caches.keys())if(k.startsWith('labenergy-')&&k!==APP&&k!==LIB)await caches.delete(k);
  await self.clients.claim();
})()));
self.addEventListener('message',e=>{if(e.data==='fill'&&e.ports[0])e.waitUntil(fill().catch(()=>false).then(ok=>e.ports[0].postMessage(ok)));});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=r.url.split('#')[0];
  if(isLib(u)){e.respondWith(lib(u));return;}
  const bare=u.split('?')[0],key=bare===PAGE+'index.html'?PAGE:bare;
  if(SHELL.includes(key))e.respondWith(own(r,key,e));
});
