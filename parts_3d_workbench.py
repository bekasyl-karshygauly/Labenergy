# -*- coding: utf-8 -*-
"""
3D Interactive Workbench for EnergoLab constructor.
Renders the complete circuit in 3D with insulated cables, animated charge particles,
deflecting meter needles, rotating motors, and glowing lamps.
"""

WORKBENCH_JS = r"""
/* ================= 3D WORKBENCH (CONSTRUCTOR) ================= */
let scene3D, camera3D, renderer3D, controls3D, workbenchReady=false;
let benchPoint=()=>null;   // the place on the wall for a point of the 3D table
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
  }else{
    $('canvas').style.display='block';
    $('container3D').style.display='none';
    render();
  }
}

function init3DWorkbench(){
  const container=$('container3D');
  if(!container||!window.THREE)return;
  
  const w=container.clientWidth||900, h=container.clientHeight||680;
  scene3D=new THREE.Scene();

  camera3D=new THREE.PerspectiveCamera(45,w/h,0.2,1000);
  camera3D.position.set(0,34,44);

  const canvas=$('canvas3d');
  renderer3D=new THREE.WebGLRenderer({canvas,antialias:true,alpha:true});
  renderer3D.setPixelRatio(glRatio());guardGL(renderer3D);
  drawBehind(renderer3D,camera3D,$('free3D'));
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

  // the wooden bench: as wide as the window, with the joints of its boards
  const wood=(x,y,z,w,h,d,col)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),new THREE.MeshBasicMaterial({color:themeColor(col,'#b87436')}));m.position.set(x,y,z);scene3D.add(m);return m;};
  wood(0,-1.12,76,600,2.2,200,'--wood');wood(0,-1,-25,600,2.2,2,'--wood-l');
  [-13,-1,11,23,35,47].forEach(z=>wood(0,-0.02,z,600,0.04,0.16,'--wood-d'));

  // Lighting
  const ambLight=new THREE.AmbientLight(0xcfd8dc,0.7);
  scene3D.add(ambLight);

  const sunLight=new THREE.DirectionalLight(0xfffbeb,0.95);
  sunLight.position.set(24,42,20);
  sunLight.castShadow=true;
  scene3D.add(sunLight);

  const fillLight=new THREE.DirectionalLight(0xffffff,0.4);
  fillLight.position.set(-24,30,-20);
  scene3D.add(fillLight);

  wbCompsGroup=new THREE.Group();scene3D.add(wbCompsGroup);
  wbWiresGroup=new THREE.Group();scene3D.add(wbWiresGroup);
  wbParticlesGroup=new THREE.Group();scene3D.add(wbParticlesGroup);
  wbBadgesGroup=new THREE.Group();scene3D.add(wbBadgesGroup);

  // a click opens the card of the part, a double click switches it, as on the wall; a drag only turns the view
  const raycaster=new THREE.Raycaster(),mouse=new THREE.Vector2(),box=new THREE.Box3(),at=new THREE.Vector3();
  const aim=e=>{const r=canvas.getBoundingClientRect();mouse.set((e.clientX-r.left)/r.width*2-1,1-(e.clientY-r.top)/r.height*2);raycaster.setFromCamera(mouse,camera3D);};
  const table=new THREE.Plane(new THREE.Vector3(0,1,0),0);
  benchPoint=e=>{aim(e);return raycaster.ray.intersectPlane(table,at)?{x:at.x/0.052+700,y:at.z/0.052+380}:null;};
  const partAt=e=>{
    aim(e);const hit=raycaster.intersectObjects(wbCompsGroup.children,true)[0];
    if(hit){let o=hit.object;while(o&&!o.userData.compId)o=o.parent;if(o)return o.userData.compId;}
    let best=null,d=1e9;   // between the lever and the base: the box around the part counts too
    wbCompsGroup.children.forEach(g=>{if(raycaster.ray.intersectBox(box.setFromObject(g),at)){const k=at.distanceTo(camera3D.position);if(k<d){d=k;best=g.userData.compId;}}});
    return best;
  };
  let down=null,last={id:null,t:0};
  canvas.addEventListener('pointerdown',e=>{down={x:e.clientX,y:e.clientY};});
  window.addEventListener('pointerup',e=>{
    const p=down;down=null;if(!p||Math.hypot(e.clientX-p.x,e.clientY-p.y)>8)return;
    if(state.mode==='place'&&state.placeType){const q=benchPoint(e);if(q){placePart(state.placeType,q);if(!e.shiftKey)setMode('select');}return;}
    const id=partAt(e),c=id&&compById(id),now=Date.now(),twice=c&&last.id===id&&now-last.t<380;
    if(state.mode==='delete'){if(c)removeComp(id);return;}
    last=twice?{id:null,t:0}:{id,t:now};state.selected=c?id:null;render();
    if(c&&(c.type==='button'||c.type==='button_nc')&&simOut)momentaryPress(id);else if(twice)toggleComp(id);
  });

  window.addEventListener('resize',onResize3D);
  workbenchReady=true;
  update3DWorkbench();if(state.comps.length<2)fit3DCamera('reset');
  animate3DWorkbench();
}

function onResize3D(){
  const container=$('container3D');
  if(!container||!renderer3D||!camera3D)return;
  drawBehind(renderer3D,camera3D,$('free3D'));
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
        if(!M3D_CACHE[k]){const m=child.material.clone();if(m.emissive){m.emissive=new THREE.Color(0xffb400);m.emissiveIntensity=0.42;}M3D_CACHE[k]=m;}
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
        motors:simOut&&((simOut.motors&&simOut.motors.has(c.id))||(simOut.motor3&&simOut.motor3[c.id]&&simOut.motor3[c.id].st==='locked')),
        stalled:!!(simOut&&simOut.motor3&&simOut.motor3[c.id]&&simOut.motor3[c.id].st==='locked'),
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
  if(ids.length>1?!ids.some(id=>old.indexOf(id)>=0):!ids.length&&old.length)setTimeout(()=>fit3DCamera('reset'),0);
  wbFitIds=ids.join(',');

  // 2. Build 3D Wires (realistic insulated cables & animated particles)
  const roles=wireRoles();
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
    const wireMat=wireMat3D(roles[w.id]);
    const isLive=simOut&&simOut.liveWires&&simOut.liveWires.has(w.id);

    const tubeGeo=new THREE.TubeGeometry(spline,28,0.14,8,false);
    const tubeMesh=new THREE.Mesh(tubeGeo,wireMat);
    wbWiresGroup.add(tubeMesh);

    // Animated particles along wire
    if(isLive&&simOut&&simOut.flowing){
      const ptsCount=Math.max(2,Math.min(16,Math.round(dist/1.6))); // sparse enough to see the insulation colour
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
  if(wbCompsGroup.children.length<2)box.union(new THREE.Box3(new THREE.Vector3(-14,0,-8),new THREE.Vector3(14,4,8)));   // room for the next parts
  const c=box.getCenter(new THREE.Vector3()),sz=box.getSize(new THREE.Vector3());
  const dirs={top:[0,1,0.02],front:[0,0.32,1],iso:[0.75,0.85,1],reset:[0,0.72,0.75]};
  const dir=new THREE.Vector3().fromArray(dirs[view]||dirs.reset).normalize();
  const vf=THREE.MathUtils.degToRad(camera3D.fov)/2,hf=Math.atan(Math.tan(vf)*camera3D.aspect);
  // as near as the whole circuit allows: its width against the width of the free place, its depth against the height
  const tall=dir.y>.99?sz.z:sz.z*Math.abs(dir.y)+sz.y*Math.sqrt(1-dir.y*dir.y),wide=view==='iso'?Math.hypot(sz.x,sz.z):sz.x;
  const dist=Math.max(16,(wide/2+2)/Math.tan(hf),(tall/2+2.5)/Math.tan(vf))+sz.z*.3;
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
