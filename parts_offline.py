# -*- coding: utf-8 -*-
"""
Work without the internet: service worker (sw.js), web app manifest and the page part
(registration, «без интернета» line under the logo, install button).
The list of CDN files is taken from the assembled page, so sw.js never gets out of step with it.
"""
import hashlib
import json
import re

HEAD_OFFLINE = r"""<meta name="theme-color" content="#3aa6a0">
<link rel="apple-touch-icon" href="icons/apple-180.png">
<script>/* the manifest is of use only on a site, not in a file opened from disk */
if(location.protocol.indexOf('http')===0){var mf=document.createElement('link');mf.rel='manifest';mf.href='manifest.webmanifest';document.head.appendChild(mf);}</script>"""

OFFLINE_JS = r"""
/* ================= OFFLINE & INSTALL ================= */
(function(){
  const chip=$('netChip'),btn=$('installBtn');
  const net=()=>{const off=navigator.onLine===false;if(chip){chip.hidden=!off;$('logoSub').hidden=off;}};
  window.addEventListener('online',net);window.addEventListener('offline',net);net();
  if(location.protocol.indexOf('http')!==0)return;
  const say=(t,ms)=>{toast(t);clearTimeout(toastT);toastT=setTimeout(()=>$('toast').classList.remove('show'),ms);};
  const mem=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}};
  /* install: Chrome and Edge give an event, on iPhone it is done by hand */
  const app=(window.matchMedia&&matchMedia('(display-mode: standalone)').matches)||navigator.standalone===true;
  const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  let ask=null;
  window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;if(btn)btn.hidden=false;});
  window.addEventListener('appinstalled',()=>{ask=null;if(btn)btn.hidden=true;say('Labenergy установлен как приложение',4000);});
  if(btn){
    if(ios&&!app)btn.hidden=false;
    btn.onclick=()=>{
      if(ask){ask.prompt();ask.userChoice.finally(()=>{ask=null;btn.hidden=true;});}
      else say('В Safari нажми «Поделиться», затем «На экран „Домой“»',8000);
    };
  }
  if(!('serviceWorker' in navigator))return;
  /* the worker keeps the page and the libraries; what was missed is fetched on the next visit */
  const fill=reg=>new Promise(done=>{const ch=new MessageChannel();ch.port1.onmessage=e=>done(!!e.data);reg.active.postMessage('fill',[ch.port2]);});
  const start=()=>navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready).then(fill).then(ok=>{
    window.offlineReady=ok;
    if(ok&&!mem('el_offline')){mem('el_offline','1');say('Сайт сохранён. Теперь он откроется и без интернета',5000);}
    if(ok&&app&&navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
  }).catch(e=>console.warn('offline mode is unavailable:',e));
  if(document.readyState==='complete')start();else window.addEventListener('load',start);
})();
"""

SW_TEMPLATE = r"""/* Labenergy service worker. Built by assemble.py from parts_offline.py: do not edit by hand. */
const LIBS=__LIBS__;
const STYLES=__STYLES__;
const APP='labenergy-app',LIB='labenergy-lib-__HASH__';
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
"""

MANIFEST = {
    "name": "Labenergy, тренажёр электрика",
    "short_name": "Labenergy",
    "description": "3D-лаборатория электрика: конструктор схем, щиток, поиск неисправностей, расчёт кабеля и тест.",
    "lang": "ru",
    "id": "./",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "background_color": "#3aa6a0",
    "theme_color": "#3aa6a0",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}


def offline_files(html):
    """sw.js and manifest.webmanifest for an assembled page."""
    head = html[:html.index("<style>")]
    libs, styles = [], []
    for tag in re.findall(r"<(?:link|script)\b[^>]*>", head):
        url = re.search(r'(?:src|href)="(https://[^"]+)"', tag)
        if url and 'rel="preconnect"' not in tag:
            libs.append(url.group(1))
            if 'rel="stylesheet"' in tag:
                styles.append(url.group(1))
    assert libs, "no CDN files found in the page head"
    digest = hashlib.sha1("\n".join(libs).encode()).hexdigest()[:8]
    sw = SW_TEMPLATE.replace("__LIBS__", json.dumps(libs, indent=1)).replace("__STYLES__", json.dumps(styles, indent=1)).replace("__HASH__", digest)
    return {
        "sw.js": sw,
        "manifest.webmanifest": json.dumps(MANIFEST, ensure_ascii=False, indent=2) + "\n",
    }
