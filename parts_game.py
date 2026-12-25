# -*- coding: utf-8 -*-
"""
The workshop wall: the builder draws real parts (pictures from parts_pics.py) on shelves
and rails, joins them with thick cables and keeps the circuit symbols as a second view.
Wiring, routing and simulation stay in the other modules; here is only what is seen.
"""

GAME_JS = r"""
/* ================= THE WALL: REAL PARTS INSTEAD OF SYMBOLS ================= */
const SHORT_NAME={battery:'Батарея',acsource:'Генератор',mains:'Ввод 230 В',mains3:'Ввод 400 В',lamp:'Лампа',motor:'Двигатель',resistor:'Резистор',
  switch:'Рубильник',button:'ПУСК',button_nc:'СТОП',breaker:'Автомат',fuse:'Плавкий',relay:'Реле',contactor:'Пускатель',thermal:'Тепловое реле',
  ground:'Земля PE',pe_bus:'Шина PE',ammeter:'Амперметр',voltmeter:'Вольтметр',scope:'Осциллограф',diode:'Диод',led:'Светодиод',capacitor:'Конденсатор',
  inductor:'Катушка',switch2:'Проходной',rcd:'УЗО',socket:'Розетка',wallswitch:'Выключатель',wago:'WAGO',meter:'Счётчик',human:'Человек',
  breaker3:'Автомат 3P',thermal3:'Тепловое 3 ф',motor3:'Двигатель 3 ф'};
const CAT_SHORT={power:'Источники',load:'Нагрузка',control:'Пуск и защита',measure:'Приборы',radio:'Радио',home:'Дом 230 В',three:'Три фазы'};
/* how a part is held on the wall: a shelf (default), a DIN rail, right on the wall, or with its plate at the side */
const MOUNT={breaker:'rail',rcd:'rail',meter:'rail',thermal:'rail',breaker3:'rail',contactor:'side',thermal3:'side',motor3:'side',
  socket:'wall',switch2:'wall',wallswitch:'wall',mains:'wall',mains3:'wall',ammeter:'wall',voltmeter:'wall',button:'wall',button_nc:'wall',pe_bus:'wall',wago:'wall',ground:'wall'};
const TERM_TAG={battery:['−','+'],acsource:['N','L'],relay:['85','86','30','87'],contactor:['A1','A2','1L1','2T1','13','14','3L2','4T2','21','22','5L3','6T3'],
  scope:['сигнал','земля'],diode:['анод','катод'],led:['анод','катод'],capacitor:['+','−'],switch2:['общий','1','2'],mains:['L','N','PE'],mains3:['L1','L2','L3','N','PE'],
  rcd:['L','N','L','N'],thermal:['1','2','95','96'],socket:['L','N','PE'],breaker3:['1','3','5','2','4','6'],thermal3:['1','3','5','2','4','6','95','96'],
  motor3:['U1','V1','W1','U2','V2','W2','PE'],human:['рука','ноги'],ground:['PE']};
/* the same two leads whichever way the part is turned: each takes the nearer screw */
const FREE_WAY=new Set(['lamp','motor','resistor','switch','button','button_nc','fuse','inductor','ammeter','voltmeter','wallswitch','meter']);
const CABLE={plus:['#de2b22','#8d160f'],minus:['#1f5fd6','#123a82'],L1:['#8e5226','#50290f'],L2:['#2b2f34','#0a0c0e'],L3:['#a7b0b7','#666e75'],
  N:['#3b86ef','#184b96'],PE:['#2f9e44','#1a5c27'],'':['#f4f1e8','#a7a294']};
const comma=v=>String(v).replace('.',',');

/* which of the pictures shows the present state */
const PIC_ALT={
  lamp:(c,s)=>s.lit&&s.lit.has(c.id)?'on':'',led:(c,s)=>!c.blown&&s.diodesOn&&s.diodesOn.has(c.id)?'on':'',relay:(c,s)=>s.relays&&s.relays[c.id]?'on':'',
  switch:c=>c.on?'on':'',button:c=>c.on?'on':'',button_nc:c=>c.on?'on':'',switch2:c=>c.on?'on':'',wallswitch:c=>c.on?'on':'',
  breaker:c=>c.on&&!c.tripped?'on':'',breaker3:c=>c.on&&!c.tripped?'on':'',rcd:c=>c.on&&!c.tripped?'on':'',fuse:c=>c.blown?'blown':''
};
const PIC_STATES={};Object.keys(PIC_SRC).forEach(k=>{const [t,s]=k.split('-');(PIC_STATES[t]=PIC_STATES[t]||[]).push(s||'');});

/* the bench at the bottom of the room: whatever stands lower than its edge stands on it */
const BENCH_Y=600;
let gameView=(()=>{try{return localStorage.getItem('el_view')==='scheme'?'scheme':'parts';}catch(e){return'parts';}})();

/* the pictures live once in the page, every part on the wall refers to them */
$('picDefs').innerHTML=Object.keys(PIC_SRC).map(k=>{const p=PIC_INFO[k.split('-')[0]];return `<image id="pc-${k}" href="${PIC_SRC[k]}" width="${p.w}" height="${p.h}"/>`;}).join('')
  +`<radialGradient id="glowLamp"><stop offset="0" stop-color="#ffffd0" stop-opacity=".95"/><stop offset=".3" stop-color="#eef98a" stop-opacity=".62"/><stop offset=".68" stop-color="#d9ef6a" stop-opacity=".2"/><stop offset="1" stop-color="#d9ef6a" stop-opacity="0"/></radialGradient>
  <radialGradient id="glowRed"><stop offset="0" stop-color="#ffb59a" stop-opacity=".95"/><stop offset=".4" stop-color="#ff5a3c" stop-opacity=".45"/><stop offset="1" stop-color="#ff5a3c" stop-opacity="0"/></radialGradient>
  <linearGradient id="gWood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e2ab6c"/><stop offset=".22" stop-color="#d39652"/><stop offset="1" stop-color="#bd7c3b"/></linearGradient>
  <linearGradient id="gRail" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1f4f5"/><stop offset=".5" stop-color="#b9c2c6"/><stop offset="1" stop-color="#8b969b"/></linearGradient>`;

/* ---------- geometry: everything in the coordinates of the part ---------- */
function partRect(c){const d=DEFS[c.type],p=PIC_INFO[c.type],a=p.at||[d.w/2,d.h/2];return{x:a[0]-p.w/2,y:a[1]-p.h/2,w:p.w,h:p.h};}
function termLocal(c,i){const g=termGlobal(c,i);return{x:g.x-c.x,y:g.y-c.y};}
function partPosts(c){
  const p=PIC_INFO[c.type],r=partRect(c),out=p.p.map((q,i)=>({x:r.x+q[0],y:r.y+q[1],d:p.d[i]}));
  if(c.rot&&out.length===2&&FREE_WAY.has(c.type)){
    const a=termLocal(c,0),b=termLocal(c,1),D=(t,q)=>Math.hypot(t.x-q.x,t.y-q.y);
    if(D(a,out[1])+D(b,out[0])<D(a,out[0])+D(b,out[1]))out.reverse();
  }
  return out;
}
/* the whole place a part takes on the wall, with its plate and the loops of cable above it */
function partBounds(c){
  const d=DEFS[c.type],r=partRect(c),turned=(c.rot||0)%180!==0,w=turned?d.h:d.w,h=turned?d.w:d.h,cx=d.w/2,cy=d.h/2;
  const up=PIC_INFO[c.type].d.includes('o')?18:0,down=MOUNT[c.type]==='side'?0:31;
  return[c.x+Math.min(cx-w/2,r.x),c.y+Math.min(cy-h/2,r.y-up),c.x+Math.max(cx+w/2,r.x+r.w),c.y+Math.max(cy+h/2,r.y+r.h+down)];
}
const schemeBox=routeBox;
routeBox=c=>{if(gameView!=='parts'){const q=schemeBox(c);if(!DEFS[c.type].terms.some(t=>t.y>=DEFS[c.type].h))q[3]+=22;return q;}   // the letters under a symbol
  const b=partBounds(c);return[b[0]+3,b[1]+3,b[2]-3,b[3]-3];};
routeTag=()=>gameView;
routeField=()=>gameView==='parts'?[-80,-80,1480,860]:[4,4,1396,716];
/* a loaded scheme is moved down until its lowest parts stand on the bench */
function toBench(){
  if(!state.comps.length)return;
  const low=Math.max(...state.comps.map(c=>{const r=partRect(c);return c.y+r.y+r.h;})),room=Math.min(...state.comps.map(c=>720-DEFS[c.type].h-c.y));
  const d=Math.floor(Math.min(BENCH_Y+44-low,room)/13)*13;
  if(d>0)state.comps.forEach(c=>c.y+=d);
  viewComps=[];   // look at the new scheme afresh
}

/* right angles become the bends of a real cable */
function softPath(path,R){
  const p=path.slice(1).split(' L').map(s=>s.trim().split(' ').map(Number)).filter((a,i,l)=>!i||Math.abs(a[0]-l[i-1][0])+Math.abs(a[1]-l[i-1][1])>.4);
  const f=v=>v.toFixed(1);
  if(p.length<2)return path;
  let out=`M${f(p[0][0])} ${f(p[0][1])}`;
  for(let i=1;i<p.length-1;i++){
    const [ax,ay]=p[i-1],[x,y]=p[i],[bx,by]=p[i+1],la=Math.hypot(ax-x,ay-y),lb=Math.hypot(bx-x,by-y);
    const r=Math.min(R,(i===1?la-2:la/2),(i===p.length-2?lb-2:lb/2));
    if(Math.abs((x-ax)*(by-y)-(y-ay)*(bx-x))<1||r<1){out+=` L${f(x)} ${f(y)}`;continue;}
    out+=` L${f(x+(ax-x)/la*r)} ${f(y+(ay-y)/la*r)} Q${f(x)} ${f(y)} ${f(x+(bx-x)/lb*r)} ${f(y+(by-y)/lb*r)}`;
  }
  const e=p[p.length-1];return out+` L${f(e[0])} ${f(e[1])}`;
}
const SIDE={u:[0,-1],d:[0,1],l:[-1,0],r:[1,0]};
/* the last stretch of a cable: from the terminal at the edge of the part to the screw itself */
function leadPath(c,i,q){
  const t=termLocal(c,i),n=termDir(c,i),f=v=>v.toFixed(1),low=q.d.toLowerCase(),k=SIDE[low];
  const far=Math.hypot(q.x-t.x,q.y-t.y),a=Math.min(20,far*.45),b=Math.min(34,far*.55),s=`M${f(t.x)} ${f(t.y)} C${f(t.x-n[0]*a)} ${f(t.y-n[1]*a)}`;
  if(!k){   // «o»: up behind the case, a loop over its edge and down into the clamp
    const x=q.x-11,y=q.y-10;
    return{back:`${s} ${f(x)} ${f(y+40)} ${f(x)} ${f(y)}`,front:`M${f(x)} ${f(y)} C${f(x)} ${f(y-14)} ${f(q.x)} ${f(y-14)} ${f(q.x)} ${f(q.y)}`};
  }
  const d=`${s} ${f(q.x+k[0]*b)} ${f(q.y+k[1]*b)} ${f(q.x)} ${f(q.y)}`;
  return q.d===low?{front:d}:{back:d};
}
function cableHTML(d,role,o){
  o=o||{};const k=CABLE[role]||CABLE[''],mv=o.flow?`<path class="cb-f${o.flow===2?' ac':(o.flow<0?' rev':'')}" d="${d}"/>`:'';
  return `<g class="cable" style="--c:${k[0]};--e:${k[1]}"><path class="cb-s" d="${d}"/><path class="cb-e" d="${d}"/><path class="cb-c" d="${d}"/>${role==='PE'?`<path class="cb-y" d="${d}"/>`:''}<path class="cb-h" d="${d}"/>${mv}${o.id?`<path class="wire cb-hit" data-wid="${o.id}" d="${d}"/>`:''}</g>`;
}
/* which way the current runs in every wire: away from the plus, towards the minus; 2 means alternating */
function flowDirs(){
  const out={};if(!simOut||!simOut.flowing)return out;
  if(!state.comps.some(c=>c.type==='battery')||state.comps.some(c=>['mains','mains3','acsource'].includes(c.type))){state.wires.forEach(w=>out[w.id]=2);return out;}
  const K=(c,t)=>c+'#'+t,near={},dist={},q=[],link=(a,b)=>{(near[a]=near[a]||[]).push(b);(near[b]=near[b]||[]).push(a);};
  state.wires.forEach(w=>link(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));
  state.comps.forEach(c=>{
    if(c.type==='battery'){dist[K(c.id,1)]=0;q.push(K(c.id,1));return;}
    if(['voltmeter','scope'].includes(c.type))return;
    (PASS_PAIRS[c.type]||(DEFS[c.type].terms.length===2?[[0,1]]:[])).concat(c.type==='relay'?[[0,1]]:[]).forEach(p=>link(K(c.id,p[0]),K(c.id,p[1])));
  });
  for(let i=0;i<q.length;i++)(near[q[i]]||[]).forEach(n=>{if(dist[n]===undefined){dist[n]=dist[q[i]]+1;q.push(n);}});
  state.wires.forEach(w=>{const a=dist[K(w.a.c,w.a.t)],b=dist[K(w.b.c,w.b.t)];out[w.id]=a!==undefined&&b!==undefined&&a>b?-1:1;});
  return out;
}

/* ---------- what is written on a part and drawn over its picture ---------- */
function plateText(c,s){
  const p=c.props||{},t=c.type,v=comma;
  if(c.blown)return[t==='fuse'?'перегорел':'сгорел',1];
  if(c.tripped)return['сработал'+(t==='rcd'||t.startsWith('thermal')?'о':''),1];
  if(t==='ammeter')return[s.readA&&s.readA[c.id]!==undefined?v(s.readA[c.id])+' А':'',0];
  if(t==='voltmeter')return[s.readV&&s.readV[c.id]!==undefined?v(s.readV[c.id])+' В':'',0];
  if(t==='motor3'){const m=s.motor3&&s.motor3[c.id];if(m&&(m.st==='locked'||m.st==='sph'))return['гудит',1];return[v(p.P)+' кВт',0];}
  if(t==='mains3'&&+p.lost)return['обрыв L'+p.lost,1];
  if(t==='socket')return p.fault?['пробой',1]:[Math.round(52900/(p.R||529))+' Вт',0];
  if(t==='human'){const i=s.humanI&&s.humanI[c.id];return i>0.0005?[Math.round(i*1000)+' мА',i>0.01?1:0]:['',0];}
  const u={battery:['V',' В'],acsource:['E',' В'],lamp:['R',' Ом'],motor:['R',' Ом'],resistor:['R',' Ом'],breaker:['In',' А'],breaker3:['In',' А'],fuse:['In',' А'],
    contactor:['U',' В'],thermal:['Iset',' А'],thermal3:['Iset',' А'],rcd:['Idn',' мА'],capacitor:['C',' мкФ'],inductor:['L',' мГн']}[t];
  return[u&&p[u[0]]!==undefined?v(p[u[0]])+u[1]:'',0];
}
const mx=(t,n)=>`matrix(${PIC_INFO[t].m[n].join(' ')})`;
const onPlane=(t,n,size,txt,o)=>`<text class="on-part" transform="${mx(t,n)} ${o&&o.turn?'rotate(-90)':''} scale(${size/10})" y="${3.6+(o&&o.dy||0)}" font-size="10" text-anchor="middle" fill="${o&&o.fill||'#14202b'}">${txt}</text>`;
function dialMax(c,v,isA){const L=isA?[1,5,10,50,100,500]:[5,50,500];return L.find(m=>m>=v*1.02&&(isA?m>=5||v>0:m>=50||v>0))||L[L.length-1];}
function overlay(c,s){
  const t=c.type,p=c.props||{},m=PIC_INFO[t].m||{};let h='';
  if(t==='battery')h=onPlane(t,'label',.86,comma(p.V)+' В',{fill:'#fff'});
  else if(t==='breaker')h=onPlane(t,'label',.42,'C'+(p.In||16));
  else if(t==='breaker3')h=[0,1,2].map(i=>onPlane(t,'label'+i,.42,'C'+(p.In||16))).join('');
  else if(t==='rcd')h=onPlane(t,'label',.42,(p.Idn||30)+' мА');
  else if(t==='capacitor')h=onPlane(t,'label',.42,p.C+' мкФ',{fill:'#fff',turn:1});
  else if(t==='meter')h=onPlane(t,'lcd',.62,((s.readP||{})[c.id]||0)+' Вт',{fill:'#1f2a16'});
  else if(t==='resistor'){const b=resistorBands(+p.R||100),hex=n=>'#'+n.toString(16).padStart(6,'0');
    h=PIC_INFO.resistor.bands.map((q,i)=>`<polygon points="${q}" fill="${i===3?'#c99a2e':(i===2&&b[2]<0?(b[2]===-1?'#c99a2e':'#b9bcc0'):hex(RES_COLORS[b[i]]))}"/>`).join('');}
  else if(t==='ammeter'||t==='voltmeter'){
    const isA=t==='ammeter',v=+((isA?s.readA:s.readV)||{})[c.id]||0,net=state.comps.some(x=>x.type==='mains'||x.type==='mains3');
    const max=v?dialMax(c,v,isA):(isA?5:(net?500:50)),f=Math.min(1.04,v/max),a=-.87+1.74*f;
    h=`<g transform="${mx(t,'needle')}">${[0,1,2,3,4,5].map(i=>{const q=-.87+1.74*i/5;return `<text class="on-part" transform="translate(${(Math.sin(q)*2.2).toFixed(2)} ${(-Math.cos(q)*2.2).toFixed(2)}) scale(.028)" y="3.6" font-size="10" text-anchor="middle" fill="#1b2730">${comma(max*i/5)}</text>`;}).join('')}
      <g class="needle" style="transform:rotate(${(a*57.2958).toFixed(1)}deg)"><path d="M-.045 .3L-.03 -2.15L.03 -2.15L.045 .3Z" fill="#d3261c"/></g><circle r=".13" fill="#15181c"/></g>`;}
  else if(t==='scope'){
    const tr=/<path d="([^"]+)" stroke="#34d399"/.exec(DEFS.scope.draw(c,s));
    if(tr&&s.scopeData&&s.scopeData[c.id])h=`<g transform="${mx(t,'screen')} scale(.0403 .0432) translate(-55 -32)"><path d="${tr[1]}" fill="none" stroke="#5dff9b" stroke-width="2.4" stroke-linejoin="round"/></g>`;}
  else if(t==='contactor'&&s.relays&&s.relays[c.id])h=`<g transform="${mx(t,'flag')}"><rect x="-.46" y="-.29" width=".92" height=".58" rx=".08" fill="#ff8a1f"/></g>`;
  if(m.fan){
    const run=s.motors&&s.motors.has(c.id),dir=s.motorDir&&s.motorDir[c.id],blade='M0 0C.5 -.12 .62 -.86 .2 -1.12C-.14 -1.12 -.2 -.5 0 0Z';
    h+=`<g transform="${mx(t,'fan')}"><g class="fan${run?' run':''}${dir<0?' rev':''}">${[0,90,180,270].map(a=>`<path d="${blade}" transform="rotate(${a})" fill="#ffc52e" stroke="#7a4b00" stroke-width=".07"/>`).join('')}</g><circle r=".2" fill="#e8edef" stroke="#55636b" stroke-width=".06"/></g>`;
  }
  return h;
}
const canClick=c=>['switch','wallswitch','switch2','breaker','breaker3','rcd','button','button_nc'].includes(c.type)||c.blown||c.tripped;

function partLayers(c,s,ends){
  const r=partRect(c),posts=partPosts(c),sel=state.selected===c.id&&!state.drag,bottom=r.y+r.h,stands=c.y+bottom>BENCH_Y+8,kind=stands&&MOUNT[c.type]!=='side'?'bench':(MOUNT[c.type]||'shelf'),cx=r.x+r.w/2;
  let back='',front='';
  if(sel){const b=partBounds(c);back+=`<rect class="selbox" x="${b[0]-c.x-8}" y="${b[1]-c.y-6}" width="${b[2]-b[0]+16}" height="${b[3]-b[1]+12}" rx="14"/>`;}
  const d=DEFS[c.type];back+=`<rect class="p-area" x="${Math.min(0,r.x)}" y="${Math.min(0,r.y)}" width="${Math.max(d.w,r.w)}" height="${Math.max(d.h,r.h)}"/>`;
  // light
  if(c.type==='lamp'&&PIC_ALT.lamp(c,s)){const b=(s.bright&&s.bright[c.id])||.6;back+=`<circle class="glow" cx="${cx}" cy="${r.y+34}" r="${110+50*b}" fill="url(#glowLamp)" style="opacity:${(.45+.55*Math.min(1,b)).toFixed(2)}"/>`;}
  if(c.type==='led'&&PIC_ALT.led(c,s))back+=`<circle class="glow" cx="${cx}" cy="${r.y+26}" r="70" fill="url(#glowRed)"/>`;
  // support and name plate
  if(stands)back+=`<ellipse class="p-shadow" cx="${cx}" cy="${bottom-9}" rx="${r.w*.56}" ry="11"/>`;
  const [val,bad]=plateText(c,s),name=c.label||'',wide=name.length*8.6+(val?val.length*7.3+7:0)+20;
  const words=(x,y,cls)=>`<text class="plate-t ${cls||''}" x="${x}" y="${y}" text-anchor="middle"><tspan class="plate-n">${name}</tspan>${val?`<tspan dx="6">${val}</tspan>`:''}</text>`;
  if(kind==='shelf'){const w=Math.max(wide+10,r.w+16),x=cx-w/2;
    back+=`<g class="shelf${bad?' bad':''}"><rect class="sh-drop" x="${x+3}" y="${bottom+1}" width="${w}" height="21" rx="6"/><rect class="sh-top" x="${x}" y="${bottom-6}" width="${w}" height="24" rx="6"/><rect class="sh-lip" x="${x}" y="${bottom-1}" width="${w}" height="19" rx="6"/>${words(cx,bottom+13)}</g>`;
  }else if(kind==='side'){
    front+=`<g class="tagp${bad?' bad':''}"><rect x="-6" y="${c.type==='contactor'?41:(c.type==='motor3'?32:34)}" width="50" height="${val?31:20}" rx="5"/><text class="plate-t" x="19" y="${c.type==='contactor'?54:(c.type==='motor3'?45:47)}" text-anchor="middle"><tspan class="plate-n">${name}</tspan></text>${val?`<text class="plate-t sm" x="19" y="${c.type==='contactor'?66.5:(c.type==='motor3'?57.5:59.5)}" text-anchor="middle">${val}</text>`:''}</g>`;
  }else{
    if(kind==='rail')back+=`<g class="rail"><rect class="sh-drop" x="${r.x-20}" y="${r.y+r.h*.5-7}" width="${r.w+40}" height="22" rx="3"/><rect x="${r.x-22}" y="${r.y+r.h*.5-11}" width="${r.w+44}" height="22" rx="3" fill="url(#gRail)"/>${[-15,r.w+5].map(x=>`<rect x="${r.x+x}" y="${r.y+r.h*.5-3}" width="10" height="6" rx="3" fill="#5c676d"/>`).join('')}</g>`;
    front+=`<g class="tagp${bad?' bad':''}"><rect x="${cx-wide/2}" y="${bottom+2}" width="${wide}" height="20" rx="5"/>${words(cx,bottom+16)}</g>`;
  }
  // cables up to the screws
  let leads='',tags='',terms='';
  DEFS[c.type].terms.forEach((_,i)=>{
    const e=ends[c.id+'#'+i],p=leadPath(c,i,posts[i]),t=termLocal(c,i),n=termDir(c,i),hl=state.wireStart&&state.wireStart.c===c.id&&state.wireStart.t===i;
    if(e){const o={flow:e.flow};if(p.back)back+=cableHTML(p.back,e.role,o);if(p.front)leads+=cableHTML(p.front,e.role,o);}
    else{if(p.back)back+=`<path class="stub" d="${p.back}"/>`;if(p.front)leads+=`<path class="stub" d="${p.front}"/>`;}
    const tag=(TERM_TAG[c.type]||[])[i];
    if(tag){const [x,y,an]=n[0]<0?[t.x-5,t.y-10,'end']:(n[0]>0?[t.x+5,t.y-10,'start']:(n[1]<0?[t.x+9,t.y-5,'start']:[t.x+9,t.y+13,'start']));tags+=`<text class="t-tag" x="${x}" y="${y}" text-anchor="${an}">${tag}</text>`;}
    if(e&&e.n>1)leads+=`<circle class="joint" cx="${t.x}" cy="${t.y}" r="6.5" style="--c:${(CABLE[e.role]||CABLE[''])[1]}"/>`;
    terms+=`<g class="term ${e?'used':'free'}${hl?' term-hl':''}" data-id="${c.id}" data-t="${i}" transform="translate(${t.x} ${t.y})"><circle class="t-hit" r="14"/><circle class="t-ring" r="7.5"/><circle class="t-core" r="3"/><title>${((d.termsDesc||[])[i])||''}</title></g>`;
  });
  front+=leads+tags+terms;
  if(sel&&canClick(c)&&!state.drag){
    const press=(c.type==='button'||c.type==='button_nc'),fix=c.blown||c.tripped;
    front+=`<g class="act" data-id="${c.id}" transform="translate(${r.x+r.w+2} ${r.y+4})"><circle r="17"/><path d="${fix?'M5.5 -3.500a6.500 6.500 0 1 0 1 5M7 -7.500v4.500h-4.500':(press?'M0 -7v9M-4 -2.500l4 4.500 4-4.500M-6 6.500h12':'M0 -7v6M-4.200 -4.600a6.500 6.500 0 1 0 8.400 0')}"/><title>${fix?'Вернуть в работу':(press?'Нажать':'Переключить')}</title></g>`;
  }
  return{back,over:overlay(c,s),front};
}

/* parts keep their nodes between renders, so pictures do not blink while a part is dragged */
const partNodes=new Map();
function partNode(c){
  let n=partNodes.get(c.id);
  if(n&&n.type===c.type)return n;
  const g=document.createElementNS('http://www.w3.org/2000/svg','g'),r=partRect(c);
  g.setAttribute('class','comp part');g.dataset.id=c.id;
  g.innerHTML=`<g></g><g class="pic" transform="translate(${r.x.toFixed(1)} ${r.y.toFixed(1)})">${PIC_STATES[c.type].map(s=>`<use href="#pc-${c.type}${s?'-'+s:''}" data-s="${s}"/>`).join('')}<g></g></g><g></g>`;
  n={type:c.type,g,back:g.children[0],pic:g.children[1],over:g.children[1].lastElementChild,front:g.children[2],now:{}};
  partNodes.set(c.id,n);return n;
}
const putHTML=(n,k,h)=>{if(n.now[k]!==h){n[k].innerHTML=h;n.now[k]=h;}};
function renderParts(){
  const s=simOut||{},roles=wireRoles(),paths=routeWires(),dirs=flowDirs(),ends={};
  svg.classList.toggle('thin',state.wires.length>16);
  const R=state.wires.length>16?14:34;
  $('wiresG').innerHTML=state.wires.map(w=>{
    if(!paths[w.id])return'';
    const role=roles[w.id]||'',live=simOut&&simOut.flowing&&simOut.liveWires&&simOut.liveWires.has(w.id),flow=live?(dirs[w.id]||0):0;
    [[w.a,1],[w.b,-1]].forEach(([e,k])=>{const id=e.c+'#'+e.t,o=ends[id]=ends[id]||{n:0,role:'',flow:0};o.n++;if(!o.role)o.role=role;if(flow)o.flow=flow===2?2:-flow*k;});
    return cableHTML(softPath(paths[w.id],R),role,{id:w.id,flow});
  }).join('');
  const G=$('compsG'),keep=new Set();
  state.comps.forEach((c,i)=>{
    const n=partNode(c),h=partLayers(c,s,ends),alt=PIC_ALT[c.type]?PIC_ALT[c.type](c,s):'';keep.add(n.g);
    n.g.setAttribute('transform',`translate(${c.x} ${c.y})`);
    n.g.classList.toggle('burnt',!!c.blown&&c.type!=='fuse');n.g.classList.toggle('dragged',!!state.drag&&state.drag.id===c.id);
    putHTML(n,'back',h.back);putHTML(n,'over',h.over);putHTML(n,'front',h.front);
    if(n.alt!==alt){n.alt=alt;[...n.pic.children].forEach(u=>{if(u.dataset.s!==undefined)u.style.opacity=u.dataset.s===alt?1:0;});}
    if(G.children[i]!==n.g)G.insertBefore(n.g,G.children[i]||null);
  });
  [...G.children].forEach(x=>{if(!keep.has(x))x.remove();});
  const ids=new Set(state.comps.map(c=>c.id));[...partNodes.keys()].forEach(k=>{if(!ids.has(k))partNodes.delete(k);});
}
const renderScheme=render;
render=function(){
  svg.classList.toggle('sch',gameView==='scheme');
  if(gameView==='scheme')renderScheme();
  else{renderParts();$('canvasHint').style.display=state.comps.length?'none':'';renderInspector();}
  const c=compById(state.selected);
  document.body.classList.toggle('has-sel',!!c);document.body.classList.toggle('powered',!!simOut);
  libCounts();if(currentViewMode==='3d'&&workbenchReady)highlight3DSelection();
};

/* the circuit diagram is a sheet of paper held on the wall by strips of insulating tape */
function drawPaper(b){
  if(gameView!=='scheme'){if($('paperG').firstChild)$('paperG').innerHTML='';return;}
  const x=b.x0+12,y=b.y0+10,w=b.x1-b.x0-24,h=b.y1-b.y0-20;
  const tape=(cx,cy,a)=>`<g transform="translate(${cx} ${cy}) rotate(${a})"><rect class="tape" x="-36" y="-10" width="72" height="20"/><path class="tape-y" d="M-36 0H36"/></g>`;
  $('paperG').innerHTML=`<rect class="paper-drop" x="${x+5}" y="${y+9}" width="${w}" height="${h}"/><rect class="paper" x="${x}" y="${y}" width="${w}" height="${h}"/>`
    +tape(x+14,y+8,-38)+tape(x+w-14,y+8,38)+tape(x+14,y+h-8,38)+tape(x+w-14,y+h-8,-38);
}

/* ---------- views: parts, symbols, 3D bench ---------- */
function setView(v){
  if(v!=='3d'){gameView=v;lsSet('el_view',v);}
  if(v==='3d'?currentViewMode!=='3d':true)switchView(v==='3d'?'3d':'2d');
  $('btn-view-parts').classList.toggle('active',v==='parts');
  $('btn-view-2d').classList.toggle('active',v==='scheme');
  $('btn-view-3d').classList.toggle('active',v==='3d');
}

/* the screws are on the wall only, so the wire tool leaves the 3D bench */
(function(){const set=setMode;setMode=function(m){if(m==='wire'&&currentViewMode==='3d'){setView('parts');toast('Провод тянут от винта к винту');}set(m);};})();

/* ---------- inventory ---------- */
function buildLib(){
  const cats=Object.keys(CATS);
  $('lib').innerHTML=`<div class="lib-tabs" role="tablist" aria-label="Детали">${cats.map(k=>`<button role="tab" data-cat="${k}" onclick="libTab('${k}')">${CAT_SHORT[k]||CATS[k]}</button>`).join('')}</div><div class="lib-row">`
    +cats.map(k=>`<div class="lib-grid" data-cat="${k}">${Object.keys(DEFS).filter(t=>DEFS[t].cat===k).map(t=>`<button class="lib-item" data-type="${t}" onclick="pickPlace('${t}')" title="${DEFS[t].name}"><img src="${PIC_SRC[t]}" alt="" draggable="false"><span>${SHORT_NAME[t]||DEFS[t].name}</span><b class="cnt" hidden></b></button>`).join('')}</div>`).join('')+'</div>';
  const row=libRow();
  row.addEventListener('scroll',()=>{if(performance.now()>libHold)markTab(libSpy());},{passive:true});
  row.addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){row.scrollLeft+=e.deltaY;e.preventDefault();}},{passive:false});
  libTab(cats.includes(lsGet('el_cat'))?lsGet('el_cat'):cats[0],true);
}
/* one long shelf of parts: a tab moves it to its group, moving it by hand changes the tab */
const libRow=()=>document.querySelector('.lib-row');
let libHold=0;
function markTab(k){document.querySelectorAll('.lib-tabs button').forEach(b=>b.setAttribute('aria-selected',b.dataset.cat===k));lsSet('el_cat',k);}
function libSpy(){
  const row=libRow(),g=[...row.children];
  if(row.scrollLeft>=row.scrollWidth-row.clientWidth-2)return g[g.length-1].dataset.cat;
  return g.filter(x=>x.offsetLeft-row.offsetLeft<=row.scrollLeft+90).pop().dataset.cat;
}
function libTab(k,quiet){
  if(state.selected){state.selected=null;render();}
  const row=libRow(),g=row.querySelector(`[data-cat="${k}"]`);
  libHold=performance.now()+(quiet?100:700);markTab(k);
  row.scrollTo({left:g.offsetLeft-row.offsetLeft,behavior:quiet?'auto':'smooth'});
}
function libCounts(){
  const n={};state.comps.forEach(c=>n[c.type]=(n[c.type]||0)+1);
  document.querySelectorAll('.lib-item').forEach(b=>{const e=b.lastElementChild,k=n[b.dataset.type]||0;if(e.hidden!==!k)e.hidden=!k;if(k&&e.textContent!==String(k))e.textContent=k;});
}
/* a part can be dragged from the box straight onto the wall */
const snap13=(v,max)=>Math.max(0,Math.min(max,Math.round(v/13)*13));
function ghostPart(type,p){
  const d=DEFS[type],x=snap13(p.x-d.w/2,1400-d.w),y=snap13(p.y-d.h/2,720-d.h),r=partRect({type});
  return gameView==='parts'?`<use class="ghostpart" href="#pc-${type}" x="${x+r.x}" y="${y+r.y}"/>`:`<rect class="ghostpart" x="${x}" y="${y}" width="${d.w}" height="${d.h}" rx="10"/>`;
}
let boxDrag=null;
document.addEventListener('pointerdown',e=>{const b=e.target.closest&&e.target.closest('.lib-item');boxDrag=b?{type:b.dataset.type,x:e.clientX,y:e.clientY,img:null}:null;});
document.addEventListener('pointermove',e=>{
  if(!boxDrag)return;
  if(!boxDrag.img){
    if(e.buttons===0){boxDrag=null;return;}
    if(Math.hypot(e.clientX-boxDrag.x,e.clientY-boxDrag.y)<12)return;
    boxDrag.img=new Image();boxDrag.img.src=PIC_SRC[boxDrag.type];boxDrag.img.className='box-drag';document.body.appendChild(boxDrag.img);
  }
  const over=currentViewMode!=='3d'&&$('canvasWrap').contains(document.elementFromPoint(e.clientX,e.clientY));   // in 3D the picture itself goes to the bench
  boxDrag.img.style.transform=`translate(${e.clientX}px,${e.clientY}px) translate(-50%,-50%)`;boxDrag.img.style.opacity=over?0:1;
  $('ghostG').innerHTML=over?ghostPart(boxDrag.type,svgPoint(e)):'';
});
document.addEventListener('pointerup',e=>{
  const b=boxDrag;boxDrag=null;if(!b||!b.img)return;
  b.img.remove();$('ghostG').innerHTML='';
  if($('canvasWrap').contains(document.elementFromPoint(e.clientX,e.clientY))){const p=currentViewMode==='3d'?benchPoint(e):svgPoint(e);if(p)placePart(b.type,p);}
  setMode('select');
});
document.addEventListener('pointercancel',()=>{if(boxDrag&&boxDrag.img){boxDrag.img.remove();$('ghostG').innerHTML='';}boxDrag=null;});
svg.addEventListener('pointermove',e=>{if(state.mode==='place'&&state.placeType&&e.pointerType!=='touch')$('ghostG').innerHTML=ghostPart(state.placeType,svgPoint(e));});
svg.addEventListener('pointerleave',()=>{if(state.mode==='place')$('ghostG').innerHTML='';});

/* ---------- the yellow key next to a chosen part; a wire pulled from screw to screw ---------- */
svg.addEventListener('pointerdown',e=>{
  const a=e.target.closest('.act');if(!a)return;
  e.stopPropagation();e.preventDefault();
  const c=compById(a.dataset.id);if(!c)return;
  if((c.type==='button'||c.type==='button_nc')&&simOut)momentaryPress(c.id);else toggleComp(c.id);
},true);
let pullFrom=null;
svg.addEventListener('pointerdown',e=>{pullFrom=state.wireStart?{x:e.clientX,y:e.clientY}:null;});
window.addEventListener('pointerup',e=>{
  const p=pullFrom;pullFrom=null;
  if(!p||!state.wireStart||Math.hypot(e.clientX-p.x,e.clientY-p.y)<14)return;
  const t=termAt(e);
  if(t)joinWire(t.dataset.id,+t.dataset.t);else state.wireStart=null;
  $('ghostG').innerHTML='';render();
});
ghostWire=function(a,p,dir){
  if(gameView==='scheme')return `<path class="ghostwire" d="${wirePath(a,p)}"/>`;
  const sag=Math.min(90,Math.hypot(a.x-p.x,a.y-p.y)*.3);
  return `<g class="ghostcable">${cableHTML(`M${a.x} ${a.y} C${a.x+dir[0]*46} ${a.y+dir[1]*46+sag} ${p.x} ${p.y+sag} ${p.x} ${p.y}`,'')}</g>`;
};

/* ---------- export: always the circuit diagram, on white paper ---------- */
const SCHEME_CSS=`
.sch{color:#22323a}
.sch [fill="#111a2c"]{fill:#fff}.sch [stroke="#1e2a44"]{stroke:#b9c4c8}.sch rect[width="106"][height="56"]{stroke:none}
.sch [fill="#0b1220"]{fill:#eef2f3}.sch [stroke="#0b1220"]{stroke:#fff}
.sch :is([fill="#1e293b"],[fill="#1f2937"],[fill="#111827"],[fill="#04140c"]){fill:#dfe6e8}
.sch [fill="#e2e8f0"],.sch .fill-main{fill:#22323a}.sch [stroke="#e2e8f0"],.sch .stroke-main,.sch .lead{stroke:#22323a}
.sch :is([fill="#94a3b8"],[fill="#64748b"],[fill="#9ca3af"],[fill="#cbd5e1"]){fill:#61727a}
.sch :is([stroke="#94a3b8"],[stroke="#64748b"],[stroke="#475569"],[stroke="#9ca3af"],[stroke="#334155"]){stroke:#7c8c93}
.sch text:is([fill="#fbbf24"],[fill="#fcd34d"],[fill="#fde68a"],[fill="#facc15"],[fill="#f59e0b"],[fill="#d6a15c"]){fill:#8a5a00}
.sch text:is([fill="#38bdf8"],[fill="#22d3ee"],[fill="#67e8f9"],[fill="#60a5fa"],[fill="#7dd3fc"],[fill="#c084fc"],[fill="#f9a8d4"]){fill:#1d5fb8}
.sch text:is([fill="#22c55e"],[fill="#34d399"],[fill="#4ade80"],[fill="#6ee7b7"]){fill:#1c7a3a}
.sch text:is([fill="#ef4444"],[fill="#fca5a5"]){fill:#c22218}
.sch :is([stroke="#22d3ee"],[stroke="#a5b4fc"]),.sch .stroke-accent{stroke:#0f8a8f}.sch circle[fill="#22d3ee"]{fill:#0f8a8f}
.sch .prop-text,.sch .reading{fill:#22323a}
.sch .lead,.sch .stroke-main,.sch .stroke-accent{fill:none}
.sch text{font-family:Rubik,Arial,sans-serif}
.sch :is(.comp-label,.comp-halo){fill:#22323a;font-size:13px;font-weight:700}.sch .comp-halo{fill:#fff;stroke:#fff;stroke-width:6;stroke-linejoin:round}
.sch .wire,.sch .wire-case{fill:none;stroke-linejoin:round;stroke-linecap:round}
.sch .wire{stroke:#44555d;stroke-width:3.2;filter:none}.sch .wire-case{stroke:#c3ccd0;stroke-width:5.6}
.sch .wire.live{stroke:#d9480f}.sch .wire.pe{stroke:#2f9e44;stroke-dasharray:9 5}
.sch .wire.ph-L1{stroke:#8e5226}.sch .wire.ph-L2{stroke:#1d2125}.sch .wire.ph-L3{stroke:#8d979e}.sch .wire.ph-N{stroke:#2f74e0}
.sch .cv-hint{fill:#61727a}`;
document.head.insertAdjacentHTML('beforeend','<style>'+SCHEME_CSS+'</style>');
function prepareSvgForExport(){
  // drawn as symbols for a moment: the wires are led differently around symbols and around parts
  const was=gameView;gameView='scheme';renderScheme();
  const clone=svg.cloneNode(true),b=circuitBox();
  gameView=was;render();
  clone.querySelectorAll('.term,.selbox,#picDefs,#roomG,#paperG,#ghostG,#canvasHint,#tiles').forEach(t=>t.remove());
  const w=Math.max(b.x1-b.x0,(b.y1-b.y0)*1400/760),h=w*760/1400,x=(b.x0+b.x1-w)/2,y=(b.y0+b.y1-h)/2;
  clone.setAttribute('class','sch');clone.removeAttribute('style');
  clone.insertAdjacentHTML('afterbegin',`<style>${SCHEME_CSS}</style><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#ffffff"/>`);
  clone.setAttribute('width','1400');clone.setAttribute('height','760');clone.setAttribute('viewBox',[x,y,w,h].map(v=>v.toFixed(1)).join(' '));
  clone.setAttribute('xmlns','http://www.w3.org/2000/svg');
  return clone;
}
"""
