# -*- coding: utf-8 -*-
"""
Utilities, Library builder, and Export functions (SPICE, JSON, PDF, PNG, SVG)
for EnergoLab.
"""

UTILS_EXPORT_JS = r"""
/* ================= UTILS & COMMON ================= */
const $=id=>document.getElementById(id);
const uid=()=>'x'+Math.random().toString(36).slice(2,9);
/* Progress storage. Cookies are blocked for local files (file://) in many browsers and
   throw a SecurityError there, which used to stop the whole app from starting.
   Now: localStorage first, cookie as a fallback, never throws. */
function setCookie(n,v,days=365){
  try{localStorage.setItem(n,String(v));return;}catch(e){}
  try{const d=new Date();d.setTime(d.getTime()+days*864e5);document.cookie=n+'='+encodeURIComponent(v)+';expires='+d.toUTCString()+';path=/;SameSite=Lax';}catch(e){}
}
function getCookie(n){
  try{const v=localStorage.getItem(n);if(v!==null)return v;}catch(e){}
  try{const m=document.cookie.match(new RegExp('(^| )'+n+'=([^;]+)'));return m?decodeURIComponent(m[2]):null;}catch(e){return null;}
}
let toastT;function toast(m){const t=$('toast');t.textContent=m;t.classList.add('show');clearTimeout(toastT);toastT=setTimeout(()=>t.classList.remove('show'),2400);}
function fmt(x){if(!isFinite(x))return '∞';const a=Math.abs(x);if(a>=100)return x.toFixed(1);if(a>=1)return x.toFixed(2);return x.toFixed(3);}

/* ================= LIBRARY ================= */
function buildLib(){
  let html='';
  for(const cat in CATS){
    html+=`<div class="lib-cat">${CATS[cat]}</div><div class="lib-grid">`;
    for(const type in DEFS){
      const d=DEFS[type];if(d.cat!==cat)continue;
      const dummy={id:0,type,props:{...(d.props||{})},on:false,label:'',tripped:false,blown:false};
      html+=`<button class="lib-item" data-type="${type}" onclick="pickPlace('${type}')">
        <svg viewBox="-4 -4 ${d.w+8} ${d.h+8}">${d.draw(dummy,{})}</svg><span>${d.name}</span></button>`;
    }
    html+='</div>';
  }
  $('lib').innerHTML=html;
}

function pickPlace(type){
  state.mode='place';state.placeType=type;state.wireStart=null;
  document.body.className='place-mode';syncToolbar();
  document.querySelectorAll('.lib-item').forEach(b=>b.classList.toggle('active',b.dataset.type===type));
}
function syncToolbar(){
  ['select','wire','delete'].forEach(m=>{
    const el=$('tb-'+m);if(el)el.classList.toggle('active',state.mode===m);
  });
}
function setMode(m){
  state.mode=m;state.placeType=null;state.wireStart=null;
  document.body.className=m==='wire'?'wire-mode':m==='delete'?'del-mode':'';
  document.querySelectorAll('.lib-item').forEach(b=>b.classList.remove('active'));
  syncToolbar();render();
}

/* ================= SAVE/LOAD ================= */
function saveCircuit(){
  try{localStorage.setItem('energolab_circuit',JSON.stringify({comps:state.comps,wires:state.wires}));}catch(e){}
}
function loadCircuit(){
  try{
    const d=JSON.parse(localStorage.getItem('energolab_circuit'));
    if(d&&Array.isArray(d.comps)&&d.comps.length){state.comps=d.comps;state.wires=d.wires||[];relabel();return true;}
  }catch(e){}
  return false;
}

/* ================= EXPORT MENU ================= */
function toggleExportMenu(e){e.stopPropagation();$('exportMenu').classList.toggle('open');}
function closeExportMenu(){$('exportMenu').classList.remove('open');}
document.addEventListener('click',e=>{if(!e.target.closest('.export-wrap'))closeExportMenu();});
function downloadBlob(blob,name){
  const url=URL.createObjectURL(blob);const a=document.createElement('a');
  a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
}

function exportJSON(){
  if(!state.comps.length){toast('Схема пуста');return;}
  const data={app:'EnergoLab',version:3,date:new Date().toISOString(),comps:state.comps,wires:state.wires};
  downloadBlob(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}),'energolab_scheme.json');
  toast('💾 Проект сохранён в .json');closeExportMenu();
}
function importProject(input){
  const file=input.files[0];if(!file)return;
  const rd=new FileReader();
  rd.onload=e=>{
    try{
      const d=JSON.parse(e.target.result);
      if(d&&Array.isArray(d.comps)){
        powerOff();state.comps=d.comps;state.wires=Array.isArray(d.wires)?d.wires:[];
        state.selected=null;relabel();saveCircuit();render();
        if(currentViewMode==='3d')update3DWorkbench();
        toast('📂 Проект загружен ✓');
      }else toast('⚠️ Файл неверного формата');
    }catch(err){toast('⚠️ Ошибка чтения файла');}
  };
  rd.readAsText(file);input.value='';closeExportMenu();
}

function exportSPICE(){
  if(!state.comps.length){toast('Схема пуста');return;}
  const parent={},K=(c,t)=>c+':'+t;
  function find(k){if(!(k in parent))parent[k]=k;let r=k;while(parent[r]!==r)r=parent[r];let cur=k;while(parent[cur]!==r){const nx=parent[cur];parent[cur]=r;cur=nx;}return r;}
  function uni(a,b){a=find(a);b=find(b);if(a!==b)parent[a]=b;}

  state.comps.forEach(c=>DEFS[c.type].terms.forEach((_,i)=>find(K(c.id,i))));
  state.wires.forEach(w=>uni(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));
  state.comps.forEach(c=>{
    if((c.type==='switch'||c.type==='button')&&c.on)uni(K(c.id,0),K(c.id,1));
    if(c.type==='fuse'&&!c.blown)uni(K(c.id,0),K(c.id,1));
    if(c.type==='breaker'&&c.on&&!c.tripped)uni(K(c.id,0),K(c.id,1));
    if(c.type==='pe_bus'){uni(K(c.id,0),K(c.id,1));uni(K(c.id,1),K(c.id,2));}
  });

  // Map PE Ground node directly to SPICE node 0!
  const nodeMap={};let n=1;
  const groundComps=state.comps.filter(c=>c.type==='ground'||c.type==='pe_bus');
  if(groundComps.length>0){
    const gRoot=find(K(groundComps[0].id,0));
    nodeMap[gRoot]=0;
  }
  const node=k=>{
    const r=find(k);
    if(!(r in nodeMap))nodeMap[r]=n++;
    return nodeMap[r];
  };

  const lines=['* ============================================','* Экспорт из Labenergy (SPICE netlist)',
    '* Совместимо: Multisim / LTspice / Proteus','* Узел 0 — Заземление (PE / Ground)',
    '* ============================================'];
  const cnt={};const nm=p=>{cnt[p]=(cnt[p]||0)+1;return p+cnt[p];};
  let hasDiode=false;

  state.comps.forEach(c=>{
    const n0=node(K(c.id,0)),n1=node(K(c.id,1));
    switch(c.type){
      case 'battery':lines.push(nm('V')+' '+n1+' '+n0+' DC '+c.props.V);break;
      case 'acsource':lines.push(nm('V')+' '+n1+' '+n0+' SIN(0 '+c.props.E+' '+c.props.f+')');break;
      case 'lamp':lines.push(nm('R')+' '+n0+' '+n1+' '+c.props.R+' ; лампа '+c.label);break;
      case 'motor':lines.push(nm('R')+' '+n0+' '+n1+' '+c.props.R+' ; двигатель '+c.label);break;
      case 'resistor':lines.push(nm('R')+' '+n0+' '+n1+' '+c.props.R);break;
      case 'capacitor':lines.push(nm('C')+' '+n0+' '+n1+' '+c.props.C+'u');break;
      case 'inductor':lines.push(nm('L')+' '+n0+' '+n1+' '+(c.props.L/1000));break;
      case 'diode':case 'led':lines.push(nm('D')+' '+n0+' '+n1+' DMOD');hasDiode=true;break;
      case 'ground':lines.push('* Заземление '+c.label+' подключено к узлу '+n0+' (PE 0 В)');break;
      case 'ammeter':lines.push(nm('R')+' '+n0+' '+n1+' 0.01 ; амперметр '+c.label);break;
      case 'voltmeter':lines.push(nm('R')+' '+n0+' '+n1+' 100k ; вольтметр '+c.label);break;
    }
  });
  if(hasDiode)lines.push('.model DMOD D(Is=1e-14 N=1)');
  lines.push('.tran 1m 200m');lines.push('.end');
  downloadBlob(new Blob([lines.join('\n')],{type:'text/plain'}),'energolab_scheme.cir');
  toast('⚙️ SPICE-файл сохранён — открой в Multisim / LTspice');closeExportMenu();
}

function prepareSvgForExport(){
  const clone=svg.cloneNode(true);
  // a saved picture has no stylesheet of the page: write the computed look into every element
  const A=svg.querySelectorAll('*'),B=clone.querySelectorAll('*');
  A.forEach((a,i)=>{
    const c=getComputedStyle(a),t=['text','tspan'].includes(a.tagName);
    const P=['fill','fill-opacity','stroke','stroke-width','stroke-opacity','stroke-dasharray','stroke-linecap','stroke-linejoin','opacity','display','visibility'].concat(t?['font-family','font-size','font-weight','text-anchor','dominant-baseline','paint-order','letter-spacing']:[]);
    P.forEach(p=>{const v=c.getPropertyValue(p);if(v)B[i].style.setProperty(p,v);});
  });
  clone.querySelectorAll('.term,.selbox').forEach(t=>t.remove());
  const g=clone.querySelector('#ghostG');if(g)g.innerHTML='';
  const hint=clone.querySelector('#canvasHint');if(hint)hint.style.display='none';
  clone.setAttribute('width','1400');clone.setAttribute('height','760');
  clone.setAttribute('xmlns','http://www.w3.org/2000/svg');
  return clone;
}

function exportPDFPrint(){
  if(!state.comps.length){toast('Схема пуста');return;}
  const clone=prepareSvgForExport();
  const svgStr=new XMLSerializer().serializeToString(clone);
  const w=window.open('','_blank');if(!w){toast('⚠️ Разреши всплывающие окна');return;}
  w.document.write(`<!DOCTYPE html><html><head><title>Labenergy — схема</title><style>
    body{margin:0;padding:24px;font-family:Arial,sans-serif;background:#fff;color:#111}
    svg{width:100%;height:auto;display:block}
  </style></head><body><h2>⚡ Labenergy — схема</h2>${svgStr}</body></html>`);
  w.document.close();w.focus();
  setTimeout(()=>{w.print();},400);closeExportMenu();
}

/* the scheme as a picture: the PNG export and the PDF page use the same one */
function schemeCanvas(){
  const str=new XMLSerializer().serializeToString(prepareSvgForExport());
  return new Promise((ok,no)=>{
    const img=new Image();img.onerror=no;
    img.onload=()=>{
      const cv=document.createElement('canvas');cv.width=2800;cv.height=1520;
      const ctx=cv.getContext('2d');ctx.fillStyle='#0d1526';ctx.fillRect(0,0,cv.width,cv.height);
      ctx.drawImage(img,0,0,cv.width,cv.height);ok(cv);
    };
    img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(str);
  });
}

async function exportPDFFile(){
  if(!state.comps.length){toast('Схема пуста');return;}
  if(!window.jspdf){exportPDFPrint();return;}
  try{
    const {jsPDF}=window.jspdf;
    const doc=new jsPDF({orientation:'landscape',unit:'mm',format:'a4'});
    doc.text('Labenergy',10,17);
    const cv=await schemeCanvas();
    doc.addImage(cv.toDataURL('image/jpeg',0.92),'JPEG',10,25,277,277*cv.height/cv.width);
    doc.save('energolab_scheme.pdf');
    toast('📥 PDF скачан');
  }catch(err){toast('⚠️ Используй «PDF через печать»');}
  closeExportMenu();
}

function exportPNG(){
  if(!state.comps.length){toast('Схема пуста');return;}
  schemeCanvas().then(cv=>cv.toBlob(b=>{downloadBlob(b,'energolab_scheme.png');toast('🖼 PNG скачан');},'image/png'));
  closeExportMenu();
}

function exportSVG(){
  if(!state.comps.length){toast('Схема пуста');return;}
  const str='<?xml version="1.0" encoding="UTF-8"?>\n'+new XMLSerializer().serializeToString(prepareSvgForExport());
  downloadBlob(new Blob([str],{type:'image/svg+xml'}),'energolab_scheme.svg');
  toast('🎨 Вектор .svg скачан');closeExportMenu();
}
"""
