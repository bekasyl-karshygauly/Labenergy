# -*- coding: utf-8 -*-
"""
«Щиток» on a phone: the board and its panel fit one screen, the panel is split into tabs,
one finger moves the board, a tap brings the place closer, wires and probes are set by taps.
Nothing here is used on a computer screen.
"""

BOARD_TOUCH_JS = r"""
/* ================= BOARD ON A PHONE ================= */
const bdPhoneMQ=window.matchMedia?matchMedia('(max-width:820px),(max-height:520px) and (pointer:coarse)'):null;
const bdPh=()=>!!(bdPhoneMQ&&bdPhoneMQ.matches);
const BD_PPU=32;               // screen pixels per scene unit after «come closer»
let bdTab=0,bdSheet=true,bdFlyTo=null,bdMulti=false,bdFitP=null,bdNear=null;
const bdTanV=()=>Math.tan(THREE.MathUtils.degToRad(bdCam.fov)/2);
const bdDist=()=>bdCam.position.distanceTo(bdCtl?bdCtl.target:V3(0,0,0));
const bdPxPerUnit=()=>bdRen.domElement.clientHeight/(2*bdTanV()*bdDist());
const bdIsNear=()=>bdPxPerUnit()>=20;
const bdBuzz=()=>{try{if(navigator.vibrate)navigator.vibrate(12);}catch(e){}};

/* the keys or the multimeter lie over the top of the board and the hint over its bottom: the picture is centred between them */
function bdInset(){
  if(!bdPh())return{t:0,b:0};
  const m=$('bdMM');return{t:BD_MODES[bdMode].fault&&m?m.offsetHeight+10:50,b:50};
}
function bdViewShift(w,h){
  const i=bdInset(),s=(i.t-i.b)/2;
  if(s)bdCam.setViewOffset(w,h,0,-s,w,h);else if(bdCam.view&&bdCam.view.enabled)bdCam.clearViewOffset();
}
function bdPlaceCam(x,y,d){bdCam.position.set(x,y,d);if(bdCtl){bdCtl.target.set(x,y,0);bdCtl.update();}else bdCam.lookAt(x,y,0);}
function bdFly(x,y,ppu){
  const H=bdHalf();x=Math.max(-H,Math.min(H,x));y=Math.max(-13,Math.min(10,y));
  const t=bdCtl?bdCtl.target:V3(0,0,0);
  bdFlyTo={a:[t.x,t.y,bdDist()],b:[x,y,bdRen.domElement.clientHeight/(2*bdTanV()*ppu)],k:0};
}
/* called every frame: the flight, the borders of the board, the hint for the current scale */
function bdPhoneTick(dt){
  if(bdFlyTo){
    const f=bdFlyTo;f.k=Math.min(1,f.k+dt/0.28);const u=f.k*f.k*(3-2*f.k),v=f.a.map((q,i)=>q+(f.b[i]-q)*u);
    bdPlaceCam(v[0],v[1],v[2]);if(f.k>=1)bdFlyTo=null;
  }
  if(!bdPh())return;
  if(bdCtl){
    const t=bdCtl.target,H=bdHalf(),dx=Math.max(-H,Math.min(H,t.x))-t.x,dy=Math.max(-13,Math.min(10,t.y))-t.y;
    if(dx||dy){t.x+=dx;t.y+=dy;bdCam.position.x+=dx;bdCam.position.y+=dy;}
  }
  const n=bdIsNear();if(n!==bdNear){bdNear=n;bdHintUpdate();}
}
function bdHome(){if(bdPh()&&bdFitP){const p=bdFitP;bdFlyTo={a:[bdCtl?bdCtl.target.x:0,bdCtl?bdCtl.target.y:0,bdDist()],b:[0,p.y,p.d],k:0};}else bdFit();}
/* first tap in the general view: come closer to that place */
function bdZoomAt(e){
  const n=bdNDC(e);bdPtr.set(n.x,n.y);bdRay.setFromCamera(bdPtr,bdCam);const p=new THREE.Vector3();
  if(bdRay.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,0,1),0),p))bdFly(p.x,p.y,BD_PPU);
}
/* show the terminals and devices a message is about */
function bdShowIds(ids){
  if(!bdPh())return;
  const P=[];ids.forEach(id=>{const d=bd.devices.find(x=>x.id===id);if(d){P.push([bdDevX(d),BD_RAIL_Y]);return;}const t=bdTerms[id];if(t)P.push([t.pos.x,t.pos.y]);});
  if(!P.length)return;
  const X=P.map(p=>p[0]),Y=P.map(p=>p[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y),c=bdRen.domElement,i=bdInset();
  bdFly((x0+x1)/2,(y0+y1)/2,Math.min(BD_PPU,c.clientWidth/(x1-x0+4),(c.clientHeight-i.t-i.b)/(y1-y0+5)));
}
/* a finger is wider than a wire: look around the point too */
function bdTouchHit(e){
  const o=bdRayHit(e);if(o)return o;
  for(const r of [6,12])for(let k=0;k<8;k++){
    const a=k*Math.PI/4,h=bdRayHit({clientX:e.clientX+r*Math.cos(a),clientY:e.clientY+r*Math.sin(a)});
    if(h&&h.userData.bdWire)return h;
  }
  return null;
}
/* touch: true when the press is handled here (the board is moved by OrbitControls, taps come in bdTouchUp) */
function bdTouchDown(e){
  if(e.pointerType!=='touch'||!bdPh())return false;
  bdFlyTo=null;
  if(e.isPrimary===false){bdMulti=true;return true;}
  bdMulti=false;
  if(BD_MODES[bdMode].fault||!bdSel||!bdIsNear()||bdTermAt(e,18))return true;
  const o=bdRayHit(e);return !(o&&o.userData.bdDev===bdSel); // the selected device can be dragged along the rail
}
function bdTouchUp(e,moved){
  if(e.pointerType!=='touch'||!bdPh())return false;
  if(moved||bdMulti)return true;
  if(!bdIsNear()){bdZoomAt(e);return true;}
  const tid=bdTermAt(e,bdSnapPx(e));
  if(tid){
    bdBuzz();
    if(!bdPending)bdPending=tid;else if(bdPending===tid)bdPending=null;else{const a=bdPending;bdPending=null;bdConnect(a,tid);}
    bdSel=null;bdSelWire=null;
  }else{
    const o=bdTouchHit(e);
    if(o&&o.userData.bdDev){if(o.userData.action==='toggle'){bdBuzz();bdToggleDev(o.userData.bdDev);return true;}bdSel=bdSel===o.userData.bdDev?null:o.userData.bdDev;bdSelWire=null;}
    else if(o&&o.userData.bdWire){const k=bdWKey(o.userData.bdWire);bdSelWire=bdSelWire===k?null:k;bdSel=null;}
    else{bdSel=null;bdSelWire=null;} // a chosen terminal stays chosen: the second one may be far away
  }
  bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();return true;
}
function bdDrop(){bdPending=null;bdSel=null;bdSelWire=null;bdRubberOff();bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();}

/* ---------- tabs of the panel ---------- */
function bdTabs(names){
  const el=$('bdPTabs'),side=$('bdSide');if(!el||!side)return;
  if(bdTab>=names.length)bdTab=0;
  side.dataset.tab=bdTab;side.parentElement.classList.toggle('shut',!bdSheet);
  el.innerHTML=names.map((n,i)=>`<button class="${i===bdTab&&bdSheet?'on':''}" onclick="bdTabTap(${i})">${n}</button>`).join('')+`<button class="bd-fold" onclick="bdFold()" aria-label="${bdSheet?'Свернуть панель':'Развернуть панель'}"><svg class="i i-chev"><use href="#i-chev"/></svg></button>`;
}
function bdTabTap(i){if(bdSheet&&i===bdTab){bdFold();return;}bdTab=i;bdSheet=true;bdRender();const s=$('bdSide');if(s)s.scrollTop=0;}
function bdFold(){bdSheet=!bdSheet;bdRender();}
const bdTop=()=>{if(bdPh())requestAnimationFrame(()=>{const s=$('bdSide');if(s)s.scrollTop=0;});};
function bdGoTab(i){bdTab=i;bdSheet=true;bdTop();}
/* the menu is one scrolled line there: keep the current page in sight */
function bdMenuShow(){const n=document.querySelector('.tabs'),t=n&&n.querySelector('.tab-main.active');if(bdPh()&&t)n.scrollLeft+=t.getBoundingClientRect().left-n.getBoundingClientRect().left-(n.clientWidth-t.offsetWidth)/2;}
/* ---------- line over the board: what is chosen and what can be done with it ---------- */
function bdCtx(html,act){const h=$('bdHint');if(!h)return;h.innerHTML=html;h.classList.toggle('act',!!act);h.classList.toggle('ctx',/<button/.test(html));}
/* a terminal in a few words: the line over the board is narrow */
const bdShort=id=>bdTerms[id].name.replace(/ — (фаза|ноль|защитный)$/,'').replace(/ \((сверху|снизу)\)$/,'');
const bdX='<button class="bd-cx" onclick="bdDrop()" aria-label="Снять выбор">✕</button>';
function bdPhoneHint(){
  const d=bd.devices.find(x=>x.id===bdSel),w=bdSelWire&&bd.wires.find(x=>bdWKey(x)===bdSelWire);
  if(bdPending&&bdTerms[bdPending])bdCtx(`<span><b>${bdShort(bdPending)}</b>. Теперь коснись второй клеммы</span>${bdX}`,true);
  else if(d)bdCtx(`<span><b>${BD_DEV[d.type].short}</b></span><button onclick="bdNudge('${d.id}',-1)" aria-label="Влево"><svg class="i"><use href="#i-left"/></svg></button><button onclick="bdNudge('${d.id}',1)" aria-label="Вправо"><svg class="i"><use href="#i-right"/></svg></button>${['meter','spd'].includes(BD_DEV[d.type].kind)?'':`<button onclick="bdToggleDev('${d.id}')">${d.tripped?'Взвести':(d.on!==false?'Откл':'Вкл')}</button>`}<button class="red" onclick="bdRemove('${d.id}')">Убрать</button>`);
  else if(w)bdCtx(`<span>${bdShort(w.a)} и ${bdShort(w.b)}</span><button class="red" onclick="bdDelWire(bdSelWire)">Удалить</button>${bdX}`);
  else bdCtx(bdIsNear()?'Коснись двух клемм, чтобы соединить':(bd.devices.length?'Коснись щитка, и это место станет ближе':'Поставь аппараты кнопками внизу'));
}
function bfPhoneHint(){
  const s=bf.sus,x='<button class="bd-cx" onclick="bfSuspect(bf.sus.k,bf.sus.id)" aria-label="Снять выбор">✕</button>';
  if(s&&bf.c&&!bf.solved){
    const d=s.k==='dev'&&bd.devices.find(q=>q.id===s.id),w=s.k==='wire'&&bd.wires.find(q=>bdWKey(q)===s.id);
    bdCtx(`<span>${bfCap(bfSusName(s))}</span>${d&&!['meter','spd'].includes(BD_DEV[d.type].kind)?`<button onclick="bfToggle('${d.id}')">${d.tripped?'Взвести':(d.on!==false?'Откл':'Вкл')}</button>`:''}${w?`<button onclick="bfDetach('${s.id}')">${w.off?'Вернуть':'Отсоединить'}</button>`:''}${x}`);
  }else bdCtx(bdIsNear()?`Коснись клеммы: туда встанет ${bf.act==='A'?'красный':'чёрный'} щуп`:'Коснись щитка, и это место станет ближе');
}
/* ---------- switching between the phone and the computer layout ---------- */
function bdPhoneSync(){
  const on=bdPh();document.body.classList.toggle('bd-ph',on);
  syncHeaderHeight();bdMenuShow();
  if(!bdReady)return;
  if(bdCtl&&THREE.TOUCH)bdCtl.touches=on?{ONE:THREE.TOUCH.PAN,TWO:THREE.TOUCH.DOLLY_PAN}:{ONE:THREE.TOUCH.ROTATE,TWO:THREE.TOUCH.DOLLY_PAN};
  bdFlyTo=null;bdNear=null;const h=$('bdHint');if(h)h.classList.remove('ctx');
  bdRender();bdFitP=null;bdResize();bdFit();
}
if(bdPhoneMQ){if(bdPhoneMQ.addEventListener)bdPhoneMQ.addEventListener('change',bdPhoneSync);else bdPhoneMQ.addListener(bdPhoneSync);}
bdPhoneSync();
"""
