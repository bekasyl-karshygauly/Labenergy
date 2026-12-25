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
  const b=$('tbFocus');if(b){b.classList.toggle('active',on);b.textContent=on?'⇤ Вернуть панели':'⛶ Больше места';}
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

/* keep the 3D workbench canvas the size of its box */
if(window.ResizeObserver&&$('canvasWrap')){
  new ResizeObserver(()=>{if(typeof currentViewMode!=='undefined'&&currentViewMode==='3d'&&typeof workbenchReady!=='undefined'&&workbenchReady)onResize3D();}).observe($('canvasWrap'));
}
"""
