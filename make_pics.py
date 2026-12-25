# -*- coding: utf-8 -*-
"""
Dev tool: renders every builder part from its own 3D model into parts_pics.py —
small WebP pictures, the points where its cables attach and the planes for live
texts (C16, 12 В, meter display, needle). Run it after changing a 3D model:

    python assemble.py && python make_pics.py && python assemble.py

Needs playwright (with Chrome installed) and Pillow. The site itself does not need it.
"""
import base64
import io
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PX = 2.4        # pixels per unit of the circuit field

ON, OFF = {'on': True}, {'on': False}


def hid(point):
    """the cable reaches this point behind the picture; numbers below 1 are shares of its width and height"""
    return {'n': point} if isinstance(point, list) and max(point) <= 1 else {'p': point, 'b': 1}


LEFT, RIGHT = 0.06, 0.95

# size: ('w'|'h', units); at: centre of the picture inside the part's box;
# terms: where the cable of each terminal ends; dirs: the side it comes from
#   u d l r  in front of the picture;  U D L R  behind it;  o  from behind over the top edge
SPEC = {
    'battery': dict(size=('w', 102), terms=['t1', 't2'], dirs='uu', planes={'label': [0, .1, 1.32]}),
    'acsource': dict(size=('w', 100), terms=[hid([LEFT, .55]), 't1'], dirs='Lu'),
    'ground': dict(size=('h', 92), at=(42.5, 45), terms=['t1'], dirs='u'),
    'pe_bus': dict(size=('w', 132), at=(70, 50), terms=[[-2.2, 0, .62], [.8, 0, .62], [2.9, 0, .62]], dirs='uuu'),
    'lamp': dict(size=('h', 112), at=(55, 28), states={'': {'lit': False}, 'on': {'lit': True}},
                 terms=[[-1.3, -2.3, .1], [1.3, -2.3, .1]], dirs='lr'),
    'motor': dict(size=('w', 112), terms=['t2', 't1'], dirs='uu', planes={'fan': {'o': [3.3, 0, 0], 'u': [0, 0, -1], 'v': [0, -1, 0]}}),
    'resistor': dict(size=('w', 98), terms=['t1', 't2'], dirs='lr'),
    'switch': dict(size=('w', 108), states={'': OFF, 'on': ON}, terms=['t1', 't2'], dirs='lr'),
    'button': dict(size=('w', 88), states={'': OFF, 'on': ON}, terms=['t1', 't2'], dirs='lr'),
    'button_nc': dict(size=('w', 88), states={'': OFF, 'on': ON}, terms=['t1', 't2'], dirs='lr'),
    'breaker': dict(size=('h', 104), states={'': OFF, 'on': ON}, terms=['t1', hid('t2')], dirs='oD',
                    planes={'label': [0, -1.1, 2.11]}),
    'fuse': dict(size=('w', 106), states={'': {'blown': False}, 'blown': {'blown': True}}, terms=['t1', 't2'], dirs='lr'),
    'relay': dict(size=('h', 112), states={'': {'energized': False}, 'on': {'energized': True}},
                  terms=['coilA', 'coilB', hid([RIGHT, .3]), 't2'], dirs='llRr'),
    'contactor': dict(size=('h', 112), at=(92, 56),
                      terms=['coilA', 'coilB', 't1', 't2', 'a13', 'a14', 'l2', 't2b',
                             [2.3, .5, .4], [2.3, -.5, .4], 'l3', 't3b'], dirs='lludrrudrrud', planes={'flag': [-1.2, -.55, 2.02]}),
    'ammeter': dict(size=('h', 96), terms=[hid([LEFT, .6]), hid([RIGHT, .5])], dirs='LR', planes={'needle': [0, -1.02, .25]}),
    'voltmeter': dict(size=('h', 96), terms=[hid([LEFT, .6]), hid([RIGHT, .5])], dirs='LR', planes={'needle': [0, -1.02, .25]}),
    'scope': dict(size=('w', 112), terms=[[-2.66, -1.55, 1.95], hid([.97, .5])], dirs='lR', planes={'screen': [-1.0, .25, 1.86]}),
    'diode': dict(size=('w', 98), terms=['t1', 't2'], dirs='lr'),
    'led': dict(size=('h', 100), states={'': {'lit': False}, 'on': {'lit': True, 'brightness': 1}}, terms=['t1', 't2'], dirs='lr'),
    'capacitor': dict(size=('h', 100), terms=['t1', 't2'], dirs='lr', planes={'label': 'can'}),
    'inductor': dict(size=('h', 94), terms=['t1', 't2'], dirs='lr'),
    'switch2': dict(size=('h', 92), states={'': OFF, 'on': ON}, terms=[hid([LEFT, .5]), hid([RIGHT, .32]), hid([RIGHT, .68])], dirs='LRR'),
    'wallswitch': dict(size=('h', 92), states={'': OFF, 'on': ON}, terms=[hid([LEFT, .5]), hid([RIGHT, .5])], dirs='LR'),
    'mains': dict(size=('h', 104), at=(52, 44), terms=[[1.75, 1 - i, 0] for i in range(3)], dirs='rrr'),
    'rcd': dict(size=('h', 112), states={'': OFF, 'on': ON}, terms=['t1', 'nIn', hid([RIGHT, .3]), hid([RIGHT, .68])], dirs='ooRR',
                planes={'label': [.72, .78, 2.11]}),
    'thermal': dict(size=('w', 108), terms=[[-1.4, 2.6, -.3], hid([RIGHT, .4]), hid([LEFT, .74]), hid([RIGHT, .74])], dirs='uRLR'),
    'socket': dict(size=('h', 96), at=(60, 46), states={'': {'plug': True}},
                   terms=[hid([LEFT, .28]), hid([LEFT, .5]), hid([LEFT, .72])], dirs='LLL'),
    'wago': dict(size=('w', 70), at=(42, 30), terms=[[-.9, -.3, 1.35], [.9, -.3, 1.35], [0, -.3, 1.35]], dirs='lrd'),
    'meter': dict(size=('h', 104), terms=[hid([LEFT, .9]), hid([RIGHT, .9])], dirs='LR', planes={'lcd': [0, .9, 1.02]}),
    'human': dict(size=('h', 116), terms=['t1', 't2'], dirs='lr'),
    'mains3': dict(size=('h', 168), at=(66, 74), terms=[[1.75, 2 - i, 0] for i in range(5)], dirs='rrrrr'),
    'breaker3': dict(size=('h', 112), states={'': OFF, 'on': ON},
                     terms=[[x, 2.75, -.1] for x in (-1.84, 0, 1.84)] + [hid([RIGHT, y]) for y in (.25, .5, .75)], dirs='oooRRR',
                     planes={'label0': [-1.84, -1.1, 2.11], 'label1': [0, -1.1, 2.11], 'label2': [1.84, -1.1, 2.11]}),
    'thermal3': dict(size=('h', 100), at=(92, 50),
                     terms=[[-1.4, 2.6, -.3], [0, 2.6, -.3], [1.4, 2.6, -.3], [-1.4, -1.0, 2.0], [0, -1.0, 2.0], [1.4, -1.0, 2.0],
                            hid([LEFT, .42]), hid([LEFT, .7])], dirs='uuudddLL'),
    'motor3': dict(size=('w', 132), at=(94, 64), terms=[[.2, 2.02, .5], [.2, 2.02, 0], [.2, 2.02, -.5],
                                                       hid([.36, .85]), hid([.5, .88]), hid([.64, .82]), {'n': [.155, .69], 'f': 1}],
                   dirs='uuuDDDl', planes={'fan': {'o': [3.3, 0, 0], 'u': [0, 0, -1], 'v': [0, -1, 0]}}),
}

# texts that the page draws itself, because they depend on the circuit
BLANK = ['C16', '12V  7Ah', 'УЗО  25 A', '~230/400V']

RENDER = r'''
(jobs)=>{
  const out={},S=720,r=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});
  r.setSize(S,S,false);r.setClearColor(0,0);
  const sc=new THREE.Scene(),pm=new THREE.PMREMGenerator(r);sc.environment=pm.fromScene(anMakeEnvScene(),0.04).texture;
  sc.add(new THREE.HemisphereLight(0xffffff,0x5b6368,.34));
  const k=new THREE.DirectionalLight(0xffffff,.6);k.position.set(5,15,12);sc.add(k);
  const f=new THREE.DirectionalLight(0xffffff,.22);f.position.set(-10,6,8);sc.add(f);
  const D=new THREE.Vector3(.75,.45,1).normalize();
  const repaint=(m,w,h,fn)=>m.traverse(o=>{const t=o.material&&o.material.map;if(t&&t.image&&t.image.width===w&&t.image.height===h&&t.userData.ctx){fn(t.userData.ctx,w,h);t.needsUpdate=true;}});
  // things that only the picture has: a wall inlet with glands at the side, a ceramic holder for the bulb
  const inlet=(names,title)=>{
    const M=ensureM3D(),n=names.length,h=n+.55,g=new THREE.Group(),S=c=>new THREE.MeshStandardMaterial({color:c,roughness:.45}),put=(o,x,y,z,r)=>{o.position.set(x,y,z);if(r)o.rotation.z=r;g.add(o);return o;};
    put(mRBox(2.7,h,1.5,.2,S(0xf4b922)),0,0,0);put(mRBox(1.55,h-.5,.1,.1,S(0xfff4d2)),-.38,0,.77);
    const tex=canvasTex(620,620,(x)=>{x.clearRect(0,0,620,620);x.fillStyle='#2b2118';x.beginPath();x.moveTo(310,40);x.lineTo(560,440);x.lineTo(60,440);x.closePath();x.lineJoin='round';x.lineWidth=60;x.strokeStyle='#2b2118';x.stroke();x.fillStyle='#ffc52e';x.fill();
      x.fillStyle='#2b2118';x.beginPath();x.moveTo(340,130);x.lineTo(235,300);x.lineTo(300,300);x.lineTo(270,420);x.lineTo(385,245);x.lineTo(318,245);x.closePath();x.fill();
      x.font='900 128px Arial';x.textAlign='center';x.fillText(title,310,600);});
    const sign=new THREE.Mesh(new THREE.PlaneGeometry(1.36,1.36),new THREE.MeshStandardMaterial({map:tex,transparent:true,roughness:.6}));put(sign,-.38,0,.83);
    names.forEach((t,i)=>{const y=(n-1)/2-i,c={L:0x8a4f22,L1:0x8a4f22,L2:0x1d2023,L3:0x9aa3ab,N:0x2f74e0,PE:0x2f9e44}[t];
      put(mCyl(.3,.3,.3,S(0x23292e),24),1.48,y,0,Math.PI/2);put(mCyl(.22,.22,.16,S(c),24),1.7,y,0,Math.PI/2);
      put(mLabel(t,.62,.44,{fg:'#2b2118',weight:900}),.86,y,.76);});
    return g;
  };
  const holder=m=>{
    const M=ensureM3D(),w=new THREE.MeshStandardMaterial({color:0xf7f3ea,roughness:.35});
    m.add(mLathe([[0,-2.8],[1.62,-2.8],[1.62,-2.5],[1.5,-2.4],[1.02,-2.35],[.92,-2.1],[.9,-.72],[.8,-.62],[.62,-.62],[.62,-1.6]],w,56));
    [-1.3,1.3].forEach(x=>{const b=mCyl(.2,.2,.2,M.metals.brass,20);b.position.set(x,-2.38,.1);m.add(b);const c=mCyl(.12,.12,.12,M.metals.steel,16);c.position.set(x,-2.25,.1);m.add(c);});
  };
  // metals keep some plain colour, otherwise copper and brass come out almost black on a small picture
  const seen=new Set(),bright=m=>m.traverse(o=>{for(const q of [].concat(o.material||[])){if(seen.has(q)||q.metalness===undefined)continue;seen.add(q);
    if(q.metalness>.5){q.metalness=.42;q.roughness=Math.max(q.roughness,.3);q.envMapIntensity=1.5;}}});
  const build=(t,s)=>{
    const m=t==='mains'?inlet(['L','N','PE'],'230 В'):t==='mains3'?inlet(['L1','L2','L3','N','PE'],'400 В'):buildProcedural3DModel(t,{state:s});
    if(t==='lamp')holder(m);
    if(t==='pe_bus')m.userData.layers.cables.visible=false;if(t==='wago')m.userData.layers.wires.visible=false;
    bright(m);return m;
  };
  for(const j of jobs){
    const m=build(j.t,j.s);sc.add(m);
    if(m.userData.setState)m.userData.setState(j.s);if(m.userData.tick)m.userData.tick(10,.3);
    if(j.t==='ammeter'||j.t==='voltmeter'){m.userData.layers.needle.visible=false;repaint(m,512,456,(x,W,H)=>{x.fillStyle='#f8f6ef';
      for(let i=0;i<=5;i++){const a=-Math.PI/2-.87+1.74*i/5,R=H*.58+46;x.beginPath();x.arc(W/2+Math.cos(a)*R,H*.86+Math.sin(a)*R,20,0,7);x.fill();}});}
    if(j.t==='scope')repaint(m,320,240,(x,W,H)=>{x.shadowBlur=0;x.fillStyle='#03140b';x.fillRect(0,0,W,H);x.strokeStyle='rgba(74,222,128,.22)';x.lineWidth=2;
      for(let i=1;i<10;i++){x.beginPath();x.moveTo(i*W/10,0);x.lineTo(i*W/10,H);x.stroke();}for(let i=1;i<8;i++){x.beginPath();x.moveTo(0,i*H/8);x.lineTo(W,i*H/8);x.stroke();}});
    if(j.t==='meter')repaint(m,320,96,(x,W,H)=>{x.fillStyle='#b9c7a6';x.fillRect(0,0,W,H);});
    if(j.t==='capacitor')repaint(m,512,256,(x,W,H)=>{x.fillStyle='#1e3a8a';x.fillRect(0,0,W*.7,H);});
    let bands=null;
    if(j.t==='resistor')m.traverse(o=>{if(/полоса маркировки|Полоса допуска/.test((o.userData&&o.userData.name)||(o.userData&&o.userData.label)||o.name||'')||(o.geometry&&o.geometry.type==='CylinderGeometry'&&Math.abs(o.geometry.parameters.height-.26)<1e-6))o.visible=false;});
    m.updateMatrixWorld(true);
    // the same camera for every state of a part: framed on the plain state
    const b=new THREE.Box3().setFromObject(j.base?build(j.t,j.base):m),c=b.getCenter(new THREE.Vector3()),rad=b.getSize(new THREE.Vector3()).length()/2;
    const cam=new THREE.PerspectiveCamera(22,1,.1,900);cam.position.copy(c).addScaledVector(D,rad/Math.sin(11*Math.PI/180)*1.12);cam.lookAt(c);cam.updateMatrixWorld(true);
    r.render(sc,cam);
    const P=v=>{const p=new THREE.Vector3(...v).project(cam);return[(p.x+1)*S/2,(1-p.y)*S/2];},A=m.userData.anchors||{};
    const spot=t=>typeof t==='string'?P(A[t].getWorldPosition(new THREE.Vector3()).toArray()):P(t);
    const terms=j.terms.map(t=>t.n?t:(t.p?{p:spot(t.p),b:1}:spot(t)));
    const planes={};
    for(const n in j.planes||{}){
      let o=j.planes[n],ux=[1,0,0],uy=[0,-1,0];if(o.o){ux=o.u;uy=o.v;o=o.o;}
      if(o==='can'){const q=Math.hypot(.75,1),nx=.75/q,nz=1/q;o=[nx*.98-.28*nz,.05,nz*.98+.28*nx];ux=[nz,0,-nx];}
      const p0=P(o),px=P(o.map((v,i)=>v+ux[i]*.5)),py=P(o.map((v,i)=>v+uy[i]*.5));
      planes[n]=[(px[0]-p0[0])*2,(px[1]-p0[1])*2,(py[0]-p0[0])*2,(py[1]-p0[1])*2,p0[0],p0[1]];
    }
    if(j.t==='resistor'){
      const prof=[[.76,1.6],[.71,1.25],[.6,1.05],[.58,.7],[.58,0]],rad2=x=>{x=Math.abs(x);for(let i=1;i<prof.length;i++)if(x>=prof[i][1]){const a=prof[i-1],q=prof[i];return q[0]+(a[0]-q[0])*(x-q[1])/(a[1]-q[1]);}return .58;};
      const t0=Math.atan2(D.z,D.y);
      bands=[-1.5,-.55,.1,1.5].map(x=>{const rr=rad2(x)+.02,edge=(dx,rev)=>{const l=[];for(let i=0;i<=10;i++){const q=t0-1.5+3*i/10;l.push(P([x+dx,rr*Math.cos(q),rr*Math.sin(q)]));}return rev?l.reverse():l;};return edge(-.13).concat(edge(.13,true));});
    }
    out[j.n]={u:r.domElement.toDataURL('image/png'),terms,planes,bands};sc.remove(m);
  }
  return out;
}'''


def render(types):
    from playwright.sync_api import sync_playwright
    url = 'file:///' + os.path.join(HERE, 'index.html').replace('\\', '/')
    jobs = []
    for t in types:
        sp = SPEC[t]
        states = sp.get('states', {'': {}})
        for s, st in states.items():
            jobs.append({'n': t + ('-' + s if s else ''), 't': t, 's': st, 'base': states[''], 'terms': sp['terms'],
                         'planes': sp.get('planes', {})})
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 900, 'height': 700})
        pg.goto(url)
        pg.wait_for_function("typeof buildProcedural3DModel==='function'&&typeof anMakeEnvScene==='function'")
        pg.evaluate("ensureM3D()")
        pg.evaluate("""blank=>{const old=mLabel;window.mLabel=(t,w,h,o)=>old(blank.some(b=>String(t).startsWith(b))?' ':t,w,h,Object.assign({pw:512},o));}""", BLANK)
        out = pg.evaluate(RENDER, jobs)
        b.close()
    return out


def main():
    from PIL import Image
    types = list(SPEC)
    with ProcessPoolExecutor(2) as ex:
        raw = {}
        for part in ex.map(render, [types[::2], types[1::2]]):
            raw.update(part)
    pics, info, total = {}, {}, 0
    for t in types:
        names = [n for n in raw if n == t or n.startswith(t + '-')]
        ims = {n: Image.open(io.BytesIO(base64.b64decode(raw[n]['u'].split(',')[1]))).convert('RGBA') for n in names}
        # one crop for every state, so that a part does not jump when it is switched
        bb = None
        for im in ims.values():
            a = im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()
            bb = a if bb is None else (min(bb[0], a[0]), min(bb[1], a[1]), max(bb[2], a[2]), max(bb[3], a[3]))
        bb = (bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2)
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        side, units = SPEC[t]['size']
        k = units / (w if side == 'w' else h)
        W, H = w * k, h * k
        for n, im in ims.items():
            small = im.crop(bb).resize((round(W * PX), round(H * PX)), Image.LANCZOS)
            buf = io.BytesIO()
            small.save(buf, 'WEBP', quality=80, alpha_quality=88, method=6)
            total += buf.tell()
            pics[n] = 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()
        m = raw[t]
        pt = lambda p: [round((p[0] - bb[0]) * k, 1), round((p[1] - bb[1]) * k, 1)]
        d = {'w': round(W, 1), 'h': round(H, 1), 'p': []}
        for q in m['terms']:
            if isinstance(q, dict) and 'n' in q:
                d['p'].append([round(q['n'][0] * W, 1), round(q['n'][1] * H, 1)])
            else:
                d['p'].append(pt(q['p'] if isinstance(q, dict) else q))
        d['d'] = SPEC[t]['dirs']
        assert len(d['d']) == len(d['p']), t
        if SPEC[t].get('at'):
            d['at'] = list(SPEC[t]['at'])
        if m['planes']:
            d['m'] = {n: [round(v * k, 3) for v in q[:4]] + pt(q[4:]) for n, q in m['planes'].items()}
        if m['bands']:
            d['bands'] = [' '.join('%s,%s' % tuple(pt(p)) for p in b) for b in m['bands']]
        info[t] = d
    js = ('/* generated by make_pics.py from the 3D models — do not edit by hand */\n'
          'const PIC_INFO=' + json.dumps(info, ensure_ascii=False, separators=(',', ':')) + ';\n'
          'const PIC_SRC={\n' + ',\n'.join(f'"{n}":"{u}"' for n, u in pics.items()) + '\n};\n')
    with open(os.path.join(HERE, 'parts_pics.py'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('# -*- coding: utf-8 -*-\n"""\nPictures of the builder parts, generated by make_pics.py from the 3D models.\n"""\n\nPICS_JS = r"""\n' + js + '"""\n')
    print(f'{len(pics)} pictures, {total // 1024} KB, parts_pics.py {os.path.getsize(os.path.join(HERE, "parts_pics.py")) // 1024} KB')


if __name__ == '__main__':
    sys.exit(main())
