# -*- coding: utf-8 -*-
"""
Builder additions: momentary START/STOP presses, inspector controls for the new
apparatus (RCD test, thermal reset, socket fault), real-life example circuits,
new labs and «Найди и исправь ошибку» tasks with automatic checking.
"""

UI2_JS = r"""
/* ================= MOMENTARY BUTTONS ================= */
function momentaryPress(id){
  const c=compById(id);if(!c)return;
  c.on=true;if(simOut)runSim();else render();
  if(currentViewMode==='3d')update3DWorkbench();
  clearTimeout(momentaryPress.t);
  momentaryPress.t=setTimeout(()=>{c.on=false;if(simOut)runSim();else render();if(currentViewMode==='3d')update3DWorkbench();},700);
}
function rcdTest(id){
  const c=compById(id);if(!c||!c.on||c.tripped){toast('Сначала включи УЗО');return;}
  c.tripped=true;c.on=false;saveCircuit();
  toast('🧪 ТЕСТ: кнопка «Т» создала искусственную утечку — УЗО отключилось, значит исправно. Проверять раз в месяц.');
  if(simOut)runSim();else render();if(currentViewMode==='3d')update3DWorkbench();
}
function socketFault(id){
  const c=compById(id);if(!c)return;
  c.props.fault=c.props.fault?0:1;saveCircuit();
  toast(c.props.fault?'⚡ Пробой изоляции: фаза касается металлического корпуса прибора':'Изоляция прибора исправна');
  if(simOut)runSim();else render();if(currentViewMode==='3d')update3DWorkbench();
}

/* ================= TOGGLE / INSPECTOR FOR NEW APPARATUS ================= */
const _toggleCompBase=toggleComp;
toggleComp=function(id){
  const c=compById(id);if(!c)return;
  if(c.type==='wallswitch'||c.type==='button_nc')c.on=!c.on;
  else if(c.type==='rcd'){if(c.tripped){c.tripped=false;c.on=true;toast('УЗО взведено');}else c.on=!c.on;}
  else if(c.type==='thermal'){if(!c.tripped){toast('Тепловое реле не сработало — сбрасывать нечего');return;}c.tripped=false;toast('🔄 Тепловое реле сброшено (Reset)');}
  else if(c.type==='led'&&c.blown){c.blown=false;toast('Светодиод заменён ✓');}
  else if(c.type==='socket'){socketFault(id);return;}
  else{if(c.type==='breaker'&&c.tripped)c.tripWhy='';return _toggleCompBase(id);}
  saveCircuit();if(simOut)runSim();else render();
  if(currentViewMode==='3d')update3DWorkbench();
};

const _explainCompBase=explainComp;
explainComp=function(c){
  if(!simOut||!lastRes)return _explainCompBase(c);
  const es=(lastRes.elemRes||[]).filter(x=>x.id===c.id),cur=k=>{const e=es.find(x=>x.kind===k);return e?Math.abs(e.current):0;};
  let h='';
  if(c.type==='rcd'){const L=cur('rcdL'),N=cur('rcdN');
    h=`<b>Что видит УЗО:</b><br>Ток в фазе L: <b>${fmt(L)} А</b><br>Ток в нуле N: <b>${fmt(N)} А</b><br>Разница (утечка): <b>${Math.round(Math.abs(L-N)*1000)} мА</b> из ${c.props.Idn||30} мА допустимых`;}
  else if(c.type==='breaker'){const I=cur('breaker'),In=+c.props.In||16;
    h=`<b>Ток через автомат:</b> ${fmt(I)} А<br>Номинал Iн = ${In} А<br>Перегрузка: > ${fmt(1.45*In)} А · КЗ: > ${5*In} А`;}
  else if(c.type==='thermal'){const I=cur('thermal'),Is=+c.props.Iset||4;
    h=`<b>Ток двигателя:</b> ${fmt(I)} А<br>Уставка: ${Is} А, срабатывание > ${fmt(1.2*Is)} А<br>Контакт 95–96: <b>${c.tripped?'РАЗОМКНУТ':'замкнут'}</b>`;}
  else if(c.type==='meter'){h=`<b>Мощность:</b> P = U·I = 230 · ${fmt(cur('meter'))} = <b>${(simOut.readP||{})[c.id]||0} Вт</b><br>За час: ${(((simOut.readP||{})[c.id]||0)/1000).toFixed(2)} кВт·ч`;}
  else if(c.type==='human'){const I=cur('human');h=`<b>Ток через тело:</b> ${Math.round(I*1000)} мА<br>I = U / R = ${fmt(I*1000)} В / 1000 Ом<br>${I>0.05?'☠️ смертельно':(I>0.01?'⚠️ неотпускающий ток':'ощущение покалывания или ничего')}`;}
  else if(c.type==='socket'){const I=cur('socket');h=`<b>Прибор в розетке:</b> ${fmt(I)} А, ${Math.round(I*230)} Вт${c.props.fault?`<br>Ток пробоя на корпус: <b>${fmt(cur('fault'))} А</b>`:''}`;}
  else if(c.type==='contactor'){const e=es.find(x=>x.kind==='coil');h=`<b>Катушка A1–A2:</b> ${fmt(Math.abs(e?e.voltage:0))} В из ${c.props.U||230} В<br>Притягивается при ≥ ${Math.round(0.7*(c.props.U||230))} В<br>Состояние: <b>${simOut.relays&&simOut.relays[c.id]?'ВКЛЮЧЁН':'отпущен'}</b>`;}
  return h?`<div class="insp-math">${h}</div>`:_explainCompBase(c);
};

const _renderInspectorBase=renderInspector;
renderInspector=function(){
  _renderInspectorBase();
  const c=compById(state.selected);if(!c)return;
  const box=document.querySelector('#inspector .insp-btns');if(!box)return;
  let h='';
  if(c.type==='button')h+=`<button class="ib accent" onclick="momentaryPress('${c.id}')">👆 Нажать кратко (как рукой)</button>`;
  if(c.type==='button_nc')h+=`<button class="ib red" onclick="momentaryPress('${c.id}')">👆 Нажать СТОП (кратко)</button>`;
  if(c.type==='wallswitch')h+=`<button class="ib ${c.on?'green':''}" onclick="toggleComp('${c.id}')">${c.on?'✅ Включён — выключить':'⭘ Выключен — включить'}</button>`;
  if(c.type==='rcd'){
    h+=c.tripped?`<button class="ib red" onclick="toggleComp('${c.id}')">⚠️ Сработало — взвести</button>`:`<button class="ib ${c.on?'green':''}" onclick="toggleComp('${c.id}')">${c.on?'✅ Включено — отключить':'⭘ Отключено — включить'}</button>`;
    h+=`<button class="ib" onclick="rcdTest('${c.id}')">🧪 Кнопка «Т» (тест УЗО)</button>`;
  }
  if(c.type==='thermal'&&c.tripped)h+=`<button class="ib red" onclick="toggleComp('${c.id}')">🔄 Reset — сбросить реле</button>`;
  if(c.type==='socket')h+=`<button class="ib ${c.props.fault?'red':''}" onclick="socketFault('${c.id}')">${c.props.fault?'⚡ Пробой на корпус — убрать':'⚡ Устроить пробой на корпус'}</button>`;
  if(c.type==='led'&&c.blown)h+=`<button class="ib red" onclick="toggleComp('${c.id}')">🔄 Заменить сгоревший светодиод</button>`;
  box.insertAdjacentHTML('afterbegin',h);
};

/* ================= HELPERS: connectivity ================= */
function netKeys(){
  const parent={},K=(c,t)=>c+'#'+t;
  const find=k=>{if(!(k in parent))parent[k]=k;while(parent[k]!==k){parent[k]=parent[parent[k]];k=parent[k];}return k;};
  const uni=(a,b)=>{a=find(a);b=find(b);if(a!==b)parent[a]=b;};
  state.wires.forEach(w=>uni(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));
  state.comps.forEach(c=>{if(c.type==='wago'){uni(K(c.id,0),K(c.id,1));uni(K(c.id,1),K(c.id,2));}});
  return{same:(a,ta,b,tb)=>find(K(a,ta))===find(K(b,tb)),wired:(a,t)=>state.wires.some(w=>(w.a.c===a&&w.a.t===t)||(w.b.c===a&&w.b.t===t))};
}
const byType=t=>state.comps.filter(c=>c.type===t);

/* ================= EXAMPLES 8–10: real installations ================= */
function buildMotorStart(opts){
  opts=opts||{};
  const ms=exAdd('mains',40,300),qf=exAdd('breaker',220,150,{In:16});
  const km=exAdd('contactor',640,286,{U:230}),kk=exAdd('thermal',880,268,{Iset:4}),m=exAdd('motor',1170,272,{R:66});
  const sb1=exAdd(opts.stopNO?'button':'button_nc',300,560),sb2=exAdd('button',520,560);
  exWire(ms,0,qf,0);
  exWire(qf,1,km,2);exWire(km,3,kk,0);exWire(kk,1,m,0);exWire(m,1,ms,1);   // power circuit
  exWire(qf,1,kk,2);exWire(kk,3,sb1,0);exWire(sb1,1,sb2,0);exWire(sb2,1,km,0);exWire(km,1,ms,1); // control circuit
  if(!opts.noHold){exWire(km,4,sb2,0);exWire(km,5,sb2,1);}                    // self-hold 13–14 ∥ ПУСК
  return{ms,qf,km,kk,m,sb1,sb2};
}
function buildRcdSocket(opts){
  opts=opts||{};
  const ms=exAdd('mains',40,300),pi=exAdd('meter',220,120),qf=exAdd('breaker',420,120,{In:16});
  const xs=exAdd('socket',900,300,opts.fault?{fault:1}:{});
  let rcd=null;
  exWire(ms,0,pi,0);exWire(pi,1,qf,0);
  if(opts.noRcd){exWire(qf,1,xs,0);exWire(ms,1,xs,1);}
  else{rcd=exAdd('rcd',620,286);exWire(qf,1,rcd,0);exWire(ms,1,rcd,1);exWire(rcd,2,xs,0);exWire(rcd,3,xs,1);}
  if(!opts.noPE)exWire(ms,2,xs,2);
  return{ms,pi,qf,rcd,xs};
}
const _loadExampleBase=loadExample;
loadExample=function(n){
  if(n<8)return _loadExampleBase(n);
  simOut=null;lastRes=null;state.comps=[];state.wires=[];state.selected=null;$('formulaBar').innerHTML='';
  if(n===8){
    buildMotorStart();
    setStatus([{type:'info',text:'📂 Пуск двигателя через магнитный пускатель. Силовая цепь: QF → KM (1L1–2T1) → тепловое реле KK → двигатель. Цепь управления: QF → 95–96 KK → СТОП (NC) → ПУСК (NO) → катушка A1–A2. Блок-контакт 13–14 стоит параллельно ПУСК.'},
      {type:'info',text:'👉 Нажми «⚡ Питание», затем кликни по кнопке ПУСК — двигатель запустится и продолжит работать после отпускания. СТОП — остановит. Уменьши сопротивление двигателя до 8 Ом (заклинивание) — сработает тепловое реле.'}]);
  }else if(n===9){
    buildRcdSocket();
    setStatus([{type:'info',text:'📂 Розеточная группа: ввод → счётчик PI → автомат QF 16 А → УЗО 30 мА → розетка с PE. Нажми «⚡ Питание» — прибор работает, счётчик показывает мощность.'},
      {type:'info',text:'👉 Выбери розетку и нажми «Устроить пробой на корпус» — ток уйдёт в PE, мимо нуля, и УЗО отключит линию.'}]);
  }else if(n===10){
    const r=buildRcdSocket();
    const h=exAdd('human',1000,520),g=exAdd('ground',1180,600);
    exWire(h,0,r.xs,0);exWire(h,1,g,0);
    setStatus([{type:'info',text:'📂 Касание фазы: человек одной рукой коснулся фазного провода у розетки, ногами стоит на земле. Нажми «⚡ Питание» — УЗО увидит утечку через тело и отключит.'},
      {type:'info',text:'👉 Потом удали УЗО QD1, соедини QF1 напрямую с розеткой и включи снова — увидишь, какой ток пойдёт через человека без УЗО.'}]);
  }
  relabel();saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
};

/* ================= LABS: build tasks + «find the mistake» ================= */
LABS.push(
{id:'l13',icon:'🔁',t:'Задание 13. Пуск двигателя с самоподхватом',d:'Пускатель KM, кнопки СТОП (NC) и ПУСК (NO), блок-контакт 13–14 параллельно ПУСК. Двигатель должен работать, когда ПУСК уже отпущена.',ex:8,
 check:x=>x.sim&&x.sim.motors.size>=1&&x.comps.some(c=>c.type==='contactor')&&x.comps.filter(c=>c.type==='button').every(c=>!c.on)},
{id:'l14',icon:'🌡',t:'Задание 14. Тепловое реле спасает двигатель',d:'В схеме пуска уменьши сопротивление двигателя (заклинивание) — тепловое реле KK должно разорвать 95–96 и остановить двигатель.',ex:8,
 check:x=>x.comps.some(c=>c.type==='thermal'&&c.tripped)&&x.comps.some(c=>c.type==='motor')},
{id:'l15',icon:'🛡',t:'Задание 15. УЗО при пробое на корпус',d:'Розетка через автомат и УЗО, PE подключён. Устрой пробой на корпус — защита должна отключить линию.',ex:9,
 check:x=>x.comps.some(c=>c.type==='socket'&&c.props.fault)&&x.comps.some(c=>(c.type==='rcd'||c.type==='breaker')&&c.tripped)},
{id:'l16',icon:'🧍',t:'Задание 16. УЗО спасает человека',d:'Человек касается фазы и стоит на земле. Добейся, чтобы УЗО отключило линию.',ex:10,
 check:x=>x.comps.some(c=>c.type==='human')&&x.comps.some(c=>c.type==='rcd'&&c.tripped)}
);

const FAULTS=[
{id:'f1',icon:'💡',t:'Лампа без защиты',d:'Свет подключён прямо от ввода через выключатель. При КЗ в патроне сгорит проводка.',fix:'Поставь автомат QF в разрыв фазы L сразу после ввода.',
 build(){const ms=exAdd('mains',60,300),sa=exAdd('wallswitch',420,150),hl=exAdd('lamp',780,300,{R:529});exWire(ms,0,sa,0);exWire(sa,1,hl,0);exWire(hl,1,ms,1);},
 check(x){const n=netKeys(),ms=byType('mains')[0];return !!ms&&x.sim&&x.sim.lit.size>=1&&byType('breaker').some(b=>b.on&&!b.tripped&&(n.same(ms.id,0,b.id,0)||n.same(ms.id,0,b.id,1)));}},
{id:'f2',icon:'🔀',t:'Выключатель рвёт ноль',d:'Лампа горит и гаснет, но выключатель стоит в проводе N. При выключенном свете на патроне остаётся фаза — менять лампу опасно.',fix:'Перенеси выключатель в фазный провод L: ввод L → выключатель → лампа → N.',
 build(){const ms=exAdd('mains',60,300),qf=exAdd('breaker',260,150,{In:10}),hl=exAdd('lamp',560,150,{R:529}),sa=exAdd('wallswitch',820,420);exWire(ms,0,qf,0);exWire(qf,1,hl,0);exWire(hl,1,sa,0);exWire(sa,1,ms,1);},
 check(x){const n=netKeys(),ms=byType('mains')[0];if(!ms||!x.sim||!x.sim.lit.size)return false;
   return byType('wallswitch').some(s=>!(n.same(ms.id,1,s.id,0)||n.same(ms.id,1,s.id,1)))&&byType('lamp').every(l=>!n.same(ms.id,0,l.id,0)&&!n.same(ms.id,0,l.id,1));}},
{id:'f3',icon:'🛑',t:'СТОП на NO-контакте',d:'Двигатель не запускается: кнопку СТОП подключили нормально разомкнутым контактом. Даже если бы работало — при обрыве провода станок не остановить.',fix:'Удали кнопку SB1 и поставь «Кнопка СТОП (NC)» на её место. Запусти двигатель кнопкой ПУСК.',
 build(){buildMotorStart({stopNO:true});},
 check(x){return byType('button_nc').length>0&&x.sim&&x.sim.motors.size>=1&&byType('button').every(b=>!b.on);}},
{id:'f4',icon:'🔁',t:'Пускатель не держится',d:'Двигатель работает, только пока держишь ПУСК. Отпустил — остановился.',fix:'Подключи блок-контакт пускателя 13–14 параллельно кнопке ПУСК (13 — к входу ПУСК, 14 — к выходу).',
 build(){buildMotorStart({noHold:true});},
 check(x){const km=byType('contactor')[0],n=netKeys();return !!km&&n.wired(km.id,4)&&n.wired(km.id,5)&&x.sim&&x.sim.motors.size>=1&&byType('button').every(b=>!b.on);}},
{id:'f5',icon:'🟢',t:'Светодиод без резистора',d:'Светодиод подключён прямо к батарее 5 В — при включении он сгорит.',fix:'Добавь резистор ≈ 150–220 Ом последовательно, замени сгоревший светодиод (двойной клик) и включи питание.',
 build(){const gb=exAdd('battery',120,330,{V:5}),led=exAdd('led',520,330);exWire(gb,1,led,0);exWire(led,1,gb,0);},
 check(x){return x.sim&&x.sim.leds.size>=1&&byType('resistor').length>0&&!byType('led').some(l=>l.blown);}},
{id:'f6',icon:'📊',t:'Амперметр параллельно лампе',d:'Хотели измерить ток лампы, а получили короткое замыкание: амперметр почти не имеет сопротивления.',fix:'Включи амперметр ПОСЛЕДОВАТЕЛЬНО: батарея → амперметр → лампа → батарея.',
 build(){const gb=exAdd('battery',100,330,{V:12}),hl=exAdd('lamp',560,330),a=exAdd('ammeter',560,520);exWire(gb,1,hl,0);exWire(hl,1,gb,0);exWire(a,0,hl,0);exWire(a,1,hl,1);},
 check(x){return x.sim&&!x.sim.short&&x.sim.lit.size>=1&&Object.values(x.sim.readA||{}).some(v=>+v>0.05);}},
{id:'f7',icon:'⏚',t:'Розетка без заземления',d:'В приборе пробой на корпус, но PE розетки никуда не подключён: корпус под 230 В, а защита молчит.',fix:'Соедини контакт PE розетки с PE ввода и включи питание — защита должна отключить линию.',
 build(){buildRcdSocket({fault:true,noPE:true});},
 check(x){const xs=byType('socket')[0],n=netKeys();return !!xs&&xs.props.fault&&n.wired(xs.id,2)&&state.comps.some(c=>(c.type==='rcd'||c.type==='breaker')&&c.tripped);}}
];
function loadFault(id){
  const f=FAULTS.find(x=>x.id===id);if(!f)return;
  simOut=null;lastRes=null;state.comps=[];state.wires=[];state.selected=null;$('formulaBar').innerHTML='';
  f.build();relabel();saveCircuit();goPage('builder');render();
  if(currentViewMode==='3d')update3DWorkbench();
  setStatus([{type:'warn',text:`🔎 Найди ошибку: «${f.t}». ${f.d}`},{type:'info',text:'Исправь схему, нажми «⚡ Питание», затем вернись в «Задания» и нажми «Проверить».'}]);
}
function checkFault(id){
  const f=FAULTS.find(x=>x.id===id);if(!f)return;
  runSim();
  const ok=!!f.check({sim:simOut,comps:state.comps});
  const el=$('labst-'+id);
  if(ok){el.textContent='✅ Ошибка исправлена!';el.className='lab-status ok';labDone[id]=true;setCookie('energolab_labs',JSON.stringify(labDone));$('lab-'+id).classList.add('done');toast('🎉 Ошибка найдена и исправлена!');}
  else{el.innerHTML='❌ Пока не исправлено. Подсказка: '+f.fix;el.className='lab-status fail';}
}
function showFix(id){const f=FAULTS.find(x=>x.id===id);const el=$('labst-'+id);if(f&&el){el.innerHTML='💡 '+f.fix;el.className='lab-status';}}

renderLabs=function(){
  const card=(l,i,fault)=>`
    <div class="lab-card ${fault?'fault':''} ${labDone[l.id]?'done':''}" id="lab-${l.id}">
      <div class="lab-num">${fault?'!':String(i+1).padStart(2,'0')}</div>
      <span class="ico">${l.icon}</span><h3>${fault?'Найди ошибку: ':''}${l.t}</h3><p>${l.d}</p>
      <div class="lab-status" id="labst-${l.id}">${labDone[l.id]?'✅ Выполнено':''}</div>
      <div class="lab-btns">${fault
        ?`<button class="lb" onclick="loadFault('${l.id}')">📂 Открыть схему с ошибкой</button><button class="lb primary" onclick="checkFault('${l.id}')">🔍 Проверить</button><button class="lb" onclick="showFix('${l.id}')">💡 Подсказка</button>`
        :`<button class="lb primary" onclick="checkLab('${l.id}')">🔍 Проверить</button>${l.ex?`<button class="lb" onclick="loadExample(${l.ex});goPage('builder')">📂 Готовая схема</button>`:''}<button class="lb" onclick="goPage('builder')">🛠 В конструктор</button>`}</div>
    </div>`;
  const done=LABS.filter(l=>labDone[l.id]).length+FAULTS.filter(f=>labDone[f.id]).length,total=LABS.length+FAULTS.length;
  $('labsWrap').innerHTML=`
    <div class="lab-progress"><b>Прогресс: ${done} из ${total}</b><div class="prog-bar"><div class="prog-fill" style="width:${done/total*100}%"></div></div></div>
    <h2 class="lab-sec">🔎 Найди и исправь ошибку <small>так монтажники ошибаются в жизни — научись видеть это сразу</small></h2>
    <div class="lab-grid">${FAULTS.map((f,i)=>card(f,i,true)).join('')}</div>
    <h2 class="lab-sec">🛠 Собери схему <small>от простой лампы до пуска двигателя и УЗО</small></h2>
    <div class="lab-grid">${LABS.map((l,i)=>card(l,i,false)).join('')}</div>`;
};
"""
