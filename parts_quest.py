# -*- coding: utf-8 -*-
"""
Tasks as a game: every lab and every «find the mistake» case is a quest with steps that
tick themselves, a level grows with the finished tasks, the tasks page is a map of them.
What counts as solved is still decided by `check` of LABS and FAULTS.
"""

QUEST_JS = r"""
/* ================= WHAT THE STEPS LOOK AT ================= */
const POLES={battery:[[1,0]],acsource:[[1,0]],mains:[[0,1]],mains3:[[0,3],[1,3],[2,3],[0,1],[1,2],[0,2]]};
/* Do terminals i and j of a part reach opposite poles of a source when every contact is closed?
   1: i looks at the plus (phase), -1: the other way round, 0: no. Other loads conduct unless «strict». */
function fed(c,i=0,j=1,strict){
  if(!c)return 0;
  const P={},K=(id,t)=>id+'#'+t,find=k=>{if(!(k in P))P[k]=k;while(P[k]!==k){P[k]=P[P[k]];k=P[k];}return k;},uni=(a,b)=>{a=find(a);b=find(b);if(a!==b)P[a]=b;},src=[];
  state.wires.forEach(w=>uni(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));
  state.comps.forEach(x=>{
    if(POLES[x.type]){src.push(x);return;}
    const load=!strict&&DEFS[x.type].terms.length===2&&!['voltmeter','scope','human'].includes(x.type);
    (PASS_PAIRS[x.type]||(x.type==='pe_bus'?[[0,1],[1,2]]:(load?[[0,1]]:[]))).forEach(p=>{
      if(!(x===c&&p.includes(i)&&p.includes(j)))uni(K(x.id,p[0]),K(x.id,p[1]));
    });
  });
  const a=find(K(c.id,i)),b=find(K(c.id,j));
  for(const s of src)for(const [p,m] of POLES[s.type]){
    const x=find(K(s.id,p)),y=find(K(s.id,m));if(a===x&&b===y)return 1;if(a===y&&b===x)return -1;
  }
  return 0;
}
const has=(...t)=>()=>t.every(k=>byType(k).length>0),anyOf=(...t)=>()=>t.some(k=>byType(k).length>0),count=(t,k)=>()=>byType(t).length>=k;
const SOURCES=['battery','acsource','mains','mains3'];
const isFed=(...t)=>()=>t.some(k=>byType(k).some(c=>fed(c)));
const hooked=(t,...pins)=>x=>byType(t).some(c=>pins.every(i=>x.n.wired(c.id,i)));
const parallel=(n,a,b)=>a!==b&&n.wired(a.id,0)&&((n.same(a.id,0,b.id,0)&&n.same(a.id,1,b.id,1))||(n.same(a.id,0,b.id,1)&&n.same(a.id,1,b.id,0)));
const across=(t,loads)=>x=>byType(t).some(m=>loads.some(k=>byType(k).some(c=>parallel(x.n,m,c))));
const holds=x=>{const n=x.n;return byType('contactor').some(k=>byType('button').some(b=>(n.same(k.id,4,b.id,0)&&n.same(k.id,5,b.id,1))||(n.same(k.id,4,b.id,1)&&n.same(k.id,5,b.id,0))));};
const coilFed=()=>byType('contactor').some(k=>fed(k,0,1));
const running=x=>x.sim&&x.sim.motors.size>0;
const LOADS=['lamp','motor','resistor'];

/* n: name on the map, w: what is said when it works, p: picture, s: steps [text, test, {need: parts, keep: stays ticked}],
   ex: ready scheme, start: 'ex' puts it on the wall at once, manual: «Проверить» presses the buttons itself */
const QUESTS={
  l1:{n:'Зажги лампу',w:'Лампа горит!',p:'lamp',ex:1,s:[
    ['Поставь батарею',anyOf('battery','acsource','mains'),{need:['battery']}],['Поставь рубильник',anyOf('switch','wallswitch','button'),{need:['switch']}],['Поставь лампу',has('lamp'),{need:['lamp']}],
    ['Соедини провода по кругу',isFed('lamp')],['Замкни рубильник',()=>['switch','wallswitch','button'].some(t=>byType(t).some(c=>c.on))],['Включи питание',x=>x.sim&&x.sim.lit.size>0]]},
  l2:{n:'Две лампы',w:'Горят обе!',p:'lamp',s:[
    ['Поставь батарею',anyOf(...SOURCES),{need:['battery']}],['Поставь две лампы',count('lamp',2),{need:['lamp']}],['Подключи первую лампу',isFed('lamp')],
    ['Вторую подключи к тем же проводам',x=>byType('lamp').some(a=>fed(a)&&byType('lamp').some(b=>parallel(x.n,a,b)))],['Включи питание',x=>x.sim&&x.sim.lit.size>1]]},
  l3:{n:'Защити схему',w:'Защита на месте!',p:'breaker',s:[
    ['Поставь батарею и лампу',x=>anyOf(...SOURCES)()&&has('lamp')(),{need:['battery','lamp']}],['Поставь автомат',has('breaker'),{need:['breaker']}],
    ['Проведи плюс через автомат',hooked('breaker',0,1)],['Замкни круг через лампу',isFed('lamp')],['Включи питание',x=>x.sim&&x.sim.lit.size>0&&!x.sim.short]]},
  l4:{n:'Короткое замыкание',w:'Автомат сработал!',p:'fuse',s:[
    ['Поставь батарею',anyOf(...SOURCES),{need:['battery']}],['Поставь автомат',anyOf('breaker','fuse','breaker3'),{need:['breaker']}],
    ['Соедини через него плюс и минус напрямую',()=>['breaker','fuse'].some(t=>byType(t).some(c=>fed(c,0,1,true)))],['Включи питание и смотри на автомат',x=>x.sim&&x.sim.protection]]},
  l5:{n:'Реле',w:'Реле щёлкнуло!',p:'relay',ex:2,s:[
    ['Поставь батарею, кнопку, реле и лампу',has('battery','button','relay','lamp'),{need:['battery','button','relay','lamp']}],['Включи катушку 85–86 через кнопку',x=>byType('relay').some(k=>fed(k,0,1))&&hooked('button',0,1)(x)],
    ['Проведи питание лампы через 30–87',x=>hooked('relay',2,3)(x)&&isFed('lamp')()],['Включи питание и нажми кнопку',x=>x.sim&&x.sim.lit.size>0]]},
  l6:{n:'Амперметр и вольтметр',w:'Приборы показывают!',p:'ammeter',s:[
    ['Поставь батарею и лампу',x=>anyOf(...SOURCES)()&&anyOf('lamp','motor')(),{need:['battery','lamp']}],['Амперметр поставь в разрыв провода',()=>byType('ammeter').some(c=>fed(c)&&!fed(c,0,1,true)),{need:['ammeter']}],
    ['Вольтметр подключи к клеммам лампы',across('voltmeter',['lamp','motor']),{need:['voltmeter']}],['Включи питание',x=>LABS.find(l=>l.id==='l6').check(x)]]},
  l7:{n:'Запусти двигатель',w:'Двигатель крутится!',p:'motor',ex:3,s:[
    ['Поставь батарею, автомат и двигатель',x=>anyOf(...SOURCES)()&&has('breaker','motor')(),{need:['battery','breaker','motor']}],['Соедини их по кругу',x=>isFed('motor')()&&hooked('breaker',0,1)(x)],['Включи питание',running]]},
  l8:{n:'Светодиод',w:'Светодиод горит!',p:'led',ex:7,s:[
    ['Поставь батарею, резистор и светодиод',has('battery','resistor','led'),{need:['battery','resistor','led']}],['Соедини всё по кругу',x=>isFed('led')()&&hooked('resistor',0,1)(x)],
    ['Анод поверни к плюсу',()=>byType('led').some(c=>fed(c)===1)],['Включи питание',x=>x.sim&&x.sim.leds.size>0]]},
  l9:{n:'Увидеть синусоиду',w:'Синусоида на экране!',p:'scope',ex:4,s:[
    ['Поставь генератор и лампу',x=>has('acsource')()&&anyOf(...LOADS)(),{need:['acsource','lamp']}],['Подключи лампу к генератору',isFed(...LOADS)],
    ['Осциллограф подключи к клеммам лампы',across('scope',LOADS),{need:['scope']}],['Включи питание',x=>x.sim&&x.sim.scopeAny]]},
  l10:{n:'Срежь полуволну',w:'Выпрямитель работает!',p:'diode',ex:5,s:[
    ['Поставь генератор, диод и резистор',has('acsource','diode','resistor'),{need:['acsource','diode','resistor']}],['Соедини их по кругу',x=>isFed('resistor')()&&hooked('diode',0,1)(x)],['Включи питание',x=>x.sim&&x.sim.diodeFlow]]},
  l11:{n:'Заземление',w:'Земля подключена!',p:'ground',s:[
    ['Поставь батарею и лампу',x=>anyOf(...SOURCES)()&&anyOf(...LOADS)(),{need:['battery','lamp']}],['Поставь заземление PE',anyOf('ground','pe_bus'),{need:['ground']}],
    ['Соедини заземление с минусом батареи',x=>byType('ground').concat(byType('pe_bus')).some(g=>x.n.wired(g.id,0))],['Замкни круг через лампу',isFed(...LOADS)],['Включи питание',x=>x.sim&&x.sim.flowing]]},
  l12:{n:'Пробой на землю',w:'Автомат отключил!',p:'pe_bus',s:[
    ['Поставь батарею, автомат и заземление',x=>has('battery','breaker')()&&anyOf('ground','pe_bus')(),{need:['battery','breaker','ground']}],['Соедини заземление с минусом',x=>byType('ground').concat(byType('pe_bus')).some(g=>x.n.wired(g.id,0))],
    ['Проведи плюс через автомат прямо на PE',()=>byType('breaker').some(c=>fed(c,0,1,true))],['Включи питание',x=>x.sim&&x.sim.protection]]},
  l13:{n:'Пуск двигателя',w:'Двигатель держится сам!',p:'contactor',ex:8,s:[
    ['Поставь ввод, пускатель и двигатель',x=>anyOf(...SOURCES)()&&has('contactor')()&&anyOf('motor','motor3')(),{need:['mains','contactor','motor']}],['Поставь кнопки СТОП и ПУСК',has('button_nc','button'),{need:['button_nc','button']}],
    ['Питание двигателя веди через 1L1–2T1',x=>hooked('contactor',2,3)(x)&&(isFed('motor')()||hooked('motor3',0,1,2)(x))],['Катушку A1–A2 включи через кнопки',coilFed],
    ['Контакт 13–14 соедини с клеммами ПУСК',holds],['Включи питание, нажми ПУСК и отпусти',x=>running(x)&&byType('button').every(b=>!b.on)]]},
  l14:{n:'Двигатель заклинило',w:'Тепловое реле спасло!',p:'thermal',ex:8,start:'ex',s:[
    ['Включи питание и нажми ПУСК',running,{keep:1}],['Нажми на двигатель и поставь 8 Ом',()=>byType('motor').some(c=>+c.props.R<=20)],['Тепловое реле отключит двигатель',()=>byType('thermal').some(c=>c.tripped)]]},
  l15:{n:'Пробой на корпус',w:'Линия отключена!',p:'socket',ex:9,start:'ex',s:[
    ['Включи питание',x=>x.sim&&x.sim.flowing,{keep:1}],['Нажми на розетку и устрой пробой на корпус',()=>byType('socket').some(c=>c.props.fault)],['УЗО отключит линию',()=>['rcd','breaker'].some(t=>byType(t).some(c=>c.tripped))]]},
  l16:{n:'Человек и УЗО',w:'Человек спасён!',p:'human',start(){const r=buildRcdSocket({noRcd:true}),h=exAdd('human',1000,520),g=exAdd('ground',1180,600);exWire(h,0,r.xs,0);exWire(h,1,g,0);},ex:10,s:[
    ['Включи питание и посмотри на ток через человека',x=>x.sim&&Object.values(x.sim.humanI||{}).some(i=>i>.01),{keep:1}],['Сними фазу и ноль с розетки, поставь УЗО',hooked('rcd',0,1,2,3),{need:['rcd']}],['Включи питание: УЗО отключит линию',()=>byType('rcd').some(c=>c.tripped)]]},
  l18:{n:'Свет из двух мест',w:'Свет из любого места!',p:'switch2',ex:12,s:[
    ['Поставь ввод, лампу и два проходных',x=>has('mains','lamp')()&&count('switch2',2)(),{need:['mains','lamp','switch2']}],['Фазу веди на общий контакт первого',x=>byType('switch2').some(s=>x.n.wired(s.id,0))],
    ['Лампу подключи к общему контакту второго',x=>byType('switch2').some(s=>byType('lamp').some(l=>x.n.same(s.id,0,l.id,0)||x.n.same(s.id,0,l.id,1)))],['Соедини их выводы 1 и 2',x=>byType('switch2').filter(s=>x.n.wired(s.id,1)&&x.n.wired(s.id,2)).length>1],
    ['Включи питание: каждый гасит и зажигает свет',x=>x.sim&&passthroughOK()]]},
  l20:{n:'400 и 230 вольт',w:'Оба напряжения найдены!',p:'voltmeter',s:[
    ['Поставь ввод 400 В',has('mains3'),{need:['mains3']}],['Поставь два вольтметра',count('voltmeter',2),{need:['voltmeter']}],
    ['Один включи между двумя фазами',x=>byType('mains3').some(m=>byType('voltmeter').some(v=>[[0,1],[1,2],[0,2]].some(([a,b])=>(x.n.same(m.id,a,v.id,0)&&x.n.same(m.id,b,v.id,1))||(x.n.same(m.id,b,v.id,0)&&x.n.same(m.id,a,v.id,1)))))],
    ['Другой включи между фазой и нулём',x=>byType('mains3').some(m=>byType('voltmeter').some(v=>[0,1,2].some(a=>(x.n.same(m.id,a,v.id,0)&&x.n.same(m.id,3,v.id,1))||(x.n.same(m.id,3,v.id,0)&&x.n.same(m.id,a,v.id,1)))))],['Включи питание',x=>LABS.find(l=>l.id==='l20').check(x)]]},
  l21:{n:'Пуск на трёх фазах',w:'Двигатель работает!',p:'motor3',ex:13,s:[
    ['Поставь ввод 400 В, автомат 3P и пускатель',has('mains3','breaker3','contactor'),{need:['mains3','breaker3','contactor']}],['Поставь тепловое реле и двигатель на 3 фазы',has('thermal3','motor3'),{need:['thermal3','motor3']}],
    ['Доведи три фазы до двигателя',x=>hooked('contactor',2,3,6,7,10,11)(x)&&hooked('motor3',0,1,2)(x)],['Катушку включи через 95–96, СТОП и ПУСК',x=>coilFed()&&hooked('thermal3',6,7)(x)&&hooked('button_nc',0,1)(x),{need:['button_nc','button']}],
    ['Контакт 13–14 соедини с клеммами ПУСК',holds],['Включи питание, нажми ПУСК и отпусти',x=>m3Running(x)&&handsOff(x)]]},
  l22:{n:'Обрыв фазы',w:'Двигатель цел!',p:'mains3',ex:13,start:'ex',s:[
    ['Включи питание и нажми ПУСК',x=>m3Running(x),{keep:1}],['Нажми на ввод и оборви фазу L2 или L3',()=>byType('mains3').some(c=>+c.props.lost)],['Тепловое реле остановит двигатель',()=>byType('thermal3').some(c=>c.tripped)]]},
  l23:{n:'Звезда или треугольник',w:'Полное напряжение!',p:'motor3',ex:13,start:'ex',s:[
    ['Нажми на двигатель и смени табличку на 400/690',()=>byType('motor3').some(c=>+c.props.Uw===400)],['Подбери перемычки под эту табличку',()=>byType('motor3').some(c=>+c.props.Uw===400&&c.props.conn==='D')],['Включи питание и нажми ПУСК',x=>m3Running(x)]]},
  l17:{n:'Реверс',w:'Крутится в обе стороны!',p:'contactor',ex:11,manual:1,s:[
    ['Поставь ввод 400 В, два пускателя и двигатель',x=>has('mains3','motor3')()&&count('contactor',2)(),{need:['mains3','contactor','motor3']}],['Поставь СТОП и две кнопки ПУСК',x=>has('button_nc')()&&count('button',2)(),{need:['button_nc','button']}],
    ['Заблокируй пускатели контактами 21–22',()=>interlockWired()],['Доведи три фазы до двигателя',hooked('motor3',0,1,2)],['Включи питание и нажми «Проверить»',()=>false]]},
  board:{n:'Щиток квартиры',p:'meter'},board2:{n:'Современный щиток',p:'rcd'},boardfault:{n:'Неисправный щиток',p:'breaker3'},board3:{n:'Трёхфазный щиток',p:'breaker3'},

  f1:{n:'Лампа без защиты',w:'Теперь есть защита!',p:'breaker',s:[['Поставь автомат рядом с вводом',has('breaker'),{need:['breaker']}],['Проведи фазу L через автомат',hooked('breaker',0,1)],['Включи питание: лампа горит',x=>FAULTS[0].check(x)]]},
  f2:{n:'Выключатель рвёт ноль',w:'Рвётся фаза, как надо!',p:'wallswitch',s:[['Проведи ноль прямо к лампе',x=>{const m=byType('mains')[0];return m&&byType('lamp').some(l=>x.n.same(m.id,1,l.id,0)||x.n.same(m.id,1,l.id,1));}],
    ['Поставь выключатель в провод фазы',x=>{const m=byType('mains')[0];return m&&byType('wallswitch').some(s=>x.n.wired(s.id,0)&&x.n.wired(s.id,1)&&!x.n.same(m.id,1,s.id,0)&&!x.n.same(m.id,1,s.id,1));}],['Включи питание и свет',x=>x.sim&&x.sim.lit.size>0]]},
  f3:{n:'СТОП не того типа',w:'СТОП работает!',p:'button_nc',s:[['Убери кнопку SB1',()=>byType('button').length<2],['Поставь на её место СТОП',hooked('button_nc',0,1),{need:['button_nc']}],['Включи питание, нажми ПУСК и отпусти',x=>running(x)&&byType('button').every(b=>!b.on)]]},
  f4:{n:'Пускатель не держится',w:'Держится сам!',p:'contactor',s:[['Найди свободный контакт 13–14',x=>byType('contactor').some(k=>x.n.wired(k.id,4)||x.n.wired(k.id,5))],['Соедини его с обеими клеммами ПУСК',holds],['Включи питание, нажми ПУСК и отпусти',x=>running(x)&&byType('button').every(b=>!b.on)]]},
  f5:{n:'Светодиод сгорает',w:'Больше не сгорит!',p:'led',s:[['Включи питание и посмотри на светодиод',()=>byType('led').some(c=>c.blown),{keep:1}],['Поставь резистор 220 Ом в разрыв провода',hooked('resistor',0,1),{need:['resistor']}],['Замени светодиод',()=>byType('led').every(c=>!c.blown)&&byType('resistor').length>0],['Включи питание',x=>x.sim&&x.sim.leds.size>0]]},
  f6:{n:'Амперметр не там',w:'Ток измерен!',p:'ammeter',s:[['Сними амперметр с клемм лампы',x=>!across('ammeter',['lamp'])(x)],['Поставь его в разрыв провода',()=>byType('ammeter').some(c=>fed(c)&&!fed(c,0,1,true))],['Включи питание',x=>x.sim&&!x.sim.short&&x.sim.lit.size>0]]},
  f7:{n:'Розетка без земли',w:'Защита видит пробой!',p:'socket',s:[['Соедини PE розетки с PE ввода',hooked('socket',2)],['Включи питание: защита отключит линию',()=>['rcd','breaker'].some(t=>byType(t).some(c=>c.tripped))]]},
  f8:{n:'Реверс без блокировки',w:'Замыкания не будет!',p:'contactor',s:[['Катушку KM1 включи через 21–22 пускателя KM2',x=>{const k=byType('contactor')[1];return k&&x.n.wired(k.id,8)&&x.n.wired(k.id,9);}],['Катушку KM2 включи через 21–22 пускателя KM1',x=>{const k=byType('contactor')[0];return k&&x.n.wired(k.id,8)&&x.n.wired(k.id,9);}],['Включи питание',x=>x.sim&&!x.sim.short&&interlockWired()]]},
  f9:{n:'Проходной перепутан',w:'Свет из любого места!',p:'switch2',s:[['Лампу подключи к общему контакту SA2',x=>{const s=byType('switch2')[1];return s&&byType('lamp').some(l=>x.n.same(s.id,0,l.id,0)||x.n.same(s.id,0,l.id,1));}],['Перекидные провода веди на его выводы 1 и 2',()=>passthroughOK()],['Включи питание',x=>x.sim&&passthroughOK()]]},
  f10:{n:'Не те перемычки',w:'Двигатель работает!',p:'motor3',s:[['Включи питание и нажми ПУСК',()=>byType('thermal3').some(c=>c.tripped),{keep:1}],['Поставь двигателю перемычки «звезда»',()=>byType('motor3').some(c=>c.props.conn==='Y')],['Сбрось тепловое реле',()=>byType('motor3').some(c=>c.props.conn==='Y')&&byType('thermal3').every(c=>!c.tripped)],['Снова нажми ПУСК',x=>m3Running(x)&&handsOff(x)]]},
  f11:{n:'Двигатель гудит',w:'Все три фазы на месте!',p:'motor3',s:[['Включи питание и нажми ПУСК',x=>x.sim&&(byType('thermal3').some(c=>c.tripped)||Object.values(x.sim.motor3||{}).some(m=>m.st==='sph'||m.st==='locked')),{keep:1}],['Найди фазу, которая не дошла до реле',x=>byType('thermal3').some(k=>[0,1,2].every(i=>x.n.wired(k.id,i)))],['Сбрось реле и нажми ПУСК',x=>m3Running(x)&&handsOff(x)]]},
  f12:{n:'Назад крутит вперёд',w:'Крутится в обе стороны!',p:'contactor',manual:1,s:[['Включи питание и попробуй обе кнопки',x=>x.sim&&Object.values(x.sim.motor3||{}).some(m=>m.st==='run'),{keep:1}],['Поменяй местами два провода на выходе KM2',()=>{const k=byType('contactor')[1],n=netKeys(),m=byType('thermal3')[0],a=byType('contactor')[0];return k&&m&&a&&[3,7,11].some((t,i)=>!n.same(k.id,t,a.id,t)&&n.wired(k.id,t));}],['Нажми «Проверить»',()=>false]]}
};
const CHAPTERS=[
  ['Первые схемы',['l1','l2','l3','l4','l5','l6','l7','l8']],
  ['Переменный ток и земля',['l9','l10','l11','l12']],
  ['Дом на 230 вольт',['l15','l16','l18','board','board2','boardfault']],
  ['Двигатели и три фазы',['l13','l14','l20','l21','l22','l23','l17','board3']],
  ['Найди ошибку',['f1','f2','f3','f4','f5','f6','f7','f8','f9','f10','f11','f12']]
];
const ORDER=CHAPTERS.flatMap(c=>c[1]);
const taskOf=id=>LABS.find(l=>l.id===id)||FAULTS.find(f=>f.id===id);
const isFault=id=>/^f\d/.test(id||'');

/* ================= LEVELS ================= */
const RANKS=[['Ученик','socket'],['Монтажник','breaker'],['Электромонтёр','contactor'],['Мастер','motor3'],['Инженер','scope']],PER_LEVEL=4;
const doneCount=()=>ORDER.filter(id=>labDone[id]).length;
const levelOf=n=>1+Math.floor(n/PER_LEVEL),rankOf=l=>RANKS[Math.min(RANKS.length-1,(l-1)>>1)];
function showProfile(){
  const n=doneCount(),l=levelOf(n),r=rankOf(l),all=n>=ORDER.length;
  $('rankText').textContent=`${r[0]}, уровень ${l}`;$('ava').src=PIC_SRC[r[1]];
  $('xpFill').style.width=(all?100:n%PER_LEVEL/PER_LEVEL*100)+'%';
  document.querySelector('.profile').title=all?'Все задания выполнены':`Выполнено ${n} из ${ORDER.length}. До уровня ${l+1}: ${PER_LEVEL-n%PER_LEVEL}`;
}
const _setCookie=setCookie;
setCookie=function(n,v,d){_setCookie(n,v,d);if(n==='energolab_labs'){showProfile();if($('page-labs').classList.contains('active'))renderLabs();}};

/* ================= THE CURRENT TASK ================= */
const OWN='Своя схема',quest={id:null,title:OWN,seen:{},won:false};
const EX_NAME={1:'Свет',2:'Реле',3:'Мотор и защита',4:'Переменный ток',5:'Выпрямитель',6:'Заземление PE',7:'Катод и анод',8:'Пуск двигателя',9:'УЗО и розетка',10:'Касание фазы',11:'Реверс',12:'Свет из двух мест',13:'Пуск на трёх фазах',14:'Обрыв нуля'};
const slot=()=>'el_save_'+(quest.id||(quest.title===OWN?'free':'look'));   // a ready scheme never replaces your own one
const _saveCircuit=saveCircuit;
saveCircuit=function(){_saveCircuit();lsSet(slot(),JSON.stringify({comps:state.comps,wires:state.wires}));};
function restoreSlot(){
  try{const d=JSON.parse(lsGet(slot()));if(d&&d.comps.length){state.comps=d.comps;state.wires=d.wires||[];relabel();return true;}}catch(e){}
  return false;
}
function emptyWall(){simOut=null;lastRes=null;state.comps=[];state.wires=[];state.selected=null;state.wireStart=null;$('formulaBar').innerHTML='';showMath(false);}
function setQuest(id,title){$('quest').classList.remove('open');quest.id=id;quest.title=title||OWN;quest.seen={};quest.won=false;lsSet('el_quest',id||'free');lsSet('el_title',quest.title);}
/* put the parts of a task on the wall the way it starts */
function questStart(id){
  const q=QUESTS[id],t=taskOf(id);emptyWall();
  if(isFault(id))t.build();else if(typeof q.start==='function')q.start();else if(q.start==='ex')putExample(q.ex);
  relabel();toBench();saveCircuit();
}
function startQuest(id,again){
  const t=taskOf(id);if(!t)return;
  if(t.open){if(t.mode||id==='board')bdSetMode(t.mode||'base');goPage(t.open);return;}
  setQuest(id);emptyWall();
  if(again||labDone[id]||!restoreSlot())questStart(id);
  setMode('select');goPage('builder');setStatus([]);render();
  if(currentViewMode==='3d')update3DWorkbench();
}
/* no task: the wall keeps whatever you build */
function ownScheme(){
  setQuest(null);emptyWall();restoreSlot();saveCircuit();
  setMode('select');goPage('builder');setStatus([{type:'info',text:'Собирай что хочешь. Схема сохраняется сама, вернуться к ней можно через меню «Схемы».'}]);render();
  if(currentViewMode==='3d')update3DWorkbench();
}
const _clearAll=clearAll;
clearAll=function(){   // a cleared ready scheme becomes the place for your own one, if that place is free
  if(!quest.id&&quest.title!==OWN){let own=null;try{own=JSON.parse(lsGet('el_save_free'));}catch(e){}if(!own||!(own.comps||[]).length)setQuest(null);}
  _clearAll();
};
function nextQuest(){
  const i=ORDER.indexOf(quest.id),rest=ORDER.slice(i+1).concat(ORDER.slice(0,i+1)),id=rest.find(k=>!labDone[k]);
  if(id)startQuest(id);else goPage('labs');
}
/* a ready scheme inside the task keeps the task; from the menu it is just a scheme to look at */
const putExample=loadExample;
loadExample=function(n){
  const mine=quest.id&&QUESTS[quest.id].ex===n;
  if(!mine)setQuest(null,EX_NAME[n]);
  putExample(n);toBench();saveCircuit();render();
  if(currentViewMode==='3d')update3DWorkbench();
};
function questWon(){
  const id=quest.id,before=doneCount();quest.won=true;labDone[id]=true;setCookie('energolab_labs',JSON.stringify(labDone));
  const after=doneCount(),up=levelOf(after)>levelOf(before);
  if(up)toast(rankOf(levelOf(after))!==rankOf(levelOf(before))?`Новое звание: ${rankOf(levelOf(after))[0]}`:`Уровень ${levelOf(after)}`);
  $('quest').classList.remove('win');void $('quest').offsetWidth;$('quest').classList.add('win');
}
/* «Проверить» for tasks where the check itself presses the buttons */
function questCheck(){
  const id=quest.id,t=taskOf(id);if(!t)return;
  if(t.check({sim:simOut,comps:state.comps}))questWon();
  else setStatus([{type:'warn',text:isFault(id)?t.fix:'Пока не получилось: нажми по очереди обе кнопки ПУСК и посмотри, куда крутится двигатель.'}]);
  render();
}
function bigKey(){
  if(quest.won)nextQuest();
  else if(!simOut)powerOn();
  else if(quest.id&&QUESTS[quest.id].manual)questCheck();
  else powerOff();
}
function questHint(){const t=taskOf(quest.id);if(t&&t.fix)setStatus([{type:'warn',text:t.fix}]);}
function foldQuest(){$('quest').classList.toggle('open');}   // on a phone the task is one line until it is tapped
function showMath(v){$('mathSheet').classList.toggle('open',v!==false);if(v!==false)renderFormulas();}

const drawn={};
const put=(id,h)=>{if(drawn[id]!==h){drawn[id]=h;$(id).innerHTML=h;}};
function showQuest(){
  if(state.drag)return;
  const q=QUESTS[quest.id],t=taskOf(quest.id);let want=null;
  if(q){
    const x={sim:simOut,comps:state.comps,n:netKeys()};
    if(simOut&&!quest.won&&!q.manual&&t.check({sim:simOut,comps:state.comps}))questWon();
    let cur=-1;
    const ok=q.s.map(([,f,o],i)=>{
      let v=quest.won;if(!v)try{v=!!f(x);}catch(e){}
      if(o&&o.keep){if(v)quest.seen[i]=1;v=v||!!quest.seen[i];}
      if(!v&&cur<0)cur=i;return v;
    });
    if(cur>=0&&q.s[cur][2]&&q.s[cur][2].need)want=q.s[cur][2].need.find(k=>!byType(k).length)||q.s[cur][2].need[q.s[cur][2].need.length-1];
    put('questTitle',quest.won?(simOut?q.w:'Задание выполнено'):q.n);put('questNum',quest.won?'':`${ok.filter(Boolean).length} из ${q.s.length}`);
    put('questSteps',(isFault(quest.id)&&!quest.won?`<li class="tale">${t.d}</li>`:'')+q.s.map(([s],i)=>`<li class="${ok[i]?'ok':(i===cur?'cur':'')}"><i></i>${s}</li>`).join(''));
    put('questKeys',(t.fix&&!quest.won?'<button class="key" onclick="questHint()">Подсказка</button>':'')
      +(q.ex&&q.start!=='ex'&&!quest.won?`<button class="key" onclick="loadExample(${q.ex})">Готовая схема</button>`:'')
      +`<button class="key" onclick="startQuest('${quest.id}',true)">Сначала</button><button class="key math" onclick="showMath()">Как посчитано</button>`);
  }else{
    put('questTitle',quest.title);put('questNum','');put('questSteps','');
    put('questKeys','<button class="key" onclick="goPage(\'labs\')">К заданиям</button><button class="key math" onclick="showMath()">Как посчитано</button>');
  }
  $('quest').classList.toggle('done',quest.won);
  const big=$('bigKey'),name=quest.won?'Дальше':(!simOut?'Включить':(q&&q.manual?'Проверить':'Выключить'));
  if(big.textContent!==name)big.textContent=name;big.classList.toggle('stop',name==='Выключить');
  $('offKey').hidden=!(simOut&&name!=='Выключить');
  document.querySelectorAll('.lib-item').forEach(b=>b.classList.toggle('want',b.dataset.type===want));
  document.querySelectorAll('.lib-tabs button').forEach(b=>b.classList.toggle('want',!!want&&DEFS[want].cat===b.dataset.cat));
}
const _renderQ=render;
render=function(){_renderQ();showQuest();};

/* ================= THE MAP OF TASKS ================= */
let mapPick=null;
function pickTask(id){mapPick=id;renderLabs();const c=$('taskCard');if(c&&innerWidth<=900)c.scrollIntoView({block:'nearest',behavior:'smooth'});}
function renderLabs(){
  const next=ORDER.find(id=>!labDone[id]),cur=mapPick||next||ORDER[0],q=QUESTS[cur],t=taskOf(cur),n=doneCount();
  const tile=(id,i)=>{const k=QUESTS[id];return `<button class="lv${labDone[id]?' done':''}${id===next?' next':''}${id===cur?' cur':''}" onclick="pickTask('${id}')" aria-pressed="${id===cur}"><span class="lv-pic"><img src="${PIC_SRC[k.p+(labDone[id]&&PIC_SRC[k.p+'-on']?'-on':'')]}" alt=""></span><span class="lv-shelf"><b>${labDone[id]?'✓':i+1}</b></span><span class="lv-n">${k.n}</span></button>`;};
  $('labsWrap').innerHTML=`<div class="map">
    <div class="map-l">${CHAPTERS.map(([name,ids])=>`<section class="chap"><h2>${name}<small>${ids.filter(i=>labDone[i]).length} из ${ids.length}</small></h2><div class="lane">${ids.map(tile).join('')}</div></section>`).join('')}</div>
    <aside class="hud task-card" id="taskCard">
      <img src="${PIC_SRC[q.p]}" alt="">
      <h2>${q.n}</h2><p>${t.d}</p>
      ${t.fix?`<details><summary>Подсказка</summary><p>${t.fix}</p></details>`:''}
      <button class="big" onclick="startQuest('${cur}')">${labDone[cur]?'Ещё раз':'Играть'}</button>
      ${q.ex&&q.start!=='ex'?`<button class="key" onclick="startQuest('${cur}');loadExample(${q.ex})">Готовая схема</button>`:''}
      <p class="map-sum">Выполнено ${n} из ${ORDER.length}</p>
    </aside></div>`;
}
const _goPageQ=goPage;
goPage=function(p){if(p==='labs'){mapPick=null;renderLabs();}_goPageQ(p);showProfile();};

/* first visit: the first scheme is already on the wall, one switch away from light */
function openWorkshop(){
  const id=lsGet('el_quest');showProfile();
  if(!id){
    // built before the tasks appeared: it stays on the wall; the scheme everybody saw at the start does not count
    const start=()=>state.comps.map(c=>c.type).sort().join()==='battery,lamp,switch'&&state.wires.length===3;
    if(loadCircuit()&&!start()){setQuest(null);toBench();saveCircuit();setStatus([{type:'info',text:'Твоя схема на месте. Новое на сайте: задания с шагами и уровнями.'}]);return;}
    setQuest('l1');emptyWall();putExample(1);relabel();toBench();saveCircuit();setStatus([]);
  }else{
    setQuest(QUESTS[id]&&QUESTS[id].s?id:null,lsGet('el_title'));
    if(!loadCircuit()&&quest.id)questStart(quest.id);
    setStatus([]);
  }
}
"""
