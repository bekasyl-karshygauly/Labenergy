# -*- coding: utf-8 -*-
"""
«Щиток», three-phase version for a house: 400/230 V supply, 4P breaker, three-phase meter,
voltage relay and RCD, 3P breakers for the stove and the machine, single-phase lines spread
over the phases. Own rules, power calculation and tests (lost phase, lost neutral, swapped phases).
Plugs into the basic board (parts_board.py) as BD_MODES.three.
"""

BOARD4_JS = r"""
/* ================= THREE-PHASE HOUSE BOARD ================= */
const B3P=['L1','L2','L3'],B3K=['L1','L2','L3','N'];
let bd3Use={},bd3Cable=false;                     // which appliances work now; «connect all cores at once»
const bd3Num=x=>String(+x.toFixed(1)).replace('.',',');
const bd3Uses=id=>bd3Use[id]!==false;
/* ---------- 3D models ---------- */
function bd3Terms(n){const t={},K=n===4?B3K:B3P;K.forEach((k,i)=>{const x=(i-(K.length-1)/2)*BD_SLOT,r=n===4?k:'L';t[k+'in']=[x,'top',r];t[k+'out']=[x,'bottom',r];});return t;}
const bd3Pairs=n=>(n===4?B3K:B3P).map(k=>[k+'in',k+'out']);
function bd3Case(g,part){
  const M=ensureM3D();
  g.add(tag(at(mRBox(7.1,5.4,2.7,0.16,M.plastics.whiteDIN),0,0,-0.75),part));
  g.add(tag(at(mRBox(7.1,2.6,1.5,0.16,M.plastics.whiteDIN),0,0,1.35),part));
  B3K.forEach((k,i)=>[2.15,-2.15].forEach(y=>{
    const x=(i-1.5)*BD_SLOT;
    g.add(at(mBox(0.85,0.55,0.9,M.metals.brass),x,y,-0.1));g.add(at(mScrew(0.27,M.metals.nickel,'cross'),x,y,0.63,Math.PI/2));
    g.add(at(mLabel(k,0.5,0.36,{fg:{L1:'#92400e',L2:'#0f172a',L3:'#64748b',N:'#1d4ed8'}[k]}),x+0.62,y*0.79,0.615));
  }));
}
function createMeter3Model(){
  const M=ensureM3D(),g=mkModel('meter3');bd3Case(g,'Счётчик трёхфазный (4 модуля)');
  const lcd=canvasTex(384,112,()=>{});g.add(tag(at(new THREE.Mesh(new THREE.PlaneGeometry(4.6,1.34),new THREE.MeshBasicMaterial({map:lcd})),-0.8,0.35,2.11),'Показания и мощность по трём фазам'));
  const led=new THREE.MeshBasicMaterial({color:0x330000});g.add(at(mCyl(0.13,0.13,0.05,led,14),2.5,0.35,2.12,Math.PI/2));
  g.add(at(mLabel('3×230/400 В  5(60) А',4.2,0.4,{fg:'#334155',weight:600}),0,-0.8,2.112));
  let kwh=4321.5,blink=0,last='';
  g.userData.anims.push((dt,t,st)=>{
    const P=st.power||0;kwh+=P*dt/3600/1000*60;blink+=dt*P*1600/3600/1000*4;led.color.setHex(P>0&&(blink%1)<0.25?0xff2222:0x330000);
    const s=kwh.toFixed(1)+'|'+bd3Num(P/1000);
    if(s!==last){last=s;const x=lcd.userData.ctx,[a,b]=s.split('|');x.fillStyle='#b9c7a6';x.fillRect(0,0,384,112);x.fillStyle='#1f2a16';x.textAlign='right';x.textBaseline='middle';x.font='bold 50px "Courier New",monospace';x.fillText(a.padStart(7,'0'),300,36);x.font='bold 24px Arial';x.fillText('kWh',370,42);x.fillText('P = '+b+' kW',370,88);lcd.needsUpdate=true;}
  });
  return g;
}
function createVoltRelay3Model(){
  const M=ensureM3D(),g=mkModel('uzm3');bd3Case(g,'Реле напряжения трёхфазное');
  g.add(at(mBox(6.4,1.3,0.04,M.plastics.carbonBlack),0,0.42,2.11));
  const lcd=canvasTex(640,120,()=>{});g.add(tag(at(new THREE.Mesh(new THREE.PlaneGeometry(6.1,1.14),new THREE.MeshBasicMaterial({map:lcd})),0,0.42,2.14),'Напряжение каждой фазы'));
  const led=new THREE.MeshBasicMaterial({color:0x14532d});g.add(at(mCyl(0.1,0.1,0.05,led,14),-3.1,-0.55,2.12,Math.PI/2));
  g.add(at(mLabel('РЕЛЕ НАПРЯЖЕНИЯ 3Ф  63 A',4.6,0.38,{fg:'#0f172a'}),0.1,-0.85,2.112));
  let last='';
  g.userData.anims.push((dt,t,st)=>{
    const U=st.U3||[0,0,0],off=!!st.tripped||st.on===false,bad=v=>v>265||v<170,show=U.some(Boolean),bl=Math.sin(t*8)>0.75;
    led.color.setHex(!show?0x14532d:(off?0xef4444:0x22c55e));
    const s=U.map(v=>show?(bad(v)&&bl?' ':Math.round(v)):' ').join('|')+show;
    if(s!==last){last=s;const x=lcd.userData.ctx;x.fillStyle='#140606';x.fillRect(0,0,640,120);x.textBaseline='middle';x.textAlign='center';
      U.forEach((v,i)=>{const cx=107+i*213;x.font='bold 26px Arial';x.fillStyle='#fca58f';x.fillText('L'+(i+1),cx-82,30);x.font='bold 84px "Courier New",monospace';x.fillStyle='#3b0d0d';x.fillText('888',cx+16,66);if(show&&!(bad(v)&&bl)){x.fillStyle=bad(v)?'#ff2d2d':'#ff7a5c';x.fillText(String(Math.round(v)),cx+16,66);}});lcd.needsUpdate=true;}
  });
  return g;
}
function createRCD4Model(mA){
  const M=ensureM3D(),g=mkModel('rcd4');bd3Case(g,'УЗО 4P');
  g.add(at(mLabel(`УЗО 40 A\nIΔn ${mA} mA`,2.2,0.95,{fg:'#0f172a',bg:mA>30?'#fecaca':'#eef1f4'}),-2.1,-0.55,2.112));
  g.add(at(mLabel('тип A  400/230 В',2.3,0.34,{fg:'#475569',bg:'#eef1f4',weight:600}),1.9,-0.9,2.112));
  g.add(tag(at(mCyl(0.24,0.24,0.3,M.plastics.greyPlastic,20),2.5,0.3,2.15,Math.PI/2),'Кнопка «Т» — тест УЗО'));g.add(at(mLabel('T',0.32,0.32,{fg:'#fff'}),2.5,0.3,2.31));
  const lv=new THREE.Group();lv.position.set(0.1,0.25,1.75);g.add(lv);
  const h=tag(at(mRBox(2.2,0.42,1.25,0.12,M.plastics.blueTerminal),0,0,0.62),'Рычаг взвода УЗО');h.userData.action='toggle';lv.add(h);
  let a=-0.45;g.userData.anims.push((dt,t,st)=>{const to=st.on===false||st.tripped?0.45:-0.45;a+=(to-a)*Math.min(1,dt*12);lv.rotation.x=a;});
  return g;
}
/* one pole of a 3P / 4P breaker; the parts inside the closed case are not drawn */
function bd3Pole(add,x){const m=add(createBreakerModel()),L=m.userData.layers;['arc_chute','bimetal','solenoid'].forEach(k=>{if(L[k])L[k].visible=false;});m.position.x=x;}
/* ---------- devices ---------- */
[25,40].forEach(I=>{BD_DEV['qf4_'+I]={name:`Вводной автомат 4P C${I}`,short:'Вводной 4P',chip:`Вводной 4P C${I}`,kind:'qf4',slots:4,In:I,terms:bd3Terms(4),pairs:bd3Pairs(4),
  make:(g,add)=>{[0,1,2,3].forEach(i=>{bd3Pole(add,(i-1.5)*BD_SLOT);bdLabelOn(g,['C'+I,'4P','400 В','N'][i],(i-1.5)*BD_SLOT);});g.add(at(mBox(5.0,0.18,0.25,ensureM3D().plastics.carbonBlack),0,0.15,2.75));}};});
BD_DEV.meter3={name:'Счётчик трёхфазный 5(60) А',short:'Счётчик 3Ф',chip:'Счётчик 3×5(60) А',kind:'meter',slots:4,terms:bd3Terms(4),pairs:bd3Pairs(4),make:(g,add)=>{add(createMeter3Model());}};
BD_DEV.uzm3={name:'Реле напряжения трёхфазное 63 А',short:'Реле напряжения 3Ф',chip:'Реле U 3Ф 63 А',kind:'uzm',slots:4,In:63,terms:bd3Terms(4),pairs:bd3Pairs(4),make:(g,add)=>{add(createVoltRelay3Model());}};
[30,300].forEach(mA=>{BD_DEV['rcd4_'+mA]={name:`УЗО 4P 40 А ${mA} мА`,short:'УЗО 4P',chip:`40 А · ${mA} мА`,kind:'rcd',slots:4,In:40,mA,terms:bd3Terms(4),pairs:bd3Pairs(4),make:(g,add)=>{add(createRCD4Model(mA));}};});
[10,16,25].forEach(I=>{BD_DEV['qf3_'+I]={name:'Автомат 3P C'+I,short:'3P C'+I,chip:'C'+I,kind:'qf3',slots:3,In:I,terms:bd3Terms(3),pairs:bd3Pairs(3),
  make:(g,add)=>{[0,1,2].forEach(i=>{bd3Pole(add,(i-1)*BD_SLOT);bdLabelOn(g,['C'+I,'3P','400 В'][i],(i-1)*BD_SLOT);});g.add(at(mBox(3.2,0.18,0.25,ensureM3D().plastics.carbonBlack),0,0.15,2.75));}};});
B3K.forEach(k=>{BD_TERM_NAMES[k+'in']=BD_TERM_NAMES[k+'in']||k+' вход (сверху)';BD_TERM_NAMES[k+'out']=BD_TERM_NAMES[k+'out']||k+' выход (снизу)';});

/* ---------- connectivity ---------- */
const bd3Fed=(uf,t)=>[0,1,2].filter(i=>uf.same('in:'+B3P[i],t));
const bd3Ls=g=>g.ph3?B3P.map(k=>`g:${g.id}:${k}`):[`g:${g.id}:L`];
/* the breaker poles a line hangs on: looked up with all line breakers open */
function bd3Poles(g){
  const D=bdKind('qf1').concat(bdKind('qf3')),op=bdUF(new Set(D.map(d=>d.id)));
  return bd3Ls(g).map(t=>{for(const d of D)for(const [i,o] of BD_DEV[d.type].pairs)if(op.same(d.id+':'+o,t)||op.same(d.id+':'+i,t))return{d,i,o};return null;});
}
const bd3Dir=p=>new Set(p).size<3?0:((p[1]-p[0]+3)%3===1?1:-1);
/* the phase of a wire decides its colour: everything is taken as switched on */
let bd3Map=null;
function bd3Role(w){
  const r=bdTerms[w.a].role,q=bdTerms[w.b].role;
  if(!bd3Map){const s=bd.devices.map(d=>[d.on,d.tripped]);bd.devices.forEach(d=>{d.on=true;d.tripped=false;});bd3Map=bdUF();bd.devices.forEach((d,i)=>{d.on=s[i][0];d.tripped=s[i][1];});}
  const f=bd3Fed(bd3Map,w.a);if(f.length)return B3P[f[0]];
  return B3P.includes(r)?r:(B3P.includes(q)?q:'L1');
}
/* power of the lines on each phase; run: only what works now, otherwise everything that is wired */
function bd3Loads(run){
  const kw=[0,0,0],none=[],uf=run?null:bd3Map||(bd.wires.length?(bd3Role(bd.wires[0]),bd3Map):bdUF());
  BD_GROUPS.forEach(g=>{
    if(run&&!bd.run[g.id])return;
    const p=run?bd.conn[g.id].ph:bd3Ls(g).map(t=>bd3Fed(uf,t)[0]),ok=p.filter(i=>i!==undefined&&!(run&&bd.cut===i));
    if(!ok.length){none.push(g.name);return;}ok.forEach(i=>kw[i]+=g.P/1000/p.length);
  });
  return{kw,none};
}
/* ---------- power calculation ---------- */
function bd3Volt(conn){
  if(bd.cut!=='N')return[0,1,2].map(i=>bd.cut===i?0:230);
  // the neutral is lost: phase voltages float around the point set by the loads
  const E=[0,1,2].map(i=>[230*Math.cos(-i*2*Math.PI/3),230*Math.sin(-i*2*Math.PI/3)]),Y=[0,0,0];
  BD_GROUPS.forEach(g=>{const c=conn[g.id];if(g.noN||!c.n||!bd3Uses(g.id))return;c.ph.forEach(i=>{if(i!==undefined)Y[i]+=g.P/c.ph.length;});});
  const S=Y[0]+Y[1]+Y[2];if(!S)return[230,230,230];
  const n=[0,1].map(k=>E.reduce((s,e,i)=>s+e[k]*Y[i],0)/S);
  return E.map(e=>Math.hypot(e[0]-n[0],e[1]-n[1]));
}
function bd3Conn(){const uf=bdUF(),c={};BD_GROUPS.forEach(g=>{c[g.id]={ph:bd3Ls(g).map(t=>bd3Fed(uf,t)[0]),n:!!g.noN||uf.same('in:N',`g:${g.id}:N`)};});return c;}
function bd3Compute(){
  bd.energized={};bd.run={};bd.dir=0;bd.hum=false;bd.U3=[0,0,0];bd.conn={};
  if(!bd.powered){bdApplyStates();return;}
  let all=bdUF();
  const qf=bdKind('qf4')[0],rcd=bdKind('rcd')[0],uzm=bdKind('uzm')[0];
  const ph=[0,1,2].some(i=>all.same('in:'+B3P[i],'in:'+B3P[(i+1)%3])),kz=ph||B3P.some(k=>all.same('in:'+k,'in:N')||all.same('in:'+k,'in:PE'));
  if(kz){
    const cut=qf&&bdUF(new Set([qf.id])),still=!qf||[0,1,2].some(i=>cut.same('in:'+B3P[i],'in:'+B3P[(i+1)%3])||cut.same('in:'+B3P[i],'in:N')||cut.same('in:'+B3P[i],'in:PE'));
    const what=ph?'Две фазы соединены между собой, это КЗ на 400 В':'Фаза замкнута на ноль или PE';
    if(qf){qf.tripped=true;bdSpark(qf);}
    bdMsg('error',still?`🔥 ${what}. Вводной автомат ${qf?'в эту цепь не входит':'не стоит'}: провода ввода раскалились, пожар!`:`⚡ ${what}: вводной автомат мгновенно отключил дом.`);
    if(still){bdApplyStates();return;}
    all=bdUF();
  }
  if(rcd&&rcd.on!==false&&!rcd.tripped){
    const o=bdUF(new Set([rcd.id])),nPe=all.same('in:N','in:PE')||(all.same('nbus:0','pebus:0')&&all.same('nbus:0','in:N'));
    const bad=BD_GROUPS.find(g=>{
      if(!bd3Uses(g.id))return false;
      const L=bd3Ls(g).filter(t=>bd3Fed(all,t).length),via=L.some(t=>!bd3Fed(o,t).length),by=L.some(t=>bd3Fed(o,t).length);
      if(!L.length)return false;if(via&&by)return true;if(g.noN)return false;
      const N=`g:${g.id}:N`;return (via&&o.same('in:N',N))||(by&&all.same('in:N',N)&&!o.same('in:N',N));
    });
    const used=BD_GROUPS.some(g=>bd3Ls(g).some(t=>bd3Fed(all,t).length&&!bd3Fed(o,t).length));
    if(used&&(bad||nPe)){rcd.tripped=true;bdSpark(rcd);bdMsg('error',`🛡 УЗО отключилось сразу: ${nPe?'N и PE соединены в щитке, часть рабочего тока уходит в PE':`часть тока линии «${bad.name}» идёт мимо УЗО`}. Сумма токов трёх фаз и нуля через кольцо УЗО должна быть нулевой.`);}
  }
  let c=bd3Conn(),U=bd3Volt(c);
  if(uzm&&uzm.on!==false){
    const u=bdUF(new Set([uzm.id]));
    if(uzm.tripped&&uzm.uTrip&&bd.trip3)U=bd.trip3;
    else if(!uzm.tripped&&B3P.some(k=>u.same('in:'+k,uzm.id+':'+k+'in'))&&U.some(v=>v>265||v<170)){uzm.tripped=uzm.uTrip=true;bd.trip3=U;}
  }
  c=bd3Conn();bd.conn=c;bd.U3=U;
  BD_GROUPS.forEach(g=>{
    const k=c[g.id],p=k.ph.filter(i=>i!==undefined&&U[i]>40),n=new Set(p).size;
    bd.energized[g.id]=k.n&&(g.id==='motor'?n===3:n>0);
    if(g.id==='motor'&&n===2&&bd3Uses('motor'))bd.hum=true;
    bd.run[g.id]=bd.energized[g.id]&&bd3Uses(g.id);
  });
  if(bd.run.motor)bd.dir=bd3Dir(c.motor.ph)*(bd.swap?-1:1);
  bdApplyStates();
}
/* ---------- rules ---------- */
function bd3Check(add,all,T){
  const qf=bdKind('qf4')[0],mt=bdKind('meter')[0],uz=bdKind('uzm')[0],rcd=bdKind('rcd')[0],q3=bdKind('qf3'),q1=bdKind('qf1');
  const miss=[!qf&&'вводной автомат 4P',!mt&&'трёхфазный счётчик',!uz&&'реле напряжения',!rcd&&'УЗО 4P',q3.length<2&&`автоматы 3P (нужно 2, стоит ${q3.length})`,q1.length<4&&`автоматы 1P (нужно 4, стоит ${q1.length})`].filter(Boolean);
  add(!miss.length,'Все аппараты на рейке',miss.length?'Не хватает: '+miss.join(', ')+'.':'');
  const I=B3P.map(k=>'in:'+k),ins=[...I,'in:N'];
  add(![0,1,2].some(i=>all.same(I[i],I[(i+1)%3])),'Фазы не соединены между собой','Две фазы соединены в одной точке. Между ними 400 В, при включении будет короткое замыкание.',I);
  add(!I.some(t=>all.same(t,'in:N')||all.same(t,'in:PE')),'Фазы не касаются N и PE','Фаза соединена напрямую с N или PE. При подаче напряжения будет короткое замыкание.',[...I,'in:N','in:PE']);
  add(all.same('in:PE','pebus:0'),'PE ввода — на шине PE','Жёлто-зелёный провод ввода подключают к шине PE.',['in:PE','pebus:0']);
  add(!all.same('nbus:0','pebus:0')&&!all.same('in:N','in:PE'),'Шины N и PE разделены','N и PE соединены в щитке. После разделения на вводе объединять их снова нельзя: УЗО будет отключаться, а при обрыве нуля на корпусах появится фаза.',['nbus:0','pebus:0']);
  const K=(d,s)=>B3K.map(k=>T(d,k+s)).filter(Boolean);
  const link=(a,b,t,why)=>{if(a&&b){const bad=B3K.filter(k=>!all.same(T(a,k+'out'),T(b,k+'in')));add(!bad.length,t,`${why} Проверь ${bad.join(', ')}.`,bad.flatMap(k=>[T(a,k+'out'),T(b,k+'in')]));}};
  const past=(d,t,why)=>{if(!d)return;const o=bdUF(new Set([d.id])),by=BD_GROUPS.filter(g=>bd3Ls(g).some(x=>bd3Fed(o,x).length));add(!by.length,t,`Мимо идут: ${by.map(g=>g.name).join(', ')}. ${why}`,[d.id,...by.flatMap(bd3Ls)]);};
  if(qf){
    const bad=B3K.filter(k=>!all.same('in:'+k,T(qf,k+'in')));
    add(!bad.length,'Ввод → вводной автомат: L1, L2, L3, N по местам',`Жилы ввода приходят на верхние клеммы, каждая на свою. Одинаковый порядок фаз держат во всём щитке. Проверь ${bad.join(', ')}.`,bad.flatMap(k=>['in:'+k,T(qf,k+'in')]));
    add(BD_DEV[qf.type].In===25,'Номинал ввода подходит к выделенным 15 кВт','15 кВт на три фазы — это около 22 А в каждой. Ставят C25. С C40 дом сможет взять больше, чем разрешила сеть.',[qf.id]);
    if(mt){const o=bdUF(new Set([qf.id]));add(!K(mt,'in').some(t=>bd3Fed(o,t).length),'Вводной автомат стоит до счётчика','Счётчик подключён мимо вводного автомата.',[qf.id,mt.id]);}
  }
  link(qf,mt,'Вводной автомат → счётчик (4 провода)','Выходы вводного автомата идут на входы счётчика: L1 → L1, L2 → L2, L3 → L3, N → N.');
  past(mt,'Счётчик не обойдён','Это безучётное подключение, за него штрафуют.');
  link(mt,uz,'Счётчик → реле напряжения (4 провода)','Реле смотрит за каждой фазой относительно нуля, поэтому ему нужны все четыре провода.');
  past(uz,'Реле напряжения отключает все линии','При обрыве нуля напряжение на них вырастет, а реле их не отключит.');
  link(uz,rcd,'Реле напряжения → УЗО (4 провода)','Три фазы и ноль проходят через одно кольцо УЗО.');
  past(rcd,'Все линии под УЗО','При касании фазы на этих линиях человека никто не защитит.');
  if(rcd){
    add(BD_DEV[rcd.type].mA===30,'УЗО на 30 мА','УЗО на 300 мА защищает от пожара, а не человека: смертельный ток 100 мА оно не заметит.',[rcd.id]);
    const o=bdUF(new Set([rcd.id]));
    add(all.same(T(rcd,'Nout'),'nbus:0'),'Ноль после УЗО — на шину N','Шина N питается с нижней клеммы N УЗО.',[T(rcd,'Nout'),'nbus:0']);
    add(!o.same('in:N','nbus:0'),'Ноль не обходит УЗО','Шина N соединена с нулём мимо УЗО: токи через кольцо не сойдутся, и оно будет отключаться.',[T(rcd,'Nin'),T(rcd,'Nout'),'nbus:0']);
    if(!all.same('nbus:0','pebus:0'))add(!K(rcd,'in').concat(K(rcd,'out')).some(t=>all.same(t,'pebus:0')),'PE не идёт через УЗО','Защитный проводник через УЗО не пропускают.',[rcd.id,'pebus:0']);
  }
  const op=bdUF(new Set(q1.concat(q3).map(d=>d.id)));
  BD_GROUPS.forEach(g=>{
    const n=`«${g.name}»: `,L=bd3Ls(g),P=bd3Poles(g),N=`g:${g.id}:N`,PE=`g:${g.id}:PE`,by=L.some(t=>bd3Fed(op,t).length);
    const one=P.every(p=>p&&p.d===P[0].d)&&new Set(P.map(p=>p&&p.o)).size===P.length&&BD_DEV[P[0].d.type].kind===(g.ph3?'qf3':'qf1');
    if(by||!one)add(false,n+(g.ph3?'свой автомат 3P':'свой автомат'),by?'Фаза приходит мимо автомата: линия не защищена от перегрузки и КЗ.':(g.ph3?'Три фазы линии подключают к трём полюсам одного автомата 3P. Если фазы отключаются порознь, двигатель остаётся на двух и сгорает.':'Фазу линии подключают к выходу своего автомата 1P.'),L);
    else{
      const d=P[0].d,In=BD_DEV[d.type].In;
      add(g.ok.includes(In),n+'автомат подходит к кабелю '+g.cable,In>g.max?`C${In} больше допустимого для кабеля ${g.cable} (не больше C${g.max}): кабель перегреется раньше, чем автомат отключит.`:`C${In} мал для нагрузки «${g.load}».`,[d.id,...L]);
      const o=bdUF(new Set([d.id]));
      add(!P.some(p=>bd3Fed(o,T(d,p.o)).length&&!bd3Fed(o,T(d,p.i)).length),n+'питание на автомат сверху','Питающие провода подключают к верхним клеммам автомата, к нагрузке — нижние.',P.flatMap(p=>[T(d,p.i),T(d,p.o)]));
      if(g.ph3){
        const f=L.map(t=>bd3Fed(all,t)[0]),got=f.every(i=>i!==undefined),dif=got&&new Set(f).size===3;
        add(dif,n+'три разные фазы',got?'Две клеммы сидят на одной фазе: между ними 0 В, а не 400 В.':`До линии доходят не все фазы, нет ${f.filter(i=>i===undefined).length}.`,L);
        if(dif&&g.id==='motor')add(bd3Dir(f)===1,n+'порядок фаз верный','Две фазы переставлены: двигатель закрутится назад. Поменяй местами любые две жилы.',L);
      }else add(bd3Fed(all,L[0]).length>0,n+'фаза доходит до линии','Автомат линии не запитан: соедини его верхнюю клемму с фазой после УЗО.',[T(d,P[0].i),...L]);
    }
    if(!g.noN)add(all.same(N,'nbus:0'),n+'N на шине N','Синий провод линии подключают к шине N.',[N,'nbus:0']);
    add(all.same(PE,'pebus:0'),n+'PE на шине PE','Жёлто-зелёный провод линии подключают к шине PE.',[PE,'pebus:0']);
  });
  const S=BD_GROUPS.filter(g=>!g.ph3),f=S.map(g=>bd3Fed(all,bd3Ls(g)[0]));
  if(f.every(x=>x.length===1)){
    const kw=[0,0,0];S.forEach((g,i)=>kw[f[i][0]]+=g.P/1000);
    add(Math.max(...kw)-Math.min(...kw)<=1.01,'Нагрузка разложена по фазам',`Однофазные линии: ${kw.map((v,i)=>`L${i+1} — ${bd3Num(v)} кВт`).join(', ')}. Разница должна быть не больше 1 кВт, иначе одна фаза перегружена, а две пустуют. Перенеси автомат на другую фазу.`,S.map(g=>`g:${g.id}:L`));
  }
}
/* ---------- phase meter in the panel ---------- */
function bd3Bars(){
  const on=bd.powered,{kw,none}=bd3Loads(on),qf=bdKind('qf4')[0],In=qf?BD_DEV[qf.type].In:25,U=bd.U3||[0,0,0];
  return `<div class="b3-bars">${kw.map((v,i)=>{const A=v/0.23,bad=on&&(U[i]>265||U[i]<170);return `<div class="b3-ph"><b class="p${i+1}">L${i+1}</b><span class="b3-bar ${A>In?'over':''}"><i style="width:${Math.min(100,A/In*100).toFixed(0)}%"></i></span><span class="b3-v">${bd3Num(v)} кВт · ${Math.round(A)} А</span>${on?`<em class="${bad?'bad':''}">${Math.round(U[i])} В</em>`:''}</div>`;}).join('')}</div>`
    +(on?`<div class="bd-sub">Что сейчас работает</div><div class="bd-chips b3-use">${BD_GROUPS.map(g=>`<button class="bd-chip ${bd3Uses(g.id)?'used':''}" aria-pressed="${bd3Uses(g.id)}" onclick="bd3Toggle('${g.id}')">${g.name}${bd3Uses(g.id)?'<i>✓</i>':''}</button>`).join('')}</div>`
      :`<p class="bd-note">Полоса — ток фазы, если включить всё. Полная полоса — ${In}\u00a0А, номинал ввода.${none.length?' Ещё без фазы: '+none.join(', ')+'.':''}</p>`);
}
function bd3Toggle(id){bd3Use[id]=!bd3Uses(id);bdPowerCompute();bdRender();}
function bd3CableTog(){bd3Cable=!bd3Cable;bdRender();}
const bd3Us=()=>bd.U3.map((v,i)=>`L${i+1} — ${Math.round(v)} В`).join(', ');
/* ---------- tests ---------- */
function bd3Test(kind){
  const rcd=bdKind('rcd')[0],qf=bdKind('qf4')[0],uz=bdKind('uzm')[0],g=id=>BD_GROUPS.find(x=>x.id===id);
  const alive=()=>Object.values(bd.energized).some(Boolean);
  if(kind==='leak'){
    if(!bd.energized.sock){toast('Розетки сейчас обесточены');return;}
    const via=rcd&&rcd.on!==false&&!rcd.tripped&&!bd3Fed(bdUF(new Set([rcd.id])),'g:sock:L').length,mA=via?BD_DEV[rcd.type].mA:0;
    bd.leakFx=true;setTimeout(()=>{bd.leakFx=false;bdApplyStates();},1500);
    if(via&&mA<=30){rcd.tripped=true;bdSpark(rcd);bdMsg('success','🛡 Человек коснулся фазы в розетке: утечка 200 мА, УЗО отключило за сотые доли секунды. Одно УЗО на весь дом, поэтому погасло всё сразу.');}
    else bdMsg('error',via?'☠️ Человек коснулся фазы в розетке: через тело течёт 200 мА. УЗО на 300 мА не обязано отключать такой ток. Для защиты людей нужно 30 мА.':'☠️ Человек коснулся фазы в розетке: через тело течёт 200 мА, а УЗО на этой линии нет.');
  }
  if(kind==='kz'){
    if(!bd.energized.stove){toast('Плита сейчас обесточена');return;}
    const p=bd3Poles(g('stove'))[0];
    if(p){p.d.tripped=true;bdSpark(p.d);bdMsg('success',`⚡ КЗ между фазами в кабеле плиты: автомат ${BD_DEV[p.d.type].short} отключил только эту линию, все три фазы сразу. Остальной дом работает.`);}
    else if(qf){qf.tripped=true;bdSpark(qf);bdMsg('warn','⚡ КЗ в кабеле плиты: своего автомата нет, отключился вводной, весь дом без света.');}
  }
  if(kind==='all'){
    if(!alive()){toast('Дом сейчас обесточен');return;}
    bd3Use={};bdPowerCompute();
    const kw=bd3Loads(true).kw,A=kw.map(v=>v/0.23),m=Math.max(...A),i=A.indexOf(m),In=qf?BD_DEV[qf.type].In:0,s=A.map((v,k)=>`L${k+1} — ${Math.round(v)} А`).join(', ');
    if(In&&m>1.45*In){qf.tripped=true;bdSpark(qf);bdMsg('error',`🔌 Включили всё сразу: ${s}. На фазе L${i+1} намного больше ${In} А, вводной автомат отключил весь дом. Разложи однофазные линии по фазам ровнее.`);}
    else if(m>(In||25))bdMsg('warn',`🔌 Включили всё сразу: ${s}. Фаза L${i+1} перегружена: ${In===25||!In?'автомат на 25 А нагреется и отключит дом через несколько минут':'C'+In+' держит, но дом берёт больше выделенных 15 кВт'}. Разложи однофазные линии ровнее.`);
    else bdMsg('success',`🔌 Включили всё сразу: ${s}. Фазы нагружены ровно, автомат ${In?'C'+In+' ':''}держит.`);
  }
  if(kind==='phase'||kind==='neutral'){
    const c=kind==='phase'?1:'N',nm=kind==='phase'?'Фазу L2':'Ноль';
    if(bd.cut===c){const back=uz&&uz.uTrip;bdMains(230);if(bd.eve){bd.eve=false;bd3Use={};}bdPowerCompute();bdMsg('info',`🔧 ${nm} восстановили, на всех фазах снова 230 В.${back?' Реле выждало паузу и само включило дом.':''}`);return;}
    bdMains(230);bdPowerCompute();
    if(!alive()){toast('Дом сейчас обесточен');return;}
    let eve=false;if(c==='N'&&BD_GROUPS.every(x=>bd3Uses(x.id))){eve=bd.eve=true;BD_GROUPS.forEach(x=>bd3Use[x.id]=['light','boiler'].includes(x.id));}
    bd.cut=c;bdPowerCompute();
    const pre=c==='N'?`✂️ На вводе отгорел ноль${eve?', работают только свет и бойлер':''}. Напряжение делится между фазами по нагрузке: ${bd3Us()}. `:'✂️ На вводе пропала фаза L2. ';
    if(!alive()&&!bd.hum)bdMsg('success',pre+(uz&&uz.uTrip?'Реле напряжения отключило весь дом, приборы целы. Восстанови провод, и реле включится само.':'Все линии обесточены.'));
    else if(c==='N'){
      const hot=BD_GROUPS.filter(x=>bd.run[x.id]&&!x.noN&&bd.conn[x.id].ph.some(i=>bd.U3[i]>265)).map(x=>x.name);
      bdMsg(hot.length?'error':'warn',pre+(hot.length?`Сгорят: ${hot.join(', ')}. ${uz?'Они питаются мимо реле напряжения.':'Реле напряжения нет, а автомат видит только ток.'}`:'Сейчас перекос приборам не опасен. Выключи что-нибудь на одной из фаз и посмотри, как изменится напряжение.'));
    }else{
      const off=BD_GROUPS.filter(x=>!bd.energized[x.id]&&x.id!=='motor').map(x=>x.name);
      bdMsg(bd.hum?'error':'warn',pre+(off.length?`Погасли: ${off.join(', ')}. `:'')+(bd.hum?'Станок гудит на двух фазах и не тянет: ток вырос, обмотки перегреются за минуты. Реле напряжения отключило бы его сразу.':''));
    }
  }
  if(kind==='swap'){
    if(!bd.run.motor){toast('Станок сейчас не работает');return;}
    bd.swap=!bd.swap;bdPowerCompute();
    bdMsg(bd.dir>0?'success':'error',bd.swap?`🔄 После ремонта линии на вводе поменяли местами две фазы. Свет и розетки этого не заметят, а станок крутится ${bd.dir>0?'теперь правильно: у тебя в щитке фазы тоже переставлены':'назад'}. ${bd.dir>0?'':'Чтобы исправить, меняют местами любые две жилы.'}`:`🔧 Порядок фаз на вводе вернули. Станок крутится ${bd.dir>0?'в нужную сторону':'назад'}.`);
  }
}
/* the correct board */
function bd3Build(){
  bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];bdMains(230);
  let slot=0;const P=type=>{const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};slot+=BD_DEV[type].slots;bd.devices.push(d);return d.id;};
  const W=(a,b)=>bd.wires.push({a,b}),link=(a,b)=>B3K.forEach(k=>W(`${a}:${k}out`,`${b}:${k}in`));
  const q=P('qf4_25'),m=P('meter3');slot++;const u=P('uzm3'),r=P('rcd4_30');slot++; // free places: wires go up there
  const st=P('qf3_16'),mo=P('qf3_10'),l=P('qf10'),s=P('qf16'),k=P('qf16'),b=P('qf16');
  B3K.forEach(x=>W('in:'+x,`${q}:${x}in`));W('in:PE','pebus:0');
  link(q,m);link(m,u);link(u,r);W(r+':Nout','nbus:0');
  B3P.forEach(x=>{W(`${r}:${x}out`,`${st}:${x}in`);W(`${st}:${x}in`,`${mo}:${x}in`);});
  W(mo+':L1in',k+':in');W(mo+':L2in',s+':in');W(s+':in',l+':in');W(mo+':L3in',b+':in');
  B3P.forEach(x=>{W(`${st}:${x}out`,'g:stove:'+x);W(`${mo}:${x}out`,'g:motor:'+x);});
  [[l,'light'],[s,'sock'],[k,'kitchen'],[b,'boiler']].forEach(([d,g])=>W(d+':out',`g:${g}:L`));
  BD_GROUPS.filter(g=>!g.noN).forEach((g,i)=>W('nbus:'+(i+1),`g:${g.id}:N`));
  BD_GROUPS.forEach((g,i)=>W('pebus:'+(i+1),`g:${g.id}:PE`));
}
BD_MODES.three={
  ph3:true,slots:28,store:'el_board3ph',need:[10,45],lab:'board3',panel:0x6b7a90,pad:0.4,viewY:-1.2,
  title:'Щиток на три фазы',
  task:'Ввод 400/230 В → автомат 4P → счётчик → реле напряжения → УЗО 4P → плита и станок на трёх фазах, четыре линии по 230 В раздели между фазами',
  colors:'L1 — коричневый, L2 — чёрный, L3 — серый',
  inT:['L1','L2','L3','N','PE'],inLabel:'ВВОД 400/230 В\n(L1 L2 L3 N PE)',
  pal:[
    {t:'Ввод и учёт',items:['qf4_25','qf4_40','meter3']},
    {t:'Обрыв нуля и фазы',items:['uzm3']},
    {t:'УЗО 4P',items:['rcd4_30','rcd4_300']},
    {t:'Автоматы 3P',items:['qf3_10','qf3_16','qf3_25']},
    {t:'Автоматы 1P',items:['qf6','qf10','qf16','qf25','qf32','qf40'],cls:'six'}
  ],
  groups:[
    {id:'light',name:'Свет',cable:'3×1,5 мм²',max:10,ok:[6,10],load:'освещение 0,5 кВт',x:-20,P:500},
    {id:'sock',name:'Розетки',cable:'3×2,5 мм²',max:16,ok:[16],load:'техника 2 кВт',x:-12,P:2000},
    {id:'stove',name:'Плита',cable:'5×2,5 мм²',max:16,ok:[16],load:'6 кВт на трёх фазах',x:-4,P:6000,ph3:true,t:['L1','L2','L3','N','PE']},
    {id:'motor',name:'Станок',cable:'4×1,5 мм²',max:10,ok:[10],load:'двигатель 1,5 кВт, ноль не нужен',x:4,P:1500,ph3:true,noN:true,t:['L1','L2','L3','PE']},
    {id:'kitchen',name:'Кухня',cable:'3×2,5 мм²',max:16,ok:[16],load:'чайник и печь 2,5 кВт',x:12,P:2500},
    {id:'boiler',name:'Бойлер',cable:'3×2,5 мм²',max:16,ok:[16],load:'водонагреватель 2 кВт',x:20,P:2000}
  ],
  loads:()=>bd.run,
  state:()=>({U3:bd.powered?bd.U3:[0,0,0]}),
  compute:bd3Compute,check:bd3Check,test(k){bd3Test(k);return true;},
  /* «connect all cores at once»: L1 to L1 also joins L2, L3 and N of the same two devices */
  cable(a,b){
    if(!bd3Cable)return false;
    const R=/^(.*):(L[123]|N)(in|out)?$/,x=a.match(R),y=b.match(R);if(!x||!y||x[2]!==y[2]||x[1]===y[1])return false;
    const has=(p,q)=>bd.wires.some(w=>(w.a===p&&w.b===q)||(w.a===q&&w.b===p));
    const L=B3K.map(k=>({k,a:`${x[1]}:${k}${x[3]||''}`,b:`${y[1]}:${k}${y[3]||''}`})).filter(p=>bdTerms[p.a]&&bdTerms[p.b]&&!has(p.a,p.b));
    if(L.length<2)return false;
    bdPush();L.forEach(p=>bd.wires.push({a:p.a,b:p.b}));bdRewire();bdRefreshTerms();bdChanged();toast('Соединены жилы: '+L.map(p=>p.k).join(', '));return true;
  },
  wirePanel:()=>`<button class="b3-cable ${bd3Cable?'on':''}" aria-pressed="${bd3Cable}" onclick="bd3CableTog()"><i></i><span><b>Все жилы сразу</b>соединяешь L1 с L1, а L2, L3 и N встают сами</span></button>${bd.powered?'':`<div class="bd-sub">Нагрузка по фазам</div>${bd3Bars()}`}`,
  testsHtml(){
    const b=(k,t,on)=>`<button class="an-pr-act ${on?'on':'danger'}" onclick="bdTest('${k}')">${t}</button>`;
    return `<div class="bd-tests"><div class="bd-sub">Фазы под напряжением</div>${bd3Bars()}<div class="bd-sub">Испытания</div><div class="bd-row">${b('all','🔌 Включить всё сразу')}${b('neutral',bd.cut==='N'?'🔧 Восстановить ноль':'✂️ Обрыв нуля',bd.cut==='N')}${b('phase',bd.cut===1?'🔧 Восстановить L2':'✂️ Обрыв фазы L2',bd.cut===1)}${b('swap',bd.swap?'🔧 Вернуть порядок фаз':'🔄 Перепутать две фазы',bd.swap)}${b('leak','🧍 Касание фазы в розетке')}${b('kz','⚡ КЗ в кабеле плиты')}<button class="an-pr-act" onclick="bdResetTrips()">Взвести всё</button></div></div>`;
  },
  buildLoads(g,L){
    const M=ensureM3D(),put=id=>{const o=new THREE.Group();o.position.set(BD_GROUPS.find(x=>x.id===id).x,-12.4,-1.6);g.add(o);return o;};
    // circular saw: the disc shows the direction of rotation
    const s=put('motor');s.add(at(mRBox(3.0,0.9,0.7,0.1,M.plastics.greyPlastic),0,-0.75,0));s.add(at(mRBox(3.4,0.2,0.9,0.06,M.metals.zinc),0,-0.25,0.05));
    const disc=new THREE.Group();disc.position.set(-0.4,0.1,0.35);s.add(disc);
    const blade=new THREE.MeshStandardMaterial({color:0xcbd5e1,roughness:0.6,metalness:0.1});disc.add(at(mCyl(0.95,0.95,0.06,blade,40),0,0,0,Math.PI/2));disc.add(at(mCyl(0.22,0.22,0.12,M.plastics.carbonBlack,20),0,0,0.02,Math.PI/2));
    const mk=new THREE.MeshBasicMaterial({color:0xef4444});for(let i=0;i<14;i++){const a=i*Math.PI/7;disc.add(at(mBox(0.2,0.12,0.06,i?blade:mk),Math.cos(a)*0.98,Math.sin(a)*0.98,0,0,0,a+0.9));}
    const lamp=new THREE.MeshBasicMaterial({color:0x1e293b});s.add(at(mCyl(0.16,0.16,0.1,lamp,18),1.1,-0.75,0.4,Math.PI/2));
    // microwave oven
    const k=put('kitchen');k.add(at(mRBox(3.0,1.8,0.6,0.12,M.plastics.pureWhite),0,0,0));
    const win=new THREE.MeshStandardMaterial({color:0x111827,emissive:0xffb347,emissiveIntensity:0,roughness:0.3});k.add(at(mBox(1.8,1.2,0.05,win),-0.4,0,0.32));
    [0.4,0,-0.4].forEach(y=>k.add(at(mBox(0.45,0.2,0.05,M.plastics.greyPlastic),1.05,y,0.32)));
    // water heater
    const b=put('boiler');b.add(at(mCyl(0.95,0.95,2.5,M.plastics.pureWhite,32),0,0,0));
    const led=new THREE.MeshBasicMaterial({color:0x1e293b});b.add(at(mCyl(0.13,0.13,0.08,led,14),0,-0.7,0.95,Math.PI/2));b.add(at(mBox(0.7,0.2,0.05,M.plastics.greyPlastic),0,0.1,0.95));
    [[-0.4,0x2563eb],[0.4,0xdc2626]].forEach(([x,c])=>b.add(at(mCyl(0.09,0.09,0.45,new THREE.MeshStandardMaterial({color:c,roughness:0.5}),12),x,-1.4,0)));
    let v=0,to=0;
    L.extra=e=>{to=e.motor?bd.dir*8:0;lamp.color.setHex(bd.hum?0xfacc15:(e.motor?(bd.dir>0?0x22c55e:0xef4444):0x1e293b));win.emissiveIntensity=e.kitchen?0.9:0;led.color.setHex(e.boiler?0xef4444:0x1e293b);};
    L.tick=dt=>{v+=(to-v)*Math.min(1,dt*2);disc.rotation.z-=v*dt;s.position.x=BD_GROUPS.find(x=>x.id==='motor')?BD_GROUPS.find(x=>x.id==='motor').x+(bd.hum?Math.sin(bdTime*60)*0.05:0):s.position.x;};
  },
  solution(){
    if(bd.devices.length||bd.wires.length)bdPush();
    bd3Build();
    bdSel=null;bdSelWire=null;bdPending=null;bdFocus=null;bdRubberOff();bdRebuild();bdChanged();bdRender();
    toast('Показана правильная сборка — разберись, почему именно так. Вернуть твою сборку: '+bdUndoKey());
  }
};
/* the version opened last time; the modern one on the first visit */
{let m=null;try{m=localStorage.getItem('el_board_mode');}catch(e){}bdUseMode(BD_MODES[m]?m:'modern');}

/* ---------- task and quiz ---------- */
LABS.push({id:'board3',icon:'🔺',t:'Задание 26. Собери трёхфазный щиток',d:'Во вкладке «Щиток», версия «Три фазы»: собери щиток дома на 15 кВт. Плиту и станок подключи к трём фазам, свет, розетки, кухню и бойлер раздели между L1, L2 и L3. Нажми там «Проверить щиток» — задание засчитается.',open:'board',mode:'three',
 check:()=>!!labDone.board3});
QB.push(
{t:'prot',q:'Дому выделили 15 кВт на трёх фазах. Какой вводной автомат ставят?',a:['4P C25','4P C63','2P C63','1P C25'],c:0,e:'15 кВт, разделённые на три фазы по 230 В, дают около 22 А в каждой. Ближайший номинал — 25 А.'},
{t:'prot',q:'В трёхфазном доме отгорел ноль. На какой фазе напряжение вырастет?',a:['На той, где нагрузка меньше','На той, где нагрузка больше','На всех одинаково','Ни на одной, станет 0 В'],c:0,e:'Без нуля приборы разных фаз оказываются включены последовательно на 400 В. Больше вольт достаётся слабо нагруженной фазе.'},
{t:'prot',q:'После ремонта линии станок стал крутиться назад, а свет работает как раньше. Почему?',a:['Поменяли местами две фазы','Пропал ноль','Пропала одна фаза','Упало напряжение'],c:0,e:'Направление вращения зависит от порядка фаз. Однофазным приборам порядок не важен.'}
);
"""
