# -*- coding: utf-8 -*-
"""
UI interaction, Inspector, Examples (including PE ground and Diode),
Labs, Theory, Quiz, and Initialization for EnergoLab.
"""

UI_JS = r"""
/* ================= STATE & 2D RENDER ================= */
const state={comps:[],wires:[],mode:'select',placeType:null,selected:null,wireStart:null,drag:null};
let simOut=null,lastRes=null,lastDynamic=false;

function termGlobal(c,i){
  const d=DEFS[c.type],t=d.terms[i],cx=d.w/2,cy=d.h/2,r=c.rot*Math.PI/180;
  const dx=t.x-cx,dy=t.y-cy;
  return{x:c.x+cx+dx*Math.cos(r)-dy*Math.sin(r),y:c.y+cy+dx*Math.sin(r)+dy*Math.cos(r)};
}
function wirePath(p,q){
  if(Math.abs(p.x-q.x)<10||Math.abs(p.y-q.y)<10)return `M${p.x} ${p.y} L${q.x} ${q.y}`;
  const mx=(p.x+q.x)/2;return `M${p.x} ${p.y} L${mx} ${p.y} L${mx} ${q.y} L${q.x} ${q.y}`;
}
function compById(id){return state.comps.find(c=>c.id===id);}

function render(){
  const roles=wireRoles(),paths=routeWires(),mainsNet=state.comps.some(c=>c.type==='mains'||c.type==='mains3');
  $('wiresG').innerHTML=state.wires.map(w=>{
    const a=compById(w.a.c),b=compById(w.b.c);if(!a||!b)return '';
    const role=roles[w.id],isGround=role==='PE',ph=mainsNet&&role&&!isGround?'ph-'+role:'';
    const live=simOut&&simOut.liveWires&&simOut.liveWires.has(w.id);
    const flow=simOut&&simOut.flowing&&live;
    const path=paths[w.id];
    return `${ph==='ph-L2'?`<path class="wire-case" d="${path}"/>`:''}<path class="wire ${isGround?'pe':''} ${ph} ${live?'live':''} ${flow?'flow':''}" data-wid="${w.id}" d="${path}"/>`;
  }).join('');

  $('compsG').innerHTML=state.comps.map(c=>{
    const d=DEFS[c.type],sel=state.selected===c.id;
    return `<g class="comp" data-id="${c.id}" transform="translate(${c.x},${c.y}) rotate(${c.rot} ${d.w/2} ${d.h/2})">
      ${sel?`<rect class="selbox" x="-7" y="-7" width="${d.w+14}" height="${d.h+14}" rx="11"/>`:''}
      ${d.draw(c,simOut||{})}
      ${d.terms.map((t,i)=>{
        const hl=state.wireStart&&state.wireStart.c===c.id&&state.wireStart.t===i;
        const desc=(d.termsDesc&&d.termsDesc[i])||'';
        return `<circle class="term ${hl?'term-hl':''}" data-id="${c.id}" data-t="${i}" cx="${t.x}" cy="${t.y}" r="${hl?6.5:5}"><title>${desc}</title></circle>`;
      }).join('')}
      <text class="comp-label" x="${d.lx||d.w/2}" y="${d.h+13}" text-anchor="middle">${c.label}</text></g>`;
  }).join('');

  $('canvasHint').style.display=state.comps.length?'none':'';
  renderInspector();
}

function setStatus(msgs){$('statusbar').innerHTML=msgs.map(m=>`<div class="msg ${m.type}">${m.text}</div>`).join('');}

/* ================= 2D INTERACTION ================= */
const svg=$('canvas');
function svgPoint(e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;return p.matrixTransform(svg.getScreenCTM().inverse());}
function relabel(){const cnt={};state.comps.forEach(c=>{cnt[c.type]=(cnt[c.type]||0)+1;c.label=DEFS[c.type].code+cnt[c.type];});}

let lastTap={id:null,t:0};
svg.addEventListener('pointerdown',e=>{
  const termEl=e.target.closest('.term'),compEl=e.target.closest('.comp'),wireEl=e.target.closest('.wire');
  const p=svgPoint(e);
  if(termEl&&(state.mode==='wire'||state.mode==='select')){
    const id=termEl.dataset.id,ti=+termEl.dataset.t;
    if(!state.wireStart)state.wireStart={c:id,t:ti};
    else{
      if(state.wireStart.c!==id||state.wireStart.t!==ti){
        state.wires.push({id:uid(),a:{...state.wireStart},b:{c:id,t:ti}});saveCircuit();
      }
      state.wireStart=null;$('ghostG').innerHTML='';
    }
    render();return;
  }
  if(state.mode==='place'&&state.placeType){
    const d=DEFS[state.placeType];
    const c={id:uid(),type:state.placeType,x:Math.max(0,Math.min(1400-d.w,Math.round((p.x-d.w/2)/13)*13)),
      y:Math.max(0,Math.min(720-d.h,Math.round((p.y-d.h/2)/13)*13)),rot:0,props:{...(d.props||{})},on:(d.code==='QF'||d.code==='QD'),tripped:false,blown:false,label:''};
    state.comps.push(c);relabel();state.selected=c.id;saveCircuit();render();
    if(currentViewMode==='3d')update3DWorkbench();
    return;
  }
  if(state.mode==='delete'){
    if(compEl){removeComp(compEl.dataset.id);return;}
    if(wireEl){state.wires=state.wires.filter(w=>w.id!==wireEl.dataset.wid);saveCircuit();render();if(currentViewMode==='3d')update3DWorkbench();return;}
  }
  if(compEl){
    state.selected=compEl.dataset.id;const c=compById(state.selected);
    state.drag={id:c.id,ox:p.x-c.x,oy:p.y-c.y,sx:c.x,sy:c.y,moved:false};
    try{svg.setPointerCapture(e.pointerId);}catch(err){}
    render();return;
  }
  if(!wireEl){state.selected=null;state.wireStart=null;$('ghostG').innerHTML='';render();}
});

svg.addEventListener('pointermove',e=>{
  const p=svgPoint(e);
  if(state.drag){
    const c=compById(state.drag.id);if(!c)return;
    c.x=Math.max(0,Math.min(1400-DEFS[c.type].w,Math.round((p.x-state.drag.ox)/13)*13));
    c.y=Math.max(0,Math.min(720-DEFS[c.type].h,Math.round((p.y-state.drag.oy)/13)*13));
    if(Math.abs(c.x-state.drag.sx)>2||Math.abs(c.y-state.drag.sy)>2)state.drag.moved=true;
    render();return;
  }
  if(state.wireStart){
    const c=compById(state.wireStart.c);if(!c)return;
    const a=termGlobal(c,state.wireStart.t);
    $('ghostG').innerHTML=`<path class="ghostwire" d="${wirePath(a,{x:p.x,y:p.y})}"/>`;
  }
});

svg.addEventListener('pointerup',()=>{
  if(state.drag){
    const id=state.drag.id,moved=state.drag.moved;
    if(moved){saveCircuit();if(currentViewMode==='3d')update3DWorkbench();}
    state.drag=null;
    if(!moved){
      const cc=compById(id);
      if(cc&&(cc.type==='button'||cc.type==='button_nc')&&simOut){momentaryPress(id);return;}
      const now=Date.now();
      if(lastTap.id===id&&now-lastTap.t<380){toggleComp(id);lastTap={id:null,t:0};}
      else lastTap={id,t:now};
    }
  }
});

svg.addEventListener('dblclick',e=>{const compEl=e.target.closest('.comp');if(!compEl)return;const cc=compById(compEl.dataset.id);if(cc&&(cc.type==='button'||cc.type==='button_nc')&&simOut)return;toggleComp(compEl.dataset.id);});
svg.addEventListener('contextmenu',e=>{
  e.preventDefault();state.mode='select';state.placeType=null;state.wireStart=null;
  document.body.className='';document.querySelectorAll('.lib-item').forEach(b=>b.classList.remove('active'));syncToolbar();render();
});

document.addEventListener('keydown',e=>{
  if(['INPUT','SELECT','TEXTAREA'].includes(e.target.tagName))return;
  if(e.key==='Escape'){
    state.mode='select';state.placeType=null;state.wireStart=null;state.selected=null;
    document.body.className='';document.querySelectorAll('.lib-item').forEach(b=>b.classList.remove('active'));syncToolbar();$('ghostG').innerHTML='';render();closeExportMenu();
  }
  if(e.key==='Delete'&&state.selected)removeComp(state.selected);
  if(e.key==='r'||e.key==='R'||e.key==='к')rotateSel();
  if(e.key==='w'||e.key==='W'||e.key==='ц')setMode('wire');
  if(e.key==='v'||e.key==='V'||e.key==='м')setMode('select');
  if(e.key==='Enter')powerOn();
});

function removeComp(id){
  state.comps=state.comps.filter(c=>c.id!==id);
  state.wires=state.wires.filter(w=>w.a.c!==id&&w.b.c!==id);
  if(state.selected===id)state.selected=null;relabel();saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
}
function rotateSel(){
  const c=compById(state.selected);if(!c){toast('Сначала выбери элемент');return;}
  c.rot=(c.rot+90)%360;saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
}
function toggleComp(id){
  const c=compById(id);if(!c)return;
  if(c.type==='switch'||c.type==='button')c.on=!c.on;
  else if(c.type==='breaker'){if(c.tripped){c.tripped=false;c.on=true;}else c.on=!c.on;}
  else if(c.type==='fuse'&&c.blown){c.blown=false;toast('Предохранитель заменён ✓');}
  else return;
  saveCircuit();if(simOut)runSim();else render();
  if(currentViewMode==='3d')update3DWorkbench();
}
function clearAll(){
  if(!state.comps.length&&!state.wires.length)return;
  state.comps=[];state.wires=[];state.selected=null;simOut=null;lastRes=null;
  $('formulaBar').innerHTML='';saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
  setStatus([{type:'info',text:'Схема очищена'}]);
}

/* ================= INSPECTOR ================= */
function explainComp(c){
  if(!simOut||!lastRes)return '';
  const e=lastRes.elemRes&&lastRes.elemRes.find(x=>x.id===c.id);
  let h='';
  if(c.type==='ground'||c.type==='pe_bus'){
    h+=`<b>Защитное заземление PE:</b><br>Потенциал шины: <b>0.0 В (Земля)</b><br>Ток через заземлитель: <b>${fmt(lastRes.peCurrent||0)} А</b><br>Напряжение прикосновения безопасно.`;
  }else if(c.type==='diode'||c.type==='led'){
    const dInf=lastRes.diodesInfo&&lastRes.diodesInfo.find(x=>x.id===c.id);
    if(dInf){
      h+=`<b>Полярность и P-N переход:</b><br>Анод (+) → Катод (−)<br>Состояние: <b>${dInf.on?'ОТКРЫТ (ток течёт)':'ЗАПЕРТ'}</b><br>Ток через диод: <b>${fmt(Math.abs(dInf.current))} А</b>`;
    }
  }else if(c.type==='ammeter'&&e){
    h+=`<b>Как получилось:</b><br>Ток цепи проходит через амперметр последовательно:<br>I = ${fmt(Math.abs(e.current))} А`;
  }else if(c.type==='voltmeter'&&e){
    h+=`<b>Как получилось:</b><br>Вольтметр измеряет падение напряжения:<br>U = ${fmt(Math.abs(e.voltage))} В`;
  }else if(['lamp','resistor','motor'].includes(c.type)&&e&&Math.abs(e.current)>1e-4){
    const I=Math.abs(e.current),R=+c.props.R||1;
    h+=`<b>Как получилось:</b><br>I = ${fmt(I)} А<br>U = I·R = ${fmt(I)}·${R} = <b>${fmt(I*R)} В</b><br>P = I²·R = ${fmt(I*I*R)} Вт`;
  }else if(c.type==='battery'&&lastRes.battRes){
    const b=lastRes.battRes.find(x=>x.id===c.id);
    if(b)h+=`<b>Источник питания:</b> U = ${c.props.V} В, ток I = ${fmt(Math.abs(b.current))} А<br>Анод (−), Катод (+)<br>Мощность P = ${fmt(Math.abs(b.current)*c.props.V)} Вт`;
  }
  return h?`<div class="insp-math">${h}</div>`:'';
}

function renderInspector(){
  const el=$('inspector'),c=compById(state.selected);
  if(!c){
    el.innerHTML=`<div class="insp-empty">
      <h3>🛠 Управление конструктором</h3>
      <ol>
        <li>Кликни элемент в библиотеке слева, затем на поле</li>
        <li>Соединяй клеммы проводниками (клик по кружку ◦)</li>
        <li>Включай «🧊 3D Стенд» или «🔬 3D Анатомия» вверху</li>
        <li>Нажми «⚡ Включить питание» для запуска физики</li>
      </ol>
      <h3>🏷 Обозначения выводов</h3>
      <ul>
        <li><b>АНОД (+)</b> — положительный вывод диода/LED</li>
        <li><b>КАТОД (−)</b> — отрицательный вывод диода/LED (полоса)</li>
        <li><b>PE</b> — защитное заземление (зелено-желтый провод, 0 В)</li>
      </ul>
    </div>`;
    return;
  }

  const d=DEFS[c.type];
  let h=`<div class="insp">
    <h3>${d.name} <span class="badge ${c.type==='ground'?'pe':''}">${c.label}</span></h3>
    <p class="insp-info">${d.info}</p>`;
  h+=explainComp(c);

  (d.fields||[]).forEach(([key,label,min,max])=>{
    h+=`<label>${label}</label><input type="number" min="${min}" max="${max}" step="any" value="${c.props[key]}" data-id="${c.id}" data-prop="${key}" class="prop-inp">`;
  });

  h+=`<div class="insp-btns">
    <button class="ib accent" onclick="openAnatomyFromInspector()">🔬 3D Анатомия и физика аппарата</button>`;
  if(c.type==='switch'||c.type==='button')h+=`<button class="ib ${c.on?'green':''}" onclick="toggleComp('${c.id}')">${c.on?'✅ Включен — выключить':'⭘ Выключен — включить'}</button>`;
  if(c.type==='breaker')h+=c.tripped?`<button class="ib red" onclick="toggleComp('${c.id}')">⚠️ Сработал — сбросить</button>`:`<button class="ib ${c.on?'green':''}" onclick="toggleComp('${c.id}')">${c.on?'✅ Включен — отключить':'⭘ Отключен — включить'}</button>`;
  if(c.type==='fuse'&&c.blown)h+=`<button class="ib red" onclick="toggleComp('${c.id}')">🔥 Сгорел — заменить</button>`;
  h+=`<button class="ib" onclick="rotateSel()">⟳ Повернуть на 90°</button>
      <button class="ib red" onclick="removeComp('${c.id}')">🗑 Удалить элемент</button>
  </div></div>`;
  el.innerHTML=h;

  el.querySelectorAll('.prop-inp').forEach(inp=>inp.addEventListener('change',()=>{
    const cc=compById(inp.dataset.id);if(!cc)return;
    let v=parseFloat(inp.value);const f=(DEFS[cc.type].fields||[]).find(f=>f[0]===inp.dataset.prop);
    if(isNaN(v))v=f?+f[2]:1;
    if(f)v=Math.max(f[2],Math.min(f[3],v));
    cc.props[inp.dataset.prop]=v;saveCircuit();if(simOut)runSim();else render();
    if(currentViewMode==='3d')update3DWorkbench();
  }));
}

function openAnatomyFromInspector(){
  if(!state.selected)return;
  const c=compById(state.selected);if(!c)return;
  goPage('anatomy3d');
  setAnatomyApparatus(c.type);
}

/* ================= EXAMPLES ================= */
function exAdd(type,x,y,props){
  const d=DEFS[type];
  const c={id:uid(),type,x,y,rot:0,props:{...(d.props||{}),...(props||{})},on:(d.code==='QF'||d.code==='QD'),tripped:false,blown:false,label:''};
  state.comps.push(c);return c;
}
function exWire(a,ta,b,tb){state.wires.push({id:uid(),a:{c:a.id,t:ta},b:{c:b.id,t:tb}});}

function loadExample(n){
  simOut=null;lastRes=null;state.comps=[];state.wires=[];state.selected=null;$('formulaBar').innerHTML='';
  if(n===1){
    const gb=exAdd('battery',140,330),sa=exAdd('switch',400,330),hl=exAdd('lamp',660,330);
    exWire(gb,1,sa,0);exWire(sa,1,hl,0);exWire(hl,1,gb,0);
    setStatus([{type:'info',text:'📂 Пример «Свет»: замкни выключатель (двойной клик) и нажми «⚡ Включить питание».'}]);
  }else if(n===2){
    const gb=exAdd('battery',110,420),sb=exAdd('button',350,180),k=exAdd('relay',620,150),hl=exAdd('lamp',950,420);
    exWire(gb,1,sb,0);exWire(sb,1,k,0);exWire(k,1,gb,0);
    exWire(gb,1,k,2);exWire(k,3,hl,0);exWire(hl,1,gb,0);
    setStatus([{type:'info',text:'📂 Пример «Реле»: нажми кнопку и включи питание.'}]);
  }else if(n===3){
    const gb=exAdd('battery',90,340),qf=exAdd('breaker',320,340),a=exAdd('ammeter',560,340),m=exAdd('motor',800,340),v=exAdd('voltmeter',800,520);
    exWire(gb,1,qf,0);exWire(qf,1,a,0);exWire(a,1,m,0);exWire(m,1,gb,0);
    exWire(v,0,m,0);exWire(v,1,m,1);
    setStatus([{type:'info',text:'📂 Пример «Мотор + защита»: включи питание — приборы покажут значения.'}]);
  }else if(n===4){
    const g=exAdd('acsource',120,330,{E:12,f:50}),sa=exAdd('switch',350,190),hl=exAdd('lamp',600,190),os=exAdd('scope',600,460);
    sa.on=true;
    exWire(g,1,sa,0);exWire(sa,1,hl,0);exWire(hl,1,g,0);
    exWire(os,0,hl,0);exWire(os,1,hl,1);
    setStatus([{type:'info',text:'📂 «Переменный ток + осциллограф»: кликни по осциллографу — увидишь синусоиду!'}]);
  }else if(n===5){
    const g=exAdd('acsource',120,330,{E:12,f:50}),vd=exAdd('diode',360,200),r=exAdd('resistor',620,200,{R:47}),os=exAdd('scope',620,460);
    exWire(g,1,vd,0);exWire(vd,1,r,0);exWire(r,1,g,0);
    exWire(os,0,r,0);exWire(os,1,r,1);
    setStatus([{type:'info',text:'📂 «Диодный выпрямитель»: ток идёт только от Анода к Катоду, полуволна срезана!'}]);
  }else if(n===6){
    // New Example 6: Grounding PE & Fault Protection
    const gb=exAdd('battery',100,340,{V:24});
    const qf=exAdd('breaker',320,340);
    const m=exAdd('motor',580,340);
    const pe=exAdd('ground',580,520,{Rg:4});
    const sw=exAdd('switch',820,340); // fault simulation switch
    exWire(gb,1,qf,0);exWire(qf,1,m,0);exWire(m,1,gb,0);
    // Connect PE to battery minus and to motor chassis ground
    exWire(pe,0,gb,0);
    exWire(sw,0,qf,1);exWire(sw,1,pe,0); // switch shorts phase to PE!
    setStatus([{type:'info',text:'📂 Пример «Защитное заземление PE»: замкни выключатель SA (пробой фазы на корпус) и включи питание — автомат QF мгновенно выбьет, защитив цепь!'}]);
  }else if(n===7){
    // New Example 7: Anode & Cathode polarity demonstration
    const gb=exAdd('battery',120,340,{V:12});
    const vd=exAdd('diode',380,340);
    const led=exAdd('led',620,340);
    const r=exAdd('resistor',860,340,{R:220});
    exWire(gb,1,vd,0); // Plus to Anode
    exWire(vd,1,led,0); // Cathode to LED Anode
    exWire(led,1,r,0); // LED Cathode to Resistor
    exWire(r,1,gb,0); // Resistor to Minus
    setStatus([{type:'info',text:'📂 Пример «Катод и Анод»: ток течёт в прямом направлении через Анод (+) в Катод (−). Светодиод горит!'}]);
  }
  relabel();saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
}

/* ================= THEORY ================= */
const THEORY=[
{sec:'Основные законы',icon:'⚖️',sub:'Фундамент электротехники',items:[
 {t:'Закон Ома для участка цепи',f:'$$I=\\dfrac{U}{R}$$',x:'Ток прямо пропорционален напряжению и обратно пропорционален сопротивлению.'},
 {t:'Закон Джоуля–Ленца',f:'$$Q=I^2 R t$$',x:'Тепловое действие тока. На этом принципе работают лампы накаливания, обогреватели и плавкие предохранители.'},
 {t:'Мощность постоянного тока',f:'$$P=UI=I^2R=\\dfrac{U^2}{R}$$',x:'Мощность [Вт]. Выделяется на активных сопротивлениях нагрузки.'},
 {t:'Первый закон Кирхгофа (узлы)',f:'$$\\sum I_{вх}=\\sum I_{вых}$$',x:'Сумма токов, входящих в узел, равна сумме выходящих токов.'}
]},
{sec:'Полярность, Катод и Анод',icon:'⚡',sub:'Физика движения зарядов',items:[
 {t:'Катод и Анод в полупроводниках (Диоды / LED)',f:'$$\\text{Анод (+)} \\to \\text{Катод (−)}$$',x:'В диодах <b>Анод</b> соединён с P-областью (дырки), а <b>Катод</b> — с N-областью (электроны, серебристая полоска). Ток течёт от Анода к Катоду! Физические электроны движутся навстречу.'},
 {t:'Катод и Анод в батарее при разряде',f:'$$\\text{Анод (−)} \\to \\text{Катод (+)}$$',x:'При разряде аккумулятора отрицательный полюс является <b>Анодом</b> (окисление, отдача e⁻ во внешнюю цепь), а положительный — <b>Катодом</b> (приём e⁻).'},
 {t:'Электронный луч в Осциллографе (ЭЛТ)',f:'$$e^-: \\text{Катод} \\to \\text{Анод (Экран)}$$',x:'Подогреваемый катод испускает электроны (термоэмиссия), а ускоряющий анод фокусирует луч на люминофор экрана.'}
]},
{sec:'Заземление и электробезопасность',icon:'🛡️',sub:'Защита жизни людей и оборудования (ПУЭ)',items:[
 {t:'Защитное заземление (PE)',f:'$$R_з \\le 4\\ \\text{Ом}$$',x:'Преднамеренное электрическое соединение металлических корпусов оборудования с землёй. Отводит ток повреждения в грунт.'},
 {t:'Напряжение прикосновения',f:'$$U_{пр} = I_h \\cdot R_h \\le 50\\ \\text{В}$$',x:'При наличии заземления потенциал корпуса снижается до безопасного значения, а защита (QF/УЗО) мгновенно отключает сеть.'},
 {t:'Цветовая маркировка проводников',f:'$$L:\\text{коричн./черн.}\\;N:\\text{синий}\\;PE:\\text{жёлто-зелёный}$$',x:'Проводник PE всегда жёлто-зелёный. Его запрещено разрывать выключателями!'}
]},
{sec:'Переменный ток и радиоэлементы',icon:'〰️',sub:'Синусоида, реактивные сопротивления',items:[
 {t:'Действующие значения AC',f:'$$I=\\dfrac{I_m}{\\sqrt2},\\qquad U=\\dfrac{U_m}{\\sqrt2}$$',x:'220 В в розетке — действующее значение. Амплитудное значение ≈ 311 В при частоте 50 Гц.'},
 {t:'Реактивное сопротивление конденсатора',f:'$$X_C=\\dfrac{1}{2\\pi f C}$$',x:'Конденсатор не пропускает постоянный ток, но проводит переменный ток тем лучше, чем выше частота.'},
 {t:'Индуктивное сопротивление катушки',f:'$$X_L=2\\pi f L$$',x:'Катушка сопротивляется изменениям переменного тока за счёт явления самоиндукции.'}
]}
];

function renderTheory(){
  const esc=t=>t.replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;');
  $('theoryWrap').innerHTML=THEORY.map(s=>`
    <div class="theory-sec"><div class="sec-title"><div class="ico">${s.icon}</div>${s.sec}</div>
      <div class="sec-sub">${s.sub}</div>
      <div class="th-grid">${s.items.map(i=>`<div class="th-card"><h3>${i.t}</h3><div class="th-formula" data-tex="${esc(i.f.replace(/^\$\$|\$\$$/g,''))}"></div><p>${i.x}</p></div>`).join('')}
      </div></div>`).join('');
  renderFormulas();
}

/* ================= LABS ================= */
const LABS=[
{id:'l1',icon:'💡',t:'Задание 1. Зажги лампу',d:'Собери: Источник → Выключатель → Лампа → обратно к источнику.',check:x=>x.sim&&x.sim.lit.size>=1&&!x.sim.short},
{id:'l2',icon:'🔆',t:'Задание 2. Две лампы параллельно',d:'Две лампы параллельно одному источнику — обе горят.',check:x=>x.sim&&x.sim.lit.size>=2&&!x.sim.short},
{id:'l3',icon:'🛡️',t:'Задание 3. Защита автоматом',d:'Автомат в цепи, лампа горит, автомат не сработал.',check:x=>x.sim&&x.sim.lit.size>=1&&!x.sim.short&&x.comps.some(c=>c.type==='breaker'&&c.on&&!c.tripped)},
{id:'l4',icon:'⚡',t:'Задание 4. Испытай защиту при КЗ',d:'Соедини клеммы источника напрямую проводом — защита должна сработать.',check:x=>x.sim&&x.sim.protection},
{id:'l5',icon:'🔘',t:'Задание 5. Релейное управление',d:'Кнопка → катушка реле, контакт реле → лампа.',check:x=>x.sim&&x.sim.lit.size>=1&&Object.values(x.sim.relays).some(v=>v)},
{id:'l6',icon:'📊',t:'Задание 6. Измерения',d:'Амперметр последовательно, вольтметр параллельно — оба показывают значения.',check:x=>x.sim&&x.sim.lit.size+x.sim.motors.size>=1&&Object.values(x.sim.readA).some(v=>+v>0.01)&&Object.values(x.sim.readV).some(v=>+v>0.5)},
{id:'l7',icon:'⚙️',t:'Задание 7. Запусти двигатель',d:'Источник → автомат → двигатель. Двигатель вращается.',check:x=>x.sim&&x.sim.motors.size>=1&&!x.sim.short},
{id:'l8',icon:'🟢',t:'Задание 8. Диод и светодиод',d:'Источник → резистор → светодиод. Горит при правильной полярности (Анод к плюсу).',check:x=>x.sim&&x.sim.leds.size>=1&&!x.sim.short},
{id:'l9',icon:'📺',t:'Задание 9. Осциллограф и синусоида',d:'Генератор ~ + нагрузка + осциллограф. Осциллограф должен записать сигнал.',check:x=>x.sim&&!x.sim.short&&x.comps.some(c=>c.type==='acsource')&&x.comps.some(c=>c.type==='scope')&&x.sim.scopeAny},
{id:'l10',icon:'〰️',t:'Задание 10. Диодный выпрямитель',d:'Генератор ~ → Диод → Резистор: ток идёт, полуволна срезана.',check:x=>x.sim&&!x.sim.short&&x.comps.some(c=>c.type==='acsource')&&x.comps.some(c=>c.type==='diode')&&x.sim.diodeFlow},
{id:'l11',icon:'🛡️',t:'Задание 11. Защитное заземление (PE)',d:'Собери цепь с элементом «Заземление (PE)», подключи его к контуру питания. Убедись, что ток заземления зафиксирован.',check:x=>x.comps.some(c=>c.type==='ground'||c.type==='pe_bus')&&x.sim&&!x.sim.short&&x.sim.flowing},
{id:'l12',icon:'⚡',t:'Задание 12. Срабатывание защиты при пробое на PE',d:'Вызови замыкание фазы на провод заземления PE — автомат QF должен мгновенно обесточить схему.',check:x=>x.sim&&x.sim.protection&&x.comps.some(c=>c.type==='ground'||c.type==='pe_bus')}
];

let labDone={};try{labDone=JSON.parse(getCookie('energolab_labs')||'{}');}catch(e){labDone={};}
function renderLabs(){
  $('labsWrap').innerHTML=LABS.map((l,i)=>`
    <div class="lab-card ${labDone[l.id]?'done':''}" id="lab-${l.id}">
      <div class="lab-num">${String(i+1).padStart(2,'0')}</div>
      <span class="ico">${l.icon}</span><h3>${l.t}</h3><p>${l.d}</p>
      <div class="lab-status" id="labst-${l.id}">${labDone[l.id]?'✅ Выполнено':''}</div>
      <div class="lab-btns"><button class="lb primary" onclick="checkLab('${l.id}')">🔍 Проверить</button>
      <button class="lb" onclick="goPage('builder')">🛠 В конструктор</button></div>
    </div>`).join('');
}
function checkLab(id){
  runSim();
  const l=LABS.find(x=>x.id===id);
  const ok=l.check({sim:simOut,comps:state.comps});
  const el=$('labst-'+id);
  if(ok){
    el.textContent='✅ Выполнено! Отличная работа!';el.className='lab-status ok';
    labDone[id]=true;setCookie('energolab_labs',JSON.stringify(labDone));$('lab-'+id).classList.add('done');toast('🎉 Задание выполнено!');
  }else{
    el.textContent='❌ Пока не получилось — собери схему и включи питание';el.className='lab-status fail';
  }
}

/* ================= NAVIGATION ================= */
function goPage(p){
  document.querySelectorAll('.page').forEach(x=>x.classList.remove('active'));
  document.querySelectorAll('.tab-main').forEach(x=>x.classList.remove('active'));
  const pageEl=$('page-'+p);
  if(pageEl)pageEl.classList.add('active');
  const tabEl=document.querySelector(`.tab-main[data-p="${p}"]`);
  if(tabEl)tabEl.classList.add('active');
  if(p==='builder'||p==='anatomy3d'||p==='board')window.scrollTo(0,0);

  if(p==='builder'){
    if(currentViewMode==='3d'){
      setTimeout(()=>{onResize3D();update3DWorkbench();},60);
    }else{
      setTimeout(render,60);
    }
  }else if(p==='board'){
    setTimeout(()=>{if(!bdReady)bdInit();else{bdResize();bdRender();}bdMenuShow();},60);
  }else if(p==='anatomy3d'){
    setTimeout(()=>{
      if(!anReady)init3DAnatomy();
      else{onResizeAnatomy();loadAnatomyType(anCurrentType,anCurrentStepIdx);}
    },60);
  }
  renderMath();
}

function renderMath(){
  renderFormulas();
  if(window.renderMathInElement){try{renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'\\(',right:'\\)',display:false}],throwOnError:false,strict:'ignore'});}catch(e){console.warn(e);}}
}
/* Formulas: KaTeX once it has loaded, otherwise a built-in renderer (fractions,
   powers, indices, Greek letters) so a formula never shows up as raw TeX code. */
function renderFormulas(){
  document.querySelectorAll('[data-tex]').forEach(el=>{
    const tex=el.getAttribute('data-tex');
    if(window.katex){
      if(el.dataset.done==='katex')return;
      try{katex.render(tex,el,{displayMode:true,throwOnError:false,strict:'ignore'});el.dataset.done='katex';return;}catch(e){}
    }
    if(!el.dataset.done){el.innerHTML='<span class="tx">'+texToHtml(tex)+'</span>';el.dataset.done='plain';}
  });
}
function texToHtml(src){
  const SYM={cdot:'·',times:'×',le:'≤',ge:'≥',leq:'≤',geq:'≥',approx:'≈',ne:'≠',to:'→',rightarrow:'→',pi:'π',Omega:'Ω',omega:'ω',Delta:'Δ',varphi:'φ',phi:'φ',alpha:'α',beta:'β',mu:'μ',sum:'Σ ',infty:'∞',pm:'±',circ:'°',
    qquad:'<span class="tx-sp2"></span>',quad:'<span class="tx-sp"></span>',',':' ',';':' ',' ':' ',':':' ','!':'',cos:'cos',sin:'sin',left:'',right:''};
  let i=0;
  const esc=c=>c==='<'?'&lt;':(c==='>'?'&gt;':(c==='&'?'&amp;':c));
  const group=()=>{
    while(src[i]===' ')i++;
    if(src[i]==='{'){i++;const out=parse('}');i++;return out;}
    if(src[i]==='\\')return cmd();
    return esc(src[i++]||'');
  };
  const cmd=()=>{
    i++;let name='';
    if(/[a-zA-Z]/.test(src[i]||'')){while(/[a-zA-Z]/.test(src[i]||''))name+=src[i++];}else name=src[i++]||'';
    if(name==='frac'||name==='dfrac'||name==='tfrac'){const a=group(),b=group();return `<span class="tx-fr"><span>${a}</span><span>${b}</span></span>`;}
    if(name==='sqrt'){return `√<span class="tx-sq">${group()}</span>`;}
    if(name==='text'||name==='mathrm'||name==='mathbf'||name==='operatorname')return `<span class="tx-t">${group()}</span>`;
    if(name in SYM)return SYM[name];
    return name;
  };
  const parse=stop=>{
    let out='';
    while(i<src.length&&src[i]!==stop){
      const c=src[i];
      if(c==='\\')out+=cmd();
      else if(c==='^'){i++;out+=`<sup>${group()}</sup>`;}
      else if(c==='_'){i++;out+=`<sub>${group()}</sub>`;}
      else if(c==='{'){i++;out+=parse('}');i++;}
      else if(c==='='){out+=' = ';i++;}
      else{out+=esc(c);i++;}
    }
    return out;
  };
  return parse(null);
}

/* ================= INITIALIZATION ================= */
function initApp(){
  // each part is isolated: one failing section must not leave the rest of the app empty
  const step=(name,fn)=>{try{fn();}catch(e){console.error('initApp: '+name,e);}};
  step('library',buildLib);
  step('theory',renderTheory);
  step('labs',renderLabs);
  step('quiz',renderQuizSetup);
  step('circuit',()=>{if(!loadCircuit())loadExample(1);});
  step('render',render);
  setTimeout(renderMath,300);
}
"""
