# -*- coding: utf-8 -*-
"""
«Щиток», troubleshooting mode: a correctly wired modern board gets one hidden fault.
The student reads the complaint, measures with a multimeter, switches breakers, unplugs
appliances, detaches wires and names the culprit. Readings come from a nodal solution of the
whole board (wires, contacts, loads, faults), so they stay true for any pair of terminals.
Plugs into parts_board.py / parts_board2.py as BD_MODES.fault.
"""

BOARD3_JS = r"""
/* ================= TROUBLESHOOTING ON THE MODERN BOARD ================= */
/* devices of the modern solution: D1 main breaker, D2 SPD, D3 meter, D4 voltage relay, D5 RCD,
   D6 light C10, D7 sockets C16, D8 stove C32, D9 bathroom RCBO 10 mA, D10 washing machine RCBO 30 mA.
   fault: wire [a,b] is open (or has resistance R); pole [device, L|N] is burnt;
   line: {g, at: cable|load, LN / LPE / NPE: resistance of the damaged insulation, P: total load} */
const BF_LOAD={light:'лампы',sock:'приборы в розетках',stove:'плита',bath:'полотенцесушитель',wash:'стиральная машина'};
const bfFrac=(a,b)=>`<span class="bd-frac"><i>${a}</i><i>${b}</i></span>`;
const BF_CASES=[
{id:'c1',lv:1,par:2,say:'Во всей квартире погас свет. Розетки и плита работают, автоматы все включены.',pole:['D6','L'],sus:{k:'dev',id:'D6'},
 hints:['Не работает одна линия. Иди по ней от автомата к лампам.','Чёрный щуп поставь на шину N и оставь там. Красным проверь автомат света C10: сначала верхнюю клемму, потом нижнюю.'],
 why:'В автомате света C10 подгорел контакт. Рычаг включён, на верхней клемме 230 В, а на нижней 0. Автомат меняют целиком.',
 path:['Автомат C10, верхняя клемма ↔ шина N: 230 В.','Автомат C10, нижняя клемма ↔ шина N: 0 В. Фаза потерялась внутри автомата.']},
{id:'c2',lv:1,par:3,say:'Розетки не работают. Хозяин проверил индикаторной отвёрткой: она светится в обоих гнёздах.',wire:['nbus:2','g:sock:N'],sus:{k:'wire',id:'nbus:2|g:sock:N'},
 hints:['Фаза в обоих гнёздах бывает, когда оборван ноль: она приходит на второе гнездо через включённый прибор.','Измерь напряжение между клеммой N линии «Розетки» и шиной PE. Потом между шиной N и шиной PE.'],
 why:'Отгорел синий провод между шиной N и линией розеток. Ток не может вернуться, поэтому приборы не работают, а фаза через них видна на нуле.',
 path:['«Розетки» L ↔ шина PE: 230 В, фаза есть.','«Розетки» N ↔ шина PE: тоже 230 В, а должно быть 0.','Шина N ↔ шина PE: почти 0 В. Значит, обрыв в проводе между шиной N и линией.']},
{id:'c3',lv:1,par:2,say:'Плита не включается. Автомат плиты включён, остальные линии работают.',wire:['D8:out','g:stove:L'],sus:{k:'wire',id:'D8:out|g:stove:L'},
 hints:['Проверь, выходит ли фаза из автомата C32.','Если на выходе автомата 230 В, иди дальше по проводу: измерь на клемме L линии «Плита».'],
 why:'Коричневый провод от автомата C32 к линии плиты выпал из клеммы. До неё 230 В, после неё 0.',
 path:['Автомат C32, нижняя клемма ↔ шина N: 230 В.','«Плита» L ↔ шина N: 0 В. Обрыв в проводе между ними.']},
{id:'c4',lv:1,par:1,say:'Дифавтомат стиральной машины отключается сразу, как только его взводят.',line:{g:'wash',at:'load',LPE:4700},sus:{k:'load',id:'wash'},
 hints:['Дифавтомат смотрит и на прибор, и на кабель. Убери из цепи прибор.','Отключи стиральную машину от розетки и взведи дифавтомат ещё раз.'],
 why:'В машине пробит нагреватель: через воду фаза попадает на корпус. По проводу PE уходит около 50 мА, и дифавтомат на 30 мА отключает линию. Без машины он держится, значит кабель цел.',
 path:['Выключить машину и взвести дифавтомат: держится.','Сними напряжение и измерь сопротивление «Стиральная» L ↔ PE с машиной: около 4,7 кОм вместо обрыва цепи.']},
{id:'c5',lv:1,par:1,say:'Автомат света отключается с хлопком, как только его включают.',line:{g:'light',at:'load',LN:0.25},sus:{k:'load',id:'light'},
 hints:['Хлопок и мгновенное отключение похожи на короткое замыкание. Оно в кабеле или в светильнике?','Выключи лампы и попробуй включить автомат.'],
 why:'Короткое замыкание в светильнике: фаза и ноль соединились в патроне. Без ламп автомат держится, поэтому кабель исправен.',
 path:['Выключить лампы и включить автомат C10: держится.','Без напряжения, при отключённом автомате C10, «Свет» L ↔ N: с лампами меньше 1 Ом, без ламп цепи нет.']},
{id:'c6',lv:2,par:1,say:'Дифавтомат ванной не взводится. Хозяин думает на полотенцесушитель, он новый.',line:{g:'bath',at:'cable',LPE:3300},sus:{k:'cable',id:'bath'},
 hints:['Проверь версию хозяина: отключи полотенцесушитель и взведи дифавтомат.','Сними напряжение и измерь сопротивление между L и PE линии «Ванная» без полотенцесушителя.'],
 why:'Кабель ванной повредили в стене, например шурупом. Фаза через сырую штукатурку уходит в PE, около 70 мА. Дифавтомат отключается и без прибора.',
 path:['Отключить полотенцесушитель и взвести дифавтомат: снова отключается.','Без напряжения «Ванная» L ↔ PE: около 3,3 кОм, хотя прибор отключён. Утечка в кабеле.']},
{id:'c7',lv:2,par:2,say:'Во всей квартире нет электричества. На табло реле напряжения светится 230 В, рычаги включены.',pole:['D4','L'],sus:{k:'dev',id:'D4'},
 hints:['Табло реле показывает напряжение на его входе. А что на выходе?','Чёрный щуп на шину PE, красный на верхнюю, потом на нижнюю клемму L реле.'],
 why:'В реле напряжения подгорел контакт. Вольтметр реле питается от входа и показывает 230 В, а на выходе фазы нет.',
 path:['Реле, L сверху ↔ шина PE: 230 В.','Реле, L снизу ↔ шина PE: 0 В. Фаза потерялась внутри реле.']},
{id:'c8',lv:2,par:2,say:'Автомат плиты отключается с хлопком сразу после включения. Плиту купили вчера.',line:{g:'stove',at:'cable',LN:0.2},sus:{k:'cable',id:'stove'},
 hints:['Отключи плиту и попробуй ещё раз.','Сними напряжение и при отключённых плите и автомате C32 измерь сопротивление «Плита» L ↔ N.'],
 why:'Короткое замыкание в кабеле плиты. Плиту отключили, а сопротивление между L и N всё равно почти ноль. Новая плита ни при чём.',
 path:['Отключить плиту и включить автомат C32: снова хлопок.','Без напряжения «Плита» L ↔ N: меньше 1 Ом при отключённой плите. Замыкание в кабеле.']},
{id:'c9',lv:2,par:3,say:'Нет света, не работают розетки и плита. Ванная и стиральная машина работают. УЗО включено.',pole:['D5','N'],sus:{k:'dev',id:'D5'},
 hints:['Три линии пропали вместе. Найди аппарат, который у них общий.','Проверь УЗО: сверху L ↔ N, снизу L ↔ N. Потом каждую нижнюю клемму относительно PE.'],
 why:'В УЗО подгорел контакт нуля. Фаза проходит, а ноль нет, поэтому шина N отрезана. Через включённые приборы на ней появилась фаза: это опасно, синий провод бьёт током.',
 path:['УЗО сверху, L ↔ N: 230 В.','УЗО снизу, L ↔ N: 0 В.','УЗО снизу, N ↔ шина PE: 230 В, хотя сверху на N ноль. Контакт N внутри УЗО не замыкает.']},
{id:'c10',lv:2,par:3,say:'В квартире ничего не работает, табло реле напряжения не светится. У соседей свет есть.',wire:['D1:Nout','D3:Nin'],sus:{k:'wire',id:'D1:Nout|D3:Nin'},
 hints:['Табло погасло, значит питание пропало ещё до реле. Проверяй по порядку: вводной автомат, счётчик.','Сравни L ↔ N на выходе вводного автомата и на входе счётчика.'],
 why:'Синий провод между вводным автоматом и счётчиком не зажат в клемме. Фаза дальше идёт, а ноль нет, поэтому не работает вся квартира.',
 path:['Вводной автомат снизу, L ↔ N: 230 В.','Счётчик сверху, L ↔ N: 0 В.','Счётчик, L сверху ↔ шина PE: 230 В. Фаза дошла, оборван ноль.']},
{id:'c11',lv:2,par:2,say:'Автомат розеток отключается через несколько минут после включения. Хлопка нет. В квартире стало холодно, включили обогреватели.',line:{g:'sock',at:'load',P:6000},sus:{k:'load',id:'sock'},
 hints:['Короткое замыкание отключает мгновенно. Задержка в минуты — это перегрузка.','Сними напряжение, оставь автомат C16 отключённым и измерь сопротивление «Розетки» L ↔ N с приборами. По нему можно найти ток.'],
 why:`Перегрузка: в розетки включили около 6 кВт. Ток I = ${bfFrac('6000 Вт','230 В')} ≈ 26 А, автомат C16 нагрелся и отключил линию. Он исправен. Менять его на C25 нельзя: перегреется кабель. Часть приборов надо включить в другую линию.`,
 path:['Отключить приборы и включить автомат C16: держится.',`Без напряжения, при отключённом автомате C16, «Розетки» L ↔ N с приборами: около 8,8 Ом. Ток ${bfFrac('230 В','8,8 Ом')} ≈ 26 А, это перегрузка, а не замыкание.`]},
{id:'c12',lv:3,par:2,say:'Корпус стиральной машины щиплется, если стоять босиком на полу. Машина стирает, ничего не отключается.',wire:['pebus:6','g:wash:PE'],sus:{k:'wire',id:'pebus:6|g:wash:PE'},
 hints:['Корпус машины соединён с проводом PE. Что должно быть между ним и шиной PE?','Измерь напряжение «Стиральная» PE ↔ шина PE при включённой машине.'],
 why:'Оборван жёлто-зелёный провод стиральной машины. Сетевой фильтр внутри неё выдаёт на корпус около половины напряжения сети. Обычно этот слабый ток уходит в PE, а без PE — через человека. При пробое нагревателя на корпусе было бы уже 230 В.',
 path:['«Стиральная» PE ↔ шина PE: около 115 В, а должно быть 0.','Без напряжения сопротивление между ними: цепи нет. Провод PE оборван.']},
{id:'c13',lv:3,par:3,say:'Свет тускнеет, когда работает плита. Ничего не отключается, у щитка пахнет горелым.',wire:['D5:Nout','nbus:0'],R:3,sus:{k:'wire',id:'D5:Nout|nbus:0'},
 hints:['Под нагрузкой где-то теряется напряжение. На исправном проводе между его концами почти 0 В.','Измерь напряжение между шиной N и шиной PE. Потом ищи провод, на концах которого осталось несколько десятков вольт.'],
 why:'Плохой контакт в проводе от УЗО к шине N, около 3 Ом. Через него идёт ток трёх линий, на нём теряются десятки вольт, и контакт греется. Так начинаются пожары в щитках: клемму зачищают и затягивают.',
 path:['«Свет» L ↔ N: меньше 200 В.','Шина N ↔ шина PE: около 40 В, а должно быть почти 0. Потеря на нуле.','УЗО, N снизу ↔ шина N: те же 40 В на концах одного провода.']},
{id:'c14',lv:3,par:3,say:'УЗО отключается сразу после включения. Хозяин выключил автомат розеток, это не помогло.',line:{g:'sock',at:'cable',NPE:0.2},sus:{k:'cable',id:'sock'},
 hints:['Однополюсный автомат отключает только фазу. Ноль линии остаётся на шине N.','Сними напряжение и прозвони шину N ↔ шина PE. Потом отсоединяй нули линий от шины N по одному, пока связь не пропадёт.'],
 why:'В кабеле розеток ноль касается PE. Часть тока возвращается по PE мимо УЗО, оно видит разницу и отключается. Автомат розеток не помогает, потому что не разрывает ноль.',
 path:['Без напряжения шина N ↔ шина PE: меньше 1 Ом, а должны быть разделены.','Отсоединить синий провод розеток от шины N: связь пропала.','«Розетки» N ↔ PE: меньше 1 Ом. Замыкание в этой линии, и приборы на него не влияют.']}
];
let bfDone={};try{bfDone=JSON.parse(localStorage.getItem('el_board_faults')||'{}')||{};}catch(e){}
const bfFresh=c=>({c:c||null,f:c||null,plug:{light:true,sock:true,stove:true,bath:true,wash:true},mode:'V',A:null,B:null,act:'A',n:0,bad:0,danger:0,hint:0,notes:[],sus:null,key:'',last:'',solved:false,said:null,V:null});
let bf=bfFresh();
const bfOn=()=>bdMode==='fault';
const bfWire=(a,b)=>bd.wires.find(w=>(w.a===a&&w.b===b)||(w.a===b&&w.b===a));

/* ---------- electrical model: nodal analysis of the board ---------- */
const BF_GW=200,BF_GC=250,BF_GMETER=1e-7,BF_GMIN=1e-10;
function bfNet(o){
  const ids=Object.keys(bdTerms),ix={};ids.forEach((t,i)=>ix[t]=i);
  const n=ids.length,G=Array.from({length:n},()=>new Float64Array(n)),J=new Float64Array(n),poles={},f=bf.f;
  const el=(a,b,g)=>{const i=ix[a],j=ix[b];if(i===undefined||j===undefined||!g)return;G[i][i]+=g;G[j][j]+=g;G[i][j]-=g;G[j][i]-=g;};
  const gnd=(a,g,U)=>{const i=ix[a];G[i][i]+=g;J[i]+=g*(U||0);};
  for(let i=0;i<n;i++)G[i][i]+=BF_GMIN;
  for(let i=1;i<BD_BUS;i++){el('nbus:0','nbus:'+i,1000);el('pebus:0','pebus:'+i,1000);}
  const fw=f&&f.wire&&bfWire(...f.wire);
  bd.wires.forEach(w=>{if(w.off)return;el(w.a,w.b,w===fw?(f.R?1/f.R:0):BF_GW);});
  bd.devices.forEach(d=>{
    const D=BD_DEV[d.type];if(D.kind!=='meter'&&(d.on===false||d.tripped))return;
    D.pairs.forEach(([a,b])=>{
      const r=a==='Nin'?'N':'L';if(f&&f.pole&&f.pole[0]===d.id&&f.pole[1]===r)return;
      el(d.id+':'+a,d.id+':'+b,BF_GC);(poles[d.id]=poles[d.id]||{})[r]=[ix[d.id+':'+a],ix[d.id+':'+b]];
    });
  });
  BD_GROUPS.forEach(g=>{
    const T=r=>'g:'+g.id+':'+r,on=bf.plug[g.id],l=f&&f.line&&f.line.g===g.id?f.line:null;
    if(on){
      el(T('L'),T('N'),(l&&l.P||g.P)/(230*230));
      if(g.id==='wash'&&o.power){el(T('L'),T('PE'),1e-5);el(T('N'),T('PE'),1e-5);} // mains filter: capacitors, invisible to an ohmmeter
    }
    if(l&&(l.at==='cable'||on)){if(l.LN)el(T('L'),T('N'),1/l.LN);if(l.LPE)el(T('L'),T('PE'),1/l.LPE);if(l.NPE)el(T('N'),T('PE'),1/l.NPE);}
  });
  if(o.power){gnd('in:L',20,230);gnd('in:N',1e4);gnd('in:PE',2);}
  if(o.probe){if(o.power)el(o.probe[0],o.probe[1],BF_GMETER);else{J[ix[o.probe[0]]]+=1;J[ix[o.probe[1]]]-=1;}}
  // elimination without pivoting: the matrix is symmetric and diagonally dominant
  for(let k=0;k<n;k++){const K=G[k],p=K[k];for(let i=k+1;i<n;i++){const q=G[i][k]/p;if(!q)continue;const R=G[i];for(let j=k;j<n;j++)R[j]-=q*K[j];J[i]-=q*J[k];}}
  const v=new Float64Array(n);
  for(let i=n-1;i>=0;i--){let s=J[i];const R=G[i];for(let j=i+1;j<n;j++)s-=R[j]*v[j];v[i]=s/R[i];}
  return{v:t=>v[ix[t]],I:(d,r)=>{const p=poles[d]&&poles[d][r];return p?(v[p[0]]-v[p[1]])*BF_GC:0;}};
}
/* protection reacts one device at a time: the one with the largest overcurrent, then the leakage ones */
function bfCompute(){
  bd.energized={};bf.V=null;
  if(bd.powered){
    let N=null;
    for(let k=0;k<12;k++){
      N=bfNet({power:true});let best=null;
      bd.devices.forEach(d=>{
        const D=BD_DEV[d.type];if(d.on===false||d.tripped)return;
        if(['qf1','qf2','diff'].includes(D.kind)){const r=Math.abs(N.I(d.id,'L'))/D.In;if(r>1.45&&(!best||best.how!=='I'||r>best.r))best={d,r,how:'I'};}
        if(['rcd','diff'].includes(D.kind)){const r=Math.abs(N.I(d.id,'L')+N.I(d.id,'N'))*1000/(D.mA||30);if(r>0.75&&(!best||best.how==='R'&&r>best.r))best={d,r,how:'R'};}
      });
      if(!best)break;
      const d=best.d,D=BD_DEV[d.type];d.tripped=true;bdSpark(d);
      bdMsg('warn',best.how==='I'?(best.r>5?`⚡ Хлопок! ${bfCap(bfDev(d))} отключился мгновенно.`:`⏱ ${bfCap(bfDev(d))} нагрелся и через несколько минут отключился.`):(D.kind==='rcd'?'🛡 Щелчок! УЗО отключилось.':`🛡 Щелчок! ${bfCap(bfDev(d))} отключился.`));
    }
    bf.V=N;
    BD_GROUPS.forEach(g=>{const U=Math.abs(N.v('g:'+g.id+':L')-N.v('g:'+g.id+':N')),on=bf.plug[g.id]&&U>120;bd.energized[g.id]=on?(g.id==='light'?Math.min(1,Math.pow(U/226,4)):true):false;});
  }
  bdApplyStates();bfMeasure(false);
}
/* ---------- multimeter ---------- */
const BF_K={Lin:'L сверху',Nin:'N сверху',Lout:'L снизу',Nout:'N снизу',in:'сверху',out:'снизу',PE:'PE'};
function bfDev(d){
  const D=BD_DEV[d.type],g={D6:'света',D7:'розеток',D8:'плиты',D9:'ванной',D10:'стиральной'}[d.id];
  return D.kind==='qf1'?`автомат ${g} ${D.short}`:(D.kind==='diff'?`дифавтомат ${g}`:({qf2:'вводной автомат',rcd:'УЗО',uzm:'реле напряжения',spd:'УЗИП',meter:'счётчик'}[D.kind]));
}
const bfCap=s=>s.charAt(0).toUpperCase()+s.slice(1);
function bfT(id){
  const p=id.split(':');
  if(p[0]==='in')return 'Ввод '+p[1];if(p[0]==='nbus')return 'Шина N';if(p[0]==='pebus')return 'Шина PE';
  if(p[0]==='g')return `«${BD_GROUPS.find(g=>g.id===p[1]).name}» ${p[2]}`;
  const d=bd.devices.find(x=>x.id===p[0]);return d?bfCap(bfDev(d))+', '+BF_K[p[1]]:id;
}
const bfNum=(x,k)=>x.toFixed(k).replace('.',',');
function bfRead(){
  if(!bf.A||!bf.B)return null;
  if(bf.mode==='V'){
    if(!bd.powered)return{t:'0,0',u:'В',s:'Напряжение снято'};
    const N=bfNet({power:true,probe:[bf.A,bf.B]}),U=Math.abs(N.v(bf.A)-N.v(bf.B));
    return{t:U<10?bfNum(U,1):String(Math.round(U)),u:'В',s:''};
  }
  if(bd.powered)return{t:'STOP',u:'',s:'Сопротивление меряют без напряжения',bad:true};
  if(bf.A===bf.B)return{t:'0,0',u:'Ом',s:''};
  const N=bfNet({probe:[bf.A,bf.B]}),R=Math.abs(N.v(bf.A)-N.v(bf.B));
  if(R>2e7)return{t:'OL',u:'',s:'Цепи нет'};
  if(R>=1e6)return{t:bfNum(R/1e6,1),u:'МОм',s:''};
  if(R>=1000)return{t:bfNum(R/1000,1),u:'кОм',s:''};
  return{t:bfNum(R,R<100?1:0),u:'Ом',s:R<1?'🔊 Пищит: цепь есть':''};
}
/* a new pair of terminals or another range is a measurement; a reading that changed by itself is only noted */
function bfMeasure(user){
  const r=bfRead(),key=r?[bf.A,bf.B].sort().join('|')+bf.mode:'';
  bf.r=r;if(!r){bf.key='';bf.last='';return;}
  const fresh=user&&key!==bf.key,txt=r.t+' '+r.u;
  if(r.bad){if(fresh&&!bf.solved&&bf.c)bf.danger++;if(fresh)bdMsg('error','⚠️ Омметр подключили под напряжением. У настоящего прибора сгорел бы предохранитель. Сначала сними напряжение.');}
  else if(fresh||(!user&&key===bf.key&&txt!==bf.last)){
    if(fresh&&bf.c&&!bf.solved)bf.n++;
    bf.notes.unshift(`${bfT(bf.A)} ↔ ${bfT(bf.B)}: <b>${r.t==='OL'?'цепи нет':txt}</b>`);bf.notes=bf.notes.slice(0,8);
  }
  bf.key=key;bf.last=txt;
}
function bfProbe(id){
  bf[bf.act]=id;const o=bf.act==='A'?'B':'A';if(!bf[o])bf.act=o;else if(bf.act==='B')bf.act='A';
  bfMeasure(true);bfProbes();bdRender();
}
function bfAct(p){bf.act=p;bdRender();}
function bfRange(m){bf.mode=m;bfMeasure(true);bdRender();}
function bfLift(){bf.A=bf.B=null;bf.act='A';bfMeasure(false);bfProbes();bdRender();}
function bfProbes(){
  if(!bdG.probes){bdG.probes=new THREE.Group();bdScene.add(bdG.probes);}
  const g=bdG.probes,M=ensureM3D();while(g.children.length){const m=g.children[0];g.remove(m);m.traverse(o=>{if(o.geometry)o.geometry.dispose();});}
  if(!bfOn())return;
  if(!bf.mats)bf.mats=bdG.probeMats=bdG.probeMats||{A:new THREE.MeshStandardMaterial({color:0xef4444,emissive:0x7f1d1d,emissiveIntensity:0.6,roughness:0.45}),B:new THREE.MeshStandardMaterial({color:0x1f2937,emissive:0x0b1220,emissiveIntensity:0.4,roughness:0.45})};
  ['A','B'].forEach(k=>{
    const t=bf[k]&&bdTerms[bf[k]];if(!t)return;
    const sx=k==='A'?1:-1,sy=t.side==='top'||t.side==='inc'?1:-1,dir=V3(0.4*sx,0.55*sy,1).normalize(),p=new THREE.Group();
    p.add(at(mCyl(0.05,0.02,0.9,M.metals.nickel,10),0,0.45,0));p.add(at(mCyl(0.19,0.13,1.9,bf.mats[k],16),0,1.75,0));p.add(at(mCyl(0.27,0.27,0.12,bf.mats[k],18),0,0.95,0));
    p.quaternion.setFromUnitVectors(V3(0,1,0),dir);p.position.copy(t.pos).add(V3(0,0,0.12));g.add(p);
    const ring=new THREE.Mesh(new THREE.TorusGeometry(0.42,0.07,8,30),new THREE.MeshBasicMaterial({color:k==='A'?0xf87171:0xe2e8f0,depthTest:false,transparent:true}));ring.position.copy(t.pos);ring.renderOrder=26;g.add(ring);
  });
}
/* ---------- actions ---------- */
function bfBoard(){
  bdModernBuild();bd.powered=true;bd.log=[];bd.results=null;bd.passed=false;bdHist=[];bdFuture=[];bdLive=false;
  bdSel=null;bdSelWire=null;bdPending=null;bdFocus=null;
}
function bfStart(id){
  bf=bfFresh(BF_CASES.find(c=>c.id===id));bfBoard();bdRebuild();bfProbes();bfCompute();bdFit();bdRender();
  const s=$('bdSide');if(s)s.scrollTop=0;
}
function bfRandom(){const c=BF_CASES,left=c.filter(x=>!bfDone[x.id]&&x!==bf.c),P=left.length?left:c.filter(x=>x!==bf.c);bfStart(P[Math.floor(Math.random()*P.length)].id);}
function bfList(){bf=bfFresh();bfBoard();bdRebuild();bfProbes();bfCompute();bdRender();}
function bfPower(){
  bd.powered=!bd.powered;bd.log=[];
  if(!bd.powered)bdMsg('info','⏹ Рубильник в подъезде отключён: L и N ввода отсоединены. Можно измерять сопротивление и отсоединять провода.');
  bfCompute();
  if(bd.powered&&!bd.log.length)bdMsg('info','⚡ Напряжение подано. Ни один аппарат не отключился.');
  bdRender();
}
function bfToggle(id){
  const d=bd.devices.find(x=>x.id===id);if(!d||['meter','spd'].includes(BD_DEV[d.type].kind))return;
  if(d.tripped){d.tripped=false;d.on=true;}else d.on=d.on===false;
  const n=bd.log.length,top=bd.log[0];bfCompute();
  if(d.on&&bd.powered&&bd.log[0]===top&&bd.log.length===n)bdMsg('info',`${bfCap(bfDev(d))}: включается и держится.`);
  bdRender();
}
function bfPlug(g){
  bf.plug[g]=!bf.plug[g];const top=bd.log[0];bfCompute();
  if(bd.log[0]===top)bdMsg('info',`${bfCap(BF_LOAD[g])}: ${bf.plug[g]?'подключено обратно':'отключено от линии'}.`);
  bdRender();
}
function bfDetach(k){
  const w=bd.wires.find(x=>bdWKey(x)===k);if(!w)return;
  if(bd.powered){toast('Сначала сними напряжение: провод под фазой не трогают');return;}
  w.off=!w.off;bdApplyWireMats();bfCompute();bdRender();
}
function bfSuspect(k,id){
  const same=bf.sus&&bf.sus.k===k&&bf.sus.id===id;bf.sus=same?null:{k,id};
  bdSel=!same&&k==='dev'?id:null;bdSelWire=!same&&k==='wire'?id:null;
  bdFocus=!same&&(k==='cable'||k==='load')?{key:'',ids:['L','N','PE'].map(r=>'g:'+id+':'+r)}:null;
  bdApplyWireMats();bdUpdateMarks();bdRender();
}
function bfSusName(s){
  if(s.k==='dev')return bfDev(bd.devices.find(d=>d.id===s.id));
  if(s.k==='wire'){const w=bd.wires.find(x=>bdWKey(x)===s.id);return `провод ${bfT(w.a)} — ${bfT(w.b)}`;}
  return s.k==='cable'?`кабель линии «${BD_GROUPS.find(g=>g.id===s.id).name}»`:BF_LOAD[s.id];
}
function bfHint(){if(bf.c&&bf.hint<bf.c.hints.length){bf.hint++;bdRender();}}
function bfStars(){return bf.bad||bf.danger?(bf.bad>1?1:2):(bf.hint?2:(bf.n>bf.c.par+4?2:3));}
function bfVerdict(){
  const s=bf.sus,c=bf.c;if(!s||!c||bf.solved)return;
  if(s.k!==c.sus.k||s.id!==c.sus.id){
    bf.bad++;
    bf.said={dev:'Этот аппарат исправен. Виноват тот, у которого на входе 230 В, а на выходе при включённом рычаге 0.',wire:'Этот провод цел. У неисправного провода напряжение на концах разное, а без напряжения между ними нет цепи.',cable:'Кабель этой линии цел. Он виноват, когда защита отключается и без прибора.',load:'Здесь всё исправно. Прибор виноват, когда с ним защита отключается, а без него держится.'}[s.k];
    bdRender();return;
  }
  const st=bfStars();bf.solved=true;bf.said=null;bf.f=null;bf.stars=st;
  if(!(bfDone[c.id]>=st)){bfDone[c.id]=st;try{localStorage.setItem('el_board_faults',JSON.stringify(bfDone));}catch(e){}}
  if(Object.keys(bfDone).length>=3&&!labDone.boardfault){labDone.boardfault=true;try{setCookie('energolab_labs',JSON.stringify(labDone));}catch(e){}}
  bd.wires.forEach(w=>{delete w.off;});for(const k in bf.plug)bf.plug[k]=true;bd.devices.forEach(d=>{d.tripped=false;d.on=true;});
  bd.powered=true;bd.log=[];bf.sus=null;bdSel=null;bdSelWire=null;bdFocus=null;bdApplyWireMats();bfCompute();bdUpdateMarks();bdRender();
  const el=$('bdSide');if(el)el.scrollTop=0;toast('🎯 Верно! Неисправность найдена');
}
/* ---------- pointer ---------- */
function bfMove(e){
  const cv=bdRen.domElement;if(e.buttons){bdTipHide();return;}
  const tid=bdTermAt(e,bdSnapPx(e));let o=null,w=null;if(!tid){o=bdRayHit(e);if(o&&o.userData.bdWire)w=bdWKey(o.userData.bdWire);}
  if(tid!==bdHoverT){bdHoverT=tid;bdRefreshTerms();}
  if(w!==bdHoverW){bdHoverW=w;bdApplyWireMats();}
  if(tid){bdTipShow(e,`<b>${bfT(tid)}</b><span>клик — поставить ${bf.act==='A'?'красный':'чёрный'} щуп</span>`);cv.style.cursor='crosshair';return;}
  if(w){const W=o.userData.bdWire;bdTipShow(e,`<b>${o.userData.part}</b><span>${bfT(W.a)} — ${bfT(W.b)}</span><span>${W.off?'отсоединён · ':''}клик — выбрать</span>`);cv.style.cursor='pointer';return;}
  if(o&&o.userData.bdDev){const d=bd.devices.find(x=>x.id===o.userData.bdDev),lever=o.userData.action==='toggle';bdTipShow(e,`<b>${d?bfCap(bfDev(d)):''}</b><span>${lever?'клик — включить / отключить':'клик — выбрать'}</span>`);cv.style.cursor='pointer';return;}
  bdTipHide();cv.style.cursor='';
}
const bfPxPerUnit=()=>bdRen.domElement.clientHeight/(2*Math.tan(THREE.MathUtils.degToRad(bdCam.fov)/2)*bdCam.position.distanceTo(bdCtl?bdCtl.target:V3(0,0,0)));
/* on a phone the first tap brings the place closer, so the next one hits the right terminal */
function bfZoom(e){
  const n=bdNDC(e);bdPtr.set(n.x,n.y);bdRay.setFromCamera(bdPtr,bdCam);const p=new THREE.Vector3();
  if(!bdRay.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,0,1),0),p))return;
  const d=n.h/(2*Math.tan(THREE.MathUtils.degToRad(bdCam.fov)/2)*30);
  p.x=Math.max(-bdHalf(),Math.min(bdHalf(),p.x));p.y=Math.max(-9,Math.min(9,p.y));
  bdCam.position.set(p.x,p.y,d);if(bdCtl){bdCtl.target.set(p.x,p.y,0);bdCtl.update();}else bdCam.lookAt(p);
}
function bfClick(e){
  bdTipHide();
  if(e.pointerType==='touch'&&bfPxPerUnit()<20){bfZoom(e);return;}
  const tid=bdTermAt(e,bdSnapPx(e));if(tid){bfProbe(tid);return;}
  const o=bdRayHit(e);
  if(o&&o.userData.bdWire){bfSuspect('wire',bdWKey(o.userData.bdWire));return;}
  if(o&&o.userData.bdDev){if(o.userData.action==='toggle')bfToggle(o.userData.bdDev);else bfSuspect('dev',o.userData.bdDev);return;}
  if(bf.sus)bfSuspect(bf.sus.k,bf.sus.id);
}
function bfKey(e){if(e.key!=='Escape')return;if(bf.sus)bfSuspect(bf.sus.k,bf.sus.id);else if(bf.A||bf.B)bfLift();}
/* ---------- panels ---------- */
function bfMeterHtml(){
  const r=bf.r,slot=(p,n)=>`<button class="bf-pr ${p==='A'?'red':'blk'} ${bf.act===p?'act':''}" onclick="bfAct('${p}')" title="Следующий клик по клемме переставит этот щуп"><i></i><span>${bf[p]?bfT(bf[p]):n}</span></button>`;
  return `<div class="bf-lcd ${r&&r.bad?'bad':''}"><b>${r?r.t:'— — —'}</b><span>${r?r.u:(bf.mode==='V'?'В':'Ом')}</span><small>${r?r.s:'поставь оба щупа на клеммы'}</small></div>
  <div class="bf-rng"><button class="${bf.mode==='V'?'on':''}" onclick="bfRange('V')">V~ вольты</button><button class="${bf.mode==='R'?'on':''}" onclick="bfRange('R')">Ω прозвонка</button><button onclick="bfLift()" title="Снять оба щупа" aria-label="Снять оба щупа">✕</button></div>
  ${slot('A','красный щуп')}${slot('B','чёрный щуп')}`;
}
function bfRender(){
  const el=$('bdSide'),c=bf.c,mm=$('bdMM');if(mm)mm.innerHTML=bfMeterHtml();
  const star=n=>'★'.repeat(n)+'☆'.repeat(3-n),lv=['','Простая','Средняя','Сложная'],num=x=>BF_CASES.indexOf(x)+1;
  const log=bd.log.length?`<div class="bd-log">${bd.log.slice(0,4).map(m=>`<div class="msg ${m.type}">${m.text}</div>`).join('')}</div>`:'';
  const notes=bf.notes.length?`<div class="an-pr-sec"><div class="an-pr-sec-t">Записи замеров <small>${c?bf.n+' шт.':''}</small></div><ul class="bf-notes">${bf.notes.map(n=>`<li>${n}</li>`).join('')}</ul></div>`:'';
  let h='';
  if(!c){
    const k=Object.keys(bfDone).length;
    h=`<div class="an-pr-sec"><div class="an-pr-sec-t">Выбери заявку <small>решено ${k} из ${BF_CASES.length}</small></div>
      <p class="bd-note">В щитке спрятана одна неисправность. Прочитай жалобу, найди причину мультиметром и укажи виновника. Сейчас щиток исправен: можно потренироваться измерять.</p>
      <div class="bd-row"><button class="an-pr-act green" onclick="bfRandom()">🎲 Случайная заявка</button></div>
      <div class="bf-list">${BF_CASES.map(x=>`<button class="bf-case ${bfDone[x.id]?'done':''}" onclick="bfStart('${x.id}')"><b>№ ${num(x)} · ${lv[x.lv]}${bfDone[x.id]?`<em>${star(bfDone[x.id])}</em>`:''}</b><span>${x.say}</span></button>`).join('')}</div></div>${notes}`;
  }else if(bf.solved){
    h=`<div class="an-pr-sec bf-ok"><div class="an-pr-sec-t">Заявка № ${num(c)} закрыта <small>${star(bf.stars)}</small></div>
      <p class="bf-say">Виновник: <b>${bfSusName(c.sus)}</b></p><p class="bd-note">${c.why}</p>
      <div class="bf-stat"><span>Замеров <b>${bf.n}</b></span><span>Неверных ответов <b>${bf.bad}</b></span><span>Подсказок <b>${bf.hint}</b></span>${bf.danger?`<span>Омметр под напряжением <b>${bf.danger}</b></span>`:''}</div></div>
      <div class="an-pr-sec"><div class="an-pr-sec-t">Короткий путь</div><ol class="bf-path">${c.path.map(p=>`<li>${p}</li>`).join('')}</ol><p class="bd-note">Щиток починен и под напряжением. Можно повторить замеры и сравнить.</p></div>${notes}`;
  }else{
    const s=bf.sus,w=s&&s.k==='wire'?bd.wires.find(x=>bdWKey(x)===s.id):null,d=s&&s.k==='dev'?bd.devices.find(x=>x.id===s.id):null;
    let sel='<p class="bd-note">Выбери на щитке аппарат или провод, а кабель или прибор — в списке линий выше. Потом нажми «Это виновник» внизу.</p>';
    if(s){
      sel=`<div class="bd-sel"><div class="bd-sel-h"><b>${bfCap(bfSusName(s))}</b></div>`;
      if(d&&!['meter','spd'].includes(BD_DEV[d.type].kind))sel+=`<div class="bd-row"><button class="an-pr-act" onclick="bfToggle('${d.id}')">${d.tripped?'Взвести':(d.on!==false?'Отключить':'Включить')}</button></div>`;
      if(w)sel+=`<div class="bd-row"><button class="an-pr-act" onclick="bfDetach('${s.id}')">${w.off?'Подключить обратно':'Отсоединить провод'}</button></div>`;
      sel+='</div>';
    }
    // wires at the probes: an easy way to pick a thin wire
    const at=[...new Set([bf.A,bf.B].filter(Boolean))],W=bd.wires.filter(x=>at.some(t=>{const bus=t.split(':')[0];return /bus$/.test(bus)?false:(x.a===t||x.b===t);}));
    const off=bd.wires.filter(x=>x.off);
    const chips=(L,t)=>L.length?`<div class="bd-sub bf-sub">${t}</div><div class="bd-chips">${L.map(x=>`<button class="bd-chip bf-w ${s&&s.id===bdWKey(x)?'used':''}" onclick="bfSuspect('wire','${bdWKey(x)}')">${bfT(x.a)} — ${bfT(x.b)}</button>`).join('')}</div>`:'';
    const trips=bd.devices.filter(x=>x.tripped||x.on===false);
    h=`<div class="an-pr-sec"><div class="an-pr-sec-t">Заявка № ${num(c)} <small>${lv[c.lv].toLowerCase()}</small><button class="an-pr-reset" onclick="bfList()">К списку</button></div>
      <p class="bf-say">«${c.say}»</p>${log}
      ${trips.length?`<div class="bd-sub bf-sub">Отключены</div><div class="bd-chips">${trips.map(x=>`<button class="bd-chip" onclick="bfToggle('${x.id}')">${bfCap(bfDev(x))}: включить</button>`).join('')}</div>`:''}</div>
    <div class="an-pr-sec"><div class="an-pr-sec-t">Линии и приборы</div>
      <div class="bf-lines">${BD_GROUPS.map(g=>`<div><b>${g.name}</b><button class="bf-sw ${bf.plug[g.id]?'on':''}" role="switch" aria-checked="${bf.plug[g.id]}" onclick="bfPlug('${g.id}')" title="Отключить или подключить прибор">${bfCap(BF_LOAD[g.id])}: ${bf.plug[g.id]?'вкл':'выкл'}</button><span><button class="bd-chip ${s&&s.k==='load'&&s.id===g.id?'used':''}" onclick="bfSuspect('load','${g.id}')">прибор?</button><button class="bd-chip ${s&&s.k==='cable'&&s.id===g.id?'used':''}" onclick="bfSuspect('cable','${g.id}')">кабель?</button></span></div>`).join('')}</div></div>
    <div class="an-pr-sec"><div class="an-pr-sec-t">Кто виноват?</div>${bf.said?`<div class="msg error bf-no">❌ ${bf.said}</div>`:''}${sel}${chips(W,'Провода у щупов')}${chips(off,'Отсоединены')}</div>
    <div class="an-pr-sec"><div class="an-pr-sec-t">Подсказки <small>${bf.hint} из ${c.hints.length}</small></div>${c.hints.slice(0,bf.hint).map(t=>`<p class="bd-note">💡 ${t}</p>`).join('')}${bf.hint<c.hints.length?'<div class="bd-row"><button class="bd-ghost" onclick="bfHint()">Показать подсказку</button></div>':''}</div>${notes}`;
  }
  el.innerHTML=h;
  const dk=$('bdDock'),pw=`<button class="an-pr-act ${bd.powered?'on':''}" onclick="bfPower()">${bd.powered?'⏹ Снять напряжение':'⚡ Подать напряжение'}</button>`;
  if(dk)dk.innerHTML=pw+(!c?'':(bf.solved?'<button class="an-pr-act green" onclick="bfRandom()">Следующая заявка</button><button class="bd-ghost" onclick="bfList()">К списку</button>':`<button class="an-pr-act green" onclick="bfVerdict()" ${bf.sus?'':'disabled'}>🎯 Это виновник</button>`));
  bfHintLine();
}
function bfHintLine(){
  const h=$('bdHint');if(!h)return;h.classList.remove('act');
  const touch=window.matchMedia&&matchMedia('(pointer:coarse)').matches;
  h.innerHTML=touch?(bfPxPerUnit()<20?'Коснись нужного места — оно приблизится. <b>⌂ Вид</b> вернёт весь щиток':`Коснись клеммы — встанет ${bf.act==='A'?'красный':'чёрный'} щуп`)
    :`Клик по клемме — ${bf.act==='A'?'красный':'чёрный'} щуп · клик по рычагу — вкл/откл · клик по проводу или аппарату — выбрать`;
}
BD_MODES.fault=Object.assign({},BD_MODES.modern,{store:null,fault:true,viewY:-0.7,pad:1.9,title:'Найди неисправность',side:'🔎 Вызов электрика',lab:null,
  task:'Прочитай жалобу → измерь напряжение и сопротивление → отключай линии и приборы → укажи виновника',
  enter(){bf=bfFresh();bfBoard();},after(){bfProbes();bfCompute();},compute:bfCompute,render:bfRender,hint:bfHintLine,
  volts:d=>bf.V?Math.abs(bf.V.v(d.id+':Lin')-bf.V.v(d.id+':Nin')):0
});
/* the version opened last time; the modern one on the first visit */
{let m=null;try{m=localStorage.getItem('el_board_mode');}catch(e){}bdUseMode(BD_MODES[m]?m:'modern');}

/* ---------- task and quiz ---------- */
LABS.push({id:'boardfault',icon:'🔎',t:'Задание 25. Найди неисправность в щитке',d:'Во вкладке «Щиток», режим «Неисправности»: закрой три заявки. Читай жалобу, измеряй мультиметром, отключай приборы и указывай виновника.',open:'board',mode:'fault',
 check:()=>!!labDone.boardfault});
QB.push(
{t:'meas',q:'Розетка не работает, а между её N и PE прибор показывает 230 В. Что случилось?',a:['Оборван ноль линии','Оборвана фаза','Оборван PE','Сработал автомат линии'],c:0,e:'Фаза приходит на нулевой контакт через включённый прибор, а уйти по оборванному нулю не может.'},
{t:'meas',q:'Почему сопротивление нельзя измерять под напряжением?',a:['Сгорит предохранитель или сам прибор, а показание будет неверным','Прибор покажет вдвое больше','Разрядится батарейка щитка','Можно, если щупы изолированы'],c:0,e:'Омметр подаёт на цепь свой слабый ток. Напряжение сети пробьёт его вход, поэтому линию сначала обесточивают.'},
{t:'prot',q:'Автомат розеток отключён, а УЗО всё равно отключается при включении света. Где искать?',a:['Ноль розеток касается PE','Перегрузка розеток','Перегорела лампа','Обрыв фазы розеток'],c:0,e:'Автомат 1P не разрывает ноль. Часть тока света уходит через замкнутый ноль розеток в PE мимо УЗО.'}
);
"""
