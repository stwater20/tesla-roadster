import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const V = (x,y,z) => new THREE.Vector3(x,y,z);
const {lerp, smoothstep} = THREE.MathUtils;
const axle = 1.405;
const sides = [-1,1];
const rubber = new THREE.MeshStandardMaterial({color:'#191b1e',roughness:.86});
const trim = new THREE.MeshStandardMaterial({color:'#20232a',metalness:.42,roughness:.36,side:THREE.DoubleSide});
const seam = new THREE.MeshStandardMaterial({color:'#44464e',metalness:.18,roughness:.5,
  polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
const alloy = new THREE.MeshStandardMaterial({color:'#dfe6ed',metalness:.63,roughness:.24});
const lens = new THREE.MeshStandardMaterial({color:'#76000d',metalness:.37,roughness:.18,emissive:'#6a0006',side:THREE.DoubleSide});
const box = (x,y,z,r=.014) => new RoundedBoxGeometry(x,y,z,2,r);
const bead = (points,r) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points),Math.max(10,points.length*2),r,6);
const samples = (count,fn) => Array.from({length:count+1},(_,i)=>fn(i/count));

// Cross sections share vertices for smooth reflections between panels.
function loft(cols,rows,point) {
  const pos = [], uv = [], idx = [];
  for(let j=0;j<=rows;j++) for(let i=0;i<=cols;i++) {
    const u = i/cols, v = j/rows;
    pos.push(...point(u,v).toArray());
    uv.push(u,v);
    if (i===cols || j===rows) continue;
    const a = j*(cols+1)+i, b = a+cols+1;
    idx.push(a,b,a+1,b,b+1,a+1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

const front = -2.33, tail = 2.33;
function section(z) {
  const dz = Math.abs(Math.abs(z)-axle);
  const arch = .36+Math.sqrt(Math.max(0,.413**2-dz**2));
  const sill = lerp(arch,.147 + .094*smoothstep(z,1.92,2.34),smoothstep(dz,.41,.445));
  const flare = Math.exp(-((dz/.57)**2));
  const taper = smoothstep(-z,1.7,2.48);
  const width = .929+.087*flare-.128*taper-.045*smoothstep(z,1.95,2.43);
  const deck = .545+.207*smoothstep(z,-2.58,-.72)+.146*smoothstep(z,.3,2.4);
  const shoulder = .769+.085*smoothstep(z,-.85,1.65)+.117*flare-.184*taper;
  const hip = Math.max(sill+.038,shoulder-.106);
  const crease = lerp(hip,sill,.42);
  const inset = 1-smoothstep(dz,.38,.67);
  return [
    [0,deck],[.28,deck-.005],[.51,deck-.019],[.61,deck-.007],
    [.73,lerp(deck,shoulder,.77)],[.8,shoulder],[.86,shoulder-.005],
    [.93,shoulder-.027],[.979,lerp(shoulder,hip,.54)],[1,hip],
    [.994,lerp(hip,crease,.27)],[.98+.021*inset,crease],
    [.949+.043*inset,lerp(crease,sill,.61)],[.958+.026*inset,sill]
  ].map(([x,y])=>V(x*width,y,z));
}
function capZ(x,sd) {
  return sd*((sd===1 ? tail : -front) - x*x*(sd===1 ? .132 : .233));
}
function shell(z,index) {
  const p = section(z)[Math.abs(index)];
  p.x *= Math.sign(index);
  if (Math.abs(z)>1.86) {
    p.z += (capZ(p.x,Math.sign(z))-Math.sign(z)*tail)*smoothstep(Math.abs(z),1.86,tail);
  }
  return p;
}

function buildPanels(put,paint,M) {
  // Extra samples at the vertical ends of each wheel opening.
  const zs = samples(108,t=>lerp(front,tail,t));
  for (const sd of sides) for (const sign of sides) {
    for (const d of [.38,.4,.41,.413,.418,.432,.445]) zs.push(sd*axle+sign*d);
  }
  zs.sort((a,b)=>a-b);
  const line = (u,v) => shell(zs[Math.round(v*(zs.length-1))],Math.round(u*26)-13);
  put(paint,loft(26,zs.length-1,line));
  for (const sd of sides) {
    put(trim,loft(1,zs.length-1,(u,v)=>{
      const p = line(sd>0 ? 1 : 0,v);
      p.x -= sd*u*.32;
      p.y -= u*.034;
      return p;
    }));
    // The end panels follow the curved plan of both bumpers.
    const z = sd>0 ? tail : front;
    const shoulder = shell(z,8), sill = shell(z,13);
    put(paint,loft(16,5,(u,v)=>{
      const p = shell(z,Math.round(u*16)-8);
      const side = shell(z,8+Math.round(v*5));
      const k = (shoulder.y-side.y)/(shoulder.y-sill.y);
      const center = 1-(p.x/shoulder.x)**4;
      p.x *= side.x/shoulder.x;
      p.y = lerp(p.y,sill.y-center*(sill.y-.146),k);
      p.z = capZ(p.x,sd)-sd*center*.072*k**4;
      return p;
    }));
    for (const center of [-axle,axle]) {
      const lip = zs.filter(z=>Math.abs(z-center)<.451).map(z=>shell(z,sd*13));
      put(trim,bead(lip,.009));
    }
    put(trim,box(.16,.078,2.02).translate(sd*.865,.14,0));
    put(paint,bead([V(sd*.9,.175,-.99),V(sd*.919,.166,.26),V(sd*.953,.234,.91)],.024));
    put(seam,bead(samples(20,t=>shell(lerp(-.862,.862,t),sd*8)),.006));
    for (const end of sides) {
      put(seam,bead([8,9,10,11,12,13].map(i=>shell(end*(.862-(i-8)*.018),sd*i)),.005));
    }
    // The intake ahead of the rear wheel follows the lower door crease.
    put(trim,loft(9,3,(u,v)=>{
      const q = shell(lerp(.46,.922,u),sd*12);
      q.x += sd*(.012+.019*u+.014*v);
      q.y = .24+u*(.053+.244*v);
      return q;
    }));
    put(paint,bead([V(sd*.92,.224,.285),V(sd*.964,.265,.739),V(sd*.994,.299,.914)],.019));
    put(trim,box(.028,.025,.191,.01).translate(sd*.938,.684,.57));
    put(trim,bead([V(sd*.81,.792,-.67),V(sd*.973,.884,-.693),V(sd*1.046,.902,-.693)],.022));
    put(trim,box(.189,.087,.132,.042).translate(sd*1.043,.925,-.69));
    put(paint,box(.197,.058,.142,.028).translate(sd*1.042,.954,-.698));
    put(M.glass,box(.143,.054,.019,.008).translate(sd*1.042,.925,-.621));
    put(seam,bead(samples(13,t=>shell(lerp(-2.18,-1.018,t),sd*3)),.005));
  }
  put(trim,box(1.46,.226,4.28,.05).translate(0,.232,0));
}

// A curved windscreen flows into a panoramic roof and sloping rear hatch.
function buildGlass(put,paint,M) {
  function roof(x,t) {
    const z = lerp(-1.21,1.78,t);
    const arch = Math.sin(t*Math.PI);
    const h = .73+t*.134+.53*arch**1.22;
    const width = .737-.116*arch;
    return V(x*width,h-(.054*arch+.017)*x*x, z+x*x*(.227-.46*t));
  }
  function windowAt(sd,t,k) {
    const p = roof(sd,t);
    const b = shell(p.z,sd*6);
    b.x -= sd*.011;
    b.y -= .013;
    return p.lerp(b,k);
  }
  put(M.glass,loft(24,44,(u,t)=>roof(u*2-1,t)));
  for (const sd of sides) {
    put(M.glass,loft(5,42,(u,t)=>windowAt(sd,t,sd<0 ? 1-u : u)));
    put(paint,loft(6,38,(u,t)=>{
      const p = windowAt(sd,t,u*(.079+.97*smoothstep(t,.624,.849)));
      p.x += sd*.011;
      p.y += .009;
      return p;
    }));
    put(paint,bead(samples(35,t=>roof(sd,t)),.025));
    put(trim,bead(samples(24,t=>windowAt(sd,t,1)),.013));
    put(trim,bead(samples(6,t=>windowAt(sd,.605-.071*t,t)),.018));
  }
  for(const t of [.381,.579]) put(trim,bead(samples(14,u=>roof(u*2-1,t)),.009));
}

function buildFascia(put,paint,M,canvasTex) {
  // Contoured lamp housings, light guides and the lower air intakes.
  function strip(mat,sd,x0,x1,top,bottom,depth) {
    put(mat,loft(24,3,(u,v)=>{
      const x = lerp(x0,x1,u);
      const y = lerp(bottom(u),top(u),v);
      return V(x,y,capZ(x,sd)+sd*depth);
    }));
  }
  const wrap = (x,y,d) => V(x,y,capZ(x,1)+d);
  const height = x=>.732+.037*x*x;
  strip(trim,1,-.858,.858,t=>height(1.716*t-.858)+.064,t=>.6+.075*(2*t-1)**4,.012);
  strip(lens,1,-.841,.841,t=>height(1.682*t-.841)+.018,t=>height(1.682*t-.841)-.043,.021);
  put(M.tail,bead(samples(36,u=>{const x = .837*(u*2-1);return wrap(x,height(x),.028)}),.011));
  put(trim,bead(samples(20,t=>wrap((t*2-1)*.83,.889-.028*(t*2-1)**2,.012)),.022));
  put(paint,bead(samples(20,t=>wrap((t*2-1)*.837,.91-.032*(t*2-1)**2,.004)),.021));
  strip(trim,1,-.791,.791,t=>.355+.108*(t*2-1)**4,t=>.145+.047*(t*2-1)**4,.015);
  strip(trim,-1,-.743,.743,t=>.372-.056*(t*2-1)**2,()=>.143,.014);
  for(const sd of sides) {
    const x = sd*.805;
    const guide = [wrap(x*.68,.708,.034),wrap(x*.964,.735,.034),
      wrap(x,.75,.036),wrap(x*1.032,.785,.033),V(sd*.91,.785,2.161),V(sd*.961,.79,1.985)];
    put(lens,bead(guide,.035));
    put(M.tail,bead(guide.map(p=>p.clone().add(V(sd*.018,.013,.024))),.016));
    put(lens,box(.161,.029,.035).rotateY(sd*.193).translate(sd*.728,.455,2.267));
    for(let i=0;i<3;i++) {
      put(trim,box(.03,.157,.57).rotateX(-.18).translate(sd*(.284+.195*i),.157,2.132-i*.017));
    }
    const head = [V(sd*.406,.508,-2.307),V(sd*.673,.522,-2.254),
      V(sd*.777,.554,-2.192),V(sd*.831,.603,-2.096),V(sd*.862,.642,-1.994)];
    put(trim,bead(head,.056));
    put(M.head,bead(head.map(p=>p.clone().add(V(sd*.024,.03,-.039))),.016));
    for(const xp of [.56,.658]) put(M.head,box(.068,.029,.038)
      .rotateY(-sd*.28).translate(sd*xp,.501,capZ(xp,-1)-.082));
    strip(trim,-1,sd*.625,sd*.771,t=>.352+t*.052,()=>.204,.032);
  }
  for (const h of [.19,.232,.274,.316]) {
    put(rubber,bead(samples(12,t=>{const x = (2*t-1)*.682;return V(x,h,capZ(x,-1)-.028)}),.008));
  }
  put(trim,box(1.46,.055,.21,.024).translate(0,.141,-2.268));
  put(trim,box(.64,.176,.064).translate(0,.506,2.332));
  const plate = canvasTex(512,128,g=>{
    g.fillStyle='#131827'; g.fillRect(0,0,512,128);
    g.fillStyle='#ff2947'; g.fillRect(0,0,18,128); g.fillRect(494,0,18,128);
    g.font='italic 900 102px Arial'; g.textAlign='center';
    g.fillStyle='#fff'; g.fillText('RUSH',256,101);
  });
  put(new THREE.MeshBasicMaterial({map:plate}),new THREE.PlaneGeometry(.554,.139).translate(0,.507,2.366));
}

function buildWheels(body,merge) {
  const disc = (r,w,x) => new THREE.CylinderGeometry(r,r,w,40).rotateZ(-Math.PI/2).translate(x,0,0);
  const ring = (r,w,x) => new THREE.TorusGeometry(r,w,6,44).rotateY(Math.PI/2).translate(x,0,0);
  // Revolve the complete tyre profile, including three tread grooves.
  const profile = [[.257,-.14],[.31,-.148],[.347,-.135],[.36,-.111]];
  for (const x of [-.061,0,.061]) profile.push([.36,x-.007],[.351,x-.004],[.351,x+.004],[.36,x+.007]);
  profile.push([.36,.111],[.347,.135],[.31,.148],[.257,.14],[.257,-.14]);
  const tire = new THREE.LatheGeometry(profile.map(([r,x])=>new THREE.Vector2(r,x)),48).rotateZ(-Math.PI/2);
  const spokes = [ring(.262,.012,.148),disc(.058,.024,.146)];
  const rotor = [disc(.207,.011,.099)];
  for(let i=0;i<5;i++) {
    const a = i*Math.PI*2/5;
    spokes.push(new THREE.BoxGeometry(.026,.045,.12).rotateX(-.15).translate(.134,0,.089).rotateX(a));
    for(const dir of sides) spokes.push(new THREE.BoxGeometry(.019,.021,.145)
      .rotateX(.414*dir).rotateY(.091).translate(.14,dir*.029,.189).rotateX(a));
    rotor.push(disc(.008,.013,.162).translate(0,0,.039).rotateX(a));
  }
  const steel = new THREE.MeshStandardMaterial({color:'#656b72',metalness:.55,roughness:.42});
  const templates = [
    new THREE.Mesh(merge([tire,ring(.302,.003,.149)]),rubber),
    new THREE.Mesh(merge([disc(.263,.207,-.01),disc(.021,.009,.16)]),trim),
    new THREE.Mesh(merge(rotor),steel),
    new THREE.Mesh(merge(spokes),alloy)
  ];
  const caliper = new THREE.Mesh(box(.043,.178,.072,.021),new THREE.MeshStandardMaterial({color:'#db251e'}));
  const wheels = [];
  for (const sd of sides) for (const z of [-axle,axle]) {
    const steer = new THREE.Group(), spin = new THREE.Group();
    steer.position.set(sd*.859,.36,z);
    const brake = caliper.clone();
    brake.position.set(sd*.119,0,z<0 ? .163 : -.163);
    steer.add(spin,brake);
    body.add(steer);
    for(const template of templates) {
      const mesh = template.clone();
      if(sd<0) mesh.rotation.y = Math.PI;
      mesh.castShadow = template.material===rubber;
      spin.add(mesh);
    }
    wheels.push({steer,spin,front:z<0});
  }
  return wheels;
}

export function buildRoadster({M,merge,canvasTex}) {
  const car = new THREE.Group(), chassis = new THREE.Group(), body = new THREE.Group();
  chassis.position.y = .6;
  body.position.y = -.6;
  car.add(chassis);
  chassis.add(body);
  const paintMat = new THREE.MeshPhysicalMaterial({color:'#f5f6fc',roughness:.26,metalness:.25,
    clearcoat:1,clearcoatRoughness:.145,side:THREE.DoubleSide});
  const panels = new Map();
  function put(mat,geo) {
    if(!panels.has(mat)) panels.set(mat,[]);
    panels.get(mat).push(geo);
  }
  buildPanels(put,paintMat,M);
  buildGlass(put,paintMat,M);
  buildFascia(put,paintMat,M,canvasTex);
  for (const [mat,parts] of panels) {
    const mesh = new THREE.Mesh(merge(parts),mat);
    mesh.castShadow = mesh.receiveShadow = mat===paintMat || mat===M.glass;
    body.add(mesh);
  }
  const wheels = buildWheels(body,merge);
  const contact = canvasTex(256,512,g=>{
    g.fillStyle = '#000';
    g.filter = 'blur(14px)';
    g.fillRect(49,64,158,384);
    g.filter = 'blur(4px)';
    for(const sd of sides) for(const end of sides) {
      g.fillRect(114+sd*79,233+end*129,28,46);
    }
  });
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(2.8,5.6),
    new THREE.MeshBasicMaterial({map:contact,transparent:true,opacity:.83,depthWrite:false}));
  shadow.rotation.x = -Math.PI/2;
  shadow.position.y = .03;
  car.add(shadow);
  car.userData = {chassis,wheels,shadow,paintMat};
  return car;
}
