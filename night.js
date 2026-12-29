import * as THREE from 'three';

// Metres, lane from the left (1–4), target. Shared with the static route guides.
export const course = [
  [160, 2, "road"],
  [400, 2, "jet"],
  [640, 3, "road"],
  [880, 4, "jet"],
  [1120, 3, "road"],
  [1360, 2, "jet"],
  [1600, 1, "road"],
  [1840, 3, "jet"]
];
export const finish = 2000;

export const cueSeconds = 1.2;

// Reuse the span geometry and a single checkpoint throughout the time trial.
export function makeNight({ scene, roadPoint, laneX, yawAt, merge, canvasTex, smokeTex }) {
  const root = new THREE.Group();
  scene.add(root);
  const cyan = new THREE.Color(.025, 2.4, 5.2), gold = new THREE.Color(5, 1.7, .045);
  const unlit = color => new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide });
  const light = (color, map) => new THREE.MeshBasicMaterial({
    map, color, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide
  });
  function add(parent, geometry, material, x = 0, y = 0, z = 0) {
    const obj = new THREE.Mesh(geometry, material);
    obj.position.set(x, y, z);
    parent.add(obj);
    return obj;
  }
  const steel = [], cables = [], edges = [], beacons = [];
  function beam(a,b,w) {
    const dir = b.clone().sub(a), mid = a.clone().lerp(b,.5);
    const geo = new THREE.BoxGeometry(w,w,dir.length());
    geo.lookAt(dir);
    return geo.translate(mid.x,mid.y,mid.z);
  }
  for (const s of [226,496,1210,1480,1925]) {
    for (const side of [-1,1]) {
      const pt = (ds,x,y) => roadPoint(s+ds,side*x,y);
      steel.push(beam(pt(0,10.8,-8),pt(0,10.8,13),2.5), beam(pt(0,10.8,12),pt(0,5.8,47),2.25));
      edges.push(beam(pt(-1.16,10.8,13),pt(-1.16,5.8,46),.16));
      beacons.push(new THREE.SphereGeometry(.25,8,6).translate(...pt(0,5.8,47.3).toArray()));
      for (const sign of [-1,1]) {
        for (let j = 0; j < 12; j++) {
          const d = sign*(15+j*9.1);
          const anchor = pt(d,8.7,1.15);
          cables.push(beam(pt(0,9.6-.314*j,20.4+2.2*j), anchor,.12));
          steel.push(beam(pt(d,8.7,.2),anchor,.5));
        }
      }
    }
    steel.push(beam(roadPoint(s,-6.5,38),roadPoint(s,6.5,38),1.5));
  }
  add(root,merge(steel),new THREE.MeshStandardMaterial({color:'#b5c1d3',emissive:'#253349',roughness:.77}));
  add(root,merge(cables),new THREE.MeshStandardMaterial({color:'#8192ac',emissive:'#27344d', roughness:.7}));
  add(root,merge(edges),unlit(new THREE.Color(.74,.91,1.28)));
  add(root,merge(beacons),unlit(new THREE.Color(12,.025,.02)));

  const line = new THREE.Group();
  line.position.copy(roadPoint(finish,0,0)); line.rotation.y = yawAt(finish);
  root.add(line);
  const flags = canvasTex(1024,128,g => {
    g.fillStyle = '#160c35'; g.fillRect(0,0,1024,128);
    g.fillStyle = '#ffffff';
    for (let i = 0; i < 32; i++) for (let j = 0; j < 4; j++) {
      if ((i < 9 || i > 22) && (i+j)%2) g.fillRect(i*32,j*32,32,32);
    }
    g.font = 'italic 900 100px sans-serif'; g.textAlign = 'center'; g.fillText('FINISH',512,100);
  });
  add(line,new THREE.PlaneGeometry(17,2.1),new THREE.MeshBasicMaterial({map:flags}),0,11);
  add(line,new THREE.PlaneGeometry(16,2).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({map:flags}),0,.07);
  for (const x of [-8.1,8.1]) add(line,new THREE.BoxGeometry(.32,10,.4),unlit(gold),x,5);

  // Use one rotating checkpoint with a road projection visible on approach.
  const target = new THREE.Group(), wheel = new THREE.Group();
  target.add(wheel); root.add(target);
  const core = unlit(cyan), accent = unlit('#ffffff');
  const halo = light(cyan, smokeTex);
  add(wheel,new THREE.TorusGeometry(2.18,.074,8,80),core);
  add(wheel,new THREE.TorusGeometry(1.98,.026,6,72),accent);
  const ticks = [], arcs = [];
  for(let i=0; i<48; i++) {
    const a = i*Math.PI/24;
    ticks.push(new THREE.BoxGeometry(.045,i%4 ? .1 : .31,.06).translate(0,2.43,0).rotateZ(a));
    if (i%12 === 0) arcs.push(new THREE.RingGeometry(2.64,2.74,16,1,a,1.15));
  }
  add(wheel,merge(arcs),core);
  add(wheel,merge(ticks),accent);
  add(wheel,new THREE.PlaneGeometry(8,8),light(new THREE.Color(.05,.1,.18),smokeTex));
  add(target,new THREE.PlaneGeometry(8,18).rotateX(-Math.PI/2),halo,0,.055,2);
  const marks = [];
  for(const x of [-1,1]) for(let i=0; i<4; i++) {
    marks.push(new THREE.BoxGeometry(1.55,.035,.25).rotateY(-x*.5).translate(.66*x,.074,3+i*4));
  }
  add(target,merge(marks),core);
  return {
    show(on) { root.visible = on; },
    aim(index) {
      target.visible = index < course.length;
      if (!target.visible) return;
      const [s,lane,type] = course[index], air = type === 'jet';
      target.position.copy(roadPoint(s,laneX(lane-1),0)); target.rotation.y = yawAt(s);
      wheel.position.y = air ? 7.1 : 1.34;
      core.color.copy(air ? gold : cyan);
      halo.color.copy(core.color).multiplyScalar(.14);
    },
    animate(time) { wheel.rotation.z = time*.65; }
  };
}
