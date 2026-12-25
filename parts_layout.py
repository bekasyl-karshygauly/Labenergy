# -*- coding: utf-8 -*-
"""
Layout helpers: the builder and 3D pages fill exactly one screen (no page
scrolling), dropdown menus, «Больше места» focus mode, collapsible 3D legend.
"""

LAYOUT_JS = r"""
/* ================= SCREEN-FITTING LAYOUT ================= */
function syncHeaderHeight(){
  const h=document.querySelector('.header');
  if(h)document.documentElement.style.setProperty('--hdrH',h.offsetHeight+'px');
}
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(syncHeaderHeight);
window.addEventListener('resize',syncHeaderHeight);
// the header is lower on the board page of a phone
if(window.ResizeObserver&&document.querySelector('.header'))new ResizeObserver(syncHeaderHeight).observe(document.querySelector('.header'));
syncHeaderHeight();

function lsGet(k){try{return localStorage.getItem(k);}catch(e){return null;}}
function lsSet(k,v){try{localStorage.setItem(k,v);}catch(e){}}

/* generic dropdowns that reuse the export-menu look */
function toggleMenu(e,id){
  e.stopPropagation();
  const m=$(id);if(!m)return;
  const open=!m.classList.contains('open');
  document.querySelectorAll('.export-dropdown.open').forEach(x=>x.classList.remove('open'));
  if(open)m.classList.add('open');
}
document.addEventListener('click',e=>{
  if(!e.target.closest('.export-wrap'))document.querySelectorAll('.export-dropdown.open').forEach(x=>x.classList.remove('open'));
  if(!e.target.closest('.an-app-wrap')){const p=$('anPickerBar');if(p)p.classList.remove('open');}
});
document.addEventListener('click',e=>{if(e.target.closest('#exampleMenu button'))$('exampleMenu').classList.remove('open');});

/* «Больше места»: hide library + inspector so the circuit gets the whole width */
function toggleFocusMode(force){
  const on=typeof force==='boolean'?force:!document.body.classList.contains('focus-mode');
  document.body.classList.toggle('focus-mode',on);
  const b=$('tbFocus');if(b){b.classList.toggle('active',on);const t=b.querySelector('span')||b;t.textContent=on?'Вернуть панели':'Больше места';}
  lsSet('el_focus',on?'1':'0');
  setTimeout(()=>{if(typeof currentViewMode!=='undefined'&&currentViewMode==='3d'&&typeof onResize3D==='function'){onResize3D();fit3DCamera('reset');}},30);
}
document.addEventListener('keydown',e=>{
  if(e.key!=='Escape')return;
  if(document.body.classList.contains('focus-mode'))toggleFocusMode(false);
  const p=$('anPickerBar');if(p)p.classList.remove('open');
});
if(lsGet('el_focus')==='1')toggleFocusMode(true);

function toggleLegend3D(){
  const l=$('legend3D');if(!l)return;
  const hidden=l.classList.toggle('hidden');
  const b=$('btnLegend');if(b)b.classList.toggle('active',!hidden);
}

/* ================= THEME HELPERS ================= */
/* colour token from the active theme (3D scenes read their background here) */
function themeColor(name,fallback){
  try{const v=getComputedStyle(document.documentElement).getPropertyValue(name).trim();if(/^#[0-9a-f]{6}$/i.test(v)||/^rgb/i.test(v))return v;}catch(e){}
  return fallback;
}
/* «ТОК ОТСЕЧКИ» -> «Ток отсечки»; abbreviations stay in capitals */
const KEEP_CAPS=/^(ЭДС|КЗ|УЗО|ГЗШ|ПУЭ|ГОСТ|ЭЛТ|ВДТ|АВДТ|ВРУ|ЩР|ЩУ|ПВХ|ВВГ|ВВГНГ|ТТ|PE|PEN|N|L|L1|L2|L3|AC|DC|LED|NO|NC|QF|QD|KM|KK|SB|SA|HL|RCD|MCB|DIN|IP\d*|P-N|I|U|R)$/;
function capsToSentence(s){
  s=String(s||'');
  if(/[а-яёa-z]/.test(s.replace(/[_][^\s]*/g,''))||!/[А-ЯЁA-Z]{2}/.test(s))return s;
  const out=s.split(/(\s+)/).map(w=>KEEP_CAPS.test(w.replace(/[«»"(),.:;!?]/g,''))?w:w.toLowerCase()).join('');
  return out.charAt(0).toUpperCase()+out.slice(1);
}
/* detail texts start with a shouted lead-in («ОПАСНО ДЛЯ ЖИЗНИ: …»): make it a calm bold lead */
function leadFmt(t){
  t=String(t||'').replace(/^\s*Что сгорит:\s*/i,'');
  return tidy(t).replace(/^([А-ЯЁA-Z0-9][А-ЯЁA-Z0-9 \-–«»,.()\/]{2,}?):\s*/,(m,p)=>'<b>'+capsToSentence(p)+':</b> ');
}
/* the open section scrolls into view in a narrow menu; themes colour the page by section */
(function(){
  const go=window.goPage;if(typeof go!=='function')return;
  window.goPage=function(p){go(p);document.documentElement.dataset.page=p;
    const t=document.querySelector('.tab-main.active'),bar=t&&t.parentElement;if(bar&&bar.scrollWidth>bar.clientWidth)bar.scrollLeft=t.offsetLeft-bar.offsetLeft-(bar.clientWidth-t.offsetWidth)/2;};
})();

/* ================= ZOOM TO THE CIRCUIT =================
   A loaded circuit fills the canvas; an empty canvas starts at a comfortable scale.
   While the user builds, the wall stands still until a part gets out of sight, then it only grows. */
const VIEW_W=1400,viewMin=()=>innerWidth<=820?420:(gameView==='parts'?640:820);
let viewBoxNow=null,viewComps=[];
function circuitBox(k=1){   // k: how much air is left around
  let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  state.comps.forEach(c=>{const b=routeBox(c);x0=Math.min(x0,b[0]);y0=Math.min(y0,b[1]);x1=Math.max(x1,b[2]);y1=Math.max(y1,b[3]);});
  const m=(innerWidth<=820?38:60)*k;
  return{x0:x0-m,y0:y0-52*k,x1:x1+m,y1:y1+60*k};
}
/* what is really seen with a view box: the picture keeps its proportions, so there is more wall on two sides */
function seen(b){
  const r=svg.getBoundingClientRect(),w=b.x1-b.x0,h=b.y1-b.y0;if(!r.width||!r.height)return b;
  const s=Math.max(w/r.width,h/r.height),dx=(r.width*s-w)/2,dy=(r.height*s-h)/2;
  return{x0:b.x0-dx,y0:b.y0-dy,x1:b.x1+dx,y1:b.y1+dy};
}
function fitView(){
  if(state.drag)return;
  const same=state.comps.length&&state.comps.some(c=>viewComps.includes(c));
  const first=!viewComps.length&&state.comps.length===1&&viewBoxNow;   // the first part placed by hand
  let b;
  const empty=innerWidth<=820?600:880;   // an empty wall: parts are not too small on a phone
  if(!state.comps.length)b={x0:(VIEW_W-empty)/2,x1:(VIEW_W+empty)/2,y0:250,y1:722};
  else{
    b=circuitBox();
    if((same||first)&&viewBoxNow){
      const v=seen(viewBoxNow),q=circuitBox(.3);
      b=q.x0>=v.x0&&q.y0>=v.y0&&q.x1<=v.x1&&q.y1<=v.y1?viewBoxNow:{x0:Math.min(b.x0,v.x0),y0:Math.min(b.y0,v.y0),x1:Math.max(b.x1,v.x1),y1:Math.max(b.y1,v.y1)};
    }
    else if(b.x1-b.x0<viewMin()){const m=(b.x0+b.x1)/2,w=viewMin()/2;b.x0=m-w;b.x1=m+w;}
  }
  viewBoxNow=b;viewComps=state.comps.slice();
  svg.setAttribute('viewBox',[b.x0,b.y0,b.x1-b.x0,b.y1-b.y0].map(Math.round).join(' '));
  drawPaper(b);
}
(function(){const draw=render;render=function(){draw();fitView();};})();
window.addEventListener('pointerup',()=>setTimeout(fitView,0));
fitView();

/* keep the 3D workbench canvas the size of its box */
if(window.ResizeObserver&&$('canvasWrap')){
  new ResizeObserver(()=>{if(typeof currentViewMode!=='undefined'&&currentViewMode==='3d'&&typeof workbenchReady!=='undefined'&&workbenchReady)onResize3D();}).observe($('canvasWrap'));
}
"""
