# -*- coding: utf-8 -*-
"""
Simulation engine (MNA DC & Time-Domain AC), ground fault protection,
SPICE/JSON/PDF export for EnergoLab.
"""

SIM_JS = r"""
/* ================= SIMULATION: DC ================= */
function solveLin(A,b){
  const n=b.length;if(!n)return[];const M=A.map((r,i)=>[...r,b[i]]);
  for(let col=0;col<n;col++){let p=col;for(let r=col+1;r<n;r++)if(Math.abs(M[r][col])>Math.abs(M[p][col]))p=r;
    [M[col],M[p]]=[M[p],M[col]];if(Math.abs(M[col][col])<1e-14)continue;
    for(let r=col+1;r<n;r++){const f=M[r][col]/M[col][col];if(!f)continue;for(let cc=col;cc<=n;cc++)M[r][cc]-=f*M[col][cc];}}
  const x=new Array(n).fill(0);
  for(let r=n-1;r>=0;r--){let s=M[r][n];for(let cc=r+1;cc<n;cc++)s-=M[r][cc]*x[cc];x[r]=Math.abs(M[r][r])<1e-14?0:s/M[r][r];}
  return x;
}

function analyzeDC(relayOn,diodeOn){
  const parent={},K=(c,t)=>c+'#'+t;
  function find(k){if(!(k in parent))parent[k]=k;let r=k;while(parent[r]!==r)r=parent[r];let cur=k;while(parent[cur]!==r){const nx=parent[cur];parent[cur]=r;cur=nx;}return r;}
  function uni(a,b){a=find(a);b=find(b);if(a!==b)parent[a]=b;}
  
  state.comps.forEach(c=>DEFS[c.type].terms.forEach((_,i)=>find(K(c.id,i))));
  state.wires.forEach(w=>uni(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));
  
  // Unify all ground and PE bus pins to common Earth potential
  const groundComps=state.comps.filter(c=>c.type==='ground'||c.type==='pe_bus');
  if(groundComps.length>0){
    const g0=groundComps[0];
    groundComps.forEach(g=>{
      uni(K(g0.id,0),K(g.id,0));
      if(g.type==='pe_bus'){
        uni(K(g.id,0),K(g.id,1));
        uni(K(g.id,1),K(g.id,2));
      }
    });
  }
  // mains input (TN-C-S): its PE terminal is bonded to the earth electrodes
  const mainsComps=state.comps.filter(c=>c.type==='mains'||c.type==='mains3');
  mainsComps.forEach(mc=>{if(groundComps.length)uni(K(mc.id,mc.type==='mains3'?4:2),K(groundComps[0].id,0));});

  const resistors=[],batteries=[],openList=[];
  const RR=(c,kind,r)=>resistors.push({id:c.id,kind,a:K(c.id,0),b:K(c.id,1),R:Math.max(1e-3,r)});
  
  state.comps.forEach(c=>{
    const sw=closed=>{if(closed)uni(K(c.id,0),K(c.id,1));else openList.push({id:c.id,label:c.label,kind:c.type});};
    switch(c.type){
      case 'battery':batteries.push({id:c.id,label:c.label,kn:K(c.id,0),kp:K(c.id,1),E:+c.props.V||12,r:0.08});break;
      case 'mains':batteries.push({id:c.id,label:c.label,kn:K(c.id,1),kp:K(c.id,0),E:230,r:0.08,mains:true});
        resistors.push({id:c.id,kind:'pen',a:K(c.id,2),b:K(c.id,1),R:0.01});break;
      case 'rcd':if(c.on&&!c.tripped){resistors.push({id:c.id,kind:'rcdL',a:K(c.id,0),b:K(c.id,2),R:0.005});resistors.push({id:c.id,kind:'rcdN',a:K(c.id,1),b:K(c.id,3),R:0.005});}
        else openList.push({id:c.id,label:c.label,kind:'rcd'});break;
      case 'thermal':resistors.push({id:c.id,kind:'thermal',a:K(c.id,0),b:K(c.id,1),R:0.005});
        if(!c.tripped)uni(K(c.id,2),K(c.id,3));else openList.push({id:c.id,label:c.label,kind:'thermalnc'});break;
      case 'socket':resistors.push({id:c.id,kind:'socket',a:K(c.id,0),b:K(c.id,1),R:Math.max(1,+c.props.R||529)});
        if(c.props.fault)resistors.push({id:c.id,kind:'fault',a:K(c.id,0),b:K(c.id,2),R:1});break;
      case 'wallswitch':sw(c.on);break;
      case 'switch2':uni(K(c.id,0),K(c.id,c.on?2:1));break;
      case 'button_nc':sw(!c.on);break;
      case 'wago':uni(K(c.id,0),K(c.id,1));uni(K(c.id,1),K(c.id,2));break;
      case 'meter':resistors.push({id:c.id,kind:'meter',a:K(c.id,0),b:K(c.id,1),R:0.005});break;
      case 'human':resistors.push({id:c.id,kind:'human',a:K(c.id,0),b:K(c.id,1),R:1000});break;
      case 'lamp':RR(c,'lamp',+c.props.R||24);break;
      case 'resistor':RR(c,'resistor',+c.props.R||100);break;
      case 'motor':RR(c,'motor',+c.props.R||8);break;
      case 'ammeter':RR(c,'ammeter',0.01);break;
      case 'voltmeter':RR(c,'voltmeter',100000);break;
      case 'relay':resistors.push({id:c.id,kind:'coil',a:K(c.id,0),b:K(c.id,1),R:120});
        if(relayOn[c.id])uni(K(c.id,2),K(c.id,3));else openList.push({id:c.id,label:c.label,kind:'relaycontact'});break;
      case 'contactor':{const U=+c.props.U||230;resistors.push({id:c.id,kind:'coil',a:K(c.id,0),b:K(c.id,1),R:Math.max(1,U*U/8)});
        if(relayOn[c.id]){uni(K(c.id,2),K(c.id,3));uni(K(c.id,4),K(c.id,5));uni(K(c.id,6),K(c.id,7));uni(K(c.id,10),K(c.id,11));}else{uni(K(c.id,8),K(c.id,9));openList.push({id:c.id,label:c.label,kind:'contactorcontact'});}break;}
      case 'switch':sw(c.on);break;
      case 'button':sw(c.on);break;
      case 'breaker':if(c.on&&!c.tripped)resistors.push({id:c.id,kind:'breaker',a:K(c.id,0),b:K(c.id,1),R:0.005});else openList.push({id:c.id,label:c.label,kind:'breaker'});break;
      case 'fuse':if(!c.blown)RR(c,'fuse',0.005);else openList.push({id:c.id,label:c.label,kind:'fuse'});break;
      case 'diode':case 'led':if(c.blown){openList.push({id:c.id,label:c.label,kind:'ledblown'});break;}if(diodeOn[c.id])resistors.push({id:c.id,kind:c.type,a:K(c.id,0),b:K(c.id,1),R:0.8});
        else openList.push({id:c.id,label:c.label,kind:c.type});break;
      case 'capacitor':openList.push({id:c.id,label:c.label,kind:'capacitor'});break;
      case 'inductor':resistors.push({id:c.id,kind:'resistor',a:K(c.id,0),b:K(c.id,1),R:0.05});break;
      case 'scope':resistors.push({id:c.id,kind:'voltmeter',a:K(c.id,0),b:K(c.id,1),R:1000000});break;
      case 'ground':case 'pe_bus':break;
    }
  });

  const keys=[...new Set([...batteries.flatMap(b=>[b.kn,b.kp]),...resistors.flatMap(r=>[r.a,r.b])].map(find))];
  if(!keys.length)return null;

  // Choose 0V Reference Node: prioritize PE Ground, then battery negative
  let gi=0;
  if(groundComps.length>0){
    const gKey=find(K(groundComps[0].id,0));
    const idxG=keys.indexOf(gKey);
    if(idxG>=0)gi=idxG;
  }else if(batteries.length){
    const k=keys.indexOf(find(batteries[0].kn));
    if(k>=0)gi=k;
  }

  const sIdx={};let m=0;keys.forEach((k,i)=>{sIdx[k]=i===gi?-1:m++;});
  const G=[],I=[];for(let i=0;i<m;i++){G.push(new Array(m).fill(0));I.push(0);}
  const node=k=>sIdx[find(k)];
  const addG=(k1,k2,g)=>{const i=node(k1),j=node(k2);if(i>=0)G[i][i]+=g;if(j>=0)G[j][j]+=g;if(i>=0&&j>=0){G[i][j]-=g;G[j][i]-=g;}};
  
  resistors.forEach(r=>addG(r.a,r.b,1/r.R));
  batteries.forEach(b=>{
    const g=1/b.r;addG(b.kn,b.kp,g);
    const src=g*b.E,i=node(b.kp),j=node(b.kn);
    if(i>=0)I[i]+=src;if(j>=0)I[j]-=src;
  });
  for(let i=0;i<m;i++)G[i][i]+=1e-9;
  
  const x=solveLin(G,I);
  const Vof=k=>{const i=node(k);return i<0?0:(x[i]||0);};
  const elemRes=resistors.map(r=>{const va=Vof(r.a),vb=Vof(r.b),cur=(va-vb)/r.R;return{...r,current:cur,voltage:va-vb};});
  const battRes=batteries.map(b=>{const vp=Vof(b.kp),vn=Vof(b.kn);return{...b,kind:'dc',current:(b.E-(vp-vn))/b.r,peak:Math.abs((b.E-(vp-vn))/b.r)};});
  const short=batteries.length&&battRes.some(b=>Math.abs(b.current)>b.E/(b.r*3));

  // Check PE current & fault
  const peFault=new Set();let peCurrent=0;
  if(groundComps.length>0){
    const gRoot=find(K(groundComps[0].id,0));
    elemRes.forEach(e=>{
      if(find(e.a)===gRoot)peCurrent+=Math.abs(e.current);
      if(find(e.b)===gRoot)peCurrent+=Math.abs(e.current);
    });
    battRes.forEach(b=>{
      const bObj=batteries.find(x=>x.id===b.id);
      if(find(bObj.kp)===gRoot&&find(bObj.kn)!==gRoot)peCurrent+=Math.abs(b.current);
    });
    if(peCurrent>0.05)groundComps.forEach(g=>peFault.add(g.id));
  }
  // with a mains input the PE current is exactly the current in the N–PE bonding link
  if(mainsComps.length){peCurrent=elemRes.filter(e=>e.kind==='pen').reduce((a,e)=>a+Math.abs(e.current),0);if(peCurrent>0.05)groundComps.forEach(g=>peFault.add(g.id));}

  const diodesInfo=state.comps.filter(c=>c.type==='diode'||c.type==='led').map(c=>{
    const e=elemRes.find(e=>e.id===c.id);
    return{id:c.id,type:c.type,on:!!diodeOn[c.id],vAK:Vof(K(c.id,0))-Vof(K(c.id,1)),current:e?e.current:0};
  });

  const liveRoots=new Set(),liveWires=new Set();
  if(!short){
    battRes.forEach(b=>{if(Math.abs(b.current)>0.01){const bb=batteries.find(x=>x.id===b.id);liveRoots.add(find(bb.kn));liveRoots.add(find(bb.kp));}});
    elemRes.forEach(e=>{if(Math.abs(e.current)>0.01){liveRoots.add(find(e.a));liveRoots.add(find(e.b));}});
    state.wires.forEach(w=>{if(liveRoots.has(find(K(w.a.c,w.a.t))))liveWires.add(w.id);});
  }

  return{elemRes,battRes,short,openList,diodesInfo,liveWires,peFault,peCurrent,scopeData:{},dynamic:false,hasAC:false};
}

/* ================= SIMULATION: TIME-DOMAIN ================= */
function simulateTD(relayOn,m3){
  m3=m3||{};
  const parent={},K=(c,t)=>c+'#'+t;
  function find(k){if(!(k in parent))parent[k]=k;let r=k;while(parent[r]!==r)r=parent[r];let cur=k;while(parent[cur]!==r){const nx=parent[cur];parent[cur]=r;cur=nx;}return r;}
  function uni(a,b){a=find(a);b=find(b);if(a!==b)parent[a]=b;}

  state.comps.forEach(c=>DEFS[c.type].terms.forEach((_,i)=>find(K(c.id,i))));
  state.wires.forEach(w=>uni(K(w.a.c,w.a.t),K(w.b.c,w.b.t)));

  const groundComps=state.comps.filter(c=>c.type==='ground'||c.type==='pe_bus');
  if(groundComps.length>0){
    const g0=groundComps[0];
    groundComps.forEach(g=>{
      uni(K(g0.id,0),K(g.id,0));
      if(g.type==='pe_bus'){
        uni(K(g.id,0),K(g.id,1));
        uni(K(g.id,1),K(g.id,2));
      }
    });
  }
  // mains input (TN-C-S): its PE terminal is bonded to the earth electrodes
  const mainsComps=state.comps.filter(c=>c.type==='mains'||c.type==='mains3');
  mainsComps.forEach(mc=>{if(groundComps.length)uni(K(mc.id,mc.type==='mains3'?4:2),K(groundComps[0].id,0));});

  const resis=[],srcs=[],caps=[],inds=[],scopes=[],diodes=[],openList=[];
  const RR=(c,kind,r)=>resis.push({id:c.id,kind,a:K(c.id,0),b:K(c.id,1),R:Math.max(0.005,r)});

  state.comps.forEach(c=>{
    const sw=closed=>{if(closed)uni(K(c.id,0),K(c.id,1));else openList.push({id:c.id,label:c.label,kind:c.type});};
    switch(c.type){
      case 'battery':srcs.push({id:c.id,label:c.label,kind:'dc',kn:K(c.id,0),kp:K(c.id,1),E:+c.props.V||12,f:0,r:0.08});break;
      case 'acsource':srcs.push({id:c.id,label:c.label,kind:'ac',kn:K(c.id,0),kp:K(c.id,1),E:+c.props.E||12,f:+c.props.f||50,r:0.05});break;
      case 'mains':srcs.push({id:c.id,label:c.label,kind:'ac',kn:K(c.id,1),kp:K(c.id,0),E:325,f:50,r:0.08,mains:true});
        resis.push({id:c.id,kind:'pen',a:K(c.id,2),b:K(c.id,1),R:0.01});break;
      // 400/230 V: three sources in star, shifted by 120°; a lost phase is simply not there
      case 'mains3':[0,1,2].forEach(i=>{if(+c.props.lost===i+1)openList.push({id:c.id,label:c.label,kind:'phaselost'});
          else srcs.push({id:c.id,label:c.label,kind:'ac',pole:i,kn:K(c.id,3),kp:K(c.id,i),E:325,f:50,ph:-i*2*Math.PI/3,r:0.08,mains:true});});
        resis.push({id:c.id,kind:'pen',a:K(c.id,4),b:K(c.id,3),R:0.01});break;
      case 'breaker3':if(c.on&&!c.tripped)[0,1,2].forEach(i=>resis.push({id:c.id,kind:'breaker3',pole:i,a:K(c.id,i),b:K(c.id,3+i),R:0.005}));
        else openList.push({id:c.id,label:c.label,kind:'breaker'});break;
      case 'thermal3':[0,1,2].forEach(i=>resis.push({id:c.id,kind:'thermal3',pole:i,a:K(c.id,i),b:K(c.id,3+i),R:0.005}));
        if(!c.tripped)uni(K(c.id,6),K(c.id,7));else openList.push({id:c.id,label:c.label,kind:'thermalnc'});break;
      case 'motor3':{
        if(c.props.conn==='Y'){uni(K(c.id,3),K(c.id,4));uni(K(c.id,4),K(c.id,5));}
        else if(c.props.conn==='D'){uni(K(c.id,0),K(c.id,5));uni(K(c.id,1),K(c.id,3));uni(K(c.id,2),K(c.id,4));}
        if(c.blown){openList.push({id:c.id,label:c.label,kind:'motor3burnt'});break;}
        const Z=motor3Rated(c).Z*(m3[c.id]?m3[c.id].mult:1);
        [0,1,2].forEach(i=>resis.push({id:c.id,kind:'winding',pole:i,a:K(c.id,i),b:K(c.id,3+i),R:Z}));
        if(c.props.fault)resis.push({id:c.id,kind:'fault',a:K(c.id,0),b:K(c.id,6),R:1});break;}
      case 'rcd':if(c.on&&!c.tripped){resis.push({id:c.id,kind:'rcdL',a:K(c.id,0),b:K(c.id,2),R:0.005});resis.push({id:c.id,kind:'rcdN',a:K(c.id,1),b:K(c.id,3),R:0.005});}
        else openList.push({id:c.id,label:c.label,kind:'rcd'});break;
      case 'thermal':resis.push({id:c.id,kind:'thermal',a:K(c.id,0),b:K(c.id,1),R:0.005});
        if(!c.tripped)uni(K(c.id,2),K(c.id,3));else openList.push({id:c.id,label:c.label,kind:'thermalnc'});break;
      case 'socket':resis.push({id:c.id,kind:'socket',a:K(c.id,0),b:K(c.id,1),R:Math.max(1,+c.props.R||529)});
        if(c.props.fault)resis.push({id:c.id,kind:'fault',a:K(c.id,0),b:K(c.id,2),R:1});break;
      case 'wallswitch':sw(c.on);break;
      case 'switch2':uni(K(c.id,0),K(c.id,c.on?2:1));break;
      case 'button_nc':sw(!c.on);break;
      case 'wago':uni(K(c.id,0),K(c.id,1));uni(K(c.id,1),K(c.id,2));break;
      case 'meter':resis.push({id:c.id,kind:'meter',a:K(c.id,0),b:K(c.id,1),R:0.005});break;
      case 'human':resis.push({id:c.id,kind:'human',a:K(c.id,0),b:K(c.id,1),R:1000});break;
      case 'lamp':RR(c,'lamp',+c.props.R||24);break;
      case 'resistor':RR(c,'resistor',+c.props.R||100);break;
      case 'motor':RR(c,'motor',+c.props.R||8);break;
      case 'ammeter':RR(c,'ammeter',0.01);break;
      case 'voltmeter':RR(c,'voltmeter',100000);break;
      case 'scope':scopes.push({id:c.id,a:K(c.id,0),b:K(c.id,1)});break;
      case 'relay':resis.push({id:c.id,kind:'coil',a:K(c.id,0),b:K(c.id,1),R:120});
        if(relayOn[c.id])uni(K(c.id,2),K(c.id,3));else openList.push({id:c.id,label:c.label,kind:'relaycontact'});break;
      case 'contactor':{const U=+c.props.U||230;resis.push({id:c.id,kind:'coil',a:K(c.id,0),b:K(c.id,1),R:Math.max(1,U*U/8)});
        if(relayOn[c.id]){uni(K(c.id,2),K(c.id,3));uni(K(c.id,4),K(c.id,5));uni(K(c.id,6),K(c.id,7));uni(K(c.id,10),K(c.id,11));}else{uni(K(c.id,8),K(c.id,9));openList.push({id:c.id,label:c.label,kind:'contactorcontact'});}break;}
      case 'switch':sw(c.on);break;
      case 'button':sw(c.on);break;
      case 'breaker':if(c.on&&!c.tripped)resis.push({id:c.id,kind:'breaker',a:K(c.id,0),b:K(c.id,1),R:0.005});else openList.push({id:c.id,label:c.label,kind:'breaker'});break;
      case 'fuse':if(!c.blown)RR(c,'fuse',0.005);else openList.push({id:c.id,label:c.label,kind:'fuse'});break;
      case 'diode':case 'led':if(c.blown){openList.push({id:c.id,label:c.label,kind:'ledblown'});break;}diodes.push({id:c.id,type:c.type,a:K(c.id,0),b:K(c.id,1)});break;
      case 'capacitor':caps.push({id:c.id,a:K(c.id,0),b:K(c.id,1),C:(+c.props.C||100)*1e-6});break;
      case 'inductor':inds.push({id:c.id,a:K(c.id,0),b:K(c.id,1),L:(+c.props.L||100)*1e-3});break;
      case 'ground':case 'pe_bus':break;
    }
  });

  if(!srcs.length)return {noSource:true};
  const hasAC=srcs.some(s=>s.kind==='ac');
  const fUsed=hasAC?srcs.filter(s=>s.kind==='ac').reduce((mx,s)=>Math.max(mx,s.f),10):0;
  const usedKeys=[...new Set([...srcs.flatMap(s=>[s.kn,s.kp]),...resis.flatMap(r=>[r.a,r.b]),...caps.flatMap(x=>[x.a,x.b]),...inds.flatMap(x=>[x.a,x.b]),...scopes.flatMap(x=>[x.a,x.b]),...diodes.flatMap(x=>[x.a,x.b])].map(find))];
  if(!usedKeys.length)return {noSource:true};

  let gi=0;
  if(groundComps.length>0){
    const gKey=find(K(groundComps[0].id,0));
    const idxG=usedKeys.indexOf(gKey);
    if(idxG>=0)gi=idxG;
  }else{
    const kk=usedKeys.indexOf(find(srcs[0].kn));if(kk>=0)gi=kk;
  }

  const sIdx={};let m=0;usedKeys.forEach((k,i)=>{sIdx[k]=i===gi?-1:m++;});
  const nIdx={};const idx=k=>{if(!(k in nIdx))nIdx[k]=sIdx[find(k)];return nIdx[k];};
  const Rload=resis.filter(r=>r.R>0.05&&r.R<10000).map(r=>r.R);
  const Rmin=Rload.length?Math.max(0.5,Math.min(...Rload)):10;

  let dt,tEnd,recFrom;
  if(hasAC){
    const T=1/fUsed;dt=T/240;
    if(caps.length)dt=Math.min(dt,Math.min(...caps.map(x=>x.C))*Rmin/40);
    if(inds.length)dt=Math.min(dt,Math.min(...inds.map(x=>x.L))/Rmin/40);
    dt=Math.min(Math.max(dt,1e-6),5e-4);
    tEnd=10*T;recFrom=8*T;
    if(!caps.length&&!inds.length&&srcs.some(s=>s.ph!==undefined)){tEnd=2*T;recFrom=0;} // nothing to settle
  }else{
    const Cmax=caps.length?Math.max(...caps.map(x=>x.C)):0;
    const Lmax=inds.length?Math.max(...inds.map(x=>x.L)):0;
    const tau=Math.max(Cmax*Rmin,Lmax/Rmin,5e-5);
    dt=Math.max(Math.min(tau/80,1e-3),1e-6);
    tEnd=Math.min(8*tau,2);recFrom=Math.max(0,tEnd-1.5*tau);
  }

  const steps=Math.min(60000,Math.ceil(tEnd/dt));
  const decim=Math.max(1,Math.ceil(steps/1500));
  const capV=caps.map(()=>0),indI=inds.map(()=>0),dState=diodes.map(()=>false);
  const scopeBuf=scopes.map(()=>[]);
  const acc=resis.map(()=>({s:0,n:0,re:0,im:0})),dacc=diodes.map(()=>({s:0,n:0})),sacc=srcs.map(()=>({s:0,n:0,peak:0}));
  const Gc=caps.map(x=>x.C/dt),Gl=inds.map(x=>dt/x.L);

  function buildSolve(t){
    const G=Array.from({length:m},()=>new Array(m).fill(0));
    const I=new Array(m).fill(0);
    const addG=(k1,k2,g)=>{const i=idx(k1),j=idx(k2);if(i>=0)G[i][i]+=g;if(j>=0)G[j][j]+=g;if(i>=0&&j>=0){G[i][j]-=g;G[j][i]-=g;}};
    const inj=(k,v)=>{const i=idx(k);if(i>=0)I[i]+=v;};
    resis.forEach(r=>addG(r.a,r.b,1/r.R));
    srcs.forEach(s=>{
      const g=1/s.r;addG(s.kn,s.kp,g);
      const e=s.kind==='ac'?s.E*Math.sin(2*Math.PI*s.f*t+(s.ph||0)):s.E;
      inj(s.kp,g*e);inj(s.kn,-g*e);
    });
    caps.forEach((c,i)=>{addG(c.a,c.b,Gc[i]);inj(c.a,Gc[i]*capV[i]);inj(c.b,-Gc[i]*capV[i]);});
    inds.forEach((l,i)=>{addG(l.a,l.b,Gl[i]);inj(l.a,-indI[i]);inj(l.b,indI[i]);});
    diodes.forEach((d,i)=>{if(dState[i])addG(d.a,d.b,1/0.8);});
    for(let i=0;i<m;i++)G[i][i]+=1e-9;
    return solveLin(G,I);
  }

  for(let s=0;s<=steps;s++){
    const t=s*dt;
    let x=buildSolve(t);
    const vk=k=>{const i=idx(k);return i<0?0:(x[i]||0);};
    for(let pass=0;pass<2;pass++){
      let flip=false;
      diodes.forEach((d,i)=>{const vAK=vk(d.a)-vk(d.b);
        if(dState[i]){if(vAK<0){dState[i]=false;flip=true;}}
        else{if(vAK>0.6){dState[i]=true;flip=true;}}});
      if(!flip)break;
      x=buildSolve(t);
    }
    caps.forEach((c,i)=>{capV[i]=vk(c.a)-vk(c.b);});
    inds.forEach((l,i)=>{indI[i]+=dt/l.L*(vk(l.a)-vk(l.b));});
    if(s%decim===0)scopes.forEach((sc,i)=>{scopeBuf[i].push(vk(sc.a)-vk(sc.b));});
    if(t>=recFrom){
      const sn=Math.sin(2*Math.PI*fUsed*t),cs=Math.cos(2*Math.PI*fUsed*t);
      resis.forEach((r,i)=>{const cur=(vk(r.a)-vk(r.b))/r.R,q=acc[i];q.s+=cur*cur;q.n++;if(r.kind==='winding'){q.re+=cur*r.R*sn;q.im+=cur*r.R*cs;}});
      diodes.forEach((d,i)=>{const cur=dState[i]?(vk(d.a)-vk(d.b))/0.8:0;dacc[i].s+=cur*cur;dacc[i].n++;});
      srcs.forEach((sr,i)=>{const e=sr.kind==='ac'?sr.E*Math.sin(2*Math.PI*sr.f*t+(sr.ph||0)):sr.E;
        const cur=(e-(vk(sr.kp)-vk(sr.kn)))/sr.r;
        sacc[i].s+=cur*cur;sacc[i].n++;sacc[i].peak=Math.max(sacc[i].peak,Math.abs(cur));});
    }
  }

  const elemRes=resis.map((r,i)=>{const I=acc[i].n?Math.sqrt(acc[i].s/acc[i].n):0;return{...r,current:I,voltage:I*r.R,re:acc[i].n?acc[i].re*Math.SQRT2/acc[i].n:0,im:acc[i].n?acc[i].im*Math.SQRT2/acc[i].n:0};});
  const battRes=srcs.map((s,i)=>({id:s.id,label:s.label,kind:s.kind,pole:s.pole,E:s.E,f:s.f,r:s.r,mains:s.mains,current:sacc[i].n?Math.sqrt(sacc[i].s/sacc[i].n):0,peak:sacc[i].peak}));
  const short=battRes.some(b=>b.peak>b.E/(b.r*3));
  const diodesInfo=diodes.map((d,i)=>({id:d.id,type:d.type,on:dState[i],rms:dacc[i].n?Math.sqrt(dacc[i].s/dacc[i].n):0,current:dacc[i].n?Math.sqrt(dacc[i].s/dacc[i].n):0}));
  const scopeData={};scopes.forEach((sc,i)=>{scopeData[sc.id]={vals:scopeBuf[i],dt:dt*decim};});

  const peFault=new Set();let peCurrent=0;
  if(groundComps.length>0){
    const gRoot=find(K(groundComps[0].id,0));
    elemRes.forEach(e=>{
      if(find(e.a)===gRoot||find(e.b)===gRoot)peCurrent+=e.current;
    });
    if(peCurrent>0.05)groundComps.forEach(g=>peFault.add(g.id));
  }
  if(mainsComps.length){peCurrent=elemRes.filter(e=>e.kind==='pen').reduce((a,e)=>a+Math.abs(e.current),0);if(peCurrent>0.05)groundComps.forEach(g=>peFault.add(g.id));}

  const liveRoots=new Set(),liveWires=new Set();
  if(!short){
    elemRes.forEach(e=>{if(e.current>0.01){liveRoots.add(find(e.a));liveRoots.add(find(e.b));}});
    battRes.forEach((b,i)=>{if(b.current>0.005){liveRoots.add(find(srcs[i].kn));liveRoots.add(find(srcs[i].kp));}});
    state.wires.forEach(w=>{if(liveRoots.has(find(K(w.a.c,w.a.t))))liveWires.add(w.id);});
  }

  return{elemRes,battRes,short,openList,diodesInfo,scopeData,liveWires,peFault,peCurrent,dynamic:true,hasAC,fUsed};
}

/* peak-to-peak swing of an oscilloscope record */
function scopeMeasure(vals){
  if(!vals||!vals.length)return null;
  let lo=Infinity,hi=-Infinity;for(const v of vals){if(v<lo)lo=v;if(v>hi)hi=v;}
  return{vpp:hi-lo,max:hi,min:lo};
}

/* ================= SIM RUNNER ================= */
const KIND_NAMES={
  switch:'выключатель',button:'кнопка',breaker:'автомат',
  relaycontact:'контакт реле (катушка обесточена)',
  contactorcontact:'контакт пускателя (катушка обесточена)',
  capacitor:'конденсатор (блокирует постоянный ток)',
  diode:'диод (закрыт)',led:'светодиод (закрыт)',fuse:'предохранитель',
  rcd:'УЗО отключено',thermalnc:'контакт 95–96 теплового реле (сработало)',wallswitch:'выключатель',
  button_nc:'кнопка СТОП нажата',ledblown:'светодиод сгорел',
  phaselost:'обрыв фазы на вводе',motor3burnt:'обмотка двигателя сгорела'
};

/* Short circuit: only the devices the fault current actually flows through can open.
   Of those in series the smallest rating goes first, so healthy lines stay on. */
function tripOnShort(res){
  const list=[];
  state.comps.forEach(c=>{
    if(!((c.type==='breaker'||c.type==='breaker3')&&c.on&&!c.tripped)&&!(c.type==='fuse'&&!c.blown))return;
    const I=Math.max(0,...res.elemRes.filter(e=>e.id===c.id).map(e=>Math.abs(e.current)));
    list.push({c,I,In:c.type==='fuse'?10:(+c.props.In||16)});
  });
  const Imax=Math.max(0,...list.map(x=>x.I)),path=list.filter(x=>x.I>=0.3*Imax&&x.I>1.45*x.In);
  if(!path.length)return[];
  const Imin=Math.min(...path.map(x=>x.In)),hit=path.filter(x=>x.In===Imin);
  return hit.map(({c,I})=>{
    if(c.type==='fuse')c.blown=true;else{c.tripped=true;c.on=false;c.tripWhy='kz';}
    const rest=list.filter(x=>!hit.includes(x)).map(x=>x.c.label);
    return{type:'warn',text:`🛡 ${c.label}: через него шёл ток КЗ ${fmt(I)} А — ${c.type==='fuse'?'вставка сгорела':'автомат отключил линию'}.${rest.length?' Не сработали: '+rest.join(', ')+'.':''}`};
  });
}

/* Protection devices act after the circuit has been solved:
   breaker (overload > 1.45·In, instant > 5·In), RCD (|I_L| − |I_N| > IΔn),
   thermal relay (> 1.2·Iset), LED burns out above 80 mA. */
function checkProtection(res,m3){
  const out=[],byId={};
  res.elemRes.forEach(e=>{(byId[e.id]=byId[e.id]||[]).push(e);});
  const cur=(id,kind)=>{const e=(byId[id]||[]).find(x=>x.kind===kind);return e?Math.abs(e.current):0;};
  // the fast/selective devices act first (thermal relay before the line breaker, RCD on leakage),
  // the line breaker is checked only if nothing else has already broken the circuit
  const isQF=c=>c.type==='breaker'||c.type==='breaker3',order=[...state.comps.filter(c=>!isQF(c)),...state.comps.filter(isQF)];
  // a fault current opens the breaker at once, the bimetal of a thermal relay has no time to bend
  const instant=state.comps.some(c=>isQF(c)&&c.on&&!c.tripped&&(byId[c.id]||[]).some(e=>Math.abs(e.current)>5*(+c.props.In||16)));
  for(const c of order){
    if(isQF(c)&&out.length)break;
    if(c.type==='breaker'&&c.on&&!c.tripped){
      const I=cur(c.id,'breaker'),In=+c.props.In||16;
      if(I>5*In){c.tripped=true;c.on=false;c.tripWhy='kz';out.push({type:'error',text:`⚡ ${c.label}: ток ${fmt(I)} А больше 5·Iн (${5*In} А) — мгновенно сработал электромагнитный расцепитель (КЗ).`});}
      else if(I>1.45*In){c.tripped=true;c.on=false;c.tripWhy='over';out.push({type:'warn',text:`🔥 ${c.label}: ток ${fmt(I)} А больше 1,45·Iн (${fmt(1.45*In)} А) — нагрелся биметалл, сработал тепловой расцепитель (перегрузка). Проверь сечение провода и нагрузку.`});}
    }
    if(c.type==='breaker3'&&c.on&&!c.tripped){
      const I=Math.max(0,...(byId[c.id]||[]).map(e=>Math.abs(e.current))),In=+c.props.In||16;
      if(I>5*In||I>1.45*In){const kz=I>5*In;c.tripped=true;c.on=false;c.tripWhy=kz?'kz':'over';out.push({type:kz?'error':'warn',text:`${kz?'⚡':'🔥'} ${c.label}: ток ${fmt(I)} А больше ${kz?'5':'1,45'}·Iн — ${kz?'сработал электромагнитный':'сработал тепловой'} расцепитель, отключились все три фазы сразу.`});}
    }
    if(c.type==='thermal3'&&!c.tripped&&!instant){
      const p=(byId[c.id]||[]).filter(e=>e.kind==='thermal3').map(e=>Math.abs(e.current)),I=Math.max(0,...p),Is=+c.props.Iset||4;
      if(I>1.2*Is){c.tripped=true;out.push({type:'warn',text:`🌡 ${c.label} (тепловое реле): ток по фазам ${p.map(fmt).join(' / ')} А, а уставка ${fmt(Is)} А. Разомкнулся контакт 95–96.`});}
    }
    if(c.type==='rcd'&&c.on&&!c.tripped){
      const d=Math.abs(cur(c.id,'rcdL')-cur(c.id,'rcdN')),lim=(+c.props.Idn||30)/1000;
      if(d>lim){c.tripped=true;c.on=false;out.push({type:'success',text:`🛡 ${c.label} (УЗО): в фазе и нуле разный ток — утечка ${d>=1?fmt(d)+' А':Math.round(d*1000)+' мА'} > ${+c.props.Idn||30} мА. УЗО отключило линию за 0,03 с.`});}
    }
    if(c.type==='thermal'&&!c.tripped){
      const I=cur(c.id,'thermal'),Is=+c.props.Iset||4;
      if(I>1.2*Is){c.tripped=true;out.push({type:'warn',text:`🌡 ${c.label} (тепловое реле): ток двигателя ${fmt(I)} А больше 1,2 × уставки (${fmt(1.2*Is)} А). Разомкнулся контакт 95–96 — катушка пускателя обесточена, двигатель остановлен.`});}
    }
    if(c.type==='led'&&!c.blown){
      const d=(res.diodesInfo||[]).find(x=>x.id===c.id),I=d?(d.rms!==undefined?d.rms:Math.abs(d.current)):0;
      if(I>0.08){c.blown=true;out.push({type:'error',text:`💥 ${c.label} сгорел: ток ${I>=1?fmt(I)+' А':Math.round(I*1000)+' мА'} при норме до 20 мА. Последовательно со светодиодом нужен резистор (R = (U − 2 В) / 0,02 А).`});}
    }
  }
  // nothing has switched an overloaded three-phase motor off: its winding burns out
  if(!out.length)out.push(...burnMotors3(res,m3));
  return out;
}

function runSim(){
  if(!state.comps.length){
    setStatus([{type:'warn',text:'⚠️ Пустая схема — добавь элементы из библиотеки слева'}]);
    $('formulaBar').innerHTML='';return;
  }
  const dynamic=state.comps.some(c=>c.type==='acsource'||c.type==='capacitor'||c.type==='inductor'||PH3_TYPES.has(c.type));
  const relayOn={},diodeOn={},m3={},wasRunning={};
  state.comps.forEach(c=>{
    // relays remember their last position: that is what makes a starter's self-hold (13–14) work
    if(c.type==='relay'||c.type==='contactor')relayOn[c.id]=!!(simOut&&simOut.relays&&simOut.relays[c.id]);
    if(c.type==='diode'||c.type==='led')diodeOn[c.id]=false;
    if(c.type==='motor3'){const p=simOut&&simOut.motor3&&simOut.motor3[c.id];wasRunning[c.id]=p&&p.dir&&p.st!=='locked'?p.dir:0;if(p)m3[c.id]=p;}
  });

  let res=null,shortEver=false,shortI=0,protection=false,peFaultEver=false;
  const tripLog=[];
  for(let it=0;it<30;it++){
    res=dynamic?simulateTD(relayOn,m3):analyzeDC(relayOn,diodeOn);
    if(!res||res.noSource)break;
    if(res.peFault&&res.peFault.size>0)peFaultEver=true;
    if(res.short){
      shortEver=true;shortI=Math.max(shortI,...res.battRes.map(b=>b.peak||Math.abs(b.current)));
      const acted=tripOnShort(res);
      if(!acted.length)break;            // nothing in the fault path can break it
      tripLog.push(...acted);protection=true;saveCircuit();continue;
    }
    let stable=true;
    // three-phase motors: slip (and so the winding impedance) follows the voltages they get
    state.comps.forEach(c=>{
      if(c.type!=='motor3'||c.blown)return;
      const m=evalMotor3(c,res,wasRunning[c.id]),old=m3[c.id];
      m3[c.id]=m;if(!old||old.st!==m.st||old.dir!==m.dir)stable=false;
    });
    res.elemRes.forEach(e=>{
      if(e.kind==='coil'){
        const cc=compById(e.id);
        // a starter coil pulls in at ≥ 70 % of its rated voltage, a small relay by current
        const on=cc&&cc.type==='contactor'?Math.abs(e.voltage)>=0.7*(+cc.props.U||230):Math.abs(e.current)>0.012;
        if(!!relayOn[e.id]!==on){relayOn[e.id]=on;stable=false;}
      }
    });
    if(!dynamic&&res.diodesInfo){
      res.diodesInfo.forEach(d=>{
        let on=diodeOn[d.id]?Math.abs(d.current)>1e-4:d.vAK>0.6;
        if(diodeOn[d.id]!==on){diodeOn[d.id]=on;stable=false;}
      });
    }
    if(!stable)continue;
    const trips=checkProtection(res,m3);
    if(trips.length){tripLog.push(...trips);protection=true;saveCircuit();continue;}
    break;
  }

  if(!res||res.noSource){
    setStatus([{type:'error',text:'⚠️ В схеме нет источника питания — добавь батарею, генератор или ввод сети'}]);
    $('formulaBar').innerHTML='';return;
  }

  const lit=new Set(),motors=new Set(),leds=new Set(),diodesActive=new Set();
  const bright={},readA={},readV={},readP={},humanI={},motorDir={};
  const mainsSrc=res.battRes.find(b=>b.mains);
  const Unet=mainsSrc?230:(res.battRes[0]?(res.battRes[0].kind==='ac'?res.battRes[0].E/Math.SQRT2:res.battRes[0].E):0);
  res.elemRes.forEach(e=>{
    const I=Math.abs(e.current);
    if(e.kind==='meter')readP[e.id]=Math.round(I*Unet);
    if(e.kind==='human')humanI[e.id]=I;
    if(e.kind==='lamp'&&I>0.015){lit.add(e.id);bright[e.id]=Math.min(1,I/0.5);}
    if(e.kind==='motor'&&I>0.02){motors.add(e.id);motorDir[e.id]=mainsSrc||e.current>=0?1:-1;} // on ~230 V swapping L and N does not reverse a motor
    if(e.kind==='ammeter')readA[e.id]=fmt(I);
    if(e.kind==='voltmeter')readV[e.id]=fmt(Math.abs(e.voltage));
  });
  res.diodesInfo.forEach(d=>{
    const I=dynamic?d.rms:Math.abs(d.current);
    if(I>(dynamic?0.004:0.005)){diodesActive.add(d.id);if(d.type==='led')leds.add(d.id);}
  });

  Object.keys(m3).forEach(id=>{const m=m3[id],c=compById(id);if(c&&!c.blown&&m.dir&&m.st!=='locked'&&m.st!=='stop'){motors.add(id);motorDir[id]=m.dir;}});
  const msgs=[...tripLog];
  const totalI=res.battRes.reduce((s,b)=>s+Math.abs(b.current),0);
  // safety warnings that matter in real installations
  Object.keys(humanI).forEach(id=>{
    const I=humanI[id];if(I<=0.005)return;
    const mA=Math.round(I*1000),hasRcd=state.comps.some(c=>c.type==='rcd'&&c.on&&!c.tripped);
    msgs.unshift({type:'error',text:`☠️ Через тело человека (${compById(id).label}) течёт ${mA} мА — ${I>0.05?'остановка сердца за секунды!':(I>0.01?'мышцы сводит, провод не отпустить!':'ощутимый удар.')} ${hasRcd?'':'Автомат такой ток не отключит (он для него в сотни раз меньше номинала) — спасает только УЗО 30 мА.'}`});
  });
  state.comps.filter(c=>(c.type==='socket'||c.type==='motor3')&&c.props.fault).forEach(c=>{
    const pt=c.type==='motor3'?6:2,peWired=state.wires.some(w=>(w.a.c===c.id&&w.a.t===pt)||(w.b.c===c.id&&w.b.t===pt));
    if(!peWired)msgs.unshift({type:'error',text:`⚠️ Пробой на корпус в ${c.label}, но контакт PE никуда не подключён: металлический корпус прибора под напряжением 230 В, а защита НЕ сработает. Подключи этот контакт PE к PE ввода.`});
  });

  if(shortEver){
    if(peFaultEver){
      msgs.push({type:'error',text:`⚡ ЗАМЫКАНИЕ НА ЗАЗЕМЛЕНИЕ (PE)! Ток утечки достиг ${shortI.toFixed(0)} А.`});
      msgs.push(protection
        ?{type:'success',text:'🛡 ЗАЩИТНОЕ ЗАЗЕМЛЕНИЕ СРАБОТАЛО: Аварийный ток отведён в землю, автомат QF мгновенно отключил линию! Корпус под безопасным потенциалом (0 В).'}
        :{type:'warn',text:'🔥 ОПАСНОСТЬ: В цепи нет автомата защиты! Добавь выключатель QF для защиты от токов на землю.'});
    }else{
      msgs.push({type:'error',text:`⚡ КОРОТКОЕ ЗАМЫКАНИЕ! Ток достиг ${shortI.toFixed(0)} А — это опасно!`});
      msgs.push(protection
        ?{type:'warn',text:'🛡 Защита сработала: автомат QF отключился / предохранитель сгорел. Устрани КЗ и сбрось защиту.'}
        :{type:'warn',text:'🔥 На пути тока КЗ НЕТ защиты! Добавь автомат QF или предохранитель FU.'});
    }
    if(!res.short&&totalI>0.008){
      const alive=[...lit,...motors].map(id=>compById(id).label);
      if(alive.length)msgs.push({type:'success',text:'✅ Исправные линии остались под напряжением, работают: '+alive.join(', ')+'.'});
    }
  }else if(totalI>0.008){
    msgs.push({type:'success',text:state.comps.some(c=>c.type==='mains3')?`✅ Цепь под напряжением. Токи фаз L1 / L2 / L3: ${phaseCurrents(res)} А`:`✅ Цепь работает! Ток источника: ${fmt(totalI)} А${res.hasAC?' (действующий)':''}`});
    phase3Messages(res,m3,msgs);
    if(res.peCurrent>0.01){
      msgs.push({type:'info',text:`🛡 Ток в контуре заземления PE: ${fmt(res.peCurrent)} А — потенциал выровнен с землёй (0 В)`});
    }
    if(lit.size)msgs.push({type:'info',text:'💡 Горят лампы: '+[...lit].map(id=>compById(id).label).join(', ')});
    if(motors.size)msgs.push({type:'info',text:'⚙️ Вращаются двигатели: '+[...motors].map(id=>compById(id).label).join(', ')});
    if(leds.size)msgs.push({type:'info',text:'🟢 Светятся светодиоды: '+[...leds].map(id=>compById(id).label).join(', ')});
    const relaysOn=Object.keys(relayOn).filter(id=>relayOn[id]).map(id=>compById(id).label);
    if(relaysOn.length)msgs.push({type:'info',text:'🧲 Сработали: '+relaysOn.join(', ')});
    Object.keys(readA).forEach(id=>{if(+readA[id]>0.004)msgs.push({type:'info',text:`📊 ${compById(id).label}: I = ${readA[id]} А`});});
    Object.keys(readV).forEach(id=>{if(+readV[id]>0.05)msgs.push({type:'info',text:`📊 ${compById(id).label}: U = ${readV[id]} В`});});
    if(res.scopeData&&Object.keys(res.scopeData).some(id=>res.scopeData[id].vals.length>10))
      msgs.push({type:'info',text:'📺 Осциллограф записал сигнал — кликни по нему в конструкторе'});
  }else if(state.comps.some(c=>c.type==='motor3'&&c.blown)&&!state.comps.some(c=>c.tripped)){
    msgs.push({type:'info',text:'🔧 Двигатель сгорел. Устрани причину, затем дважды кликни по нему, чтобы перемотать, и снова нажми «⚡ Питание».'});
  }else if(tripLog.length||state.comps.some(c=>c.tripped)){
    msgs.push({type:'info',text:'🔌 Линия отключена защитой. Устрани причину, затем взведи аппарат двойным кликом (или кнопкой в инспекторе) и снова нажми «⚡ Питание».'});
  }else{
    msgs.push({type:'error',text:'❌ ОШИБКА: цепь разомкнута — ток не течёт, схема не включилась.'});
    if(res.openList.length)msgs.push({type:'info',text:'🔓 Разомкнуты: '+res.openList.map(o=>`${o.label} (${KIND_NAMES[o.kind]||o.kind})`).join(', ')});
    msgs.push({type:'info',text:'💡 Проверь провода и выключатели (двойной клик).'});
  }

  simOut={
    lit,motors,leds,diodesOn:diodesActive,relays:{...relayOn},bright,readA,readV,readP,humanI,motorDir,trips:tripLog,
    motor3:m3,short:shortEver,protection,flowing:!res.short&&totalI>0.008,liveWires:res.liveWires,
    peFault:res.peFault||new Set(),peCurrent:res.peCurrent||0,
    scopeData:res.scopeData||{},
    scopeAny:Object.values(res.scopeData||{}).some(sd=>{const me=scopeMeasure(sd.vals,sd.dt);return me&&me.vpp>0.3;}),
    diodeFlow:res.diodesInfo.some(d=>(d.rms!==undefined?d.rms:Math.abs(d.current))>0.005)
  };
  lastRes=res;lastDynamic=dynamic;
  setStatus(msgs);
  buildFormulas(res,dynamic);
  render();
  if(currentViewMode==='3d')update3DWorkbench();
}

function buildFormulas(res,dynamic){
  const el=$('formulaBar');
  if(!res||res.short||!res.battRes.length||res.battRes.reduce((s,b)=>s+Math.abs(b.current),0)<=0.008){el.innerHTML='';return;}
  let h='<div class="formula-card"><h4>📐 Как получился результат — пошаговый расчёт</h4><ol>';
  res.battRes.forEach(b=>{
    const comp=compById(b.id);if(!comp)return;
    if(comp.type==='acsource'){
      h+=`<li>Генератор ${b.label}: амплитуда <span class="fm">E = ${b.E} В</span>, частота <span class="fm">f = ${b.f} Гц</span>.<br>Действующее напряжение: <span class="fm">U = E/√2 = ${b.E}/1.41 = ${fmt(b.E/Math.SQRT2)} В</span></li>`;
    }else{
      h+=`<li>Источник ${b.label}: <span class="fm">U = ${b.E} В</span> (Анод: отрицательный полюс, Катод: положительный полюс)</li>`;
    }
  });
  const mainSrc=res.battRes[0],comp0=compById(mainSrc.id);
  const Usrc=comp0&&comp0.type==='acsource'?mainSrc.E/Math.SQRT2:(mainSrc.E||12);
  const Itotal=Math.abs(mainSrc.current);
  if(Itotal>1e-6){
    const Req=Usrc/Itotal;
    h+=`<li>Эквивалентное сопротивление цепи: <span class="fm">R = U/I = ${fmt(Usrc)} В / ${fmt(Itotal)} А = ${fmt(Req)} Ом</span></li>`;
    h+=`<li>Ток цепи (закон Ома): <span class="fm">I = U/R = ${fmt(Usrc)} / ${fmt(Req)} = ${fmt(Itotal)} А</span></li>`;
    res.elemRes.forEach(e=>{
      if(['lamp','motor','resistor'].includes(e.kind)&&Math.abs(e.current)>0.005){
        const c=compById(e.id);if(!c)return;const I=Math.abs(e.current),R=+c.props.R||1;
        h+=`<li>${c.label} (${R} Ом): <span class="fm">U = I·R = ${fmt(I)}·${R} = ${fmt(I*R)} В</span>; <span class="fm">P = I²·R = ${fmt(I*I*R)} Вт</span></li>`;
      }
    });
    if(res.peCurrent>0.005){
      h+=`<li>Защитное заземление PE: ток через заземлитель <span class="fm">I_PE = ${fmt(res.peCurrent)} А</span>. Напряжение прикосновения на корпусе <span class="fm">U_пр = I_PE · R_з = ${fmt(res.peCurrent * 4)} В ≤ 50 В (безопасно)</span>.</li>`;
    }
    h+=`<li>Мощность источника: <span class="fm">P = U·I = ${fmt(Usrc)}·${fmt(Itotal)} = ${fmt(Usrc*Itotal)} Вт</span></li>`;
  }
  h+='</ol></div>';
  el.innerHTML=h;
}

function powerOn(){
  runSim();
  if(simOut&&!simOut.short&&(simOut.lit.size||simOut.motors.size||simOut.diodeFlow))toast('✅ Схема включилась!');
  else if(simOut&&simOut.short)toast('⚡ Короткое замыкание!');
}
function powerOff(){
  simOut=null;lastRes=null;render();$('formulaBar').innerHTML='';
  if(currentViewMode==='3d')update3DWorkbench();
  setStatus([{type:'info',text:'⏹ Питание отключено'}]);
}
"""
