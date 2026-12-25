# -*- coding: utf-8 -*-
"""
«Щиток» — apartment distribution board assembled in 3D.
Put devices on a DIN rail (wrong ratings are available as traps) and drag them
along it; wire them by dragging (or clicking) from terminal to terminal — wires are
laid out in cable channels around the devices so the board stays readable; the rule
check updates live and shows each mistake on the board; then power it up and run
leak / overload / short-circuit tests. Every edit can be undone (Ctrl+Z / Ctrl+Y).
"""

BOARD_JS = r"""
/* ================= APARTMENT DISTRIBUTION BOARD (3D) ================= */
let BD_SLOTS=14;
const BD_SLOT=1.8,BD_RAIL_Y=1.5,BD_BUS=8;
const BD_TOPY=2.75+0.38,BD_BOTY=-2.75-0.38,BD_NBUS_Y=-4.15,BD_PEBUS_Y=-5.4;
const BD_DEV={
  qf2:{name:'Вводной автомат 2P C40',short:'Вводной QF',chip:'Вводной 2P C40',kind:'qf2',slots:2,In:40,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  meter:{name:'Счётчик 5(60) А',short:'Счётчик',chip:'Счётчик 5(60) А',kind:'meter',slots:4,
    terms:{Lin:[-2.2,'top','L'],Nin:[2.2,'top','N'],Lout:[-2.2,'bottom','L'],Nout:[2.2,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  rcd40:{name:'УЗО 2P 40 А 30 мА',short:'УЗО 40 А',chip:'40 А',kind:'rcd',slots:2,In:40,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  rcd25:{name:'УЗО 2P 25 А 30 мА',short:'УЗО 25 А',chip:'25 А',kind:'rcd',slots:2,In:25,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]}
};
[6,10,16,25,32,40].forEach(I=>{BD_DEV['qf'+I]={name:'Автомат 1P C'+I,short:'C'+I,chip:'C'+I,kind:'qf1',slots:1,In:I,terms:{in:[0,'top','L'],out:[0,'bottom','L']},pairs:[['in','out']]};});
let BD_PAL=[
  {t:'Ввод и учёт',items:['qf2','meter']},
  {t:'УЗО 2P, 30 мА',items:['rcd40','rcd25']},
  {t:'Автоматы 1P',items:['qf6','qf10','qf16','qf25','qf32','qf40'],cls:'six'}
];
let BD_GROUPS=[
  {id:'light',name:'Свет',cable:'3×1,5 мм²',max:10,ok:[6,10],load:'освещение ≈ 1 кВт',x:-7,P:300},
  {id:'sock',name:'Розетки',cable:'3×2,5 мм²',max:16,ok:[16],load:'розетки до 3,5 кВт',x:0,P:1500},
  {id:'stove',name:'Плита',cable:'3×6 мм²',max:32,ok:[32],load:'плита 7 кВт ≈ 30 А',x:7,P:2000}
];
/* the board exists in several versions: the basic one, the modern one (parts_board2.py), troubleshooting (parts_board3.py)
   and the three-phase one (parts_board4.py) */
const BD_MODES={base:{slots:BD_SLOTS,pal:BD_PAL,groups:BD_GROUPS,store:'el_board',need:[6,10],title:'Щиток квартиры',
  task:'По порядку: вводной автомат, счётчик, УЗО 30 мА, а за ними свет, розетки и плита.'}};
let bdMode='base';
const bdHalf=()=>BD_SLOTS*BD_SLOT/2;
const BD_TERM_NAMES={Lin:'L вход (сверху)',Nin:'N вход (сверху)',Lout:'L выход (снизу)',Nout:'N выход (снизу)',in:'вход (сверху)',out:'выход (снизу)',PE:'PE (снизу)'};
let bdReady=false,bdScene,bdCam,bdRen,bdCtl,bdLast=0,bdTime=0;
let bd={devices:[],wires:[],next:1,powered:false,passed:false,log:[],results:null,energized:{}};
let bdG={},bdTerms={},bdSel=null,bdSelWire=null,bdPending=null,bdHoverT=null,bdHoverW=null,bdDrag=null,bdFocus=null,bdLive=false,bdShowPassed=false;
let bdHist=[],bdFuture=[],bdLiveKeys=new Set();
const bdDevCache={};
const bdRay=window.THREE?new THREE.Raycaster():null,bdPtr=window.THREE?new THREE.Vector2():null;
const bdWKey=w=>w.a+'|'+w.b;

function bdSave(){if(BD_MODES[bdMode].fault)return;try{localStorage.setItem(BD_MODES[bdMode].store,JSON.stringify({devices:bd.devices.map(d=>({id:d.id,type:d.type,slot:d.slot,on:d.on,tripped:d.tripped&&!d.uTrip})),wires:bd.wires.map(w=>({a:w.a,b:w.b})),next:bd.next}));}catch(e){}}
function bdLoad(){bd.U=230;if(BD_MODES[bdMode].enter){BD_MODES[bdMode].enter();return;}try{const s=JSON.parse(localStorage.getItem(BD_MODES[bdMode].store)||'null');if(s&&Array.isArray(s.devices)){bd.devices=s.devices.filter(d=>BD_DEV[d.type]);bd.wires=s.wires||[];bd.next=s.next||1;}}catch(e){}}
const bdSlotX=i=>-BD_SLOTS*BD_SLOT/2+BD_SLOT/2+i*BD_SLOT;
function bdDevX(d){return bdSlotX(d.slot)+(BD_DEV[d.type].slots-1)*BD_SLOT/2;}
function bdUsedSlots(){const u=new Array(BD_SLOTS).fill(false);bd.devices.forEach(d=>{for(let i=0;i<BD_DEV[d.type].slots;i++)u[d.slot+i]=true;});return u;}

/* ---------- undo / redo: snapshots of devices + wires ---------- */
function bdSnap(){return JSON.stringify({devices:bd.devices.map(d=>({id:d.id,type:d.type,slot:d.slot})),wires:bd.wires.map(w=>({a:w.a,b:w.b})),next:bd.next});}
function bdPush(snap){bdHist.push(snap||bdSnap());if(bdHist.length>100)bdHist.shift();bdFuture=[];}
function bdRestore(s){
  const o=JSON.parse(s),cur={};bd.devices.forEach(d=>cur[d.id]=d);
  bd.devices=o.devices.map(d=>{const c=cur[d.id]&&cur[d.id].type===d.type?cur[d.id]:null;return{id:d.id,type:d.type,slot:d.slot,on:c?c.on:true,tripped:c?c.tripped:false,uTrip:c?c.uTrip:false};});
  bd.wires=o.wires;bd.next=o.next;
}
function bdUndoLast(){if(!bdHist.length){toast('Нечего отменять');return;}bdFuture.push(bdSnap());bdRestore(bdHist.pop());bdAfterHistory();}
function bdRedo(){if(!bdFuture.length){toast('Нечего возвращать');return;}bdHist.push(bdSnap());bdRestore(bdFuture.pop());bdAfterHistory();}
function bdAfterHistory(){
  bdPending=null;bdHoverW=null;bdRubberOff();
  if(bdSel&&!bd.devices.some(d=>d.id===bdSel))bdSel=null;
  if(bdSelWire&&!bd.wires.some(w=>bdWKey(w)===bdSelWire))bdSelWire=null;
  bdRebuild();bdChanged();bdRender();
}

/* ---------- scene ---------- */
function bdInit(){
  const vp=$('bdViewport');if(!vp)return;
  if(!window.THREE){vp.insertAdjacentHTML('beforeend','<div class="an-nogl">Не удалось загрузить three.js — проверь интернет.</div>');return;}
  ensureM3D();
  const w=vp.clientWidth||900,h=vp.clientHeight||600;
  bdScene=new THREE.Scene();
  bdCam=new THREE.PerspectiveCamera(36,w/h,0.1,400);
  bdRen=new THREE.WebGLRenderer({canvas:$('bdCanvas'),antialias:true,alpha:true});
  bdRen.setPixelRatio(glRatio());guardGL(bdRen);drawBehind(bdRen,bdCam,$('bdFree'));
  try{const pm=new THREE.PMREMGenerator(bdRen);bdScene.environment=pm.fromScene(anMakeEnvScene(),0.04).texture;pm.dispose();}catch(e){}
  bdScene.add(new THREE.HemisphereLight(0xffffff,0x6b6f73,0.6));
  const k=new THREE.DirectionalLight(0xffffff,0.8);k.position.set(6,12,16);bdScene.add(k);
  const f=new THREE.DirectionalLight(0xffffff,0.3);f.position.set(-10,-4,8);bdScene.add(f);
  if(THREE.OrbitControls){
    bdCtl=new THREE.OrbitControls(bdCam,bdRen.domElement);bdCtl.enableDamping=true;bdCtl.dampingFactor=0.1;
    bdCtl.minAzimuthAngle=-0.75;bdCtl.maxAzimuthAngle=0.75;bdCtl.minPolarAngle=0.9;bdCtl.maxPolarAngle=2.1;bdCtl.minDistance=8;bdCtl.maxDistance=220;
  }
  bdBuildStatic();
  ['devices','wires','terms','marks','fx'].forEach(n=>{bdG[n]=new THREE.Group();bdScene.add(bdG[n]);});
  const c=bdRen.domElement;
  // capture phase: decide before OrbitControls whether this press drags a wire / a device or rotates the view
  c.addEventListener('pointerdown',bdOnDown,true);
  c.addEventListener('pointermove',bdOnMove);
  c.addEventListener('pointerup',bdOnUp);
  c.addEventListener('pointercancel',bdOnCancel);
  c.addEventListener('pointerleave',()=>{if(bdDrag)return;bdTipHide();if(bdHoverT||bdHoverW){bdHoverT=null;bdHoverW=null;bdRefreshTerms();bdApplyWireMats();}if(bdPending)bdRubberOff();});
  c.addEventListener('dblclick',bdOnDbl);
  c.addEventListener('contextmenu',e=>e.preventDefault());
  window.addEventListener('keydown',bdKey);
  if(window.ResizeObserver)new ResizeObserver(bdResize).observe(vp);
  bdLoad();bdReady=true;bdModeUI();bdRebuild();bdAfterEnter();bdPhoneSync();
  requestAnimationFrame(bdLoop);
}
const bdBox=()=>bdPh()?bdRen.domElement:$('bdFree');   // the place the board is shown in
function bdResize(){
  const vp=$('bdViewport');if(!vp||!bdRen)return;
  if(!bdPh()){
    // the view nobody has moved keeps fitting the window, a moved one stays as it is
    const p=bdCam.position,still=bdFitP&&!bdFlyTo&&Math.abs(p.x)<0.05&&Math.abs(p.y-bdFitP.y)<0.05&&Math.abs(bdDist()-bdFitP.d)<0.05;
    drawBehind(bdRen,bdCam,$('bdFree'));if(still)bdFit();return;
  }
  const w=vp.clientWidth,h=vp.clientHeight;if(!w||!h)return;
  // on a phone the picture stays in its block, and the scale stays the same when the panel opens or closes
  const near=bdFitP&&!bdFlyTo&&bdDist()<bdFitP.d*0.93;
  bdRen.domElement.style.cssText+=';position:absolute;left:0;top:0;width:100%;height:100%';
  bdCam.aspect=w/h;bdViewShift(w,h);bdCam.updateProjectionMatrix();bdRen.setSize(w,h,false);
  if(near){const t=bdCtl?bdCtl.target:V3(0,0,0);bdPlaceCam(t.x,t.y,bdDist()*h/(bdFitP.h||h));bdFitP=bdFitPos();}else bdFit();
}
function bdFitPos(){
  const c=bdBox(),I=bdInset(),free=bdPh()?Math.max(0.3,(c.clientHeight-I.t-I.b)/c.clientHeight):1;
  const vf=THREE.MathUtils.degToRad(bdCam.fov)/2,hf=Math.atan(Math.tan(vf)*bdCam.aspect);
  const M=BD_MODES[bdMode],y=M.viewY||-0.5,d=Math.max((bdHalf()+2.9+(M.pad||0))/Math.tan(hf),(13-y)/Math.tan(vf)/free)*1.02;
  return{y,d,h:c.clientHeight};
}
function bdFit(){if(!bdCam)return;bdFlyTo=null;bdFitP=bdFitPos();bdPlaceCam(0,bdFitP.y,bdFitP.d);}
function bdBuildStatic(){
  const M=ensureM3D(),g=new THREE.Group(),H=bdHalf(),ix=-H+0.4+((BD_MODES[bdMode].inT||[0,0,0]).length-1)*0.4,pad=BD_MODES[bdMode].pad||0;
  if(bdG.static){bdScene.remove(bdG.static);bdDispose(bdG.static);}
  bdG.static=g;bdScene.add(g);
  g.add(at(mRBox(2*(H+pad)+4.8,21,0.6,0.5,new THREE.MeshStandardMaterial({color:BD_MODES[bdMode].panel?0x6a6e71:0x868a8d,roughness:0.7})),0,0.5,-2.8));
  g.add(at(mRBox(2*(H+pad)+5.8,22,0.4,0.6,new THREE.MeshStandardMaterial({color:0x8d9092,roughness:0.6})),0,0.5,-3.1));
  // DIN rail
  const rs=new THREE.Shape();rs.moveTo(-0.7,0);rs.lineTo(-0.7,0.1);rs.lineTo(-0.45,0.1);rs.lineTo(-0.45,0.5);rs.lineTo(0.45,0.5);rs.lineTo(0.45,0.1);rs.lineTo(0.7,0.1);rs.lineTo(0.7,0);rs.lineTo(0.35,0);rs.lineTo(0.35,0.42);rs.lineTo(-0.35,0.42);rs.lineTo(-0.35,0);rs.lineTo(-0.7,0);
  const rail=new THREE.Mesh(new THREE.ExtrudeGeometry(rs,{depth:BD_SLOTS*BD_SLOT+1.2,bevelEnabled:false}),M.metals.zinc);
  rail.rotation.y=Math.PI/2;rail.rotation.z=Math.PI/2;rail.position.set(-(BD_SLOTS*BD_SLOT+1.2)/2,BD_RAIL_Y,-2.5);g.add(rail);
  for(let i=0;i<=BD_SLOTS;i++)g.add(at(mBox(0.03,0.5,0.02,new THREE.MeshBasicMaterial({color:0x64748b})),bdSlotX(0)-BD_SLOT/2+i*BD_SLOT,BD_RAIL_Y-3.3,-2.45));
  // N and PE busbars (PE screws are offset half a step so wires pass between them)
  [['N',BD_NBUS_Y,0x2563eb,0,'#1d4ed8',-7.6],['PE',BD_PEBUS_Y,0x16a34a,0.75,'#15803d',-6.85]].forEach(([t,y,c,cx,bg,lx])=>{
    g.add(at(mBox(13.2,0.5,0.5,new THREE.MeshStandardMaterial({color:c,roughness:0.5})),cx,y,-2.25));
    g.add(at(mBox(12.4,0.32,0.3,M.metals.brass),cx,y+0.12,-1.9));
    g.add(at(mLabel('Шина '+t,1.8,0.42,{fg:'#fff',bg}),lx,y,-1.98));
  });
  // incoming cable
  g.add(mTube([[ix,11.5,-1.5],[ix,9.6,-1.5],[ix,8.9,-1.4]],0.42,M.plastics.carbonBlack,16,12));
  g.add(at(mLabel(BD_MODES[bdMode].inLabel||'ВВОД ~230 В\nL, N, PE',3.2,0.9,{fg:'#0f172a',bg:'#fef3c7'}),ix+3.8,9.6,-2.45));
  BD_GROUPS.forEach(gr=>{
    g.add(mTube([[gr.x,-7.9,-1.4],[gr.x,-8.9,-1.5],[gr.x,-10.6,-1.5]],0.36,M.plastics.pureWhite,12,10));
    g.add(at(mLabel(gr.name.toUpperCase()+'\n'+gr.cable,3.6,1.0,{fg:'#0f172a',bg:'#e0f2fe'}),gr.x+2.7,-9.2,-2.45));
  });
  // loads in the apartment
  const lamp=buildProcedural3DModel('lamp',{});lamp.scale.setScalar(0.45);lamp.position.set(BD_GROUPS[0].x,-12.4,-1.5);g.add(lamp);
  const sock=buildProcedural3DModel('socket',{state:{plug:true}});sock.scale.setScalar(0.42);sock.position.set(BD_GROUPS[1].x,-12.4,-1.6);g.add(sock);
  const stove=new THREE.Group();stove.position.set(BD_GROUPS[2].x,-12.4,-1.6);g.add(stove);
  stove.add(at(mRBox(3.0,1.8,0.5,0.15,M.plastics.pureWhite),0,0,0));
  const burners=[];[[-0.7,0.4],[0.7,0.4],[-0.7,-0.4],[0.7,-0.4]].forEach(([x,y])=>{const m=new THREE.MeshStandardMaterial({color:0x111827,emissive:0xff3300,emissiveIntensity:0});burners.push(m);stove.add(at(mCyl(0.32,0.32,0.08,m,24),x,y,0.3,Math.PI/2));});
  bdG.loads={light:lamp,sock:sock,stove:{burners}};
  if(BD_MODES[bdMode].buildLoads)BD_MODES[bdMode].buildLoads(g,bdG.loads);
}
/* ---------- devices & terminals ---------- */
function bdLabelOn(group,text,x){group.add(at(mLabel(text,1.25,0.46,{fg:'#0f172a',bg:'#eef1f4'}),x,-0.75,2.115));}
function createDinMeterModel(){
  const M=ensureM3D(),g=mkModel('dinmeter');
  g.add(tag(at(mRBox(7.1,5.4,2.7,0.16,M.plastics.whiteDIN),0,0,-0.75),'Счётчик (DIN, 4 модуля)'));
  g.add(tag(at(mRBox(7.1,2.8,1.4,0.16,M.plastics.whiteDIN),0,0,1.3),'Счётчик (DIN, 4 модуля)'));
  const lcd=canvasTex(320,96,()=>{});g.add(at(new THREE.Mesh(new THREE.PlaneGeometry(3.6,1.08),new THREE.MeshBasicMaterial({map:lcd})),-0.8,0.45,2.01));
  const led=new THREE.MeshBasicMaterial({color:0x330000});g.add(at(mCyl(0.13,0.13,0.05,led,14),2.1,0.45,2.02,Math.PI/2));
  g.add(at(mLabel('230 В 5(60) А  1600 имп/кВт·ч',4.8,0.4,{fg:'#334155',weight:600}),0,-0.85,2.005));
  [-2.2,2.2].forEach(x=>[2.15,-2.15].forEach(y=>{g.add(at(mBox(0.9,0.55,0.9,M.metals.brass),x,y,-0.1));g.add(at(mScrew(0.27,M.metals.nickel,'cross'),x,y,0.63,Math.PI/2));}));
  let kwh=1234.5,blink=0,last='';
  g.userData.anims.push((dt,t,st)=>{
    const P=st.power||0;kwh+=P*dt/3600/1000*60;blink+=dt*P*1600/3600/1000*20;led.color.setHex(P>0&&(blink%1)<0.25?0xff2222:0x330000);
    const s=kwh.toFixed(1);if(s!==last){last=s;const x=lcd.userData.ctx;x.fillStyle='#b9c7a6';x.fillRect(0,0,320,96);x.fillStyle='#1f2a16';x.font='bold 50px "Courier New",monospace';x.textAlign='right';x.textBaseline='middle';x.fillText(s.padStart(7,'0'),258,52);x.font='bold 20px Arial';x.fillText('kWh',314,62);lcd.needsUpdate=true;}
  });
  return g;
}
function bdMakeDevice(d){
  const def=BD_DEV[d.type],g=new THREE.Group();g.userData.bdDev=d.id;g.userData.bdType=d.type;g.userData.models=[];
  const add=m=>{g.add(m);g.userData.models.push(m);return m;};
  if(def.make)def.make(g,add,def);
  else if(def.kind==='qf1'){add(createBreakerModel());bdLabelOn(g,'C'+def.In,0);}
  else if(def.kind==='qf2'){[-0.9,0.9].forEach(x=>{const m=add(createBreakerModel());m.position.x=x;});g.add(at(mBox(1.2,0.18,0.25,ensureM3D().plastics.carbonBlack),0,0.15,2.75));bdLabelOn(g,'C40',-0.9);bdLabelOn(g,'2P',0.9);}
  else if(def.kind==='rcd'){add(createRCDModel());g.add(at(mLabel('УЗО '+def.In+' A\nIΔn 30 mA',1.7,0.75,{fg:'#0f172a',bg:'#eef1f4'}),-0.75,-0.85,2.115));}
  else if(def.kind==='meter')add(createDinMeterModel());
  g.traverse(m=>{if(m.isMesh){m.userData.bdDev=d.id;if(!m.userData.part)m.userData.part=def.name;}});
  g.position.set(bdDevX(d),BD_RAIL_Y,0);
  return g;
}
function bdDispose(o){o.traverse(m=>{if(m.geometry)m.geometry.dispose();if(m.userData&&m.userData.isLabel&&m.material){if(m.material.map)m.material.map.dispose();m.material.dispose();}});}
function bdAddTerm(id,pos,role,side,name){
  const base=role==='L'||role==='L1'?0x8b5a2b:role==='L2'?0x15181d:role==='L3'?0x6f7887:(role==='N'?0x2563eb:(role==='PE'?0x16a34a:0x94a3b8));
  if(!bdG.termGeo)bdG.termGeo=new THREE.SphereGeometry(0.28,16,12);
  const m=new THREE.Mesh(bdG.termGeo,new THREE.MeshStandardMaterial({color:base,emissive:base,emissiveIntensity:0.45,roughness:0.4}));
  m.position.copy(pos);m.userData={bdTerm:id,role,side,name};bdG.terms.add(m);
  bdTerms[id]={pos:pos.clone(),role,side,name,base,mesh:m};
}
/* devices keep their 3D models between rebuilds: only new / changed ones are created */
function bdRebuild(){
  const keep={};
  bd.devices.forEach(d=>{
    let g=bdDevCache[d.id];
    if(!g||g.userData.bdType!==d.type){if(g){bdG.devices.remove(g);bdDispose(g);}g=bdMakeDevice(d);bdDevCache[d.id]=g;bdG.devices.add(g);}
    g.position.set(bdDevX(d),BD_RAIL_Y,0);d._g=g;keep[d.id]=1;
  });
  for(const id in bdDevCache)if(!keep[id]){bdG.devices.remove(bdDevCache[id]);bdDispose(bdDevCache[id]);delete bdDevCache[id];}
  while(bdG.terms.children.length){const m=bdG.terms.children[0];bdG.terms.remove(m);m.material.dispose();}
  bdTerms={};
  (BD_MODES[bdMode].inT||['L','N','PE']).forEach((r,i)=>bdAddTerm('in:'+r,V3(-bdHalf()+0.4+i*0.8,8.3,-1.2),r,'inc','Ввод: '+(r[0]==='L'?r+' — фаза':(r==='N'?'N — ноль':'PE — защитный'))));
  for(let i=0;i<BD_BUS;i++){bdAddTerm('nbus:'+i,V3(-5.25+i*1.5,BD_NBUS_Y+0.55,-1.85),'N','bus','Шина N');bdAddTerm('pebus:'+i,V3(-4.5+i*1.5,BD_PEBUS_Y+0.55,-1.85),'PE','bus','Шина PE');}
  BD_GROUPS.forEach(g=>(g.t||['L','N','PE']).forEach((r,i,a)=>bdAddTerm('g:'+g.id+':'+r,V3(g.x+(i-(a.length-1)/2)*0.75,-7.5,-1.3),r,'group',`Группа «${g.name}» (${g.cable}) — ${r}`)));
  bd.devices.forEach(d=>{
    const def=BD_DEV[d.type];
    for(const k in def.terms){const [dx,side,role]=def.terms[k];bdAddTerm(d.id+':'+k,V3(bdDevX(d)+dx,BD_RAIL_Y+(side==='top'?BD_TOPY:BD_BOTY),-0.1),role,side,`${def.short} — ${BD_TERM_NAMES[k]}`);}
  });
  bd.wires=bd.wires.filter(w=>bdTerms[w.a]&&bdTerms[w.b]);
  if(bdPending&&!bdTerms[bdPending])bdPending=null;
  bdRewire();bdApplyStates();bdRefreshTerms();bdUpdateMarks();
}
function bdWireRole(w){const a=bdTerms[w.a].role,b=bdTerms[w.b].role;return a==='PE'||b==='PE'?'PE':(a==='N'||b==='N'?'N':(BD_MODES[bdMode].ph3?bd3Role(w):'L'));}
const BD_WIRES={PE:['PE','жёлто-зелёный'],N:['N','синий'],L:['L','коричневый'],L1:['L1','коричневый'],L2:['L2','чёрный'],L3:['L3','серый']};
function bdWireCount(id){return bd.wires.filter(w=>w.a===id||w.b===id).length;}

/* ---------- wire routing: orthogonal runs in cable channels ----------
   Horizontal channels: TOP (above the devices), MID (between the devices and the N bus),
   LOW (between the PE bus and the outgoing cables). Wires change channel only in the
   side ducts or in free places on the rail, never across the face of a device. */
const BD_ZV=-0.15,BD_ZH=-0.55,BD_WR=0.085;
const BD_CH={top:{y0:5.3,dy:0.22,end:7.72},mid:{y0:-2.1,dy:-0.2,end:-3.1},low:{y0:-5.92,dy:-0.2,end:-6.92}};
function bdChY(ch,k,n){const c=BD_CH[ch],cap=Math.round((c.end-c.y0)/c.dy)+1;return c.y0+k*(n>cap?(c.end-c.y0)/(n-1):c.dy);}
function bdTermCh(id,other){
  const t=bdTerms[id];
  if(t.side==='top'||t.side==='inc')return 'top';
  if(t.side==='bottom')return 'mid';
  if(t.side==='group')return 'low';
  const os=bdTerms[other].side; // busbar: come from the side the other end is on
  if(id.startsWith('nbus'))return os==='group'||os==='bus'?'low':'mid';
  return os==='bottom'?'mid':'low';
}
function bdPassages(){
  const used=bdUsedSlots(),P=[{side:-1,x:-bdHalf()-0.9},{side:1,x:bdHalf()+0.9}];
  for(let i=0;i<BD_SLOTS;){if(used[i]){i++;continue;}let j=i;while(j<BD_SLOTS&&!used[j])j++;P.push({a:bdSlotX(i)-BD_SLOT/2+0.32,b:bdSlotX(j-1)+BD_SLOT/2-0.32});i=j;}
  return P;
}
function bdPassX(p,xa,xb){
  if(p.side)return{x:p.x,cost:Math.abs(xa-p.x)+Math.abs(xb-p.x)};
  const lo=Math.min(xa,xb),hi=Math.max(xa,xb),l=Math.max(lo,p.a),h=Math.min(hi,p.b);
  const x=l<=h?(l+h)/2:(hi<p.a?p.a:p.b);
  return{x,cost:Math.abs(xa-x)+Math.abs(xb-x)};
}
/* a wire going down past the busbars runs between their screws, not over them */
function bdDropX(x){if(x>-6&&x<6.75){const g0=-4.875;return g0+Math.round((x-g0)/0.75)*0.75;}return x;}
function bdRoute(){
  const P=bdPassages(),cnt={},idx={},R=[],ord={top:0,mid:1,low:2};
  bd.wires.forEach(w=>{cnt[w.a]=(cnt[w.a]||0)+1;cnt[w.b]=(cnt[w.b]||0)+1;});
  const fan=id=>{const k=idx[id]=(idx[id]||0)+1;return (k-1-(cnt[id]-1)/2)*0.2;};
  bd.wires.forEach(w=>{
    let A={id:w.a,t:bdTerms[w.a],ch:bdTermCh(w.a,w.b)},B={id:w.b,t:bdTerms[w.b],ch:bdTermCh(w.b,w.a)};
    if(ord[A.ch]>ord[B.ch]){const s=A;A=B;B=s;}
    A.x=A.t.pos.x+fan(A.id);B.x=B.t.pos.x+fan(B.id);
    const r={w,A,B,segs:[]};
    if(A.ch===B.ch){r.type='same';r.segs.push({ch:A.ch,a:A.x,b:B.x});}
    else if(A.ch==='mid'){r.type='drop';A.x=bdDropX(A.t.pos.x)+(A.x-A.t.pos.x);r.segs.push({ch:'low',a:A.x,b:B.x});}
    else{
      const pre=id=>id.startsWith('g:')?id.split(':').slice(0,2).join(':'):id.split(':')[0];
      r.type='pass';r.cands=P.map(p=>B.ch==='low'&&!p.side?null:bdPassX(p,A.x,B.x));
      r.bundle=[pre(A.id),pre(B.id)].sort().join('|')+'|'+A.ch+B.ch;
    }
    R.push(r);
  });
  // wires between the same two devices share one passage, so L and N run side by side
  const bundles={};R.forEach(r=>{if(r.type==='pass')(bundles[r.bundle]=bundles[r.bundle]||[]).push(r);});
  Object.values(bundles).forEach(W=>{
    let bi=0,bc=Infinity;
    P.forEach((p,i)=>{if(W.some(r=>!r.cands[i]))return;const c=W.reduce((s,r)=>s+r.cands[i].cost,0);if(c<bc){bc=c;bi=i;}});
    W.forEach(r=>{const c=r.cands[bi];r.pass=P[bi];r.px=c.x;r.segs.push({ch:r.A.ch,a:r.A.x,b:c.x},{ch:r.B.ch,a:c.x,b:r.B.x});});
  });
  // lanes in the horizontal channels: the shortest runs lie closest to the terminals
  ['top','mid','low'].forEach(ch=>{
    const S=[];R.forEach(r=>r.segs.forEach(s=>{if(s.ch===ch)S.push(s);}));
    S.sort((u,v)=>Math.abs(u.a-u.b)-Math.abs(v.a-v.b));
    const lanes=[];
    S.forEach(s=>{const lo=Math.min(s.a,s.b)-0.3,hi=Math.max(s.a,s.b)+0.3;let k=0;while(lanes[k]&&lanes[k].some(q=>lo<q[1]&&hi>q[0]))k++;(lanes[k]=lanes[k]||[]).push([lo,hi]);s.k=k;});
    S.forEach(s=>s.y=bdChY(ch,s.k,lanes.length));
  });
  // lanes in the vertical passages: wires lying higher in the TOP channel go further out
  P.forEach(p=>{
    const W=R.filter(r=>r.pass===p);if(!W.length)return;
    if(p.side){W.sort((u,v)=>u.segs[0].k-v.segs[0].k);const st=W.length>6?Math.max(0.12,1.3/(W.length-1)):0.24;W.forEach((r,i)=>r.px=p.x+p.side*i*st);}
    else{
      W.sort((u,v)=>u.px-v.px);
      for(let i=1;i<W.length;i++)W[i].px=Math.max(W[i].px,W[i-1].px+0.24);
      const over=W[W.length-1].px-p.b;if(over>0)W.forEach(r=>r.px-=over);
      if(W[0].px<p.a){const st=W.length>1?Math.min(0.24,(p.b-p.a)/(W.length-1)):0;W.forEach((r,i)=>r.px=p.a+i*st);}
    }
    W.forEach(r=>{r.segs[0].b=r.px;r.segs[1].a=r.px;});
  });
  return R;
}
function bdWirePts(r){
  const A=r.A,B=r.B,V=(x,y,z)=>new THREE.Vector3(x,y,z);
  const stub=(T,x,y)=>{const d=Math.sign(y-T.pos.y)||1;return V(x,T.pos.y+d*Math.min(0.42,Math.abs(y-T.pos.y)*0.6),BD_ZV);};
  const pts=[A.t.pos.clone()];
  if(r.type==='pass'){
    const y1=r.segs[0].y,y2=r.segs[1].y,x=r.px;
    pts.push(stub(A.t,A.x,y1),V(A.x,y1,BD_ZV),V(A.x,y1,BD_ZH),V(x,y1,BD_ZH),V(x,y1,BD_ZV),V(x,y2,BD_ZV),V(x,y2,BD_ZH),V(B.x,y2,BD_ZH),V(B.x,y2,BD_ZV),stub(B.t,B.x,y2));
  }else{
    const y=r.segs[0].y;
    pts.push(stub(A.t,A.x,y),V(A.x,y,BD_ZV),V(A.x,y,BD_ZH),V(B.x,y,BD_ZH),V(B.x,y,BD_ZV),stub(B.t,B.x,y));
  }
  pts.push(B.t.pos.clone());
  return pts;
}
/* round every corner of the polyline (quadratic fillets) */
function bdFillet(pts,rad){
  const P=[pts[0]];for(let i=1;i<pts.length;i++)if(pts[i].distanceTo(P[P.length-1])>1e-4)P.push(pts[i]);
  if(P.length<3)return P;
  const out=[P[0]];
  for(let i=1;i<P.length-1;i++){
    const a=P[i-1],c=P[i],b=P[i+1],d1=c.clone().sub(a),d2=b.clone().sub(c),l1=d1.length(),l2=d2.length();
    d1.divideScalar(l1);d2.divideScalar(l2);
    if(d1.dot(d2)>0.999){out.push(c);continue;}
    const rr=Math.min(rad,l1*0.5,l2*0.5),s=c.clone().addScaledVector(d1,-rr),e=c.clone().addScaledVector(d2,rr);
    for(let k=0;k<=4;k++){const t=k/4,u=1-t;out.push(new THREE.Vector3(u*u*s.x+2*u*t*c.x+t*t*e.x,u*u*s.y+2*u*t*c.y+t*t*e.y,u*u*s.z+2*u*t*c.z+t*t*e.z));}
  }
  out.push(P[P.length-1]);
  const Q=[out[0]];for(let i=1;i<out.length;i++)if(out[i].distanceTo(Q[Q.length-1])>1e-4)Q.push(out[i]);
  return Q;
}
/* curve through the points with one tube segment per polyline segment */
let BdPolyCurve=null;
function bdCurve(p){
  if(!BdPolyCurve)BdPolyCurve=class extends THREE.Curve{
    constructor(p){super();this.p=p;this.n=p.length-1;}
    getPoint(t,o){o=o||new THREE.Vector3();const x=Math.min(this.n-1e-6,Math.max(0,t*this.n)),i=Math.floor(x);return o.copy(this.p[i]).lerp(this.p[i+1],x-i);}
    getPointAt(u,o){return this.getPoint(u,o);}
    getTangent(t,o){o=o||new THREE.Vector3();const i=Math.round(Math.min(1,Math.max(0,t))*this.n);return o.copy(this.p[Math.min(this.n,i+1)]).sub(this.p[Math.max(0,i-1)]).normalize();}
    getTangentAt(u,o){return this.getTangent(u,o);}
  };
  return new BdPolyCurve(p);
}
function bdWireMat(role,st){
  const k='bdw'+role+st;if(M3D_CACHE[k])return M3D_CACHE[k];
  const m=role==='PE'?peStripeMat().clone():new THREE.MeshStandardMaterial({color:{N:0x2563eb,L2:0x15181d,L3:0x6b7280}[role]||0x8b5a2b,roughness:0.42,metalness:0.05});
  const em={sel:[0xffc52e,0.85],hov:[0xffffff,0.3],live:[{L2:0x3b4252,L3:0x9ca3af}[role]||0xff7a1a,0.5]}[st]; // black stays black and grey stays grey under voltage
  if(st==='off'){m.transparent=true;m.opacity=0.22;}
  if(em){m.emissive=new THREE.Color(em[0]);m.emissiveIntensity=em[1];}
  return M3D_CACHE[k]=m;
}
function bdRewire(){
  const g=bdG.wires;if(!g)return;bd3Map=null;
  while(g.children.length){const m=g.children[0];g.remove(m);m.geometry.dispose();}
  bdRoute().forEach(r=>{
    const pts=bdFillet(bdWirePts(r),0.24),role=bdWireRole(r.w),RS=7;
    const geo=new THREE.TubeGeometry(bdCurve(pts),pts.length-1,BD_WR,RS,false);
    // length-based texture coordinates keep the PE stripes evenly spaced
    const uv=geo.attributes.uv;let L=0;
    for(let i=0;i<pts.length;i++){if(i)L+=pts[i].distanceTo(pts[i-1]);for(let j=0;j<=RS;j++)uv.setX(i*(RS+1)+j,L/10);}
    uv.needsUpdate=true;
    const m=new THREE.Mesh(geo,bdWireMat(role,''));
    m.userData={bdWire:r.w,role,part:`Провод ${BD_WIRES[role][0]} (${BD_WIRES[role][1]})`};
    g.add(m);
  });
  bdApplyWireMats();
}
function bdApplyWireMats(){
  if(!bdG.wires)return;
  bdG.wires.children.forEach(m=>{const k=bdWKey(m.userData.bdWire);m.material=bdWireMat(m.userData.role,k===bdSelWire?'sel':(k===bdHoverW?'hov':(m.userData.bdWire.off?'off':(bdLiveKeys.has(k)?'live':''))));});
}
function bdRefreshTerms(){
  const used={};bd.wires.forEach(w=>{used[w.a]=1;used[w.b]=1;});
  const pend=bdPending||(bdDrag&&bdDrag.kind==='wire'?bdDrag.from:null);
  for(const id in bdTerms){const t=bdTerms[id],m=t.mesh,p=pend===id,h=bdHoverT===id;
    m.scale.setScalar(p?1.6:(h?1.5:(used[id]?0.85:1)));
    m.material.emissiveIntensity=p?1.2:(h?1.0:(used[id]?0.15:0.45));
    m.material.emissive.setHex(p?0xffffff:t.base);}
}
/* selection frame around the chosen device, pulsing rings around what a failed check is about */
function bdUpdateMarks(){
  const g=bdG.marks;if(!g)return;
  while(g.children.length){const m=g.children[0];g.remove(m);m.traverse(o=>{if(o.geometry)o.geometry.dispose();if(o.material)o.material.dispose();});}
  const frame=(d,col)=>{
    const w=BD_DEV[d.type].slots*BD_SLOT-0.06,grp=new THREE.Group();grp.position.set(bdDevX(d),BD_RAIL_Y,0);
    grp.add(at(new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(w,5.8,4.5)),new THREE.LineBasicMaterial({color:col})),0,0,-0.05));
    grp.add(at(new THREE.Mesh(new THREE.PlaneGeometry(w,5.8),new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:0.13,depthWrite:false})),0,0,2.2));
    g.add(grp);
  };
  const sel=bd.devices.find(d=>d.id===bdSel);if(sel)frame(sel,0xffc52e);
  if(bdFocus)bdFocus.ids.forEach(id=>{
    const d=bd.devices.find(x=>x.id===id);if(d){frame(d,0xfbbf24);return;}
    const t=bdTerms[id];if(!t)return;
    const r=new THREE.Mesh(new THREE.TorusGeometry(0.58,0.075,8,36),new THREE.MeshBasicMaterial({color:0xfbbf24,transparent:true,opacity:0.95,depthTest:false}));
    r.position.copy(t.pos);r.renderOrder=25;r.userData.pulse=true;g.add(r);
  });
}
function bdApplyStates(){
  const M=BD_MODES[bdMode],loads=(M.loads?M.loads():bd.energized)||{};
  let P=0;BD_GROUPS.forEach(g=>{if(loads[g.id])P+=g.P;});
  bd.devices.forEach(d=>{if(!d._g)return;d._g.userData.models.forEach(m=>m.userData.setState({on:d.on!==false,tripped:!!d.tripped,power:bd.powered?P:0,U:bdVolts(d),...(M.state?M.state():{})}));});
  // wires under phase voltage glow while the board is powered
  bdLiveKeys=new Set();
  if(bd.powered&&!BD_MODES[bdMode].fault){const uf=bdUF();const src=M.ph3?[0,1,2].filter(i=>bd.cut!==i).map(i=>'in:L'+(i+1)):['in:L'];bd.wires.forEach(w=>{if(bdWireRole(w)[0]==='L'&&src.some(s=>uf.same(w.a,s)))bdLiveKeys.add(bdWKey(w));});}
  bdApplyWireMats();
  const L=bdG.loads;if(!L)return;
  L.light.userData.setState({brightness:+loads.light||0});
  L.sock.userData.setState({plug:true,fault:!!bd.leakFx});
  L.stove.burners.forEach(m=>m.emissiveIntensity=loads.stove?0.9:0);
  if(L.extra)L.extra(loads);
}
/* what a voltage relay shows: the voltage at its own input */
function bdVolts(d){if(BD_MODES[bdMode].volts)return BD_DEV[d.type].kind==='uzm'?BD_MODES[bdMode].volts(d):0;return bd.powered&&BD_DEV[d.type].kind==='uzm'&&bdUF().same('in:L',d.id+':Lin')?(bd.U||230):0;}
/* ---------- picking ---------- */
function bdNDC(e){const r=bdRen.domElement.getBoundingClientRect();return{x:((e.clientX-r.left)/r.width)*2-1,y:-((e.clientY-r.top)/r.height)*2+1,px:e.clientX-r.left,py:e.clientY-r.top,w:r.width,h:r.height};}
const bdSnapPx=e=>e.pointerType==='touch'?26:16;
/* terminals are picked in screen space: a comfortable target at any zoom, and wires never hide them */
function bdTermAt(e,maxPx){
  const n=bdNDC(e),v=new THREE.Vector3();let best=null,b2=maxPx*maxPx;
  for(const id in bdTerms){v.copy(bdTerms[id].pos).project(bdCam);const dx=(v.x+1)/2*n.w-n.px,dy=(1-v.y)/2*n.h-n.py,d2=dx*dx+dy*dy;if(d2<b2){b2=d2;best=id;}}
  return best;
}
function bdRayHit(e){
  const n=bdNDC(e);bdPtr.set(n.x,n.y);bdRay.setFromCamera(bdPtr,bdCam);
  const hits=bdRay.intersectObjects([bdG.wires,bdG.devices],true);
  for(const h of hits){const o=h.object;if(o.userData.isLabel)continue;if(o.userData.bdWire||o.userData.bdDev)return o;}
  return null;
}
function bdRailX(e){const n=bdNDC(e);bdPtr.set(n.x,n.y);bdRay.setFromCamera(bdPtr,bdCam);const p=new THREE.Vector3();return bdRay.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,0,1),-0.6),p)?p.x:0;}
function bdTipShow(e,html){const t=$('bdTip'),vp=$('bdViewport');if(!t||!vp)return;const r=vp.getBoundingClientRect();t.innerHTML=html;let x=e.clientX-r.left+14;if(x>r.width-270)x=e.clientX-r.left-274;t.style.left=Math.max(4,x)+'px';t.style.top=(e.clientY-r.top+12)+'px';t.style.opacity=1;}
function bdTipHide(){const t=$('bdTip');if(t)t.style.opacity=0;}
function bdRubber(from,e,target){
  const A=bdTerms[from];if(!A)return;
  let B;
  if(target&&bdTerms[target])B=bdTerms[target].pos.clone();
  else{const n=bdNDC(e);bdPtr.set(n.x,n.y);bdRay.setFromCamera(bdPtr,bdCam);B=new THREE.Vector3();if(!bdRay.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,0,1),-A.pos.z),B))return;}
  if(!bdG.rubber){bdG.rubber=new THREE.Mesh(new THREE.BufferGeometry(),new THREE.MeshBasicMaterial({transparent:true,opacity:0.85,depthTest:false}));bdG.rubber.renderOrder=30;bdScene.add(bdG.rubber);}
  const R=bdG.rubber;R.material.color.setHex(A.role[0]==='L'?0xd08a4a:(A.role==='N'?0x60a5fa:0x4ade80));
  if(B.distanceTo(A.pos)<0.05){R.visible=false;return;}
  R.geometry.dispose();R.geometry=new THREE.TubeGeometry(new THREE.LineCurve3(A.pos.clone(),B),1,0.07,6,false);R.visible=true;
}
function bdRubberOff(){if(bdG.rubber)bdG.rubber.visible=false;}
function bdGrab(e){if(bdCtl)bdCtl.enabled=false;try{bdRen.domElement.setPointerCapture(e.pointerId);}catch(_){}}
function bdRelease(e){if(bdCtl)bdCtl.enabled=true;try{bdRen.domElement.releasePointerCapture(e.pointerId);}catch(_){}}
function bdOnDown(e){
  if(e.button!==0)return;
  bdG.down={x:e.clientX,y:e.clientY};bdTipHide();
  if(bdTouchDown(e))return;
  if(BD_MODES[bdMode].fault)return; // nothing is rebuilt here: clicks are handled in bfClick
  const tid=bdTermAt(e,bdSnapPx(e));
  if(tid){bdDrag={kind:'wire',from:tid,moved:false};bdGrab(e);bdRefreshTerms();return;}
  const o=bdRayHit(e);
  if(o&&o.userData.bdDev){
    const d=bd.devices.find(x=>x.id===o.userData.bdDev);if(!d)return;
    const orig={};bd.devices.forEach(x=>orig[x.id]=x.slot);
    bdDrag={kind:'dev',id:d.id,lever:o.userData.action==='toggle',moved:false,snap:bdSnap(),orig,grab:bdRailX(e)-bdDevX(d),last:d.slot};bdGrab(e);
  }
}
function bdOnMove(e){
  if(BD_MODES[bdMode].fault){bfMove(e);return;}
  const cv=bdRen.domElement;
  if(bdDrag){
    if(!bdDrag.moved&&Math.hypot(e.clientX-bdG.down.x,e.clientY-bdG.down.y)>6){
      bdDrag.moved=true;
      if(bdDrag.kind==='dev'){bdSel=bdDrag.id;bdSelWire=null;bdPending=null;bdRubberOff();cv.style.cursor='grabbing';bdUpdateMarks();}
      bdHintUpdate();
    }
    if(bdDrag.kind==='wire'){
      const t=bdTermAt(e,bdSnapPx(e)+8),h=t&&t!==bdDrag.from?t:null;
      if(h!==bdHoverT){bdHoverT=h;bdRefreshTerms();}
      if(bdDrag.moved)bdRubber(bdDrag.from,e,h);
      if(h)bdTipShow(e,`<b>${bdTerms[h].name}</b><span>отпусти — соединить проводом</span>`);else bdTipHide();
      return;
    }
    if(bdDrag.kind==='dev'&&bdDrag.moved){
      const d=bd.devices.find(x=>x.id===bdDrag.id);if(!d)return;
      const s=BD_DEV[d.type].slots;let t=Math.round((bdRailX(e)-bdDrag.grab-bdSlotX(0))/BD_SLOT-(s-1)/2);t=Math.max(0,Math.min(BD_SLOTS-s,t));
      if(t!==bdDrag.last){bdDrag.last=t;bd.devices.forEach(x=>x.slot=bdDrag.orig[x.id]);const pos=bdArrange(d.id,t);if(pos)bd.devices.forEach(x=>x.slot=pos[x.id]);bdRebuild();}
    }
    return;
  }
  if(e.buttons){bdTipHide();return;}
  const tid=bdTermAt(e,bdSnapPx(e));
  let o=null,w=null;if(!tid){o=bdRayHit(e);if(o&&o.userData.bdWire)w=bdWKey(o.userData.bdWire);}
  if(tid!==bdHoverT){bdHoverT=tid;bdRefreshTerms();}
  if(w!==bdHoverW){bdHoverW=w;bdApplyWireMats();}
  if(bdPending)bdRubber(bdPending,e,tid&&tid!==bdPending?tid:null);
  if(tid){
    const t=bdTerms[tid],n=bdWireCount(tid);
    bdTipShow(e,`<b>${t.name}</b><span>${bdPending?(bdPending===tid?'Клик отменит выбор':'Клик соединит проводом'):'Тяни провод к другой клемме'}${n?'. Проводов: '+n:''}</span>`);
    cv.style.cursor='crosshair';return;
  }
  if(w){const W=o.userData.bdWire;bdTipShow(e,`<b>${o.userData.part}</b><span>${bdTerms[W.a].name}, ${bdTerms[W.b].name}</span><span>Клик выбирает, двойной клик удаляет</span>`);cv.style.cursor='pointer';return;}
  if(o&&o.userData.bdDev){
    const d=bd.devices.find(x=>x.id===o.userData.bdDev),lever=o.userData.action==='toggle';
    bdTipShow(e,`<b>${d?BD_DEV[d.type].name:''}</b><span>${lever?'Клик включает и отключает. ':''}Тяни, чтобы переставить</span>`);
    cv.style.cursor=lever?'pointer':'grab';return;
  }
  bdTipHide();cv.style.cursor='';
}
function bdOnUp(e){
  if(e.button!==0)return;
  const dr=bdDrag;bdDrag=null;if(dr)bdRelease(e);
  const moved=!!(bdG.down&&Math.hypot(e.clientX-bdG.down.x,e.clientY-bdG.down.y)>6);
  bdRen.domElement.style.cursor='';
  if(BD_MODES[bdMode].fault){if(!moved&&!(e.pointerType==='touch'&&bdMulti))bfClick(e);else bfHintLine();return;}
  if(!dr&&bdTouchUp(e,moved))return;
  if(dr&&dr.kind==='wire'){
    const tid=bdTermAt(e,bdSnapPx(e)+(moved?8:0));
    if(moved){if(tid&&tid!==dr.from)bdConnect(dr.from,tid);bdPending=null;}
    else if(!bdPending)bdPending=dr.from;
    else if(bdPending===dr.from)bdPending=null;
    else{const a=bdPending;bdPending=null;bdConnect(a,dr.from);}
    if(!bdPending)bdRubberOff();
    bdSel=null;bdSelWire=null;bdHoverT=null;bdTipHide();bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();return;
  }
  if(dr&&dr.kind==='dev'){
    if(dr.moved){if(bd.devices.some(d=>d.slot!==dr.orig[d.id])){bdPush(dr.snap);bdChanged();}bdSel=dr.id;bdUpdateMarks();bdRender();return;}
    if(dr.lever){bdToggleDev(dr.id);return;}
    bdPending=null;bdRubberOff();bdSel=dr.id;bdSelWire=null;bdApplyWireMats();bdRefreshTerms();bdUpdateMarks();bdRender();return;
  }
  if(moved)return; // the view was rotated
  const o=bdRayHit(e);
  if(o&&o.userData.bdWire){bdPending=null;bdRubberOff();bdSelWire=bdWKey(o.userData.bdWire);bdSel=null;bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();return;}
  if(bdPending||bdSel||bdSelWire){bdPending=null;bdRubberOff();bdSel=null;bdSelWire=null;bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();}
}
function bdOnCancel(e){
  const dr=bdDrag;if(!dr)return;bdDrag=null;bdRelease(e);
  if(dr.kind==='dev'&&dr.moved){bd.devices.forEach(x=>x.slot=dr.orig[x.id]);bdRebuild();}
  bdRubberOff();bdHoverT=null;bdRefreshTerms();bdRender();
}
function bdOnDbl(e){if(BD_MODES[bdMode].fault)return;if(bdTermAt(e,bdSnapPx(e)))return;const o=bdRayHit(e);if(o&&o.userData.bdWire)bdDelWire(bdWKey(o.userData.bdWire));}
function bdKey(e){
  const page=$('page-board');if(!bdReady||!page||!page.classList.contains('active'))return;
  const tg=e.target;if(tg&&(/^(INPUT|TEXTAREA|SELECT)$/.test(tg.tagName)||tg.isContentEditable))return;
  if(BD_MODES[bdMode].fault){bfKey(e);return;}
  const ctrl=e.ctrlKey||e.metaKey;
  if(ctrl&&e.code==='KeyZ'){e.preventDefault();if(e.shiftKey)bdRedo();else bdUndoLast();return;}
  if(ctrl&&e.code==='KeyY'){e.preventDefault();bdRedo();return;}
  if(ctrl||e.altKey)return;
  if(e.key==='Escape'){
    if(bdPending){bdPending=null;bdRubberOff();}else if(bdSel||bdSelWire){bdSel=null;bdSelWire=null;}else bdFocus=null;
    bdRefreshTerms();bdApplyWireMats();bdUpdateMarks();bdRender();return;
  }
  if(e.key==='Delete'||e.key==='Backspace'){if(bdSelWire){e.preventDefault();bdDelWire(bdSelWire);}else if(bdSel){e.preventDefault();bdRemove(bdSel);}return;}
  if((e.key==='ArrowLeft'||e.key==='ArrowRight')&&bdSel){e.preventDefault();bdNudge(bdSel,e.key==='ArrowLeft'?-1:1);}
}
/* ---------- editing ---------- */
function bdChanged(){
  if(bd.powered)bdPowerCompute();
  if(bdLive)bdEvaluate();else{bd.results=null;bd.passed=false;}
  bdSave();bdApplyStates();bdUpdateMarks();
}
function bdConnect(a,b){
  if(a===b||!bdTerms[a]||!bdTerms[b])return;
  if(BD_MODES[bdMode].cable&&BD_MODES[bdMode].cable(a,b))return;
  if(bd.wires.some(w=>(w.a===a&&w.b===b)||(w.a===b&&w.b===a))){toast('Эти клеммы уже соединены');return;}
  bdPush();bd.wires.push({a,b});bdRewire();bdRefreshTerms();bdChanged();
}
function bdDelWire(k){
  const w=bd.wires.find(x=>bdWKey(x)===k);if(!w)return;
  bdPush();bd.wires=bd.wires.filter(x=>x!==w);if(bdSelWire===k)bdSelWire=null;bdHoverW=null;
  bdRewire();bdRefreshTerms();bdChanged();bdRender();toast('Провод удалён. '+bdUndoKey()+' вернёт');
}
function bdPlace(type){
  const def=BD_DEV[type],used=bdUsedSlots();
  const end=bd.devices.reduce((m,d)=>Math.max(m,d.slot+BD_DEV[d.type].slots),0);
  let slot=end+def.slots<=BD_SLOTS?end:-1;
  if(slot<0)for(let i=0;i+def.slots<=BD_SLOTS;i++){if(!used.slice(i,i+def.slots).some(Boolean)){slot=i;break;}}
  if(slot<0){toast('На DIN-рейке нет места. Убери лишний аппарат');return;}
  bdPush();const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};bd.devices.push(d);
  bdSel=d.id;bdSelWire=null;bdRebuild();bdChanged();bdRender();if(bdPh()&&bdIsNear())bdShowIds([d.id]);
}
function bdRemove(id){
  const d=bd.devices.find(x=>x.id===id);if(!d)return;
  bdPush();bd.devices=bd.devices.filter(x=>x.id!==id);bd.wires=bd.wires.filter(w=>!w.a.startsWith(id+':')&&!w.b.startsWith(id+':'));
  if(bdSel===id)bdSel=null;bdRebuild();bdChanged();bdRender();toast(BD_DEV[d.type].name+' убран. '+bdUndoKey()+' вернёт');
}
/* drop a device at slot t: neighbours move aside to make room (null if the rail is too full) */
function bdArrange(id,t){
  const W=d=>BD_DEV[d.type].slots,dev=bd.devices.find(d=>d.id===id);if(!dev)return null;
  const dw=W(dev),c=t+dw/2,o0=dev.slot,pos={[id]:t};
  const others=bd.devices.filter(d=>d!==dev).sort((a,b)=>a.slot-b.slot);
  const isLeft=d=>{const oc=d.slot+W(d)/2;return oc<c||(oc===c&&d.slot>o0);};
  const L=others.filter(isLeft),R=others.filter(d=>!isLeft(d));
  let lim=t;for(let i=L.length-1;i>=0;i--){const ns=Math.min(L[i].slot,lim-W(L[i]));pos[L[i].id]=ns;lim=ns;}
  lim=t+dw;R.forEach(d=>{const ns=Math.max(d.slot,lim);pos[d.id]=ns;lim=ns+W(d);});
  let mn=Infinity,mx=-Infinity;bd.devices.forEach(d=>{mn=Math.min(mn,pos[d.id]);mx=Math.max(mx,pos[d.id]+W(d));});
  if(mn<0){for(const k in pos)pos[k]-=mn;mx-=mn;mn=0;}
  if(mx>BD_SLOTS){const s=mx-BD_SLOTS;for(const k in pos)pos[k]-=s;mn-=s;}
  return mn<0?null:pos;
}
/* one step left / right: into a free slot, or swap places with the neighbour */
function bdNudge(id,dir){
  const d=bd.devices.find(x=>x.id===id);if(!d)return;
  const W=x=>BD_DEV[x.type].slots,w=W(d),edge=dir<0?d.slot-1:d.slot+w;
  if(edge<0||edge>=BD_SLOTS){toast(dir<0?'Левее некуда, это начало рейки':'Правее некуда, это конец рейки');return;}
  const nb=bd.devices.find(x=>x!==d&&edge>=x.slot&&edge<x.slot+W(x));
  bdPush();
  if(!nb)d.slot+=dir;
  else if(dir<0){const s=nb.slot;d.slot=s;nb.slot=s+w;}
  else{const s=d.slot;nb.slot=s;d.slot=s+W(nb);}
  bdRebuild();bdChanged();bdRender();
}
function bdToggleDev(id){const d=bd.devices.find(x=>x.id===id);if(!d)return;if(d.tripped){d.tripped=false;d.on=true;}else d.on=!d.on;bdChanged();bdRender();}
function bdClearWires(){
  if(!bd.wires.length)return;
  bdPush();bd.wires=[];bdSelWire=null;bdPending=null;bdRubberOff();bdRewire();bdRefreshTerms();bdChanged();bdRender();toast('Провода убраны. '+bdUndoKey()+' вернёт');
}
function bdReset(){
  if(!bd.devices.length&&!bd.wires.length)return;
  bdPush();bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];
  bdLive=false;bdFocus=null;bdSel=null;bdSelWire=null;bdPending=null;bdRubberOff();
  bdRebuild();bdChanged();bdRender();toast('Щиток очищен. '+bdUndoKey()+' вернёт сборку');
}
function bdSolution(){
  if(BD_MODES[bdMode].solution){BD_MODES[bdMode].solution();return;}
  if(bd.devices.length||bd.wires.length)bdPush();
  bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];
  const P=(type,slot)=>{const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};bd.devices.push(d);return d.id;};
  const q=P('qf2',0),m=P('meter',2),r=P('rcd40',6),l=P('qf10',8),s=P('qf16',9),st=P('qf32',10);
  const W=(a,b)=>bd.wires.push({a,b});
  W('in:L',q+':Lin');W('in:N',q+':Nin');W('in:PE','pebus:0');
  W(q+':Lout',m+':Lin');W(q+':Nout',m+':Nin');W(m+':Lout',r+':Lin');W(m+':Nout',r+':Nin');
  W(r+':Lout',l+':in');W(r+':Lout',s+':in');W(r+':Lout',st+':in');W(r+':Nout','nbus:0');
  W(l+':out','g:light:L');W(s+':out','g:sock:L');W(st+':out','g:stove:L');
  W('nbus:1','g:light:N');W('nbus:2','g:sock:N');W('nbus:3','g:stove:N');
  W('pebus:1','g:light:PE');W('pebus:2','g:sock:PE');W('pebus:3','g:stove:PE');
  bdSel=null;bdSelWire=null;bdPending=null;bdFocus=null;bdRubberOff();bdRebuild();bdChanged();bdRender();
  toast('Показана правильная сборка. Разберись, почему именно так. '+bdUndoKey()+' вернёт твою');
}
/* ---------- connectivity & rules ---------- */
function bdUF(open){
  const P={},f=k=>{if(!(k in P))P[k]=k;while(P[k]!==k){P[k]=P[P[k]];k=P[k];}return k;},u=(a,b)=>{a=f(a);b=f(b);if(a!==b)P[a]=b;};
  for(let i=1;i<BD_BUS;i++){u('nbus:0','nbus:'+i);u('pebus:0','pebus:'+i);}
  bd.wires.forEach(w=>u(w.a,w.b));
  bd.devices.forEach(d=>{const def=BD_DEV[d.type];const closed=(def.kind==='meter'||(d.on!==false&&!d.tripped))&&!(open&&open.has(d.id));if(closed)def.pairs.forEach(([a,b])=>u(d.id+':'+a,d.id+':'+b));});
  return{same:(a,b)=>f(a)===f(b)};
}
const bdKind=k=>bd.devices.filter(d=>BD_DEV[d.type].kind===k);
/* which group breaker feeds a group: look with ALL group breakers open, otherwise every group
   joins the common feed through the closed breakers and they become indistinguishable */
function bdGroupBreaker(g){const qf=bdKind('qf1'),op=bdUF(new Set(qf.map(b=>b.id))),L='g:'+g.id+':L';return qf.find(b=>op.same(b.id+':out',L)||op.same(b.id+':in',L));}
/* every rule names the terminals / devices it is about, so a failed one can be shown on the board */
function bdEvaluate(){
  const prevOk=!!(bd.results&&bd.results.every(r=>r.ok));
  const res=[],add=(ok,t,why,focus)=>res.push({ok,t,why,focus:(focus||[]).filter(Boolean)});
  const saved=bd.devices.map(d=>[d.on,d.tripped]);bd.devices.forEach(d=>{d.on=true;d.tripped=false;}); // rules are checked with everything switched on
  const qf2=bdKind('qf2')[0],meter=bdKind('meter')[0],rcd=bdKind('rcd')[0],qf1=bdKind('qf1'),T=(d,k)=>d?d.id+':'+k:null,M=BD_MODES[bdMode];
  if(M.check)M.check(add,bdUF(),T);else{
  const miss=[!qf2&&'вводной автомат',!meter&&'счётчик',!rcd&&'УЗО',qf1.length<3&&`автоматы групп (нужно 3, стоит ${qf1.length})`,...(M.missing?M.missing():[])].filter(Boolean);
  add(!miss.length,'Все аппараты на рейке',miss.length?'Не хватает: '+miss.join(', ')+'.':'');
  const all=bdUF();
  add(!(all.same('in:L','in:N')||all.same('in:L','in:PE')),'Нет короткого замыкания','Фаза соединена напрямую с N или PE — при подаче напряжения будет КЗ.',['in:L','in:N','in:PE']);
  add(all.same('in:PE','pebus:0'),'PE ввода — на шине PE','Жёлто-зелёный провод ввода подключают к шине PE.',['in:PE','pebus:0']);
  add(!all.same('nbus:0','pebus:0')&&!all.same('in:N','in:PE'),'Шины N и PE разделены','N и PE соединены в щитке. После ввода (система TN-C-S) их объединять нельзя: УЗО будет отключаться, а при обрыве нуля на корпусах приборов появится фаза.',['nbus:0','pebus:0']);
  if(qf2){
    add(all.same('in:L',T(qf2,'Lin'))&&all.same('in:N',T(qf2,'Nin')),'Ввод → вводной автомат (на верхние клеммы)','Фаза и ноль ввода приходят на ВЕРХНИЕ клеммы вводного автомата: он первым отключает всю квартиру.',['in:L','in:N',T(qf2,'Lin'),T(qf2,'Nin')]);
    if(meter){const o=bdUF(new Set([qf2.id]));add(!o.same('in:L',T(meter,'Lin')),'Вводной автомат стоит до счётчика','Счётчик подключён мимо вводного автомата.',[qf2.id,meter.id]);}
  }
  if(meter&&qf2)add(all.same(T(qf2,'Lout'),T(meter,'Lin'))&&all.same(T(qf2,'Nout'),T(meter,'Nin')),'Вводной автомат → счётчик (L и N)','Выходы вводного автомата идут на входы счётчика: L → L, N → N.',[T(qf2,'Lout'),T(qf2,'Nout'),T(meter,'Lin'),T(meter,'Nin')]);
  if(meter){const o=bdUF(new Set([meter.id]));add(!BD_GROUPS.some(g=>o.same('in:L','g:'+g.id+':L')),'Счётчик не обойдён','Часть групп питается мимо счётчика — это безучётное подключение (штраф).',[meter.id]);}
  if(rcd){
    if(meter&&!M.rules)add(all.same(T(meter,'Lout'),T(rcd,'Lin'))&&all.same(T(meter,'Nout'),T(rcd,'Nin')),'Счётчик → УЗО (L и N)','Выходы счётчика идут на верхние клеммы УЗО.',[T(meter,'Lout'),T(meter,'Nout'),T(rcd,'Lin'),T(rcd,'Nin')]);
    add(all.same(T(rcd,'Nout'),'nbus:0'),'Ноль после УЗО — на шину N','Шина N питается с нижней клеммы N УЗО: тогда ноль всех групп проходит через кольцо УЗО.',[T(rcd,'Nout'),'nbus:0']);
    const o=bdUF(new Set([rcd.id]));
    add(!o.same('in:L','g:sock:L'),'Розетки защищены УЗО','Линия розеток питается мимо УЗО — при касании фазы человека никто не защитит (ПУЭ 7.1.79).',[rcd.id,'g:sock:L']);
    add(!o.same('in:N','nbus:0'),'Ноль не обходит УЗО','Шина N соединена с нулём мимо УЗО — часть тока пойдёт другим путём, УЗО будет отключаться при включении нагрузки.',[T(rcd,'Nin'),T(rcd,'Nout'),'nbus:0']);
    if(!all.same('nbus:0','pebus:0'))add(!['Lin','Nin','Lout','Nout'].some(k=>all.same(T(rcd,k),'pebus:0')),'PE не идёт через УЗО','Защитный проводник через УЗО не пропускают — иначе УЗО не увидит утечку в PE.',[rcd.id,'pebus:0']);
    if(qf2)add(BD_DEV[rcd.type].In>=BD_DEV[qf2.type].In,'Номинал УЗО не меньше вводного автомата',`УЗО ${BD_DEV[rcd.type].In} А стоит после автомата ${BD_DEV[qf2.type].In} А: при токе 30–40 А его контакты перегреются. Выбери УЗО 40 А.`,[rcd.id,qf2.id]);
  }
  if(M.rules)M.rules(add,all,T,{qf2,meter,rcd});
  BD_GROUPS.forEach(g=>{
    if(g.mA){M.diffGroup(g,add,all,T,{rcd});return;}
    const L='g:'+g.id+':L',N='g:'+g.id+':N',PE='g:'+g.id+':PE';
    const br=bdGroupBreaker(g),bypass=bdUF(new Set(qf1.map(b=>b.id))).same('in:L',L);
    if(!br||bypass)add(false,`«${g.name}»: свой автомат`,bypass?'Фаза группы приходит мимо автомата — линия не защищена от перегрузки и КЗ.':'Фаза группы (коричневый провод) не подключена к выходу автомата.',[L]);
    else{
      const In=BD_DEV[br.type].In;
      add(g.ok.includes(In),`«${g.name}»: автомат подходит к кабелю ${g.cable}`,In>g.max?`C${In} больше допустимого для кабеля ${g.cable} (не больше C${g.max}): кабель перегреется раньше, чем автомат отключит.`:`C${In} мал для нагрузки «${g.load}» — будет постоянно выбивать.`,[br.id,L]);
      const o=bdUF(new Set([br.id]));
      add(!(o.same('in:L',T(br,'out'))&&!o.same('in:L',T(br,'in'))),`«${g.name}»: питание на автомат сверху`,'Питающий провод подключают к верхней клемме автомата, к нагрузке — нижнюю.',[T(br,'in'),T(br,'out')]);
    }
    add(all.same(N,'nbus:0'),`«${g.name}»: N на шине N`,'Синий провод группы подключают к шине N.',[N,'nbus:0']);
    add(all.same(PE,'pebus:0'),`«${g.name}»: PE на шине PE`,'Жёлто-зелёный провод группы подключают к шине PE.',[PE,'pebus:0']);
  });
  }
  bd.devices.forEach((d,i)=>{d.on=saved[i][0];d.tripped=saved[i][1];});
  bd.results=res;bd.passed=res.every(r=>r.ok);
  if(bd.passed&&!prevOk){labDone[M.lab||'board']=true;try{setCookie('energolab_labs',JSON.stringify(labDone));}catch(e){}toast('Щиток собран правильно! Теперь подай напряжение и проверь защиту.');}
  if(bdFocus){const r=res.find(x=>x.t===bdFocus.key);if(!r||r.ok)bdFocus=null;else bdFocus.ids=r.focus;}
}
/* the first check switches on live checking: the list then follows every edit */
function bdCheck(){
  if(bdPh())bdGoTab(2);
  bdLive=true;bdEvaluate();bdUpdateMarks();bdRender();
  if(!bd.passed)toast(`Ошибок: ${bd.results.filter(r=>!r.ok).length}. Исправляй, список обновляется сам`);
  requestAnimationFrame(()=>{const s=document.querySelector('#bdSide .bd-score');if(s)s.scrollIntoView({block:'nearest',behavior:'smooth'});});
  return bd.passed;
}
function bdFocusRule(i){
  const r=bd.results&&bd.results[i];if(!r)return;
  if(bdFocus&&bdFocus.key===r.t)bdFocus=null;
  else{if(!r.focus.length){toast('Эту ошибку на щитке не показать. Прочитай подсказку');return;}bdFocus={key:r.t,ids:r.focus};bdShowIds(r.focus);}
  bdUpdateMarks();bdRender();
}
/* ---------- power & tests ---------- */
function bdMsg(type,text){bd.log.unshift({type,text});bd.log=bd.log.slice(0,6);}
function bdPowerCompute(){
  if(BD_MODES[bdMode].compute){BD_MODES[bdMode].compute();return;}
  bd.energized={};
  if(!bd.powered){bdApplyStates();return;}
  let all=bdUF();
  const qf2=bdKind('qf2')[0],rcd=bdKind('rcd')[0];
  if(all.same('in:L','in:N')||all.same('in:L','in:PE')){
    if(qf2&&qf2.on!==false&&!qf2.tripped){qf2.tripped=true;bdMsg('error','КЗ! Фаза замкнута на ноль/PE — вводной автомат мгновенно отключил квартиру.');bdSpark(qf2);}
    else if(!qf2)bdMsg('error','КЗ без вводного автомата — провода ввода раскалились, пожар!');
    all=bdUF();
  }
  if(rcd&&rcd.on!==false&&!rcd.tripped){
    const o=bdUF(new Set([rcd.id]));
    const viaL=BD_GROUPS.filter(g=>all.same('in:L','g:'+g.id+':L')&&!o.same('in:L','g:'+g.id+':L'));
    const badN=viaL.some(g=>o.same('in:N','g:'+g.id+':N')),nPe=all.same('nbus:0','pebus:0');
    if(viaL.length&&(badN||nPe)){rcd.tripped=true;bdMsg('error',`УЗО отключилось сразу при подаче напряжения: ${nPe?'шины N и PE соединены — часть рабочего тока уходит в PE':'ноль группы идёт мимо УЗО'}, токи L и N через УЗО не равны.`);bdSpark(rcd);all=bdUF();}
  }
  if(BD_MODES[bdMode].protect&&BD_MODES[bdMode].protect(all))all=bdUF();
  BD_GROUPS.forEach(g=>{bd.energized[g.id]=all.same('in:L','g:'+g.id+':L')&&all.same('in:N','g:'+g.id+':N');});
  bdApplyStates();
}
function bdPower(){
  if(bdPh())bdGoTab(2);
  bd.powered=!bd.powered;bd.log=[];bdMains(230);
  if(bd.powered){bdPowerCompute();const on=BD_GROUPS.filter(g=>bd.energized[g.id]).map(g=>g.name);bdMsg(on.length===BD_GROUPS.length?'success':'warn',on.length?`Под напряжением: ${on.join(', ')}.${on.length<BD_GROUPS.length?' Остальные группы не запитаны — проверь провода и аппараты.':''} Провода под фазой светятся.`:'Ни одна группа не получила питание.');}
  else{bd.energized={};bdApplyStates();}
  bdRender();
}
/* mains voltage: 230 V, or 380 V when the neutral of the house riser is lost */
function bdMains(U){bd.U=U;bd.cut=null;bd.swap=false;if(U<=265)bd.devices.forEach(d=>{if(d.uTrip){d.uTrip=false;d.tripped=false;}});}
function bdTest(kind){
  bdTop();
  if(!bd.powered){toast('Сначала подай напряжение');return;}
  if(BD_MODES[bdMode].test&&BD_MODES[bdMode].test(kind)){bdPowerCompute();bdRender();return;}
  const rcd=bdKind('rcd')[0],qf2=bdKind('qf2')[0];
  if(kind==='leak'){
    if(!bd.energized.sock){toast('Розетки сейчас обесточены');return;}
    const viaRcd=rcd&&rcd.on!==false&&!rcd.tripped&&!bdUF(new Set([rcd.id])).same('in:L','g:sock:L');
    bd.leakFx=true;setTimeout(()=>{bd.leakFx=false;bdApplyStates();},1500);
    if(viaRcd){rcd.tripped=true;bdMsg('success','Человек коснулся фазы в розетке: утечка 200 мА → УЗО отключило за 0,03 с. Жизнь спасена.');bdSpark(rcd);}
    else bdMsg('error','Человек коснулся фазы в розетке: через тело течёт 200 мА, но УЗО на этой линии нет (или оно отключено) — защита не сработала.');
  }
  if(kind==='over'){
    if(!bd.energized.sock){toast('Розетки сейчас обесточены');return;}
    const br=bdGroupBreaker(BD_GROUPS[1]),I=26;
    if(br&&BD_DEV[br.type].In*1.45<I){br.tripped=true;bdMsg('success',`Перегрузка розеток 6 кВт (26 А): автомат C${BD_DEV[br.type].In} отключил линию — 26 А > 1,45 × ${BD_DEV[br.type].In} А. Кабель 2,5 мм² цел.`);bdSpark(br);}
    else bdMsg('error',`Перегрузка розеток 6 кВт (26 А): ${br?'автомат C'+BD_DEV[br.type].In+' держит этот ток':'автомата нет'}, а кабель 2,5 мм² рассчитан на 25 А — изоляция греется в стене. Нужен C16.`);
  }
  if(kind==='kz'){
    if(!bd.energized.stove){toast('Плита сейчас обесточена');return;}
    const br=bdGroupBreaker(BD_GROUPS[2]);
    if(br){br.tripped=true;bdMsg('success',`КЗ в кабеле плиты: автомат C${BD_DEV[br.type].In} мгновенно отключил только эту линию. Свет и розетки работают — так и должно быть.`);bdSpark(br);}
    else if(qf2){qf2.tripped=true;bdMsg('warn','КЗ в кабеле плиты: своего автомата нет — отключился вводной, вся квартира без света.');bdSpark(qf2);}
  }
  bdPowerCompute();bdRender();
}
function bdResetTrips(){bd.devices.forEach(d=>{d.tripped=false;d.on=true;});bdPowerCompute();bdRender();}
function bdSpark(d){
  if(!d||!d._g)return;const p=d._g.position.clone().add(V3(0,1,2.2));
  const geo=new THREE.SphereGeometry(0.06,6,6);
  for(let i=0;i<30;i++){const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:i%3?0xffd166:0xff6b35,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));
    m.position.copy(p);m.userData={v:V3((Math.random()-0.5)*6,Math.random()*4+1,Math.random()*4),life:0.7};bdG.fx.add(m);}
}
/* ---------- basic / modern version ---------- */
function bdModeUI(){
  const M=BD_MODES[bdMode],t=$('bdTitle'),k=$('bdTask');if(t)t.textContent=M.title;if(k)k.textContent=M.task;
  const sd=$('bdSideHead'),vp=$('bdViewport');if(sd)sd.textContent=M.side||'Сборка щитка';if(vp)vp.classList.toggle('bf',!!M.fault);
  document.querySelectorAll('#bdModes button').forEach(b=>{const on=b.dataset.m===bdMode;b.classList.toggle('active',on);b.setAttribute('aria-pressed',on);});
}
function bdUseMode(m){const M=BD_MODES[m];bdMode=m;BD_SLOTS=M.slots;BD_PAL=M.pal;BD_GROUPS=M.groups;try{localStorage.setItem('el_board_mode',m);}catch(e){}}
function bdAfterEnter(){if(bdG.probes&&!BD_MODES[bdMode].fault)bfProbes();if(BD_MODES[bdMode].after)BD_MODES[bdMode].after();}
/* each version keeps its own board; the undo history belongs to one version */
function bdSetMode(m){
  if(!BD_MODES[m]||m===bdMode)return;
  if(!bdReady){bdUseMode(m);return;}
  bdSave();bdUseMode(m);
  bd={devices:[],wires:[],next:1,powered:false,passed:false,log:[],results:null,energized:{}};
  bdHist=[];bdFuture=[];bdLive=false;bdFocus=null;bdSel=null;bdSelWire=null;bdPending=null;bdDrag=null;bdHoverT=null;bdHoverW=null;bdRubberOff();
  bdLoad();bdBuildStatic();bdModeUI();bdRebuild();bdAfterEnter();bdGoTab(0);bdRender();bdResize();bdFit();
}
/* ---------- side panel, hint line, toolbar ---------- */
const bdUndoKey=()=>bdPh()||byFinger()?'Кнопка ↶':'Ctrl+Z',bdEscKey=()=>byFinger()?'нажми мимо клемм':'<kbd>Esc</kbd>';
function bdHintUpdate(){
  const h=$('bdHint');if(!h)return;if(BD_MODES[bdMode].hint){BD_MODES[bdMode].hint();return;}if(bdPh()){bdPhoneHint();return;}
  const pend=bdPending||(bdDrag&&bdDrag.kind==='wire'&&bdDrag.moved?bdDrag.from:null);
  let s,act=false;
  if(bdDrag&&bdDrag.kind==='dev'&&bdDrag.moved){s='Отпусти: аппарат встанет сюда, соседи подвинутся';act=true;}
  else if(pend){s=`<b>${bdTerms[pend]?bdTerms[pend].name:''}</b>: ${bdDrag?'отпусти':'кликни'} на второй клемме. Отмена: ${bdEscKey()}`;act=true;}
  else if(bdSelWire)s='Провод выбран. '+(byFinger()?'Удалить его можно в панели справа':'<kbd>Del</kbd> удалит его, <kbd>Esc</kbd> снимет выбор');
  else if(bdSel)s=byFinger()?'Потяни аппарат, чтобы переставить. Касание рычага включает':'<kbd>←</kbd> <kbd>→</kbd> двигают аппарат, <kbd>Del</kbd> убирает, клик по рычагу включает';
  else s='Тяни провод от клеммы к клемме. Аппарат тоже можно перетянуть.'+(narrow()||byFinger()?'':' Отмена: <kbd>Ctrl+Z</kbd>');
  h.innerHTML=s;h.classList.toggle('act',act);
}
function bdRender(){
  const el=$('bdSide');if(!el)return;if(BD_MODES[bdMode].render){BD_MODES[bdMode].render();return;}
  const cnt=t=>bd.devices.filter(d=>d.type===t).length;
  const sel=bd.devices.find(d=>d.id===bdSel),sw=bdSelWire?bd.wires.find(w=>bdWKey(w)===bdSelWire):null;
  const res=bd.results,bad=res?res.map((r,i)=>({r,i})).filter(x=>!x.r.ok):[],good=res?res.filter(r=>r.ok):[];
  const need=BD_MODES[bdMode].need,steps=[bd.devices.length>=need[0],bd.wires.length>=need[1],bd.passed];
  const chip=t=>{const n=cnt(t),D=BD_DEV[t];return `<button class="bd-chip ${n?'used':''}" onclick="bdPlace('${t}')" title="${D.name}, ${D.slots} мод.${n?', уже стоит: '+n:''}">${D.chip}${n?`<i>${n>1?n:'✓'}</i>`:''}</button>`;};
  let selHtml='';
  if(sel){const D=BD_DEV[sel.type];selHtml=`<div class="bd-sel"><div class="bd-sel-h"><b>${D.name}</b><small>место ${sel.slot+1}${D.slots>1?'–'+(sel.slot+D.slots):''} из ${BD_SLOTS}</small></div>
    <div class="bd-row"><button class="bd-mini" onclick="bdNudge('${sel.id}',-1)" title="Сдвинуть влево (←)"><svg class="i"><use href="#i-left"/></svg></button><button class="bd-mini" onclick="bdNudge('${sel.id}',1)" title="Сдвинуть вправо (→)"><svg class="i"><use href="#i-right"/></svg></button><button class="an-pr-act ${sel.tripped?'danger':''}" onclick="bdToggleDev('${sel.id}')">${sel.tripped?'Взвести':(sel.on!==false?'Отключить':'Включить')}</button><button class="an-pr-act danger" onclick="bdRemove('${sel.id}')" title="Убрать с рейки (Del)">Убрать</button></div></div>`;}
  let wireHtml='';
  if(bdPending)wireHtml=`<div class="bd-sel act">Выбрана клемма <b>${bdTerms[bdPending]?bdTerms[bdPending].name:''}</b> Кликни вторую. Отмена: ${bdEscKey()}</div>`;
  else if(sw){const rn=BD_WIRES[bdWireRole(sw)].join(', ');
    wireHtml=`<div class="bd-sel"><div class="bd-sel-h"><b>Провод ${rn}</b></div><div class="bd-ends"><span>${bdTerms[sw.a].name}</span><span>${bdTerms[sw.b].name}</span></div><div class="bd-row"><button class="an-pr-act danger" onclick="bdDelWire(bdSelWire)" title="Del">Удалить провод</button></div></div>`;}
  let resHtml;
  if(res){
    resHtml=`<div class="bd-score ${bd.passed?'ok':''}">${bd.passed?'Всё верно! Щиток собран по правилам':`Ошибок: ${bad.length} из ${res.length}. Исправляй, список обновится сам`}</div>`;
    if(bad.length)resHtml+=`<ul class="bd-res">${bad.map(({r,i})=>{const f=bdFocus&&bdFocus.key===r.t;return `<li class="bad ${f?'focus':''}" onclick="bdFocusRule(${i})"><i>✕</i><div><b>${r.t}</b><span>${r.why}</span>${r.focus.length?`<em>${f?'скрыть на щитке':'показать на щитке'}</em>`:''}</div></li>`;}).join('')}</ul>`;
    if(good.length)resHtml+=`<details class="bd-passed" ${bdShowPassed?'open':''} ontoggle="bdShowPassed=this.open"><summary>✓ Выполнено: ${good.length}</summary><ul class="bd-res">${good.map(r=>`<li class="ok"><i>✓</i><div><b>${r.t}</b></div></li>`).join('')}</ul></details>`;
  }else resHtml='<p class="bd-note">Собери щиток и нажми <b>«Проверить щиток»</b> внизу панели: проверю порядок аппаратов, УЗО, разделение N и PE и номиналы автоматов. Дальше список ошибок будет обновляться сам.</p>';
  const testsHtml=bd.powered?BD_MODES[bdMode].testsHtml?BD_MODES[bdMode].testsHtml():`<div class="bd-tests"><div class="bd-sub">Испытания под напряжением</div><div class="bd-row"><button class="an-pr-act danger" onclick="bdTest('leak')">Касание фазы в розетке</button><button class="an-pr-act danger" onclick="bdTest('over')">Перегрузка розеток 6 кВт</button><button class="an-pr-act danger" onclick="bdTest('kz')">КЗ в линии плиты</button>${BD_MODES[bdMode].tests?BD_MODES[bdMode].tests():''}<button class="an-pr-act" onclick="bdResetTrips()">Взвести всё</button></div></div>`:'';
  el.innerHTML=`
  <div class="bd-steps">${['Аппараты','Провода','Проверка'].map((s,i)=>`<span class="${steps[i]?'done':''}"><i>${steps[i]?'✓':i+1}</i>${s}</span>`).join('')}</div>
  <div class="an-pr-sec" data-t="0"><div class="an-pr-sec-t">Аппараты на DIN-рейку</div><div class="bd-sub">${bdPh()?'Коснись, и аппарат встанет в конец рейки. Выбранный на щитке можно сдвинуть.':'Клик ставит аппарат в конец рейки. Потом его можно перетянуть.'}</div>
    ${BD_PAL.map(c=>`<div class="bd-cat"><span>${c.t}</span><div class="bd-chips ${c.cls||''}">${c.items.map(chip).join('')}</div></div>`).join('')}
    <div class="bd-groups">${BD_GROUPS.map(g=>`<div><b>${g.name}</b>кабель ${g.cable}, ${g.load}</div>`).join('')}</div>
    <p class="bd-note">Автомат защищает кабель: его номинал не может быть больше допустимого для сечения.</p>
    ${selHtml}
  </div>
  <div class="an-pr-sec" data-t="1"><div class="an-pr-sec-t">Провода <small>${bd.wires.length} шт.</small>${bd.wires.length?'<button class="an-pr-reset" onclick="bdClearWires()" title="Ctrl+Z вернёт">Убрать все</button>':''}</div>
    <p class="bd-note">${bdPh()?'Коснись одной клеммы, потом второй. Между касаниями щиток можно двигать пальцем.':'Тяни от клеммы к клемме или кликни одну, потом другую.'} Цвет подберётся сам: ${BD_MODES[bdMode].colors||'L коричневый'}, N синий, PE жёлто-зелёный. ${bdPh()?'Коснись провода, чтобы выбрать его и удалить.':'Двойной клик удаляет провод.'}</p>
    ${wireHtml}${BD_MODES[bdMode].wirePanel?BD_MODES[bdMode].wirePanel():''}
  </div>
  <div class="an-pr-sec" data-t="2"><div class="an-pr-sec-t">Проверка и испытания</div>
    ${resHtml}${testsHtml}
    ${bd.log.length?`<div class="bd-log">${bd.log.map(m=>`<div class="msg ${m.type}">${m.text}</div>`).join('')}</div>`:''}
  </div>
  <div class="bd-row bd-foot" data-t="2"><button class="bd-ghost" onclick="bdReset()" title="Ctrl+Z вернёт сборку">Начать заново</button><button class="bd-ghost" onclick="bdSolution()" title="Ctrl+Z вернёт твою сборку">Правильная сборка</button></div>`;
  bdTabs(['Аппараты',`Провода <i>${bd.wires.length}</i>`,'Проверка'+(res?(bad.length?` <i class="bad">${bad.length}</i>`:' <i class="ok">✓</i>'):'')]);
  const dk=$('bdDock');if(dk)dk.innerHTML=`<button class="an-pr-act green" onclick="bdCheck()">Проверить щиток</button><button class="an-pr-act ${bd.powered?'on':''}" onclick="bdPower()">${bd.powered?'Снять напряжение':'Подать напряжение'}</button>`;
  const ub=$('bdUndoBtn'),rb=$('bdRedoBtn');if(ub)ub.disabled=!bdHist.length;if(rb)rb.disabled=!bdFuture.length;
  bdHintUpdate();
}
/* ---------- loop ---------- */
function bdLoop(now){
  requestAnimationFrame(bdLoop);
  if(!bdReady)return;const page=$('page-board');if(page&&!page.classList.contains('active'))return;
  now=now||performance.now();const dt=Math.min(0.05,Math.max(0.001,(now-(bdLast||now))/1000));bdLast=now;bdTime+=dt;
  if(bdCtl)bdCtl.update();
  bdPhoneTick(dt);
  bd.devices.forEach(d=>{if(d._g)d._g.userData.models.forEach(m=>m.userData.tick(dt,bdTime));});
  if(bdG.loads){bdG.loads.light.userData.tick(dt,bdTime);bdG.loads.sock.userData.tick(dt,bdTime);if(bdG.loads.tick)bdG.loads.tick(dt);}
  for(let i=bdG.fx.children.length-1;i>=0;i--){const p=bdG.fx.children[i],u=p.userData;u.v.y-=9.8*dt;p.position.addScaledVector(u.v,dt);u.life-=dt;p.material.opacity=Math.max(0,u.life*1.5);if(u.life<=0){bdG.fx.remove(p);p.material.dispose();}}
  const pend=bdPending||(bdDrag&&bdDrag.kind==='wire'?bdDrag.from:null);
  if(pend&&bdTerms[pend])bdTerms[pend].mesh.material.emissiveIntensity=1.1+0.35*Math.sin(bdTime*6);
  ['L','L1','L2','L3'].forEach(r=>{const lm=M3D_CACHE['bdw'+r+'live'];if(lm)lm.emissiveIntensity=0.35+0.3*Math.sin(bdTime*5);});
  bdG.marks.children.forEach(m=>{if(m.userData.pulse)m.scale.setScalar(1+0.2*Math.sin(bdTime*6));});
  bdRen.render(bdScene,bdCam);
}
"""
