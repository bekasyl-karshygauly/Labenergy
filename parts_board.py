# -*- coding: utf-8 -*-
"""
«Щиток» — apartment distribution board assembled in 3D.
Put devices on a DIN rail (with wrong ratings available as traps), wire them by
clicking terminals, run a rule check (order, RCD, N/PE separation, breaker vs
cable), then power it up and run leak / overload / short-circuit tests.
"""

BOARD_JS = r"""
/* ================= APARTMENT DISTRIBUTION BOARD (3D) ================= */
const BD_SLOTS=14,BD_SLOT=1.8,BD_RAIL_Y=1.5,BD_BUS=8;
const BD_TOPY=2.75+0.38,BD_BOTY=-2.75-0.38;
const BD_DEV={
  qf2:{name:'Вводной автомат 2P C40',short:'Вводной QF',kind:'qf2',slots:2,In:40,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  meter:{name:'Счётчик 5(60) А',short:'Счётчик',kind:'meter',slots:4,
    terms:{Lin:[-2.2,'top','L'],Nin:[2.2,'top','N'],Lout:[-2.2,'bottom','L'],Nout:[2.2,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  rcd40:{name:'УЗО 2P 40 А 30 мА',short:'УЗО 40 А',kind:'rcd',slots:2,In:40,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]},
  rcd25:{name:'УЗО 2P 25 А 30 мА',short:'УЗО 25 А',kind:'rcd',slots:2,In:25,
    terms:{Lin:[-0.9,'top','L'],Nin:[0.9,'top','N'],Lout:[-0.9,'bottom','L'],Nout:[0.9,'bottom','N']},pairs:[['Lin','Lout'],['Nin','Nout']]}
};
[6,10,16,25,32,40].forEach(I=>{BD_DEV['qf'+I]={name:'Автомат 1P C'+I,short:'C'+I,kind:'qf1',slots:1,In:I,terms:{in:[0,'top','L'],out:[0,'bottom','L']},pairs:[['in','out']]};});
const BD_GROUPS=[
  {id:'light',name:'Свет',cable:'3×1,5 мм²',max:10,ok:[6,10],load:'освещение ≈ 1 кВт',x:-7,P:300},
  {id:'sock',name:'Розетки',cable:'3×2,5 мм²',max:16,ok:[16],load:'розетки до 3,5 кВт',x:0,P:1500},
  {id:'stove',name:'Плита',cable:'3×6 мм²',max:32,ok:[32],load:'плита 7 кВт ≈ 30 А',x:7,P:2000}
];
const BD_TERM_NAMES={Lin:'L вход (сверху)',Nin:'N вход (сверху)',Lout:'L выход (снизу)',Nout:'N выход (снизу)',in:'вход (сверху)',out:'выход (снизу)'};
let bdReady=false,bdScene,bdCam,bdRen,bdCtl,bdLast=0,bdTime=0;
let bd={devices:[],wires:[],next:1,powered:false,passed:false,log:[],results:null};
let bdG={},bdTerms={},bdSel=null,bdPending=null,bdHover=null,bdUndo=[];
const bdRay=window.THREE?new THREE.Raycaster():null,bdPtr=window.THREE?new THREE.Vector2():null;

function bdSave(){try{localStorage.setItem('el_board',JSON.stringify({devices:bd.devices.map(d=>({id:d.id,type:d.type,slot:d.slot,on:d.on,tripped:d.tripped})),wires:bd.wires.map(w=>({a:w.a,b:w.b})),next:bd.next}));}catch(e){}}
function bdLoad(){try{const s=JSON.parse(localStorage.getItem('el_board')||'null');if(s&&Array.isArray(s.devices)){bd.devices=s.devices.filter(d=>BD_DEV[d.type]);bd.wires=s.wires||[];bd.next=s.next||1;}}catch(e){}}
const bdSlotX=i=>-BD_SLOTS*BD_SLOT/2+BD_SLOT/2+i*BD_SLOT;
function bdDevX(d){return bdSlotX(d.slot)+(BD_DEV[d.type].slots-1)*BD_SLOT/2;}

/* ---------- scene ---------- */
function bdInit(){
  const vp=$('bdViewport');if(!vp)return;
  if(!window.THREE){vp.insertAdjacentHTML('beforeend','<div class="an-nogl">⚠️ Не удалось загрузить three.js — проверь интернет.</div>');return;}
  ensureM3D();
  const w=vp.clientWidth||900,h=vp.clientHeight||600;
  bdScene=new THREE.Scene();bdScene.background=new THREE.Color(0x0a1120);
  bdCam=new THREE.PerspectiveCamera(36,w/h,0.1,400);
  bdRen=new THREE.WebGLRenderer({canvas:$('bdCanvas'),antialias:true});
  bdRen.setPixelRatio(Math.min(window.devicePixelRatio||1,2));bdRen.setSize(w,h,false);
  try{const pm=new THREE.PMREMGenerator(bdRen);bdScene.environment=pm.fromScene(anMakeEnvScene(),0.04).texture;pm.dispose();}catch(e){}
  bdScene.add(new THREE.HemisphereLight(0xe0f2fe,0x1e293b,0.6));
  const k=new THREE.DirectionalLight(0xffffff,0.8);k.position.set(6,12,16);bdScene.add(k);
  const f=new THREE.DirectionalLight(0x93c5fd,0.3);f.position.set(-10,-4,8);bdScene.add(f);
  if(THREE.OrbitControls){
    bdCtl=new THREE.OrbitControls(bdCam,bdRen.domElement);bdCtl.enableDamping=true;bdCtl.dampingFactor=0.1;
    bdCtl.minAzimuthAngle=-0.75;bdCtl.maxAzimuthAngle=0.75;bdCtl.minPolarAngle=0.9;bdCtl.maxPolarAngle=2.1;bdCtl.minDistance=8;bdCtl.maxDistance=70;
  }
  bdBuildStatic();
  ['devices','wires','terms','fx'].forEach(n=>{bdG[n]=new THREE.Group();bdScene.add(bdG[n]);});
  const c=bdRen.domElement;
  c.addEventListener('pointermove',bdOnMove);c.addEventListener('pointerdown',e=>{bdG.down={x:e.clientX,y:e.clientY};});
  c.addEventListener('pointerup',bdOnUp);c.addEventListener('pointerleave',()=>{const t=$('bdTip');if(t)t.style.opacity=0;});
  window.addEventListener('keydown',e=>{if(e.key==='Escape'&&bdPending){bdPending=null;bdRefreshTerms();bdRender();}});
  if(window.ResizeObserver)new ResizeObserver(bdResize).observe(vp);
  bdLoad();bdReady=true;bdRebuild();bdFit();bdRender();
  requestAnimationFrame(bdLoop);
}
function bdResize(){const vp=$('bdViewport');if(!vp||!bdRen)return;const w=vp.clientWidth,h=vp.clientHeight;if(!w||!h)return;bdCam.aspect=w/h;bdCam.updateProjectionMatrix();bdRen.setSize(w,h,false);}
function bdFit(){
  const vf=THREE.MathUtils.degToRad(bdCam.fov)/2,hf=Math.atan(Math.tan(vf)*bdCam.aspect);
  const d=Math.max(15.5/Math.tan(hf),13.5/Math.tan(vf))*1.02;
  bdCam.position.set(0,-0.5,d);if(bdCtl){bdCtl.target.set(0,-0.5,0);bdCtl.update();}else bdCam.lookAt(0,-0.5,0);
}
function bdBuildStatic(){
  const M=ensureM3D(),g=new THREE.Group();bdScene.add(g);
  g.add(at(mRBox(30,21,0.6,0.5,new THREE.MeshStandardMaterial({color:0xd7dce3,roughness:0.7})),0,0.5,-2.8));
  g.add(at(mRBox(31,22,0.4,0.6,new THREE.MeshStandardMaterial({color:0x9aa3ae,roughness:0.6})),0,0.5,-3.1));
  // DIN rail
  const rs=new THREE.Shape();rs.moveTo(-0.7,0);rs.lineTo(-0.7,0.1);rs.lineTo(-0.45,0.1);rs.lineTo(-0.45,0.5);rs.lineTo(0.45,0.5);rs.lineTo(0.45,0.1);rs.lineTo(0.7,0.1);rs.lineTo(0.7,0);rs.lineTo(0.35,0);rs.lineTo(0.35,0.42);rs.lineTo(-0.35,0.42);rs.lineTo(-0.35,0);rs.lineTo(-0.7,0);
  const rail=new THREE.Mesh(new THREE.ExtrudeGeometry(rs,{depth:BD_SLOTS*BD_SLOT+1.2,bevelEnabled:false}),M.metals.zinc);
  rail.rotation.y=Math.PI/2;rail.rotation.z=Math.PI/2;rail.position.set(-(BD_SLOTS*BD_SLOT+1.2)/2,BD_RAIL_Y,-2.5);g.add(rail);
  for(let i=0;i<=BD_SLOTS;i++)g.add(at(mBox(0.03,0.5,0.02,new THREE.MeshBasicMaterial({color:0x64748b})),bdSlotX(0)-BD_SLOT/2+i*BD_SLOT,BD_RAIL_Y-3.3,-2.45));
  // N and PE busbars
  [['nbus',-3.9,0x2563eb,'N'],['pebus',-5.4,0x16a34a,'PE']].forEach(([id,y,c,t])=>{
    g.add(at(mBox(13.2,0.5,0.5,new THREE.MeshStandardMaterial({color:c,roughness:0.5})),0,y,-2.25));
    g.add(at(mBox(12.4,0.32,0.3,M.metals.brass),0,y+0.12,-1.9));
    g.add(at(mLabel('Шина '+t,1.8,0.42,{fg:'#fff',bg:t==='N'?'#1d4ed8':'#15803d'}),-7.6,y,-1.98));
  });
  // incoming cable
  g.add(mTube([[-11.4,11.5,-1.5],[-11.4,9.6,-1.5],[-11.4,8.9,-1.4]],0.42,M.plastics.carbonBlack,16,12));
  g.add(at(mLabel('ВВОД ~230 В\n(L · N · PE)',3.2,0.9,{fg:'#0f172a',bg:'#fef3c7'}),-7.6,9.6,-2.45));
  BD_GROUPS.forEach(gr=>{
    g.add(mTube([[gr.x,-7.9,-1.4],[gr.x,-8.9,-1.5],[gr.x,-10.6,-1.5]],0.36,M.plastics.pureWhite,12,10));
    g.add(at(mLabel(gr.name.toUpperCase()+'\n'+gr.cable,3.6,1.0,{fg:'#0f172a',bg:'#e0f2fe'}),gr.x+2.7,-9.2,-2.45));
  });
  // loads in the apartment
  const lamp=buildProcedural3DModel('lamp',{});lamp.scale.setScalar(0.45);lamp.position.set(BD_GROUPS[0].x,-12.4,-1.5);bdScene.add(lamp);
  const sock=buildProcedural3DModel('socket',{state:{plug:true}});sock.scale.setScalar(0.42);sock.position.set(BD_GROUPS[1].x,-12.4,-1.6);bdScene.add(sock);
  const stove=new THREE.Group();stove.position.set(BD_GROUPS[2].x,-12.4,-1.6);bdScene.add(stove);
  stove.add(at(mRBox(3.0,1.8,0.5,0.15,M.plastics.pureWhite),0,0,0));
  const burners=[];[[-0.7,0.4],[0.7,0.4],[-0.7,-0.4],[0.7,-0.4]].forEach(([x,y])=>{const m=new THREE.MeshStandardMaterial({color:0x111827,emissive:0xff3300,emissiveIntensity:0});burners.push(m);stove.add(at(mCyl(0.32,0.32,0.08,m,24),x,y,0.3,Math.PI/2));});
  bdG.loads={light:lamp,sock:sock,stove:{burners}};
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
  const def=BD_DEV[d.type],g=new THREE.Group();g.userData.bdDev=d.id;g.userData.models=[];
  const add=m=>{g.add(m);g.userData.models.push(m);return m;};
  if(def.kind==='qf1'){add(createBreakerModel());bdLabelOn(g,'C'+def.In,0);}
  if(def.kind==='qf2'){[-0.9,0.9].forEach(x=>{const m=add(createBreakerModel());m.position.x=x;});g.add(at(mBox(1.2,0.18,0.25,ensureM3D().plastics.carbonBlack),0,0.15,2.75));bdLabelOn(g,'C40',-0.9);bdLabelOn(g,'2P',0.9);}
  if(def.kind==='rcd'){add(createRCDModel());g.add(at(mLabel('УЗО '+def.In+' A\nIΔn 30 mA',1.7,0.75,{fg:'#0f172a',bg:'#eef1f4'}),-0.75,-0.85,2.115));}
  if(def.kind==='meter')add(createDinMeterModel());
  g.traverse(m=>{if(m.isMesh){m.userData.bdDev=d.id;if(!m.userData.part)m.userData.part=def.name;}});
  g.position.set(bdDevX(d),BD_RAIL_Y,0);
  return g;
}
function bdAddTerm(id,pos,role,side,name){
  const col=role==='L'?0x8b5a2b:(role==='N'?0x2563eb:(role==='PE'?0x16a34a:0x94a3b8));
  const m=new THREE.Mesh(new THREE.SphereGeometry(0.27,16,12),new THREE.MeshStandardMaterial({color:col,emissive:col,emissiveIntensity:0.35,roughness:0.4}));
  m.position.copy(pos);m.userData={bdTerm:id,role,side,name,base:col};bdG.terms.add(m);
  bdTerms[id]={pos:pos.clone(),role,side,name,mesh:m};
}
function bdRebuild(){
  ['devices','wires','terms'].forEach(n=>{while(bdG[n].children.length)bdG[n].remove(bdG[n].children[0]);});
  bdTerms={};
  ['L','N','PE'].forEach((r,i)=>bdAddTerm('in:'+r,V3(-12.2+i*0.8,8.3,-1.2),r,'inc','Ввод: '+(r==='L'?'L — фаза':(r==='N'?'N — ноль':'PE — защитный'))));
  for(let i=0;i<BD_BUS;i++){const x=-5.25+i*1.5;bdAddTerm('nbus:'+i,V3(x,-3.9+0.55,-1.85),'N','bus','Шина N');bdAddTerm('pebus:'+i,V3(x,-5.4+0.55,-1.85),'PE','bus','Шина PE');}
  BD_GROUPS.forEach(g=>['L','N','PE'].forEach((r,i)=>bdAddTerm('g:'+g.id+':'+r,V3(g.x-0.75+i*0.75,-7.5,-1.3),r,'group',`Группа «${g.name}» (${g.cable}) — ${r}`)));
  bd.devices.forEach(d=>{
    const def=BD_DEV[d.type],grp=bdMakeDevice(d);bdG.devices.add(grp);d._g=grp;
    for(const k in def.terms){const [dx,side,role]=def.terms[k];bdAddTerm(d.id+':'+k,V3(bdDevX(d)+dx,BD_RAIL_Y+(side==='top'?BD_TOPY:BD_BOTY),-0.1),role,side,`${def.short} — ${BD_TERM_NAMES[k]}`);}
  });
  bd.wires=bd.wires.filter(w=>bdTerms[w.a]&&bdTerms[w.b]);
  bd.wires.forEach(w=>bdAddWireMesh(w));
  bdApplyStates();bdRefreshTerms();
}
function bdWireRole(w){const a=bdTerms[w.a].role,b=bdTerms[w.b].role;return a==='PE'||b==='PE'?'PE':(a==='N'||b==='N'?'N':'L');}
function bdAddWireMesh(w){
  const A=bdTerms[w.a],B=bdTerms[w.b];
  const out=s=>s==='bottom'||s==='inc'?-1:1;
  const a1=A.pos.clone().add(V3(0,out(A.side)*1.0,0.7)),b1=B.pos.clone().add(V3(0,out(B.side)*1.0,0.7));
  const mid=a1.clone().lerp(b1,0.5);mid.z=2.6+Math.min(2.2,A.pos.distanceTo(B.pos)*0.08);
  const role=bdWireRole(w),mat=role==='PE'?peStripeMat():wireMat(role==='N'?0x2563eb:0x8b5a2b);
  const m=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([A.pos,a1,mid,b1,B.pos]),48,0.1,8,false),mat);
  m.userData={bdWire:w,part:'Провод '+(role==='PE'?'PE (жёлто-зелёный)':(role==='N'?'N (синий)':'L (коричневый)'))+' — клик удаляет'};
  bdG.wires.add(m);
}
function bdRefreshTerms(){
  const used={};bd.wires.forEach(w=>{used[w.a]=1;used[w.b]=1;});
  for(const id in bdTerms){const t=bdTerms[id],m=t.mesh,p=bdPending===id;
    m.scale.setScalar(p?1.6:(used[id]?0.85:1));m.material.emissiveIntensity=p?1.2:(used[id]?0.15:0.45);m.material.emissive.setHex(p?0xffffff:t.mesh.userData.base);}
}
function bdApplyStates(){
  const loads=bd.energized||{};
  let P=0;BD_GROUPS.forEach(g=>{if(loads[g.id])P+=g.P;});
  bd.devices.forEach(d=>{if(!d._g)return;d._g.userData.models.forEach(m=>m.userData.setState({on:d.on!==false,tripped:!!d.tripped,power:bd.powered?P:0}));});
  const L=bdG.loads;if(!L)return;
  L.light.userData.setState({brightness:loads.light?1:0});
  L.sock.userData.setState({plug:true,fault:!!bd.leakFx});
  L.stove.burners.forEach(m=>m.emissiveIntensity=loads.stove?0.9:0);
}
/* ---------- picking ---------- */
function bdPick(e){
  const r=bdRen.domElement.getBoundingClientRect();
  bdPtr.set(((e.clientX-r.left)/r.width)*2-1,-((e.clientY-r.top)/r.height)*2+1);bdRay.setFromCamera(bdPtr,bdCam);
  const hits=bdRay.intersectObjects([bdG.terms,bdG.wires,bdG.devices],true);
  for(const h of hits){const o=h.object;if(o.userData.isLabel)continue;if(o.userData.bdTerm||o.userData.bdWire||o.userData.bdDev)return o;}
  return null;
}
function bdOnMove(e){
  if(e.buttons)return;
  const o=bdPick(e),tip=$('bdTip'),vr=$('bdViewport').getBoundingClientRect();
  if(bdHover&&bdHover.material&&bdHover.userData.bdWire){bdHover.material=bdHover.userData.baseMat||bdHover.material;}
  bdHover=null;
  if(!o){tip.style.opacity=0;bdRen.domElement.style.cursor='';return;}
  let txt='';
  if(o.userData.bdTerm){txt=`<b>${o.userData.name}</b><span>${bdPending?'клик — соединить проводом':'клик — начать провод'}</span>`;}
  else if(o.userData.bdWire){txt=`<b>${o.userData.part}</b>`;}
  else{const d=bd.devices.find(x=>x.id===o.userData.bdDev);txt=`<b>${d?BD_DEV[d.type].name:''}</b><span>${o.userData.action==='toggle'?'клик по рычагу — вкл/откл':'клик — выбрать'}</span>`;}
  bdRen.domElement.style.cursor='pointer';
  tip.innerHTML=txt;tip.style.left=(e.clientX-vr.left+14)+'px';tip.style.top=(e.clientY-vr.top+12)+'px';tip.style.opacity=1;
}
function bdOnUp(e){
  if(!bdG.down||Math.hypot(e.clientX-bdG.down.x,e.clientY-bdG.down.y)>6)return;
  const o=bdPick(e);
  if(!o){if(bdPending){bdPending=null;bdRefreshTerms();bdRender();}return;}
  if(o.userData.bdTerm){
    const id=o.userData.bdTerm;
    if(!bdPending){bdPending=id;}
    else if(bdPending===id){bdPending=null;}
    else{
      const a=bdPending,b=id;bdPending=null;
      if(bd.wires.some(w=>(w.a===a&&w.b===b)||(w.a===b&&w.b===a)))toast('Эти клеммы уже соединены');
      else{const w={a,b};bd.wires.push(w);bdUndo.push({t:'wire',w});bdAddWireMesh(w);bdChanged();}
    }
    bdRefreshTerms();bdRender();return;
  }
  if(o.userData.bdWire){const w=o.userData.bdWire;bd.wires=bd.wires.filter(x=>x!==w);bdUndo.push({t:'unwire',w});bdRebuild();bdChanged();toast('Провод удалён (↶ — вернуть)');bdRender();return;}
  if(o.userData.bdDev){
    const d=bd.devices.find(x=>x.id===o.userData.bdDev);if(!d)return;
    if(o.userData.action==='toggle'){bdToggleDev(d.id);return;}
    bdSel=d.id;bdRender();
  }
}
/* ---------- editing ---------- */
function bdChanged(){bd.passed=false;bd.results=null;if(bd.powered)bdPowerCompute();bdSave();bdApplyStates();}
function bdPlace(type){
  const def=BD_DEV[type],used=new Array(BD_SLOTS).fill(false);
  bd.devices.forEach(d=>{for(let i=0;i<BD_DEV[d.type].slots;i++)used[d.slot+i]=true;});
  let slot=-1;for(let i=0;i+def.slots<=BD_SLOTS;i++){let ok=true;for(let j=0;j<def.slots;j++)if(used[i+j])ok=false;if(ok){slot=i;break;}}
  if(slot<0){toast('На DIN-рейке нет места — убери лишний аппарат');return;}
  const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};bd.devices.push(d);bdUndo.push({t:'place',id:d.id});bdSel=d.id;bdRebuild();bdChanged();bdRender();
}
function bdRemove(id){
  const d=bd.devices.find(x=>x.id===id);if(!d)return;
  bdUndo.push({t:'remove',d:{...d,_g:undefined},wires:bd.wires.filter(w=>w.a.startsWith(id+':')||w.b.startsWith(id+':'))});
  bd.devices=bd.devices.filter(x=>x.id!==id);bd.wires=bd.wires.filter(w=>!w.a.startsWith(id+':')&&!w.b.startsWith(id+':'));
  if(bdSel===id)bdSel=null;bdRebuild();bdChanged();bdRender();
}
function bdToggleDev(id){const d=bd.devices.find(x=>x.id===id);if(!d)return;if(d.tripped){d.tripped=false;d.on=true;}else d.on=!d.on;bdChanged();bdRender();}
function bdUndoLast(){
  const u=bdUndo.pop();if(!u){toast('Нечего отменять');return;}
  if(u.t==='wire')bd.wires=bd.wires.filter(w=>w!==u.w);
  if(u.t==='unwire')bd.wires.push(u.w);
  if(u.t==='place'){bd.devices=bd.devices.filter(d=>d.id!==u.id);bd.wires=bd.wires.filter(w=>!w.a.startsWith(u.id+':')&&!w.b.startsWith(u.id+':'));}
  if(u.t==='remove'){bd.devices.push(u.d);bd.wires.push(...u.wires);}
  bdRebuild();bdChanged();bdRender();
}
function bdClearWires(){if(!bd.wires.length)return;bdUndo.push({t:'clear',w:bd.wires.slice()});bd.wires=[];bdRebuild();bdChanged();bdRender();}
function bdReset(){bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];bdUndo=[];bdSel=null;bdPending=null;bdRebuild();bdChanged();bdRender();}
function bdSolution(){
  bd.devices=[];bd.wires=[];bd.next=1;bd.powered=false;bd.energized={};bd.log=[];bdUndo=[];
  const P=(type,slot)=>{const d={id:'D'+(bd.next++),type,slot,on:true,tripped:false};bd.devices.push(d);return d.id;};
  const q=P('qf2',0),m=P('meter',2),r=P('rcd40',6),l=P('qf10',8),s=P('qf16',9),st=P('qf32',10);
  const W=(a,b)=>bd.wires.push({a,b});
  W('in:L',q+':Lin');W('in:N',q+':Nin');W('in:PE','pebus:0');
  W(q+':Lout',m+':Lin');W(q+':Nout',m+':Nin');W(m+':Lout',r+':Lin');W(m+':Nout',r+':Nin');
  W(r+':Lout',l+':in');W(r+':Lout',s+':in');W(r+':Lout',st+':in');W(r+':Nout','nbus:0');
  W(l+':out','g:light:L');W(s+':out','g:sock:L');W(st+':out','g:stove:L');
  W('nbus:1','g:light:N');W('nbus:2','g:sock:N');W('nbus:3','g:stove:N');
  W('pebus:1','g:light:PE');W('pebus:2','g:sock:PE');W('pebus:3','g:stove:PE');
  bdSel=null;bdRebuild();bdChanged();bdRender();toast('Показана правильная сборка — разберись, почему именно так, и попробуй собрать сам');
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
function bdCheck(){
  const res=[],add=(ok,t,why)=>res.push({ok,t,why});
  const saved=bd.devices.map(d=>[d.on,d.tripped]);bd.devices.forEach(d=>{d.on=true;d.tripped=false;}); // rules are checked with everything switched on
  const qf2=bdKind('qf2')[0],meter=bdKind('meter')[0],rcd=bdKind('rcd')[0],qf1=bdKind('qf1');
  const miss=[!qf2&&'вводной автомат',!meter&&'счётчик',!rcd&&'УЗО',qf1.length<3&&`автоматы групп (нужно 3, стоит ${qf1.length})`].filter(Boolean);
  add(!miss.length,'Все аппараты на рейке',miss.length?'Не хватает: '+miss.join(', ')+'.':'');
  const all=bdUF();
  add(!(all.same('in:L','in:N')||all.same('in:L','in:PE')),'Нет короткого замыкания','Фаза соединена напрямую с N или PE — при подаче напряжения будет КЗ.');
  add(all.same('in:PE','pebus:0'),'PE ввода — на шине PE','Жёлто-зелёный провод ввода подключают к шине PE.');
  add(!all.same('nbus:0','pebus:0')&&!all.same('in:N','in:PE'),'Шины N и PE разделены','N и PE соединены в щитке. После ввода (система TN-C-S) их объединять нельзя: УЗО будет отключаться, а при обрыве нуля на корпусах приборов появится фаза.');
  if(qf2){
    add(all.same('in:L',qf2.id+':Lin')&&all.same('in:N',qf2.id+':Nin'),'Ввод → вводной автомат (на верхние клеммы)','Фаза и ноль ввода приходят на ВЕРХНИЕ клеммы вводного автомата: он первым отключает всю квартиру.');
    if(meter){const o=bdUF(new Set([qf2.id]));add(!o.same('in:L',meter.id+':Lin'),'Вводной автомат стоит до счётчика','Счётчик подключён мимо вводного автомата.');}
  }
  if(meter&&qf2)add(all.same(qf2.id+':Lout',meter.id+':Lin')&&all.same(qf2.id+':Nout',meter.id+':Nin'),'Вводной автомат → счётчик (L и N)','Выходы вводного автомата идут на входы счётчика: L → L, N → N.');
  if(meter){const o=bdUF(new Set([meter.id]));add(!BD_GROUPS.some(g=>o.same('in:L','g:'+g.id+':L')),'Счётчик не обойдён','Часть групп питается мимо счётчика — это безучётное подключение (штраф).');}
  if(rcd){
    if(meter)add(all.same(meter.id+':Lout',rcd.id+':Lin')&&all.same(meter.id+':Nout',rcd.id+':Nin'),'Счётчик → УЗО (L и N)','Выходы счётчика идут на верхние клеммы УЗО.');
    add(all.same(rcd.id+':Nout','nbus:0'),'Ноль после УЗО — на шину N','Шина N питается с нижней клеммы N УЗО: тогда ноль всех групп проходит через кольцо УЗО.');
    const o=bdUF(new Set([rcd.id]));
    add(!o.same('in:L','g:sock:L'),'Розетки защищены УЗО','Линия розеток питается мимо УЗО — при касании фазы человека никто не защитит (ПУЭ 7.1.79).');
    add(!o.same('in:N','nbus:0'),'Ноль не обходит УЗО','Шина N соединена с нулём мимо УЗО — часть тока пойдёт другим путём, УЗО будет отключаться при включении нагрузки.');
    if(!all.same('nbus:0','pebus:0'))add(!['Lin','Nin','Lout','Nout'].some(k=>all.same(rcd.id+':'+k,'pebus:0')),'PE не идёт через УЗО','Защитный проводник через УЗО не пропускают — иначе УЗО не увидит утечку в PE.');
    if(qf2)add(BD_DEV[rcd.type].In>=BD_DEV[qf2.type].In,'Номинал УЗО не меньше вводного автомата',`УЗО ${BD_DEV[rcd.type].In} А стоит после автомата ${BD_DEV[qf2.type].In} А: при токе 30–40 А его контакты перегреются. Выбери УЗО 40 А.`);
  }
  BD_GROUPS.forEach(g=>{
    const L='g:'+g.id+':L',N='g:'+g.id+':N',PE='g:'+g.id+':PE';
    const br=bdGroupBreaker(g),bypass=bdUF(new Set(qf1.map(b=>b.id))).same('in:L',L);
    if(!br||bypass)add(false,`«${g.name}»: свой автомат`,bypass?'Фаза группы приходит мимо автомата — линия не защищена от перегрузки и КЗ.':'Фаза группы (коричневый провод) не подключена к выходу автомата.');
    else{
      const In=BD_DEV[br.type].In;
      add(g.ok.includes(In),`«${g.name}»: автомат подходит к кабелю ${g.cable}`,In>g.max?`C${In} больше допустимого для кабеля ${g.cable} (не больше C${g.max}): кабель перегреется раньше, чем автомат отключит.`:`C${In} мал для нагрузки «${g.load}» — будет постоянно выбивать.`);
      const o=bdUF(new Set([br.id]));
      add(!(o.same('in:L',br.id+':out')&&!o.same('in:L',br.id+':in')),`«${g.name}»: питание на автомат сверху`,'Питающий провод подключают к верхней клемме автомата, к нагрузке — нижнюю.');
    }
    add(all.same(N,'nbus:0'),`«${g.name}»: N на шине N`,'Синий провод группы подключают к шине N.');
    add(all.same(PE,'pebus:0'),`«${g.name}»: PE на шине PE`,'Жёлто-зелёный провод группы подключают к шине PE.');
  });
  bd.devices.forEach((d,i)=>{d.on=saved[i][0];d.tripped=saved[i][1];});
  bd.results=res;bd.passed=res.every(r=>r.ok);
  if(bd.passed){labDone.board=true;setCookie('energolab_labs',JSON.stringify(labDone));toast('🎉 Щиток собран правильно! Теперь подай напряжение и проверь защиту.');}
  bdRender();
  return bd.passed;
}
/* ---------- power & tests ---------- */
function bdMsg(type,text){bd.log.unshift({type,text});bd.log=bd.log.slice(0,6);}
function bdPowerCompute(){
  bd.energized={};
  if(!bd.powered){bdApplyStates();return;}
  let all=bdUF();
  const qf2=bdKind('qf2')[0],rcd=bdKind('rcd')[0];
  if(all.same('in:L','in:N')||all.same('in:L','in:PE')){
    if(qf2&&qf2.on!==false&&!qf2.tripped){qf2.tripped=true;bdMsg('error','⚡ КЗ! Фаза замкнута на ноль/PE — вводной автомат мгновенно отключил квартиру.');bdSpark(qf2);}
    else if(!qf2)bdMsg('error','🔥 КЗ без вводного автомата — провода ввода раскалились, пожар!');
    all=bdUF();
  }
  if(rcd&&rcd.on!==false&&!rcd.tripped){
    const o=bdUF(new Set([rcd.id]));
    const viaL=BD_GROUPS.filter(g=>all.same('in:L','g:'+g.id+':L')&&!o.same('in:L','g:'+g.id+':L'));
    const badN=viaL.some(g=>o.same('in:N','g:'+g.id+':N')),nPe=all.same('nbus:0','pebus:0');
    if(viaL.length&&(badN||nPe)){rcd.tripped=true;bdMsg('error',`🛡 УЗО отключилось сразу при подаче напряжения: ${nPe?'шины N и PE соединены — часть рабочего тока уходит в PE':'ноль группы идёт мимо УЗО'}, токи L и N через УЗО не равны.`);bdSpark(rcd);all=bdUF();}
  }
  BD_GROUPS.forEach(g=>{bd.energized[g.id]=all.same('in:L','g:'+g.id+':L')&&all.same('in:N','g:'+g.id+':N');});
  bdApplyStates();
}
function bdPower(){
  bd.powered=!bd.powered;bd.log=[];
  if(bd.powered){bdPowerCompute();const on=BD_GROUPS.filter(g=>bd.energized[g.id]).map(g=>g.name);bdMsg(on.length===3?'success':'warn',on.length?`💡 Под напряжением: ${on.join(', ')}.${on.length<3?' Остальные группы не запитаны — проверь провода и аппараты.':''}`:'Ни одна группа не получила питание.');}
  else{bd.energized={};bdApplyStates();}
  bdRender();
}
function bdTest(kind){
  if(!bd.powered){toast('Сначала подай напряжение');return;}
  const all=bdUF(),qf1=bdKind('qf1'),rcd=bdKind('rcd')[0],qf2=bdKind('qf2')[0];
  if(kind==='leak'){
    if(!bd.energized.sock){toast('Розетки сейчас обесточены');return;}
    const viaRcd=rcd&&rcd.on!==false&&!rcd.tripped&&!bdUF(new Set([rcd.id])).same('in:L','g:sock:L');
    bd.leakFx=true;setTimeout(()=>{bd.leakFx=false;bdApplyStates();},1500);
    if(viaRcd){rcd.tripped=true;bdMsg('success','🛡 Человек коснулся фазы в розетке: утечка 200 мА → УЗО отключило за 0,03 с. Жизнь спасена.');bdSpark(rcd);}
    else bdMsg('error','☠️ Человек коснулся фазы в розетке: через тело течёт 200 мА, но УЗО на этой линии нет (или оно отключено) — защита не сработала.');
  }
  if(kind==='over'){
    if(!bd.energized.sock){toast('Розетки сейчас обесточены');return;}
    const br=bdGroupBreaker(BD_GROUPS[1]),I=26;
    if(br&&BD_DEV[br.type].In*1.45<I){br.tripped=true;bdMsg('success',`🔥 Перегрузка розеток 6 кВт (26 А): автомат C${BD_DEV[br.type].In} отключил линию — 26 А > 1,45 × ${BD_DEV[br.type].In} А. Кабель 2,5 мм² цел.`);bdSpark(br);}
    else bdMsg('error',`🔥 Перегрузка розеток 6 кВт (26 А): ${br?'автомат C'+BD_DEV[br.type].In+' держит этот ток':'автомата нет'}, а кабель 2,5 мм² рассчитан на 25 А — изоляция греется в стене. Нужен C16.`);
  }
  if(kind==='kz'){
    if(!bd.energized.stove){toast('Плита сейчас обесточена');return;}
    const br=bdGroupBreaker(BD_GROUPS[2]);
    if(br){br.tripped=true;bdMsg('success',`⚡ КЗ в кабеле плиты: автомат C${BD_DEV[br.type].In} мгновенно отключил только эту линию. Свет и розетки работают — так и должно быть.`);bdSpark(br);}
    else if(qf2){qf2.tripped=true;bdMsg('warn','⚡ КЗ в кабеле плиты: своего автомата нет — отключился вводной, вся квартира без света.');bdSpark(qf2);}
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
/* ---------- side panel ---------- */
function bdRender(){
  const el=$('bdSide');if(!el)return;
  const cnt=t=>bd.devices.filter(d=>d.type===t).length;
  const sel=bd.devices.find(d=>d.id===bdSel);
  const res=bd.results;
  const steps=[bd.devices.length>=6,bd.wires.length>=10,bd.passed];
  el.innerHTML=`
  <div class="bd-steps">${['Аппараты','Провода','Проверка'].map((s,i)=>`<span class="${steps[i]?'done':''}"><i>${steps[i]?'✓':i+1}</i>${s}</span>`).join('')}</div>
  <div class="an-pr-sec"><div class="an-pr-sec-t">1 · Аппараты на DIN-рейку <small>клик — ставится в первое свободное место</small></div>
    <div class="bd-pal">${Object.keys(BD_DEV).map(t=>`<button class="bd-pal-item ${cnt(t)?'used':''}" onclick="bdPlace('${t}')"><b>${BD_DEV[t].name}</b><small>${BD_DEV[t].slots} мод.${cnt(t)?' · стоит '+cnt(t):''}</small></button>`).join('')}</div>
    <p class="bd-note">Подсказка: сечение кабеля каждой группы написано на табличке внизу щитка. Автомат защищает кабель — его номинал не может быть больше допустимого для кабеля.</p>
    ${sel?`<div class="bd-sel"><b>Выбрано: ${BD_DEV[sel.type].name}</b><div class="bd-row"><button class="an-pr-act ${sel.tripped?'danger':''}" onclick="bdToggleDev('${sel.id}')">${sel.tripped?'Взвести':(sel.on!==false?'Отключить':'Включить')}</button><button class="an-pr-act danger" onclick="bdRemove('${sel.id}')">Убрать с рейки</button></div></div>`:''}
  </div>
  <div class="an-pr-sec"><div class="an-pr-sec-t">2 · Провода <small>${bd.wires.length} шт.</small></div>
    <p class="bd-note">${bdPending?`Выбрана клемма <b>${bdTerms[bdPending]?bdTerms[bdPending].name:''}</b> — кликни вторую (Esc — отмена).`:'Кликни клемму-шарик, затем вторую — появится провод. Цвет выбирается сам: L — коричневый, N — синий, PE — жёлто-зелёный. Клик по проводу — удалить.'}</p>
    <div class="bd-row"><button class="an-pr-act" onclick="bdUndoLast()">↶ Отменить</button><button class="an-pr-act" onclick="bdClearWires()">Убрать все провода</button></div>
  </div>
  <div class="an-pr-sec"><div class="an-pr-sec-t">3 · Проверка и испытания</div>
    <div class="bd-row"><button class="an-pr-act green" onclick="bdCheck()">🔍 Проверить щиток</button><button class="an-pr-act ${bd.powered?'on':''}" onclick="bdPower()">${bd.powered?'⏹ Снять напряжение':'⚡ Подать напряжение'}</button></div>
    ${res?`<div class="bd-score ${bd.passed?'ok':''}">${bd.passed?'🎉 Всё верно — щиток собран по правилам!':`Ошибок: ${res.filter(r=>!r.ok).length} из ${res.length} проверок`}</div>
      <ul class="bd-res">${res.map(r=>`<li class="${r.ok?'ok':'bad'}"><i>${r.ok?'✓':'✕'}</i><div><b>${r.t}</b>${r.ok?'':`<span>${r.why}</span>`}</div></li>`).join('')}</ul>`:''}
    ${bd.powered?`<div class="bd-row"><button class="an-pr-act danger" onclick="bdTest('leak')">🧍 Касание фазы в розетке</button><button class="an-pr-act danger" onclick="bdTest('over')">🔥 Перегрузка розеток 6 кВт</button><button class="an-pr-act danger" onclick="bdTest('kz')">⚡ КЗ в линии плиты</button><button class="an-pr-act" onclick="bdResetTrips()">Взвести всё</button></div>`:''}
    ${bd.log.length?`<div class="bd-log">${bd.log.map(m=>`<div class="msg ${m.type}">${m.text}</div>`).join('')}</div>`:''}
  </div>
  <div class="bd-row bd-foot"><button class="an-pr-reset" title="Начать заново" onclick="bdReset()">↺ Заново</button><button class="an-pr-act" onclick="bdSolution()">💡 Показать правильную сборку</button></div>`;
}
/* ---------- loop ---------- */
function bdLoop(now){
  requestAnimationFrame(bdLoop);
  if(!bdReady)return;const page=$('page-board');if(page&&!page.classList.contains('active'))return;
  now=now||performance.now();const dt=Math.min(0.05,Math.max(0.001,(now-(bdLast||now))/1000));bdLast=now;bdTime+=dt;
  if(bdCtl)bdCtl.update();
  bd.devices.forEach(d=>{if(d._g)d._g.userData.models.forEach(m=>m.userData.tick(dt,bdTime));});
  if(bdG.loads){bdG.loads.light.userData.tick(dt,bdTime);bdG.loads.sock.userData.tick(dt,bdTime);}
  for(let i=bdG.fx.children.length-1;i>=0;i--){const p=bdG.fx.children[i],u=p.userData;u.v.y-=9.8*dt;p.position.addScaledVector(u.v,dt);u.life-=dt;p.material.opacity=Math.max(0,u.life*1.5);if(u.life<=0){bdG.fx.remove(p);p.material.dispose();}}
  const pulse=0.35+0.3*Math.sin(bdTime*6);if(bdPending&&bdTerms[bdPending])bdTerms[bdPending].mesh.material.emissiveIntensity=0.8+pulse;
  bdRen.render(bdScene,bdCam);
}
"""
