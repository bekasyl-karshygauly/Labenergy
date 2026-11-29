# -*- coding: utf-8 -*-
"""
3D Anatomy page engine: scene, camera glide, anchored callouts, hover/click
picking, x-ray layers, current-flow particles and the «Опыт в цепи» bench.
"""

ENGINE_JS = r"""
/* ================= 3D ANATOMY ENGINE ================= */
let anScene,anCamera,anRenderer,anControls,anReady=false,anLastT=0,anTime=0;
let anCurrentType='breaker',anCurrentStepIdx=0,anCurrentDetailIdx=0,anActiveModel=null,anModelType=null;
let anFlowActive=false,anFlowDir='electrons',anParticlesGroup=null,anHazardParticlesGroup=null,anFloor=null;
let anAutoTourActive=false,anAutoTourTimer=null;
let anRaycaster=null,anPointer=null,anHoverMeshes=[],anHoverKey=null,anPressInfo=null,anDownPos=null;
let anCamGoal=null,anLookGoal=null,anModelRadius=4;
let anLayerOverride={};
let anRig=null,anFlows=[],anFlowSig='';
const AN_SPARKS=[];

function anHasPractice(type){return typeof PRACTICE!=='undefined'&&!!PRACTICE[type];}
function anSteps(type){
  const d=ANATOMY_DATA[type];if(!d)return [];
  const list=d.steps.map(s=>Object.assign({},s));
  if(anHasPractice(type))list.push({sub:'ОПЫТ В ЦЕПИ',title:PRACTICE[type].title,practice:true,layersState:{}});
  const n=list.length;
  list.forEach((s,i)=>{s.label=String(s.sub||'').replace(/·?\s*\d+\s*\/\s*\d+\s*$/,'').trim()+' · '+(i+1)+' / '+n;});
  return list;
}
function anCurStep(){return anSteps(anCurrentType)[anCurrentStepIdx]||{};}
function anIsPractice(){return !!anCurStep().practice&&!!anRig;}

/* ---------- environment (soft studio reflections for metals) ---------- */
function anMakeEnvScene(){
  const s=new THREE.Scene();
  const geo=new THREE.SphereGeometry(50,32,16),pos=geo.attributes.position,cols=[];
  for(let i=0;i<pos.count;i++){const y=pos.getY(i)/50;const c=new THREE.Color().setHSL(0.6,0.22,0.1+Math.max(0,y)*0.55);cols.push(c.r,c.g,c.b);}
  geo.setAttribute('color',new THREE.Float32BufferAttribute(cols,3));
  s.add(new THREE.Mesh(geo,new THREE.MeshBasicMaterial({vertexColors:true,side:THREE.BackSide})));
  [[0,40,0,30,1,30],[38,14,22,2,22,34],[-36,10,-14,2,16,26],[0,8,-40,30,10,2]].forEach(([x,y,z,a,b,c])=>{
    const m=new THREE.Mesh(new THREE.BoxGeometry(a,b,c),new THREE.MeshBasicMaterial({color:0xffffff}));m.position.set(x,y,z);s.add(m);
  });
  return s;
}

/* ---------- init ---------- */
function init3DAnatomy(){
  const container=$('anViewport');if(!container)return;
  if(!window.THREE){
    if(!$('anNoGL'))container.insertAdjacentHTML('beforeend','<div class="an-nogl" id="anNoGL">⚠️ Не удалось загрузить three.js — проверь интернет и обнови страницу.</div>');
    return;
  }
  ensureM3D();
  const w=container.clientWidth||1000,h=container.clientHeight||600;
  anScene=new THREE.Scene();anScene.background=new THREE.Color(0x070d1a);
  anCamera=new THREE.PerspectiveCamera(38,w/h,0.1,500);anCamera.position.set(7,5,13);
  const canvas=$('anatomyCanvas3d');
  anRenderer=new THREE.WebGLRenderer({canvas,antialias:true});
  anRenderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));anRenderer.setSize(w,h,false);
  try{const pm=new THREE.PMREMGenerator(anRenderer);anScene.environment=pm.fromScene(anMakeEnvScene(),0.04).texture;pm.dispose();}catch(e){console.warn('env map',e);}
  anScene.add(new THREE.HemisphereLight(0xdbeafe,0x1e293b,0.55));
  const key=new THREE.DirectionalLight(0xffffff,0.85);key.position.set(9,15,11);anScene.add(key);
  const rim=new THREE.DirectionalLight(0x60a5fa,0.45);rim.position.set(-10,6,-12);anScene.add(rim);
  const fill=new THREE.DirectionalLight(0xfff7ed,0.25);fill.position.set(-8,-4,10);anScene.add(fill);
  anFloor=new THREE.Group();
  [3,5.5,8,11].forEach((r,i)=>{const m=new THREE.Mesh(new THREE.RingGeometry(r-0.03,r+0.03,72),new THREE.MeshBasicMaterial({color:0x1e3a5f,side:THREE.DoubleSide,transparent:true,opacity:0.32-i*0.06}));m.rotation.x=-Math.PI/2;anFloor.add(m);});
  anScene.add(anFloor);
  anParticlesGroup=new THREE.Group();anScene.add(anParticlesGroup);
  anHazardParticlesGroup=new THREE.Group();anScene.add(anHazardParticlesGroup);
  if(THREE.OrbitControls){
    anControls=new THREE.OrbitControls(anCamera,canvas);
    anControls.enableDamping=true;anControls.dampingFactor=0.09;anControls.minDistance=2;anControls.maxDistance=60;
    anControls.addEventListener('start',()=>{anCamGoal=null;anLookGoal=null;const dh=$('dragHint');if(dh)dh.classList.add('fade');});
  }
  anRaycaster=new THREE.Raycaster();anPointer=new THREE.Vector2();
  anEnsureOverlay();
  canvas.addEventListener('pointerdown',anOnPointerDown);
  canvas.addEventListener('pointermove',anOnPointerMove);
  window.addEventListener('pointerup',anOnPointerUp);
  canvas.addEventListener('pointerleave',()=>{anClearHover();const t=$('anTip');if(t)t.style.opacity=0;});
  window.addEventListener('resize',onResizeAnatomy);
  anReady=true;
  buildAnatomyPicker();
  loadAnatomyType(anCurrentType,anCurrentStepIdx);
  requestAnimationFrame(animateAnatomy);
}
function anEnsureOverlay(){
  const vp=$('anViewport');if(!vp||$('anTip'))return;
  vp.insertAdjacentHTML('beforeend',`
    <div class="an-tip" id="anTip"></div>
    <div class="an-pr-top" id="anPrTop"><div class="an-pr-readout" id="anPrReadout"></div><div class="an-pr-probes" id="anPrProbes"></div></div>
    <div class="an-pr-callouts" id="anPrCallouts"></div>`);
  const page=document.querySelector('.an-page');
  if(page){
    if(lsGet('el_an_side')==='0')page.classList.add('side-collapsed');
    if(lsGet('el_an_hints')==='0')page.classList.add('hide-hints');
  }
  anSyncHintsBtn();
  setTimeout(()=>{const dh=$('dragHint');if(dh)dh.classList.add('fade');},7000);
  if(window.ResizeObserver)new ResizeObserver(()=>onResizeAnatomy()).observe(vp);
}
function anToggleSide(){
  const page=document.querySelector('.an-page');if(!page)return;
  const c=page.classList.toggle('side-collapsed');lsSet('el_an_side',c?'0':'1');
  setTimeout(()=>{onResizeAnatomy();if(anRig)anFrameRig();else showDetail(anCurrentDetailIdx,true);},40);
}
function anToggleHints(){
  const page=document.querySelector('.an-page');if(!page)return;
  const h=page.classList.toggle('hide-hints');lsSet('el_an_hints',h?'0':'1');anSyncHintsBtn();
}
function anSyncHintsBtn(){const b=$('anHintsBtn'),page=document.querySelector('.an-page');if(b&&page)b.classList.toggle('active',!page.classList.contains('hide-hints'));}
function anTogglePicker(e){if(e)e.stopPropagation();const p=$('anPickerBar');if(p)p.classList.toggle('open');}
function onResizeAnatomy(){
  const c=$('anViewport');if(!c||!anRenderer||!anCamera)return;
  const w=c.clientWidth||1000,h=c.clientHeight||600;
  anCamera.aspect=w/h;anCamera.updateProjectionMatrix();anRenderer.setSize(w,h,false);
  if(anRig)anFrameRig();
}

/* ---------- apparatus picker & steps ---------- */
function buildAnatomyPicker(){
  const bar=$('anPickerBar');if(!bar)return;
  bar.innerHTML=`<div class="an-pick-head">Выбери аппарат <small><span class="an-pick-lab">опыт</span> — есть стенд «Опыт в цепи»</small></div><div class="an-pick-grid">`+Object.keys(ANATOMY_DATA).filter(t=>!ANATOMY_DATA[t].hidden).map(t=>{const d=ANATOMY_DATA[t];
    const nm=d.name.replace(/\s*\([^)]*\)\s*$/,'');
    return `<button class="an-pick-item ${t===anCurrentType?'active':''}" onclick="setAnatomyApparatus('${t}')"><b>${d.code}</b><span>${nm}</span>${anHasPractice(t)?'<i class="an-pick-lab">опыт</i>':''}</button>`;}).join('')+'</div>';
  const nmEl=$('anAppName');if(nmEl&&ANATOMY_DATA[anCurrentType])nmEl.textContent=ANATOMY_DATA[anCurrentType].name;
}
function setAnatomyApparatus(type){
  if(!ANATOMY_DATA[type]){if(typeof toast==='function')toast('Для этого элемента 3D-анатомия пока не готова');return;}
  anCurrentType=type;anCurrentStepIdx=0;anCurrentDetailIdx=0;
  const pop=$('anPickerBar');if(pop)pop.classList.remove('open');
  if(!anReady)return;
  loadAnatomyType(type,0);buildAnatomyPicker();
}
function anReplaceModel(type){
  anClearHover();
  if(anActiveModel&&anActiveModel.parent)anActiveModel.parent.remove(anActiveModel);
  anActiveModel=buildProcedural3DModel(type,{});
  anScene.add(anActiveModel);
  anActiveModel.updateMatrixWorld(true);
  const box=new THREE.Box3().setFromObject(anActiveModel),c=box.getCenter(new THREE.Vector3());
  anActiveModel.position.sub(c);
  anActiveModel.userData.home={p:anActiveModel.position.clone(),s:anActiveModel.scale.clone(),r:anActiveModel.rotation.clone(),st:Object.assign({},anActiveModel.userData.state)};
  anModelRadius=Math.max(2,box.getBoundingSphere(new THREE.Sphere()).radius);
  anFloor.position.y=box.min.y-c.y-0.05;
  anModelType=type;
}
function loadAnatomyType(type,stepIdx){
  const data=ANATOMY_DATA[type];if(!data)return;
  const typeChanged=type!==anModelType;
  anCurrentType=type;
  const steps=anSteps(type);
  anCurrentStepIdx=Math.max(0,Math.min(steps.length-1,stepIdx|0));
  if(!anReady)return;
  const step=steps[anCurrentStepIdx];
  $('anStep').textContent=step.label;
  $('anTitle').textContent=step.title;
  $('anMetric').innerHTML=`${data.metric.label} <b>${data.metric.val}</b>${data.metric.sub?`<small>${data.metric.sub}</small>`:''}`;
  if(typeChanged||!anActiveModel){anDestroyRig();anReplaceModel(type);anCurrentDetailIdx=0;}
  anApplyLayers();
  $('anPrevBtn').disabled=anCurrentStepIdx===0;
  $('anNextBtn').disabled=anCurrentStepIdx===steps.length-1;
  $('anDots').innerHTML=steps.map((s,i)=>`<div class="an-dot ${i===anCurrentStepIdx?'active':''} ${s.practice?'lab':''}" title="${s.title.replace(/"/g,'')}" onclick="loadAnatomyType('${type}',${i})"></div>`).join('');
  const page=document.querySelector('.an-page');
  const sideT=$('anSideTitle');if(sideT)sideT.textContent=step.practice?'🧪 Опыт в цепи':'📋 Детали аппарата';
  if(step.practice){
    anBuildRig(type);if(page)page.classList.add('practice-mode');
    anFrameRig();
  }else{
    anDestroyRig();if(page)page.classList.remove('practice-mode');
    anFlowActive=!!step.flow;
    anRefreshFlows();
    showDetail(anCurrentDetailIdx||0,!typeChanged);
  }
  updateFlowButtonUI();
  renderDetailStrip();
}
function anPrevStep(){if(anCurrentStepIdx>0)loadAnatomyType(anCurrentType,anCurrentStepIdx-1);}
function anNextStep(){const n=anSteps(anCurrentType).length;if(anCurrentStepIdx<n-1)loadAnatomyType(anCurrentType,anCurrentStepIdx+1);}

/* ---------- layers: on / x-ray / off ---------- */
function anLayerMode(id){
  const m=anActiveModel;if(!m)return 'on';
  const k=anCurrentType+'|'+anCurrentStepIdx+'|'+id;
  if(anLayerOverride[k])return anLayerOverride[k];
  const st=anCurStep(),ls=st.layersState||{};
  if(ls[id]===false)return m.userData.shells[id]?'xray':'off';
  return 'on';
}
function anApplyLayers(){
  const m=anActiveModel;if(!m)return;
  Object.keys(m.userData.layers).forEach(id=>setModelLayer(m,id,anLayerMode(id)));
  anRenderLayerPills();
}
function anRenderLayerPills(){
  const el=$('anLayers');if(!el)return;
  const data=ANATOMY_DATA[anCurrentType],m=anActiveModel;
  el.innerHTML=(data.layers||[]).filter(l=>m&&m.userData.layers[l.id]).map(l=>{
    const mode=anLayerMode(l.id),shell=m.userData.shells[l.id];
    const tip=shell?'Клик: видно → рентген → скрыто':'Клик: показать / скрыть';
    return `<button class="an-layer-pill ${mode==='on'?'active':(mode==='xray'?'xray':'hidden')}" title="${tip}" onclick="toggleAnatomyLayer('${l.id}')">${mode==='xray'?'◌ ':''}${l.name}</button>`;
  }).join('');
}
function toggleAnatomyLayer(id){
  const m=anActiveModel;if(!m||!m.userData.layers[id])return;
  const cur=anLayerMode(id),shell=m.userData.shells[id];
  const next=shell?(cur==='on'?'xray':(cur==='xray'?'off':'on')):(cur==='on'?'off':'on');
  anLayerOverride[anCurrentType+'|'+anCurrentStepIdx+'|'+id]=next;
  setModelLayer(m,id,next);anRenderLayerPills();anClearHover();
}

/* ---------- details: anchored camera + card ---------- */
function anAnchorWorld(model,id){
  const a=model&&model.userData.anchors[id];
  return a?a.getWorldPosition(new THREE.Vector3()):null;
}
function anDetailPoint(detail){
  let p=anAnchorWorld(anActiveModel,detail.anchor||detail.id);
  if(!p&&detail.layer)p=anAnchorWorld(anActiveModel,detail.layer);
  if(!p&&detail.pos&&anActiveModel)p=anActiveModel.localToWorld(new THREE.Vector3(detail.pos[0],detail.pos[1],detail.pos[2]));
  return p||new THREE.Vector3();
}
function anGlideTo(pos,look,instant){
  if(instant||!anControls){anCamera.position.copy(pos);if(anControls){anControls.target.copy(look);anControls.update();}anCamGoal=null;anLookGoal=null;return;}
  anCamGoal=pos.clone();anLookGoal=look.clone();
}
function renderDetailStrip(){
  const strip=$('anDetailStrip');if(!strip)return;
  const d=ANATOMY_DATA[anCurrentType],det=d?(d.details||[]):[];
  strip.innerHTML=det.map((x,i)=>`<button class="an-detail-chip ${i===anCurrentDetailIdx?'active':''}" onclick="showDetail(${i},true)"><span class="an-chip-num">${i+1}</span><span>${x.title.split('(')[0].trim()}</span></button>`).join('');
}
function showDetail(idx,smooth){
  const data=ANATOMY_DATA[anCurrentType];if(!data||!data.details||!data.details.length||!anActiveModel)return;
  if(anCurStep().practice){ // leave the bench and go to the last inspection step
    const steps=anSteps(anCurrentType);anCurrentDetailIdx=Math.max(0,Math.min(data.details.length-1,idx));
    loadAnatomyType(anCurrentType,steps.length-2);return;
  }
  anCurrentDetailIdx=Math.max(0,Math.min(data.details.length-1,idx));
  const detail=data.details[anCurrentDetailIdx];
  if(detail.layer&&anActiveModel.userData.layers[detail.layer]&&anLayerMode(detail.layer)==='off'){
    anLayerOverride[anCurrentType+'|'+anCurrentStepIdx+'|'+detail.layer]='on';anApplyLayers();
  }
  const P=anDetailPoint(detail),a=anActiveModel.userData.anchors[detail.anchor||detail.id];
  const dir=new THREE.Vector3().fromArray((a&&a.userData.view)||anActiveModel.userData.viewDir||[0.4,0.3,1]).normalize();
  // fit the whole apparatus into the visible canvas (works for any window shape), then come a bit closer
  const vf=THREE.MathUtils.degToRad(anCamera.fov)/2,hf=Math.atan(Math.tan(vf)*(anCamera.aspect||1.5));
  const dist=Math.max(4,anModelRadius/Math.sin(Math.min(vf,hf))*0.92);
  anGlideTo(P.clone().add(dir.multiplyScalar(dist)),P,smooth===false);
  anFlashDetail(detail.id);
  const cardsLayer=$('anCardsLayer');
  if(cardsLayer){
    const old=$('activeDetailCard');if(old)old.classList.add('changing');
    const layerName=((data.layers||[]).find(l=>l.id===detail.layer)||{}).name||detail.layer||'';
    setTimeout(()=>{
      cardsLayer.innerHTML=`
        <div class="an-detail-card" id="activeDetailCard">
          <div class="an-card-header"><span class="an-card-badge">ДЕТАЛЬ ${anCurrentDetailIdx+1} ИЗ ${data.details.length}</span><span class="an-card-counter">${layerName}</span></div>
          <h3 class="an-detail-title">${detail.title}</h3>
          <div class="an-sec-item an-sec-what"><strong>🔹 Устройство и принцип</strong>${detail.what}</div>
          <div class="an-sec-item an-sec-danger"><strong>⚡ Опасность</strong>${detail.danger}</div>
          <div class="an-sec-item an-sec-burns"><strong>💥 Что сгорит при ошибке</strong>${detail.burns}</div>
          <div class="an-sec-item an-sec-rule"><strong>🛡️ Как правильно</strong>${detail.rule}</div>
          <div class="an-card-actions">
            <button class="an-card-btn" onclick="anPrevDetail()" ${anCurrentDetailIdx===0?'disabled':''}>◀ Пред.</button>
            <button class="an-card-btn primary" onclick="anNextDetail()" ${anCurrentDetailIdx===data.details.length-1?'disabled':''}>След. ▶</button>
            <button class="an-card-btn hazard" onclick="anTriggerHazardDemo()">⚠️ Авария</button>
          </div>
          ${anHasPractice(anCurrentType)?`<button class="an-card-btn lab" onclick="loadAnatomyType('${anCurrentType}',${anSteps(anCurrentType).length-1})">🧪 Попробовать в цепи</button>`:''}
        </div>`;
    },110);
  }
  renderDetailStrip();
}
function anNextDetail(){const d=ANATOMY_DATA[anCurrentType];if(d&&anCurrentDetailIdx<d.details.length-1)showDetail(anCurrentDetailIdx+1,true);}
function anPrevDetail(){if(anCurrentDetailIdx>0)showDetail(anCurrentDetailIdx-1,true);}
function anToggleAutoTour(){
  anAutoTourActive=!anAutoTourActive;const btn=$('anTourBtn');
  if(anAutoTourTimer)clearInterval(anAutoTourTimer);
  if(anAutoTourActive){
    if(anCurStep().practice)loadAnatomyType(anCurrentType,0);
    if(btn){btn.textContent='⏸ Пауза';btn.classList.add('active');}
    anAutoTourTimer=setInterval(()=>{const d=ANATOMY_DATA[anCurrentType];if(!d||anCurStep().practice)return;showDetail((anCurrentDetailIdx+1)%d.details.length,true);},4500);
    toast('▶ Автопросмотр: детали меняются каждые 4,5 с');
  }else{if(btn){btn.textContent='▶ Автопросмотр деталей';btn.classList.remove('active');}}
}

/* ---------- hazard demo ---------- */
function anTriggerHazardDemo(){
  const data=ANATOMY_DATA[anCurrentType];if(!data||!data.details)return;
  const detail=data.details[anCurrentDetailIdx];const modal=$('anHazardModal');if(!modal||!detail)return;
  const hz=detail.hazard||{title:'Аварийное повреждение',desc:detail.burns};
  $('anHazardHead').innerHTML=`⚠️ Авария в реальности: ${hz.title}`;
  $('anHazardBody').innerHTML=`<p><b>Что происходит при ошибке монтажа или эксплуатации:</b></p>
    <p style="margin:8px 0 14px;font-size:14px;line-height:1.6">${hz.desc}</p>
    <div class="an-hz-box red"><b>⚡ Последствия для человека:</b><div>${detail.danger}</div></div>
    <div class="an-hz-box green"><b>🛡️ Как защититься:</b><div>${detail.rule}</div></div>`;
  modal.classList.add('show');
  if(!anCurStep().practice)createHazardSparkBurst(anDetailPoint(detail));
}
function anCloseHazardModal(){const m=$('anHazardModal');if(m)m.classList.remove('show');}
function createHazardSparkBurst(pos,count){
  if(!anHazardParticlesGroup)return;
  const p0=Array.isArray(pos)?new THREE.Vector3(pos[0],pos[1],pos[2]):pos;
  const geo=AN_SPARKS.geo||(AN_SPARKS.geo=new THREE.SphereGeometry(0.05,6,6));
  for(let i=0;i<(count||36);i++){
    const m=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:i%3?0xffd166:0xff6b35,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));
    m.position.copy(p0);m.userData={v:new THREE.Vector3((Math.random()-0.5)*6,Math.random()*5+1,(Math.random()-0.5)*6),life:0.6+Math.random()*0.5};
    anHazardParticlesGroup.add(m);
  }
}

/* ---------- hover / click picking ---------- */
function anVisibleChain(o){while(o){if(!o.visible)return false;o=o.parent;}return true;}
function anRootOf(o){while(o&&o.parent&&!(o.userData&&o.userData.type))o=o.parent;return o;}
function anPickRoots(){
  const r=[];if(anActiveModel)r.push(anActiveModel);
  if(anRig)Object.keys(anRig.objs).forEach(k=>{if(anRig.objs[k]!==anActiveModel)r.push(anRig.objs[k]);});
  return r;
}
function anPick(e){
  const c=anRenderer.domElement,rect=c.getBoundingClientRect();
  anPointer.set(((e.clientX-rect.left)/rect.width)*2-1,-((e.clientY-rect.top)/rect.height)*2+1);
  anRaycaster.setFromCamera(anPointer,anCamera);
  const hits=anRaycaster.intersectObjects(anPickRoots(),true);
  for(const h of hits){const m=h.object;if(!m.isMesh||m.userData.xray||m.userData.isLabel||!m.userData.part)continue;if(!anVisibleChain(m))continue;return m;}
  return null;
}
function anHlMat(mat){
  const k='h'+mat.uuid;if(M3D_CACHE[k])return M3D_CACHE[k];
  const x=mat.clone();if(x.emissive){x.emissive=new THREE.Color(0x38bdf8);x.emissiveIntensity=0.38;}
  return M3D_CACHE[k]=x;
}
function anClearHover(){
  anHoverMeshes.forEach(m=>{if(m.userData.preHl&&m.material===m.userData.hlMat)m.material=m.userData.preHl;});
  anHoverMeshes=[];anHoverKey=null;
  if(anRenderer)anRenderer.domElement.style.cursor='';
}
function anHighlight(root,part){
  root.traverse(m=>{
    if(!m.isMesh||m.userData.part!==part||m.userData.xray||!anVisibleChain(m))return;
    m.userData.preHl=m.material;m.userData.hlMat=anHlMat(m.material);m.material=m.userData.hlMat;anHoverMeshes.push(m);
  });
}
function anFlashDetail(id){
  if(!anActiveModel)return;anClearHover();
  const parts=new Set();anActiveModel.traverse(m=>{if(m.isMesh&&m.userData.detail===id)parts.add(m.userData.part);});
  parts.forEach(p=>anHighlight(anActiveModel,p));anHoverKey='flash';
  clearTimeout(anFlashDetail.t);anFlashDetail.t=setTimeout(()=>{if(anHoverKey==='flash')anClearHover();},1300);
}
function anOnPointerMove(e){
  if(!anReady)return;
  const tip=$('anTip'),vp=$('anViewport').getBoundingClientRect();
  if(e.buttons&&!anPressInfo){if(tip)tip.style.opacity=0;return;}
  const m=anPick(e);
  const key=m?anRootOf(m).uuid+'|'+m.userData.part:null;
  if(key!==anHoverKey){
    anClearHover();
    if(m){anHighlight(anRootOf(m),m.userData.part);anHoverKey=key;}
  }
  if(m){
    const act=m.userData.action;
    anRenderer.domElement.style.cursor=act||m.userData.detail?'pointer':'';
    if(tip){
      tip.innerHTML=`<b>${m.userData.part}</b>${act==='toggle'?'<span>клик — переключить</span>':(act&&act.indexOf('press')===0?'<span>зажми — нажать</span>':'')}`;
      tip.style.left=(e.clientX-vp.left+14)+'px';tip.style.top=(e.clientY-vp.top+12)+'px';tip.style.opacity=1;
    }
  }else if(tip)tip.style.opacity=0;
}
function anOnPointerDown(e){
  if(!anReady)return;
  anDownPos={x:e.clientX,y:e.clientY};
  const m=anPick(e);
  if(m&&m.userData.action&&m.userData.action.indexOf('press')===0){
    anPressInfo={m};if(anControls)anControls.enabled=false;
    anDoAction(m,m.userData.action,'down');
  }
}
function anOnPointerUp(e){
  if(!anReady)return;
  if(anPressInfo){const m=anPressInfo.m;anPressInfo=null;if(anControls)anControls.enabled=true;anDoAction(m,m.userData.action,'up');return;}
  if(!anDownPos||e.target!==anRenderer.domElement){anDownPos=null;return;}
  const moved=Math.hypot(e.clientX-anDownPos.x,e.clientY-anDownPos.y);anDownPos=null;
  if(moved>6)return;
  const m=anPick(e);if(!m)return;
  if(m.userData.action==='toggle'){anDoAction(m,'toggle','click');return;}
  if(!anIsPractice()&&m.userData.detail){
    const d=ANATOMY_DATA[anCurrentType],i=(d.details||[]).findIndex(x=>x.id===m.userData.detail||x.layer===m.userData.detail);
    if(i>=0){showDetail(i,true);return;}
  }
  toast('🔎 '+m.userData.part);
}
function anRigKeyOf(root){if(!anRig)return null;for(const k in anRig.objs)if(anRig.objs[k]===root)return k;return null;}
function anDoAction(m,action,phase){
  const root=anRootOf(m);
  // actions may name the practice command: 'press:reset', 'press:test', 'toggle'
  const id=action.indexOf(':')>0?action.split(':')[1]:action;
  if(anIsPractice()){
    const k=anRigKeyOf(root);if(!k)return;
    anPracticeAction(k==='dut'?id:k,phase==='click'?'down':phase);
    return;
  }
  if(root!==anActiveModel)return;
  const st=root.userData.state,t=root.userData.type,s={};
  if(action==='toggle'){
    if(t==='breaker'||t==='rcd'){if(st.tripped){s.tripped=false;s.on=true;}else s.on=!(st.on!==false);}
    else s.on=!st.on;
    s.open=!st.open;
    if(t==='switch'&&st.on)s.arc=true;
  }
  if(action.indexOf('press')===0){
    if(t==='contactor')s.manual=phase!=='up';else s.pressed=phase!=='up';
    if(t==='rcd'&&id==='test'&&phase==='down'&&st.on!==false&&!st.tripped)s.tripped=true;
    if(t==='thermal'&&id==='reset'&&phase==='down')s.tripped=false;
  }
  root.userData.setState(s);
}

/* ---------- flow particles ---------- */
function anPoly(pts){
  const cum=[0];for(let i=1;i<pts.length;i++)cum.push(cum[i-1]+pts[i].distanceTo(pts[i-1]));
  return{pts,cum,len:cum[cum.length-1]||1};
}
function anPolyAt(poly,u,out){
  const d=((u%1)+1)%1*poly.len,c=poly.cum;let lo=0,hi=c.length-1;
  while(hi-lo>1){const mid=(lo+hi)>>1;if(c[mid]<d)lo=mid;else hi=mid;}
  const seg=(c[hi]-c[lo])||1;return out.copy(poly.pts[lo]).lerp(poly.pts[hi],(d-c[lo])/seg);
}
function anClearFlows(){while(anParticlesGroup&&anParticlesGroup.children.length)anParticlesGroup.remove(anParticlesGroup.children[0]);anFlows=[];}
function anAddFlow(pts,I,size){
  if(!pts||pts.length<2||!(I>0))return;
  const poly=anPoly(pts),n=Math.max(6,Math.min(90,Math.round(poly.len/0.7)));
  const col=anFlowDir==='electrons'?0x38bdf8:0xfbbf24;
  const geo=new THREE.SphereGeometry(size||0.09,10,8),mat=new THREE.MeshBasicMaterial({color:col,transparent:true,opacity:0.95,blending:THREE.AdditiveBlending,depthWrite:false});
  const f={poly,meshes:[],speed:Math.min(2.6,0.35+Math.log10(1+I*40)*0.75)};
  for(let i=0;i<n;i++){const m=new THREE.Mesh(geo,mat);m.userData.u=i/n;anParticlesGroup.add(m);f.meshes.push(m);}
  anFlows.push(f);
}
function anRefreshFlows(){
  anClearFlows();
  if(anRig){anRigFlows();return;}
  if(!anFlowActive||!anActiveModel)return;
  const path=anActiveModel.userData.path;if(!path||path.length<2)return;
  anActiveModel.updateMatrixWorld(true);
  anAddFlow(path.map(p=>anActiveModel.localToWorld(p.clone())),1,0.1);
}
function updateFlowButtonUI(){
  const b=$('anFlowBtn');if(!b)return;
  const on=anRig?true:anFlowActive;
  b.innerHTML=on?'⏹ Скрыть ток':'⚡ Пустить ток';b.classList.toggle('active',on);
  b.disabled=!!anRig;
}
function anToggleFlow(){if(anRig)return;anFlowActive=!anFlowActive;updateFlowButtonUI();anRefreshFlows();}
function anToggleDirection(){
  anFlowDir=anFlowDir==='electrons'?'current':'electrons';
  $('anDirBtn').textContent=anFlowDir==='electrons'?'🔵 e⁻ (от − к +)':'🟡 I (от + к −)';
  anFlowSig='';anRefreshFlows();
  toast(anFlowDir==='electrons'?'Показано движение электронов: от «−» к «+»':'Показан технический ток: от «+» к «−»');
}
function anInsertToBuilder(){
  if(typeof DEFS==='undefined'||!DEFS[anCurrentType]){toast('Этого элемента нет в конструкторе');return;}
  goPage('builder');pickPlace(anCurrentType);
  toast(`Выбран: ${ANATOMY_DATA[anCurrentType].name} — кликни на поле конструктора`);
}

/* ================= «ОПЫТ В ЦЕПИ» — PRACTICE BENCH ================= */
function anFitPlace(obj,size,x,z){
  obj.updateMatrixWorld(true);
  let box=new THREE.Box3().setFromObject(obj);
  if(size){const s=box.getSize(new THREE.Vector3()),k=size/Math.max(s.x,s.y,s.z);obj.scale.multiplyScalar(k);obj.updateMatrixWorld(true);box=new THREE.Box3().setFromObject(obj);}
  const c=box.getCenter(new THREE.Vector3());
  obj.position.x+=x-c.x;obj.position.z+=z-c.z;obj.position.y+=0.001-box.min.y;
  obj.updateMatrixWorld(true);
}
function anBuildRig(type){
  if(anRig&&anRig.type===type)return;
  anDestroyRig();
  const P=PRACTICE[type],M=ensureM3D();
  const rig={type,P,objs:{},group:new THREE.Group(),wires:[],wireGroup:new THREE.Group(),probeGroup:new THREE.Group(),
    st:P.init(),h:{},done:P.tasks.map(()=>false),probe:P.probes[0].id,answer:null,statusKey:'',complete:false};
  anRig=rig;anScene.add(rig.group);rig.group.add(rig.wireGroup,rig.probeGroup);
  const bench=mRBox(23,0.5,13.5,0.45,M.plastics.navy);bench.position.set(0,-0.25,0.4);bench.userData.bench=true;rig.group.add(bench);
  [-6.0,6.8].forEach((z,i)=>{const s=mBox(21.5,0.02,0.08,new THREE.MeshBasicMaterial({color:i?0x3b82f6:0xef4444}));s.position.set(0,0.01,z);s.userData.bench=true;rig.group.add(s);});
  anFloor.visible=false;
  // the apparatus under test sits on a pivot so it can be flipped around its centre
  const dut=anActiveModel;rig.pivot=new THREE.Group();rig.pivot.position.set(0,0,0.4);rig.group.add(rig.pivot);
  rig.pivot.add(dut);dut.position.set(0,0,0);dut.scale.copy(dut.userData.home.s);dut.rotation.copy(dut.userData.home.r);
  anFitPlace(dut,5.6,0,0.4);
  rig.objs.dut=dut;
  const add=(key,model,size,x,z,ry)=>{rig.group.add(model);if(ry)model.rotation.y=ry;anFitPlace(model,size,x,z);rig.objs[key]=model;return model;};
  const sk=P.source.kind;
  add('src',sk==='aa'?buildProcedural3DModel('aapack'):(sk==='mains'?buildProcedural3DModel('mains',{label:P.source.label}):buildProcedural3DModel('battery')),sk==='battery'?4.2:null,-7.6,-2.8,sk==='battery'?0:0.25);
  if(P.load)add('load',buildProcedural3DModel(P.load),P.load==='led'?3.6:(P.load==='motor'?5.0:4.4),7.6,-2.6,P.load==='motor'?-0.5:0);
  if(P.aux)add('aux',buildProcedural3DModel(P.aux),3.4,-4.2,-2.4);
  if(P.buttons){
    add('sb1',buildProcedural3DModel('button',{color:'red',nc:true}),2.4,4.6,3.9);
    add('sb2',buildProcedural3DModel('button',{}),2.4,7.4,3.9);
  }
  add('dmm',buildProcedural3DModel('dmm'),null,-7.0,3.8,0.3);
  anRigRefresh(true);
}
function anDestroyRig(){
  if(!anRig)return;
  anClearHover();
  const dut=anRig.objs.dut;
  if(dut){anScene.add(dut);const h=dut.userData.home;dut.position.copy(h.p);dut.scale.copy(h.s);dut.rotation.copy(h.r);dut.userData.state=Object.assign({},h.st);dut.userData.setState({});}
  anScene.remove(anRig.group);anRig=null;anFlowSig='';
  if(anFloor)anFloor.visible=true;
  anClearFlows();
  ['anPrCallouts','anPrStatus','anPrBar','anPrReadout','anPrProbes'].forEach(id=>{const e=$(id);if(e)e.innerHTML='';});
  const page=document.querySelector('.an-page');if(page)page.classList.remove('practice-mode');
}
function anFrameRig(){
  // fit every bench object (not the bench plate) into the view, whatever the window shape
  const box=new THREE.Box3();anRig.group.updateMatrixWorld(true);
  anRig.group.children.forEach(o=>{if(!(o.userData&&o.userData.bench)&&o!==anRig.wireGroup&&o!==anRig.probeGroup)box.expandByObject(o);});
  const c=box.getCenter(new THREE.Vector3()),sz=box.getSize(new THREE.Vector3());
  const t=Math.tan(THREE.MathUtils.degToRad(anCamera.fov/2)),a=anCamera.aspect||1.6;
  const dir=new THREE.Vector3(0,0.66,0.75).normalize();
  const dist=Math.max((sz.x/2+1)/(t*a),(sz.z*0.75+sz.y*0.6+1.5)/(2*t))*1.08;
  anGlideTo(c.clone().addScaledVector(dir,dist),c,false);
  const cl=$('anCardsLayer');if(cl)cl.innerHTML='';
}
function anRigKeyWorld(key,swap){
  const [ok,an]=key.split('.');const obj=anRig.objs[ok];if(!obj)return null;
  let name=an;if(ok==='dut'&&swap&&(an==='t1'||an==='t2'))name=an==='t1'?'t2':'t1';
  const p=anAnchorWorld(obj,name);if(!p)return null;
  const box=new THREE.Box3().setFromObject(obj),c=box.getCenter(new THREE.Vector3());
  const dir=p.clone().sub(c);dir.y=Math.max(dir.y,0);dir.normalize();dir.y+=0.9;dir.normalize();
  return{p,dir};
}
function anWireCurve(A,B){
  const dist=A.p.distanceTo(B.p),mid=A.p.clone().lerp(B.p,0.5);mid.y=Math.max(A.p.y,B.p.y)+1.0+dist*0.09;
  return new THREE.CatmullRomCurve3([A.p,A.p.clone().addScaledVector(A.dir,0.8),mid,B.p.clone().addScaledVector(B.dir,0.8),B.p]);
}
function anRigRebuildWires(){
  const rig=anRig,P=rig.P,swap=P.swapDut?P.swapDut(rig.st):false;
  rig.pivot.rotation.y=swap?Math.PI:0;rig.group.updateMatrixWorld(true);
  while(rig.wireGroup.children.length)rig.wireGroup.remove(rig.wireGroup.children[0]);
  const hidden=P.hideWires?P.hideWires(rig.st):[];
  rig.wires=(P.wiresFor?P.wiresFor(rig.st):P.wires).map(([a,b,col],i)=>{
    if(hidden.indexOf(i)>=0)return null;
    const A=anRigKeyWorld(a,swap),B=anRigKeyWorld(b,swap);if(!A||!B)return null;
    const curve=anWireCurve(A,B);
    const tube=new THREE.Mesh(new THREE.TubeGeometry(curve,60,0.075,8,false),wireMat(col));
    tube.userData.part='Соединительный провод';rig.wireGroup.add(tube);
    [A,B].forEach(E=>{const f=mCyl(0.11,0.11,0.35,ensureM3D().metals.tin,12);f.position.copy(E.p).addScaledVector(E.dir,0.17);f.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),E.dir);rig.wireGroup.add(f);});
    return curve;
  });
  // multimeter probes
  while(rig.probeGroup.children.length)rig.probeGroup.remove(rig.probeGroup.children[0]);
  const pr=P.probes.find(p=>p.id===rig.probe)||P.probes[0],dmm=rig.objs.dmm;
  [[pr.a,'jackV',W_RED],[pr.b,'jackCom',0x111111]].forEach(([target,jack,col])=>{
    const T=anRigKeyWorld(target,swap),J=anAnchorWorld(dmm,jack);if(!T||!J)return;
    const tip=T.p.clone().addScaledVector(T.dir,0.25),pdir=T.dir.clone().add(new THREE.Vector3(0,0.5,0)).normalize();
    const back=tip.clone().addScaledVector(pdir,1.25);
    const mid=J.clone().lerp(back,0.5);mid.y=Math.max(J.y,back.y)+1.2;
    const curve=new THREE.CatmullRomCurve3([J,J.clone().add(new THREE.Vector3(0,0.8,0)),mid,back.clone().addScaledVector(pdir,0.9),back]);
    rig.probeGroup.add(new THREE.Mesh(new THREE.TubeGeometry(curve,60,0.05,6,false),wireMat(col)));
    const pen=mCyl(0.1,0.08,1.0,wireMat(col),14);pen.position.copy(tip).addScaledVector(pdir,0.75);pen.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),pdir);rig.probeGroup.add(pen);
    const needle=mCyl(0.025,0.01,0.3,ensureM3D().metals.steel,8);needle.position.copy(tip).addScaledVector(pdir,0.14);needle.quaternion.copy(pen.quaternion);rig.probeGroup.add(needle);
  });
}
function anRigFlows(){
  const rig=anRig;if(!rig||!rig.r)return;
  const P=rig.P,swap=P.swapDut?P.swapDut(rig.st):false;
  (P.flowsFor?P.flowsFor(rig.st):(P.flows||[])).forEach(f=>{
    const I=rig.r[f.key]||0;if(!(I>0))return;
    let pts=[];
    for(const seg of f.seq){
      const rev=seg[0]==='-',name=rev?seg.slice(1):seg;let s=[];
      if(/^w\d+$/.test(name)){const c=rig.wires[+name.slice(1)];if(!c)continue;s=c.getPoints(40);}
      else{
        const obj=name==='coil'?rig.objs.dut:rig.objs[name];if(!obj)continue;
        let p=name==='coil'?obj.userData.paths.coil:obj.userData.path;if(!p)continue;
        s=p.map(v=>obj.localToWorld(v.clone()));if(name==='dut'&&swap)s.reverse();
      }
      if(rev)s=s.slice().reverse();pts=pts.concat(s);
    }
    anAddFlow(pts,I,0.075);
  });
}
function anPracticeAction(id,phase){
  const rig=anRig;if(!rig)return;
  rig.P.onAction(rig.st,id,phase,rig.h,rig);
  anRigRefresh(true);
}
function anRigFx(){
  const rig=anRig;
  if(rig.arcAt){const w=anRigKeyWorld(rig.arcAt);rig.objs.dut.userData.setState({arc:true});if(w)createHazardSparkBurst(w.p,24);rig.arcAt=null;}
  if(rig.sparkAt){const w=anRigKeyWorld(rig.sparkAt);if(w)createHazardSparkBurst(w.p,46);rig.sparkAt=null;}
}
function anRigRefresh(full){
  const rig=anRig;if(!rig)return;
  const P=rig.P,r=P.solve(rig.st);rig.r=r;
  if(r.dut)rig.objs.dut.userData.setState(r.dut);
  ['load','sb1','sb2','aux'].forEach(k=>{if(r[k]&&rig.objs[k])rig.objs[k].userData.setState(r[k]);});
  if(full)anRigRebuildWires();
  anRigFx();
  const FL=P.flowsFor?P.flowsFor(rig.st):(P.flows||[]);
  const sig=FL.map(f=>(r[f.key]||0)>0?1:0).join('')+'|'+anFlowDir+'|'+(full?Math.random():'');
  if(sig!==anFlowSig){anFlowSig=sig;anClearFlows();anRigFlows();}
  else anFlows.forEach((f,i)=>{const key=(FL.filter(x=>(r[x.key]||0)>0)[i]||{}).key;if(key)f.speed=Math.min(2.6,0.35+Math.log10(1+(r[key]||0)*40)*0.75);});
  // readings
  const pr=P.probes.find(p=>p.id===rig.probe)||P.probes[0];
  const V=(r.V&&r.V[pr.id])||0;
  rig.objs.dmm.userData.setReading(pDmm(V),'V',P.source.kind==='mains'?'AC':'DC');
  rig.h['seen'+pr.id.charAt(0).toUpperCase()+pr.id.slice(1)]=true;
  // tasks (sequential)
  let newly=false;
  P.tasks.forEach((t,i)=>{if(!rig.done[i]&&(i===0||rig.done[i-1])&&t.check(rig.st,rig.h,rig)){rig.done[i]=true;newly=true;}});
  if(newly&&rig.done.every(Boolean)&&!rig.complete){rig.complete=true;setTimeout(()=>toast('🎉 Опыт пройден! Теперь ты знаешь, как это работает в цепи'),300);}
  anRenderPracticeUI(full||newly);
}
function anSetProbe(id){if(!anRig)return;anRig.probe=id;anRigRefresh(true);}
function anAnswerPredict(i){if(!anRig||anRig.answer!==null)return;anRig.answer=i;anRenderPracticeUI(true);}
function anResetPractice(){if(!anRig)return;const P=anRig.P;anRig.st=P.init();anRig.h={};anRig.done=P.tasks.map(()=>false);anRig.complete=false;anRig.statusKey='';anRigRefresh(true);}
function anHoldStart(e,id){e.preventDefault();anPracticeAction(id,'down');const up=()=>{window.removeEventListener('pointerup',up);anPracticeAction(id,'up');};window.addEventListener('pointerup',up);}
function anRenderPracticeUI(full){
  const rig=anRig;if(!rig)return;
  const P=rig.P,r=rig.r,pr=P.probes.find(p=>p.id===rig.probe)||P.probes[0];
  const V=(r.V&&r.V[pr.id])||0;
  const ro=$('anPrReadout');
  if(ro)ro.innerHTML=`<div class="an-pr-ro-label">${pr.label}</div><div class="an-pr-ro-val">${pFmtV(V)} · ${pFmtI(r.I||0)} · ${r.loadText||''}</div>`;
  const st=P.status?P.status(rig.st,r):null,sk=st?st.t+st.d:'';
  const se=$('anPrStatus');
  if(se&&sk!==rig.statusKey){rig.statusKey=sk;se.innerHTML=st?`<div class="an-pr-status-card"><b>${st.t}</b><div>${st.d}</div></div>`:'';se.classList.remove('pop');void se.offsetWidth;se.classList.add('pop');}
  if(!full)return;
  const pb=$('anPrProbes');
  if(pb)pb.innerHTML=`<span class="an-pr-probes-lbl">Мультиметр</span>`+P.probes.map(p=>`<button class="an-pr-pill ${p.id===rig.probe?'active':''}" onclick="anSetProbe('${p.id}')">${p.label}</button>`).join('');
  const co=$('anPrCallouts');
  if(co)co.innerHTML=(P.callouts||[]).map((c,i)=>`<div class="an-pr-callout" data-i="${i}">${c.text}</div>`).join('');
  const bar=$('anPrBar');if(!bar)return;
  const tasks=P.tasks.map((t,i)=>`<li class="an-pr-task ${rig.done[i]?'done':''} ${!rig.done[i]&&(i===0||rig.done[i-1])?'cur':''}"><i>${rig.done[i]?'✓':i+1}</i><span>${t.text}</span></li>`).join('');
  const pd=P.predict;let pred='';
  if(pd){
    if(rig.answer===null)pred=`<div class="an-pr-sec"><div class="an-pr-sec-t">🤔 Предскажи</div><div class="an-pr-q">${pd.q}</div><div class="an-pr-opts">${pd.options.map((o,i)=>`<button class="an-pr-opt" onclick="anAnswerPredict(${i})">${o}</button>`).join('')}</div></div>`;
    else{const ok=rig.answer===pd.correct;pred=`<div class="an-pr-sec"><div class="an-pr-sec-t">🤔 Предскажи</div><div class="an-pr-q ${ok?'ok':'bad'}">${ok?'✅ Верно!':'❌ Не совсем. Правильно: «'+pd.options[pd.correct]+'»'}</div><div class="an-pr-why">${pd.explain}</div></div>`;}
  }
  const acts=(P.actions||[]).map(a=>{
    const cls='an-pr-act'+(a.danger?' danger':'')+(a.green?' green':'')+(a.toggle&&anActOn(a.id)?' on':'');
    return a.hold?`<button class="${cls}" onpointerdown="anHoldStart(event,'${a.id}')" title="Зажми и держи">${a.label}</button>`
                 :`<button class="${cls}" onclick="anPracticeAction('${a.id}','down')">${a.label}</button>`;
  }).join('');
  const nDone=rig.done.filter(Boolean).length;
  bar.innerHTML=`<div class="an-pr-sec"><div class="an-pr-sec-t">🎛 Управление <small>или кликай по детали прямо в 3D</small></div><div class="an-pr-acts">${acts}</div></div>
    <div class="an-pr-sec"><div class="an-pr-sec-t">✋ Твой ход <small>${nDone} / ${P.tasks.length}</small><button class="an-pr-reset" title="Начать опыт заново" onclick="anResetPractice()">↺ заново</button></div><ol class="an-pr-tasks">${tasks}</ol>${rig.complete?'<div class="an-pr-done">🎉 Опыт пройден!</div>':''}</div>
    ${pred}`;
}
function anActOn(id){const s=anRig&&anRig.st;if(!s)return false;return(id==='nohold'&&s.noHold)||(id==='half'&&s.half)||(id==='stall'&&s.stalled);}

/* ---------- callouts (leader lines) ---------- */
function toScreenCoord(v,cam,w,h){const p=v.clone().project(cam);return{x:(p.x*0.5+0.5)*w,y:(-p.y*0.5+0.5)*h,visible:p.z<1&&p.z>-1};}
function updateCalloutPositions(){
  const svg=$('anCalloutSvg'),vp=$('anViewport');if(!svg||!vp||!anCamera)return;
  const w=vp.clientWidth||1000,h=vp.clientHeight||600,vr=vp.getBoundingClientRect();
  let out='';
  const line=(x1,y1,x2,y2,col)=>`<polyline points="${x1},${y1} ${(x1+x2)/2},${y1} ${x2},${y2}" stroke="${col}" stroke-width="1.6" fill="none" opacity="0.9"/><circle cx="${x2}" cy="${y2}" r="3.5" fill="${col}"/><circle cx="${x2}" cy="${y2}" r="8" stroke="${col}" stroke-width="1.2" fill="none" opacity="0.6"><animate attributeName="r" values="5;11;5" dur="2s" repeatCount="indefinite"/></circle>`;
  if(anRig){
    const cards=document.querySelectorAll('#anPrCallouts .an-pr-callout');
    (anRig.P.callouts||[]).forEach((c,i)=>{
      const card=cards[i];if(!card)return;
      const k=anRigKeyWorld(c.at);if(!k){card.style.display='none';return;}
      const p=toScreenCoord(k.p,anCamera,w,h);if(!p.visible){card.style.display='none';return;}
      card.style.display='';
      const cw=card.offsetWidth||220,ch=card.offsetHeight||60;
      let cx=p.x-cw-60;if(cx<10)cx=p.x+60;
      let cy=p.y+(i===0?-ch-36:36);
      cx=Math.max(10,Math.min(w-cw-10,cx));cy=Math.max(10,Math.min(h-ch-10,cy));
      card.style.left=cx+'px';card.style.top=cy+'px';
      const ax=cx+cw/2<p.x?cx+cw:cx;out+=line(ax,cy+ch/2,p.x,p.y,'#67e8f9');
    });
    svg.innerHTML=document.querySelector('.an-page.hide-hints')?'':out;return;
  }
  const data=ANATOMY_DATA[anCurrentType],detail=data&&data.details?data.details[anCurrentDetailIdx]:null;
  if(!detail||!anActiveModel){svg.innerHTML='';return;}
  const p=toScreenCoord(anDetailPoint(detail),anCamera,w,h);
  const card=$('activeDetailCard');
  if(!p.visible||!card){svg.innerHTML='';return;}
  const r=card.getBoundingClientRect();
  if(!r.width||document.querySelector('.an-page.side-collapsed')){svg.innerHTML=`<circle cx="${p.x}" cy="${p.y}" r="4" fill="#38bdf8"/><circle cx="${p.x}" cy="${p.y}" r="10" stroke="#38bdf8" stroke-width="1.4" fill="none"><animate attributeName="r" values="6;13;6" dur="2s" repeatCount="indefinite"/></circle>`;return;}
  const y0=Math.max(20,Math.min(h-20,r.top-vr.top+40));
  svg.innerHTML=line(Math.min(w,r.left-vr.left),y0,p.x,p.y,'#38bdf8');
}

/* ---------- main loop ---------- */
function animateAnatomy(now){
  requestAnimationFrame(animateAnatomy);
  if(!anReady)return;
  const page=$('page-anatomy3d');if(page&&!page.classList.contains('active'))return;
  now=now||performance.now();
  const dt=Math.min(0.05,Math.max(0.001,(now-(anLastT||now))/1000));anLastT=now;anTime+=dt;
  if(anCamGoal){
    const k=1-Math.exp(-dt*4.5);
    anCamera.position.lerp(anCamGoal,k);if(anControls)anControls.target.lerp(anLookGoal,k);
    if(anCamera.position.distanceTo(anCamGoal)<0.02){anCamGoal=null;anLookGoal=null;}
  }
  if(anControls)anControls.update();
  // in practice mode shift the picture up so the bench is not hidden behind the task bar
  if(anCamera.view&&anCamera.view.enabled)anCamera.clearViewOffset();
  if(anActiveModel)anActiveModel.userData.tick(dt,anTime);
  if(anRig){
    for(const k in anRig.objs)if(anRig.objs[k]!==anActiveModel)anRig.objs[k].userData.tick(dt,anTime);
    if(anRig.P.tick&&anRig.P.tick(anRig.st,dt,anRig.h,anRig))anRigRefresh(false);
  }
  const tmp=animateAnatomy.v||(animateAnatomy.v=new THREE.Vector3());
  anFlows.forEach(f=>{
    const du=(anFlowDir==='electrons'?-1:1)*f.speed*dt/f.poly.len*2.2;
    f.meshes.forEach(m=>{m.userData.u=(m.userData.u+du+1)%1;anPolyAt(f.poly,m.userData.u,m.position);});
  });
  for(let i=anHazardParticlesGroup.children.length-1;i>=0;i--){
    const p=anHazardParticlesGroup.children[i],u=p.userData;
    u.v.y-=9.8*dt;p.position.addScaledVector(u.v,dt);u.life-=dt;p.material.opacity=Math.max(0,u.life*1.6);
    if(u.life<=0){anHazardParticlesGroup.remove(p);p.material.dispose();}
  }
  updateCalloutPositions();
  anRenderer.render(anScene,anCamera);
}
"""
