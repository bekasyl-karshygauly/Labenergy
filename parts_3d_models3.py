# -*- coding: utf-8 -*-
"""
3D models — part 3: household / installation apparatus.
RCD (УЗО), thermal overload relay, wall socket with PE, rocker switch,
WAGO lever clamp, energy meter, plus simple props (human, NC button, mains).
Registered in MODEL_EXTRA and picked up by buildProcedural3DModel().
"""

MODELS3_JS = r"""
/* ===================================================================== */
/* 20. RCD (УЗО) 2P 25 A / 30 mA                                           */
/* ===================================================================== */
function createRCDModel(o){
  const M=ensureM3D(),g=mkModel('rcd',[0.85,0.3,0.8]);
  const caseL=mLayer(g,'case',true),terms=mLayer(g,'terminals'),tor=mLayer(g,'toroid'),rel=mLayer(g,'relay'),test=mLayer(g,'test'),cont=mLayer(g,'contacts'),lev=mLayer(g,'lever');
  caseL.add(tag(at(mRBox(3.6,5.4,2.7,0.16,M.plastics.whiteDIN),0,0,-0.75),'Корпус УЗО (2 модуля)','case'));
  caseL.add(tag(at(mRBox(3.6,2.6,1.5,0.16,M.plastics.whiteDIN),0,0,1.35),'Корпус УЗО (2 модуля)','case'));
  caseL.add(at(mLabel('УЗО  25 A\nIΔn 30 mA',1.7,0.75,{fg:'#0f172a',weight:800}),-0.75,-0.85,2.105));
  caseL.add(at(mLabel('тип AC  ~230 В',1.6,0.3,{fg:'#475569',weight:600}),0.85,-1.05,2.105));
  caseL.add(tag(at(mBox(3.4,0.5,0.25,M.plastics.greyDIN),0,-0.6,-2.05),'Защёлка DIN-рейки','case'));
  const flagMat=new THREE.MeshStandardMaterial({color:0xdc2626,roughness:0.4});
  caseL.add(at(mBox(0.5,0.25,0.02,flagMat),-0.75,1.02,2.11));
  // terminals: L and N top (from the line) and bottom (to the load)
  [[-0.9,'L'],[0.9,'N']].forEach(([x,t])=>[2.15,-2.15].forEach(y=>{
    terms.add(tag(at(mBox(0.85,0.55,0.9,M.metals.brass),x,y,-0.1),'Клемма '+t+(y>0?' (вход сети)':' (выход к нагрузке)'),'terminals'));
    terms.add(tag(at(mScrew(0.27,M.metals.nickel,'cross'),x,y,0.63,Math.PI/2),'Винт клеммы '+t,'terminals'));
    terms.add(at(mLabel(t,0.4,0.36,{fg:t==='N'?'#1d4ed8':'#92400e'}),x+0.5,y*0.79,0.615));
  }));
  // differential current transformer: both conductors pass through one ferrite ring
  const ring=at(mTor(0.78,0.22,M.plastics.ferriteCore,18,48),0,0.45,-0.9,Math.PI/2);tor.add(tag(ring,'Дифференциальный трансформатор (ферритовое кольцо)','toroid'));
  const sec=[];for(let i=0;i<=240;i++){const t=i/240,ph=-0.5+t*1.0,th=t*14*Math.PI*2;sec.push(V3((0.78+0.29*Math.cos(th))*Math.cos(ph+Math.PI),0.45+0.29*Math.sin(th),-0.9+(0.78+0.29*Math.cos(th))*Math.sin(ph+Math.PI)));}
  tor.add(tag(mTube(sec,0.028,M.metals.enamel,360,5),'Вторичная обмотка (сигнал утечки)','toroid'));
  const lPath=[[-0.9,2.0,-0.1],[-0.25,1.5,-0.9],[-0.25,0.45,-0.9],[-0.25,-0.6,-0.9],[-0.3,-1.1,-0.9]];
  const nPath=[[0.9,2.0,-0.1],[0.25,1.5,-0.9],[0.25,0.45,-0.9],[0.25,-0.6,-0.9],[0.3,-1.1,-0.9]];
  tor.add(tag(mTube(lPath,0.09,M.metals.copper,30,8),'Проводник L через кольцо','toroid'));
  tor.add(tag(mTube(nPath,0.09,M.metals.shinyCopper,30,8),'Проводник N через кольцо (ток в обратную сторону)','toroid'));
  tor.add(tag(mTube([[-0.3,-1.45,-0.9],[-0.6,-1.9,-0.5],[-0.9,-2.0,-0.1]],0.09,M.metals.copper,16,8),'Проводник L','toroid'));
  tor.add(tag(mTube([[0.3,-1.45,-0.9],[0.6,-1.9,-0.5],[0.9,-2.0,-0.1]],0.09,M.metals.shinyCopper,16,8),'Проводник N','toroid'));
  // polarized trip relay fed by the secondary
  rel.add(tag(at(mRBox(0.9,0.7,0.7,0.08,M.plastics.carbonBlack),1.15,0.45,-0.55),'Поляризованное реле (магнитоэлектрический расцепитель)','relay'));
  const plunger=at(mCyl(0.08,0.08,0.7,M.metals.steel,12),1.15,-0.1,-0.55);rel.add(tag(plunger,'Шток расцепителя','relay'));
  rel.add(tag(mTube([[0.95,0.6,-1.0],[1.0,0.7,-0.8],[1.15,0.65,-0.6]],0.025,M.metals.enamel,12,5),'Провод от вторичной обмотки','relay'));
  // test circuit: button + resistor making an artificial leak
  const tb=new THREE.Group();test.add(tb);
  tb.add(tag(at(mCyl(0.22,0.22,0.3,M.plastics.greyPlastic,20),1.1,0.15,2.15,Math.PI/2),'Кнопка «Т» — тест УЗО','test','press:test'));
  tb.add(at(mLabel('T',0.3,0.3,{fg:'#fff'}),1.1,0.15,2.31));
  test.add(tag(at(mCyl(0.11,0.11,0.6,M.plastics.ceramicBeige,14),1.1,0.0,0.6,0,0,Math.PI/2),'Тестовый резистор (искусственная утечка)','test'));
  test.add(tag(mTube([[0.8,0.0,0.6],[0.3,0.3,-0.3],[-0.25,1.0,-0.9]],0.02,M.metals.tin,16,5),'Тестовая цепь','test'));
  // main contacts for L and N
  const arms=[-0.3,0.3].map(x=>{const a=new THREE.Group();a.position.set(x,-1.1,-0.4);cont.add(a);
    a.add(tag(at(mBox(0.16,0.12,0.9,M.metals.copper),0,0,-0.45),'Подвижный контакт '+(x<0?'L':'N'),'contacts'));
    a.add(tag(at(mCyl(0.1,0.1,0.06,M.metals.silver,14),0,-0.07,-0.85),'Серебряная напайка','contacts'));return a;});
  // lever
  const lv=new THREE.Group();lv.position.set(-0.75,0.15,1.75);lev.add(lv);
  lv.add(tag(at(mRBox(1.3,0.42,1.25,0.12,M.plastics.blueTerminal),0,0,0.62),'Рычаг взвода УЗО','lever','toggle'));
  mAnchor(g,'toroid',0.75,0.45,-0.4);mAnchor(g,'relay',1.6,0.45,-0.4);mAnchor(g,'test',1.1,0.15,2.3);mAnchor(g,'contacts',0.45,-1.15,-0.6);
  mAnchor(g,'terminals',-0.9,2.15,0.75);mAnchor(g,'lever',0,0,1.25,lv);mAnchor(g,'case',1.8,0.6,1.3);
  mAnchor(g,'t1',-0.9,2.75,-0.1);mAnchor(g,'t2',-0.9,-2.75,-0.1);mAnchor(g,'nIn',0.9,2.75,-0.1);mAnchor(g,'nOut',0.9,-2.75,-0.1);
  g.userData.path=[V3(-0.9,2.75,-0.1)].concat(lPath.map(toV3)).concat([V3(-0.3,-1.45,-0.9),V3(-0.9,-2.0,-0.1),V3(-0.9,-2.75,-0.1)]);
  g.userData.state.on=true;
  g.userData.anims.push((dt,t,st)=>{
    const on=st.on!==false&&!st.tripped;
    lv.rotation.x=approach(lv.rotation.x,on?-0.5:0.45,dt,on?8:16);
    arms.forEach(a=>a.rotation.x=approach(a.rotation.x,on?0.12:-0.35,dt,on?8:20));
    plunger.position.y=approach(plunger.position.y,st.tripped?-0.35:-0.1,dt,20);
    tb.position.z=approach(tb.position.z,st.pressed?-0.15:0,dt,20);
    flagMat.color.setHex(on?0xdc2626:0x16a34a);
  });
  return g;
}

/* ===================================================================== */
/* 21. THERMAL OVERLOAD RELAY (fits under the contactor)                   */
/* ===================================================================== */
function createThermalModel(o){
  const M=ensureM3D(),g=mkModel('thermal',[0.6,0.4,1]);
  const caseL=mLayer(g,'case',true),bim=mLayer(g,'bimetal'),cont=mLayer(g,'contacts'),dial=mLayer(g,'dial'),terms=mLayer(g,'terminals');
  caseL.add(tag(at(mRBox(4.4,3.0,3.6,0.2,M.plastics.greyDIN),0,0,0),'Корпус теплового реле','case'));
  caseL.add(at(mLabel('KK  РТ  2,5–4 A\n95 NC 96   97 NO 98',2.4,0.6,{fg:'#0f172a',weight:700}),-0.7,0.95,1.805));
  // pins that plug straight into the contactor's 2T1-4T2-6T3
  [-1.4,0,1.4].forEach((x,i)=>terms.add(tag(mTube([[x,1.2,-0.6],[x,1.9,-0.6],[x,2.3,-0.3],[x,2.6,-0.3]],0.1,M.metals.copper,16,8),'Штырь к пускателю '+['2T1','4T2','6T3'][i],'terminals')));
  [-1.4,0,1.4].forEach((x,i)=>{
    terms.add(tag(at(mScrew(0.24,M.metals.nickel,'cross'),x,-1.0,1.82,Math.PI/2),'Клемма к двигателю '+['2T1','4T2','6T3'][i],'terminals'));
    terms.add(at(mLabel(['2T1','4T2','6T3'][i],0.7,0.26,{fg:'#0f172a'}),x,-1.42,1.805));
  });
  // heaters + bimetal strips + trip slider
  const strips=[];
  [-1.4,0,1.4].forEach(x=>{
    bim.add(tag(mTube([[x,1.2,-0.6],[x-0.25,0.9,-0.6],[x+0.25,0.6,-0.6],[x-0.25,0.3,-0.6],[x+0.25,0.0,-0.6],[x,-0.3,-0.6],[x,-0.8,0.6],[x,-1.0,1.6]],0.06,M.metals.shinyCopper,40,6),'Нагреватель (ток двигателя)','bimetal'));
    const p=new THREE.Group();p.position.set(x+0.45,-0.6,-0.6);bim.add(p);
    p.add(tag(at(mBox(0.06,1.6,0.4,M.metals.copper),0.035,0.8,0),'Биметаллическая пластина','bimetal'));
    p.add(tag(at(mBox(0.06,1.6,0.4,M.metals.steel),-0.035,0.8,0),'Биметаллическая пластина','bimetal'));
    strips.push(p);
  });
  const slider=at(mBox(3.6,0.18,0.3,M.plastics.carbonBlack),0.3,0.85,-0.6);bim.add(tag(slider,'Рейка расцепления','bimetal'));
  // NC 95–96 contact
  const bridge=at(mBox(0.9,0.1,0.3,M.metals.copper),1.3,-0.2,0.9);cont.add(tag(bridge,'Мостик контакта 95–96 (NC)','contacts'));
  [0.95,1.65].forEach((x,i)=>{
    cont.add(tag(at(mCyl(0.09,0.09,0.06,M.metals.silver,12),x,-0.12,0.9),'Контакт '+(i?'96':'95'),'contacts'));
    cont.add(tag(mTube([[x,-0.1,0.9],[x,0.4,1.2],[x,0.6,1.8]],0.05,M.metals.copper,14,6),'Вывод контакта '+(i?'96':'95'),'contacts'));
    cont.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),x,0.55,1.82,Math.PI/2),'Клемма '+(i?'96':'95'),'contacts'));
  });
  // setting dial + reset + trip indicator
  const knob=at(mCyl(0.45,0.5,0.3,M.plastics.carbonBlack,32),-1.2,-0.05,1.9,Math.PI/2);dial.add(tag(knob,'Регулятор уставки тока','dial'));
  dial.add(at(mBox(0.06,0.35,0.02,M.plastics.pureWhite),-1.2,0.12,2.06));
  dial.add(at(mLabel('2,5   3   3,5   4',1.5,0.24,{fg:'#334155'}),-1.2,0.6,1.805));
  const rb=new THREE.Group();dial.add(rb);
  rb.add(tag(at(mCyl(0.28,0.28,0.3,M.plastics.blueTerminal,20),0.3,-0.25,1.9,Math.PI/2),'Кнопка Reset (сброс)','reset','press:reset'));
  rb.add(at(mLabel('R',0.3,0.3,{fg:'#fff'}),0.3,-0.25,2.06));
  const ind=new THREE.MeshStandardMaterial({color:0x16a34a,roughness:0.4});
  dial.add(at(mBox(0.45,0.25,0.02,ind),1.6,0.2,1.81));
  mAnchor(g,'bimetal',-0.95,0.2,-0.3);mAnchor(g,'contacts',1.3,-0.1,1.0);mAnchor(g,'dial',-1.2,-0.05,2.05);mAnchor(g,'reset',0.3,-0.25,2.05,rb);
  mAnchor(g,'terminals',0,2.3,-0.3);mAnchor(g,'case',2.2,1.0,1.4);
  mAnchor(g,'t1',-1.4,2.6,-0.3);mAnchor(g,'t2',-1.4,-1.0,2.0);mAnchor(g,'nc95',0.95,0.55,2.0);mAnchor(g,'nc96',1.65,0.55,2.0);
  g.userData.path=[V3(-1.4,2.6,-0.3),V3(-1.4,1.9,-0.6),V3(-1.4,1.2,-0.6),V3(-1.65,0.9,-0.6),V3(-1.15,0.6,-0.6),V3(-1.65,0.3,-0.6),V3(-1.15,0,-0.6),V3(-1.4,-0.3,-0.6),V3(-1.4,-0.8,0.6),V3(-1.4,-1.0,2.0)];
  g.userData.anims.push((dt,t,st)=>{
    const h=st.tripped?1:Math.min(1,st.heat||0);
    strips.forEach(s=>s.rotation.z=approach(s.rotation.z,-h*0.28,dt,4));
    slider.position.x=approach(slider.position.x,0.3+(st.tripped?0.35:h*0.25),dt,6);
    bridge.position.y=approach(bridge.position.y,st.tripped?-0.5:-0.2,dt,12);
    rb.position.z=approach(rb.position.z,st.pressed?-0.15:0,dt,20);
    ind.color.setHex(st.tripped?0xf97316:0x16a34a);
    knob.rotation.y=approach(knob.rotation.y,(st.Iset>5?-1.2:0),dt,6);
  });
  return g;
}

/* ===================================================================== */
/* 22. WALL SOCKET with PE in a mounting box                               */
/* ===================================================================== */
function createSocketModel(o){
  const M=ensureM3D(),g=mkModel('socket',[0.55,0.3,1]);
  const cover=mLayer(g,'cover',true),contacts=mLayer(g,'contacts'),pe=mLayer(g,'pe'),box=mLayer(g,'box',true),wires=mLayer(g,'wires');
  const orange=new THREE.MeshStandardMaterial({color:0xea7a1a,roughness:0.6});
  box.add(tag(at(mCyl(1.75,1.75,1.4,orange,40,true),0,0,-0.95,Math.PI/2),'Подрозетник (монтажная коробка)','box'));
  box.add(tag(at(mCyl(1.75,1.75,0.06,orange,40),0,0,-1.65,Math.PI/2),'Подрозетник (монтажная коробка)','box'));
  // mechanism base, brass sleeves, PE strip
  contacts.add(tag(at(mCyl(1.45,1.45,0.45,M.plastics.ceramicBeige,40),0,0,-0.15,Math.PI/2),'Основание механизма (керамика)','contacts'));
  contacts.add(tag(at(mBox(3.4,0.35,0.06,M.metals.zinc),0,0,0.12),'Монтажная пластина с распорными лапками','contacts'));
  [-1,1].forEach(s=>{
    contacts.add(tag(at(mCyl(0.24,0.24,0.55,M.metals.brass,18),s*0.7,0,0.12,Math.PI/2),s<0?'Гнездо L (латунь)':'Гнездо N (латунь)','contacts'));
    contacts.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),s*1.05,-0.75,-0.1,Math.PI/2),s<0?'Клемма L':'Клемма N','contacts'));
    contacts.add(tag(at(mBox(0.12,1.6,0.08,M.metals.zinc),s*1.5,0,0.12),'Распорная лапка','contacts'));
  });
  pe.add(tag(mTube([[0,1.25,0.45],[0,1.25,0.05],[0,0.6,-0.1],[0,-0.6,-0.1],[0,-1.25,0.05],[0,-1.25,0.45]],0.07,M.metals.steel,40,6),'Заземляющая скоба PE','pe'));
  [1,-1].forEach(s=>pe.add(tag(at(mBox(0.5,0.12,0.4,M.metals.steel),0,s*1.18,0.45),'Заземляющий «усик» PE','pe')));
  pe.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),0,-0.55,0.0,Math.PI/2),'Клемма PE','pe'));
  // cover plate
  const wMat=M.plastics.pureWhite;
  cover.add(tag(at(mRBox(3.7,3.7,0.25,0.4,wMat),0,0,0.55),'Рамка розетки','cover'));
  cover.add(tag(at(mCyl(1.3,1.3,0.12,new THREE.MeshStandardMaterial({color:0xe5e7eb,roughness:0.5}),40),0,0,0.72,Math.PI/2),'Лицевая панель','cover'));
  [-1,1].forEach(s=>cover.add(at(mCyl(0.22,0.22,0.02,M.plastics.carbonBlack,18),s*0.7,0,0.785,Math.PI/2)));
  // wires from the wall
  wires.add(tag(mTube([[-1.05,-0.75,-0.05],[-1.0,-1.0,-0.8],[-0.6,-1.2,-1.4],[-0.4,-1.5,-2.4]],0.1,wireMat(0x8b5a2b),30,8),'Провод L (коричневый)','wires'));
  wires.add(tag(mTube([[1.05,-0.75,-0.05],[1.0,-1.0,-0.8],[0.6,-1.2,-1.4],[0.4,-1.5,-2.4]],0.1,wireMat(0x2563eb),30,8),'Провод N (синий)','wires'));
  wires.add(tag(mTube([[0,-0.55,0.0],[0,-0.9,-0.8],[0,-1.25,-1.4],[0,-1.55,-2.4]],0.1,peStripeMat(),30,8),'Провод PE (жёлто-зелёный)','wires'));
  // appliance plug (shown in the practice bench)
  const plug=new THREE.Group();plug.visible=false;g.add(plug);
  plug.add(tag(at(mCyl(1.05,0.9,1.0,M.plastics.carbonBlack,32),0,0,1.45,Math.PI/2),'Вилка прибора','contacts'));
  plug.add(tag(mTube([[0,-0.2,1.95],[0,-0.8,2.6],[0.6,-1.9,3.0]],0.14,M.plastics.carbonBlack,20,8),'Шнур прибора','contacts'));
  const spark=mSph(0.3,new THREE.MeshBasicMaterial({color:0xfde047,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));spark.position.set(0,1.2,0.7);g.add(spark);
  mAnchor(g,'contacts',-0.7,0,0.4);mAnchor(g,'pe',0,1.2,0.6);mAnchor(g,'wires',-0.5,-1.3,-1.6);mAnchor(g,'box',1.6,0.6,-0.9);mAnchor(g,'cover',1.6,1.6,0.7);
  mAnchor(g,'t1',-0.4,-1.5,-2.4);mAnchor(g,'t2',0.4,-1.5,-2.4);mAnchor(g,'pe_in',0,-1.55,-2.4);mAnchor(g,'plugL',0.6,-1.9,3.0);mAnchor(g,'plugN',0.6,-1.9,3.0);
  g.userData.path=[V3(-0.4,-1.5,-2.4),V3(-0.6,-1.2,-1.4),V3(-1.05,-0.75,-0.05),V3(-0.7,0,0.12),V3(-0.7,0,0.6)];
  g.userData.anims.push((dt,t,st)=>{
    plug.visible=!!st.plug;
    spark.material.opacity=st.fault?0.4+0.5*Math.random():Math.max(0,spark.material.opacity-dt*3);
  });
  return g;
}

/* ===================================================================== */
/* 23. ROCKER LIGHT SWITCH                                                 */
/* ===================================================================== */
function createWallSwitchModel(o){
  const M=ensureM3D(),g=mkModel('wallswitch',[0.6,0.3,1]);
  const cover=mLayer(g,'cover',true),key=mLayer(g,'key'),mech=mLayer(g,'mechanism'),terms=mLayer(g,'terminals'),box=mLayer(g,'box',true);
  const orange=new THREE.MeshStandardMaterial({color:0xea7a1a,roughness:0.6});
  box.add(tag(at(mCyl(1.75,1.75,1.4,orange,40,true),0,0,-0.95,Math.PI/2),'Подрозетник','box'));
  mech.add(tag(at(mRBox(2.6,2.6,0.5,0.2,M.plastics.ceramicBeige),0,0,-0.15),'Основание механизма','mechanism'));
  mech.add(tag(at(mBox(3.4,0.35,0.06,M.metals.zinc),0,0,0.12),'Монтажная пластина с лапками','mechanism'));
  // contact system: fixed contact + moving contact on a rocker
  mech.add(tag(at(mBox(0.5,0.12,0.35,M.metals.copper),0.6,0.55,0.15),'Неподвижный контакт','mechanism'));
  mech.add(tag(at(mCyl(0.1,0.1,0.06,M.metals.silver,12),0.6,0.48,0.15),'Серебряная напайка','mechanism'));
  const rocker=new THREE.Group();rocker.position.set(-0.4,-0.2,0.15);mech.add(rocker);
  rocker.add(tag(at(mBox(1.15,0.1,0.3,M.metals.copper),0.55,0,0),'Подвижный контакт на коромысле','mechanism'));
  rocker.add(tag(at(mCyl(0.1,0.1,0.06,M.metals.silver,12),1.05,0.07,0),'Серебряная напайка','mechanism'));
  mech.add(tag(at(mHelix(0.1,0.5,6,0.025,M.metals.steel,'y'),-0.6,0.15,0.15),'Пружина быстрого переключения','mechanism'));
  [[-1.05,'L (вход)',0x8b5a2b],[1.05,'выход на лампу',0x8b5a2b]].forEach(([x,nm,c])=>{
    terms.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),x,-0.9,-0.1,Math.PI/2),'Клемма '+nm,'terminals'));
    terms.add(tag(mTube([[x,-0.9,-0.1],[x*0.95,-1.1,-0.8],[x*0.5,-1.3,-1.4],[x*0.4,-1.5,-2.4]],0.1,wireMat(c),30,8),'Провод '+nm,'terminals'));
  });
  cover.add(tag(at(mRBox(3.7,3.7,0.25,0.4,M.plastics.pureWhite),0,0,0.55),'Рамка','cover'));
  const kp=new THREE.Group();kp.position.set(0,0,0.7);key.add(kp);
  kp.add(tag(at(mRBox(2.3,2.6,0.3,0.25,new THREE.MeshStandardMaterial({color:0xf3f4f6,roughness:0.35})),0,0,0.15),'Клавиша выключателя','key','toggle'));
  mAnchor(g,'key',0,0.9,0.5,kp);mAnchor(g,'mechanism',0.55,0.5,0.3);mAnchor(g,'terminals',-1.05,-0.9,0.1);mAnchor(g,'box',1.6,0.6,-0.9);mAnchor(g,'cover',1.6,1.6,0.7);
  mAnchor(g,'t1',-0.42,-1.5,-2.4);mAnchor(g,'t2',0.42,-1.5,-2.4);
  g.userData.path=[V3(-0.42,-1.5,-2.4),V3(-1.0,-1.1,-0.8),V3(-1.05,-0.9,-0.1),V3(-0.4,-0.2,0.15),V3(0.6,0.5,0.15),V3(1.05,-0.9,-0.1),V3(1.0,-1.1,-0.8),V3(0.42,-1.5,-2.4)];
  g.userData.anims.push((dt,t,st)=>{
    kp.rotation.x=approach(kp.rotation.x,st.on?-0.16:0.16,dt,14);
    rocker.rotation.z=approach(rocker.rotation.z,st.on?0.62:0.1,dt,st.on?18:14);
  });
  return g;
}

/* ===================================================================== */
/* 24. WAGO 221-413 lever clamp (3 wires)                                  */
/* ===================================================================== */
function createWagoModel(o){
  const M=ensureM3D(),g=mkModel('wago',[0.6,0.6,1]);
  const body=mLayer(g,'body',true),lev=mLayer(g,'levers'),clamp=mLayer(g,'clamp'),bus=mLayer(g,'bus'),wires=mLayer(g,'wires');
  body.add(tag(at(mRBox(3.0,1.5,2.6,0.15,M.glass.clearCase),0,0,0),'Прозрачный корпус','body'));
  body.add(at(mLabel('11 мм',0.8,0.3,{fg:'#475569'}),1.51,-0.2,0.6,0,Math.PI/2));
  bus.add(tag(at(mBox(2.6,0.1,0.5,M.metals.tin),0,-0.45,-0.4),'Лужёная медная шина (32 А)','bus'));
  const levers=[],xs=[-0.9,0,0.9];
  xs.forEach((x,i)=>{
    clamp.add(tag(at(mBox(0.62,0.08,0.9,M.metals.steel),x,0.05,-0.35,0.55),'Пружинный зажим (нержавеющая сталь)','clamp'));
    clamp.add(tag(at(mBox(0.62,0.6,0.08,M.metals.steel),x,-0.15,-0.8),'Пружинный зажим (нержавеющая сталь)','clamp'));
    const p=new THREE.Group();p.position.set(x,0.75,-1.1);lev.add(p);
    p.add(tag(at(mRBox(0.62,0.22,2.3,0.08,new THREE.MeshStandardMaterial({color:0xf97316,roughness:0.45})),0,0.05,1.1),'Оранжевый рычажок','levers','toggle'));
    levers.push(p);
    // wire: insulation stops at the housing, 11 mm of bare copper inside
    wires.add(tag(mTube([[x,-0.3,1.3],[x,-0.3,2.4],[x,-0.6,3.6],[x,-1.3,4.6]],0.2,wireMat(i===1?0x2563eb:0x8b5a2b),30,10),'Провод в изоляции','wires'));
    wires.add(tag(at(mCyl(0.13,0.13,1.6,M.metals.copper,14),x,-0.3,0.5,Math.PI/2),'Зачищенная жила (11 мм)','wires'));
  });
  mAnchor(g,'levers',0,0.95,0.3);mAnchor(g,'clamp',0.9,0.05,-0.3);mAnchor(g,'bus',-0.9,-0.45,-0.2);mAnchor(g,'wires',0,-0.3,1.1);mAnchor(g,'body',1.5,0.75,1.3);
  mAnchor(g,'t1',-0.9,-1.3,4.6);mAnchor(g,'t2',0.9,-1.3,4.6);mAnchor(g,'t3',0,-1.3,4.6);
  g.userData.path=[V3(-0.9,-1.3,4.6),V3(-0.9,-0.3,1.3),V3(-0.9,-0.3,-0.3),V3(-0.9,-0.45,-0.4),V3(0.9,-0.45,-0.4),V3(0.9,-0.3,-0.3),V3(0.9,-0.3,1.3),V3(0.9,-1.3,4.6)];
  g.userData.anims.push((dt,t,st)=>{levers.forEach(p=>p.rotation.x=approach(p.rotation.x,st.open?-0.9:0,dt,10));});
  return g;
}

/* ===================================================================== */
/* 25. SINGLE-PHASE ENERGY METER                                           */
/* ===================================================================== */
function createMeterBoxModel(o){
  const M=ensureM3D(),g=mkModel('meter',[0.4,0.25,1]);
  const caseL=mLayer(g,'case',true),disp=mLayer(g,'display'),board=mLayer(g,'board'),shunt=mLayer(g,'shunt'),terms=mLayer(g,'terminals');
  caseL.add(tag(at(mRBox(4.2,4.2,2.0,0.25,M.plastics.greyPlastic),0,0.5,0),'Корпус счётчика','case'));
  caseL.add(tag(at(mRBox(4.2,1.3,2.2,0.15,M.plastics.darkCase),0,-2.25,0.05),'Крышка клеммной колодки','case'));
  caseL.add(at(mLabel('~230 В  5(60) А  50 Гц\n1600 имп/кВт·ч   класс 1',3.2,0.6,{fg:'#e2e8f0',weight:600}),0,1.95,1.005));
  const seal=at(mCyl(0.16,0.16,0.12,M.metals.lead,16),1.7,-2.25,1.18,Math.PI/2);caseL.add(tag(seal,'Пломба энергоснабжающей организации','terminals'));
  const lcd=canvasTex(320,96,()=>{});
  const lcdMesh=at(new THREE.Mesh(new THREE.PlaneGeometry(2.6,0.78),new THREE.MeshBasicMaterial({map:lcd})),0,0.9,1.01);disp.add(tag(lcdMesh,'Дисплей: показания в кВт·ч','display'));
  const ledMat=new THREE.MeshBasicMaterial({color:0x330000});
  disp.add(tag(at(mCyl(0.1,0.1,0.05,ledMat,14),-1.2,0.0,1.02,Math.PI/2),'Импульсный светодиод (1600 вспышек на 1 кВт·ч)','display'));
  board.add(tag(at(mBox(3.4,3.0,0.08,M.plastics.pcb),0,0.6,0.3),'Измерительная плата','board'));
  board.add(tag(at(mBox(0.6,0.6,0.12,M.plastics.carbonBlack),0.6,0.4,0.38),'Микросхема-измеритель мощности','board'));
  board.add(tag(at(mBox(0.9,0.7,0.5,new THREE.MeshStandardMaterial({color:0xfacc15,roughness:0.6})),-0.9,0.0,0.0),'Блок питания платы','board'));
  shunt.add(tag(at(mBox(1.6,0.12,0.45,new THREE.MeshStandardMaterial({color:0x9ca3af,metalness:0.9,roughness:0.35})),-0.6,-1.2,-0.3),'Токовый шунт (манганин)','shunt'));
  shunt.add(tag(mTube([[-1.4,-1.2,-0.3],[-1.55,-1.9,-0.1],[-1.55,-2.3,0.2]],0.08,M.metals.copper,16,6),'Шина фазы','shunt'));
  shunt.add(tag(mTube([[0.2,-1.2,-0.3],[-0.5,-1.9,-0.1],[-0.5,-2.3,0.2]],0.08,M.metals.copper,16,6),'Шина фазы','shunt'));
  [['1','L вход',-1.55],['3','L выход',-0.5],['4','N вход',0.5],['6','N выход',1.55]].forEach(([n,nm,x])=>{
    terms.add(tag(at(mBox(0.55,0.5,0.7,M.metals.brass),x,-2.3,0.3),'Клемма '+n+' — '+nm,'terminals'));
    terms.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),x,-2.3,0.68,Math.PI/2),'Клемма '+n+' — '+nm,'terminals'));
    terms.add(at(mLabel(n,0.3,0.3,{fg:'#fff'}),x,-1.85,1.16));
  });
  mAnchor(g,'display',0.9,0.9,1.05);mAnchor(g,'board',0.6,0.4,0.5,null,[0.8,0.3,0.9]);mAnchor(g,'shunt',-0.6,-1.15,-0.05,null,[0.9,0.4,0.8]);mAnchor(g,'terminals',-1.55,-2.3,0.85);mAnchor(g,'case',2.1,2.4,1.0);
  mAnchor(g,'t1',-1.55,-2.9,0.3);mAnchor(g,'t2',-0.5,-2.9,0.3);
  g.userData.path=[V3(-1.55,-2.9,0.3),V3(-1.55,-2.3,0.2),V3(-1.55,-1.9,-0.1),V3(-1.4,-1.2,-0.3),V3(0.2,-1.2,-0.3),V3(-0.5,-1.9,-0.1),V3(-0.5,-2.3,0.2),V3(-0.5,-2.9,0.3)];
  let kwh=1234.5,blink=0,last='';
  g.userData.anims.push((dt,t,st)=>{
    const P=Math.max(0,st.power||0);kwh+=P*dt/3600/1000*60; // sped up ×60 so it visibly counts
    blink+=dt*P/1000*1600/3600*30;const on=(blink%1)<0.2&&P>0;ledMat.color.setHex(on?0xff2222:0x330000);
    const txt=kwh.toFixed(1);if(txt!==last||dt>1){last=txt;const x=lcd.userData.ctx;x.fillStyle='#b9c7a6';x.fillRect(0,0,320,96);x.fillStyle='#1f2a16';x.font='bold 52px "Courier New",monospace';x.textAlign='right';x.textBaseline='middle';x.fillText(txt.padStart(7,'0'),262,52);x.font='bold 22px Arial';x.fillText('kWh',314,60);lcd.needsUpdate=true;}
  });
  return g;
}

/* ===================================================================== */
/* props used on the 3D workbench                                          */
/* ===================================================================== */
function createHumanModel(o){
  const M=ensureM3D(),g=mkModel('human');
  const skin=new THREE.MeshStandardMaterial({color:0xd6a27c,roughness:0.7}),cloth=new THREE.MeshStandardMaterial({color:0x334155,roughness:0.8});
  g.add(tag(at(mSph(0.45,skin),0,4.6,0),'Человек','human'));
  g.add(tag(at(mCyl(0.55,0.5,1.8,cloth,20),0,3.2,0),'Человек','human'));
  [-0.3,0.3].forEach(x=>g.add(tag(at(mCyl(0.2,0.18,2.1,cloth,12),x,1.15,0),'Человек','human')));
  g.add(tag(mTube([[-0.55,3.9,0],[-1.2,3.7,0.4],[-1.9,3.6,0.9]],0.16,skin,16,8),'Рука касается провода','human'));
  g.add(tag(mTube([[0.55,3.9,0],[0.8,3.1,0.1],[0.85,2.4,0.1]],0.16,skin,16,8),'Человек','human'));
  mAnchor(g,'t1',-1.9,3.6,0.9);mAnchor(g,'t2',0,0.1,0);
  return g;
}

const MODEL_EXTRA={
  rcd:createRCDModel,thermal:createThermalModel,socket:createSocketModel,wallswitch:createWallSwitchModel,
  wago:createWagoModel,switch2:createWallSwitchModel,meter:createMeterBoxModel,human:createHumanModel,
  button_nc:o=>createButtonModel(Object.assign({},o,{color:'red',nc:true})),
  mains:o=>createMainsBlockModel('~230 В  50 Гц')
};
"""
