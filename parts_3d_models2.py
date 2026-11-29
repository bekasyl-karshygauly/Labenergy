# -*- coding: utf-8 -*-
"""
Detailed procedural 3D models — part 2: switching & protection gear, machines,
instruments, grounding, practice-bench props and the master dispatcher.
"""

MODELS2_JS = r"""
/* ===================================================================== */
/* 11. MODULAR CIRCUIT BREAKER 1P C16 (side cut-away)                      */
/* ===================================================================== */
function createBreakerModel(o){
  const M=ensureM3D(),g=mkModel('breaker',[1,0.3,0.55]);
  const caseL=mLayer(g,'case',true),leverL=mLayer(g,'lever'),arc=mLayer(g,'arc_chute'),bim=mLayer(g,'bimetal'),sol=mLayer(g,'solenoid'),terms=mLayer(g,'terminals');
  const mech=new THREE.Group();g.add(mech);
  // housing
  caseL.add(tag(at(mRBox(1.8,5.4,2.7,0.16,M.plastics.whiteDIN),0,0,-0.75),'Корпус из термостойкого пластика','case'));
  caseL.add(tag(at(mRBox(1.8,2.6,1.5,0.16,M.plastics.whiteDIN),0,0,1.35),'Корпус из термостойкого пластика','case'));
  caseL.add(tag(at(mBox(1.7,0.5,0.25,M.plastics.greyDIN),0,-0.6,-2.05),'Защёлка DIN-рейки','case'));
  caseL.add(at(mLabel('C16',1.2,0.5,{fg:'#0f172a'}),0,-0.75,2.105));
  caseL.add(at(mLabel('~230/400V\n4500  ③',1.4,0.5,{fg:'#334155',weight:600}),0,-1.15,2.105));
  [[2.72,'1'],[-2.72,'2']].forEach(([y,t])=>caseL.add(at(mLabel(t,0.4,0.4,{fg:'#0f172a'}),0.55,y*0.79,0.615)));
  [2.71,-2.71].forEach(y=>caseL.add(at(mBox(0.95,0.02,0.85,M.plastics.carbonBlack),0,y,-0.1)));
  const flagMat=new THREE.MeshStandardMaterial({color:0xdc2626,roughness:0.4,emissive:0x330000});
  caseL.add(at(mBox(0.5,0.28,0.02,flagMat),0,1.02,2.11));
  // terminals: brass lift cages + screws on the front steps
  [2.15,-2.15].forEach((y,i)=>{
    terms.add(tag(at(mBox(0.9,0.55,0.9,M.metals.brass),0,y,-0.1),'Лифтовая клемма (латунь)','terminals'));
    terms.add(tag(at(mScrew(0.28,M.metals.nickel,'cross'),0,y,0.63,Math.PI/2),'Винт клеммы M5','terminals'));
    terms.add(tag(at(mCyl(0.08,0.08,0.6,M.metals.steel,10),0,y,0.3,Math.PI/2),'Винт клеммы M5','terminals'));
  });
  // electromagnetic trip: bobbin, coil, plunger
  sol.add(tag(at(mCyl(0.36,0.36,0.95,M.plastics.bobbin,24),0,1.25,-0.75),'Каркас катушки','solenoid'));
  const coil=mHelix(0.43,0.85,9,0.055,M.metals.shinyCopper,'y');coil.position.set(0,1.25,-0.75);sol.add(tag(coil,'Катушка электромагнитного расцепителя','solenoid'));
  const plunger=at(mCyl(0.15,0.15,1.2,M.metals.steel,16),0,1.3,-0.75);sol.add(tag(plunger,'Сердечник-боёк','solenoid'));
  sol.add(tag(mTube([[0,2.0,-0.1],[0,1.9,-0.5],[0,1.7,-0.75]],0.06,M.metals.copper,16,6),'Вывод катушки','solenoid'));
  // fixed contact + arc runner
  mech.add(tag(mTube([[0,0.8,-0.75],[0,0.72,-1.05],[0,0.7,-1.35]],0.07,M.metals.copper,16,6),'Неподвижный контакт','arc_chute'));
  mech.add(tag(at(mCyl(0.12,0.12,0.07,M.metals.silver,16),0,0.63,-1.35),'Серебряная напайка','arc_chute'));
  mech.add(tag(mTube([[0,0.66,-1.5],[0,0.3,-1.9],[0,-1.2,-1.95]],0.04,M.metals.copper,20,6),'Дугогасительный рог','arc_chute'));
  // moving contact arm
  const arm=new THREE.Group();arm.position.set(0,0,-0.3);mech.add(arm);
  arm.add(tag(at(mBox(0.18,0.12,1.22,M.metals.copper),0,0,-0.61),'Подвижный контакт','lever'));
  arm.add(tag(at(mCyl(0.12,0.12,0.07,M.metals.silver,16),0,0.07,-1.19),'Серебряная напайка','lever'));
  mech.add(tag(at(mCyl(0.12,0.12,0.9,M.metals.steel,14),0,0,-0.3,0,0,Math.PI/2),'Ось механизма','lever'));
  // arc chute: 9 steel plates between fibre cheeks
  for(let i=0;i<9;i++)arc.add(tag(at(mBox(0.86,0.05,0.75,M.metals.zinc),0,-1.25+i*0.13,-1.55),'Пластины дугогасительной камеры','arc_chute'));
  [-0.47,0.47].forEach(x=>arc.add(tag(at(mBox(0.04,1.35,0.85,M.plastics.greyPlastic),x,-0.72,-1.55),'Фибровые щёки камеры','arc_chute')));
  // thermal trip: bimetal strip on a pivot
  const bp=new THREE.Group();bp.position.set(0,-1.95,0.2);bim.add(bp);
  bp.add(tag(at(mBox(0.5,1.15,0.06,M.metals.copper),0,0.57,0.035),'Биметаллическая пластина','bimetal'));
  bp.add(tag(at(mBox(0.5,1.15,0.06,M.metals.steel),0,0.57,-0.035),'Биметаллическая пластина','bimetal'));
  bim.add(tag(mTube([[0,-0.85,0.2],[0,-0.45,0.25],[0,-0.1,-0.2],[0,0,-0.3]],0.05,M.metals.shinyCopper,20,6),'Гибкая медная косичка','bimetal'));
  bim.add(tag(mTube([[0,-1.95,0.2],[0,-2.05,0.05],[0,-2.0,-0.1]],0.07,M.metals.copper,12,6),'Шина нижней клеммы','bimetal'));
  // lever on the front
  const lv=new THREE.Group();lv.position.set(0,0.15,1.75);leverL.add(lv);
  lv.add(tag(at(mRBox(0.8,0.42,1.25,0.12,M.plastics.carbonBlack),0,0,0.62),'Рычаг взвода','lever','toggle'));
  lv.add(tag(at(mCyl(0.1,0.1,0.95,M.metals.steel,12),0,0,0,0,0,Math.PI/2),'Ось рычага','lever','toggle'));
  leverL.add(tag(mTube([[0,0.15,1.75],[0,0.35,0.9],[0,0.25,0.1],[0,0.05,-0.3]],0.04,M.metals.steel,20,6),'Тяга механизма свободного расцепления','lever'));
  const arcGlow=mSph(0.35,new THREE.MeshBasicMaterial({color:0x93c5fd,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));
  arcGlow.position.set(0,0.2,-1.45);g.add(arcGlow);
  mAnchor(g,'terminals',0,2.15,0.75);mAnchor(g,'arc_chute',0.47,-0.7,-1.55);mAnchor(g,'solenoid',0.47,1.25,-0.75);
  mAnchor(g,'bimetal',0.3,-1.35,0.2);mAnchor(g,'lever',0,0.15,1.25,lv);mAnchor(g,'case',0.9,0.6,1.2);
  mAnchor(g,'t1',0,2.75,-0.1);mAnchor(g,'t2',0,-2.75,-0.1);
  g.userData.path=[V3(0,2.75,-0.1),V3(0,2.15,-0.1),V3(0,1.75,-0.75)].concat(helixPts(0.43,0.85,4,32,'y').map(p=>p.add(V3(0,1.25,-0.75))))
    .concat([V3(0,0.8,-0.75),V3(0,0.7,-1.35),V3(0,0.07,-1.2),V3(0,0,-0.3),V3(0,-0.1,-0.2),V3(0,-0.45,0.25),V3(0,-0.85,0.2),V3(0,-1.95,0.2),V3(0,-2.15,-0.1),V3(0,-2.75,-0.1)]);
  g.userData.state.on=true;
  g.userData.anims.push((dt,t,st)=>{
    const on=st.on&&!st.tripped;
    lv.rotation.x=approach(lv.rotation.x,on?-0.5:0.45,dt,on?8:16);
    arm.rotation.x=approach(arm.rotation.x,on?0.483:0.05,dt,on?8:22);
    plunger.position.y=approach(plunger.position.y,st.magTrip?0.95:1.3,dt,20);
    bp.rotation.x=approach(bp.rotation.x,-(st.heat||0)*0.3,dt,3);
    flagMat.color.setHex(on?0xdc2626:0x16a34a);flagMat.emissive.setHex(on?0x330000:0x002a10);
    arcGlow.material.opacity=Math.max(0,arcGlow.material.opacity-dt*2.2);
    if(st.arc){arcGlow.material.opacity=1;st.arc=false;}
    arcGlow.scale.set(1,1+Math.random()*1.5,1);
  });
  return g;
}

/* ===================================================================== */
/* 12. ELECTROMAGNETIC RELAY 12 V (automotive, 5 pins)                     */
/* ===================================================================== */
function createRelayModel(o){
  const M=ensureM3D(),g=mkModel('relay',[0.55,0.35,1]);
  const casing=mLayer(g,'casing',true),coilL=mLayer(g,'coil'),armL=mLayer(g,'armature'),cont=mLayer(g,'contacts');
  g.add(tag(at(mRBox(3.0,0.32,3.0,0.12,M.plastics.carbonBlack),0,-1.6,0),'Основание с выводами','casing'));
  const pins={p85:[-1.0,0.9],p86:[0.2,0.9],p87a:[1.0,0.9],p30:[-1.0,-0.9],p87:[1.0,-0.9]};
  Object.entries(pins).forEach(([k,[x,z]])=>g.add(tag(at(mBox(0.12,1.1,0.5,M.metals.tin),x,-2.25,z),'Вывод '+k.slice(1),'contacts')));
  g.add(at(mLabel('85        86       87a',2.8,0.26,{fg:'#e2e8f0',weight:700}),0,-1.6,1.51));
  casing.add(tag(at(mRBox(3.0,3.3,3.0,0.18,M.glass.amberCasing),0,0.2,0),'Прозрачный кожух','casing'));
  casing.add(at(mLabel('12V  30A',1.6,0.5,{fg:'#fde68a'}),0,1.86,0,-Math.PI/2));
  // coil: bobbin, winding, core pole, L-yoke
  coilL.add(tag(at(mCyl(0.78,0.78,0.12,M.plastics.bobbin,32),-0.5,-1.36,0),'Каркас катушки','coil'));
  coilL.add(tag(at(mCyl(0.78,0.78,0.12,M.plastics.bobbin,32),-0.5,0.76,0),'Каркас катушки','coil'));
  const wind=at(mCyl(0.66,0.66,2.0,M.metals.enamel,40),-0.5,-0.3,0);coilL.add(tag(wind,'Обмотка катушки (≈ 85 Ом)','coil'));
  for(let i=0;i<14;i++)coilL.add(tag(at(mTor(0.665,0.025,M.metals.shinyCopper,6,40),-0.5,-1.2+i*0.14,0,Math.PI/2),'Обмотка катушки (≈ 85 Ом)','coil'));
  coilL.add(tag(at(mCyl(0.3,0.3,0.16,M.metals.steel,24),-0.5,0.88,0),'Полюс сердечника','coil'));
  coilL.add(tag(at(mBox(0.15,2.55,1.0,M.metals.darkIron),-1.38,-0.22,0),'Ярмо магнитопровода','coil'));
  coilL.add(tag(at(mBox(1.0,0.12,1.0,M.metals.darkIron),-0.93,-1.48,0),'Ярмо магнитопровода','coil'));
  coilL.add(tag(mTube([[-0.1,-1.3,0.62],[-0.6,-1.55,0.9],[-1.0,-1.72,0.9]],0.035,M.metals.copper,12,6),'Вывод катушки 85','coil'));
  coilL.add(tag(mTube([[0.1,-1.3,0.5],[0.2,-1.55,0.9],[0.2,-1.72,0.9]],0.035,M.metals.copper,12,6),'Вывод катушки 86','coil'));
  // armature (hinged on yoke top) carrying the COM spring blade
  const arm=new THREE.Group();arm.position.set(-1.3,1.06,0);armL.add(arm);
  arm.add(tag(at(mBox(2.1,0.12,0.95,M.metals.steel),1.05,0,0),'Якорь','armature'));
  arm.add(tag(at(mBox(0.9,0.04,0.42,M.metals.copper),2.25,0,0),'Подвижный контакт COM (30)','armature'));
  [0.06,-0.06].forEach(dy=>arm.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),2.6,dy,0),'Серебряная напайка','armature')));
  const sprBracket=at(mBox(0.12,0.75,0.5,M.metals.darkIron),-1.38,1.4,-0.3);armL.add(tag(sprBracket,'Кронштейн пружины','armature'));
  const spr=mHelix(0.09,1,10,0.022,M.metals.steel,'y');armL.add(tag(spr,'Возвратная пружина','armature'));
  armL.add(tag(mTube([[-1.38,-1.4,0],[-1.45,-1.65,-0.5],[-1.0,-1.72,-0.9]],0.05,M.metals.shinyCopper,12,6),'Перемычка ярмо → вывод 30','armature'));
  // fixed contacts: NC (87a) above the tip, NO (87) below
  cont.add(tag(mTube([[1.3,1.6,0],[1.5,1.6,0],[1.52,0.4,0.4],[1.2,-1.2,0.9],[1.0,-1.72,0.9]],0.07,M.metals.copper,30,6),'Неподвижный контакт NC (87a)','contacts'));
  cont.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),1.3,1.55,0),'Контакт NC','contacts'));
  cont.add(tag(mTube([[1.3,0.92,0],[1.3,0.2,0],[1.25,-1.2,-0.7],[1.0,-1.72,-0.9]],0.07,M.metals.copper,30,6),'Неподвижный контакт NO (87)','contacts'));
  cont.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),1.3,0.96,0),'Контакт NO','contacts'));
  mAnchor(g,'coil',-0.5,-0.3,0.7);mAnchor(g,'contacts',1.3,1.25,0.3);mAnchor(g,'armature',0.6,0.08,0.45,arm);mAnchor(g,'casing',1.2,1.2,1.5);
  mAnchor(g,'t1',-1.0,-2.8,-0.9);mAnchor(g,'t2',1.0,-2.8,-0.9);mAnchor(g,'coilA',-1.0,-2.8,0.9);mAnchor(g,'coilB',0.2,-2.8,0.9);
  g.userData.path=[V3(-1.0,-2.8,-0.9),V3(-1.0,-1.72,-0.9),V3(-1.45,-1.65,-0.5),V3(-1.38,-1.4,0),V3(-1.38,1.0,0),V3(-1.3,1.06,0),V3(1.3,1.06,0),V3(1.3,0.92,0),V3(1.3,0.2,0),V3(1.25,-1.2,-0.7),V3(1.0,-1.72,-0.9),V3(1.0,-2.8,-0.9)];
  g.userData.paths.coil=[V3(-1.0,-2.8,0.9),V3(-1.0,-1.72,0.9),V3(-0.6,-1.55,0.9)].concat(helixPts(0.68,1.9,5,40,'y').map(p=>p.add(V3(-0.5,-0.3,0)))).concat([V3(0.2,-1.55,0.9),V3(0.2,-2.8,0.9)]);
  const tmp=new THREE.Vector3();
  g.userData.anims.push((dt,t,st)=>{
    arm.rotation.z=approach(arm.rotation.z,st.energized?-0.015:0.17,dt,st.energized?18:12);
    tmp.set(0.3,0.06,-0.3);arm.localToWorld(tmp);g.worldToLocal(tmp);
    const top=1.75,len=Math.max(0.2,top-tmp.y);spr.position.set(-0.95,tmp.y+len/2,-0.3);spr.scale.y=len;
    wind.material=st.energized?(M3D_CACHE.coilOn||(M3D_CACHE.coilOn=new THREE.MeshStandardMaterial({color:0xb4572a,metalness:0.7,roughness:0.3,emissive:0x7c2d12,emissiveIntensity:0.6}))):M.metals.enamel;
    if(wind.userData.baseMat)wind.userData.baseMat=wind.material;
  });
  return g;
}

/* ===================================================================== */
/* 13. MAGNETIC STARTER / CONTACTOR KM 25 A, coil ~230 V                    */
/* ===================================================================== */
function createContactorModel(o){
  const M=ensureM3D(),g=mkModel('contactor',[0.6,0.35,1]);
  const caseL=mLayer(g,'case',true),coilL=mLayer(g,'coil'),coreL=mLayer(g,'core'),cont=mLayer(g,'contacts'),sprL=mLayer(g,'springs'),terms=mLayer(g,'terminals');
  caseL.add(tag(at(mRBox(4.6,5.6,2.6,0.2,M.plastics.whiteDIN),0,0,-0.8),'Корпус пускателя','case'));
  caseL.add(tag(at(mRBox(4.6,2.8,1.5,0.2,M.plastics.whiteDIN),0,-0.1,1.25),'Корпус пускателя','case'));
  caseL.add(at(mLabel('KM  25 A  AC-3\nкатушка ~230 В',2.6,0.7,{fg:'#0f172a',weight:700}),0.6,0.75,2.005));
  caseL.add(at(mBox(1.1,0.75,0.02,M.plastics.carbonBlack),-1.2,-0.55,2.005));
  caseL.add(tag(at(mBox(4.4,0.45,0.25,M.plastics.greyDIN),0,-0.6,-2.15),'Защёлка DIN-рейки','case'));
  // terminals
  const cols=[[-1.85,'A1','A2'],[-0.95,'1L1','2T1'],[-0.05,'3L2','4T2'],[0.85,'5L3','6T3'],[1.75,'13NO','14NO']];
  cols.forEach(([x,top,bot])=>{
    [[2.2,top],[-2.2,bot]].forEach(([y,txt])=>{
      terms.add(tag(at(mBox(0.62,0.48,0.72,M.metals.brass),x,y,0.05),'Клемма '+txt,'terminals'));
      terms.add(tag(at(mScrew(0.24,M.metals.nickel,'cross'),x,y,0.53,Math.PI/2),'Винт клеммы '+txt,'terminals'));
      terms.add(at(mLabel(txt,0.8,0.3,{fg:txt[0]==='A'?'#1d4ed8':'#0f172a'}),x,y>0?y+0.43:y-0.43,0.52));
    });
  });
  // magnetic system: laminated E-core (fixed), shading rings, coil, armature (moving)
  const eShape=new THREE.Shape();
  eShape.moveTo(-1.3,-1.9);eShape.lineTo(1.3,-1.9);eShape.lineTo(1.3,-0.6);eShape.lineTo(0.85,-0.6);eShape.lineTo(0.85,-1.45);
  eShape.lineTo(0.35,-1.45);eShape.lineTo(0.35,-0.6);eShape.lineTo(-0.35,-0.6);eShape.lineTo(-0.35,-1.45);eShape.lineTo(-0.85,-1.45);
  eShape.lineTo(-0.85,-0.6);eShape.lineTo(-1.3,-0.6);eShape.lineTo(-1.3,-1.9);
  const eGeo=new THREE.ExtrudeGeometry(eShape,{depth:0.11,bevelEnabled:false});
  for(let i=0;i<7;i++)coreL.add(tag(at(new THREE.Mesh(eGeo,M.metals.lamination),0,0,-1.62+i*0.13),'Неподвижный Ш-образный сердечник (шихтованный)','core'));
  [-1.07,1.07].forEach(x=>coreL.add(tag(at(mTor(0.2,0.045,M.metals.shinyCopper,8,24),x,-0.62,-1.2,Math.PI/2),'Короткозамкнутый виток','core')));
  coilL.add(tag(at(mRBox(1.25,0.8,1.32,0.12,M.plastics.bobbin),0,-1.02,-1.2),'Каркас катушки','coil'));
  const coilWind=at(mRBox(1.12,0.68,1.2,0.14,M.metals.enamel),0,-1.02,-1.2);coilL.add(tag(coilWind,'Катушка управления A1–A2','coil'));
  coilL.add(tag(mTube([[-0.5,-0.75,-0.6],[-1.4,-0.4,-0.5],[-1.85,0.6,-0.2],[-1.85,2.0,0.05]],0.05,M.metals.copper,30,6),'Вывод катушки A1','coil'));
  coilL.add(tag(mTube([[-0.5,-1.3,-0.6],[-1.4,-1.6,-0.5],[-1.85,-1.9,-0.2],[-1.85,-2.0,0.05]],0.05,M.metals.copper,20,6),'Вывод катушки A2','coil'));
  // moving system
  const mover=new THREE.Group();g.add(mover);
  for(let i=0;i<7;i++)coreL.add(tag(at(mBox(2.6,0.4,0.11,M.metals.lamination),0,-0.1,-1.565+i*0.13),'Подвижный якорь','core'));
  const moverCore=new THREE.Group();coreL.add(moverCore);
  coreL.children.filter(c=>c.userData&&c.position.y===-0.1).forEach(c=>{coreL.remove(c);moverCore.add(c);});
  const carrier=new THREE.Group();mover.add(carrier);
  const carMat=M.plastics.greyPlastic;
  cont.add(carrier);
  carrier.add(tag(at(mBox(3.4,0.3,0.4,carMat),0.4,1.5,-0.85),'Траверса (держатель мостиков)','contacts'));
  [-0.6,0.6].forEach(x=>carrier.add(tag(at(mBox(0.25,1.6,0.25,carMat),x,0.75,-0.85),'Траверса (держатель мостиков)','contacts')));
  const indicator=at(mBox(0.7,0.4,0.9,new THREE.MeshStandardMaterial({color:0xf97316,roughness:0.4})),-1.2,-0.45,1.55);
  carrier.add(tag(indicator,'Флажок-индикатор / ручная проверка','contacts','press'));
  carrier.add(tag(at(mBox(0.25,0.25,2.3,carMat),-1.2,-0.45,0.35),'Траверса (держатель мостиков)','contacts'));
  const bridgeXs=[-0.95,-0.05,0.85];
  bridgeXs.forEach((x,i)=>{
    carrier.add(tag(at(mBox(0.5,0.12,1.15,M.metals.copper),x,1.2,-0.85),'Мостик главного контакта '+['L1','L2','L3'][i],'contacts'));
    [-1.3,-0.4].forEach(z=>carrier.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),x,1.11,z),'Серебряная напайка','contacts')));
  });
  carrier.add(tag(at(mBox(0.38,0.1,1.0,M.metals.copper),1.75,1.2,-0.85),'Вспомогательный контакт 13–14 (NO)','contacts'));
  [-1.25,-0.45].forEach(z=>carrier.add(tag(at(mCyl(0.1,0.1,0.05,M.metals.silver,16),1.75,1.13,z),'Серебряная напайка','contacts')));
  // fixed contacts (line side from top, load side from bottom)
  bridgeXs.concat([1.75]).forEach((x,i)=>{
    const aux=i===3,nm=aux?'Неподвижные контакты 13–14':'Неподвижные контакты полюса';
    cont.add(tag(mTube([[x-0.12,2.0,0.05],[x-0.12,1.75,0.15],[x-0.12,0.72,0.15],[x-0.12,0.7,-0.4]],0.06,M.metals.copper,24,6),nm,'contacts'));
    cont.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),x-0.12+0.12,0.78,-0.4),nm,'contacts'));
    cont.add(tag(mTube([[x+0.12,-2.0,0.05],[x+0.12,-1.6,0.35],[x+0.12,0.55,0.35],[x+0.12,0.6,-0.6],[x+0.12,0.7,-1.3]],0.06,M.metals.copper,30,6),nm,'contacts'));
    cont.add(tag(at(mCyl(0.13,0.13,0.06,M.metals.silver,16),x,0.78,-1.3),nm,'contacts'));
  });
  [-1.4,-0.5,0.4,1.3].forEach(x=>cont.add(tag(at(mBox(0.05,1.1,1.4,M.plastics.greyPlastic),x,1.0,-0.85),'Дугогасительная перегородка','contacts')));
  // return springs
  const springs=[-1.55,1.55].map(x=>{const s=mHelix(0.16,1,8,0.03,M.metals.steel,'y');s.position.x=x;s.position.z=-1.2;sprL.add(tag(s,'Возвратная пружина','springs'));return s;});
  [-1.45,1.45].forEach(x=>moverCore.add(tag(at(mBox(0.35,0.12,0.5,M.metals.steel),x+(x<0?-0.08:0.08),-0.1,-1.2),'Упор пружины','springs')));
  mAnchor(g,'coil',0,-1.02,-0.55);mAnchor(g,'core',1.07,-0.6,-0.95);mAnchor(g,'contacts',-0.95,1.28,-0.3,carrier);mAnchor(g,'aux',1.75,1.28,-0.3,carrier);
  mAnchor(g,'springs',1.6,-1.1,-1.0);mAnchor(g,'terminals',-1.85,2.2,0.7);mAnchor(g,'case',1.9,0.5,2.0);
  mAnchor(g,'t1',-0.95,2.2,0.62);mAnchor(g,'t2',-0.95,-2.2,0.62);mAnchor(g,'coilA',-1.85,2.2,0.62);mAnchor(g,'coilB',-1.85,-2.2,0.62);
  mAnchor(g,'l2',-0.05,2.2,0.62);mAnchor(g,'l3',0.85,2.2,0.62);mAnchor(g,'t2b',-0.05,-2.2,0.62);mAnchor(g,'t3b',0.85,-2.2,0.62);
  mAnchor(g,'a13',1.75,2.2,0.62);mAnchor(g,'a14',1.75,-2.2,0.62);
  g.userData.path=[V3(-0.95,2.2,0.62),V3(-1.07,2.0,0.05),V3(-1.07,1.75,0.15),V3(-1.07,0.72,0.15),V3(-0.95,0.8,-0.4),V3(-0.95,0.95,-0.85),V3(-0.95,0.8,-1.3),V3(-0.83,0.6,-0.6),V3(-0.83,0.55,0.35),V3(-0.83,-1.6,0.35),V3(-0.95,-2.2,0.62)];
  g.userData.paths.coil=[V3(-1.85,2.2,0.62),V3(-1.85,0.6,-0.2),V3(-1.4,-0.4,-0.5),V3(-0.5,-0.75,-0.6),V3(0.6,-0.8,-1.2),V3(0,-1.2,-1.9),V3(-0.6,-1.2,-1.2),V3(-0.5,-1.3,-0.6),V3(-1.4,-1.6,-0.5),V3(-1.85,-2.2,0.62)];
  g.userData.anims.push((dt,t,st)=>{
    const on=!!(st.energized||st.manual);
    const y=approach(mover.position.y,on?-0.3:0,dt,on?20:13);
    mover.position.y=y;moverCore.position.y=y;
    springs.forEach(s=>{const top=-0.16+y,bot=-1.9,len=top-bot;s.scale.y=len;s.position.y=bot+len/2;});
    coilWind.material=st.energized?(M3D_CACHE.kmCoil||(M3D_CACHE.kmCoil=new THREE.MeshStandardMaterial({color:0xb4572a,metalness:0.7,roughness:0.3,emissive:0x9a3412,emissiveIntensity:0.5}))):M.metals.enamel;
    if(coilWind.userData.baseMat!==undefined&&!coilWind.userData.xray)coilWind.userData.baseMat=coilWind.material;
  });
  return g;
}

/* ===================================================================== */
/* 14. THREE-PHASE INDUCTION MOTOR                                         */
/* ===================================================================== */
function createMotorModel(o){
  const M=ensureM3D(),g=mkModel('motor',[0.85,0.45,1]);
  const housing=mLayer(g,'housing',true),stator=mLayer(g,'stator'),shaftL=mLayer(g,'shaft'),pe=mLayer(g,'pe_bolt');
  const paint=new THREE.MeshStandardMaterial({color:0x3b5876,metalness:0.35,roughness:0.5});
  housing.add(tag(at(mCyl(1.6,1.6,3.4,paint,48,true),0,0,0,0,0,Math.PI/2),'Чугунный корпус статора','housing'));
  for(let i=0;i<22;i++){
    const a=i/22*Math.PI*2;if(Math.sin(a)<-0.55)continue;
    housing.add(tag(at(mBox(3.3,0.07,0.32,paint),0,Math.sin(a)*1.72,Math.cos(a)*1.72,a-Math.PI/2,0,0),'Охлаждающие рёбра','housing'));
  }
  const shield=mLathe([[1.62,0],[1.58,0.18],[1.1,0.34],[0.5,0.42],[0.42,0.5],[0.0001,0.5]],paint,48);shield.rotation.z=-Math.PI/2;shield.position.x=1.7;
  housing.add(tag(shield,'Передний подшипниковый щит','housing'));
  housing.add(tag(at(mCyl(1.62,1.62,0.18,paint,48),-1.75,0,0,0,0,Math.PI/2),'Задний подшипниковый щит','housing'));
  housing.add(tag(at(mCyl(1.55,1.55,1.05,M.metals.darkIron,48,true),-2.35,0,0,0,0,Math.PI/2),'Кожух вентилятора','housing'));
  const grille=at(mCyl(1.55,1.55,0.05,M.plastics.carbonBlack,48),-2.88,0,0,0,0,Math.PI/2);housing.add(tag(grille,'Решётка кожуха','housing'));
  [0.5,0.9,1.3].forEach(r=>housing.add(tag(at(mTor(r,0.05,M.metals.darkIron,6,40),-2.9,0,0,0,Math.PI/2,0),'Решётка кожуха','housing')));
  [-1.1,1.1].forEach(x=>{
    housing.add(tag(at(mBox(0.55,0.3,3.6,paint),x,-1.72,0),'Лапы крепления','housing'));
    housing.add(tag(at(mBox(0.4,0.5,1.6,paint),x,-1.4,0),'Лапы крепления','housing'));
  });
  housing.add(tag(at(mRBox(1.4,0.55,1.4,0.08,paint),0.2,1.85,0),'Клеммная коробка','housing'));
  housing.add(tag(at(mRBox(1.5,0.12,1.5,0.06,paint),0.2,2.2,0),'Крышка клеммной коробки','housing'));
  const plate=at(mLabel('АИР 80  1,5 кВт\n380 В  3,5 А  2850 об/мин',1.9,0.6,{bg:'#e2e8f0',fg:'#0f172a',pw:512}),0.1,0.35,1.63);housing.add(plate);
  // terminal board inside the box
  stator.add(tag(at(mBox(1.15,0.1,1.15,M.plastics.ceramicBeige),0.2,1.64,0),'Клеммная колодка','stator'));
  const studs=[-0.4,0,0.4].map((z,i)=>{const s=at(mCyl(0.08,0.08,0.4,M.metals.brass,12),0.2,1.82,z);stator.add(tag(s,'Шпилька '+['U1','V1','W1'][i],'stator'));
    stator.add(tag(at(mCyl(0.14,0.14,0.08,M.metals.brass,6),0.2,1.78,z),'Гайка шпильки','stator'));return s;});
  // stator core and windings
  // stator core is drawn with a 90° cut-out facing the viewer so the rotor stays visible
  const lamD=M3D_CACHE.lamD||(M3D_CACHE.lamD=Object.assign(M.metals.lamination.clone(),{side:THREE.DoubleSide}));
  const sc=new THREE.Mesh(new THREE.LatheGeometry([[0.95,-1.3],[1.5,-1.3],[1.5,1.3],[0.95,1.3],[0.95,-1.3]].map(p=>new THREE.Vector2(p[0],p[1])),48,0,Math.PI*1.5),lamD);
  sc.rotation.z=-Math.PI/2;stator.add(tag(sc,'Шихтованный сердечник статора (вырез)','stator'));
  const windMat=new THREE.MeshStandardMaterial({color:0xc8743c,metalness:0.85,roughness:0.3,emissive:0x7f1d1d,emissiveIntensity:0});
  [-1.4,1.4].forEach(x=>stator.add(tag(at(mTor(1.2,0.22,windMat,12,48),x,0,0,0,Math.PI/2,0),'Лобовые части обмотки статора','stator')));
  for(let i=0;i<12;i++){const a=i/12*Math.PI*2;if(Math.sin(a)>0.1&&Math.cos(a)>0.1)continue;stator.add(tag(at(mCyl(0.08,0.08,2.7,windMat,8),0,Math.sin(a)*1.12,Math.cos(a)*1.12,0,0,Math.PI/2),'Проводники в пазах статора','stator'));}
  stator.add(tag(mTube([[0.2,1.62,-0.4],[0.5,1.4,-0.6],[1.4,1.2,-0.4]],0.05,windMat,12,6),'Выводы обмотки','stator'));
  stator.add(tag(mTube([[0.2,1.62,0.4],[0.5,1.4,0.6],[1.4,1.2,0.4]],0.05,windMat,12,6),'Выводы обмотки','stator'));
  // rotor (squirrel cage) + shaft + fan
  const rotor=new THREE.Group();shaftL.add(rotor);
  rotor.add(tag(at(mCyl(0.82,0.82,2.5,M.metals.lamination,40),0,0,0,0,0,Math.PI/2),'Сердечник ротора','shaft'));
  for(let i=0;i<16;i++){const a=i/16*Math.PI*2;rotor.add(tag(at(mCyl(0.06,0.06,2.6,M.metals.aluminium,8),0,Math.sin(a)*0.8,Math.cos(a)*0.8,0,0,Math.PI/2),'Стержни «беличьей клетки»','shaft'));}
  [-1.3,1.3].forEach(x=>rotor.add(tag(at(mTor(0.8,0.1,M.metals.aluminium,8,40),x,0,0,0,Math.PI/2,0),'Короткозамыкающие кольца','shaft')));
  rotor.add(tag(at(mCyl(0.25,0.25,6.1,M.metals.steel,24),0.35,0,0,0,0,Math.PI/2),'Вал','shaft'));
  rotor.add(tag(at(mBox(0.7,0.1,0.14,M.metals.steel),3.0,0.25,0),'Шпонка','shaft'));
  [-1.85,1.85].forEach(x=>rotor.add(tag(at(mTor(0.32,0.09,M.metals.steel,10,28),x,0,0,0,Math.PI/2,0),'Подшипник','shaft')));
  for(let i=0;i<8;i++){const a=i/8*Math.PI*2;rotor.add(tag(at(mBox(0.5,0.75,0.06,M.plastics.carbonBlack),-2.35,Math.sin(a)*0.65,Math.cos(a)*0.65,a,0,0),'Крыльчатка вентилятора','shaft'));}
  // PE bolt
  pe.add(tag(at(mCyl(0.16,0.16,0.3,M.metals.brass,6),-0.65,1.72,0.55),'Болт заземления корпуса ⏚','pe_bolt'));
  pe.add(tag(at(mCyl(0.24,0.24,0.05,M.metals.steel,24),-0.65,1.6,0.55),'Болт заземления корпуса ⏚','pe_bolt'));
  pe.add(tag(mTube([[-0.65,1.62,0.55],[-0.9,1.7,1.2],[-1.0,1.0,2.0],[-1.0,-0.6,2.3]],0.09,peStripeMat(),30,10),'Защитный проводник PE','pe_bolt'));
  mAnchor(g,'pe_bolt',-0.65,1.9,0.55);mAnchor(g,'shaft',3.0,0.3,0);mAnchor(g,'stator',1.4,1.2,0.4);mAnchor(g,'housing',0.6,0.9,1.5);
  mAnchor(g,'t1',0.2,2.02,-0.4);mAnchor(g,'t2',0.2,2.02,0.4);
  g.userData.path=[V3(0.2,2.02,-0.4),V3(0.2,1.62,-0.4),V3(0.5,1.4,-0.6),V3(1.4,1.2,-0.4),V3(1.4,0,-1.2),V3(1.4,-1.2,0),V3(1.4,0,1.2),V3(1.4,1.2,0.4),V3(0.5,1.4,0.6),V3(0.2,1.62,0.4),V3(0.2,2.02,0.4)];
  g.userData.shaft=rotor;g.userData.state.running=false;
  let speed=0;
  g.userData.anims.push((dt,t,st)=>{
    const target=st.stalled?0:(st.running?1:0);
    speed=approach(speed,target,dt,st.running?1.6:0.9);rotor.rotation.x+=speed*dt*18*(st.dir<0?-1:1);
    windMat.emissiveIntensity=approach(windMat.emissiveIntensity,st.stalled&&st.running?0.9:0,dt,1.5);
    g.userData.isRunning=false; // rotation handled here, not by the workbench loop
  });
  g.position.x=-0.2;
  return g;
}

/* ===================================================================== */
/* 15. PANEL METERS (moving coil): AMMETER «A» and VOLTMETER «V»           */
/* ===================================================================== */
function createMeterModel(kind,o){
  const M=ensureM3D(),isA=kind==='A',g=mkModel(isA?'ammeter':'voltmeter',[0.35,0.25,1]);
  const caseL=mLayer(g,'case',true),scale=mLayer(g,'scale'),needleL=mLayer(g,'needle'),mech=mLayer(g,'mechanism');
  const max=isA?5:50;
  caseL.add(tag(at(mRBox(4.2,4.2,0.35,0.25,M.plastics.carbonBlack),0,0,0),'Корпус прибора','case'));
  caseL.add(tag(at(mCyl(1.8,1.8,1.6,M.plastics.carbonBlack,48),0,-0.2,-0.97,Math.PI/2),'Корпус прибора','case'));
  [[0,1.95,4.2,0.3],[0,-1.95,4.2,0.3],[-1.95,0,0.3,4.2],[1.95,0,0.3,4.2]].forEach(([x,y,w,h])=>caseL.add(tag(at(mBox(w,h,0.2,M.plastics.carbonBlack),x,y,0.28),'Рамка','case')));
  caseL.add(tag(at(new THREE.Mesh(new THREE.PlaneGeometry(3.6,3.6),M.glass.clear),0,0,0.37),'Защитное стекло','case'));
  const dialTex=canvasTex(512,456,(x,W,H)=>{
    x.fillStyle='#f8f6ef';x.fillRect(0,0,W,H);
    const cx=W/2,cy=H*0.86,R=H*0.58,a0=-Math.PI/2-0.87,a1=-Math.PI/2+0.87;
    x.strokeStyle='#cbd5e1';x.lineWidth=12;x.beginPath();x.arc(cx,cy,R-34,a0,a1);x.stroke(); // mirror strip
    x.strokeStyle='#111827';x.lineWidth=3;x.beginPath();x.arc(cx,cy,R,a0,a1);x.stroke();
    for(let i=0;i<=50;i++){
      const a=a0+(a1-a0)*i/50,big=i%10===0,mid=i%5===0,l=big?28:(mid?20:12);
      x.lineWidth=big?3.5:1.6;x.beginPath();x.moveTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R);x.lineTo(cx+Math.cos(a)*(R+l),cy+Math.sin(a)*(R+l));x.stroke();
      if(big){x.fillStyle='#111827';x.font='bold 30px Arial';x.textAlign='center';x.textBaseline='middle';x.fillText(String(i/50*max),cx+Math.cos(a)*(R+46),cy+Math.sin(a)*(R+46));}
    }
    x.fillStyle='#b91c1c';x.font='bold 84px Arial';x.textAlign='center';x.fillText(kind,cx,cy-R*0.42);
    x.fillStyle='#334155';x.font='22px Arial';x.fillText('1,5   ⊓   ⊥',cx,cy-R*0.18);
  });
  scale.add(tag(at(new THREE.Mesh(new THREE.PlaneGeometry(3.6,3.2),new THREE.MeshStandardMaterial({map:dialTex,roughness:0.7})),0,0.1,0.18),'Шкала с зеркальной полосой','scale'));
  scale.add(tag(at(mCyl(0.12,0.12,0.08,M.plastics.carbonBlack,16),0,-1.6,0.22,Math.PI/2),'Корректор нуля','scale'));
  const np=new THREE.Group();np.position.set(0,-1.02,0.24);needleL.add(np);
  np.add(tag(at(mBox(0.04,2.25,0.02,new THREE.MeshStandardMaterial({color:0xdc2626,roughness:0.4})),0,1.1,0),'Стрелка','needle'));
  np.add(tag(at(mCyl(0.1,0.1,0.06,M.plastics.carbonBlack,16),0,0,0,Math.PI/2),'Ось стрелки','needle'));
  np.add(tag(at(mBox(0.16,0.3,0.03,M.metals.brass),0,-0.2,0),'Противовес','needle'));
  // moving coil mechanism behind the dial
  const mc=new THREE.Group();mc.position.set(0,-1.02,-0.85);mech.add(mc);
  const coilG=new THREE.Group();mc.add(coilG);
  [-0.42,0.42].forEach(x=>coilG.add(tag(at(mBox(0.1,0.1,0.95,M.metals.shinyCopper),x,0,0),'Подвижная рамка с обмоткой','mechanism')));
  [-0.47,0.47].forEach(z=>coilG.add(tag(at(mBox(0.94,0.1,0.1,M.metals.shinyCopper),0,0,z),'Подвижная рамка с обмоткой','mechanism')));
  mc.add(tag(at(mCyl(0.3,0.3,0.85,M.metals.steel,24),0,0,0,Math.PI/2),'Неподвижный стальной сердечник','mechanism'));
  [-1,1].forEach(s=>{
    mc.add(tag(at(mCyl(0.62,0.62,0.9,s<0?M.plastics.redTerminal:M.metals.darkIron,32,false,s<0?Math.PI*0.75:Math.PI*1.75,Math.PI*0.5),0,0,0,Math.PI/2),'Полюсный наконечник магнита '+(s<0?'N':'S'),'mechanism'));
    mc.add(tag(at(mBox(0.32,1.3,0.9,s<0?M.plastics.redTerminal:M.metals.darkIron),s*0.82,-0.55,0),'Постоянный магнит','mechanism'));
  });
  mc.add(tag(at(mBox(1.96,0.3,0.9,M.metals.darkIron),0,-1.3,0),'Магнитопровод','mechanism'));
  const hs=[];for(let i=0;i<=80;i++){const a=i/80*Math.PI*6,r=0.05+i/80*0.28;hs.push(V3(Math.cos(a)*r,Math.sin(a)*r,0.56));}
  mc.add(tag(mTube(hs,0.012,M.metals.brass,120,4),'Спиральная пружина (противодействующий момент)','mechanism'));
  if(isA){
    mech.add(tag(at(mBox(1.1,0.12,0.3,new THREE.MeshStandardMaterial({color:0x9ca3af,metalness:0.9,roughness:0.35})),0,-0.5,-1.95),'Манганиновый шунт','mechanism'));
    [-0.7,0.7].forEach(x=>mech.add(tag(at(mBox(0.32,0.38,0.38,M.metals.brass),x,-0.5,-1.95),'Колодка шунта','mechanism')));
  }else{
    mech.add(tag(at(mCyl(0.2,0.2,1.1,M.plastics.ceramicBeige,20),0,-0.5,-1.95,0,0,Math.PI/2),'Добавочный резистор (≈ 50 кОм)','mechanism'));
    mech.add(tag(at(mHelix(0.21,0.95,30,0.012,M.metals.enamel,'x'),0,-0.5,-1.95),'Добавочный резистор (≈ 50 кОм)','mechanism'));
  }
  [[0.7,'+',M.plastics.redTerminal],[-0.7,'−',M.plastics.carbonBlack]].forEach(([x,s,cm])=>{
    mech.add(tag(at(mCyl(0.09,0.09,0.8,M.metals.brass,12),x,-0.5,-2.15,Math.PI/2),'Клемма «'+s+'»','mechanism'));
    mech.add(tag(at(mCyl(0.22,0.22,0.15,cm,16),x,-0.5,-2.25,Math.PI/2),'Клемма «'+s+'»','mechanism'));
  });
  mAnchor(g,'scale',1.1,0.9,0.25);mAnchor(g,'needle',0,2.0,0.05,np);mAnchor(g,'mechanism',0.55,-1.2,-1.0,null,[0.9,0.25,-0.8]);
  mAnchor(g,'case',1.8,1.8,0.3);mAnchor(g,'t1',0.7,-0.5,-2.45);mAnchor(g,'t2',-0.7,-0.5,-2.45);
  g.userData.path=[V3(0.7,-0.5,-2.45),V3(0.7,-0.5,-1.95),V3(0,-0.5,-1.95),V3(-0.7,-0.5,-1.95),V3(-0.7,-0.5,-2.45)];
  let ang=0.87,vel=0;
  g.userData.anims.push((dt,t,st)=>{
    const f=Math.max(-0.02,Math.min(1.05,st.value!==undefined?st.value:((isA?st.readA:st.readV)||0)/max));
    const target=0.87-f*1.74,k=60,c=7,d=Math.min(dt,0.05);
    if(dt>1){ang=target;vel=0;}else{vel+=((target-ang)*k-vel*c)*d;ang+=vel*d;}
    np.rotation.z=ang;coilG.rotation.z=ang;
  });
  return g;
}

/* ===================================================================== */
/* 16. OSCILLOSCOPE with probe                                             */
/* ===================================================================== */
function createScopeModel(o){
  const M=ensureM3D(),g=mkModel('scope',[0.3,0.25,1]);
  const housing=mLayer(g,'housing',true),screenL=mLayer(g,'screen'),knobs=mLayer(g,'knobs'),gun=mLayer(g,'gun');
  const grey=new THREE.MeshStandardMaterial({color:0x9aa3ae,roughness:0.55});
  housing.add(tag(at(mRBox(5.4,3.4,3.6,0.25,grey),0,0,0),'Корпус осциллографа','housing'));
  housing.add(tag(mTube([[-2.0,1.7,0.6],[-1.8,2.4,0.6],[1.8,2.4,0.6],[2.0,1.7,0.6]],0.1,M.plastics.carbonBlack,30,8),'Ручка','housing'));
  housing.add(tag(at(mBox(5.0,3.0,0.06,M.plastics.slateBase),0,0,1.81),'Передняя панель','knobs'));
  const scrTex=canvasTex(320,240,()=>{});
  const scrMesh=at(new THREE.Mesh(new THREE.PlaneGeometry(2.5,1.9),new THREE.MeshBasicMaterial({map:scrTex})),-1.0,0.25,1.85);
  screenL.add(tag(scrMesh,'Экран ЭЛТ с люминофором','screen'));
  [[-1.0,1.27,2.7,0.15],[-1.0,-0.77,2.7,0.15],[-2.32,0.25,0.15,2.2],[0.32,0.25,0.15,2.2]].forEach(([x,y,w,h])=>screenL.add(tag(at(mBox(w,h,0.12,M.plastics.carbonBlack),x,y,1.88),'Рамка экрана','screen')));
  const knobMat=M.plastics.carbonBlack;
  [[0.9,0.95,0.26],[1.75,0.95,0.26],[0.9,0.2,0.22],[1.75,0.2,0.22],[0.9,-0.45,0.18],[1.75,-0.45,0.18]].forEach(([x,y,r])=>{
    knobs.add(tag(at(mCyl(r,r*1.1,0.3,knobMat,24),x,y,1.98,Math.PI/2),'Ручки VOLTS/DIV, TIME/DIV, POSITION','knobs'));
    knobs.add(at(mBox(0.03,r*0.8,0.02,M.plastics.pureWhite),x,y+r*0.4,2.14));
  });
  [[1.0,-1.1,'CH1'],[1.9,-1.1,'CH2']].forEach(([x,y,t])=>{
    knobs.add(tag(at(mCyl(0.17,0.17,0.35,M.metals.nickel,20),x,y,1.98,Math.PI/2),'Разъём BNC '+t,'knobs'));
    knobs.add(tag(at(mTor(0.19,0.04,M.metals.nickel,8,20),x,y,2.1),'Разъём BNC '+t,'knobs'));
    knobs.add(at(mLabel(t,0.5,0.2,{fg:'#e2e8f0'}),x,y-0.32,1.845));
  });
  knobs.add(tag(mTube([[1.0,-1.1,2.15],[1.0,-1.45,2.8],[0.2,-1.7,3.5],[-1.4,-1.66,3.6],[-2.1,-1.6,3.1]],0.06,M.plastics.carbonBlack,40,8),'Кабель щупа','knobs'));
  knobs.add(tag(at(mCyl(0.14,0.12,1.0,M.plastics.greyPlastic,16),-2.4,-1.58,2.7,Math.PI/2.4),'Щуп 10:1','knobs'));
  knobs.add(tag(mTube([[-2.6,-1.55,2.25],[-2.7,-1.55,2.0],[-2.62,-1.55,1.85]],0.03,M.metals.steel,10,6),'Крючок щупа','knobs'));
  knobs.add(tag(mTube([[-2.3,-1.6,2.9],[-2.9,-1.68,3.2],[-3.3,-1.68,2.6]],0.03,M.plastics.carbonBlack,20,6),'Провод «земли» щупа','knobs'));
  const croc=new THREE.Group();croc.position.set(-3.35,-1.62,2.4);knobs.add(croc);
  croc.add(tag(at(mBox(0.18,0.08,0.6,M.plastics.carbonBlack),0,0.05,0,0.12),'Зажим «крокодил» земли щупа','screen'));
  croc.add(tag(at(mBox(0.18,0.08,0.6,M.plastics.carbonBlack),0,-0.05,0,-0.12),'Зажим «крокодил» земли щупа','screen'));
  croc.add(tag(at(mBox(0.12,0.05,0.25,M.metals.steel),0,0,-0.38),'Зажим «крокодил» земли щупа','screen'));
  // CRT inside
  const crt=mLathe([[1.25,0],[1.1,0.6],[0.4,1.6],[0.3,1.7],[0.3,3.0],[0.0001,3.05]],M.glass.clear,40);crt.rotation.x=-Math.PI/2;crt.position.set(-1.0,0.25,1.75);
  gun.add(tag(crt,'Колба электронно-лучевой трубки','gun'));
  [[-1.0,0.25,-0.9,0.22,0.6],[-1.0,0.25,-0.3,0.18,0.35]].forEach(([x,y,z,r,l])=>gun.add(tag(at(mCyl(r,r,l,M.metals.nickel,16),x,y,z,Math.PI/2),'Электронная пушка','gun')));
  [[0,0.18],[0,-0.18]].forEach(([dx,dy])=>gun.add(tag(at(mBox(0.35,0.04,0.4,M.metals.steel),-1.0,0.25+dy,0.3),'Отклоняющие пластины Y','gun')));
  [[0.18],[-0.18]].forEach(([dx])=>gun.add(tag(at(mBox(0.04,0.35,0.4,M.metals.steel),-1.0+dx,0.25,0.85),'Отклоняющие пластины X','gun')));
  const beam=at(mCyl(0.02,0.02,2.6,new THREE.MeshBasicMaterial({color:0x67e8f9,transparent:true,opacity:0.8}),6),-1.0,0.25,0.55,Math.PI/2);gun.add(tag(beam,'Электронный луч','gun'));
  mAnchor(g,'screen',-3.35,-1.55,2.4);mAnchor(g,'knobs',1.3,0.95,2.1);mAnchor(g,'gun',-0.75,0.25,-0.6,null,[1,0.4,0.3]);mAnchor(g,'housing',2.2,1.3,1.8);
  mAnchor(g,'t1',1.0,-1.1,2.15);mAnchor(g,'t2',-3.35,-1.62,2.4);
  g.userData.path=[V3(-1.0,0.25,-1.2),V3(-1.0,0.25,0.3),V3(-1.0,0.25,1.84)];
  let acc=0;
  g.userData.anims.push((dt,t,st)=>{
    acc+=dt;if(acc<0.05&&dt<1)return;acc=0;
    const x=scrTex.userData.ctx,W=320,H=240;
    x.fillStyle='#03140b';x.fillRect(0,0,W,H);x.strokeStyle='rgba(74,222,128,.18)';x.lineWidth=1;
    for(let i=1;i<10;i++){x.beginPath();x.moveTo(i*W/10,0);x.lineTo(i*W/10,H);x.stroke();}
    for(let i=1;i<8;i++){x.beginPath();x.moveTo(0,i*H/8);x.lineTo(W,i*H/8);x.stroke();}
    x.strokeStyle='#4ade80';x.lineWidth=2.5;x.shadowColor='#22c55e';x.shadowBlur=8;x.beginPath();
    for(let i=0;i<=W;i+=2){const y=H/2-Math.sin(i/W*Math.PI*4+t*3)*H*0.3;i?x.lineTo(i,y):x.moveTo(i,y);}
    x.stroke();x.shadowBlur=0;scrTex.needsUpdate=true;
  });
  return g;
}

/* ===================================================================== */
/* 17. AC GENERATOR (alternator) with L / N / PE terminal block            */
/* ===================================================================== */
function createACGeneratorModel(o){
  const M=ensureM3D(),g=mkModel('acsource',[0.25,0.3,1]);
  const stator=mLayer(g,'stator'),rotorL=mLayer(g,'rotor');
  const paint=new THREE.MeshStandardMaterial({color:0x334155,metalness:0.4,roughness:0.5});
  const ring=mLathe([[1.3,-1.2],[1.8,-1.2],[1.8,1.2],[1.3,1.2],[1.3,-1.2]],paint,56);ring.rotation.x=Math.PI/2;stator.add(tag(ring,'Корпус статора','stator'));
  stator.add(tag(at(mCyl(1.8,1.8,0.15,paint,48),0,0,-1.25,Math.PI/2),'Задняя крышка','stator'));
  for(let i=0;i<6;i++){
    const a=i/6*Math.PI*2+Math.PI/6;
    stator.add(tag(at(mBox(0.5,0.35,2.0,M.metals.lamination),Math.cos(a)*1.12,Math.sin(a)*1.12,0,0,0,a+Math.PI/2),'Полюс статора','stator'));
    const c=at(mTor(0.32,0.1,M.metals.enamel,8,24),Math.cos(a)*1.12,Math.sin(a)*1.12,0.95);stator.add(tag(c,'Катушка обмотки статора','stator'));
  }
  [-1.2,1.2].forEach(x=>stator.add(tag(at(mBox(0.5,0.4,2.4,paint),x,-1.95,0),'Опоры','stator')));
  stator.add(tag(at(mRBox(1.8,0.7,0.8,0.08,M.plastics.whiteDIN),2.6,-1.4,0.5),'Клеммник L / N / PE','stator'));
  [[2.0,'L',0x8b5a2b],[2.6,'N',0x2563eb],[3.2,'PE',null]].forEach(([x,t,c])=>{
    stator.add(tag(at(mScrew(0.16,M.metals.nickel,'cross'),x,-1.03,0.6),'Клемма '+t,'stator'));
    stator.add(at(mLabel(t,0.4,0.25,{fg:t==='PE'?'#15803d':'#0f172a'}),x,-1.4,0.905));
    stator.add(tag(mTube([[x,-1.05,0.35],[x-0.4,-0.6,0.1],[1.3,-0.6,0.4],[1.1,-0.4,0.9]],0.06,c===null?peStripeMat():wireMat(c),30,8),'Провод '+t,'stator'));
  });
  const rotor=new THREE.Group();rotorL.add(rotor);
  rotor.add(tag(at(mBox(0.7,0.95,1.7,M.plastics.redTerminal),0,0.48,0),'Ротор: полюс N','rotor'));
  rotor.add(tag(at(mBox(0.7,0.95,1.7,M.plastics.blueTerminal),0,-0.48,0),'Ротор: полюс S','rotor'));
  rotor.add(at(mLabel('N',0.5,0.5,{fg:'#fff'}),0,0.5,0.86));rotor.add(at(mLabel('S',0.5,0.5,{fg:'#fff'}),0,-0.5,0.86));
  rotor.add(tag(at(mCyl(0.15,0.15,3.4,M.metals.steel,16),0,0,0.2,Math.PI/2),'Вал ротора','rotor'));
  mAnchor(g,'stator',2.6,-1.0,0.9);mAnchor(g,'rotor',0,0.9,0.9,rotor);mAnchor(g,'t1',2.0,-0.95,0.6);mAnchor(g,'t2',2.6,-0.95,0.6);
  g.userData.path=[V3(2.0,-0.95,0.6),V3(1.6,-0.6,0.1),V3(1.3,-0.6,0.4),V3(1.12,0,0.95),V3(0,1.12,0.95),V3(-1.12,0,0.95),V3(0,-1.12,0.95),V3(1.3,-0.6,0.4),V3(2.6,-0.95,0.6)];
  g.userData.state.running=true;
  g.userData.anims.push((dt,t,st)=>{if(st.running!==false)rotor.rotation.z+=Math.min(dt,0.05)*5;});
  return g;
}

/* ===================================================================== */
/* 18. PROTECTIVE EARTH ELECTRODE (soil cross-section)                     */
/* ===================================================================== */
function createGroundModel(o){
  const M=ensureM3D(),g=mkModel('ground',[0.45,0.25,1]);
  const soil=mLayer(g,'soil'),rod=mLayer(g,'rod'),clamp=mLayer(g,'clamp'),bus=mLayer(g,'pe_bus'),rings=mLayer(g,'rings');
  [[0.15,0,M.plastics.grass,'Дёрн'],[1.45,-0.15,M.plastics.soilLoam,'Суглинок'],[1.6,-1.6,M.plastics.soilClay,'Глина (хорошо проводит)'],[1.3,-3.2,M.plastics.soilGravel,'Гравий']].forEach(([h,top,mat,nm])=>{
    soil.add(tag(at(mBox(7.5,h,2.4,mat),0,top-h/2,-1.2),'Грунт: '+nm,'rings'));
  });
  soil.add(at(mLabel('ГРУНТ (разрез)',2.2,0.4,{fg:'#fde68a'}),-2.4,-0.6,0.01));
  rod.add(tag(at(mCyl(0.16,0.16,4.4,M.metals.copper,24),0,-1.7,0),'Омеднённый стальной стержень Ø16','rod'));
  rod.add(tag(at(new THREE.Mesh(new THREE.ConeGeometry(0.16,0.45,24),M.metals.steel),0,-4.12,0,Math.PI),'Наконечник','rod'));
  rod.add(tag(at(mCyl(0.22,0.22,0.5,M.metals.brass,24),0,-1.9,0),'Соединительная муфта','rod'));
  rod.add(tag(at(mCyl(0.2,0.2,0.12,M.metals.steel,24),0,0.55,0),'Ударная головка','rod'));
  clamp.add(tag(at(mBox(0.7,0.5,0.6,M.metals.brass),0,0.25,0),'Латунный зажим','clamp'));
  [-0.15,0.15].forEach(y=>clamp.add(tag(at(mScrew(0.13,M.metals.steel),0.45,0.25+y*0.9,0,0,0,-Math.PI/2),'Болт M10 зажима','clamp')));
  bus.add(tag(mTube([[0.3,0.3,0],[0.9,0.6,0.1],[1.2,1.6,0.1],[1.8,2.6,0]],0.1,peStripeMat(),40,10),'Проводник PE (жёлто-зелёный)','pe_bus'));
  bus.add(tag(at(mBox(3.0,1.8,0.12,M.plastics.greyDIN),2.6,3.0,-0.3),'Стена здания','pe_bus'));
  bus.add(tag(at(mBox(2.2,0.35,0.3,M.metals.copper),2.6,2.7,0),'Главная заземляющая шина','pe_bus'));
  [1.8,2.3,2.8,3.3].forEach(x=>bus.add(tag(at(mScrew(0.11,M.metals.steel),x,2.88,0),'Болт ГЗШ','pe_bus')));
  bus.add(at(mLabel('ГЗШ  ⏚',1.2,0.35,{fg:'#15803d',bg:'#fef9c3'}),2.6,3.35,-0.23));
  for(let i=0;i<4;i++){
    const r=0.7+i*0.75,m=new THREE.MeshBasicMaterial({color:0x67e8f9,transparent:true,opacity:0.45-i*0.09,side:THREE.DoubleSide,depthWrite:false});
    rings.add(tag(at(new THREE.Mesh(new THREE.RingGeometry(r-0.05,r+0.05,48,1,0,Math.PI),m),0,0.02,0,Math.PI/2,0,Math.PI),'Зона растекания тока (эквипотенциали)','rings'));
  }
  mAnchor(g,'rod',0.17,-2.8,0.1);mAnchor(g,'clamp',0.36,0.25,0.3);mAnchor(g,'rings',2.2,0.03,-0.6);mAnchor(g,'pe_bus',1.2,1.6,0.15);
  mAnchor(g,'t1',2.6,2.9,0.15);mAnchor(g,'t2',0,-4.3,0);
  g.userData.path=[V3(2.6,2.7,0),V3(1.8,2.6,0),V3(1.2,1.6,0.1),V3(0.9,0.6,0.1),V3(0.3,0.3,0),V3(0,0.25,0),V3(0,-1.9,0),V3(0,-4.2,0)];
  g.position.y=0.6;
  return g;
}

/* ===================================================================== */
/* 19. MAIN EARTHING BUSBAR (ГЗШ) on a DIN rail                            */
/* ===================================================================== */
function createPEBusModel(o){
  const M=ensureM3D(),g=mkModel('pe_bus',[0.3,0.45,1]);
  const ins=mLayer(g,'insulators'),bar=mLayer(g,'bar'),terms=mLayer(g,'terminals'),cab=mLayer(g,'cables');
  const rs=new THREE.Shape();rs.moveTo(-0.7,0);rs.lineTo(-0.7,0.1);rs.lineTo(-0.45,0.1);rs.lineTo(-0.45,0.5);rs.lineTo(0.45,0.5);rs.lineTo(0.45,0.1);rs.lineTo(0.7,0.1);rs.lineTo(0.7,0);rs.lineTo(0.35,0);rs.lineTo(0.35,0.42);rs.lineTo(-0.35,0.42);rs.lineTo(-0.35,0);rs.lineTo(-0.7,0);
  const rail=new THREE.Mesh(new THREE.ExtrudeGeometry(rs,{depth:7.4,bevelEnabled:false}),M.metals.zinc);rail.rotation.y=Math.PI/2;rail.position.set(-3.7,0,-1.0);
  ins.add(tag(rail,'DIN-рейка 35 мм','insulators'));
  [-2.6,2.6].forEach(x=>{
    const st=mLathe([[0.32,0],[0.38,0.08],[0.3,0.16],[0.38,0.24],[0.3,0.32],[0.38,0.4],[0.32,0.5],[0.0001,0.5]],M.plastics.yellowAccent,32);
    st.rotation.x=Math.PI/2;st.position.set(x,0,-0.5);ins.add(tag(st,'Изолятор-держатель','insulators'));
  });
  bar.add(tag(at(mRBox(6.6,0.9,0.35,0.05,M.metals.copper),0,0,0.17),'Медная шина 20×5 мм','bar'));
  bar.add(at(mLabel('PE ⏚',0.9,0.45,{fg:'#15803d',bg:'#fef08a'}),0,0,0.36));
  const xs=[-2.9,-2.2,-1.5,-0.8,0.8,1.5,2.2,2.9];
  xs.forEach(x=>{
    terms.add(tag(at(mScrew(0.17,M.metals.nickel,'cross'),x,0,0.56,Math.PI/2),'Винт M6','terminals'));
    terms.add(tag(at(mTor(0.2,0.04,M.metals.steel,6,20),x,0,0.42),'Гровер-шайба','terminals'));
  });
  xs.forEach((x,i)=>{
    if(i===3||i===4)return;
    const up=i%2===0,c=up?[[x,0,0.38],[x,0.6,0.55],[x+(x<0?-0.25:0.25),1.8,0.4],[x+(x<0?-0.4:0.4),2.6,0.2]]:[[x,0,0.38],[x,-0.6,0.55],[x+(x<0?-0.25:0.25),-1.8,0.4],[x+(x<0?-0.4:0.4),-2.6,0.2]];
    cab.add(tag(mTube(c,0.09,peStripeMat(),30,10),'Защитный проводник PE прибора','cables'));
    cab.add(tag(at(mTor(0.17,0.05,M.metals.tin,6,20),x,0,0.4),'Кольцевой наконечник','cables'));
  });
  cab.add(tag(mTube([[0,-0.4,0.3],[0,-1.4,0.5],[0.2,-2.8,0.3]],0.16,peStripeMat(),30,10),'Магистраль к заземлителю','cables'));
  mAnchor(g,'bar',0,0.47,0.3);mAnchor(g,'terminals',-2.2,0.2,0.6);mAnchor(g,'cables',1.6,1.5,0.5);mAnchor(g,'insulators',2.6,0.45,-0.4);
  mAnchor(g,'t1',-2.9,0,0.6);mAnchor(g,'t2',0.2,-2.8,0.3);
  g.userData.path=[V3(-3.3,2.6,0.2),V3(-3.1,1.8,0.4),V3(-2.9,0.6,0.55),V3(-2.9,0,0.4),V3(0,0,0.4),V3(0,-1.4,0.5),V3(0.2,-2.8,0.3)];
  return g;
}

/* ===================================================================== */
/* PRACTICE-BENCH PROPS: 3×AA holder, mains block, digital multimeter       */
/* ===================================================================== */
function createAAPackModel(){
  const M=ensureM3D(),g=mkModel('aapack');
  g.add(tag(at(mRBox(2.7,0.7,2.1,0.12,M.plastics.carbonBlack),0,0,0),'Батарейный отсек 3×AA','src'));
  const cellMat=new THREE.MeshStandardMaterial({color:0x1d4ed8,roughness:0.35,metalness:0.3});
  [-0.62,0,0.62].forEach((z,i)=>{
    g.add(tag(at(mCyl(0.27,0.27,2.0,cellMat,24),0,0.32,z,0,0,Math.PI/2),'Элемент AA 1,5 В','src'));
    g.add(tag(at(mCyl(0.27,0.27,0.45,M.metals.aluminium,24),(i%2?-1:1)*0.78,0.32,z,0,0,Math.PI/2),'Элемент AA 1,5 В','src'));
    g.add(tag(at(mCyl(0.1,0.1,0.08,M.metals.nickel,12),(i%2?-1:1)*1.04,0.32,z,0,0,Math.PI/2),'Плюсовой вывод','src'));
  });
  g.add(at(mLabel('3×AA = 4,5 В',1.6,0.32,{fg:'#e2e8f0'}),0,0.36,1.06));
  mAnchor(g,'t2',1.3,0.2,-0.62);mAnchor(g,'t1',1.3,0.2,0.62);
  g.userData.path=[V3(1.3,0.2,0.62),V3(0,0.32,0.62),V3(-1.1,0.32,0),V3(1.1,0.32,0),V3(0,0.32,-0.62),V3(1.3,0.2,-0.62)];
  return g;
}
function createMainsBlockModel(label){
  const M=ensureM3D(),g=mkModel('mains');
  g.add(tag(at(mRBox(3.0,1.0,1.6,0.1,M.plastics.greyDIN),0,0,0),'Вводной клеммник','src'));
  g.add(at(mLabel(label||'~230 В  50 Гц',2.4,0.32,{fg:'#0f172a'}),0,0.12,0.81));
  [[-0.9,'N'],[0,'L'],[0.9,'PE']].forEach(([x,t])=>{
    g.add(tag(at(mScrew(0.16,M.metals.nickel,'cross'),x,0.52,0.2),'Клемма '+t,'src'));
    g.add(at(mLabel(t,0.4,0.24,{fg:t==='PE'?'#15803d':(t==='L'?'#92400e':'#1d4ed8')}),x,-0.28,0.81));
  });
  mAnchor(g,'t1',-0.9,0.6,0.2);mAnchor(g,'t2',0,0.6,0.2);mAnchor(g,'pe',0.9,0.6,0.2);
  g.userData.path=[V3(-0.9,0.6,0.2),V3(-0.9,0,0),V3(0,0,0),V3(0,0.6,0.2)];
  return g;
}
function createDMMModel(){
  const M=ensureM3D(),g=mkModel('dmm');
  g.add(tag(at(mRBox(2.9,0.5,4.3,0.3,M.plastics.yellowDMM),0,0,0),'Мультиметр','dmm'));
  g.add(at(mRBox(2.4,0.1,3.7,0.2,M.plastics.slateBase),0,0.24,0));
  const lcd=canvasTex(320,128,()=>{});
  const lcdMesh=at(new THREE.Mesh(new THREE.PlaneGeometry(2.0,0.8),new THREE.MeshBasicMaterial({map:lcd})),0,0.3,-1.25,-Math.PI/2);g.add(tag(lcdMesh,'Дисплей мультиметра','dmm'));
  g.add(tag(at(mCyl(0.65,0.68,0.22,M.plastics.carbonBlack,32),0,0.38,0.25),'Переключатель режимов','dmm'));
  g.add(at(mBox(0.12,0.05,0.75,M.plastics.pureWhite),0,0.5,0.0,0,0.5,0));
  g.add(at(mLabel('V⎓  V~  A  Ω',2.0,0.3,{fg:'#e2e8f0',weight:700}),0,0.3,1.05,-Math.PI/2));
  [[-0.65,0x111111,'COM'],[0.0,0xdc2626,'VΩ'],[0.65,0xdc2626,'10A']].forEach(([x,c,t])=>{
    g.add(tag(at(mCyl(0.16,0.16,0.08,new THREE.MeshStandardMaterial({color:c,roughness:0.4}),16),x,0.3,1.6),'Гнездо '+t,'dmm'));
    g.add(at(mLabel(t,0.5,0.2,{fg:'#e2e8f0'}),x,0.31,1.85,-Math.PI/2));
  });
  mAnchor(g,'jackCom',-0.65,0.34,1.6);mAnchor(g,'jackV',0,0.34,1.6);
  g.userData.setReading=function(main,sub,accent){
    const x=lcd.userData.ctx,W=320,H=128;
    x.fillStyle='#b9c7a6';x.fillRect(0,0,W,H);
    x.fillStyle='#1f2a16';x.font='bold 66px "Courier New",monospace';x.textAlign='right';x.textBaseline='middle';x.fillText(main,W-58,H/2+4);
    x.font='bold 30px Arial';x.textAlign='left';x.fillText(sub||'',W-52,H/2+8);
    if(accent){x.font='bold 18px Arial';x.fillText(accent,10,20);}
    lcd.needsUpdate=true;
  };
  g.userData.setReading('0.00','V','DC');
  return g;
}

/* ===================================================================== */
/* MASTER DISPATCHER                                                        */
/* ===================================================================== */
function buildProcedural3DModel(type,options){
  options=options||{};
  if(!ensureM3D())return new THREE.Group();
  let g;
  switch(type){
    case 'resistor':g=createResistorModel(options);break;
    case 'diode':g=createDiodeModel(options);break;
    case 'led':g=createLEDModel(options);break;
    case 'ground':g=createGroundModel(options);break;
    case 'pe_bus':g=createPEBusModel(options);break;
    case 'battery':g=createBatteryModel(options);break;
    case 'lamp':g=createLampModel(options);break;
    case 'motor':g=createMotorModel(options);break;
    case 'breaker':g=createBreakerModel(options);break;
    case 'relay':g=createRelayModel(options);break;
    case 'contactor':g=createContactorModel(options);break;
    case 'switch':g=createSwitchModel(options);break;
    case 'button':g=createButtonModel(options);break;
    case 'fuse':g=createFuseModel(options);break;
    case 'ammeter':g=createMeterModel('A',options);break;
    case 'voltmeter':g=createMeterModel('V',options);break;
    case 'scope':g=createScopeModel(options);break;
    case 'capacitor':g=createCapacitorModel(options);break;
    case 'inductor':g=createInductorModel(options);break;
    case 'acsource':g=createACGeneratorModel(options);break;
    case 'aapack':g=createAAPackModel();break;
    case 'mains':g=createMainsBlockModel(options.label);break;
    case 'dmm':g=createDMMModel();break;
    default:{
      if(typeof MODEL_EXTRA!=='undefined'&&MODEL_EXTRA[type]){g=MODEL_EXTRA[type](options);break;}
      g=mkModel(type||'unknown');
      g.add(mRBox(3.6,2.0,2.2,0.2,ensureM3D().plastics.darkCase));
    }
  }
  // legacy options: layer visibility map & cutaway flag
  const ud=g.userData;
  if(options.layers){
    for(const id in options.layers)if(ud.layers[id])setModelLayer(g,id,options.layers[id]===false?(ud.shells[id]?'xray':'off'):'on');
  }else if(options.cutaway){
    for(const id in ud.shells)setModelLayer(g,id,'xray');
  }
  // legacy state from the workbench simulator
  const s=options.state||{};
  const st={};
  if(s.lit!==undefined){st.lit=!!s.lit;st.brightness=s.lit?1:0;}
  if(s.motors!==undefined)st.running=!!s.motors;
  if(s.on!==undefined){st.on=!!s.on;st.pressed=!!s.on;st.energized=!!s.on;}
  if(s.tripped!==undefined)st.tripped=!!s.tripped;
  if(s.readA!==undefined)st.readA=+s.readA||0;
  if(s.readV!==undefined)st.readV=+s.readV||0;
  if(s.blown!==undefined)st.blown=!!s.blown;
  for(const k in s)if(st[k]===undefined&&!(k in {lit:1,motors:1,on:1,tripped:1,readA:1,readV:1}))st[k]=s[k];
  if(s.energized!==undefined)st.energized=!!s.energized;
  ud.setState(st);
  ud.tick(10,0); // snap every animation to the initial state
  return g;
}
"""
