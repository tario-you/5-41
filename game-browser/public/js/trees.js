// Firs, photographed once from every side that matters. Each turns to face you, which is more than most people do.
import { THREE, V3, C, rnd } from './core.js';
const T = {}; const load = k => T[k] ||= (() => { const t = new THREE.TextureLoader().load(`/assets/tree/fir_${k}.png`); t.anisotropy = 8; if (k !== 'n') t.colorSpace = THREE.SRGBColorSpace; return t })();
// which photograph: column, how tall the tree is in it, how much of the frame's height that frame covers
const H = [18.93, 18.93, 14.06, 14.06, 14.52, 14.52], F = [19.3, 19.3, 14.34, 14.34, 14.81, 14.81];
const patch = (m, top, extra) => { m.onBeforeCompile = s => { const at = 'vec4(wP+(wR*position.x*cell.y+wU*position.y)*wS,1.)';
  s.vertexShader = 'attribute vec2 cell; varying vec3 vTR,vTU,vTD;\n' + s.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
vec2 qv=vec2((uv.x+cell.x)/6.,uv.y*.5${top ? '' : '+.5'});
#ifdef USE_MAP
vMapUv=qv;
#endif
#ifdef USE_NORMALMAP
vNormalMapUv=qv;
#endif
mat4 wM=modelMatrix*instanceMatrix; vec3 wP=wM[3].xyz,wD=${top ? 'normalize(vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]))' : 'cameraPosition-wP; wD.y=0.; wD=normalize(wD+vec3(0.,0.,1e-5))'}; vec3 wR=normalize(cross(vec3(0.,1.,0.),wD)),wU=${top ? 'cross(wD,wR)' : 'vec3(0.,1.,0.)'}; float wS=length(wM[1].xyz); vTR=(viewMatrix*vec4(wR*cell.y,0.)).xyz; vTU=(viewMatrix*vec4(wU,0.)).xyz; vTD=(viewMatrix*vec4(wD,0.)).xyz;`)
    .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=wD;').replace('#include <defaultnormal_vertex>', 'vec3 transformedNormal=vTD;')
    .replace('#include <project_vertex>', `vec4 mvPosition=viewMatrix*${at}; gl_Position=projectionMatrix*mvPosition;`)
    .replace('#include <worldpos_vertex>', `#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0\nvec4 worldPosition=${at};\n#endif`); extra?.(s) }; m.customProgramCacheKey = () => 'fir' + (top ? 1 : 0) + (extra ? 1 : 0) };
// spots: [x, y, z, height]; moved later through .put(i, x, y, z)
export function forest(parent, spots, { snow = 0, top = 0, shadow = true, tint = '#8f978c', max = spots.length } = {}) {
  const g = new THREE.InstancedBufferGeometry(), P = new THREE.PlaneGeometry(.5, 1); P.translate(0, .5 - (top ? .115 : .01), 0); g.index = P.index; Object.assign(g.attributes, P.attributes); const cell = new Float32Array(max * 2), kind = new Uint8Array(max); for (let i = 0; i < max; i++) { const k = kind[i] = [0, 1, 0, 1, 2, 3, 2, 3, 4, 5][Math.random() * 10 | 0]; cell.set([k, Math.random() < .5 ? -1 : 1], i * 2) } g.setAttribute('cell', new THREE.InstancedBufferAttribute(cell, 2));
  const m = new THREE.MeshStandardMaterial({ map: load(snow ? 's' : 'c'), normalMap: load('n'), color: tint, roughness: .95, alphaTest: .05, alphaToCoverage: true, side: THREE.DoubleSide, envMapIntensity: .7 }); patch(m, top, s => { s.fragmentShader = 'varying vec3 vTR,vTU,vTD;\n' + s.fragmentShader.replace('#include <alphatest_fragment>', 'diffuseColor.a=clamp((diffuseColor.a-.36)/max(fwidth(diffuseColor.a),.001)+.5,0.,1.);\n#include <alphatest_fragment>').replace('#include <normal_fragment_maps>', 'vec3 mapN=texture2D(normalMap,vNormalMapUv).xyz*2.-1.; normal=normalize(vTR*mapN.x+vTU*mapN.y+vTD*(abs(mapN.z)+.3));') });
  const o = new THREE.InstancedMesh(g, m, max), M = new THREE.Matrix4(); o.frustumCulled = false; o.castShadow = shadow; o.receiveShadow = true; o.userData.noAO = true; o.userData.own = 1; if (shadow) { const d = o.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: m.map, alphaTest: .4, side: THREE.DoubleSide }); patch(d, 0) }
  o.put = (i, x, y, z, h = 1) => { const s = h * F[kind[i]] / H[kind[i]]; M.makeScale(s, s, s).setPosition(x, y, z); o.setMatrixAt(i, M) }; spots.forEach((p, i) => o.put(i, ...p)); o.count = spots.length; parent.add(o); return o
}
