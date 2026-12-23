# -*- coding: utf-8 -*-
"""
«Щиток», modern version: surge protector, voltage relay, residual-current breakers,
separate bathroom and washing-machine lines; rules and tests for them.
Plugs into the basic board (parts_board.py) as BD_MODES.modern.
"""

BOARD2_JS = r"""
/* ================= MODERN APARTMENT BOARD ================= */
const bdLNterms=()=>({Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']});
const BD_LNPAIRS=[['Lin','Lout'],['Nin','Nout']];
/* ---------- 3D models ---------- */
function bdDinCase(g,part){
  const M=ensureM3D();
  g.add(tag(at(mRBox(3.6,5.4,2.7,0.16,M.plastics.whiteDIN),0,0,-0.75),part));
  g.add(tag(at(mRBox(3.6,2.6,1.5,0.16,M.plastics.whiteDIN),0,0,1.35),part));
}
function bdClamp(g,x,y,t){
  const M=ensureM3D();
  g.add(at(mBox(0.85,0.55,0.9,M.metals.brass),x,y,-0.1));g.add(at(mScrew(0.27,M.metals.nickel,'cross'),x,y,0.63,Math.PI/2));
  g.add(at(mLabel(t,0.4,0.36,{fg:t==='N'?'#1d4ed8':(t==='L'?'#92400e':'#15803d')}),x+0.55,y*0.79,0.615));
}
/* surge protector: two plug-in cartridges with a condition window */
function createSPDModel(){
  const M=ensureM3D(),g=mkModel('spd');bdDinCase(g,'УЗИП тип 2');
  bdClamp(g,-0.9,2.15,'L');bdClamp(g,0.9,2.15,'N');bdClamp(g,0,-2.15,'PE');
  const win=new THREE.MeshStandardMaterial({color:0x22c55e,emissive:0x16a34a,emissiveIntensity:0.5,roughness:0.4});
  [-0.82,0.82].forEach((x,i)=>{
    g.add(tag(at(mRBox(1.45,2.2,0.5,0.1,M.plastics.carbonBlack),x,0,2.2),'Сменный модуль УЗИП (варистор)'));
    g.add(tag(at(mBox(0.55,0.24,0.04,win),x,0.75,2.46),'Окошко состояния: зелёное — модуль исправен'));
    g.add(at(mLabel(i?'N–PE':'L–PE',1.0,0.32,{fg:'#e2e8f0'}),x,0.3,2.465));
    g.add(at(mLabel('УЗИП T2\nUp 1,5 кВ',1.25,0.62,{fg:'#fde68a'}),x,-0.45,2.465));
  });
  const flash=new THREE.MeshBasicMaterial({color:0xbfdbfe,transparent:true,opacity:0,blending:THREE.AdditiveBlending,depthWrite:false});
  g.add(at(new THREE.Mesh(new THREE.PlaneGeometry(3.6,5.4),flash),0,0,2.55));
  g.userData.zap=()=>{flash.opacity=1;};
  g.userData.anims.push(dt=>{flash.opacity=Math.max(0,flash.opacity-dt*1.4);});
  return g;
}
/* voltage relay: digital voltmeter, LED and two buttons */
function createVoltRelayModel(In){
  const M=ensureM3D(),g=mkModel('uzm');bdDinCase(g,'Реле напряжения');
  [2.15,-2.15].forEach(y=>{bdClamp(g,-0.9,y,'L');bdClamp(g,0.9,y,'N');});
  g.add(at(mBox(2.9,1.25,0.04,M.plastics.carbonBlack),0,0.45,2.11));
  const lcd=canvasTex(256,96,()=>{});g.add(tag(at(new THREE.Mesh(new THREE.PlaneGeometry(2.6,0.98),new THREE.MeshBasicMaterial({map:lcd})),0,0.45,2.14),'Вольтметр: напряжение на входе реле'));
  const led=new THREE.MeshBasicMaterial({color:0x14532d});g.add(at(mCyl(0.1,0.1,0.05,led,14),-1.3,-0.5,2.12,Math.PI/2));
  [0.55,1.2].forEach(x=>g.add(tag(at(mCyl(0.17,0.17,0.14,M.plastics.greyPlastic,18),x,-0.5,2.15,Math.PI/2),'Кнопка настройки порога')));
  g.add(at(mLabel('РЕЛЕ U  '+In+' A',2.4,0.36,{fg:'#0f172a'}),0,-0.95,2.112));
  let last='';
  g.userData.anims.push((dt,t,st)=>{
    const U=Math.round(st.U||0),bad=U>265,off=!!st.tripped||st.on===false;
    led.color.setHex(!U?0x14532d:(off?0xef4444:0x22c55e));
    const s=U?(bad&&Math.sin(t*8)>0.75?'':String(U)):'';
    if(s+bad!==last){last=s+bad;const x=lcd.userData.ctx;x.fillStyle='#140606';x.fillRect(0,0,256,96);x.textBaseline='middle';x.textAlign='right';x.font='bold 82px "Courier New",monospace';x.fillStyle='#3b0d0d';x.fillText('888',196,52);if(s){x.fillStyle=bad?'#ff2d2d':'#ff7a5c';x.fillText(s,196,52);}x.font='bold 40px Arial';x.fillStyle='#ff7a5c';if(U)x.fillText('V',244,60);lcd.needsUpdate=true;}
  });
  return g;
}
const bdMakeDiff=(g,add,def)=>{
  add(createRCDModel());
  g.add(at(mLabel(`АВДТ C${def.In}\nIΔn ${def.mA} mA`,1.7,0.75,{fg:'#0f172a',bg:def.mA<=10?'#bae6fd':'#fef08a'}),-0.75,-0.85,2.115));
  g.add(at(mLabel('тип A  ~230 В',1.6,0.3,{fg:'#475569',bg:'#eef1f4',weight:600}),0.92,-1.08,2.115));
};
/* ---------- devices ---------- */
BD_DEV.spd={name:'УЗИП тип 2 (защита от импульсов)',short:'УЗИП',chip:'УЗИП',kind:'spd',slots:2,terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],PE:[0,'bottom','PE']},pairs:[],make:(g,add)=>{add(createSPDModel());}};
[63,25].forEach(I=>{BD_DEV['uzm'+I]={name:`Реле напряжения ${I} А`,short:'Реле напряжения',chip:`Реле U ${I} А`,kind:'uzm',slots:2,In:I,terms:bdLNterms(),pairs:BD_LNPAIRS,make:(g,add)=>{add(createVoltRelayModel(I));}};});
[[16,10],[16,30],[25,30]].forEach(([I,mA])=>{BD_DEV[`diff${I}_${mA}`]={name:`Дифавтомат C${I} ${mA} мА, тип A`,short:`АВДТ C${I}/${mA} мА`,chip:`C${I} · ${mA} мА`,kind:'diff',slots:2,In:I,mA,terms:bdLNterms(),pairs:BD_LNPAIRS,make:bdMakeDiff};});

/* residual-current devices that open the phase of a group, the most sensitive first */
function bdResidual(g){
  const L='g:'+g.id+':L';
  return bd.devices.filter(d=>['rcd','diff'].includes(BD_DEV[d.type].kind)&&d.on!==false&&!d.tripped&&!bdUF(new Set([d.id])).same('in:L',L))
    .sort((a,b)=>(BD_DEV[a.type].mA||30)-(BD_DEV[b.type].mA||30));
}
/* the residual-current breaker of a group: looked up with all breakers open, like bdGroupBreaker */
function bdGroupDiff(g){
  const D=bdKind('diff'),op=bdUF(new Set(D.concat(bdKind('qf1'),bdKind('rcd')).map(d=>d.id))),L='g:'+g.id+':L';
  return D.find(d=>op.same(d.id+':Lout',L))||D.find(d=>op.same(d.id+':Lin',L));
}
const BD_DEVICE_MA=12; // test current in the bathroom: enough to clamp the hand, too little for a 30 mA device

BD_MODES.modern={
  slots:20,store:'el_board2',need:[10,20],lab:'board2',panel:0x55657a,pad:0.8,viewY:-1.5,
  title:'Собери современный щиток',
  task:'Вводной автомат → УЗИП → счётчик → реле напряжения → УЗО и дифавтоматы → 5 групп: свет, розетки, плита, ванная, стиральная',
  pal:[
    {t:'Ввод и учёт',items:['qf2','meter']},
    {t:'От скачков напряжения',items:['spd','uzm63','uzm25']},
    {t:'УЗО 2P · 30 мА',items:['rcd40','rcd25']},
    {t:'Дифавтоматы',items:['diff16_10','diff16_30','diff25_30']},
    {t:'Автоматы 1P',items:['qf6','qf10','qf16','qf25','qf32','qf40'],cls:'six'}
  ],
  groups:BD_MODES.base.groups.map((g,i)=>Object.assign({},g,{x:-14+7*i})).concat([
    {id:'bath',name:'Ванная',cable:'3×2,5 мм²',max:16,mA:10,load:'розетка и полотенцесушитель, АВДТ 10 мА',x:7,P:800},
    {id:'wash',name:'Стиральная',cable:'3×2,5 мм²',max:16,mA:30,load:'машина 2,2 кВт, АВДТ 30 мА',x:14,P:2200}
  ]),
  buildLoads(g,L){
    const M=ensureM3D(),get=id=>BD_GROUPS.find(x=>x.id===id).x;
    // heated towel rail
    const rail=new THREE.Group();rail.position.set(get('bath'),-12.4,-1.6);g.add(rail);
    const hot=new THREE.MeshStandardMaterial({color:0xcbd5e1,metalness:0.85,roughness:0.25,emissive:0xff5a1f,emissiveIntensity:0});
    [-1.1,1.1].forEach(x=>rail.add(at(mCyl(0.11,0.11,2.3,hot,16),x,0,0)));
    [-0.85,-0.3,0.25,0.8].forEach(y=>rail.add(at(mCyl(0.08,0.08,2.2,hot,14),0,y,0.05,0,0,Math.PI/2)));
    // washing machine
    const wm=new THREE.Group();wm.position.set(get('wash'),-12.4,-1.6);g.add(wm);
    wm.add(at(mRBox(2.3,2.5,0.7,0.12,M.plastics.pureWhite),0,0,0));
    wm.add(at(mTor(0.72,0.1,M.metals.nickel,12,40),0,-0.25,0.38));
    wm.add(at(mCyl(0.68,0.68,0.05,new THREE.MeshStandardMaterial({color:0x0f2742,roughness:0.15,metalness:0.2}),36),0,-0.25,0.36,Math.PI/2));
    const drum=new THREE.Group();drum.position.set(0,-0.25,0.42);wm.add(drum);
    for(let i=0;i<3;i++){const a=i*Math.PI*2/3;drum.add(at(mBox(0.5,0.09,0.04,M.metals.nickel),Math.cos(a)*0.32,Math.sin(a)*0.32,0,0,0,a));}
    const led=new THREE.MeshBasicMaterial({color:0x1e293b});wm.add(at(mBox(0.5,0.16,0.03,led),0.65,0.95,0.37));wm.add(at(mCyl(0.14,0.14,0.08,M.plastics.greyPlastic,18),-0.7,0.95,0.38,Math.PI/2));
    let v=0,on=false;
    L.extra=e=>{hot.emissiveIntensity=e.bath?0.55:0;on=!!e.wash;led.color.setHex(on?0x22d3ee:0x1e293b);};
    L.tick=dt=>{v+=((on?7:0)-v)*Math.min(1,dt*1.5);drum.rotation.z-=v*dt;};
  },
  missing(){
    const n=bdKind('diff').length;
    return [!bdKind('spd').length&&'УЗИП',!bdKind('uzm').length&&'реле напряжения',n<2&&`дифавтоматы (нужно 2, стоит ${n})`];
  },
  rules(add,all,T,{qf2,meter,rcd}){
    const spd=bdKind('spd')[0],uzm=bdKind('uzm')[0];
    if(spd){
      const cut=qf2&&bdUF(new Set([qf2.id])),pre=uzm&&bdUF(new Set([uzm.id])),on=all.same('in:L',T(spd,'Lin'))&&all.same('in:N',T(spd,'Nin'));
      add(on&&!(cut&&cut.same('in:L',T(spd,'Lin')))&&!(pre&&!pre.same('in:L',T(spd,'Lin'))),'УЗИП: L и N сразу после вводного автомата',
        !on?'УЗИП включают параллельно: его L и N соединяют с выходом вводного автомата.':'УЗИП стоит после вводного автомата, чтобы модуль можно было менять без напряжения, и до реле напряжения, чтобы защитить его электронику.',[T(spd,'Lin'),T(spd,'Nin'),T(qf2,'Lout'),T(qf2,'Nout')]);
      add(all.same(T(spd,'PE'),'pebus:0'),'УЗИП: PE на шине PE','Импульсу некуда уйти: нижнюю клемму УЗИП соединяют с шиной PE.',[T(spd,'PE'),'pebus:0']);
    }
    if(uzm){
      if(meter)add(all.same(T(meter,'Lout'),T(uzm,'Lin'))&&all.same(T(meter,'Nout'),T(uzm,'Nin')),'Счётчик → реле напряжения (L и N)','Выходы счётчика идут на верхние клеммы реле напряжения.',[T(meter,'Lout'),T(meter,'Nout'),T(uzm,'Lin'),T(uzm,'Nin')]);
      const o=bdUF(new Set([uzm.id])),by=BD_GROUPS.filter(g=>o.same('in:L','g:'+g.id+':L'));
      add(!by.length,'Реле напряжения отключает все группы',`Мимо реле питаются: ${by.map(g=>g.name).join(', ')}. При скачке до 380 В реле не снимет с этих линий фазу.`,[uzm.id,...by.map(g=>'g:'+g.id+':L')]);
      if(rcd)add(all.same(T(uzm,'Lout'),T(rcd,'Lin'))&&all.same(T(uzm,'Nout'),T(rcd,'Nin')),'Реле напряжения → УЗО (L и N)','Выходы реле напряжения идут на верхние клеммы УЗО.',[T(uzm,'Lout'),T(uzm,'Nout'),T(rcd,'Lin'),T(rcd,'Nin')]);
      if(qf2)add(BD_DEV[uzm.type].In>=BD_DEV[qf2.type].In,'Номинал реле не меньше вводного автомата',`Реле на ${BD_DEV[uzm.type].In} А стоит после автомата ${BD_DEV[qf2.type].In} А: контакты реле перегреются. Выбери реле на 63 А.`,[uzm.id,qf2.id]);
    }
  },
  diffGroup(g,add,all,T,{rcd}){
    const L='g:'+g.id+':L',N='g:'+g.id+':N',PE='g:'+g.id+':PE',d=bdGroupDiff(g),n=`«${g.name}»: `;
    const cut=d&&bdUF(new Set([d.id]));
    if(!d||cut.same('in:L',L))add(false,n+'свой дифавтомат',d?'Фаза группы приходит ещё и мимо дифавтомата.':'Фазу этой линии подключают к нижней клемме L дифавтомата: он заменяет сразу автомат и УЗО.',[L]);
    else{
      const D=BD_DEV[d.type];
      add(D.In<=g.max,n+'номинал подходит к кабелю '+g.cable,`C${D.In} больше допустимого для кабеля ${g.cable} (не больше C${g.max}): кабель перегреется раньше, чем аппарат отключит.`,[d.id,L]);
      add(D.mA===g.mA,n+`ток утечки ${g.mA} мА`,g.mA<30?'В ванной сыро, сопротивление тела ниже. На отдельную линию ванной ставят 10 мА.':'У стиральной машины есть небольшая собственная утечка через фильтр. На 10 мА аппарат будет отключаться без причины, нужен 30 мА.',[d.id]);
      add(!(cut.same('in:L',T(d,'Lout'))&&!cut.same('in:L',T(d,'Lin'))),n+'питание на дифавтомат сверху','Питающие провода подключают к верхним клеммам, к нагрузке — нижние.',[T(d,'Lin'),T(d,'Lout')]);
      if(rcd){const o=bdUF(new Set([rcd.id]));add(o.same('in:L',T(d,'Lin'))&&o.same('in:N',T(d,'Nin')),n+'дифавтомат запитан до УЗО',o.same('in:L',T(d,'Lin'))?'Ноль на дифавтомат берут там же, где фазу, — до УЗО. Иначе токи L и N через УЗО не равны, и оно отключится.':'Дифавтомат стоит после УЗО: при утечке погаснет сразу полквартиры. Возьми L и N с выхода реле напряжения.',[T(d,'Lin'),T(d,'Nin'),T(rcd,'Lin'),T(rcd,'Nin')]);}
    }
    const nOk=d&&all.same(N,T(d,'Nout'))&&!cut.same(N,'nbus:0')&&!cut.same(N,'in:N');
    add(nOk,n+'N от своего дифавтомата',d&&cut.same(N,'nbus:0')?'Ноль этой линии попал на общую шину N. Ток вернётся мимо дифавтомата, и он сразу отключится.':'Синий провод группы подключают к нижней клемме N её дифавтомата, а не к шине N.',[N,T(d,'Nout')]);
    add(all.same(PE,'pebus:0'),n+'PE на шине PE','Жёлто-зелёный провод группы подключают к шине PE.',[PE,'pebus:0']);
  },
  /* automatic reactions while the board is powered; true when something has switched off */
  protect(all){
    let hit=false;
    if(bd.U>265)bdKind('uzm').forEach(d=>{if(d.on!==false&&!d.tripped&&all.same('in:L',d.id+':Lin')){d.tripped=d.uTrip=true;hit=true;}});
    bdKind('diff').forEach(d=>{
      if(d.on===false||d.tripped)return;
      const o=bdUF(new Set([d.id]));
      const g=BD_GROUPS.find(g=>all.same('in:L','g:'+g.id+':L')&&!o.same('in:L','g:'+g.id+':L')&&o.same('in:N','g:'+g.id+':N'));
      if(g){d.tripped=true;hit=true;bdMsg('error',`🛡 Дифавтомат линии «${g.name}» отключился сразу: ноль линии идёт мимо него, токи L и N не равны.`);bdSpark(d);}
    });
    return hit;
  },
  tests(){
    return `<button class="an-pr-act danger" onclick="bdTest('bath')">🛁 Касание фазы в ванной</button><button class="an-pr-act danger" onclick="bdTest('surge')">🌩 Грозовой импульс</button><button class="an-pr-act ${bd.U>265?'on':'danger'}" onclick="bdTest('neutral')">${bd.U>265?'🔧 Починить ноль в доме':'✂️ Обрыв нуля в доме'}</button>`;
  },
  /* true: the test has been handled here; other tests are the same as on the basic board */
  test(kind){
    if(kind==='leak'||kind==='bath'){
      const g=BD_GROUPS.find(x=>x.id===(kind==='bath'?'bath':'sock')),bath=kind==='bath',mA=bath?BD_DEVICE_MA:200;
      if(!bd.energized[g.id]){toast(bath?'Ванная сейчас обесточена':'Розетки сейчас обесточены');return true;}
      const d=bdResidual(g)[0],lim=d&&(BD_DEV[d.type].mA||30),nm=d&&(BD_DEV[d.type].kind==='diff'?'дифавтомат':'УЗО');
      if(!bath){bd.leakFx=true;setTimeout(()=>{bd.leakFx=false;bdApplyStates();},1500);}
      if(d&&mA>=lim){
        d.tripped=true;bdSpark(d);
        bdMsg('success',bath?`🛡 Касание фазы в ванной, через тело ${mA} мА: ${nm} на ${lim} мА отключил линию. От такого тока рука уже не разжимается, а аппарат на 30 мА мог бы его не заметить.`:`🛡 Человек коснулся фазы в розетке: утечка ${mA} мА, ${nm} на ${lim} мА отключил${nm==='УЗО'?'о':''} линию за сотые доли секунды.`);
      }else if(d)bdMsg('error',`☠️ Касание фазы в ванной, через тело ${mA} мА: ${nm} на ${lim} мА не сработал${nm==='УЗО'?'о':''}. Такой аппарат обязан отключить при ${lim} мА, а ниже ${lim/2} мА не отключает. Поставь в ванную 10 мА.`);
      else bdMsg('error',`☠️ Человек коснулся фазы ${bath?'в ванной':'в розетке'}: через тело течёт ${mA} мА, а защиты от утечки на этой линии нет.`);
      return true;
    }
    if(kind==='surge'){
      const u=bdUF(),d=bdKind('spd').find(s=>u.same('in:L',s.id+':Lin')&&u.same('in:N',s.id+':Nin')&&u.same(s.id+':PE','in:PE'));
      if(d){if(d._g)d._g.userData.models.forEach(m=>m.userData.zap&&m.userData.zap());bdMsg('success','🌩 Импульс 6 кВ с воздушной линии: УЗИП за доли микросекунды открылся и увёл его в PE. До приборов дошло не больше 1,5 кВ, электроника цела.');}
      else bdMsg('error',`🌩 Импульс 6 кВ с воздушной линии: ${bdKind('spd').length?'УЗИП подключён неверно и не работает':'УЗИП нет'}. Удар прошёл в квартиру, сгорели платы стиральной машины и роутера. Автомат и УЗО от импульса не спасают.`);
      return true;
    }
    if(kind==='neutral'){
      if(bd.U>265){
        const back=bdKind('uzm').some(d=>d.uTrip);bdMains(230);bdPowerCompute();
        bdMsg('info',back?'🔧 Ноль в доме починили, на вводе снова 230 В. Реле выждало паузу и само включило квартиру.':'🔧 Ноль в доме починили, на вводе снова 230 В.');return true;
      }
      if(!Object.values(bd.energized).some(Boolean)){toast('Квартира сейчас обесточена');return true;}
      bd.U=380;bdPowerCompute();
      const live=BD_GROUPS.filter(g=>bd.energized[g.id]).map(g=>g.name);
      if(!live.length)bdMsg('success','✂️ В доме оборвался ноль, на вводе 380 В: реле напряжения отключило квартиру за доли секунды. Приборы целы. Почини ноль, и реле включится само.');
      else bdMsg('error',`✂️ В доме оборвался ноль, на вводе 380 В, и оно дошло до линий: ${live.join(', ')}. ${bdKind('uzm').length?'Эти линии идут мимо реле напряжения.':'Реле напряжения нет.'} Приборы сгорят, а автомат этого не увидит: ток не превышен.`);
      return true;
    }
    return false;
  },
  solution(){
    bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];bdMains(230);
    let slot=0;const P=type=>{const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};slot+=BD_DEV[type].slots;bd.devices.push(d);return d.id;};
    const q=P('qf2'),sp=P('spd'),m=P('meter'),u=P('uzm63');slot++; // a free place: the wires from the relay go up here
    const r=P('rcd40'),l=P('qf10'),s=P('qf16'),st=P('qf32'),db=P('diff16_10'),dw=P('diff16_30');
    const W=(a,b)=>bd.wires.push({a,b}),LN=(a,b)=>{W(a+':Lout',b+':Lin');W(a+':Nout',b+':Nin');};
    W('in:L',q+':Lin');W('in:N',q+':Nin');W('in:PE','pebus:0');
    LN(q,sp);LN(q,m);W(sp+':PE','pebus:1');LN(m,u);LN(u,r);LN(u,db);LN(u,dw);
    W(r+':Lout',l+':in');W(l+':in',s+':in');W(s+':in',st+':in');W(r+':Nout','nbus:0');
    [[l,'light'],[s,'sock'],[st,'stove']].forEach(([d,g],i)=>{W(d+':out',`g:${g}:L`);W('nbus:'+(i+1),`g:${g}:N`);});
    [[db,'bath'],[dw,'wash']].forEach(([d,g])=>{W(d+':Lout',`g:${g}:L`);W(d+':Nout',`g:${g}:N`);});
    BD_GROUPS.forEach((g,i)=>W('pebus:'+(i+2),`g:${g.id}:PE`));
    bdSel=null;bdSelWire=null;bdPending=null;bdFocus=null;bdRubberOff();bdRebuild();bdChanged();bdRender();
    toast('Показана правильная сборка — разберись, почему именно так. Ctrl+Z вернёт твою сборку');
  }
};
/* the version opened last time; the modern one on the first visit */
{let m=null;try{m=localStorage.getItem('el_board_mode');}catch(e){}bdUseMode(BD_MODES[m]?m:'modern');}

/* ---------- tasks and quiz ---------- */
LABS.find(l=>l.id==='board').mode='base';
LABS.push({id:'board2',icon:'🏠',t:'Задание 24. Собери современный щиток',d:'Во вкладке «Щиток», версия «Современный»: добавь УЗИП, реле напряжения и два дифавтомата — для ванной и стиральной машины. Нажми там «Проверить щиток» — задание засчитается.',open:'board',mode:'modern',
 check:x=>!!labDone.board2});
QB.push(
{t:'prot',q:'От чего защищает реле напряжения в квартирном щитке?',a:['От обрыва нуля и скачков до 380 В','От короткого замыкания','От утечки тока через человека','От перегрузки кабеля'],c:0,e:'Автомат смотрит на ток, УЗО — на утечку. Опасное напряжение видит только реле напряжения.'},
{t:'prot',q:'Куда подключают ноль линии, которую защищает дифавтомат?',a:['К нижней клемме N этого дифавтомата','К общей шине N после УЗО','К шине PE','К нулю счётчика'],c:0,e:'Фаза и ноль линии должны идти через один дифавтомат. Если ноль уйдёт на общую шину, токи не совпадут и аппарат сразу отключится.'},
{t:'prot',q:'Почему УЗИП подключают параллельно, а не в разрыв провода?',a:['Он уводит импульс в PE, а рабочий ток через него не идёт','Так дешевле кабель','Он ограничивает ток нагрузки','Он заменяет вводной автомат'],c:0,e:'При 230 В УЗИП почти не проводит ток. При импульсе он открывается за доли микросекунды и отводит его в PE.'}
);
"""
