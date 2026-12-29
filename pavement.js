import * as THREE from 'three';

// Keep the built-in shadow, fog and environment lighting. All longitudinal
// coordinates are distances along the highway so adjacent chunks line up.
export function dressRoad(M, renderer) {
  const grain = new THREE.TextureLoader().load(new URL('asphalt.jpg',import.meta.url).href, texture => {
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.wrapS = texture.wrapT = THREE.MirroredRepeatWrapping;
    texture.anisotropy = Math.min(8,renderer.capabilities.getMaxAnisotropy());
    for (const material of [M.asphalt,M.line,M.concrete,M.grass,M.sand]) {
      material.map = texture;
      material.needsUpdate = true;
    }
  });

  // The default procedural material remains usable on a failed image request.
  function finish(material, name, color, roughness = '') {
    material.customProgramCacheKey = () => name + (material.map === grain ? '-grain' : '-fallback');
    material.onBeforeCompile = shader => {
      if (material.map !== grain) return;
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <map_fragment>', color)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n'+roughness);
    };
  }

  finish(M.asphalt,'tarmac',`
    vec2 road = vec2((vMapUv.x-.5)*16.6,vMapUv.y*9.);
    float width = max(fwidth(road.y),.001);
    vec3 stones = texture2D(map,road/3.8).rgb;
    vec3 base = texture2D(map,road.yx/vec2(13.4,6.7)).rgb;
    float mottling = texture2D(map,road*vec2(.038,.009)).g;
    float lane = mod(road.x,3.6)-1.8;
    float wander = sin(road.y*.17+road.x)*.027+sin(road.y*.034)*.07;
    float tyre = abs(abs(lane+wander)-.84);
    float wear = 1.-smoothstep(.06,.41,tyre);
    float edge = smoothstep(7.07,8.26,abs(road.x));
    float seam = abs(mod(road.y+15.,60.)-30.);
    float joint = (1.-smoothstep(.012,.056+width*.38,seam)) * min(1.,.18/width);
    float seal = 1.-smoothstep(.015,.055,abs(abs(road.x)-7.79));
    float gutter = smoothstep(7.8,8.3,abs(road.x));
    float repair = smoothstep(.105,.125,mottling) * smoothstep(.055,.16,base.g);
    float chips = smoothstep(.118,.21,stones.g)*edge;
    vec3 albedo = mix(stones,base,.22)*.71 + vec3(.012,.014,.018);
    albedo *= clamp(.89+mottling*1.32,.82,1.26);
    albedo *= 1.-.115*wear-.19*edge-.64*joint-.49*seal;
    albedo *= 1.-.36*gutter-.13*repair+.35*chips;
    diffuseColor.rgb *= albedo;`,`
    roughnessFactor = clamp(.764 - wear*.084 - joint*.19 + (stones.g-.08)*.87 + edge*.1, .41,.94);`);

  finish(M.line,'lane-paint',`
    float chip = texture2D(map,vec2(vMapUv.x*.19, vMapUv.y*3.7)).r;
    float boundary = min(vMapUv.x,1.-vMapUv.x);
    diffuseColor.rgb *= (.51+smoothstep(.015,.13,chip)*.40) * (.48+.52*smoothstep(.0,.061,boundary+chip*.16));
  `);

  finish(M.concrete,'cast-concrete',`
    float along = vMapUv.y*10.;
    float face = vMapUv.x;
    float stain = texture2D(map,vec2(along*.124,face*.056)).r;
    float speckle = texture2D(map,vec2(along*.45,face*.39)).g;
    float seam = abs(mod(along+3.,6.)-3.);
    float groove = (1.-smoothstep(.008,.029+fwidth(along)*.24,seam))*min(1.,.085/max(.001,fwidth(along)));
    float edge = smoothstep(.01,.45,face);
    diffuseColor.rgb *= (.63+edge*.27+speckle*.85-stain*.63)*(1.-.55*groove);
  `);
  finish(M.grass,'verge',`
    vec2 uv = vMapUv*vec2(15.2,10.);
    vec3 blades = texture2D(map,uv/3.7).rgb;
    float dry = texture2D(map,uv/vec2(21.,39.)).g;
    float edge = 1.-smoothstep(.0,.17,vMapUv.x);
    diffuseColor.rgb *= (vec3(.48,.49,.38)+blades*1.32+vec3(.81,.53,.27)*smoothstep(.024,.16,dry));
    diffuseColor.rgb *= .78+.22*smoothstep(.0,.17,min(vMapUv.x,1.-vMapUv.x));
    diffuseColor.rgb += vec3(.063,.04,.013)*edge;
  `);
  finish(M.sand,'shore',`
    vec2 uv = vMapUv*vec2(16.,10.);
    float ripples = texture2D(map,uv/6.).g;
    float tide = vMapUv.x-.175;
    float foam = 1.-smoothstep(.012,.064,tide+ripples*.13);
    diffuseColor.rgb *= (.73+1.33*ripples)*(.63+.37*smoothstep(.1,.38,vMapUv.x));
    diffuseColor.rgb += vec3(.93,.96,1.)*foam;
  `);
}

// One vertex-coloured mesh of short, overlapping leaves per section.
// Roots follow the dune edge, with gaps between groups of plants.
export function coastalPlants(start,end,edge,roadPoint,random) {
  const positions = [], colors = [];
  const root = new THREE.Vector3();
  const tint = new THREE.Color();
  const base = new THREE.Color('#28361c');
  const palette = ['#74813b','#819451','#586e42','#a4aa58','#819148'];
  for(let s=start+1;s<end;s+=3+random()*7) {
    const spread = .45+random()*.72;
    for(let i=0;i<6;i++) {
      const at = s+random()*4;
      const x = (i===0 ? -11.6 : edge(at)+1.36)+random()*1.85;
      roadPoint(at,x,.184,root);
      tint.set(palette[Math.floor(random()*palette.length)]);
      for(let j=0;j<15;j++) {
        const a = j*2.4, dx = Math.sin(a), dz = Math.cos(a);
        const size = spread*(.54+random()*.64);
        const h = size*(.37+.71*random()), radius = size*(1.45-.85*h);
        const w = size*.39;
        positions.push(root.x-dz*w,root.y,root.z+dx*w,
                       root.x+dz*w,root.y,root.z-dx*w,
                       root.x+dx*radius,root.y+h,root.z+dz*radius);
        colors.push(base.r,base.g,base.b,base.r,base.g,base.b,tint.r,tint.g,tint.b);
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
  geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
  geo.computeVertexNormals();
  return geo;
}
