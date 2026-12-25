# -*- coding: utf-8 -*-
"""
Three-phase network 400/230 V: input, 3P breaker, 3-pole thermal relay and
induction motor (star / delta, phase loss, wrong connection), phase colours of
wires, orthogonal wire routing, examples 11, 13, 14, tasks, theory and quiz.
Loaded after parts_ui2 / parts_quiz: it extends DEFS, LABS, FAULTS, QB, THEORY.
"""

PHASE3_JS = r"""
/* ================= THREE PHASES: COMPONENTS ================= */
CATS.three='Три фазы 400 В';
const PH3_TYPES=new Set(['mains3','breaker3','thermal3','motor3']);
const PH_COL=['#c98446','#111827','#a3adbd'];   // L1 brown, L2 black, L3 grey
const phLine=(i,x1,y1,x2,y2)=>(i===1?`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="#94a3b8" stroke-width="5"/>`:'')+`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${PH_COL[i]}" stroke-width="3"/>`;

Object.assign(DEFS,{
mains3:{
  name:'Ввод 3 фазы 400/230 В',code:'XP',cat:'three',w:132,h:160,
  terms:[{x:132,y:24},{x:132,y:52},{x:132,y:80},{x:132,y:108},{x:132,y:136}],
  termsDesc:['L1 — фаза A (коричневый)','L2 — фаза B (чёрный)','L3 — фаза C (серый)','N — рабочий ноль (синий)','PE — защитный проводник (жёлто-зелёный)'],
  props:{lost:0},
  info:'Трёхфазная сеть 400/230 В, 50 Гц. Между любыми двумя фазами 400 В, между фазой и нулём 230 В. Синусоиды фаз сдвинуты на 120°, поэтому поле в двигателе вращается само. Здесь можно оборвать любую фазу.',
  draw(c,s){
    const lost=+((c.props&&c.props.lost)||0);
    return `${BOX(132,160,lost?'#ef4444':'#a16207')}
    ${[0,1,2].map(i=>`<path d="M${12+i*13} 84 q6 -15 13 0 t13 0" stroke="${['#c98446','#e2e8f0','#a3adbd'][i]}" stroke-width="2.2" fill="none" ${lost===i+1?'opacity=".2"':''}/>`).join('')}
    <text x="36" y="34" text-anchor="middle" fill="#fde68a" font-size="12" font-weight="800">3 ФАЗЫ</text>
    <text x="36" y="118" text-anchor="middle" fill="#94a3b8" font-size="10" font-weight="700">400/230 В</text>
    ${[0,1,2].map(i=>`${phLine(i,90,24+i*28,132,24+i*28)}<text x="92" y="${19+i*28}" fill="#cbd5e1" font-size="10" font-weight="800">L${i+1}</text>
      ${lost===i+1?`<path d="M100 ${18+i*28} l12 12 m0 -12 l-12 12" stroke="#ef4444" stroke-width="3"/>`:''}`).join('')}
    <line x1="90" y1="108" x2="132" y2="108" stroke="#3b82f6" stroke-width="3"/><text x="92" y="103" fill="#60a5fa" font-size="10" font-weight="800">N</text>
    <line x1="90" y1="136" x2="132" y2="136" stroke="#22c55e" stroke-width="3" stroke-dasharray="6 4"/><text x="92" y="131" fill="#4ade80" font-size="10" font-weight="800">PE</text>
    ${lost?`<text x="44" y="148" text-anchor="middle" fill="#ef4444" font-size="9" font-weight="800">ОБРЫВ L${lost}</text>`:''}`;}
},
breaker3:{
  name:'Автомат 3P',code:'QF',cat:'three',w:132,h:104,
  terms:[{x:0,y:24},{x:0,y:52},{x:0,y:80},{x:132,y:24},{x:132,y:52},{x:132,y:80}],
  termsDesc:['1 — вход L1','3 — вход L2','5 — вход L3','2 — выход L1','4 — выход L2','6 — выход L3'],
  props:{In:16},fields:[['In','Номинальный ток, А',1,125]],
  info:'Рычаги трёх полюсов связаны: перегрузка или КЗ в любой фазе отключает все три сразу. Три отдельных автомата для двигателя не годятся, он может остаться на двух фазах. Двойной клик взводит.',
  draw(c,s){
    const ok=c.on&&!c.tripped,col=c.tripped?'#ef4444':(ok?'#22c55e':'#94a3b8'),In=+((c.props&&c.props.In)||16);
    return `${BOX(132,104,col)}
    ${[24,52,80].map(y=>`<line class="lead" x1="0" y1="${y}" x2="44" y2="${y}" stroke-width="3"/><line class="lead" x1="88" y1="${y}" x2="132" y2="${y}" stroke-width="3"/>${PIN(44,y)}${PIN(88,y)}
      <line x1="44" y1="${y}" x2="${ok?88:82}" y2="${ok?y:y-15}" stroke="${col}" stroke-width="3.6" stroke-linecap="round"/>`).join('')}
    <line x1="66" y1="${ok?24:16}" x2="66" y2="${ok?80:72}" stroke="#64748b" stroke-width="1.6" stroke-dasharray="4 3"/>
    <text x="66" y="96" text-anchor="middle" fill="${col}" font-size="10.5" font-weight="800">${c.tripped?(c.tripWhy==='over'?'ПЕРЕГРУЗКА':'СРАБОТАЛ (КЗ)'):(ok?'ВКЛ':'ОТКЛ')+' 3P C'+In}</text>`;}
},
thermal3:{
  name:'Тепловое реле 3 фазы',code:'KK',cat:'three',w:184,h:100,lx:158,
  terms:[{x:62,y:0},{x:92,y:0},{x:122,y:0},{x:62,y:100},{x:92,y:100},{x:122,y:100},{x:0,y:30},{x:0,y:68}],
  termsDesc:['Вход 1L1 (от пускателя 2T1)','Вход 3L2 (от пускателя 4T2)','Вход 5L3 (от пускателя 6T3)','Выход 2T1 (к двигателю)','Выход 4T2 (к двигателю)','Выход 6T3 (к двигателю)','Контакт 95 (NC)','Контакт 96 (NC)'],
  props:{Iset:4},fields:[['Iset','Уставка тока, А',0.1,100]],
  info:'Три нагревателя, по одному на фазу. Уставку ставят по току с таблички двигателя. Силовую цепь реле само не разрывает: контакт 95–96 обесточивает катушку пускателя. Обрыв фазы оно тоже замечает, потому что ток в двух других растёт. Двойной клик сбрасывает реле.',
  draw(c,s){
    const t=c.tripped;
    return `<rect x="2" y="6" width="180" height="88" rx="8" fill="#111a2c" stroke="${t?'#ef4444':'#1e2a44'}" stroke-width="1.5"/>
    ${[62,92,122].map((x,i)=>`<line class="lead" x1="${x}" y1="0" x2="${x}" y2="28" stroke-width="3"/><line class="lead" x1="${x}" y1="62" x2="${x}" y2="100" stroke-width="3"/>
      <path d="M${x} 28 h9 v11 h-9 v12 h9 v11 h-9" stroke="#fb923c" stroke-width="2.4" fill="none"/>`).join('')}
    <rect x="50" y="24" width="94" height="42" rx="3" fill="none" stroke="#fb923c" stroke-width="1.4" opacity=".6"/>
    <line x1="24" y1="49" x2="50" y2="49" stroke="#475569" stroke-width="1.3" stroke-dasharray="4 3"/>
    <line class="lead" x1="0" y1="30" x2="22" y2="30" stroke-width="2.4"/><line class="lead" x1="0" y1="68" x2="22" y2="68" stroke-width="2.4"/>
    ${t?`<line x1="22" y1="68" x2="34" y2="36" stroke="#ef4444" stroke-width="3" stroke-linecap="round"/>`:`<line x1="22" y1="68" x2="22" y2="30" stroke="#22c55e" stroke-width="3" stroke-linecap="round"/>`}
    <text x="7" y="26" fill="#94a3b8" font-size="8.5" font-weight="800">95</text><text x="7" y="80" fill="#94a3b8" font-size="8.5" font-weight="800">96</text>
    <text x="162" y="46" text-anchor="middle" fill="${t?'#ef4444':'#94a3b8'}" font-size="11" font-weight="800">KK</text>
    <text x="162" y="60" text-anchor="middle" fill="${t?'#ef4444':'#94a3b8'}" font-size="${t?8:10}" font-weight="800">${t?'СРАБОТ.':((c.props&&c.props.Iset)||4)+' А'}</text>`;}
},
motor3:{
  name:'Двигатель 3 фазы',code:'M',cat:'three',w:184,h:132,lx:158,
  terms:[{x:62,y:0},{x:92,y:0},{x:122,y:0},{x:62,y:132},{x:92,y:132},{x:122,y:132},{x:0,y:96}],
  termsDesc:['U1 — начало обмотки 1','V1 — начало обмотки 2','W1 — начало обмотки 3','U2 — конец обмотки 1','V2 — конец обмотки 2','W2 — конец обмотки 3','PE — корпус двигателя'],
  props:{P:1.5,Uw:230,conn:'Y'},fields:[['P','Мощность на валу, кВт',0.1,55]],
  info:'Чтобы двигатель крутился в другую сторону, меняют местами любые две фазы. Схему обмоток выбирают по табличке. «Δ/Y 230/400» в сети 400 В включают только звездой, «400/690» треугольником.',
  draw(c,s){
    const p=c.props||{},m=s.motor3&&s.motor3[c.id],run=s.motors&&s.motors.has(c.id),burnt=c.blown,bad=m&&(m.st==='locked'||m.st==='sph');
    const col=burnt?'#ef4444':(bad?'#f97316':(run?'#22c55e':'#e2e8f0')),y=112;
    const jump=p.conn==='Y'?`<line x1="62" y1="${y}" x2="122" y2="${y}" stroke="#f59e0b" stroke-width="4" stroke-linecap="round"/>`
      :(p.conn==='D'?[62,92,122].map(x=>`<line x1="${x}" y1="${y-8}" x2="${x}" y2="${y+6}" stroke="#f59e0b" stroke-width="5" stroke-linecap="round"/>`).join(''):'');
    return `<rect x="2" y="6" width="180" height="120" rx="8" fill="#111a2c" stroke="${burnt||bad?col:'#1e2a44'}" stroke-width="1.5"/>
    ${[62,92,122].map((x,i)=>`<line class="lead" x1="${x}" y1="0" x2="${x}" y2="${i===1?22:32}" stroke-width="3"/><line class="lead" x1="${x}" y1="${i===1?98:90}" x2="${x}" y2="132" stroke-width="2.4"/>
      <text x="${x-13}" y="17" fill="#94a3b8" font-size="8" font-weight="800">${'UVW'[i]}1</text><text x="${x-13}" y="123" fill="#94a3b8" font-size="8" font-weight="800">${'UVW'[i]}2</text>`).join('')}
    <circle cx="92" cy="60" r="38" fill="#0b1220" stroke="${col}" stroke-width="3"/>
    <text x="92" y="60" text-anchor="middle" fill="${col}" font-size="21" font-weight="800">${burnt?'':'M'}</text><text x="92" y="78" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">3~</text>
    ${jump}
    <line x1="0" y1="96" x2="58" y2="96" stroke="#22c55e" stroke-width="2.6" stroke-dasharray="6 4"/><text x="12" y="90" fill="#4ade80" font-size="9" font-weight="800">PE</text>
    <text x="28" y="50" text-anchor="middle" fill="#f59e0b" font-size="17" font-weight="800">${p.conn==='Y'?'Y':(p.conn==='D'?'Δ':'—')}</text>
    <text x="28" y="66" text-anchor="middle" fill="#94a3b8" font-size="8">${+p.Uw===400?'400/690':'230/400'}</text>
    ${burnt?'<text x="156" y="98" text-anchor="middle" fill="#ef4444" font-size="9" font-weight="800">СГОРЕЛ</text>'
      :(m&&m.st==='locked'?'<text x="156" y="98" text-anchor="middle" fill="#f97316" font-size="9" font-weight="800">ГУДИТ</text>'
      :(run?`<text x="156" y="38" text-anchor="middle" fill="#22d3ee" font-size="19" font-weight="800">${s.motorDir[c.id]>0?'↻':'↺'}</text><text x="156" y="98" text-anchor="middle" fill="#67e8f9" font-size="8.5" font-weight="800">${s.motorDir[c.id]>0?'ВПЕРЁД':'НАЗАД'}</text>`:''))}
    ${p.fault?'<path d="M146 78 l-7 12 h8 l-6 11" stroke="#ef4444" stroke-width="2.6" fill="none"/>':''}`;}
}
});
DEFS.motor.info+=' Поменяешь полярность батареи, и он закрутится в другую сторону. А от сети 230 В всегда крутится в одну, как ни меняй L и N.';

/* both «QF» types (and СТОП / ПУСК) share one numbering */
relabel=function(){const cnt={};state.comps.forEach(c=>{const k=DEFS[c.type].code;cnt[k]=(cnt[k]||0)+1;c.label=k+cnt[k];});};

/* ================= THREE-PHASE MOTOR PHYSICS ================= */
/* rated winding current and impedance; cos φ = η = 0.8 */
function motor3Rated(c){
  const P=(+c.props.P||1.5)*1000,Uw=+c.props.Uw||230,Iw=P/(3*Uw*0.64);
  return{Uw,Iw,Z:Uw/Iw,Iline:c.props.conn==='D'?Iw*Math.sqrt(3):Iw};
}
/* Symmetrical components of the winding voltages: the positive sequence turns the rotor
   forward, the negative one backward; equal parts (a lost phase) give no starting torque. */
function evalMotor3(c,res,prevDir){
  const w=res.elemRes.filter(e=>e.id===c.id&&e.kind==='winding'),r=motor3Rated(c),out={st:'stop',dir:0,mult:1,I:0,U:0};
  if(w.length<3)return out;
  const seq=k=>{let re=0,im=0;w.forEach((e,i)=>{const a=k*i*2*Math.PI/3;re+=e.re*Math.cos(a)-e.im*Math.sin(a);im+=e.re*Math.sin(a)+e.im*Math.cos(a);});return Math.hypot(re,im)/3;};
  const V1=seq(1),V2=seq(-1),big=Math.max(V1,V2),ratio=big?Math.min(V1,V2)/big:0;
  out.I=Math.max(...w.map(e=>e.current));out.U=Math.max(...w.map(e=>e.voltage));
  if(out.U<0.1*r.Uw)return out;
  if(ratio>0.6){
    if(prevDir)return Object.assign(out,{st:'sph',dir:prevDir,mult:0.5});       // keeps turning on two phases, slip and current grow
    return Object.assign(out,{st:'locked',mult:1/5.5});                          // cannot start: hums at locked-rotor current
  }
  return Object.assign(out,{st:ratio>0.15?'unbal':'run',dir:V1>V2?1:-1,mult:ratio>0.15?0.7:1});
}
function burnMotors3(res,m3){
  const out=[];
  state.comps.forEach(c=>{
    const m=m3&&m3[c.id];if(c.type!=='motor3'||c.blown||!m||m.st==='stop')return;
    const r=motor3Rated(c);if(m.I<=1.25*r.Iw)return;
    c.blown=true;
    const why=m.st==='locked'?'нет одной фазы: ротор стоит и гудит, обмотки под пусковым током'
      :(m.st==='sph'?'двигатель остался на двух фазах'
      :(m.U>1.2*r.Uw?`обмотки рассчитаны на ${r.Uw} В, а получили ${Math.round(m.U)} В — нужна «звезда», а не «треугольник»`:'сильный перекос фаз'));
    out.push({type:'error',text:`${c.label} сгорел: ${why}. Ток обмотки ${fmt(m.I)} А при норме ${fmt(r.Iw)} А, и ничто не отключило двигатель. Нужно тепловое реле с уставкой ${fmt(r.Iline)} А и контактом 95–96 в цепи катушки.`});
  });
  return out;
}
function lineCurrents3(c,res){
  // terminal currents: a winding current in star, the difference of two in delta
  const w=res.elemRes.filter(e=>e.id===c.id&&e.kind==='winding');if(w.length<3)return[0,0,0];
  const ph=w.map(e=>({re:e.re/e.R,im:e.im/e.R}));
  if(c.props.conn!=='D')return ph.map(p=>Math.hypot(p.re,p.im));
  return [0,1,2].map(i=>{const b=ph[(i+2)%3];return Math.hypot(ph[i].re-b.re,ph[i].im-b.im);});
}
function phaseCurrents(res){
  const c=state.comps.find(c=>c.type==='mains3');
  return [0,1,2].map(i=>{const b=res.battRes.find(x=>x.id===c.id&&x.pole===i);return`L${i+1} ${b?fmt(b.current)+' А':'нет'}`;}).join(', ');
}
function phase3Messages(res,m3,msgs){
  const lost=state.comps.find(c=>c.type==='mains3'&&+c.props.lost);
  if(lost)msgs.unshift({type:'warn',text:`На вводе ${lost.label} оборвана фаза L${lost.props.lost}.`});
  state.comps.forEach(c=>{
    if(c.type==='motor3'&&m3[c.id]&&!c.blown){
      const m=m3[c.id],I=lineCurrents3(c,res).map(fmt).join(', ');
      if(m.st==='run'){
        const weak=m.U<0.8*motor3Rated(c).Uw;
        msgs.push({type:'info',text:`${c.label}: крутится ${m.dir>0?'↻ вперёд':'↺ назад'}, на обмотке ${Math.round(m.U)} В, токи фаз ${I} А${weak?'. Обмотки недополучают напряжение: момент втрое меньше — так двигатель только запускают':''}`});
      }else if(m.st!=='stop')msgs.unshift({type:'warn',text:`${c.label}: ${m.st==='locked'?'гудит, но не крутится — нет одной фазы':(m.st==='sph'?'работает на двух фазах, токи выросли':'перекос фаз')}. Токи ${I} А`});
    }
    if(c.type==='contactor'){
      const e=res.elemRes.find(x=>x.id===c.id&&x.kind==='coil'),U=+c.props.U||230;
      if(e&&Math.abs(e.voltage)>1.2*U)msgs.push({type:'warn',text:`Катушка ${c.label} на ${U} В получила ${Math.round(Math.abs(e.voltage))} В — в жизни она сгорит. Подключи её между фазой и N или поставь катушку на 400 В.`});
    }
    if(c.type==='lamp'&&state.comps.some(x=>x.type==='mains3')){
      const e=res.elemRes.find(x=>x.id===c.id);
      if(e&&e.voltage>253)msgs.push({type:'error',text:`На лампе ${c.label} ${Math.round(e.voltage)} В вместо 230 — так при обрыве нуля сгорает техника в квартирах.`});
    }
  });
}

/* ================= WIRE COLOURS: L1 / L2 / L3 / N / PE ================= */
const PASS_PAIRS={
  switch:[[0,1]],button:[[0,1]],button_nc:[[0,1]],wallswitch:[[0,1]],switch2:[[0,1],[0,2]],breaker:[[0,1]],fuse:[[0,1]],ammeter:[[0,1]],
  meter:[[0,1]],wago:[[0,1],[1,2]],relay:[[2,3]],rcd:[[0,2],[1,3]],thermal:[[0,1],[2,3]],contactor:[[2,3],[6,7],[10,11],[4,5],[8,9]],
  breaker3:[[0,3],[1,4],[2,5]],thermal3:[[0,3],[1,4],[2,5],[6,7]]
};
const PE_PIN={mains:2,mains3:4,socket:2,motor3:6};
/* Each net takes the role of the nearest source terminal, looking through contacts.
   Passing a second starter costs more, so behind a reversing pair the colours follow KM1. */
function wireRoles(){
  const parent={},K=(c,t)=>c+'#'+t;
  const find=k=>{if(!(k in parent))parent[k]=k;while(parent[k]!==k){parent[k]=parent[parent[k]];k=parent[k];}return k;};
  state.wires.forEach(w=>{const a=find(K(w.a.c,w.a.t)),b=find(K(w.b.c,w.b.t));if(a!==b)parent[a]=b;});
  const edges={},q=[],role={};let km=0;
  const link=(a,b,d)=>{a=find(a);b=find(b);(edges[a]=edges[a]||[]).push([b,d]);(edges[b]=edges[b]||[]).push([a,d]);};
  state.comps.forEach(c=>{
    const d=c.type==='contactor'?1+(km++)*20:1;
    (PASS_PAIRS[c.type]||[]).forEach(p=>link(K(c.id,p[0]),K(c.id,p[1]),d));
    const src=(t,r)=>q.push([0,find(K(c.id,t)),r]);
    if(c.type==='mains3'){src(0,'L1');src(1,'L2');src(2,'L3');src(3,'N');}
    else if(c.type==='mains'){src(0,'L1');src(1,'N');}
    else if(c.type==='acsource'){src(1,'L1');src(0,'N');}
    else if(c.type==='battery'){src(1,'plus');src(0,'minus');}
  });
  while(q.length){
    let i=0;for(let j=1;j<q.length;j++)if(q[j][0]<q[i][0])i=j;
    const [d,n,r]=q.splice(i,1)[0];if(role[n])continue;role[n]=r;
    (edges[n]||[]).forEach(e=>{if(!role[e[0]])q.push([d+e[1],e[0],r]);});
  }
  const pe=e=>{const c=compById(e.c);return !!c&&(c.type==='ground'||c.type==='pe_bus'||PE_PIN[c.type]===e.t);},out={};
  state.wires.forEach(w=>{out[w.id]=pe(w.a)||pe(w.b)?'PE':(role[find(K(w.a.c,w.a.t))]||'');});
  return out;
}
function wireMat3D(role){
  if(role==='PE')return peStripeMat();
  const col={L1:0x8b5a2b,L2:0x15181d,L3:0x8d959f,N:0x2563eb,plus:0xdc2626,minus:0x1d4ed8}[role];
  const k='wb3_'+(role||'none');
  return M3D_CACHE[k]||(M3D_CACHE[k]=new THREE.MeshStandardMaterial({color:col===undefined?0xd8dee6:col,roughness:0.45,metalness:0.05}));
}

/* ================= ORTHOGONAL ROUTING ================= */
/* which way a terminal looks: a point 1 px outside its edge, rotated with the component */
function termDir(c,i){
  const d=DEFS[c.type],t=d.terms[i],r=(c.rot||0)*Math.PI/180;
  const [x,y]=t.x<=0?[-1,0]:(t.x>=d.w?[1,0]:(t.y>=d.h?[0,1]:[0,-1]));
  return[Math.round(x*Math.cos(r)-y*Math.sin(r)),Math.round(x*Math.sin(r)+y*Math.cos(r))];
}
let routeCache={key:'',paths:{}};
/* the place of a part that wires go around; a view with bigger pictures replaces both */
let routeBox=c=>{const d=DEFS[c.type],cx=c.x+d.w/2,cy=c.y+d.h/2,q=(c.rot||0)%180!==0,w=(q?d.h:d.w)/2-3,h=(q?d.w:d.h)/2-3;return[cx-w,cy-h,cx+w,cy+h];};
let routeTag=()=>'',routeField=()=>[4,4,1396,716];
/* Every wire picks the cheapest of a set of right-angled paths: going under an apparatus or
   along a wire of another net costs a lot, bends and length a little. */
function routeWires(){
  const key=routeTag()+JSON.stringify([state.comps.map(c=>[c.id,c.type,c.x,c.y,c.rot]),state.wires.map(w=>[w.id,w.a,w.b])]);
  if(routeCache.key===key)return routeCache.paths;
  const parent={},find=k=>{if(!(k in parent))parent[k]=k;while(parent[k]!==k){parent[k]=parent[parent[k]];k=parent[k];}return k;};
  const K=e=>e.c+'#'+e.t;state.wires.forEach(w=>{const a=find(K(w.a)),b=find(K(w.b));if(a!==b)parent[a]=b;});
  const boxes=state.comps.map(routeBox),F=routeField();
  const careful=!state.drag&&state.wires.length<=80,used=[],paths={},G=9;
  const lx=[],ly=[];boxes.forEach(b=>{lx.push(b[0]-15,b[2]+15);ly.push(b[1]-15,b[3]+20);});
  // short wires first: they have the least freedom
  const jobs=state.wires.map(w=>{const a=compById(w.a.c),b=compById(w.b.c);if(!a||!b)return null;const p=termGlobal(a,w.a.t),q=termGlobal(b,w.b.t);return{w,a,b,p,q,len:Math.abs(p.x-q.x)+Math.abs(p.y-q.y)};}).filter(Boolean).sort((x,y)=>x.len-y.len);
  jobs.forEach(({w,a,b,p,q})=>{
    const P=termDir(a,w.a.t),Q=termDir(b,w.b.t),net=find(K(w.a));
    let best=null,bestS=Infinity;
    const cost=(pts,limit)=>{
      let s=0,bends=0,pd=null;
      for(let i=1;i<pts.length;i++){
        const x1=pts[i-1][0],y1=pts[i-1][1],x2=pts[i][0],y2=pts[i][1],len=Math.abs(x1-x2)+Math.abs(y1-y2);if(len<0.5)continue;
        const hor=Math.abs(y1-y2)<0.5,dir=hor?Math.sign(x2-x1):2*Math.sign(y2-y1);
        if(pd!==null&&pd!==dir)bends+=pd===-dir?20:1;pd=dir;s+=len;
        const ax=Math.min(x1,x2),bx=Math.max(x1,x2),ay=Math.min(y1,y2),by=Math.max(y1,y2);
        if(ax<F[0]||ay<F[1]||bx>F[2]||by>F[3])s+=900;
        for(const r of boxes)if(bx>r[0]&&ax<r[2]&&by>r[1]&&ay<r[3])s+=1500;
        if(careful)for(const u of used){
          if(u.net===net)continue;
          if(u.hor!==hor){if(u.c>(hor?ax:ay)&&u.c<(hor?bx:by)&&(hor?y1:x1)>u.lo&&(hor?y1:x1)<u.hi)s+=45;continue;}   // a crossing is worse than a small detour
          const gap=Math.abs(hor?u.c-y1:u.c-x1);if(gap>=6)continue;
          if(Math.min(u.hi,hor?bx:by)-Math.max(u.lo,hor?ax:ay)>4)s+=500;
        }
        if(s>limit)return Infinity;
      }
      return s+bends*24;
    };
    const tryPath=pts=>{const s=cost(pts,bestS);if(s<bestS){bestS=s;best=pts;}};
    const A=[p.x,p.y],B=[q.x,q.y];
    if(Math.abs(p.x-q.x)<1.5||Math.abs(p.y-q.y)<1.5)tryPath([A,B]);
    for(const k of careful?[14,23,32]:[14]){
      const A1=[p.x+P[0]*k,p.y+P[1]*k],B1=[q.x+Q[0]*k,q.y+Q[1]*k],mx=(A1[0]+B1[0])/2,my=(A1[1]+B1[1])/2;
      tryPath([A,A1,[A1[0],B1[1]],B1,B]);tryPath([A,A1,[B1[0],A1[1]],B1,B]);
      const shifts=careful&&k===14?[0,G,-G,2*G,-2*G,3*G,-3*G]:[0];
      for(const o of shifts){
        for(const x of [mx,...lx])tryPath([A,A1,[x+o,A1[1]],[x+o,B1[1]],B1,B]);
        for(const y of [my,...ly])tryPath([A,A1,[A1[0],y+o],[B1[0],y+o],B1,B]);
      }
    }
    for(let i=1;i<best.length;i++){
      const [x1,y1]=best[i-1],[x2,y2]=best[i],hor=Math.abs(y1-y2)<0.5;
      if(Math.abs(x1-x2)+Math.abs(y1-y2)>0.5)used.push({net,hor,c:hor?y1:x1,lo:hor?Math.min(x1,x2):Math.min(y1,y2),hi:hor?Math.max(x1,x2):Math.max(y1,y2)});
    }
    paths[w.id]='M'+best.map(o=>o[0].toFixed(1)+' '+o[1].toFixed(1)).join(' L');
  });
  routeCache={key:state.drag?'':key,paths};
  return paths;
}

/* ================= INSPECTOR ================= */
function setProp3(id,k,v){
  const c=compById(id);if(!c)return;c.props[k]=v;saveCircuit();
  if(simOut)runSim();else render();if(currentViewMode==='3d')update3DWorkbench();
}
const _explain3=explainComp;
explainComp=function(c){
  if(!PH3_TYPES.has(c.type))return _explain3(c);
  let h='';const on=simOut&&lastRes&&lastRes.elemRes,es=on?lastRes.elemRes.filter(e=>e.id===c.id):[];
  if(c.type==='motor3'){
    const r=motor3Rated(c),m=on&&simOut.motor3&&simOut.motor3[c.id];
    h=`<b>Табличка:</b> ${c.props.P} кВт, Δ/Y ${+c.props.Uw===400?'400/690':'230/400'} В<br>Номинальный ток линии: <b>${fmt(r.Iline)} А</b> — такую уставку ставят на тепловом реле`;
    if(m&&!c.blown)h+=`<br>На обмотке: <b>${Math.round(m.U)} В</b> из ${r.Uw} В<br>Токи фаз: <b>${lineCurrents3(c,lastRes).map(fmt).join(', ')} А</b>`;
  }else if(!on)return'';
  else if(c.type==='mains3'){
    const b=[0,1,2].map(i=>{const x=lastRes.battRes.find(b=>b.id===c.id&&b.pole===i);return x?fmt(x.current)+' А':'нет';}),n=es.find(e=>e.kind==='pen');
    h=`Токи фаз<br>${b.map((v,i)=>`L${i+1} <b>${v}</b>`).join('<br>')}${n&&n.current>0.01?`<br>Ток в PE: <b>${fmt(n.current)} А</b>`:''}`;
  }else{
    const I=es.map(e=>fmt(Math.abs(e.current)));
    h=`<b>Токи полюсов:</b> ${I.length?I.join(', ')+' А':'отключён'}<br>${c.type==='breaker3'?`Перегрузка: > ${fmt(1.45*(+c.props.In||16))} А<br>КЗ: > ${5*(+c.props.In||16)} А`:`Срабатывание: > ${fmt(1.2*(+c.props.Iset||4))} А<br>Контакт 95–96: <b>${c.tripped?'РАЗОМКНУТ':'замкнут'}</b>`}`;
  }
  return h?`<div class="insp-math">${h}</div>`:'';
};
const _inspector3=renderInspector;
renderInspector=function(){
  _inspector3();
  const c=compById(state.selected);if(!c||!PH3_TYPES.has(c.type))return;
  const box=document.querySelector('#inspector .insp-btns');if(!box)return;
  const btn=(k,v,t,cls)=>`<button class="ib ${cls||(String(c.props[k])===String(v)?'accent':'')}" onclick="setProp3('${c.id}','${k}',${typeof v==='number'?v:`'${v}'`})">${t}</button>`;
  let h='';
  if(c.type==='mains3')h=+c.props.lost?btn('lost',0,`Восстановить фазу L${c.props.lost}`,'green'):[1,2,3].map(i=>btn('lost',i,`Оборвать фазу L${i}`)).join('');
  if(c.type==='breaker3')h=`<button class="ib ${c.tripped?'red':(c.on?'green':'')}" onclick="toggleComp('${c.id}')">${c.tripped?'Сработал — взвести':(c.on?'Включён — отключить':'Отключён — включить')}</button>`;
  if(c.type==='thermal3'&&c.tripped)h=`<button class="ib red" onclick="toggleComp('${c.id}')">Reset — сбросить реле</button>`;
  if(c.type==='motor3')h=(c.blown?`<button class="ib red" onclick="toggleComp('${c.id}')">Перемотать сгоревший двигатель</button>`:'')
    +btn('conn','Y','Y Перемычки «звезда»')+btn('conn','D','Δ Перемычки «треугольник»')+btn('conn','X','— Снять перемычки')
    +(+c.props.Uw===400?btn('Uw',230,'Табличка 400/690 — сменить на 230/400',' '):btn('Uw',400,'Табличка 230/400 — сменить на 400/690',' '))
    +(c.props.fault?btn('fault',0,'Пробой на корпус — убрать','red'):btn('fault',1,'Устроить пробой на корпус',' '));
  box.insertAdjacentHTML('afterbegin',h);
};
const _toggle3=toggleComp;
toggleComp=function(id){
  const c=compById(id);if(!c)return;
  if(c.type==='breaker3'){if(c.tripped){c.tripped=false;c.tripWhy='';c.on=true;}else c.on=!c.on;}
  else if(c.type==='thermal3'){if(!c.tripped){toast('Тепловое реле не срабатывало, сбрасывать нечего');return;}c.tripped=false;toast('Тепловое реле сброшено (Reset)');}
  else if(c.type==='motor3'&&c.blown){c.blown=false;toast('Двигатель перемотан. Устрани причину, иначе сгорит снова');}
  else return _toggle3(id);
  saveCircuit();if(simOut)runSim();else render();
  if(currentViewMode==='3d')update3DWorkbench();
};

/* step-by-step numbers for three phases (fractions, not «a / b») */
const _formulas3=buildFormulas;
buildFormulas=function(res,dynamic){
  const el=$('formulaBar');
  if(!state.comps.some(c=>c.type==='mains3'))return _formulas3(res,dynamic);
  if(!res||res.short||!res.battRes||res.battRes.reduce((s,b)=>s+b.current,0)<=0.008){el.innerHTML='';return;}
  const n=x=>fmt(x).replace('.','{,}'),li=(t,tex)=>`<li>${t}<div class="th-formula" data-tex="${tex}"></div></li>`;
  let h='<div class="formula-card"><h4>Три фазы: как получился результат</h4><ol>'+li('Напряжение между фазой и нулём:','U_ф=\\dfrac{U_л}{\\sqrt3}=\\dfrac{400}{1{,}73}\\approx 230\\ \\text{В}');
  state.comps.filter(c=>c.type==='motor3'&&!c.blown).forEach(c=>{
    const m=simOut&&simOut.motor3&&simOut.motor3[c.id];if(!m||m.st==='stop')return;
    const P=(+c.props.P||1.5)*1000,r=motor3Rated(c),Ul=c.props.conn==='D'?r.Uw:r.Uw*Math.sqrt(3);
    h+=li(`${c.label}: номинальный ток линии, по нему ставят уставку реле:`,`I=\\dfrac{P}{\\sqrt3\\,U_л\\cos\\varphi\\,\\eta}=\\dfrac{${Math.round(P)}}{1{,}73\\cdot ${Math.round(Ul)}\\cdot 0{,}8\\cdot 0{,}8}=${n(r.Iline)}\\ \\text{А}`);
  });
  el.innerHTML=h+'</ol></div>';renderFormulas();
};

/* ================= 3D MODELS ================= */
MODEL_EXTRA.breaker3=function(){
  const g=mkModel('breaker3',[0.8,0.35,1]),M=ensureM3D();
  const sub=[-1.84,0,1.84].map(x=>{const b=createBreakerModel({});b.position.x=x;g.add(b);return b;});
  g.add(tag(at(mBox(4.3,0.2,0.2,M.plastics.carbonBlack),0,0.42,2.95),'Общая планка трёх рычагов','lever'));
  const bar=g.children[g.children.length-1];g.userData.state.on=true;
  g.userData.anims.push((dt,t,st)=>{
    sub.forEach(b=>{b.userData.setState({on:st.on,tripped:st.tripped});b.userData.tick(dt,t);});
    const on=st.on&&!st.tripped;bar.position.y=approach(bar.position.y,on?0.72:-0.32,dt,on?8:16);
  });
  return g;
};
MODEL_EXTRA.thermal3=o=>createThermalModel(o);
MODEL_EXTRA.motor3=o=>createMotorModel(o);
MODEL_EXTRA.mains3=function(){
  const M=ensureM3D(),g=mkModel('mains3');
  g.add(tag(at(mRBox(5.0,1.0,1.6,0.1,M.plastics.greyDIN),0,0,0),'Вводной клеммник, 3 фазы','src'));
  g.add(at(mLabel('3 ФАЗЫ  400/230 В  50 Гц',3.6,0.32,{fg:'#0f172a'}),0,0.14,0.81));
  [['L1','#92400e'],['L2','#0f172a'],['L3','#64748b'],['N','#1d4ed8'],['PE','#15803d']].forEach(([t,c],i)=>{
    g.add(tag(at(mScrew(0.16,M.metals.nickel,'cross'),-1.9+i*0.95,0.52,0.2),'Клемма '+t,'src'));
    g.add(at(mLabel(t,0.5,0.26,{fg:c}),-1.9+i*0.95,-0.26,0.81));
  });
  return g;
};
/* the anatomy page explains the same apparatus once, whatever the number of poles */
const _setAnatomy3=setAnatomyApparatus;
setAnatomyApparatus=function(type){return _setAnatomy3({breaker3:'breaker',thermal3:'thermal',motor3:'motor'}[type]||type);};

/* ================= EXAMPLES 11, 13, 14 ================= */
function buildStart3(opts){
  opts=opts||{};
  const ms=exAdd('mains3',26,60),qf=exAdd('breaker3',234,60,{In:16}),km=exAdd('contactor',468,190,{U:230});
  const kk=exAdd('thermal3',468,372,{Iset:3.4}),m=exAdd('motor3',468,532,{conn:opts.conn||'Y'});
  const sb1=exAdd('button_nc',910,430),sb2=exAdd('button',1118,300);
  [0,1,2].forEach(i=>{
    exWire(ms,i,qf,i);exWire(qf,3+i,km,[2,6,10][i]);
    if(!(opts.cut&&i===1))exWire(km,[3,7,11][i],kk,i);
    exWire(kk,3+i,m,i);
  });
  exWire(ms,4,m,6);
  exWire(qf,3,kk,6);exWire(kk,7,sb1,0);exWire(sb1,1,sb2,0);exWire(sb2,1,km,0);exWire(km,1,ms,3);
  exWire(km,4,sb2,0);exWire(km,5,sb2,1);
  return{ms,qf,km,kk,m,sb1,sb2};
}
/* KM1 passes the phases straight, KM2 swaps L1 and L3: the field and the rotor turn back */
buildReverse=function(opts){
  opts=opts||{};
  const ms=exAdd('mains3',13,40),qf=exAdd('breaker3',195,40,{In:16}),km1=exAdd('contactor',416,182,{U:230}),km2=exAdd('contactor',767,182,{U:230});
  const kk=exAdd('thermal3',416,377,{Iset:3.4}),m=exAdd('motor3',416,537);
  const sb1=exAdd('button_nc',780,480),sb2=exAdd('button',1040,400),sb3=exAdd('button',1040,570);
  const IN=[2,6,10],OUT=[3,7,11];
  [0,1,2].forEach(i=>{
    exWire(ms,i,qf,i);exWire(qf,3+i,km1,IN[i]);exWire(qf,3+i,km2,IN[i]);
    exWire(km1,OUT[i],kk,i);exWire(km2,OUT[i],kk,opts.noSwap?i:2-i);exWire(kk,3+i,m,i);
  });
  exWire(ms,4,m,6);
  exWire(qf,3,kk,6);exWire(kk,7,sb1,0);exWire(sb1,1,sb2,0);exWire(sb1,1,sb3,0);
  if(opts.noLock){exWire(sb2,1,km1,0);exWire(sb3,1,km2,0);}
  else{exWire(sb2,1,km2,8);exWire(km2,9,km1,0);exWire(sb3,1,km1,8);exWire(km1,9,km2,0);}
  exWire(km1,1,ms,3);exWire(km2,1,km1,1);
  exWire(km1,4,sb2,0);exWire(km1,5,sb2,1);exWire(km2,4,sb3,0);exWire(km2,5,sb3,1);
  return{ms,qf,km1,km2,kk,m,sb1,sb2,sb3};
};
function buildStarLamps(){
  const ms=exAdd('mains3',52,220),qf=exAdd('breaker3',273,220,{In:10}),sa=exAdd('switch',640,520);sa.on=true;
  const hl=[265,529,1322].map((R,i)=>exAdd('lamp',624,74+i*130,{R}));
  const pv=exAdd('voltmeter',1000,334),pl=exAdd('voltmeter',351,60);
  [0,1,2].forEach(i=>{exWire(ms,i,qf,i);exWire(qf,3+i,hl[i],0);});
  exWire(hl[0],1,hl[1],1);exWire(hl[1],1,hl[2],1);exWire(hl[2],1,sa,1);exWire(sa,0,ms,3);
  exWire(pv,0,hl[2],0);exWire(pv,1,hl[2],1);exWire(pl,0,qf,0);exWire(pl,1,qf,1);
  return{ms,qf,sa,hl,pv,pl};
}
const _example3=loadExample;
loadExample=function(n){
  if(![11,13,14].includes(n))return _example3(n);
  simOut=null;lastRes=null;state.comps=[];state.wires=[];state.selected=null;$('formulaBar').innerHTML='';
  if(n===11){
    buildReverse();
    setStatus([{type:'info',text:'Нажми «Включить», затем ВПЕРЁД. Если нажать НАЗАД без СТОП, ничего не произойдёт, и это правильно: в цепи катушки KM1 стоит NC-контакт 21–22 пускателя KM2, и наоборот.'},
      {type:'info',text:'KM1 подаёт фазы прямо (L1–U, L2–V, L3–W), а KM2 меняет местами L1 и L3, и поле вращается в другую сторону. Кнопка SB1 останавливает двигатель, SB2 пускает вперёд, SB3 назад.'}]);
  }else if(n===13){
    buildStart3();
    setStatus([{type:'info',text:'Нажми «Включить», затем ПУСК. Потом выбери ввод и оборви фазу L2: тепловое реле остановит двигатель.'},
      {type:'info',text:'От ввода к двигателю идут автомат 3P, пускатель KM и тепловое реле KK. Катушка KM на 230 В питается от L1 и N через контакт 95–96, СТОП и ПУСК.'}]);
  }else{
    buildStarLamps();
    setStatus([{type:'info',text:'Нажми «Включить», затем двойным кликом разомкни SA1. Это обрыв нуля: смотри, что станет с напряжением на лампах.'},
      {type:'info',text:'Три лампы на 200, 100 и 40 Вт включены звездой, как три квартиры в подъезде. V1 показывает напряжение на самой слабой лампе, V2 между фазами.'}]);
  }
  relabel();saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
};

/* ================= TASKS ================= */
const m3Running=x=>x.sim&&!x.sim.short&&x.comps.some(c=>c.type==='motor3'&&!c.blown&&x.sim.motor3&&x.sim.motor3[c.id]&&x.sim.motor3[c.id].st==='run');
const handsOff=x=>x.comps.filter(c=>c.type==='button').every(c=>!c.on);
/* run the assembled scheme «by hand»: which way does the motor turn after each start button? */
function reverseDirs(){
  const snap=JSON.stringify(state.comps),dirs=[];
  const ids=state.comps.filter(c=>c.type==='button').map(c=>c.id);
  ids.forEach(id=>{
    state.comps=JSON.parse(snap);state.comps.forEach(c=>{if(c.type==='button')c.on=false;});simOut=null;runSim();
    const b=compById(id);b.on=true;runSim();b.on=false;runSim();
    const m=state.comps.find(c=>c.type==='motor3'),r=m&&simOut&&simOut.motor3&&simOut.motor3[m.id];
    dirs.push(r&&!m.blown&&!simOut.short&&r.st==='run'?r.dir:0);
  });
  state.comps=JSON.parse(snap);simOut=null;runSim();saveCircuit();
  return dirs;
}
Object.assign(LABS.find(l=>l.id==='l17'),{
  d:'Трёхфазный двигатель и два пускателя. KM1 крутит вперёд, KM2 меняет местами две фазы и крутит назад. Самоподхват у каждого и блокировка контактами 21–22. Проверка сама нажмёт обе кнопки.',
  check:x=>{if(!interlockWired())return false;const d=reverseDirs();return d.includes(1)&&d.includes(-1);}
});
LABS.push(
{id:'l20',icon:'',t:'Задание 20. Линейное и фазное напряжение',d:'Возьми трёхфазный ввод и два вольтметра. Один включи между фазами, он покажет 400 В. Другой между фазой и нулём, на нём будет 230 В.',
 check:x=>{const v=Object.values((x.sim&&x.sim.readV)||{}).map(Number);return x.comps.some(c=>c.type==='mains3')&&v.some(u=>u>380&&u<420)&&v.some(u=>u>215&&u<245);}},
{id:'l21',icon:'',t:'Задание 21. Пуск трёхфазного двигателя',d:'Автомат 3P, пускатель, тепловое реле на три фазы, СТОП и ПУСК с самоподхватом. Двигатель работает после отпускания кнопки.',ex:13,
 check:x=>m3Running(x)&&handsOff(x)&&x.comps.some(c=>c.type==='contactor')&&x.comps.some(c=>c.type==='thermal3')},
{id:'l22',icon:'',t:'Задание 22. Обрыв фазы',d:'Запусти двигатель, затем выбери ввод и оборви L2 или L3. Тепловое реле должно остановить двигатель раньше, чем он сгорит.',ex:13,
 check:x=>x.comps.some(c=>c.type==='mains3'&&+c.props.lost)&&x.comps.some(c=>c.type==='thermal3'&&c.tripped)&&x.comps.some(c=>c.type==='motor3'&&!c.blown)},
{id:'l23',icon:'Δ',t:'Задание 23. Звезда или треугольник',d:'Поставь двигателю табличку 400/690 и подбери перемычки, чтобы в сети 400 В он работал на полном напряжении обмоток.',ex:13,
 check:x=>x.sim&&!x.sim.short&&x.comps.some(c=>{const m=c.type==='motor3'&&+c.props.Uw===400&&!c.blown&&x.sim.motor3&&x.sim.motor3[c.id];return m&&m.st==='run'&&m.U>380;})}
);
Object.assign(FAULTS.find(f=>f.id==='f8'),{
  d:'Вперёд работает. Но если нажать «назад» без СТОП, включатся оба пускателя, и через их контакты замкнутся две фазы. Это КЗ на 400 В.'
});
FAULTS.push(
{id:'f10',icon:'Δ',t:'Двигатель 230/400 собран треугольником',d:'В сети 400 В обмотки на 230 В получают почти вдвое больше напряжения. Тепловое реле отключает двигатель сразу после пуска.',fix:'Выбери двигатель и поставь перемычки «звезда», затем сбрось тепловое реле.',
 build(){buildStart3({conn:'D'});},
 check(x){return m3Running(x)&&handsOff(x)&&x.comps.some(c=>c.type==='motor3'&&c.props.conn==='Y'&&+c.props.Uw===230);}},
{id:'f11',icon:'',t:'Двигатель гудит и не крутится',d:'После нажатия ПУСК двигатель гудит, и через несколько секунд срабатывает тепловое реле.',fix:'До двигателя доходят только две фазы: соедини 4T2 пускателя с входом 3L2 теплового реле и сбрось реле.',
 build(){buildStart3({cut:true});},
 check(x){return m3Running(x)&&handsOff(x);}},
{id:'f12',icon:'',t:'Кнопка «назад» крутит вперёд',d:'Оба пускателя включаются, блокировка есть, но двигатель всегда крутится в одну сторону.',fix:'KM2 подаёт фазы в том же порядке, что KM1. Поменяй местами два любых провода на выходе KM2: 2T1 и 6T3.',
 build(){buildReverse({noSwap:true});},
 check(x){if(!interlockWired())return false;const d=reverseDirs();return d.includes(1)&&d.includes(-1);}}
);

/* ================= THEORY & QUIZ ================= */
THEORY.push({sec:'Трёхфазная сеть',icon:'',sub:'400/230 В, звезда и треугольник, реверс',items:[
 {t:'Линейное и фазное напряжение',f:'$$U_л=\\sqrt3\\,U_ф,\\qquad U_ф=\\dfrac{400}{\\sqrt3}\\approx 230\\ \\text{В}$$',x:'Между двумя фазами 400 В, между фазой и нулём 230 В. Поэтому однофазную розетку и трёхфазный станок питает одна и та же сеть.'},
 {t:'Звезда (Y)',f:'$$U_{обм}=\\dfrac{U_л}{\\sqrt3},\\qquad I_л=I_{обм}$$',x:'Концы обмоток U2, V2, W2 соединены в одну точку. Двигатель с табличкой «Δ/Y 230/400» в сети 400 В включают только так.'},
 {t:'Треугольник (Δ)',f:'$$U_{обм}=U_л,\\qquad I_л=\\sqrt3\\,I_{обм}$$',x:'Конец одной обмотки соединён с началом другой. Подходит двигателям «400/690». При переключении с Y на Δ ток линии растёт в 3 раза.'},
 {t:'Ток трёхфазного двигателя',f:'$$I=\\dfrac{P}{\\sqrt3\\,U_л\\cos\\varphi\\,\\eta}$$',x:'По этому току выбирают уставку теплового реле. Для двигателя 1,5 кВт в сети 400 В выходит около 3,4 А.'},
 {t:'Реверс',f:'$$L_1L_2L_3\\to L_3L_2L_1$$',x:'Поменяй местами любые две фазы, и поле статора вращается в другую сторону. Если переставить все три по кругу, направление не изменится.'},
 {t:'Обрыв нуля',f:'$$I_N=0\\;\\Rightarrow\\;U_1\\ne U_2\\ne U_3$$',x:'Без общего нуля напряжения делятся по нагрузкам: у слабой нагрузки может стать больше 300 В, у мощной — меньше 100 В.'}
]});
QB.push(
{t:'ac',q:'В трёхфазной сети 400/230 В напряжение между двумя фазами:',a:['400 В','230 В','690 В','460 В'],c:0,e:'Между фазами — линейное напряжение 400 В, между фазой и нулём — фазное 230 В.'},
{t:'ac',q:'Как заставить трёхфазный двигатель крутиться в другую сторону?',a:['Поменять местами две фазы','Поменять местами L и N','Переставить все три фазы по кругу','Перевернуть двигатель'],c:0,e:'Две переставленные фазы меняют порядок чередования. Перестановка всех трёх по кругу порядок сохраняет.'},
{t:'ac',q:'Двигатель работал, и у него пропала одна фаза. Что произойдёт?',a:['Продолжит крутиться, но ток в двух фазах вырастет','Сразу остановится без последствий','Начнёт крутиться назад','Ничего не изменится'],c:0,e:'Двигатель тянет ту же нагрузку на двух фазах, ток растёт примерно в 1,7 раза. Без теплового реле обмотки сгорят.'},
{t:'prot',q:'Почему для трёхфазного двигателя берут один автомат 3P, а не три по 1P?',a:['Он отключает все фазы сразу','Он дешевле','Он пропускает больший ток','Он защищает от утечки'],c:0,e:'Если отключится только один из трёх автоматов, двигатель останется на двух фазах и перегреется.'},
{t:'safe',q:'Чем опасен обрыв нуля в трёхфазном щитке дома?',a:['В части квартир напряжение вырастет выше 300 В','Везде станет 230 В','Сработают все УЗО','Счётчики остановятся'],c:0,e:'Без нуля напряжения делятся по нагрузкам. Там, где включено мало приборов, напряжение растёт и техника сгорает.'}
);
"""
