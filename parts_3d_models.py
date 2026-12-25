# -*- coding: utf-8 -*-
"""
Detailed procedural 3D models (Three.js r128) — part 1: shared helpers and
small/low-voltage components.

Every model returned by buildProcedural3DModel() follows one contract:
  model.userData.layers   {layerId: THREE.Group}       toggleable layers
  model.userData.shells   {layerId: true}             layers that go "x-ray" instead of disappearing
  model.userData.anchors  {detailId|termId: Object3D} points the callouts / wires / camera aim at
  model.userData.path     [Vector3,...] (local)        current path from terminal t1 to t2
  model.userData.state    current state; setState({...}) changes it, tick(dt,t) animates towards it
Meshes carry userData.part (human name), userData.detail (detail id) and
optionally userData.action ('toggle' | 'press' | ...) for click interaction.
"""

MODELS_JS = r"""
/* ================= PROCEDURAL 3D MODELS (THREE.JS) ================= */
/* Materials are created lazily so the app still starts if three.js failed to load */
let M3D=null;
const M3D_CACHE={};
function ensureM3D(){
  if(M3D||!window.THREE)return M3D;
  const S=(c,m,r,x)=>new THREE.MeshStandardMaterial(Object.assign({color:c,metalness:m,roughness:r},x||{}));
  const G=(c,o,x)=>new THREE.MeshPhysicalMaterial(Object.assign({color:c,transparent:true,opacity:o,roughness:0.06,metalness:0,clearcoat:1,clearcoatRoughness:0.05,depthWrite:false,side:THREE.DoubleSide},x||{}));
  M3D={
    metals:{
      copper:S(0xc8743c,0.9,0.3),shinyCopper:S(0xe0874a,0.95,0.22),enamel:S(0xb4572a,0.75,0.32),
      steel:S(0xb9c0c9,0.9,0.3),zinc:S(0xaab4bf,0.85,0.4),brass:S(0xd6aa3e,0.9,0.3),
      silver:S(0xeef1f5,1,0.14),gold:S(0xf2c14e,1,0.18),darkIron:S(0x434b57,0.75,0.5),
      tin:S(0xd5dbe2,0.95,0.22),nickel:S(0xcfd5dc,1,0.2),lamination:S(0x59626e,0.8,0.42),
      aluminium:S(0xc9cfd6,0.9,0.28),lead:S(0x7b8089,0.6,0.55),tungsten:S(0x9aa0a8,0.9,0.3)
    },
    plastics:{
      darkCase:S(0x262f3d,0,0.55),whiteDIN:S(0xeef1f4,0,0.42),greyDIN:S(0xc4cad3,0,0.5),
      slateBase:S(0x141b29,0,0.75),redTerminal:S(0xdc2626,0,0.38),blueTerminal:S(0x2563eb,0,0.38),
      greenGround:S(0x16a34a,0,0.4),yellowGround:S(0xeab308,0,0.4),yellowAccent:S(0xf5c518,0,0.4),
      ceramicBeige:S(0xe6d3ae,0,0.6),pureWhite:S(0xf8fafc,0,0.65),carbonBlack:S(0x15171c,0,0.55),
      pRegion:S(0x2563eb,0.1,0.35,{emissive:0x0b2a6b,emissiveIntensity:0.5}),
      nRegion:S(0xd4a017,0.1,0.35,{emissive:0x4a3500,emissiveIntensity:0.5}),
      pnBarrier:S(0x22d3ee,0,0.2,{emissive:0x06b6d4,emissiveIntensity:0.8}),
      soilLoam:S(0x4a3426,0,0.95),soilClay:S(0x7a5236,0,0.95),soilGravel:S(0x6b6259,0,0.9),grass:S(0x3f7d2c,0,0.9),
      ferriteCore:S(0x2b2d31,0.35,0.62),bakelite:S(0x3b2518,0,0.45),bobbin:S(0x1f2937,0,0.55),
      rubber:S(0x0d0f12,0,0.85),greenBtn:S(0x16a34a,0,0.28),redBtn:S(0xdc2626,0,0.28),
      paper:S(0xe8e1cf,0,0.9),pcb:S(0x14532d,0,0.6),yellowDMM:S(0xf2b705,0,0.5),
      navy:S(0x1e2b55,0,0.7),label:S(0xffffff,0,0.6),greyPlastic:S(0x8a929e,0,0.55)
    },
    glass:{
      clear:G(0xeaf4ff,0.18),
      ledGreen:G(0x22c55e,0.55),ledRed:G(0xff3b30,0.55),
      amberCasing:G(0xf6b24a,0.2),clearCase:G(0xdbeafe,0.16)
    }
  };
  return M3D;
}

/* ---------- small geometry helpers ---------- */
function V3(x,y,z){return new THREE.Vector3(x,y,z);}
function toV3(p){return p&&p.isVector3?p:new THREE.Vector3(p[0],p[1],p[2]);}
function mBox(w,h,d,mat){return new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);}
function mCyl(rt,rb,h,mat,seg,open,ts,tl){return new THREE.Mesh(new THREE.CylinderGeometry(rt,rb,h,seg||28,1,!!open,ts||0,tl===undefined?Math.PI*2:tl),mat);}
function mSph(r,mat,ws,hs){return new THREE.Mesh(new THREE.SphereGeometry(r,ws||24,hs||16),mat);}
function mTor(R,r,mat,rs,ts,arc){return new THREE.Mesh(new THREE.TorusGeometry(R,r,rs||10,ts||40,arc===undefined?Math.PI*2:arc),mat);}
function mTube(pts,r,mat,seg,rs,closed){
  const c=new THREE.CatmullRomCurve3(pts.map(toV3),!!closed);
  return new THREE.Mesh(new THREE.TubeGeometry(c,seg||Math.max(20,pts.length*12),r,rs||10,!!closed),mat);
}
function mLathe(profile,mat,seg){return new THREE.Mesh(new THREE.LatheGeometry(profile.map(p=>new THREE.Vector2(p[0],p[1])),seg||40),mat);}
function mRBox(w,h,d,r,mat){
  const bs=Math.min(r*0.6,d*0.18,w*0.2,h*0.2);
  const W=w-2*bs,H=h-2*bs,R=Math.max(0.005,Math.min(r-bs,W/2-0.001,H/2-0.001));
  const s=new THREE.Shape(),x=-W/2,y=-H/2;
  s.moveTo(x+R,y);s.lineTo(x+W-R,y);s.quadraticCurveTo(x+W,y,x+W,y+R);
  s.lineTo(x+W,y+H-R);s.quadraticCurveTo(x+W,y+H,x+W-R,y+H);
  s.lineTo(x+R,y+H);s.quadraticCurveTo(x,y+H,x,y+H-R);
  s.lineTo(x,y+R);s.quadraticCurveTo(x,y,x+R,y);
  const geo=new THREE.ExtrudeGeometry(s,{depth:Math.max(0.01,d-2*bs),bevelEnabled:true,bevelThickness:bs,bevelSize:bs,bevelSegments:3,curveSegments:8});
  geo.translate(0,0,-(d-2*bs)/2);
  return new THREE.Mesh(geo,mat);
}
function at(o,x,y,z,rx,ry,rz){o.position.set(x,y,z);o.rotation.set(rx||0,ry||0,rz||0);return o;}
function tag(o,part,detail,action){
  o.traverse(m=>{if(m.isMesh){m.userData.part=part;if(detail)m.userData.detail=detail;if(action)m.userData.action=action;}});
  return o;
}
function helixPts(r,len,turns,n,axis){
  const pts=[];n=n||Math.ceil(turns*16);
  for(let i=0;i<=n;i++){
    const t=i/n,a=t*turns*Math.PI*2,s=(t-0.5)*len;
    if(axis==='y')pts.push(V3(Math.cos(a)*r,s,Math.sin(a)*r));
    else if(axis==='z')pts.push(V3(Math.cos(a)*r,Math.sin(a)*r,s));
    else pts.push(V3(s,Math.cos(a)*r,Math.sin(a)*r));
  }
  return pts;
}
function mHelix(r,len,turns,wire,mat,axis){
  return new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helixPts(r,len,turns,null,axis)),Math.ceil(turns*24),wire,6,false),mat);
}
function mScrew(r,mat,slot){
  const g=new THREE.Group();
  g.add(mCyl(r,r*1.05,r*0.55,mat||ensureM3D().metals.steel,20));
  const sm=ensureM3D().plastics.carbonBlack;
  const s1=mBox(r*1.6,r*0.25,r*0.22,sm);s1.position.y=r*0.2;g.add(s1);
  if(slot==='cross'){const s2=mBox(r*0.22,r*0.25,r*1.6,sm);s2.position.y=r*0.2;g.add(s2);}
  return g; // axis = +Y
}
function canvasTex(w,h,draw){
  const c=document.createElement('canvas');c.width=w;c.height=h;
  const x=c.getContext('2d');draw(x,w,h);
  const t=new THREE.CanvasTexture(c);t.anisotropy=4;t.userData={canvas:c,ctx:x,draw};
  return t;
}
function mLabel(text,w,h,o){
  o=o||{};
  const pw=o.pw||256,ph=Math.max(16,Math.round(pw*h/w));
  const tex=canvasTex(pw,ph,(x,W,H)=>{
    if(o.bg){x.fillStyle=o.bg;x.fillRect(0,0,W,H);}else x.clearRect(0,0,W,H);
    const lines=String(text).split('\n'),face=n=>`${o.weight||800} ${n}px Segoe UI,Inter,Arial,sans-serif`;
    let fs=o.size||Math.floor(H/lines.length*0.72);
    x.fillStyle=o.fg||'#111827';x.font=face(fs);
    // a long line shrinks to the plate instead of running off its edge
    const wide=Math.max(...lines.map(s=>x.measureText(s).width)),room=W*(o.align==='left'?0.9:0.94);
    if(wide>room){fs=Math.floor(fs*room/wide);x.font=face(fs);}
    x.textAlign=o.align||'center';x.textBaseline='middle';
    lines.forEach((ln,i)=>x.fillText(ln,o.align==='left'?W*0.06:W/2,H/2+(i-(lines.length-1)/2)*fs*1.12));
  });
  const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:tex,transparent:!o.bg,roughness:0.6,metalness:0,depthWrite:!!o.bg,polygonOffset:true,polygonOffsetFactor:-2}));
  m.userData.isLabel=true;
  return m;
}
function peStripeMat(){
  if(M3D_CACHE.pe)return M3D_CACHE.pe;
  const t=canvasTex(128,32,(x,W,H)=>{
    x.fillStyle='#16a34a';x.fillRect(0,0,W,H);x.fillStyle='#facc15';
    for(let i=-H;i<W+H;i+=32){x.beginPath();x.moveTo(i,0);x.lineTo(i+16,0);x.lineTo(i+16+H*0.6,H);x.lineTo(i+H*0.6,H);x.fill();}
  });
  t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(10,1);
  return M3D_CACHE.pe=new THREE.MeshStandardMaterial({map:t,roughness:0.45});
}
function wireMat(color){
  const k='w'+color;if(M3D_CACHE[k])return M3D_CACHE[k];
  return M3D_CACHE[k]=new THREE.MeshStandardMaterial({color,roughness:0.42,metalness:0.05});
}
function profR(prof,y){ // radius of lathe profile [[r,y],...] at height y
  for(let i=1;i<prof.length;i++){
    const a=prof[i-1],b=prof[i];
    if((y>=a[1]&&y<=b[1])||(y<=a[1]&&y>=b[1])){const t=(y-a[1])/((b[1]-a[1])||1);return a[0]+(b[0]-a[0])*t;}
  }
  return prof[0][0];
}

/* ---------- model scaffold ---------- */
function mkModel(type,viewDir){
  const g=new THREE.Group();g.name=type+'_root';
  g.userData={type,anchors:{},layers:{},shells:{},state:{},path:[],paths:{},anims:[],viewDir:viewDir||[0.45,0.35,1]};
  g.userData.setState=function(s){Object.assign(g.userData.state,s||{});if(g.userData.onState)g.userData.onState(g.userData.state);};
  g.userData.tick=function(dt,t){const st=g.userData.state;for(const f of g.userData.anims)f(dt,t||0,st);};
  return g;
}
function mLayer(g,id,shell,parent){
  const L=new THREE.Group();L.name='layer_'+id;L.userData.layerId=id;
  (parent||g).add(L);g.userData.layers[id]=L;if(shell)g.userData.shells[id]=true;
  return L;
}
function mAnchor(g,id,x,y,z,parent,view){
  const o=new THREE.Object3D();o.position.set(x,y,z);o.name='anchor_'+id;
  if(view)o.userData.view=view;
  (parent||g).add(o);g.userData.anchors[id]=o;return o;
}
function approach(cur,target,dt,speed){return cur+(target-cur)*Math.min(1,dt*(speed||9));}

/* Layer display mode: 'on' | 'xray' | 'off'. X-ray swaps every mesh to a faint
   transparent clone so the internals stay visible but the shell still reads. */
function setModelLayer(model,id,mode){
  const L=model&&model.userData.layers[id];if(!L)return;
  L.visible=mode!=='off';
  L.traverse(m=>{
    if(!m.isMesh)return;
    if(!m.userData.baseMat)m.userData.baseMat=m.material;
    if(mode==='xray'){
      const b=m.userData.baseMat,key='x'+b.uuid;
      if(!M3D_CACHE[key]){
        const x=b.clone();x.transparent=true;x.opacity=m.userData.isLabel?0.05:0.13;x.depthWrite=false;
        if(x.emissive){x.emissive.setHex(0x0ea5e9);x.emissiveIntensity=0.12;}
        M3D_CACHE[key]=x;
      }
      m.material=M3D_CACHE[key];m.renderOrder=10;m.userData.xray=true;
    }else{
      m.material=m.userData.baseMat;m.renderOrder=0;m.userData.xray=false;
    }
  });
  model.userData.layerModes=model.userData.layerModes||{};
  model.userData.layerModes[id]=mode;
}

/* ===================================================================== */
/* 1. RESISTOR — carbon film, 4 colour bands follow the value              */
/* ===================================================================== */
const RES_COLORS=[0x15161a,0x7a3b12,0xd62828,0xf26b1d,0xf5c400,0x1f9d48,0x2563eb,0x7c3aed,0x9ca3af,0xf8fafc];
function resistorBands(R){
  R=Math.max(1,+R||220);let e=0,v=R;
  while(v>=99.5){v/=10;e++;}
  while(v<9.95&&e>-2){v*=10;e--;}
  v=Math.round(v);if(v>=100){v=10;e++;}
  return [Math.floor(v/10),v%10,e];
}
function createResistorModel(o){
  const M=ensureM3D(),g=mkModel('resistor',[0.25,0.45,1]);
  const paint=mLayer(g,'paint',true),core=mLayer(g,'core'),spiral=mLayer(g,'spiral'),caps=mLayer(g,'caps'),leads=mLayer(g,'leads');
  const prof=[[0,-2.1],[0.6,-2.1],[0.72,-1.95],[0.76,-1.6],[0.71,-1.25],[0.6,-1.05],[0.58,-0.7],[0.58,0.7],[0.6,1.05],[0.71,1.25],[0.76,1.6],[0.72,1.95],[0.6,2.1],[0,2.1]];
  const bodyMat=new THREE.MeshStandardMaterial({color:0xd9c49b,roughness:0.55,emissive:0x000000});
  const body=mLathe(prof,bodyMat,56);body.rotation.z=-Math.PI/2;
  paint.add(tag(body,'Лаковое покрытие корпуса','paint'));
  const bandX=[-1.5,-0.55,0.1,1.5];
  const bandMats=bandX.map(()=>new THREE.MeshStandardMaterial({color:0,roughness:0.45}));
  bandX.forEach((x,i)=>{
    const r=profR(prof,x)+0.014;
    const b=at(mCyl(r,r,0.26,bandMats[i],56),x,0,0,0,0,Math.PI/2);
    paint.add(tag(b,i===3?'Полоса допуска (±5 %)':'Цветная полоса маркировки','paint'));
  });
  // ceramic rod + helical carbon film (the cut groove sets resistance)
  core.add(tag(at(mCyl(0.5,0.5,3.5,M.plastics.pureWhite,40),0,0,0,0,0,Math.PI/2),'Керамический стержень Al₂O₃','core'));
  const filmMat=new THREE.MeshStandardMaterial({color:0x1d1f24,roughness:0.5,emissive:0x000000});
  const film=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helixPts(0.52,3.0,9,220,'x')),260,0.085,8,false),filmMat);
  spiral.add(tag(film,'Резистивная угольная плёнка (спираль)','spiral'));
  [-1.85,1.85].forEach(x=>{
    caps.add(tag(at(mCyl(0.62,0.62,0.42,M.metals.tin,40),x,0,0,0,0,Math.PI/2),'Металлический колпачок','caps'));
    caps.add(tag(at(mTor(0.6,0.04,M.metals.tin,8,40),x+(x<0?-0.2:0.2),0,0,0,Math.PI/2,0),'Металлический колпачок','caps'));
  });
  [-1,1].forEach(s=>{
    leads.add(tag(mTube([[s*2.05,0,0],[s*2.75,0,0],[s*3.02,-0.22,0],[s*3.1,-0.7,0],[s*3.1,-2.4,0]],0.075,M.metals.tin,40,8),s<0?'Вывод 1 (лужёная медь)':'Вывод 2 (лужёная медь)','leads'));
  });
  mAnchor(g,'paint',bandX[0],0.82,0);mAnchor(g,'spiral',0.3,0.6,0.1);mAnchor(g,'core',1.0,0,0.52);
  mAnchor(g,'leads',-3.1,-1.5,0);mAnchor(g,'caps',1.85,0.64,0);
  mAnchor(g,'t1',-3.1,-2.4,0);mAnchor(g,'t2',3.1,-2.4,0);
  g.userData.path=[V3(-3.1,-2.4,0),V3(-3.1,-0.7,0),V3(-2.75,0,0),V3(-1.8,0,0)]
    .concat(helixPts(0.6,3.0,9,60,'x')).concat([V3(1.8,0,0),V3(2.75,0,0),V3(3.1,-0.7,0),V3(3.1,-2.4,0)]);
  g.userData.onState=st=>{
    const b=resistorBands(st.R||220);
    bandMats[0].color.setHex(RES_COLORS[b[0]]);bandMats[1].color.setHex(RES_COLORS[b[1]]);
    bandMats[2].color.setHex(b[2]>=0?RES_COLORS[b[2]]:(b[2]===-1?0xd4af37:0xc0c0c0));
    bandMats[2].metalness=b[2]<0?0.9:0;
    bandMats[3].color.setHex(0xd4af37);bandMats[3].metalness=0.9;bandMats[3].roughness=0.25;
  };
  g.userData.anims.push((dt,t,st)=>{
    const h=Math.min(1,st.heat||0);
    bodyMat.emissive.setRGB(h*0.7,h*0.12,0);filmMat.emissive.setRGB(h,h*0.3,0);
  });
  g.userData.setState({R:220});
  return g;
}

/* ===================================================================== */
/* 2. DIODE 1N4007 (DO-41)                                                 */
/* ===================================================================== */
function createDiodeModel(o){
  const M=ensureM3D(),g=mkModel('diode',[0.2,0.5,1]);
  const casing=mLayer(g,'casing',true),pL=mLayer(g,'crystal_p'),nL=mLayer(g,'crystal_n'),bar=mLayer(g,'barrier'),leads=mLayer(g,'leads');
  const prof=[[0,-1.35],[0.42,-1.35],[0.55,-1.22],[0.58,-1.0],[0.58,1.0],[0.55,1.22],[0.42,1.35],[0,1.35]];
  const body=mLathe(prof,M.plastics.carbonBlack,48);body.rotation.z=-Math.PI/2;
  casing.add(tag(body,'Пластиковый корпус DO-41','cathode_band'));
  casing.add(tag(at(mCyl(0.595,0.595,0.42,M.metals.silver,48),0.85,0,0,0,0,Math.PI/2),'Полоса катода (−)','cathode_band'));
  const lab=at(mLabel('1N4007',1.3,0.36,{fg:'#cbd5e1',pw:256}),-0.25,0,0.59);casing.add(lab);
  // internal slugs + die sandwich
  [-1,1].forEach(s=>leads.add(tag(at(mCyl(0.2,0.2,0.85,M.metals.copper,20),s*0.88,0,0,0,0,Math.PI/2),'Медный вывод-тоководник','leads')));
  const pMat=M.plastics.pRegion.clone(),nMat=M.plastics.nRegion.clone(),bMat=M.plastics.pnBarrier.clone();
  pL.add(tag(at(mBox(0.4,0.62,0.62,pMat),-0.24,0,0),'Область P — АНОД (+)','crystal_p'));
  nL.add(tag(at(mBox(0.4,0.62,0.62,nMat),0.24,0,0),'Область N — КАТОД (−)','crystal_n'));
  const barrier=at(mBox(0.08,0.64,0.64,bMat),0,0,0);bar.add(tag(barrier,'P-N переход (запирающий слой)','barrier'));
  pL.add(at(mLabel('P',0.3,0.3,{fg:'#dbeafe'}),-0.24,0,0.315));nL.add(at(mLabel('N',0.3,0.3,{fg:'#422006'}),0.24,0,0.315));
  [-1,1].forEach(s=>leads.add(tag(mTube([[s*1.3,0,0],[s*2.7,0,0],[s*2.98,-0.25,0],[s*3.05,-0.7,0],[s*3.05,-2.2,0]],0.075,M.metals.tin,40,8),s<0?'Вывод АНОДА (+)':'Вывод КАТОДА (−)','leads')));
  mAnchor(g,'cathode_band',0.85,0.62,0);mAnchor(g,'barrier',0,0.36,0.2);mAnchor(g,'crystal_p',-0.26,0.33,0.2);mAnchor(g,'crystal_n',0.26,0.33,0.2);
  mAnchor(g,'leads',-3.05,-1.4,0);mAnchor(g,'t1',-3.05,-2.2,0);mAnchor(g,'t2',3.05,-2.2,0);
  g.userData.path=[V3(-3.05,-2.2,0),V3(-3.05,-0.6,0),V3(-2.7,0,0),V3(-0.9,0,0),V3(0,0,0),V3(0.9,0,0),V3(2.7,0,0),V3(3.05,-0.6,0),V3(3.05,-2.2,0)];
  g.userData.anims.push((dt,t,st)=>{
    const rev=st.bias==='rev',fwd=st.bias==='fwd';
    barrier.scale.x=approach(barrier.scale.x,rev?3.2:(fwd?0.35:1),dt,5);
    bMat.emissiveIntensity=fwd?0.9+0.5*Math.sin(t*8):(rev?0.25:0.8);
    bMat.color.setHex(rev?0xef4444:0x22d3ee);bMat.emissive.setHex(rev?0x7f1d1d:0x06b6d4);
  });
  return g;
}

/* ===================================================================== */
/* 3. LED 5 mm (red) — flat on the cathode side, long anode lead           */
/* ===================================================================== */
function createLEDModel(o){
  const M=ensureM3D(),g=mkModel('led',[0.55,0.25,1]);
  const lens=mLayer(g,'lens',true),anvil=mLayer(g,'anvil'),post=mLayer(g,'post'),chipL=mLayer(g,'chip'),leads=mLayer(g,'leads');
  const lensMat=new THREE.MeshPhysicalMaterial({color:0xff3b30,transparent:true,opacity:0.5,roughness:0.05,clearcoat:1,depthWrite:false,emissive:0xff2200,emissiveIntensity:0,side:THREE.DoubleSide});
  const prof=[[0,3.15],[0.3,3.1],[0.58,2.95],[0.78,2.68],[0.88,2.3],[0.9,1.9],[0.9,0.5],[0.0001,0.5]];
  lens.add(tag(mLathe(prof,lensMat,48),'Эпоксидная линза','lens'));
  // flange with a flat cut on the cathode (+x) side
  const sh=new THREE.Shape();const fr=1.05,fc=0.86,a0=Math.acos(fc/fr);
  sh.absarc(0,0,fr,a0,Math.PI*2-a0,false);sh.lineTo(fc,fr*Math.sin(a0));
  const fl=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:0.2,bevelEnabled:false,curveSegments:40}),lensMat);
  fl.rotation.x=-Math.PI/2;fl.position.y=0.3;lens.add(tag(fl,'Фланец со срезом — сторона КАТОДА','lens'));
  // cathode lead frame (anvil) with reflector cup
  anvil.add(tag(at(mBox(0.16,1.05,0.12,M.metals.silver),0.5,1.0,0),'Чашечка-отражатель КАТОДА (−)','anvil'));
  anvil.add(tag(at(mBox(0.55,0.16,0.12,M.metals.silver),0.3,1.55,0),'Чашечка-отражатель КАТОДА (−)','anvil'));
  const cup=mLathe([[0.07,0],[0.13,0],[0.3,0.22],[0.27,0.22],[0.1,0.04],[0.07,0.04]],M.metals.silver,32);
  cup.position.set(0.18,1.6,0);anvil.add(tag(cup,'Чашечка-отражатель КАТОДА (−)','anvil'));
  // anode post
  post.add(tag(at(mBox(0.13,1.45,0.12,M.metals.silver),-0.5,1.22,0),'Стойка АНОДА (+)','post'));
  post.add(tag(at(mBox(0.32,0.12,0.12,M.metals.silver),-0.4,1.92,0),'Стойка АНОДА (+)','post'));
  post.add(tag(mTube([[0.18,1.7,0],[0.05,2.15,0],[-0.25,2.15,0],[-0.38,1.98,0]],0.012,M.metals.gold,24,5),'Золотой проводок 25 мкм','post'));
  const chipMat=new THREE.MeshStandardMaterial({color:0x7f1d1d,emissive:0xff2a00,emissiveIntensity:0,roughness:0.3});
  chipL.add(tag(at(mBox(0.14,0.08,0.14,chipMat),0.18,1.66,0),'Кристалл AlGaInP (излучает свет)','chip'));
  // leads: long anode (-x), short cathode (+x)
  leads.add(tag(at(mBox(0.1,3.9,0.1,M.metals.tin),-0.5,-1.45,0),'Длинная ножка — АНОД (+)','leads'));
  leads.add(tag(at(mBox(0.1,3.2,0.1,M.metals.tin),0.5,-1.1,0),'Короткая ножка — КАТОД (−)','leads'));
  const light=new THREE.PointLight(0xff3a1a,0,9);light.position.set(0,2.2,0);g.add(light);
  const glow=new THREE.Mesh(new THREE.SphereGeometry(1.25,24,16),new THREE.MeshBasicMaterial({color:0xff4422,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));
  glow.position.y=2.1;g.add(glow);
  mAnchor(g,'lens',0.7,2.7,0.4);mAnchor(g,'anvil',0.4,1.55,0.08);mAnchor(g,'chip',0.18,1.7,0.07);mAnchor(g,'post',-0.5,1.5,0.07);
  mAnchor(g,'leads',0,-2.4,0);mAnchor(g,'t1',-0.5,-3.4,0);mAnchor(g,'t2',0.5,-2.7,0);
  g.userData.path=[V3(-0.5,-3.4,0),V3(-0.5,1.9,0),V3(-0.25,2.15,0),V3(0.05,2.15,0),V3(0.18,1.7,0),V3(0.4,1.55,0),V3(0.5,1.0,0),V3(0.5,-2.7,0)];
  g.userData.anims.push((dt,t,st)=>{
    const b=st.burnt?0:Math.max(0,Math.min(1,st.brightness||0));
    chipMat.emissiveIntensity=approach(chipMat.emissiveIntensity,b*3,dt,10);
    lensMat.emissiveIntensity=approach(lensMat.emissiveIntensity,b*0.9,dt,10);
    light.intensity=approach(light.intensity,b*2.2,dt,10);
    glow.material.opacity=approach(glow.material.opacity,b*0.28,dt,10);
    chipMat.color.setHex(st.burnt?0x111111:0x7f1d1d);
  });
  return g;
}

/* ===================================================================== */
/* 4. ELECTROLYTIC CAPACITOR 1000 µF                                       */
/* ===================================================================== */
function createCapacitorModel(o){
  const M=ensureM3D(),g=mkModel('capacitor',[0.5,0.45,1]);
  const sleeve=mLayer(g,'sleeve',true),can=mLayer(g,'can',true),roll=mLayer(g,'roll'),leads=mLayer(g,'leads');
  const sleeveTex=canvasTex(512,256,(x,W,H)=>{
    x.fillStyle='#1e3a8a';x.fillRect(0,0,W,H);
    x.fillStyle='#cbd5e1';x.fillRect(W*0.72,0,W*0.16,H);
    x.fillStyle='#1e3a8a';x.font='bold 40px Arial';x.textAlign='center';
    for(let y=30;y<H;y+=52)x.fillText('−',W*0.8,y+12);
    x.fillStyle='#e2e8f0';x.font='bold 30px Arial';x.save();x.translate(W*0.3,H/2);x.rotate(-Math.PI/2);
    x.fillText('1000µF 25V',0,0);x.restore();x.save();x.translate(W*0.45,H/2);x.rotate(-Math.PI/2);x.font='22px Arial';x.fillText('105°C',0,0);x.restore();
  });
  const sl=mCyl(0.98,0.98,3.1,new THREE.MeshStandardMaterial({map:sleeveTex,roughness:0.35}),48,true);sl.position.y=0.05;
  sleeve.add(tag(sl,'ПВХ-оболочка с полосой «−»','can'));
  sleeve.add(tag(at(mTor(0.92,0.07,M.plastics.blueTerminal,8,48),0,1.6,0,Math.PI/2),'ПВХ-оболочка','can'));
  const canMesh=mLathe([[0,-1.5],[0.9,-1.5],[0.95,-1.4],[0.95,1.35],[0.9,1.5],[0,1.5]],M.metals.aluminium,48);
  can.add(tag(canMesh,'Алюминиевый стакан','can'));
  [0,Math.PI/2].forEach(r=>can.add(tag(at(mBox(1.5,0.03,0.07,M.metals.darkIron),0,1.515,0,0,r,0),'Предохранительный клапан (насечка-крест)','can')));
  can.add(tag(at(mCyl(0.9,0.9,0.18,M.plastics.rubber,40),0,-1.55,0),'Резиновая пробка','can'));
  // wound foil roll (cut open so the layers are visible)
  for(let i=0;i<8;i++){
    const r=0.2+i*0.085;
    roll.add(tag(mCyl(r,r,2.6,i%2?M.plastics.paper:M.metals.aluminium,40,true,0.35,Math.PI*2-0.7),i%2?'Бумага с электролитом':'Алюминиевая фольга (оксид Al₂O₃)','roll'));
  }
  roll.add(tag(at(mBox(0.08,2.9,0.03,M.metals.aluminium),-0.42,-0.15,0.0),'Отвод «+» фольги анода','roll'));
  roll.add(tag(at(mBox(0.08,2.9,0.03,M.metals.aluminium),0.42,-0.15,0.0),'Отвод «−» фольги катода','roll'));
  leads.add(tag(at(mBox(0.09,2.6,0.09,M.metals.tin),-0.42,-2.95,0),'Длинный вывод «+»','leads'));
  leads.add(tag(at(mBox(0.09,2.0,0.09,M.metals.tin),0.42,-2.65,0),'Короткий вывод «−»','leads'));
  const field=new THREE.Mesh(new THREE.CylinderGeometry(0.88,0.88,2.5,40,1,true),new THREE.MeshBasicMaterial({color:0x22d3ee,transparent:true,opacity:0,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending}));
  g.add(field);
  mAnchor(g,'can',0.3,1.55,0.3);mAnchor(g,'leads',0,-2.6,0.1);mAnchor(g,'roll',0,0.2,0.9,null,[1,0.4,0.2]);mAnchor(g,'sleeve',0.9,0.3,0.5);
  mAnchor(g,'t1',-0.42,-4.25,0);mAnchor(g,'t2',0.42,-3.65,0);
  g.userData.path=[V3(-0.42,-4.25,0),V3(-0.42,1.1,0),V3(0.42,1.1,0),V3(0.42,-3.65,0)];
  g.userData.anims.push((dt,t,st)=>{field.material.opacity=approach(field.material.opacity,(st.charge||0)*0.22*(0.8+0.2*Math.sin(t*5)),dt,6);});
  return g;
}

/* ===================================================================== */
/* 5. TOROIDAL INDUCTOR                                                    */
/* ===================================================================== */
function createInductorModel(o){
  const M=ensureM3D(),g=mkModel('inductor',[0.3,0.35,1]);
  const core=mLayer(g,'core'),wire=mLayer(g,'wire');
  core.add(tag(mTor(1.5,0.5,M.plastics.ferriteCore,24,72),'Ферритовый тороидальный сердечник','core'));
  const R=1.5,a=0.6,N=26,pts=[];
  for(let i=0;i<=N*20;i++){
    const t=i/(N*20),ph=Math.PI*0.62+t*Math.PI*1.76*1.0,th=t*N*Math.PI*2;
    pts.push(V3((R+a*Math.cos(th))*Math.cos(ph),(R+a*Math.cos(th))*Math.sin(ph),a*Math.sin(th)));
  }
  wire.add(tag(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),N*40,0.065,6,false),M.metals.enamel),'Медная обмотка в эмали','wire'));
  const s=pts[0],e=pts[pts.length-1];
  wire.add(tag(mTube([s,V3(s.x-0.1,s.y+0.3,0),V3(-0.7,-2.4,0),V3(-0.7,-3.2,0)],0.06,M.metals.tin,30,6),'Вывод обмотки','wire'));
  wire.add(tag(mTube([e,V3(e.x+0.1,e.y+0.3,0),V3(0.7,-2.4,0),V3(0.7,-3.2,0)],0.06,M.metals.tin,30,6),'Вывод обмотки','wire'));
  const field=new THREE.Mesh(new THREE.TorusGeometry(1.5,0.3,12,60),new THREE.MeshBasicMaterial({color:0x22d3ee,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));
  g.add(field);
  mAnchor(g,'wire',0,2.15,0.3);mAnchor(g,'core',1.5,0,0.5);mAnchor(g,'t1',-0.7,-3.2,0);mAnchor(g,'t2',0.7,-3.2,0);
  g.userData.path=[V3(-0.7,-3.2,0),V3(-0.7,-2.4,0)].concat(pts.filter((p,i)=>i%14===0)).concat([V3(0.7,-2.4,0),V3(0.7,-3.2,0)]);
  g.userData.anims.push((dt,t,st)=>{field.material.opacity=approach(field.material.opacity,st.current?0.18+0.08*Math.sin(t*6):0,dt,6);});
  g.position.y=0.4;
  return g;
}

/* ===================================================================== */
/* 6. LEAD-ACID BATTERY 12 V                                               */
/* ===================================================================== */
function createBatteryModel(o){
  const M=ensureM3D(),g=mkModel('battery',[0.5,0.55,1]);
  const casing=mLayer(g,'casing',true),terms=mLayer(g,'terminals'),plates=mLayer(g,'plates');
  casing.add(tag(at(mRBox(5.2,3.2,2.6,0.18,M.plastics.darkCase),0,0,0),'Корпус из полипропилена','casing'));
  casing.add(tag(at(mRBox(5.3,0.35,2.7,0.1,M.plastics.slateBase),0,1.75,0),'Крышка с пробками','casing'));
  for(let i=0;i<6;i++)casing.add(tag(at(mCyl(0.16,0.16,0.12,M.plastics.carbonBlack,16),-2.05+i*0.82,1.97,0.55),'Вентиляционная пробка','casing'));
  casing.add(at(mLabel('12V  7Ah\nСВИНЦОВО-КИСЛОТНЫЙ',3.4,1.0,{bg:'#0f172a',fg:'#e2e8f0',pw:512}),0,0.1,1.31));
  // terminals
  [[-1.75,'−',M.plastics.carbonBlack,'Клемма «−» (свинец)'],[1.75,'+',M.plastics.redTerminal,'Клемма «+» (свинец)']].forEach(([x,s,cm,nm])=>{
    terms.add(tag(at(mCyl(0.3,0.36,0.42,M.metals.lead,24),x,2.12,0),nm,'terminals'));
    terms.add(tag(at(mCyl(0.42,0.42,0.1,cm,24),x,1.96,0),nm,'terminals'));
    terms.add(at(mLabel(s,0.5,0.5,{fg:s==='+'?'#ef4444':'#e2e8f0'}),x,1.93,0.7,-Math.PI/2));
  });
  // 6 cells: walls, positive (PbO2) & negative (Pb) plates, separators, electrolyte, straps
  const cellW=0.82;
  for(let c=0;c<6;c++){
    const cx=-2.05+c*cellW;
    if(c>0)plates.add(tag(at(mBox(0.05,2.6,2.3,M.plastics.greyPlastic),cx-cellW/2,-0.05,0),'Перегородка между банками','plates'));
    for(let k=0;k<5;k++){
      const z=-0.85+k*0.42,pos=k%2===0;
      plates.add(tag(at(mBox(0.62,2.1,0.07,pos?new THREE.MeshStandardMaterial({color:0x5a3a22,roughness:0.9}):M.metals.lead),cx,-0.25,z),pos?'Пластина PbO₂ (+)':'Губчатый свинец Pb (−)','plates'));
      if(k<4)plates.add(tag(at(mBox(0.64,2.0,0.03,M.plastics.paper),cx,-0.3,z+0.21),'Сепаратор','plates'));
    }
    plates.add(tag(at(mBox(0.5,0.14,1.9,M.metals.lead),cx,0.95,0),'Свинцовый мостик банки','plates'));
  }
  const el=at(mBox(4.9,2.3,2.3,new THREE.MeshPhysicalMaterial({color:0x60a5fa,transparent:true,opacity:0.18,roughness:0.1,depthWrite:false})),0,-0.2,0);
  plates.add(tag(el,'Электролит H₂SO₄ (1,28 г/см³)','plates'));
  terms.add(tag(at(mBox(0.14,0.9,0.14,M.metals.lead),-1.75,1.45,0),'Борн «−»','terminals'));
  terms.add(tag(at(mBox(0.14,0.9,0.14,M.metals.lead),1.75,1.45,0),'Борн «+»','terminals'));
  mAnchor(g,'terminals',1.75,2.33,0);mAnchor(g,'plates',0.4,-0.2,1.0);mAnchor(g,'casing',-1.5,0.9,1.32);
  mAnchor(g,'t1',-1.75,2.33,0);mAnchor(g,'t2',1.75,2.33,0);
  const path=[V3(-1.75,2.33,0),V3(-1.75,1.0,0)];
  for(let c=0;c<6;c++){const cx=-2.05+c*cellW;path.push(V3(cx,0.95,0),V3(cx,-0.3,0),V3(cx,0.95,0));}
  path.push(V3(1.75,1.0,0),V3(1.75,2.33,0));
  g.userData.path=path;
  return g;
}

/* ===================================================================== */
/* 7. INCANDESCENT LAMP A60 / E27                                          */
/* ===================================================================== */
function createLampModel(o){
  const M=ensureM3D(),g=mkModel('lamp',[0.4,0.3,1]);
  const bulb=mLayer(g,'bulb',true),fil=mLayer(g,'filament'),base=mLayer(g,'base');
  const glassMat=new THREE.MeshPhysicalMaterial({color:0xf8fbff,transparent:true,opacity:0.16,roughness:0.03,clearcoat:1,depthWrite:false,side:THREE.DoubleSide,emissive:0xffcc66,emissiveIntensity:0});
  bulb.add(tag(mLathe([[0.46,0],[0.5,0.3],[0.66,0.8],[1.15,1.55],[1.48,2.25],[1.58,2.9],[1.48,3.5],[1.12,4.0],[0.6,4.32],[0.0001,4.42]],glassMat,64),'Стеклянная колба (аргон + азот)','bulb'));
  bulb.add(tag(mLathe([[0.32,0.05],[0.3,0.4],[0.16,1.1],[0.1,1.45],[0.0001,1.5]],glassMat,32),'Стеклянная ножка','bulb'));
  // E27 thread
  const th=[];for(let i=0;i<=60;i++){const y=-1.55+i*(1.5/60);th.push([0.52+0.055*Math.sin(y/0.36*Math.PI*2),y]);}
  th.unshift([0.44,-1.6]);th.push([0.47,0.0]);
  base.add(tag(mLathe(th,M.metals.nickel,48),'Резьбовой цоколь E27 (контакт «нуля»)','base'));
  base.add(tag(mLathe([[0.44,-1.62],[0.4,-1.78],[0.3,-1.86],[0.0001,-1.86]],M.plastics.carbonBlack,40),'Изолятор из чёрного стекла','base'));
  base.add(tag(at(mCyl(0.17,0.2,0.12,M.metals.lead,24),0,-1.92,0),'Центральный контакт (фаза)','base'));
  // lead-in wires, supports and coiled tungsten filament
  fil.add(tag(mTube([[0,-1.9,0],[0.05,-0.6,0],[0.1,0.8,0.02],[0.5,2.3,0],[0.62,2.45,0]],0.025,M.metals.copper,40,6),'Электрод (ввод)','filament'));
  fil.add(tag(mTube([[0.48,-0.4,0],[0.2,0.2,0],[-0.1,0.8,-0.02],[-0.5,2.3,0],[-0.62,2.45,0]],0.025,M.metals.copper,40,6),'Электрод (ввод)','filament'));
  fil.add(tag(mTube([[0,1.45,0],[0,2.1,0],[0,2.38,0.03]],0.015,M.metals.steel,10,5),'Молибденовый держатель','filament'));
  const filMat=new THREE.MeshStandardMaterial({color:0x6b7280,metalness:0.9,roughness:0.3,emissive:0xffd27a,emissiveIntensity:0});
  const coil=new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helixPts(0.06,1.24,22,360,'x').map(p=>p.add(V3(0,2.45+0.08*Math.cos(p.x*2.5),0)))),420,0.02,5,false),filMat);
  fil.add(tag(coil,'Вольфрамовая спираль (≈2700 °C)','filament'));
  const light=new THREE.PointLight(0xffc46b,0,16);light.position.set(0,2.5,0);g.add(light);
  const halo=mSph(1.2,new THREE.MeshBasicMaterial({color:0xffcf7a,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));halo.position.y=2.5;g.add(halo);
  mAnchor(g,'filament',0,2.5,0.05);mAnchor(g,'base',0.56,-0.8,0.1);mAnchor(g,'bulb',1.2,3.1,0.6);
  mAnchor(g,'t1',0,-1.98,0);mAnchor(g,'t2',0.56,-1.0,0);
  g.userData.path=[V3(0,-1.98,0),V3(0.05,-0.6,0),V3(0.1,0.8,0),V3(0.5,2.3,0),V3(0.62,2.45,0)]
    .concat(helixPts(0.06,1.24,6,40,'x').reverse().map(p=>p.add(V3(0,2.45,0))))
    .concat([V3(-0.62,2.45,0),V3(-0.5,2.3,0),V3(-0.1,0.8,0),V3(0.2,0.2,0),V3(0.48,-0.4,0),V3(0.56,-1.0,0)]);
  g.userData.anims.push((dt,t,st)=>{
    const b=st.burnt?0:Math.max(0,Math.min(1,st.brightness!==undefined?st.brightness:(st.lit?1:0)));
    filMat.emissiveIntensity=approach(filMat.emissiveIntensity,b*2.4,dt,6);
    glassMat.emissiveIntensity=approach(glassMat.emissiveIntensity,b*0.35,dt,6);
    light.intensity=approach(light.intensity,b*2.2,dt,6);
    halo.material.opacity=approach(halo.material.opacity,b*0.22,dt,6);
    coil.visible=!st.burnt;
  });
  return g;
}

/* ===================================================================== */
/* 8. GLASS CARTRIDGE FUSE 5×20 in a holder                                */
/* ===================================================================== */
function createFuseModel(o){
  const M=ensureM3D(),g=mkModel('fuse',[0.3,0.5,1]);
  const glass=mLayer(g,'glass',true),wireL=mLayer(g,'wire'),caps=mLayer(g,'caps');
  caps.add(tag(at(mRBox(6.4,0.4,1.8,0.12,M.plastics.bakelite),0,-0.2,0),'Основание держателя','caps'));
  [-1,1].forEach(s=>{
    // spring clip
    [-0.42,0.42].forEach(z=>caps.add(tag(at(mBox(0.5,1.2,0.06,M.metals.brass),s*1.95,0.55,z,s*0,0,0),'Пружинный зажим','caps')));
    caps.add(tag(at(mBox(0.5,0.08,0.9,M.metals.brass),s*1.95,0.02,0),'Пружинный зажим','caps'));
    caps.add(tag(at(mScrew(0.22,M.metals.steel,'cross'),s*2.85,0.1,0),'Винт клеммы','caps'));
    caps.add(tag(at(mBox(0.7,0.06,0.6,M.metals.brass),s*2.7,0.02,0),'Клеммная пластина','caps'));
    caps.add(tag(at(mCyl(0.5,0.5,0.72,M.metals.nickel,36),s*1.95,0.9,0,0,0,Math.PI/2),'Никелированный колпачок','caps'));
    caps.add(tag(at(mCyl(0.51,0.51,0.08,M.metals.nickel,36),s*1.62,0.9,0,0,0,Math.PI/2),'Никелированный колпачок','caps'));
  });
  glass.add(tag(at(mCyl(0.46,0.46,3.2,M.glass.clear,40),0,0.9,0,0,0,Math.PI/2),'Стеклянная трубка','glass'));
  const soot=at(mCyl(0.44,0.44,1.6,new THREE.MeshStandardMaterial({color:0x3f3f46,transparent:true,opacity:0.55,depthWrite:false,side:THREE.DoubleSide}),40,true),0,0.9,0,0,0,Math.PI/2);
  soot.visible=false;glass.add(soot);
  const wMat=new THREE.MeshStandardMaterial({color:0xdfe4ea,metalness:1,roughness:0.2,emissive:0xff6a00,emissiveIntensity:0});
  const wire=mTube([[-1.6,0.9,-0.12],[-0.8,0.86,-0.05],[0,0.85,0],[0.8,0.86,0.05],[1.6,0.9,0.12]],0.035,wMat,40,6);
  wireL.add(tag(wire,'Калиброванная плавкая нить','wire'));
  const stubs=new THREE.Group();stubs.visible=false;wireL.add(stubs);
  [-1,1].forEach(s=>{
    stubs.add(tag(mTube([[s*1.6,0.9,s*0.12],[s*1.1,0.88,s*0.08],[s*0.65,0.87,s*0.04]],0.035,wMat,16,6),'Оплавленный остаток нити','wire'));
    stubs.add(tag(at(mSph(0.08,M.metals.tin,12,8),s*0.62,0.87,s*0.04),'Капля расплава','wire'));
  });
  [-1,1].forEach(s=>wireL.add(tag(at(mSph(0.12,M.metals.tin,12,8),s*1.6,0.9,s*0.12),'Пайка нити','wire')));
  mAnchor(g,'wire',0,0.9,0.1);mAnchor(g,'caps',-1.95,1.42,0);mAnchor(g,'glass',0.6,1.37,0);
  mAnchor(g,'t1',-2.85,0.25,0);mAnchor(g,'t2',2.85,0.25,0);
  g.userData.path=[V3(-2.85,0.25,0),V3(-1.95,0.1,0),V3(-1.95,0.9,0),V3(-0.8,0.86,0),V3(0,0.85,0),V3(0.8,0.86,0),V3(1.95,0.9,0),V3(1.95,0.1,0),V3(2.85,0.25,0)];
  g.userData.anims.push((dt,t,st)=>{
    wire.visible=!st.blown;stubs.visible=!!st.blown;soot.visible=!!st.blown;
    wMat.emissiveIntensity=approach(wMat.emissiveIntensity,st.blown?0:Math.min(2.5,(st.heat||0)*2.5),dt,8);
  });
  g.position.y=-0.3;
  return g;
}

/* ===================================================================== */
/* 9. KNIFE SWITCH (рубильник)                                             */
/* ===================================================================== */
function createSwitchModel(o){
  const M=ensureM3D(),g=mkModel('switch',[0.35,0.55,1]);
  const base=mLayer(g,'base'),jaws=mLayer(g,'jaws'),bladeL=mLayer(g,'blade');
  base.add(tag(at(mRBox(7.4,0.4,2.4,0.15,M.plastics.ceramicBeige),0.5,-0.2,0),'Изоляционное основание (керамика)','base'));
  [-1,1].forEach(s=>{
    const x=s<0?-2.9:3.0;
    base.add(tag(at(mBox(0.9,0.08,0.8,M.metals.copper),x,0.04,0),'Контактная площадка','base'));
    base.add(tag(at(mScrew(0.26,M.metals.brass,'cross'),x,0.16,0),'Винт присоединения провода','base'));
  });
  // hinge (left) and spring jaws (right)
  [-0.17,0.17].forEach(z=>{
    jaws.add(tag(at(mBox(0.5,1.3,0.12,M.metals.copper),-2.2,0.65,z),'Шарнирная стойка','jaws'));
    jaws.add(tag(at(mBox(0.5,1.25,0.1,M.metals.copper),2.4,0.62,z*1.05),'Пружинящие губки','jaws'));
  });
  jaws.add(tag(at(mCyl(0.11,0.11,0.6,M.metals.steel,16),-2.2,1.05,0,Math.PI/2),'Ось шарнира','jaws'));
  jaws.add(tag(at(mBox(0.5,0.1,0.5,M.metals.copper),-2.2,0.04,0),'Шарнирная стойка','jaws'));
  jaws.add(tag(at(mBox(0.5,0.1,0.5,M.metals.copper),2.4,0.04,0),'Пружинящие губки','jaws'));
  jaws.add(tag(mTube([[2.4,1.0,-0.3],[2.4,1.15,0],[2.4,1.0,0.3]],0.035,M.metals.steel,12,6),'Стальная прижимная скоба','jaws'));
  [-2.55,2.75].forEach(x=>jaws.add(tag(at(mBox(0.35,0.08,0.5,M.metals.copper),x,0.04,0),'Шина','jaws')));
  // moving blade
  const pivot=new THREE.Group();pivot.position.set(-2.2,1.05,0);bladeL.add(pivot);
  pivot.add(tag(at(mBox(4.75,0.36,0.22,M.metals.copper),2.38,0,0),'Медный нож','blade','toggle'));
  pivot.add(tag(at(mBox(0.25,0.8,0.25,M.plastics.carbonBlack),4.55,0.5,0),'Изолирующая траверса','blade','toggle'));
  pivot.add(tag(at(mCyl(0.24,0.28,1.4,M.plastics.redTerminal,24),4.55,1.55,0),'Изолированная рукоятка','blade','toggle'));
  pivot.add(tag(at(mSph(0.3,M.plastics.redTerminal,20,14),4.55,2.28,0),'Изолированная рукоятка','blade','toggle'));
  const arcGlow=mSph(0.28,new THREE.MeshBasicMaterial({color:0x93c5fd,transparent:true,opacity:0,depthWrite:false,blending:THREE.AdditiveBlending}));
  arcGlow.position.set(2.4,1.15,0);g.add(arcGlow);
  mAnchor(g,'blade',1.6,0.25,0.15,pivot);mAnchor(g,'jaws',2.4,1.2,0.22);mAnchor(g,'base',-0.8,0.02,1.15);
  mAnchor(g,'t1',-2.9,0.3,0);mAnchor(g,'t2',3.0,0.3,0);
  g.userData.path=[V3(-2.9,0.3,0),V3(-2.2,0.1,0),V3(-2.2,1.05,0),V3(0,1.05,0),V3(2.4,1.05,0),V3(2.4,0.1,0),V3(3.0,0.3,0)];
  g.userData.state.on=true;
  g.userData.anims.push((dt,t,st)=>{
    pivot.rotation.z=approach(pivot.rotation.z,st.on?0:1.05,dt,7);
    arcGlow.material.opacity=Math.max(0,arcGlow.material.opacity-dt*2.5);
    if(st.arc){arcGlow.material.opacity=0.9;st.arc=false;}
    arcGlow.scale.setScalar(1+Math.random()*0.5);
  });
  return g;
}

/* ===================================================================== */
/* 10. PUSH BUTTON 22 mm «ПУСК» with NO contact block                      */
/* ===================================================================== */
function createButtonModel(o){
  const M=ensureM3D(),g=mkModel('button',[0.6,0.35,1]);
  const opts=o||{};const red=opts.color==='red',nc=!!opts.nc;
  const housing=mLayer(g,'housing',true),act=mLayer(g,'actuator'),spring=mLayer(g,'spring'),contacts=mLayer(g,'contacts');
  // panel + bezel + nut (always visible)
  g.add(tag(at(mBox(3.4,0.12,3.4,M.metals.zinc),0,0,0),'Панель щита','housing'));
  g.add(tag(at(mLathe([[0.8,0.06],[1.05,0.06],[1.08,0.2],[0.95,0.36],[0.82,0.36]],M.metals.nickel,48),0,0,0),'Хромированное кольцо','actuator'));
  g.add(tag(at(mCyl(1.0,1.0,0.24,M.metals.nickel,6),0,-0.2,0),'Гайка крепления','housing'));
  housing.add(tag(at(mCyl(0.85,0.85,0.7,M.plastics.carbonBlack,40),0,-0.68,0),'Переходник','housing'));
  housing.add(tag(at(mRBox(1.9,1.55,1.5,0.12,M.plastics.greyDIN),0,-1.85,0),'Корпус контактного блока','housing'));
  housing.add(at(mLabel(nc?'NC\n1     2':'NO\n3     4',1.2,0.7,{fg:nc?'#b91c1c':'#1f2937'}),0,-1.85,0.76));
  // moving parts
  const mover=new THREE.Group();act.add(mover);
  const capMat=red?M.plastics.redBtn:M.plastics.greenBtn;
  mover.add(tag(at(mCyl(0.76,0.78,0.55,capMat,40),0,0.55,0),red?'Толкатель «СТОП»':'Толкатель «ПУСК»','actuator','press'));
  mover.add(tag(at(mCyl(0.62,0.76,0.08,capMat,40),0,0.86,0),red?'Толкатель «СТОП»':'Толкатель «ПУСК»','actuator','press'));
  mover.add(at(mLabel(red?'СТОП':'ПУСК',1.0,0.4,{fg:'#ffffff'}),0,0.905,0,-Math.PI/2));
  mover.add(tag(at(mCyl(0.17,0.17,2.3,M.plastics.pureWhite,16),0,-1.0,0),'Шток толкателя','actuator'));
  const bridge=new THREE.Group();mover.add(bridge);
  bridge.add(tag(at(mBox(1.35,0.1,0.28,M.metals.copper),0,-2.1,0),'Подвижный мостик','contacts'));
  [-0.55,0.55].forEach(x=>bridge.add(tag(at(mCyl(0.1,0.1,0.06,M.metals.silver,16),x,nc?-2.03:-2.17,0),'Серебряная напайка','contacts')));
  // fixed contacts + terminal screws (NO: below the bridge, closes on press; NC: above it, opens on press)
  [-1,1].forEach(s=>{
    const fy=nc?-1.97:-2.43;
    const pts=nc?[[s*0.55,fy+0.04,0],[s*0.55,fy+0.14,0],[s*0.82,fy+0.14,0],[s*0.82,-1.55,0.5],[s*0.6,-1.5,0.75]]
                :[[s*0.55,-2.47,0],[s*0.55,-2.56,0],[s*0.82,-2.56,0],[s*0.82,-1.55,0.5],[s*0.6,-1.5,0.75]];
    contacts.add(tag(mTube(pts,0.06,M.metals.copper,30,6),nc?'Неподвижный контакт NC':'Неподвижный контакт NO','contacts'));
    contacts.add(tag(at(mCyl(0.1,0.1,0.06,M.metals.silver,16),s*0.55,fy,0),'Серебряная напайка','contacts'));
    contacts.add(tag(at(mScrew(0.2,M.metals.nickel,'cross'),s*0.6,-1.5,0.78,Math.PI/2),'Винт клеммы '+(nc?(s<0?'1':'2'):(s<0?'3':'4')),'contacts'));
  });
  const spr=mHelix(0.3,1.0,7,0.035,M.metals.steel,'y');spr.position.y=-1.55;spring.add(tag(spr,'Возвратная пружина','spring'));
  mAnchor(g,'actuator',0,0.92,0.4,mover);mAnchor(g,'spring',0.32,-1.5,0.15);mAnchor(g,'contacts',0.55,-2.2,0.2);mAnchor(g,'housing',0.9,-1.9,0.6);
  mAnchor(g,'t1',-0.6,-1.5,0.85);mAnchor(g,'t2',0.6,-1.5,0.85);
  g.userData.path=[V3(-0.6,-1.5,0.85),V3(-0.82,-1.55,0.5),V3(-0.82,-2.45,0),V3(-0.55,-2.25,0),V3(0,-2.15,0),V3(0.55,-2.25,0),V3(0.82,-2.45,0),V3(0.82,-1.55,0.5),V3(0.6,-1.5,0.85)];
  g.userData.anims.push((dt,t,st)=>{
    const y=approach(mover.position.y,st.pressed?-0.2:0,dt,16);mover.position.y=y;
    spr.scale.y=(1.0+y*1.6);spr.position.y=-1.55+y*0.5;
  });
  g.position.y=0.7;
  return g;
}
"""
