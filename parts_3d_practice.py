# -*- coding: utf-8 -*-
"""
«Опыт в цепи» — interactive practice bench for the 3D anatomy page.
Each apparatus gets a small real circuit (source → apparatus → load) with a
multimeter whose probes can be moved, guided tasks («Твой ход»), a prediction
question («Предскажи») and live readings, so the learner gets hands-on
experience before assembling the circuit for real.
"""

PRACTICE_JS = r"""
/* ================= PRACTICE DEFINITIONS ================= */
const W_RED=0xdc2626,W_BLK=0x1f2937,W_BRN=0x8b5a2b,W_BLU=0x2563eb,W_GRY=0x94a3b8;
function pFmtV(v){v=Math.abs(v);return (v>=100?v.toFixed(0):(v>=10?v.toFixed(1):v.toFixed(2))).replace('.',',')+' В';}
function pFmtI(i){i=Math.abs(i);if(i<=0.00001)return '0 мА';if(i<1)return (i*1000).toFixed(i<0.1?1:0).replace('.',',')+' мА';return i.toFixed(i<10?2:1).replace('.',',')+' А';}
function pDmm(v){v=Math.abs(v);return v>=100?v.toFixed(0):(v>=10?v.toFixed(1):v.toFixed(2));}

const PRACTICE={
  switch:{
    title:'Рубильник разрывает цепь лампы',
    source:{kind:'battery',V:12},load:'lamp',
    init:()=>({on:false}),
    actions:[{id:'toggle',label:'Переключить'}],
    onAction(st,id,ph,h,rig){if(id==='toggle'&&ph!=='up'){if(st.on&&rig)rig.arcAt='dut.jaws';st.on=!st.on;if(st.on)h.wasOn=true;}},
    solve(st){const c=st.on;return{I:c?0.5:0,V:{dut:c?0.004:12,load:c?11.99:0},dut:{on:c},load:{brightness:c?1:0},loadText:c?'лампа горит':'лампа не горит'};},
    probes:[{id:'dut',label:'На рубильнике',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t2',W_RED],['load.t1','src.t1',W_BLK]],
    flows:[{seq:['src','w0','dut','w1','-load','w2'],key:'I'}],
    tasks:[
      {text:'Замкни рубильник',check:st=>st.on},
      {text:'Снова разомкни его',check:st=>!st.on},
      {text:'Перенеси щупы на лампу и замкни',check:(st,h,rig)=>st.on&&rig.probe==='load'}
    ],
    predict:{q:'Что покажет мультиметр на РАЗОМКНУТОМ рубильнике?',options:['0 В — тока ведь нет','12 В — всё напряжение источника','6 В — половину'],correct:1,
      explain:'Тока нет, значит на лампе ничего не падает, и всё напряжение источника оказывается между губками и ножом. Поэтому у разомкнутого рубильника губки под напряжением.'},
    status(st){return st.on?{t:'ЗАМКНУТ',d:'Нож вошёл в губки: цепь замкнута, течёт 0,5 А, лампа горит. На замкнутом рубильнике почти <b>0 В</b>.'}
                         :{t:'РАЗОМКНУТ',d:'Видимый разрыв: тока нет, лампа не горит. На губках — <b>все 12 В</b>.'};},
    callouts:[{at:'dut.blade',text:'<b>Нож</b> — подвижная медная шина. Тяни за изолированную рукоятку.'},{at:'dmm.jackV',text:'Щупы мультиметра касаются двух клемм рубильника.'}]
  },
  button:{
    title:'Кнопка «ПУСК» работает, пока её держат',
    source:{kind:'battery',V:12},load:'lamp',
    init:()=>({pressed:false}),
    actions:[{id:'hold',label:'Нажать и держать',hold:true}],
    onAction(st,id,ph,h){if(id==='hold'||id==='press'){st.pressed=ph!=='up';if(st.pressed)h.wasPressed=true;}},
    solve(st){const c=st.pressed;return{I:c?0.5:0,V:{dut:c?0.01:12,load:c?11.99:0},dut:{pressed:c},load:{brightness:c?1:0},loadText:c?'лампа горит':'лампа не горит'};},
    probes:[{id:'dut',label:'На кнопке',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t2',W_RED],['load.t1','src.t1',W_BLK]],
    flows:[{seq:['src','w0','dut','w1','-load','w2'],key:'I'}],
    tasks:[
      {text:'Нажми и удерживай кнопку',check:st=>st.pressed},
      {text:'Отпусти — лампа погаснет',check:st=>!st.pressed},
      {text:'Измерь напряжение на отпущенной кнопке',check:(st,h,rig)=>!st.pressed&&rig.probe==='dut'&&h.seenDut}
    ],
    predict:{q:'Кнопка без фиксации. Что будет с лампой, когда отпустишь кнопку?',options:['Продолжит гореть','Погаснет — пружина разомкнёт мостик','Будет мигать'],correct:1,
      explain:'Возвратная пружина поднимает толкатель и мостик отходит от контактов. Чтобы цепь оставалась включённой после отпускания, в схемах пускателей ставят «самоподхват».'},
    status(st){return st.pressed?{t:'НАЖАТА',d:'Мостик прижат к контактам 3–4: цепь замкнута, лампа горит.'}:{t:'ОТПУЩЕНА',d:'Пружина подняла мостик — контакт NO разомкнут, на кнопке <b>12 В</b>.'};},
    callouts:[{at:'dut.actuator',text:'Зажми мышью толкатель — это нажатие. Отпусти — пружина вернёт его.'},{at:'dut.contacts',text:'Подвижный <b>мостик</b> замыкает неподвижные контакты 3 и 4.'}]
  },
  breaker:{
    title:'Автомат отключает перегрузку и КЗ',
    source:{kind:'mains',label:'~230 В  50 Гц'},load:'lamp',
    init:()=>({on:false,tripped:false,mode:'normal',heat:0,magTrip:false,trip:''}),
    actions:[{id:'toggle',label:'Взвести / отключить'},{id:'overload',label:'Перегрузка 25 А'},{id:'short',label:'Короткое замыкание',danger:true}],
    onAction(st,id,ph,h,rig){
      if(ph==='up')return;
      if(id==='toggle'){if(st.tripped){st.tripped=false;st.on=true;}else st.on=!st.on;st.mode='normal';st.magTrip=false;st.trip='';}
      if(id==='overload'){if(!st.on||st.tripped){toast('Сначала взведи автомат');return;}st.mode='overload';}
      if(id==='short'){if(!st.on||st.tripped){toast('Сначала взведи автомат');return;}st.mode='short';st.tripped=true;st.magTrip=true;st.trip='mag';h.magTrip=true;if(rig){rig.arcAt='dut.arc_chute';rig.sparkAt='load.t1';}}
    },
    tick(st,dt,h,rig){
      if(st.on&&!st.tripped&&st.mode==='overload'){st.heat=Math.min(1,st.heat+dt*0.28);if(st.heat>=1){st.tripped=true;st.trip='therm';h.thermTrip=true;if(rig)rig.arcAt='dut.arc_chute';}return true;}
      if(st.heat>0&&(st.tripped||st.mode!=='overload')){st.heat=Math.max(0,st.heat-dt*0.12);return true;}
      return false;
    },
    solve(st){
      const c=st.on&&!st.tripped,I=c?(st.mode==='overload'?25:0.43):0;
      return{I,V:{dut:c?I*0.006:230,load:c?229:0},dut:{on:st.on,tripped:st.tripped,heat:st.heat,magTrip:st.magTrip},load:{brightness:c?1:0},
        loadText:c?(st.mode==='overload'?'перегрузка!':'лампа горит'):(st.tripped?'сработал':'отключено')};
    },
    probes:[{id:'dut',label:'На автомате',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_BRN],['dut.t2','load.t2',W_BRN],['load.t1','src.t1',W_BLU]],
    flows:[{seq:['w0','dut','w1','-load','w2'],key:'I'}],
    tasks:[
      {text:'Включи автомат рычагом',check:st=>st.on&&!st.tripped},
      {text:'Дай перегрузку — дождись теплового расцепителя',check:(st,h)=>h.thermTrip},
      {text:'Взведи снова и устрой КЗ',check:(st,h)=>h.magTrip}
    ],
    predict:{q:'Что разомкнёт цепь быстрее при коротком замыкании?',options:['Биметаллическая пластина','Электромагнитный расцепитель (катушка с бойком)','Ничего — автомат сгорит'],correct:1,
      explain:'Ток КЗ в сотни ампер мгновенно втягивает сердечник катушки (≈ 0,01 с). Биметалл греется секунды и минуты — он защищает от перегрузки, а не от КЗ.'},
    status(st){
      if(st.trip==='mag')return{t:'СРАБОТАЛ: КЗ',d:'Боёк электромагнита ударил по механизму за ~10 мс, дуга загнана в камеру из пластин.'};
      if(st.trip==='therm')return{t:'СРАБОТАЛ: ПЕРЕГРУЗКА',d:'Биметалл нагрелся, изогнулся и освободил защёлку механизма.'};
      if(st.on&&st.mode==='overload')return{t:'ПЕРЕГРУЗКА',d:'25 А при номинале 16 А: биметаллическая пластина нагревается и изгибается…'};
      return st.on?{t:'ВКЛЮЧЁН',d:'Контакты замкнуты, лампа горит. На автомате ≈ 0 В.'}:{t:'ОТКЛЮЧЁН',d:'Рычаг внизу, контакты разведены, на клеммах автомата <b>230 В</b>.'};
    },
    callouts:[{at:'dut.lever',text:'Кликни по <b>рычагу</b>, чтобы взвести или отключить.'},{at:'dut.bimetal',text:'<b>Биметалл</b> изгибается от нагрева при перегрузке.'}]
  },
  fuse:{
    title:'Плавкая вставка перегорает при КЗ',
    source:{kind:'battery',V:12},load:'lamp',
    init:()=>({blown:false,heat:0,shorting:false}),
    actions:[{id:'short',label:'Короткое замыкание',danger:true},{id:'replace',label:'Заменить вставку'}],
    onAction(st,id,ph,h){if(ph==='up')return;if(id==='short'&&!st.blown){st.shorting=true;}if(id==='replace'){st.blown=false;st.heat=0;st.shorting=false;h.replaced=!!h.blownSeen;}},
    tick(st,dt,h,rig){
      if(st.shorting&&!st.blown){st.heat+=dt*2.2;if(st.heat>=1){st.blown=true;st.shorting=false;h.blownSeen=true;if(rig)rig.sparkAt='dut.wire';}return true;}
      if(st.heat>0&&!st.shorting){st.heat=Math.max(0,st.heat-dt);return true;}return false;
    },
    solve(st){
      const ok=!st.blown,I=ok?(st.shorting?40:0.5):0;
      return{I,V:{dut:ok?I*0.02:12,load:ok&&!st.shorting?11.99:0},dut:{blown:st.blown,heat:st.heat},load:{brightness:ok&&!st.shorting?1:0},
        loadText:st.blown?'лампа не горит':(st.shorting?'КЗ!':'лампа горит')};
    },
    probes:[{id:'dut',label:'На предохранителе',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t2',W_RED],['load.t1','src.t1',W_BLK]],
    flows:[{seq:['src','w0','dut','w1','-load','w2'],key:'I'}],
    tasks:[
      {text:'Устрой короткое замыкание',check:st=>st.blown},
      {text:'Измерь напряжение на сгоревшем предохранителе',check:(st,h,rig)=>st.blown&&rig.probe==='dut'&&h.seenDut},
      {text:'Замени вставку на такую же',check:(st,h)=>h.replaced&&!st.blown}
    ],
    predict:{q:'Что покажет мультиметр на СГОРЕВШЕМ предохранителе?',options:['0 В','12 В','Ток 40 А'],correct:1,
      explain:'Сгоревшая вставка — это разрыв цепи, как разомкнутый выключатель: всё напряжение источника падает на ней. Так электрики быстро находят сгоревший предохранитель.'},
    status(st){return st.blown?{t:'ПЕРЕГОРЕЛ',d:'Нить расплавилась за доли секунды (Q = I²Rt), на стекле — копоть. Цепь разорвана.'}:(st.shorting?{t:'КЗ!',d:'Ток 40 А раскаляет нить…'}:{t:'ИСПРАВЕН',d:'Нить целая, ток 0,5 А, лампа горит.'});},
    callouts:[{at:'dut.wire',text:'<b>Плавкая нить</b> — самое слабое место цепи, специально.'},{at:'dmm.jackV',text:'Мультиметр: щупы на клеммах держателя.'}]
  },
  relay:{
    title:'Слабый ток катушки управляет мощной лампой',
    source:{kind:'battery',V:12},load:'lamp',
    init:()=>({energized:false}),
    actions:[{id:'coil',label:'Подать 12 В на катушку'}],
    onAction(st,id,ph,h){if(id==='coil'&&ph!=='up'){st.energized=!st.energized;if(st.energized)h.wasOn=true;}},
    solve(st){const e=st.energized;return{I:e?0.5:0,Ic:e?0.14:0,V:{dut:e?0.01:12,coil:e?12:0,load:e?11.99:0},dut:{energized:e},load:{brightness:e?1:0},loadText:e?'лампа горит':'лампа не горит'};},
    probes:[{id:'dut',label:'На контактах 30–87',a:'dut.t1',b:'dut.t2'},{id:'coil',label:'На катушке 85–86',a:'dut.coilA',b:'dut.coilB'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t2',W_RED],['load.t1','src.t1',W_BLK],['src.t2','dut.coilA',0xf59e0b],['dut.coilB','src.t1',W_GRY]],
    flows:[{seq:['src','w0','dut','w1','-load','w2'],key:'I'},{seq:['w3','coil','w4'],key:'Ic'}],
    tasks:[
      {text:'Подай напряжение на катушку',check:st=>st.energized},
      {text:'Измерь напряжение на катушке',check:(st,h,rig)=>st.energized&&rig.probe==='coil'},
      {text:'Сними напряжение — пружина вернёт якорь',check:st=>!st.energized}
    ],
    predict:{q:'Катушка берёт 0,14 А. Какой ток пойдёт через лампу?',options:['Те же 0,14 А','0,5 А — цепь контактов отдельная','0 А'],correct:1,
      explain:'Катушка и контакты — две гальванически разные цепи. Маленький ток катушки только притягивает якорь, а ток нагрузки идёт через контакты 30–87.'},
    status(st){return st.energized?{t:'СРАБОТАЛО',d:'Магнитное поле притянуло якорь: COM (30) перешёл с NC (87a) на NO (87), лампа горит.'}:{t:'ОТПУЩЕНО',d:'Катушка обесточена, пружина держит COM на контакте NC (87a).'};},
    callouts:[{at:'dut.armature',text:'<b>Якорь</b> притягивается к сердечнику и двигает контакт.'},{at:'dut.coil',text:'<b>Катушка</b> 85–86: ≈ 85 Ом, 0,14 А.'}]
  },
  contactor:{
    title:'Пуск двигателя через магнитный пускатель',
    source:{kind:'mains',label:'~230 В  50 Гц'},load:'motor',buttons:true,
    init:()=>({energized:false,start:false,stop:false,noHold:false}),
    actions:[{id:'start',label:'ПУСК (SB2)',hold:true,green:true},{id:'stop',label:'СТОП (SB1)',hold:true,danger:true},{id:'nohold',label:'Ошибка: нет 13–14',toggle:true}],
    onAction(st,id,ph,h){
      if(id==='start'||id==='sb2')st.start=ph!=='up';
      if(id==='stop'||id==='sb1')st.stop=ph!=='up';
      if(id==='nohold'&&ph!=='up'){st.noHold=!st.noHold;if(st.noHold)h.noHoldOn=true;}
      if(id==='press')st.manual=ph!=='up';
      const was=st.energized;
      st.energized=!st.stop&&(st.start||(was&&!st.noHold));
      if(st.energized&&!st.start&&!st.noHold)h.selfHold=true;
      if(was&&!st.energized&&st.stop)h.stopped=true;
      if(st.noHold&&was&&!st.energized&&!st.start)h.noHoldDrop=true;
    },
    solve(st){
      const e=st.energized||st.manual;
      const ic=st.energized?0.06:0;
      return{I:e?3.5:0,IcBtn:st.start?ic:0,IcHold:st.start?0:ic,V:{coil:st.energized?230:0,dut:e?0.05:230,load:e?230:0},
        dut:{energized:st.energized,manual:st.manual},load:{running:e},sb1:{pressed:st.stop},sb2:{pressed:st.start},
        loadText:e?'двигатель работает':'двигатель стоит'};
    },
    probes:[{id:'coil',label:'На катушке A1–A2',a:'dut.coilA',b:'dut.coilB'},{id:'dut',label:'На контакте 1L1–2T1',a:'dut.t1',b:'dut.t2'}],
    wires:[['src.t2','dut.t1',W_BRN],['dut.t2','load.t1',W_BRN],['load.t2','src.t1',W_BLU],
           ['src.t2','sb1.t1',0xf59e0b],['sb1.t2','sb2.t1',0xf59e0b],['sb2.t2','dut.coilA',0xf59e0b],['dut.coilB','src.t1',W_GRY],
           ['sb2.t1','dut.a13',0xa855f7],['dut.a14','sb2.t2',0xa855f7]],
    hideWires:st=>st.noHold?[7,8]:[],
    flows:[{seq:['w0','dut','w1','load','w2'],key:'I'},{seq:['w3','sb1','w4','sb2','w5','coil','w6'],key:'IcBtn'},{seq:['w3','sb1','w4','w7','w8','w5','coil','w6'],key:'IcHold'}],
    tasks:[
      {text:'Нажми ПУСК — двигатель запустится',check:st=>st.energized&&st.start},
      {text:'Отпусти ПУСК — двигатель продолжит работать',check:(st,h)=>h.selfHold},
      {text:'Нажми СТОП',check:(st,h)=>h.stopped},
      {text:'Включи «ошибку монтажа» и попробуй снова',check:(st,h)=>h.noHoldDrop}
    ],
    predict:{q:'Почему двигатель не останавливается, когда отпускаешь ПУСК?',options:['Кнопка залипает','Блок-контакт 13–14 шунтирует кнопку ПУСК («самоподхват»)','Катушка остаётся намагниченной'],correct:1,
      explain:'Как только пускатель включился, его вспомогательный контакт 13–14 замыкается параллельно кнопке ПУСК и сам держит катушку под напряжением. Разорвать эту цепь может только СТОП (NC) или пропадание напряжения — это ещё и защита от самозапуска.'},
    status(st){
      if(st.energized)return{t:'ВКЛЮЧЁН',d:'Катушка A1–A2 под 230 В, якорь притянут, мостики замкнули полюса и 13–14. '+(st.start?'':'Держит <b>самоподхват</b>.')};
      return st.noHold?{t:'ОШИБКА МОНТАЖА',d:'Без контакта 13–14 пускатель работает только пока держишь ПУСК.'}:{t:'ОТКЛЮЧЁН',d:'Пружины отжали якорь, главные контакты разомкнуты.'};
    },
    callouts:[{at:'sb2.actuator',text:'Зажми зелёную <b>ПУСК</b> (NO), красная — <b>СТОП</b> (NC).'},{at:'dut.aux',text:'<b>13–14</b> — блок-контакт самоподхвата.'}]
  },
  resistor:{
    title:'Резистор ограничивает ток светодиода',
    source:{kind:'aa'},load:'led',
    init:()=>({R:220,burnt:false}),
    actions:[{id:'r100',label:'100 Ом'},{id:'r220',label:'220 Ом'},{id:'r1000',label:'1 кОм'},{id:'r10000',label:'10 кОм'},{id:'r0',label:'Без резистора',danger:true}],
    onAction(st,id,ph,h){if(ph==='up')return;const R=+id.slice(1);if(id==='r0'){st.burnt=true;h.burnt=true;}else{st.R=R;st.burnt=false;h['r'+R]=true;}},
    solve(st){
      if(st.burnt)return{I:0,V:{dut:0,load:4.5},dut:{R:st.R},load:{brightness:0,burnt:true},loadText:'светодиод сгорел'};
      const I=Math.max(0,(4.5-2.0)/st.R),b=Math.min(1,Math.pow(I/0.012,0.6));
      return{I,V:{dut:I*st.R,load:2.0-(0.02-I)*3},dut:{R:st.R,heat:0},load:{brightness:b},loadText:b>0.7?'ярко':(b>0.25?'горит':'еле светится')};
    },
    probes:[{id:'dut',label:'На резисторе',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На светодиоде',a:'load.t1',b:'load.t2'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t1',W_RED],['load.t2','src.t1',W_BLK]],
    flows:[{seq:['src','w0','dut','w1','load','w2'],key:'I'}],
    tasks:[
      {text:'Поставь 1 кОм — светодиод потускнеет',check:(st,h)=>h.r1000},
      {text:'Поставь 100 Ом — станет ярче',check:(st,h)=>h.r100},
      {text:'Измерь напряжение на светодиоде',check:(st,h,rig)=>rig.probe==='load'&&!st.burnt},
      {text:'Узнай, что будет без резистора',check:(st,h)=>h.burnt}
    ],
    predict:{q:'Сопротивление выросло с 220 Ом до 1 кОм. Что будет с током?',options:['Вырастет','Уменьшится примерно в 4,5 раза','Не изменится'],correct:1,
      explain:'Закон Ома: I = (4,5 В − 2 В) / R. При 220 Ом это 11 мА, при 1 кОм — 2,5 мА. Цветные полосы на корпусе сразу меняются: смотри, как кодируется номинал.'},
    status(st){if(st.burnt)return{t:'СГОРЕЛ',d:'Без резистора ток ограничен только батареей — сотни мА. Кристалл LED перегрелся за миг.'};
      const b=resistorBands(st.R);return{t:st.R>=1000?(st.R/1000)+' кОм':st.R+' Ом',d:'Полосы: '+['чёрный','коричневый','красный','оранжевый','жёлтый','зелёный','синий','фиолетовый','серый','белый'][b[0]]+', '+['чёрный','коричневый','красный','оранжевый','жёлтый','зелёный','синий','фиолетовый','серый','белый'][b[1]]+', множитель '+(b[2]>=0?['чёрный','коричневый','красный','оранжевый','жёлтый'][b[2]]:'золотой')+', допуск — золото.'};},
    callouts:[{at:'dut.paint',text:'<b>Цветные полосы</b> — номинал. Меняй сопротивление кнопками внизу.'},{at:'load.lens',text:'Яркость светодиода зависит от тока.'}]
  },
  led:{
    title:'Светодиод светит только в одну сторону',
    source:{kind:'aa'},load:null,aux:'resistor',
    init:()=>({reversed:false,burnt:false}),
    actions:[{id:'flip',label:'Перевернуть светодиод'},{id:'nores',label:'Убрать резистор',danger:true},{id:'fix',label:'Новый светодиод + резистор'}],
    onAction(st,id,ph,h){if(ph==='up')return;if(id==='flip'){st.reversed=!st.reversed;if(st.reversed)h.flipped=true;}if(id==='nores'){st.burnt=true;h.burnt=true;}if(id==='fix'){st.burnt=false;}},
    swapDut:st=>st.reversed,
    solve(st){
      if(st.burnt)return{I:0,V:{dut:4.5,aux:0},dut:{brightness:0,burnt:true},loadText:'светодиод сгорел'};
      if(st.reversed)return{I:0,V:{dut:4.5,aux:0},dut:{brightness:0},loadText:'не горит'};
      const I=(4.5-2.0)/220;return{I,V:{dut:2.0,aux:I*220},dut:{brightness:1},loadText:'горит'};
    },
    probes:[{id:'dut',label:'На светодиоде',a:'dut.t1',b:'dut.t2'},{id:'aux',label:'На резисторе',a:'aux.t1',b:'aux.t2'}],
    wires:[['src.t2','aux.t1',W_RED],['aux.t2','dut.t1',W_RED],['dut.t2','src.t1',W_BLK]],
    flows:[{seq:['src','w0','aux','w1','dut','w2'],key:'I'}],
    tasks:[
      {text:'Переверни светодиод',check:st=>st.reversed},
      {text:'Измерь напряжение на перевёрнутом светодиоде',check:(st,h,rig)=>st.reversed&&rig.probe==='dut'&&h.seenDut},
      {text:'Верни длинную ножку к «+»',check:(st,h)=>h.flipped&&!st.reversed&&!st.burnt}
    ],
    predict:{q:'Какую ножку светодиода подключают к «+» источника?',options:['Короткую — у среза на корпусе','Длинную — это анод','Любую, разницы нет'],correct:1,
      explain:'Длинная ножка — анод (+), короткая и срез на фланце — катод (−). Наоборот P-N переход заперт: тока нет, и всё напряжение батареи оказывается на светодиоде.'},
    status(st){if(st.burnt)return{t:'СГОРЕЛ',d:'Без резистора ток превысил 20 мА в разы — кристалл разрушен.'};
      return st.reversed?{t:'ОБРАТНОЕ ВКЛЮЧЕНИЕ',d:'Анод на «−»: переход заперт, тока нет, на светодиоде <b>4,5 В</b>.'}:{t:'ПРЯМОЕ ВКЛЮЧЕНИЕ',d:'Анод (длинная ножка) на «+»: течёт 11 мА, на светодиоде ≈ 2 В, остальное — на резисторе.'};},
    callouts:[{at:'dut.leads',text:'<b>Длинная ножка</b> — анод (+). Срез на фланце — катод.'},{at:'aux.paint',text:'Резистор <b>220 Ом</b> ограничивает ток.'}]
  },
  diode:{
    title:'Диод пропускает ток только от анода к катоду',
    source:{kind:'battery',V:12},load:'lamp',
    init:()=>({reversed:false}),
    actions:[{id:'flip',label:'Перевернуть диод'}],
    onAction(st,id,ph,h){if(id==='flip'&&ph!=='up'){st.reversed=!st.reversed;if(st.reversed)h.flipped=true;}},
    swapDut:st=>st.reversed,
    solve(st){return st.reversed?{I:0,V:{dut:12,load:0},dut:{bias:'rev'},load:{brightness:0},loadText:'лампа не горит'}
                                :{I:0.47,V:{dut:0.72,load:11.28},dut:{bias:'fwd'},load:{brightness:0.95},loadText:'лампа горит'};},
    probes:[{id:'dut',label:'На диоде',a:'dut.t1',b:'dut.t2'},{id:'load',label:'На лампе',a:'load.t2',b:'load.t1'}],
    wires:[['src.t2','dut.t1',W_RED],['dut.t2','load.t2',W_RED],['load.t1','src.t1',W_BLK]],
    flows:[{seq:['src','w0','dut','w1','-load','w2'],key:'I'}],
    tasks:[
      {text:'Измерь падение напряжения на открытом диоде',check:(st,h,rig)=>!st.reversed&&rig.probe==='dut'&&h.seenDut},
      {text:'Переверни диод полосой к «+»',check:st=>st.reversed},
      {text:'Верни как было',check:(st,h)=>h.flipped&&!st.reversed}
    ],
    predict:{q:'С какой стороны у диода 1N4007 катод?',options:['Со стороны серебристой полосы','С противоположной стороны','У диода нет катода'],correct:0,
      explain:'Полоса на корпусе — катод (−). Ток идёт от анода к катоду; на открытом кремниевом диоде падает ≈ 0,7 В. В обратную сторону запирающий слой расширяется и тока нет.'},
    status(st){return st.reversed?{t:'ЗАКРЫТ',d:'Обратное смещение: запирающий слой расширился, на диоде все <b>12 В</b>.'}:{t:'ОТКРЫТ',d:'Прямое смещение: ток 0,47 А, на диоде всего <b>0,7 В</b>.'};},
    callouts:[{at:'dut.cathode_band',text:'<b>Полоса</b> = катод (−).'},{at:'dut.barrier',text:'<b>P-N переход</b> — «клапан» для тока.'}]
  },
  lamp:{
    title:'Лампа накаливания: ток, нагрев и бросок тока',
    source:{kind:'battery',V:12},load:null,
    init:()=>({on:false,half:false,inrush:0}),
    actions:[{id:'toggle',label:'Включить / выключить'},{id:'half',label:'Питание 6 В',toggle:true}],
    onAction(st,id,ph,h){if(ph==='up')return;if(id==='toggle'){st.on=!st.on;if(st.on){st.inrush=1;h.wasOn=true;}}if(id==='half'){st.half=!st.half;if(st.half&&st.on)h.half=true;}},
    tick(st,dt){if(st.inrush>0){st.inrush=Math.max(0,st.inrush-dt*4);return true;}return false;},
    solve(st){
      if(!st.on)return{I:0,V:{dut:0},dut:{brightness:0},loadText:'выключена'};
      const V=st.half?6:12,Ihot=st.half?0.35:0.5,I=Ihot*(1+st.inrush*7);
      return{I,V:{dut:V},dut:{brightness:st.half?0.3:1},loadText:st.inrush>0.05?'бросок тока!':(st.half?'тускло':'горит')};
    },
    probes:[{id:'dut',label:'На лампе',a:'dut.t2',b:'dut.t1'}],
    wires:[['src.t2','dut.t2',W_RED],['dut.t1','src.t1',W_BLK]],
    flows:[{seq:['src','w0','-dut','w1'],key:'I'}],
    tasks:[
      {text:'Включи лампу — заметь бросок тока',check:(st,h)=>h.wasOn},
      {text:'Снизь питание до 6 В',check:(st,h)=>h.half},
      {text:'Выключи лампу',check:(st,h)=>h.half&&!st.on}
    ],
    predict:{q:'Холодная нить имеет сопротивление в ~10 раз меньше горячей. Когда лампа чаще всего перегорает?',options:['В момент включения','Через час работы','В момент выключения'],correct:0,
      explain:'При включении холодная спираль берёт в 7–10 раз больший ток, тонкие участки мгновенно перегреваются. Поэтому лампы «щёлкают» чаще всего при включении.'},
    status(st){return st.on?{t:st.half?'6 В':'12 В',d:st.half?'Нить нагрета слабее — светит тускло и красновато.':'Спираль раскалена до ≈ 2700 °C, 95 % энергии уходит в тепло.'}:{t:'ВЫКЛЮЧЕНА',d:'Нить холодная, её сопротивление ≈ 2,5 Ом.'};},
    callouts:[{at:'dut.filament',text:'<b>Вольфрамовая спираль</b> светится от нагрева током.'},{at:'dut.base',text:'Цоколь E27: резьба и центральный контакт.'}]
  },
  motor:{
    title:'Ток двигателя растёт при заклинивании',
    source:{kind:'mains',label:'~380 В  3 фазы'},load:null,
    init:()=>({running:false,stalled:false,heat:0}),
    actions:[{id:'toggle',label:'Пуск / стоп'},{id:'stall',label:'Заклинить вал',toggle:true,danger:true}],
    onAction(st,id,ph,h){if(ph==='up')return;if(id==='toggle'){st.running=!st.running;if(st.running)h.ran=true;}if(id==='stall'){st.stalled=!st.stalled;if(st.stalled&&st.running)h.stalledRun=true;}},
    tick(st,dt,h){if(st.running&&st.stalled){st.heat=Math.min(1,st.heat+dt*0.2);return true;}if(st.heat>0){st.heat=Math.max(0,st.heat-dt*0.1);return true;}return false;},
    solve(st){const I=st.running?(st.stalled?24:3.5):0;return{I,V:{dut:st.running?380:0},dut:{running:st.running,stalled:st.stalled},loadText:st.running?(st.stalled?'вал заклинен!':'вращается'):'стоит'};},
    probes:[{id:'dut',label:'На обмотке U–W',a:'dut.t1',b:'dut.t2'}],
    wires:[['src.t2','dut.t1',W_BRN],['dut.t2','src.t1',0x111827]],
    flows:[{seq:['w0','dut','w1'],key:'I'}],
    tasks:[
      {text:'Запусти двигатель',check:st=>st.running&&!st.stalled},
      {text:'Заклинь вал на работающем двигателе',check:(st,h)=>h.stalledRun},
      {text:'Останови двигатель',check:(st,h)=>h.stalledRun&&!st.running}
    ],
    predict:{q:'Что происходит с током двигателя, если заклинить вал?',options:['Падает до нуля','Растёт в 5–7 раз — обмотки перегреваются','Не меняется'],correct:1,
      explain:'У неподвижного ротора нет противо-ЭДС, и ток ограничен только сопротивлением обмоток — как при пуске. Без теплового реле обмотка сгорит за минуты.'},
    status(st){return st.running?(st.stalled?{t:'ЗАКЛИНИВАНИЕ',d:'Ток 24 А вместо 3,5 А — обмотки краснеют от перегрева.'}:{t:'РАБОТАЕТ',d:'Вращающееся поле статора тянет ротор: 2850 об/мин, 3,5 А.'}):{t:'СТОИТ',d:'Напряжение снято.'};},
    callouts:[{at:'dut.shaft',text:'<b>Вал</b>: кнопка «Заклинить» имитирует застрявший механизм.'},{at:'dut.pe_bolt',text:'Корпус обязательно заземляют через <b>PE</b>.'}]
  }
};
"""
