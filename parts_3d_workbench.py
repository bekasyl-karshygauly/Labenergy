# -*- coding: utf-8 -*-
"""
3D Interactive Workbench for EnergoLab constructor.
Renders the complete circuit in 3D with insulated cables, animated charge particles,
deflecting meter needles, rotating motors, and glowing lamps.
"""

WORKBENCH_JS = r"""
/* ================= 3D WORKBENCH (CONSTRUCTOR) ================= */
let scene3D, camera3D, renderer3D, controls3D, workbenchReady=false;
let wbCompsGroup, wbWiresGroup, wbParticlesGroup, wbBadgesGroup;
let flowMode3D='both', showBadges3D=true;
let currentViewMode='2d';

function switchView(mode){
  currentViewMode=mode;
  $('btn-view-2d').classList.toggle('active',mode==='2d');
  $('btn-view-3d').classList.toggle('active',mode==='3d');
  
  if(mode==='3d'){
    $('canvas').style.display='none';
    $('container3D').style.display='block';
    if(!workbenchReady)init3DWorkbench();
    else{
      onResize3D();
      update3DWorkbench();
    }
    toast('🧊 Режим 3D лабораторного стенда');
  }else{
    $('canvas').style.display='block';
    $('container3D').style.display='none';
    render();
    toast('📐 Режим 2D принципиальной схемы');
  }
}

function init3DWorkbench(){
  const container=$('container3D');
  if(!container||!window.THREE)return;
  
  const w=container.clientWidth||900, h=container.clientHeight||680;
  scene3D=new THREE.Scene();
  scene3D.background=new THREE.Color(0x070c17);
  scene3D.fog=new THREE.Fog(0x070c17,45,160);

  camera3D=new THREE.PerspectiveCamera(45,w/h,0.2,1000);
  camera3D.position.set(0,34,44);

  const canvas=$('canvas3d');
  renderer3D=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});
  renderer3D.setSize(w,h);
  renderer3D.setPixelRatio(Math.min(window.devicePixelRatio,2));
  renderer3D.shadowMap.enabled=true;

  if(THREE.OrbitControls){
    controls3D=new THREE.OrbitControls(camera3D,renderer3D.domElement);
    controls3D.enableDamping=true;
    controls3D.dampingFactor=0.08;
    controls3D.maxPolarAngle=Math.PI/2 - 0.05;
    controls3D.minDistance=12;
    controls3D.maxDistance=120;
    controls3D.target.set(0,0,0);
  }

  // Workbench Table
  const tableGroup=new THREE.Group();
  const topGeo=new THREE.BoxGeometry(82,2.2,46);
  const topMat=new THREE.MeshStandardMaterial({color:0x1e293b,roughness:0.7,metalness:0.1});
  const topMesh=new THREE.Mesh(topGeo,topMat);
  topMesh.position.y=-1.1;tableGroup.add(topMesh);

  // Table frame & legs
  const legMat=new THREE.MeshStandardMaterial({color:0x0f172a,metalness:0.8,roughness:0.3});
  [[-38,-20],[38,-20],[-38,20],[38,20]].forEach(([lx,lz])=>{
    const leg=new THREE.Mesh(new THREE.CylinderGeometry(0.9,0.9,24,16),legMat);
    leg.position.set(lx,-13,lz);tableGroup.add(leg);
  });
  // Grid lines on table
  const gridHelper=new THREE.GridHelper(80,32,0x22d3ee,0x1e293b);
  gridHelper.position.y=0.02;tableGroup.add(gridHelper);
  scene3D.add(tableGroup);

  // Lighting
  const ambLight=new THREE.AmbientLight(0xcfd8dc,0.7);
  scene3D.add(ambLight);

  const sunLight=new THREE.DirectionalLight(0xfffbeb,0.95);
  sunLight.position.set(24,42,20);
  sunLight.castShadow=true;
  scene3D.add(sunLight);

  const fillLight=new THREE.DirectionalLight(0x38bdf8,0.4);
  fillLight.position.set(-24,30,-20);
  scene3D.add(fillLight);

  wbCompsGroup=new THREE.Group();scene3D.add(wbCompsGroup);
  wbWiresGroup=new THREE.Group();scene3D.add(wbWiresGroup);
  wbParticlesGroup=new THREE.Group();scene3D.add(wbParticlesGroup);
  wbBadgesGroup=new THREE.Group();scene3D.add(wbBadgesGroup);

  // Raycasting for clicking 3D elements
  const raycaster=new THREE.Raycaster();
  const mouse=new THREE.Vector2();
  canvas.addEventListener('pointerdown',e=>{
    const rect=canvas.getBoundingClientRect();
    mouse.x=((e.clientX-rect.left)/canvas.clientWidth)*2-1;
    mouse.y=-((e.clientY-rect.top)/canvas.clientHeight)*2+1;
    raycaster.setFromCamera(mouse,camera3D);
    const hits=raycaster.intersectObjects(wbCompsGroup.children,true);
    if(hits.length>0){
      let obj=hits[0].object;
      while(obj&&!obj.userData.compId&&obj.parent)obj=obj.parent;
      if(obj&&obj.userData.compId){
        state.selected=obj.userData.compId;
        renderInspector();
        highlight3DSelection();
      }
    }
  });

  window.addEventListener('resize',onResize3D);
  workbenchReady=true;
  update3DWorkbench();
  animate3DWorkbench();
}

function onResize3D(){
  const container=$('container3D');
  if(!container||!renderer3D||!camera3D)return;
  const w=container.clientWidth||900, h=container.clientHeight||680;
  camera3D.aspect=w/h;
  camera3D.updateProjectionMatrix();
  renderer3D.setSize(w,h);
}

function highlight3DSelection(){
  // swap to a per-material highlight clone instead of mutating shared materials
  wbCompsGroup.children.forEach(g=>{
    const isSel=g.userData.compId===state.selected;
    g.traverse(child=>{
      if(!child.isMesh||!child.material)return;
      if(isSel){
        if(child.userData.wbBase)return;
        child.userData.wbBase=child.material;
        const k='wbsel'+child.material.uuid;
        if(!M3D_CACHE[k]){const m=child.material.clone();if(m.emissive){m.emissive=new THREE.Color(0x0ea5e9);m.emissiveIntensity=0.45;}M3D_CACHE[k]=m;}
        child.material=M3D_CACHE[k];
      }else if(child.userData.wbBase){
        child.material=child.userData.wbBase;delete child.userData.wbBase;
      }
    });
  });
}

function update3DWorkbench(){
  if(!workbenchReady||!scene3D)return;
  ensureM3D();

  // Clear previous meshes
  while(wbCompsGroup.children.length)wbCompsGroup.remove(wbCompsGroup.children[0]);
  while(wbWiresGroup.children.length)wbWiresGroup.remove(wbWiresGroup.children[0]);
  while(wbParticlesGroup.children.length)wbParticlesGroup.remove(wbParticlesGroup.children[0]);
  while(wbBadgesGroup.children.length)wbBadgesGroup.remove(wbBadgesGroup.children[0]);

  const compMeshMap={};

  // 1. Build and position 3D apparatuses
  state.comps.forEach(c=>{
    const d=DEFS[c.type];if(!d)return;
    const model=buildProcedural3DModel(c.type,{
      state:{
        lit:simOut&&simOut.lit&&simOut.lit.has(c.id),
        motors:simOut&&simOut.motors&&simOut.motors.has(c.id),
        readA:simOut&&simOut.readA&&simOut.readA[c.id],
        readV:simOut&&simOut.readV&&simOut.readV[c.id],
        tripped:c.tripped,on:c.on,blown:c.blown,fault:!!(c.props&&c.props.fault),plug:c.type==='socket',
        power:simOut&&simOut.readP&&simOut.readP[c.id],energized:simOut&&simOut.relays&&simOut.relays[c.id],dir:simOut&&simOut.motorDir&&simOut.motorDir[c.id]
      }
    });
    // Coordinate mapping: 2D Canvas (1400x760) -> 3D Table
    const x3d=(c.x+d.w/2 - 700)*0.052;
    const z3d=(c.y+d.h/2 - 380)*0.052;
    model.rotation.y= - (c.rot||0)*Math.PI/180;
    model.position.set(0,0,0);model.updateMatrixWorld(true);
    const bb=new THREE.Box3().setFromObject(model),bc=bb.getCenter(new THREE.Vector3());
    model.position.set(x3d-bc.x,0.02-bb.min.y,z3d-bc.z); // stand on the table, centred on its 2D spot
    model.userData.compId=c.id;
    wbCompsGroup.add(model);
    compMeshMap[c.id]={model,comp:c,x3d,z3d};
  });

  // re-frame when a whole new circuit appears (example loaded / first open), not on every small edit
  const ids=state.comps.map(c=>c.id).sort();
  const old=wbFitIds?wbFitIds.split(','):[];
  if(ids.length&&!ids.some(id=>old.indexOf(id)>=0))setTimeout(()=>fit3DCamera('reset'),0);
  wbFitIds=ids.join(',');

  // 2. Build 3D Wires (realistic insulated cables & animated particles)
  state.wires.forEach(w=>{
    const cA=compById(w.a.c), cB=compById(w.b.c);
    const m1=compMeshMap[w.a.c], m2=compMeshMap[w.b.c];
    if(!cA||!cB||!m1||!m2)return;

    const dA=DEFS[cA.type], dB=DEFS[cB.type];
    const tA_2d=termGlobal(cA,w.a.t), tB_2d=termGlobal(cB,w.b.t);
    const pA=new THREE.Vector3((tA_2d.x-700)*0.052, 1.2, (tA_2d.y-380)*0.052);
    const pB=new THREE.Vector3((tB_2d.x-700)*0.052, 1.2, (tB_2d.y-380)*0.052);

    // Arch spline over table
    const mid=pA.clone().lerp(pB,0.5);
    const dist=pA.distanceTo(pB);
    mid.y+=Math.min(4.5,Math.max(1.8,dist*0.22));

    const spline=new THREE.CatmullRomCurve3([
      pA,
      pA.clone().add(new THREE.Vector3(0,0.8,0)),
      mid,
      pB.clone().add(new THREE.Vector3(0,0.8,0)),
      pB
    ]);

    // Cable Material & Color
    let wireMat=M3D.plastics.blueTerminal;
    const isGroundWire=cA.type==='ground'||cA.type==='pe_bus'||cB.type==='ground'||cB.type==='pe_bus';
    const isLive=simOut&&simOut.liveWires&&simOut.liveWires.has(w.id);

    if(isGroundWire)wireMat=M3D.plastics.greenGround;
    else if(cA.type==='battery'&&w.a.t===1)wireMat=M3D.plastics.redTerminal;
    else if(cB.type==='battery'&&w.b.t===1)wireMat=M3D.plastics.redTerminal;
    else if(isLive)wireMat=M3D.plastics.pnBarrier;

    const tubeGeo=new THREE.TubeGeometry(spline,28,0.14,8,false);
    const tubeMesh=new THREE.Mesh(tubeGeo,wireMat);
    wbWiresGroup.add(tubeMesh);

    // Animated particles along wire
    if(isLive&&simOut&&simOut.flowing){
      const ptsCount=16;
      const partGeo=new THREE.SphereGeometry(0.18,8,8);
      const partMat=new THREE.MeshBasicMaterial({color:flowMode3D==='electrons'?0x38bdf8:0xfbbf24});
      for(let i=0;i<ptsCount;i++){
        const part=new THREE.Mesh(partGeo,partMat);
        part.userData={spline,offset:i/ptsCount,speed:0.008};
        wbParticlesGroup.add(part);
      }
    }
  });

  highlight3DSelection();
}

function animate3DWorkbench(){
  requestAnimationFrame(animate3DWorkbench);
  if(currentViewMode!=='3d'||!workbenchReady)return;

  if(controls3D)controls3D.update();

  // Animate rotating motor shaft & fan
  const wbNow=performance.now(),wbDt=Math.min(0.05,(wbNow-(animate3DWorkbench.t||wbNow))/1000);animate3DWorkbench.t=wbNow;
  wbCompsGroup.children.forEach(m=>{
    if(m.userData.tick)m.userData.tick(wbDt,wbNow/1000);
    else if(m.userData.isRunning&&m.userData.shaft)m.userData.shaft.rotation.x+=0.15;
  });

  // Animate current flow particles along wires
  wbParticlesGroup.children.forEach(p=>{
    if(p.userData&&p.userData.spline){
      p.userData.offset=(p.userData.offset+(flowMode3D==='electrons'?-p.userData.speed:p.userData.speed)+1)%1;
      const pos=p.userData.spline.getPointAt(p.userData.offset);
      p.position.copy(pos);
    }
  });

  if(renderer3D&&scene3D&&camera3D)renderer3D.render(scene3D,camera3D);
}

function set3DFlowMode(m){
  flowMode3D=m;
  $('btnFlowI').classList.toggle('active',m==='current');
  $('btnFlowE').classList.toggle('active',m==='electrons');
  $('btnFlowBoth').classList.toggle('active',m==='both');
  update3DWorkbench();
}

function toggle3DBadges(){
  showBadges3D=!showBadges3D;
  $('btnBadges').classList.toggle('active',showBadges3D);
}

// frame the camera on the assembled circuit instead of the whole (mostly empty) table
let wbFitIds='';
function fit3DCamera(view){
  if(!camera3D||!controls3D)return;
  const box=new THREE.Box3();
  wbCompsGroup.children.forEach(o=>box.expandByObject(o));
  if(box.isEmpty())box.set(new THREE.Vector3(-14,0,-8),new THREE.Vector3(14,4,8));
  const c=box.getCenter(new THREE.Vector3()),sz=box.getSize(new THREE.Vector3());
  const dirs={top:[0,1,0.02],front:[0,0.32,1],iso:[0.75,0.85,1],reset:[0,0.72,0.75]};
  const dir=new THREE.Vector3().fromArray(dirs[view]||dirs.reset).normalize();
  const vf=THREE.MathUtils.degToRad(camera3D.fov)/2,hf=Math.atan(Math.tan(vf)*camera3D.aspect);
  const r=Math.max(6,Math.hypot(sz.x,sz.z)/2+2,sz.y);
  const dist=r/Math.tan(Math.min(vf,hf))*0.9;
  controls3D.target.copy(c);camera3D.position.copy(c).addScaledVector(dir,dist);
  controls3D.update();
}
function set3DCamera(view){fit3DCamera(view);}

function reset3DCamera(){fit3DCamera('reset');}

function inspectSelectedIn3D(){
  if(!state.selected){
    toast('Сначала выбери элемент на поле');return;
  }
  const c=compById(state.selected);if(!c)return;
  goPage('anatomy3d');
  setAnatomyApparatus(c.type);
}
"""
