import * as THREE from 'three';

// Align the image waterline (y = 526 of 724) with the sea plane. Render the
// water separately so the wave normals move in world space under the bridge.
const viewUV = `
  vec2 harborUV(vec3 v) {
    return vec2(atan(v.x, -v.z), .273 + v.y / max(.01,length(v.xz)) / .73);
  }
  vec3 viewBay(sampler2D bay,vec2 uv) {
    // Keep the horizon scale consistent across wide and orbiting cameras.
    // Two short stretches of low shoreline connect the forward and rear views.
    float angle = uv.x, arc = abs(angle);
    float front = .565 + angle/2.18;
    float shore = .65 - (arc-.9)*.36;
    float rear = .49 + (angle-sign(angle)*3.14159265)*.31;
    vec3 city = texture2D(bay,vec2(front,uv.y)).rgb;
    float edge = smoothstep(.451,.492,abs(front-.5));
    if (edge < .001) return city;
    vec3 hills = texture2D(bay,vec2(shore,uv.y)).rgb;
    vec3 opposite = texture2D(bay,vec2(rear,uv.y)).rgb;
    float back = smoothstep(1.8,1.94,arc)*(1.-smoothstep(.58,.74,uv.y));
    return mix(city,mix(hills,opposite,back),edge);
  }
`;
const worldVertex = `
  varying vec3 world;
  void main() {
    world = (modelMatrix * vec4(position,1.)).xyz;
    gl_Position = projectionMatrix * viewMatrix * vec4(world,1.);
  }
`;

export function makeHarbor({ skyScene, scene, pmrem, water, waterNormal, roadPoint, far }) {
  const strength = {value:0}, time = {value:0};
  let reflection, ready = false, level = 0;
  const bay = new THREE.TextureLoader().load(new URL('harbor.jpg', import.meta.url).href, () => {
    const studio = new THREE.Scene();
    const dome = sky.clone();
    dome.material = sky.material.clone();
    dome.material.uniforms.strength.value = 1;
    dome.material.uniforms.bay.value = bay;
    studio.add(dome);
    reflection = pmrem.fromScene(studio, .025);
    dome.material.dispose();
    ready = true;
    apply(level);
  });
  bay.colorSpace = THREE.SRGBColorSpace;
  bay.wrapS = THREE.MirroredRepeatWrapping;
  const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 40, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthTest:false, depthWrite:false, transparent:true,
    uniforms:{bay:{value:bay},strength},
    vertexShader:worldVertex,
    fragmentShader: `
      varying vec3 world;
      uniform sampler2D bay;
      uniform float strength;
      ${viewUV}
      void main() {
        vec2 uv = harborUV(world);
        vec3 c = viewBay(bay,uv);
        gl_FragColor = vec4(c*(1.68+1.75*c)+vec3(.004,.009,.023),strength);
      }`
  }));
  sky.renderOrder = 2;
  skyScene.add(sky);
  const surface = new THREE.Mesh(water.geometry, new THREE.ShaderMaterial({
    depthWrite:false, transparent:true,
    uniforms:{bay:{value:bay},waves:{value:waterNormal},strength,time},
    vertexShader:worldVertex,
    fragmentShader: `
      varying vec3 world;
      uniform sampler2D bay;
      uniform sampler2D waves;
      uniform float strength, time;
      ${viewUV}
      void main() {
        vec2 uv = harborUV(world-cameraPosition);
        vec2 n = texture2D(waves,world.xz*.037+time*vec2(.015,-.009)).xy-.5;
        uv += n*vec2(2.18,1.)*min(.036,max(.0,.273-uv.y)*.24);
        vec3 sea = viewBay(bay,vec2(uv.x,clamp(uv.y,.002,.272)));
        float shine = smoothstep(-.13,.15,uv.y);
        gl_FragColor = vec4(vec3(.005,.014,.034)+sea*(1.4+sea)*shine, strength);
      }`
  }));
  surface.rotation.x = -Math.PI/2;
  surface.renderOrder = -1;
  scene.add(surface);
  const lamp = new THREE.PointLight('#ffdeb4',0,27,2);
  scene.add(lamp);
  const painted = new Set(far.children.map(obj=>obj.material));
  function apply(t) {
    level = t;
    strength.value = ready ? t : 0;
    sky.visible = surface.visible = strength.value > 0;
    water.visible = far.visible = strength.value < 1;
    if (ready && t > 0) scene.environment = reflection.texture;
    for (const mat of painted) {
      mat.transparent = strength.value > 0;
      mat.opacity = 1-strength.value;
    }
    lamp.visible = t > 0;
  }
  function animate(s,elapsed) {
    time.value = elapsed;
    surface.position.copy(water.position);
    const index = Math.round(s / 20);
    lamp.position.copy(roadPoint(index*20, index%2 ? -5.42 : 5.42, 9.6));
    lamp.intensity = level*110*(.18+.82*Math.cos((s-index*20)*Math.PI/20)**2);
  }
  return {apply,animate};
}

// Analytic reflections of the staggered street lamps in wet asphalt.
// World coordinates keep the highlights attached to the poles through bends.
export function wetAsphalt(grain) {
  return new THREE.ShaderMaterial({
    uniforms: { grain:{value:grain}, wet:{value:0}, car:{value:new THREE.Vector3()} },
    transparent:true, depthWrite:false, blending:THREE.AdditiveBlending,
    vertexShader: `
      varying vec3 world;
      varying vec2 road;
      void main() {
        world = position;
        road = uv;
        gl_Position = projectionMatrix * viewMatrix * vec4(world,1.);
      }`,
    fragmentShader: `
      varying vec3 world;
      varying vec2 road;
      uniform sampler2D grain;
      uniform float wet;
      uniform vec3 car;
      vec3 post(float i) {
        float s=i*20., x=70.*sin(s*.0016)+30.*sin(s*.0041+1.3);
        float slope=.112*cos(s*.0016)+.123*cos(s*.0041+1.3);
        float l=(mod(i,2.)<.5?5.42:-5.42)*inversesqrt(1.+slope*slope);
        return vec3(x+l,9.69,-s+l*slope);
      }
      void main() {
        vec3 eye = world-cameraPosition;
        vec3 ray = normalize(vec3(eye.x,-eye.y,eye.z));
        vec2 noise = texture2D(grain,world.xz*vec2(.074,.32)).rg;
        float grit = clamp((noise.r-.017)*36.,0.,2.);
        float pools = texture2D(grain,world.xz*vec2(.003,.014)).r;
        float i = floor(-world.z/20.);
        float refl = floor((-world.z-9.65*ray.z/max(ray.y,.018))/20.);
        vec3 sum = vec3(.003,.008,.022);
        for(int j=0; j<2; j++) {
          vec3 diff = post(i+float(j))-world;
          float falloff = 95./dot(diff,diff);
          float spot = falloff*falloff;
          vec3 light = normalize(post(refl+float(j))-world);
          float sharpness = max(0.,dot(ray,light));
          float streak = pow(sharpness,2300.)*.78 + pow(sharpness,180.)*.09;
          sum += vec3(1.,.72,.42)*(.043*spot+streak*(.12+grit*grit)*smoothstep(.014,.072,pools));
        }
        float x = (road.x-.5)*16.6-car.x, z=car.y-road.y;
        float tail = exp(-abs(abs(x)-.67)*5.-abs(z-2.75)*.74);
        float head = exp(-abs(abs(x)-1.)*.78-abs(z+9.)*.15);
        sum += (vec3(1.45,.012,.025)*tail+vec3(.13,.2,.27)*head)*max(0.,1.-car.z*.3);
        gl_FragColor = vec4(sum*grit,wet*(1.-smoothstep(55.,200.,length(eye))));
      }`
  });
}
