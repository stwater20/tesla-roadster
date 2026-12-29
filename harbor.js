import * as THREE from 'three';

// All three panoramas share a waterline at y = 526 of 724. Project the sky
// by viewing direction, but anchor wave normals on a separate sea plane.
const panorama = `
  uniform sampler2D firstBay, secondBay;
  uniform float transition;
  uniform vec3 lightMix;
  vec2 harborUV(vec3 v) {
    return vec2(atan(v.x, -v.z), .273 + v.y/max(.01,length(v.xz))/.73);
  }
  vec3 sampleBay(vec2 uv) {
    vec3 color = texture2D(firstBay,uv).rgb;
    if (transition > 0.) color = mix(color,texture2D(secondBay,uv).rgb,transition);
    return color;
  }
  vec3 viewBay(vec2 uv) {
    float angle = uv.x, arc = abs(angle);
    float front = .565 + angle/2.18;
    vec3 city = sampleBay(vec2(front,uv.y));
    float sky = smoothstep(.33,.62,uv.y);
    float edge = smoothstep(.446-sky*.105,.498+sky*.011,abs(front-.5));
    if (edge < .001) return city;
    // Match low coastal hills at both ends and blend into the reverse view.
    // Keep the sun and its water reflection on just one side of the bay.
    float shore = .66 - min(arc-.9,1.06)*.215;
    float rear = .49 + (angle-sign(angle)*3.14159265)*.31;
    vec3 hills = sampleBay(vec2(shore,uv.y));
    vec3 opposite = sampleBay(vec2(rear,uv.y));
    float back = smoothstep(1.8-sky*.26,1.94+sky*.19,arc)*(1.-smoothstep(.58,.89,uv.y));
    float sunMask = (1.-smoothstep(.034,.135,abs(rear-.35)))*lightMix.y;
    return mix(city,mix(hills,opposite,back*(1.-sunMask)),edge);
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
  const time = {value:0};
  const lightMix = {value:new THREE.Vector3()};
  const uniforms = {firstBay:{value:null}, secondBay:{value:null}, transition:{value:0}, lightMix};
  const panoramicSky = new THREE.Mesh(new THREE.SphereGeometry(4000, 40, 24), new THREE.ShaderMaterial({
    side:THREE.BackSide, depthTest:false, depthWrite:false, uniforms,
    vertexShader:worldVertex,
    fragmentShader: `
      varying vec3 world;
      ${panorama}
      void main() {
        vec2 uv = harborUV(world);
        vec3 c = viewBay(uv);
        // Sky above the top of the panorama, also used for painted surfaces.
        vec3 zenith = vec3(.022,.16,.42)*lightMix.x + vec3(.036,.066,.14)*lightMix.y
                     + vec3(.002,.004,.012)*lightMix.z;
        vec3 daylight = c * (1.25+.88*c);
        vec3 golden = c * (1.4+.7*c);
        vec2 delta = (uv-vec2(-.47,.352))*vec2(1.,.73);
        float d = length(delta);
        golden += vec3(1.,.61,.19)*(.58*exp(-d*16.)+6.*(1.-smoothstep(.008,.011,d)));
        vec3 night = c*(1.68+1.75*c)+vec3(.004,.009,.023);
        vec3 color = daylight*lightMix.x + golden*lightMix.y + night*lightMix.z;
        color = mix(color,zenith,smoothstep(.87,1.45,uv.y));
        // Reflections in the lower hemisphere see the shaded road and chassis.
        color *= mix(.105,1.,smoothstep(-.07,.265,uv.y));
        gl_FragColor = vec4(color,1.);
      }`
  }));
  // Preserve the visibility of the individual sun, moon, stars and clouds
  // when switching to a time of day whose panorama is still in flight.
  const fallback = new THREE.Group();
  fallback.add(...skyScene.children);
  skyScene.add(fallback,panoramicSky);
  const surface = new THREE.Mesh(water.geometry, new THREE.ShaderMaterial({
    uniforms:{...uniforms,waves:{value:waterNormal},time},
    vertexShader:worldVertex,
    fragmentShader: `
      varying vec3 world;
      uniform sampler2D waves;
      uniform float time;
      ${panorama}
      void main() {
        vec3 ray = world-cameraPosition;
        vec2 uv = harborUV(ray);
        vec2 n = texture2D(waves,world.xz*.037+time*vec2(.015,-.009)).xy-.5;
        n += .55*(texture2D(waves,world.zx*.012+time*vec2(-.006,.008)).xy-.5);
        uv += n*vec2(2.18,1.)*min(.041,max(.0,.273-uv.y)*.24);
        vec3 sea = viewBay(vec2(uv.x,clamp(uv.y,.002,.272)));
        float shine = smoothstep(-.13,.15,uv.y);
        vec3 night = vec3(.005,.014,.034)+sea*(1.4+sea)*shine;
        float glint = pow(clamp(.5+n.x*.71+n.y*.62,0.,1.),9.);
        float path = exp(-abs(uv.x+.47)*14.);
        vec3 deep = vec3(.008,.143,.22)*lightMix.x+vec3(.032,.04,.064)*lightMix.y;
        vec3 coastal = mix(deep*(1.+n.x*.42),sea*(1.18+sea*.74),smoothstep(-.34,.24,uv.y));
        coastal += vec3(1.,.59,.19)*path*(.7+glint*6.)*lightMix.y;
        coastal += vec3(.86,.98,1.)*glint*.52*lightMix.x;
        gl_FragColor = vec4(mix(coastal,night,lightMix.z),1.);
      }`
  }));
  surface.rotation.x = -Math.PI/2;
  scene.add(surface);
  const lamp = new THREE.PointLight('#ffdeb4',0,27,2);
  scene.add(lamp);
  const loader = new THREE.TextureLoader();
  const images = new Map();
  const paths = ['harbor-day.jpg','harbor-sunset.jpg','harbor.jpg'];
  let phase = 0, dark = 0, reflection, probeKey;
  function request(id) {
    if (images.has(id)) return;
    images.set(id,null);
    loader.load(new URL(paths[id],import.meta.url).href, texture => {
      texture.colorSpace = THREE.SRGBColorSpace;
      texture.wrapS = THREE.MirroredRepeatWrapping;
      images.set(id,texture);
      apply(phase,dark);
    });
  }
  // Render an environment probe only at discrete changes of light, then
  // reuse it for all body, glass, chrome and road materials.
  const studio = new THREE.Scene();
  const probe = new THREE.Mesh(panoramicSky.geometry,panoramicSky.material);
  // PMREM captures the scene out to 100 m. Only direction matters here.
  probe.scale.setScalar(.01);
  studio.add(probe);
  function apply(t, lampLevel) {
    phase = t; dark = lampLevel;
    lamp.visible = dark > 0;
    const mix = THREE.MathUtils.smoothstep(Math.abs(phase),.025,.975);
    const alt = phase < 0 ? 0 : 2;
    if (mix < 1) request(1);
    if (mix > 0) request(alt);
    const base = images.get(1), target = images.get(alt);
    const ready = !!((mix<1 && base) || (mix>0 && target));
    fallback.visible = water.visible = far.visible = !ready;
    panoramicSky.visible = surface.visible = ready;
    if (!ready) return;
    const active = base && target ? mix : target ? 1 : 0;
    const day = alt === 0 ? active : 0, night = alt === 2 ? active : 0;
    lightMix.value.set(day,1-active,night);
    uniforms.firstBay.value = active === 1 ? target : base;
    uniforms.secondBay.value = target || base;
    uniforms.transition.value = active === 1 ? 0 : active;
    const key = Math.round((night-day)*5);
    if (key !== probeKey) {
      const previous = reflection;
      reflection = pmrem.fromScene(studio,.012);
      scene.environment = reflection.texture;
      previous?.dispose();
      probeKey = key;
    }
  }
  function animate(s,elapsed) {
    time.value = elapsed;
    surface.position.copy(water.position);
    if (!lamp.visible) return;
    const index = Math.round(s / 20);
    roadPoint(index*20,index%2 ? -5.42 : 5.42,9.6,lamp.position);
    lamp.intensity = dark*110*(.18+.82*Math.cos((s-index*20)*Math.PI/20)**2);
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
