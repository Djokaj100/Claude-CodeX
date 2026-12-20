// Shiratori — ceo film. 3D svet od CC0 Quaternius modela, filmsko svetlo, DOF, bloom, AO.
// Sve je funkcija vremena t (hf-seek), bez petlji i satova.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";

const W = 1920, H = 1080;
const Q = new URLSearchParams(location.search);
const AO_ON = Q.get("ao") !== "0";
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const ease = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(x));

function mulberry32(a) { return function () { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const rnd = mulberry32(1936);
const nativeRandom = Math.random; Math.random = mulberry32(77);

const canvas = document.getElementById("svet");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 700);

const loader = new GLTFLoader();
const cache = {};
function load(path) { if (!cache[path]) cache[path] = loader.loadAsync(path); return cache[path]; }
const MODEL = (pack, name) => `assets/m/${pack}/${name}.gltf`;

// sneg na gornjim površinama i mokre površine (samo set A)
const SNOW = { value: 1.0 };
const WETU = { value: 0 };
const matCache = new Map();
function snowMat(m, set) {
  const key = m.uuid + set;
  if (matCache.has(key)) return matCache.get(key);
  const c = m.clone();
  if (c.metalness !== undefined) c.metalness = Math.min(c.metalness, 0.6);
  c.envMapIntensity = 0.55;
  if (set === "A") {
    c.onBeforeCompile = (sh) => {
      sh.uniforms.uSnow = SNOW; sh.uniforms.uWet = WETU;
      sh.vertexShader = sh.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vWPos;")
        .replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\nvWPos = (modelMatrix * vec4(transformed,1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader
        .replace("#include <common>", `#include <common>
uniform float uSnow; uniform float uWet; varying vec3 vWPos;
float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x), mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x), f.y); }`)
        .replace("#include <lights_physical_fragment>", `
{
  vec3 wn = normalize(inverseTransformDirection(normal, viewMatrix));
  float nz = n2(vWPos.xz*3.1)*0.5 + n2(vWPos.xz*11.0)*0.25;
  float cover = smoothstep(0.38, 0.62, wn.y + (nz-0.4)*0.35) * uSnow;
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.86,0.9,1.0), cover);
  roughnessFactor = mix(roughnessFactor, 0.78, cover);
  metalnessFactor = mix(metalnessFactor, 0.0, cover);
  roughnessFactor = mix(roughnessFactor, roughnessFactor*0.4, uWet);
  diffuseColor.rgb *= mix(1.0, 0.7, uWet);
}
#include <lights_physical_fragment>`);
    };
    c.customProgramCacheKey = () => "snowA";
  }
  matCache.set(key, c);
  return c;
}

const SETS = { A: new THREE.Group(), B: new THREE.Group(), C: new THREE.Group(), D: new THREE.Group(), G: new THREE.Group() };
Object.values(SETS).forEach((g) => scene.add(g));
const ACTORS = new THREE.Group(); scene.add(ACTORS);

async function put(pack, name, set, x, y, z, ry = 0, s = 1, opts = {}) {
  const g = await load(MODEL(pack, name));
  const o = g.scene.clone(true);
  o.traverse((n) => {
    if (n.isMesh) {
      n.castShadow = opts.cast !== false; n.receiveShadow = true;
      n.material = Array.isArray(n.material) ? n.material.map((m) => snowMat(m, set)) : snowMat(n.material, set);
    }
  });
  o.position.set(x, y, z); o.rotation.y = ry;
  if (typeof s === "number") o.scale.setScalar(s); else o.scale.set(s[0], s[1], s[2]);
  (opts.parent || SETS[set]).add(o);
  return o;
}

// ---------- materijali ----------
const iron = new THREE.MeshStandardMaterial({ color: 0x2a2826, metalness: 0.65, roughness: 0.5 });
const rustIron = new THREE.MeshStandardMaterial({ color: 0x4a3426, metalness: 0.45, roughness: 0.62 });
function glow(color, intensity) { return new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), fog: false }); }
function noiseTex(size, fn) {
  const c = document.createElement("canvas"); c.width = c.height = size;
  const g = c.getContext("2d"); const id = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const [r, gg, b, a] = fn(x / size, y / size); const i = (y * size + x) * 4; id.data[i] = r; id.data[i + 1] = gg; id.data[i + 2] = b; id.data[i + 3] = a; }
  g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function vnoise(x, y, seed) {
  const h = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7 + seed * 74.7) * 43758.5453; return s - Math.floor(s); };
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return (h(xi, yi) * (1 - u) + h(xi + 1, yi) * u) * (1 - v) + (h(xi, yi + 1) * (1 - u) + h(xi + 1, yi + 1) * u) * v;
}
const metalTex = noiseTex(256, (u, v) => { const n = vnoise(u * 18, v * 60, 1) * 0.5 + vnoise(u * 90, v * 90, 2) * 0.3; const c = 70 + n * 40; return [c, c * 0.98, c * 0.95, 255]; });
const plateMat = new THREE.MeshStandardMaterial({ color: 0x8a8e94, map: metalTex, metalness: 0.55, roughness: 0.42 });
const dirtTex = noiseTex(256, (u, v) => { const n = vnoise(u * 12, v * 12, 3) * 0.6 + vnoise(u * 50, v * 50, 4) * 0.4; return [70 + n * 50, 50 + n * 36, 32 + n * 22, 255]; });
const dirtMat = new THREE.MeshStandardMaterial({ color: 0xffffff, map: dirtTex, roughness: 1 });

function rivetPlate(w, h, d, parent, pos, rotY = 0, rotX = 0) {
  const g = new THREE.Group();
  const p = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), plateMat); p.receiveShadow = true; p.castShadow = true; g.add(p);
  const rg = new THREE.SphereGeometry(0.012, 8, 6);
  const nx = Math.max(2, Math.round(w / 0.25)), ny = Math.max(2, Math.round(h / 0.25));
  const inst = new THREE.InstancedMesh(rg, plateMat, (nx + ny) * 2);
  let i = 0; const m4 = new THREE.Matrix4();
  for (let a = 0; a < nx; a++) for (const yy of [-h / 2 + 0.04, h / 2 - 0.04]) { m4.makeTranslation(-w / 2 + 0.04 + a * (w - 0.08) / (nx - 1), yy, d / 2); inst.setMatrixAt(i++, m4); }
  for (let b = 0; b < ny; b++) for (const xx of [-w / 2 + 0.04, w / 2 - 0.04]) { m4.makeTranslation(xx, -h / 2 + 0.04 + b * (h - 0.08) / (ny - 1), d / 2); inst.setMatrixAt(i++, m4); }
  inst.count = i; g.add(inst);
  g.position.copy(pos); g.rotation.set(rotX, rotY, 0); parent.add(g);
  return g;
}

// ---------- likovi ----------
let BASE = null, CLIPS = null;
const HAIR = {};
async function loadCharacters() {
  const [body, anim] = await Promise.all([load("assets/m/c/Superhero_Male_FullBody.gltf"), load("assets/m/c/anim.glb")]);
  CLIPS = {}; anim.animations.forEach((a) => (CLIPS[a.name] = a));
  for (const h of ["Hair_Buzzed", "Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular"]) HAIR[h] = (await load(`assets/m/c/${h}.gltf`)).scene;
  BASE = body;
}

function suitPatch(mat, cloth, shoe, opts) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uCloth = { value: new THREE.Color(cloth) };
    sh.uniforms.uCloth2 = { value: new THREE.Color(opts.pants ?? cloth) };
    sh.uniforms.uShoe = { value: new THREE.Color(shoe) };
    sh.uniforms.uNeck = { value: opts.neck }; sh.uniforms.uPatch = { value: opts.patch || 0 };
    sh.uniforms.uWrist = { value: opts.wrist };
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vBind;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvBind = position;");
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", `#include <common>
uniform vec3 uCloth; uniform vec3 uCloth2; uniform vec3 uShoe; uniform float uPatch; uniform float uNeck; uniform float uWrist; varying vec3 vBind;
float hh(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719)))*43758.5453); }
float nn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y), f.z); }`)
      .replace("#include <map_fragment>", `#include <map_fragment>
float vneck = uNeck - (vBind.z > 0.0 ? max(0.0, 0.075 - abs(vBind.x)*1.2) : 0.0);
float suit = step(0.105, vBind.y) * step(vBind.y, vneck) * step(abs(vBind.x), uWrist);
float shoe = step(vBind.y, 0.105);
float weave = nn(vBind*180.0)*0.06 + nn(vBind*22.0)*0.10;
float fold = nn(vec3(vBind.x*9.0, vBind.y*26.0, vBind.z*9.0));
float legs = step(vBind.y, 0.98);
vec3 cl = mix(uCloth, uCloth2, legs) * (0.86 + weave + (fold-0.5)*0.16);
cl *= mix(0.72, 1.0, smoothstep(0.1, 0.45, vBind.y));
float hem = max(smoothstep(0.016,0.0,abs(vBind.y - vneck)), smoothstep(0.02,0.0,abs(abs(vBind.x) - uWrist)));
hem = max(hem, smoothstep(0.012, 0.0, abs(vBind.y - 0.98)) * step(0.001, distance(uCloth, uCloth2)));
cl *= 1.0 - hem*0.35;
float patchM = step(0.055, vBind.z) * step(1.27, vBind.y) * step(vBind.y, 1.36) * step(0.05, vBind.x) * step(vBind.x, 0.15) * uPatch;
float digits = step(0.5, fract(vBind.x*55.0)) * step(1.295, vBind.y) * step(vBind.y, 1.335) * step(vBind.x, 0.135) * step(0.065, vBind.x);
cl = mix(cl, mix(vec3(0.85,0.82,0.74), vec3(0.12,0.1,0.09), digits), patchM);
diffuseColor.rgb = mix(diffuseColor.rgb, cl, suit);
diffuseColor.rgb = mix(diffuseColor.rgb, uShoe * (0.9 + weave), shoe);`)
      .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
roughnessFactor = mix(roughnessFactor, 0.93, max(suit, shoe));`)
      .replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
normal = normalize(mix(normal, nonPerturbedNormal, max(suit, shoe) * 0.92));`);
  };
  mat.customProgramCacheKey = () => "suit" + cloth + "_" + shoe + "_" + (opts.pants ?? "") + "_" + (opts.patch || 0);
}

const LOOKS = {
  prisoner: { cloth: 0xa8562a, pants: 0x8a4422, shoe: 0x2a2018, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1410, patch: 1 },
  guard: { cloth: 0x1d2740, shoe: 0x111111, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x14100c, cap: 0x8a1c1c },
  cop: { cloth: 0x232a3a, pants: 0x1a1f2b, shoe: 0x0e0e0e, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x2a2018, cap: 0xb89a3a, coat: true },
  fugitive: { cloth: 0x4c4034, pants: 0x3a3430, shoe: 0x1c1712, hair: ["Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular"], hairTint: 0x1a1612 },
  civ: { cloth: 0x3c3e44, pants: 0x2c2c30, shoe: 0x1a1612, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1612 },
  host: { cloth: 0x5a5248, pants: 0x48423a, shoe: 0x1c1712, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x221c16 },
  farmer: { cloth: 0x5c6346, pants: 0x403a2e, shoe: 0x241c14, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x2a2620 },
};

function makeActor(kind) {
  const o = SkeletonUtils.clone(BASE.scene);
  const look = LOOKS[kind];
  const bones = {};
  o.traverse((n) => {
    if (n.isBone) bones[n.name] = n;
    if (n.isMesh) {
      n.castShadow = true; n.receiveShadow = true; n.frustumCulled = false;
      if (n.material && n.material.name === "MI_Hair_1") { n.material = n.material.clone(); n.material.color = new THREE.Color(look.hairTint); }
      if (n.material && n.material.name === "MI_Superhero_Male") {
        const m = n.material.clone(); m.envMapIntensity = 0.6;
        suitPatch(m, look.cloth, look.shoe, { neck: look.coat ? 1.585 : 1.565, wrist: look.coat ? 0.72 : 0.7, patch: look.patch || 0, pants: look.pants });
        n.material = m;
      }
    }
  });
  const head = bones.Head;
  o.updateMatrixWorld(true);
  const inv = head.matrixWorld.clone().invert();
  for (const h of look.hair) {
    const hm = HAIR[h].clone(true);
    hm.traverse((n) => { if (n.isMesh) { n.castShadow = true; n.material = n.material.clone(); n.material.color = new THREE.Color(look.hairTint); n.material.envMapIntensity = 0.4; } });
    hm.applyMatrix4(inv); head.add(hm);
  }
  if (look.cap) {
    const capM = new THREE.MeshStandardMaterial({ color: kind === "cop" ? 0x1a2030 : 0x151b2c, roughness: 0.7 });
    const cap = new THREE.Group();
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.112, 0.075, 28), capM);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.008, 28, 1, false, -Math.PI * 0.5, Math.PI), capM);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.113, 0.113, 0.02, 28), new THREE.MeshStandardMaterial({ color: look.cap, roughness: 0.5, metalness: kind === "cop" ? 0.5 : 0 }));
    crown.position.y = 0.04; brim.position.set(0, 0.006, 0.03); brim.scale.set(1, 1, 0.9); band.position.y = 0.012;
    cap.add(crown, brim, band); cap.position.set(0, 1.77, -0.005); cap.rotation.x = -0.12;
    cap.traverse((n) => n.isMesh && (n.castShadow = true));
    cap.applyMatrix4(inv); head.add(cap);
  }
  const mixer = new THREE.AnimationMixer(o);
  const actions = {};
  for (const k in CLIPS) actions[k] = mixer.clipAction(CLIPS[k]);
  o.visible = false; ACTORS.add(o);
  return { o, mixer, actions, bones, head, kind, props: {},
    pose(name, lt, loop = true) {
      mixer.stopAllAction();
      const act = actions[name]; act.play();
      const d = CLIPS[name].duration;
      act.time = loop ? ((lt % d) + d) % d : Math.min(d - 0.001, Math.max(0, lt));
      mixer.update(0);
    } };
}
function headPos(actor) { actor.o.updateMatrixWorld(true); return actor.head.getWorldPosition(new THREE.Vector3()).add(V(0, 0.08, 0)); }
function bonePos(actor, b) { actor.o.updateMatrixWorld(true); return actor.bones[b].getWorldPosition(new THREE.Vector3()); }

// ---------- lisice (rđa kroz uniformu) ----------
const RUST = { value: 0.1 };
const cuffMat = new THREE.MeshStandardMaterial({ color: 0x55524e, metalness: 0.8, roughness: 0.35 });
cuffMat.onBeforeCompile = (sh) => {
  sh.uniforms.uRust = RUST;
  sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vOP;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvOP = position;");
  sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>
uniform float uRust; varying vec3 vOP;
float rh(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719)))*43758.5453); }
float rn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(rh(i),rh(i+vec3(1,0,0)),f.x),mix(rh(i+vec3(0,1,0)),rh(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(rh(i+vec3(0,0,1)),rh(i+vec3(1,0,1)),f.x),mix(rh(i+vec3(0,1,1)),rh(i+vec3(1,1,1)),f.x),f.y), f.z); }`)
    .replace("#include <roughnessmap_fragment>", `#include <roughnessmap_fragment>
float rr = rn(vOP*90.0)*0.6 + rn(vOP*300.0)*0.4;
float rust = smoothstep(1.0 - uRust*1.15, 1.0 - uRust*1.15 + 0.18, rr);
diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.42,0.17,0.06), vec3(0.62,0.32,0.12), rn(vOP*500.0)), rust);
roughnessFactor = mix(roughnessFactor, 0.95, rust);`)
    .replace("#include <metalnessmap_fragment>", `#include <metalnessmap_fragment>
metalnessFactor = mix(metalnessFactor, 0.05, rust);`);
};
function makeCuff() {
  const g = new THREE.Group();
  const band = new THREE.Mesh(new THREE.TorusGeometry(0.047, 0.009, 10, 28), cuffMat);
  band.scale.set(1, 0.85, 1.9);
  const hinge = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.04), cuffMat); hinge.position.set(0, 0.046, 0);
  const bolt = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.05, 10), cuffMat); bolt.position.set(0, -0.05, 0); bolt.rotation.x = Math.PI / 2;
  const nut = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.01, 6), cuffMat); nut.position.set(0, -0.05, 0.027); nut.rotation.x = Math.PI / 2;
  const nut2 = nut.clone(); nut2.position.z = -0.027;
  const ear = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.018, 0.05), cuffMat); ear.position.set(0, -0.05, 0);
  g.add(band, hinge, bolt, nut, nut2, ear);
  g.traverse((n) => n.isMesh && (n.castShadow = true));
  g.userData.nut = nut;
  return g;
}
const LINK_G = new THREE.TorusGeometry(0.012, 0.0032, 6, 12);
function makeChain(n) { const inst = new THREE.InstancedMesh(LINK_G, cuffMat, n); inst.castShadow = true; inst.frustumCulled = false; return inst; }
const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion();
function layChain(inst, a, b, sag) {
  const n = inst.count;
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n;
    const p = a.clone().lerp(b, u); p.y -= Math.sin(Math.PI * u) * sag;
    const u2 = Math.min(1, u + 0.01); const p2 = a.clone().lerp(b, u2); p2.y -= Math.sin(Math.PI * u2) * sag;
    const dir = p2.sub(p); if (dir.lengthSq() < 1e-10) dir.set(1, 0, 0); dir.normalize();
    _q.setFromUnitVectors(V(1, 0, 0), dir);
    _q.multiply(new THREE.Quaternion().setFromAxisAngle(V(1, 0, 0), i % 2 ? Math.PI / 2 : 0));
    _m4.compose(p, _q, V(1, 1, 1)); inst.setMatrixAt(i, _m4);
  }
  inst.instanceMatrix.needsUpdate = true;
}

function makeCigarette(scale = 1) {
  const cig = new THREE.Group();
  const paper = new THREE.Mesh(new THREE.CylinderGeometry(0.0042, 0.0042, 0.06, 16), new THREE.MeshStandardMaterial({ color: 0xf2efe6, roughness: 0.75 }));
  const filter = new THREE.Mesh(new THREE.CylinderGeometry(0.0043, 0.0043, 0.022, 16), new THREE.MeshStandardMaterial({ color: 0xc99a5c, roughness: 0.8 }));
  const ash = new THREE.Mesh(new THREE.CylinderGeometry(0.0041, 0.0042, 0.008, 16), new THREE.MeshStandardMaterial({ color: 0x777370, roughness: 1 }));
  const ember = new THREE.Mesh(new THREE.CylinderGeometry(0.0043, 0.0043, 0.003, 16), glow(0xff5a1a, 3));
  paper.position.y = 0; filter.position.y = -0.041; ember.position.y = 0.0315; ash.position.y = 0.037;
  cig.add(paper, filter, ember, ash); cig.traverse((n) => n.isMesh && (n.castShadow = true));
  cig.scale.setScalar(scale);
  cig.userData.ember = ember;
  return cig;
}

function particles(count, box, size, speed, kind) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3), ph = new Float32Array(count);
  for (let i = 0; i < count; i++) { pos[i * 3] = rnd() * box.x; pos[i * 3 + 1] = rnd() * box.y; pos[i * 3 + 2] = rnd() * box.z; ph[i] = rnd() * 6.28; }
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("ph", new THREE.BufferAttribute(ph, 1));
  const rain = kind === "rain";
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uT: { value: 0 }, uBox: { value: box }, uOrigin: { value: new THREE.Vector3() }, uSize: { value: size }, uSpeed: { value: speed }, uCol: { value: new THREE.Color(0.75, 0.82, 1.0) }, uAmt: { value: 1 } },
    vertexShader: `uniform float uT; uniform vec3 uBox; uniform vec3 uOrigin; uniform float uSize; uniform float uSpeed; attribute float ph; varying float vA;
      void main(){ vec3 p = position;
        p.y = mod(p.y - uT*uSpeed*(0.7+0.6*fract(ph*3.7)), uBox.y);
        p.x = mod(p.x + uT*${rain ? "1.2" : "0.35"} + sin(uT*0.9+ph)*${rain ? "0.02" : "0.4"}, uBox.x);
        p.z = mod(p.z + cos(uT*0.7+ph*1.3)*${rain ? "0.02" : "0.3"}, uBox.z);
        vec4 mv = modelViewMatrix * vec4(uOrigin + p - uBox*vec3(0.5,0.0,0.5), 1.0);
        gl_Position = projectionMatrix * mv;
        gl_PointSize = uSize * (0.6+0.8*fract(ph*7.1)) * (300.0 / -mv.z);
        vA = smoothstep(0.05, 0.6, -mv.z) * (1.0 - smoothstep(25.0, 55.0, -mv.z)); }`,
    fragmentShader: `uniform vec3 uCol; uniform float uAmt; varying float vA; void main(){ vec2 c = gl_PointCoord-0.5;
      float a = ${rain ? "smoothstep(0.06, 0.0, abs(c.x + c.y*0.08)) * smoothstep(0.5, 0.2, abs(c.y)) * 0.55" : "smoothstep(0.5, 0.0, length(c))"};
      a *= vA * uAmt; gl_FragColor = vec4(uCol*a*0.9, a); }` });
  const pts = new THREE.Points(geo, m); pts.frustumCulled = false;
  return pts;
}

// =====================================================================
// SET A: spoljašnjost (Abashiri, Aomori, šuma, farma, park) sa modovima svetla
// =====================================================================
const A = { emissives: [], lamps: [] };
const CAMP = V(-40, 0, -42), FARM = V(44, 0, -38), PARK = V(4.2, 0, 46.5);
function groundY(x, z) {
  let y = Math.sin(x * 0.11 + Math.sin(z * 0.07) * 2) * 0.35 + Math.sin(z * 0.05 + x * 0.03) * 0.6 + Math.sin(x * 0.6 + z * 0.4) * 0.05;
  const dz = z < 15 ? z - 15 : z > 60 ? z - 60 : 0;
  const r = Math.hypot(x, dz);
  y *= THREE.MathUtils.smoothstep(r, 16, 34);
  for (const c of [CAMP, FARM]) y *= THREE.MathUtils.smoothstep(Math.hypot(x - c.x, z - c.z), 6, 14);
  if (r > 75) y += Math.pow((r - 75) / 60, 2) * 6;
  return y - 0.02;
}
function nearClear(x, z, r) { return [CAMP, FARM].some((c) => Math.hypot(x - c.x, z - c.z) < r); }

async function buildA() {
  const S = SETS.A;
  A.skyU = { zen: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, glw: { value: new THREE.Color() }, stars: { value: 1 } };
  const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: A.skyU,
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 zen; uniform vec3 hor; uniform vec3 glw; uniform float stars; varying vec3 vP;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
      void main(){ float y = clamp(vP.y, -0.2, 1.0);
        vec3 c = mix(hor, zen, smoothstep(0.0, 0.55, y));
        c += glw * exp(-abs(y)*9.0) * 0.5;
        vec3 q = floor(vP*420.0); float s = step(0.9965, h(q)) * smoothstep(0.05, 0.4, y) * stars;
        c += vec3(0.8,0.85,1.0) * s * (0.4 + 0.6*h(q+3.1));
        gl_FragColor = vec4(c, 1.0); }` });
  S.add(new THREE.Mesh(new THREE.SphereGeometry(450, 48, 24), skyM));
  A.moonDisc = new THREE.Mesh(new THREE.CircleGeometry(7, 48), glow(0xdfe6ff, 2.6));
  A.moonDisc.position.set(-150, 120, -260); A.moonDisc.lookAt(0, 0, 0); S.add(A.moonDisc);

  const gGeo = new THREE.PlaneGeometry(440, 440, 280, 280); gGeo.rotateX(-Math.PI / 2);
  const p = gGeo.attributes.position;
  for (let i = 0; i < p.count; i++) p.setY(i, groundY(p.getX(i), p.getZ(i)));
  gGeo.computeVertexNormals();
  const sparkle = noiseTex(512, () => { const n = Math.floor(rnd() * 255); const sp = rnd() > 0.996 ? 255 : 0; return [220 + n * 0.12 + sp * 0.1, 228 + n * 0.1, 255, 255]; });
  sparkle.repeat.set(60, 60);
  A.groundM = new THREE.MeshStandardMaterial({ color: 0xdfe6f6, map: sparkle, roughness: 0.82, metalness: 0 });
  const ground = new THREE.Mesh(gGeo, A.groundM); ground.receiveShadow = true; S.add(ground);

  const WALL = "Wall_UnevenBrick_Straight";
  for (let lv = 0; lv < 2; lv++) {
    for (let i = 0; i < 14; i++) {
      const x = -13 + i * 2;
      const isGate = lv === 0 && (x === -1 || x === 1);
      await put("v", isGate ? "Wall_UnevenBrick_Door_Round" : WALL, "A", x, lv * 3, 10, 0);
      await put("v", WALL, "A", x, lv * 3, -10, Math.PI);
    }
    for (let i = 0; i < 10; i++) {
      const z = -9 + i * 2;
      await put("v", WALL, "A", -14, lv * 3, z, -Math.PI / 2);
      await put("v", WALL, "A", 14, lv * 3, z, Math.PI / 2);
    }
  }
  await put("v", "Door_8_Round", "A", -1.55, 0, 10.05, 0);
  await put("v", "Door_8_Round", "A", 1.55, 0, 10.05, Math.PI, [1, 1, -1]);
  function winMat(int) { const m = glow(0xffa04a, int); m.userData.base = int; A.emissives.push(m); return m; }
  async function tower(cx, cz, levels) {
    for (let lv = 0; lv < levels; lv++) {
      const name = lv === levels - 1 ? "Wall_UnevenBrick_Window_Thin_Round" : WALL;
      for (const dx of [-1, 1]) { await put("v", name, "A", cx + dx, lv * 3, cz + 2, 0); await put("v", name, "A", cx + dx, lv * 3, cz - 2, Math.PI); }
      for (const dz of [-1, 1]) { await put("v", name, "A", cx - 2, lv * 3, cz + dz, -Math.PI / 2); await put("v", name, "A", cx + 2, lv * 3, cz + dz, Math.PI / 2); }
    }
    for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) for (let lv = 0; lv < levels; lv++) await put("v", "Corner_Exterior_Brick", "A", cx + sx * 2, lv * 3, cz + sz * 2, Math.atan2(sx, sz) - Math.PI / 4);
    await put("v", "Roof_Tower_RoundTiles", "A", cx, levels * 3, cz, 0, 0.82);
    const win = new THREE.Mesh(new THREE.BoxGeometry(3.4, 2.2, 3.4), winMat(1.6));
    win.position.set(cx, (levels - 1) * 3 + 1.3, cz); S.add(win);
  }
  await tower(-14, 10, 3); await tower(14, 10, 3); await tower(-14, -10, 3); await tower(14, -10, 3);
  // centralna kula + 5 krila u obliku zvezde
  const TC = V(0, 0, -1.5);
  await tower(TC.x, TC.z, 4);
  async function wing(a) {
    const g = new THREE.Group(); g.position.copy(TC); g.rotation.y = a - Math.PI / 2; S.add(g);
    for (let lv = 0; lv < 2; lv++) {
      for (const x of [3.6, 5.6, 7.6]) {
        await put("v", "Wall_UnevenBrick_Window_Thin_Round", "A", x, lv * 3, 2, 0, 1, { parent: g });
        await put("v", "Wall_UnevenBrick_Window_Thin_Round", "A", x, lv * 3, -2, Math.PI, 1, { parent: g });
      }
      for (const z of [-1, 1]) await put("v", WALL, "A", 8.6, lv * 3, z, Math.PI / 2, 1, { parent: g });
    }
    await put("v", "Roof_RoundTiles_8x12", "A", 5.6, 6, 0, Math.PI / 2, [0.47, 0.55, 0.5], { parent: g });
    const inner = new THREE.Mesh(new THREE.BoxGeometry(6.0, 5.6, 3.2), winMat(0.55)); inner.position.set(5.6, 3, 0); g.add(inner);
  }
  for (let i = 0; i < 5; i++) await wing(i * Math.PI * 2 / 5);
  for (const sx of [-1, 1]) {
    await put("p", "Lantern_Wall", "A", sx * 3.1, 2.1, 10.05, 0);
    const pl = new THREE.PointLight(0xffa155, 9, 14, 2); pl.position.set(sx * 3.1, 3.05, 11.05); pl.userData.base = 9; S.add(pl); A.lamps.push(pl);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), winMat(6)); bulb.position.copy(pl.position); S.add(bulb);
  }
  const pines = ["Pine_1", "Pine_2", "Pine_3", "Pine_4", "Pine_5"];
  for (let i = 0; i < 130; i++) {
    const ang = rnd() * Math.PI * 2, r = 22 + rnd() * 80;
    const x = Math.cos(ang) * r, z = Math.sin(ang) * r - 5;
    if (z > 20 && Math.abs(x) < 14) continue;
    if (nearClear(x, z, 9)) continue;
    await put("n", pines[i % 5], "A", x, groundY(x, z) - 0.1, z, rnd() * 6.28, 0.8 + rnd() * 0.7);
  }
  for (let i = 0; i < 22; i++) {
    const ang = rnd() * Math.PI * 2, r = 20 + rnd() * 45;
    const rx = Math.cos(ang) * r, rz = Math.sin(ang) * r - 5;
    if (rz > 14 && Math.abs(rx) < 16) continue;
    if (nearClear(rx, rz, 7)) continue;
    await put("n", "Rock_Medium_" + (1 + (i % 3)), "A", rx, groundY(rx, rz) - 0.3, rz, rnd() * 6.28, 0.6 + rnd() * 1.2);
  }
  for (let i = 0; i < 14; i++) {
    const ang = rnd() * Math.PI * 2, r = 140 + rnd() * 60;
    await put("n", "Rock_Medium_" + (1 + (i % 3)), "A", Math.cos(ang) * r, -6, Math.sin(ang) * r - 40, rnd() * 6.28, [18 + rnd() * 14, 10 + rnd() * 16, 18 + rnd() * 14], { cast: false });
  }
  async function house(cx, cz, rot, floors, lit) {
    const g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; S.add(g);
    for (let lv = 0; lv < floors; lv++) {
      const wn = lv === 0 ? "Wall_Plaster_Window_Wide_Flat" : "Wall_Plaster_WoodGrid";
      for (const x of [-2, 0, 2]) {
        await put("v", x === 0 && lv === 0 ? "Wall_Plaster_Door_Flat" : wn, "A", x, lv * 3, 4, 0, 1, { parent: g });
        await put("v", "Wall_Plaster_Straight", "A", x, lv * 3, -4, Math.PI, 1, { parent: g });
      }
      for (const z of [-3, -1, 1, 3]) {
        await put("v", lv === 0 && z === 1 ? "Wall_Plaster_Window_Wide_Flat" : "Wall_Plaster_Straight", "A", -3, lv * 3, z, -Math.PI / 2, 1, { parent: g });
        await put("v", "Wall_Plaster_Straight", "A", 3, lv * 3, z, Math.PI / 2, 1, { parent: g });
      }
    }
    for (const x of [-2, 2]) await put("v", "Window_Wide_Flat1", "A", x, 0, 4.0, 0, 1, { parent: g });
    await put("v", "Roof_RoundTiles_6x8", "A", 0, floors * 3, 0, 0, [0.85, 0.8, 1.0], { parent: g });
    await put("v", "Prop_Chimney", "A", 1.6, floors * 3 + 1.2, -1.5, 0, 0.8, { parent: g });
    const m = new THREE.MeshStandardMaterial({ color: 0x100a06, emissive: 0xff8a3a, emissiveIntensity: lit * 0.55, roughness: 1 }); m.userData.baseE = lit * 0.55; A.emissives.push(m);
    const inner = new THREE.Mesh(new THREE.BoxGeometry(5.3, floors * 3 - 0.4, 7.3), m);
    inner.position.set(0, floors * 1.5, 0); g.add(inner);
    const pl = new THREE.PointLight(0xff9a50, 4 * lit, 9, 2); pl.position.set(0, 1.6, 5.4); pl.userData.base = 4 * lit; g.add(pl); A.lamps.push(pl);
    return g;
  }
  await house(-9, 32, Math.PI / 2, 2, 1.1);
  await house(9, 34, -Math.PI / 2, 1, 0.9);
  await house(-9, 42, Math.PI / 2, 1, 0.7);
  await house(9, 44, -Math.PI / 2, 2, 1.2);
  await house(-9, 52, Math.PI / 2, 2, 0.5);
  await house(9, 54, -Math.PI / 2, 1, 1.0);
  for (let i = 0; i < 10; i++) await put("v", "Prop_WoodenFence_Single", "A", -5.4, 0, 27 + i * 2.6, Math.PI / 2);
  // park
  await put("p", "Bench", "A", PARK.x, 0, PARK.z, -Math.PI / 2);
  await put("n", "DeadTree_2", "A", PARK.x + 2.2, 0, PARK.z - 3.0, 1.2, 0.55);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.07, 3.2, 12), iron); post.position.set(PARK.x + 0.4, 1.6, PARK.z + 2.6); post.castShadow = true; S.add(post);
  const lampHead = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.36, 0.28), new THREE.MeshStandardMaterial({ color: 0x1a1a1a, metalness: 0.6, roughness: 0.4 })); lampHead.position.set(PARK.x + 0.4, 3.35, PARK.z + 2.6); S.add(lampHead);
  // farma
  await house(FARM.x + 6, FARM.z - 4, -0.4, 1, 0.9);
  for (let i = 0; i < 5; i++) await put("v", "Prop_WoodenFence_Single", "A", FARM.x - 3 + i * 2.05, 0, FARM.z + 4, 0);
  await put("p", "Barrel", "A", FARM.x + 2.6, 0, FARM.z - 0.6, 0.4);
  await put("p", "Crate_Wooden", "A", FARM.x + 3.4, 0, FARM.z + 0.4, 0.2, 0.8);
  // logorska vatra
  A.fire = new THREE.Group(); A.fire.position.copy(CAMP); S.add(A.fire);
  const logM = new THREE.MeshStandardMaterial({ color: 0x3a2618, roughness: 0.95 });
  for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.7, 8), logM); l.rotation.set(Math.PI / 2 - 0.35, i * 1.25, 0); l.position.y = 0.12; l.castShadow = true; A.fire.add(l); }
  const stoneM = new THREE.MeshStandardMaterial({ color: 0x55565a, roughness: 1 });
  for (let i = 0; i < 8; i++) { const st = new THREE.Mesh(new THREE.DodecahedronGeometry(0.11, 0), stoneM); st.position.set(Math.cos(i * 0.785) * 0.5, 0.05, Math.sin(i * 0.785) * 0.5); A.fire.add(st); }
  A.flames = [];
  for (let i = 0; i < 5; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.09 - i * 0.008, 0.45 - i * 0.05, 8), glow(i % 2 ? 0xff7a20 : 0xffb050, 3.2)); f.position.set(Math.cos(i * 2.1) * 0.06, 0.3, Math.sin(i * 2.1) * 0.06); A.fire.add(f); A.flames.push(f); }
  const seat = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.18, 1.5, 12), logM); seat.rotation.x = Math.PI / 2; seat.position.set(-1.15, 0.17, 0.2); seat.castShadow = seat.receiveShadow = true; A.fire.add(seat);
  A.fireL = new THREE.PointLight(0xff8a3a, 0, 14, 2); A.fireL.position.set(CAMP.x, 0.7, CAMP.z); S.add(A.fireL);
  A.sparks = particles(160, V(0.8, 2.2, 0.8), 0.02, -0.5, "snow"); A.sparks.material.uniforms.uCol.value.set(1.0, 0.55, 0.2); A.sparks.material.uniforms.uOrigin.value.copy(CAMP).add(V(0, 0.2, 0)); S.add(A.sparks);

  A.hemi = new THREE.HemisphereLight(0x3a4c86, 0x9aa6c8, 0.55); S.add(A.hemi);
  A.moon = new THREE.DirectionalLight(0xa8bcff, 1.5);
  A.moon.target.position.set(0, 0, 8); S.add(A.moon, A.moon.target);
  A.moon.castShadow = true; A.moon.shadow.mapSize.set(2048, 2048); A.moon.shadow.bias = -0.0004; A.moon.shadow.normalBias = 0.04;
  Object.assign(A.moon.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 220 });
  A.fog = new THREE.FogExp2(0x1e2a50, 0.012);

  A.torch = await put("p", "Torch_Metal", "A", 0, 0, 0, 0, 1);
  A.torchLight = new THREE.PointLight(0xff8a3a, 6, 12, 2); S.add(A.torchLight);
  A.torchFlame = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), glow(0xffb060, 2.6)); S.add(A.torchFlame);
}

const MODES = {
  night: { zen: [0.025, 0.04, 0.11], hor: [0.16, 0.2, 0.36], glw: [0.32, 0.36, 0.55], stars: 1, moonC: 0xa8bcff, moonI: 1.5, moonP: [-40, 60, -30], hemi: [0x3a4c86, 0x9aa6c8, 0.55], fog: [0x1e2a50, 0.012], snow: 1, ground: 0xdfe6f6, gr: 0.82, em: 1, disc: 1, fall: 1, rain: 0, tint: [0.92, 0.98, 1.1], exp: 1.15 },
  dawn: { zen: [0.16, 0.2, 0.4], hor: [0.95, 0.6, 0.45], glw: [1.0, 0.55, 0.35], stars: 0.1, moonC: 0xffb890, moonI: 1.6, moonP: [60, 14, 10], hemi: [0x8a90c0, 0xd8c8c8, 0.75], fog: [0x8a7a8e, 0.011], snow: 1, ground: 0xe8e4ee, gr: 0.82, em: 0.35, disc: 0, fall: 0, rain: 0, tint: [1.0, 0.97, 1.0], exp: 1.05 },
  rain: { zen: [0.03, 0.035, 0.05], hor: [0.1, 0.11, 0.14], glw: [0.12, 0.13, 0.16], stars: 0, moonC: 0x8090a8, moonI: 0.55, moonP: [-30, 60, -20], hemi: [0x303848, 0x1c2026, 0.5], fog: [0x161a22, 0.03], snow: 0, ground: 0x24262a, gr: 0.28, em: 0.8, disc: 0, fall: 0, rain: 1, tint: [0.92, 0.97, 1.05], exp: 1.25 },
  summer: { zen: [0.02, 0.03, 0.08], hor: [0.1, 0.13, 0.22], glw: [0.2, 0.24, 0.36], stars: 1, moonC: 0x9fb0e0, moonI: 0.9, moonP: [-40, 60, -30], hemi: [0x2a3456, 0x1a2014, 0.45], fog: [0x101626, 0.012], snow: 0, ground: 0x283220, gr: 0.95, em: 1, disc: 1, fall: 0, rain: 0, tint: [0.94, 0.98, 1.08], exp: 1.2 },
  day: { zen: [0.52, 0.58, 0.68], hor: [0.84, 0.86, 0.9], glw: [0.2, 0.2, 0.2], stars: 0, moonC: 0xfff0e0, moonI: 1.25, moonP: [30, 40, 25], hemi: [0xc8d2e4, 0xf0f2f6, 0.95], fog: [0xc4cad4, 0.022], snow: 1, ground: 0xeef1f6, gr: 0.85, em: 0.05, disc: 0, fall: 0.35, rain: 0, tint: [0.98, 1.0, 1.03], exp: 0.95 },
};
function applyMode(name, t, ex) {
  const m = MODES[name];
  A.skyU.zen.value.setRGB(...m.zen); A.skyU.hor.value.setRGB(...m.hor); A.skyU.glw.value.setRGB(...m.glw); A.skyU.stars.value = m.stars;
  A.moon.color.set(m.moonC); A.moon.intensity = m.moonI; A.moon.position.set(...m.moonP);
  A.hemi.color.set(m.hemi[0]); A.hemi.groundColor.set(m.hemi[1]); A.hemi.intensity = m.hemi[2];
  A.fog.color.set(m.fog[0]); A.fog.density = ex.fogD ?? m.fog[1];
  SNOW.value = m.snow; WETU.value = m.rain;
  A.groundM.color.set(m.ground); A.groundM.roughness = m.gr;
  let em = m.em;
  if (ex.blackout && t > ex.blackout) { const tb = ex.blackout; em = (t < tb + 0.3 && Math.sin((t - tb) * 70) > 0) ? 0.5 : 0; }
  for (const e of A.emissives) { if (e.isMeshBasicMaterial) e.color.setRGB(1, 0.627, 0.29).multiplyScalar(e.userData.base * em); else e.emissiveIntensity = e.userData.baseE * em; }
  for (const l of A.lamps) l.intensity = l.userData.base * em;
  A.moonDisc.visible = !!m.disc;
  let flash = 0;
  if (m.rain) for (const tf of ex.flash || []) if (t > tf) flash += Math.exp(-(t - tf) * 7) * (Math.sin((t - tf) * 60) > -0.3 ? 1 : 0.3);
  A.hemi.intensity += flash * 4; A.moon.intensity += flash * 6;
  snowA.visible = m.fall > 0; snowA.material.uniforms.uAmt.value = m.fall * (ex.heavy ? 1.6 : 1);
  rainA.visible = !!m.rain;
  return m;
}

// =====================================================================
// SET B: ćelija
// =====================================================================
const B = {};
const BX = 200;
async function buildB() {
  const S = SETS.B;
  for (const x of [-1, 1]) for (const z of [-1, 1]) await put("v", "Floor_UnevenBrick", "B", BX + x, 0, z, 0);
  for (let x = -5; x <= 5; x += 2) for (const z of [3, 5]) await put("v", "Floor_UnevenBrick", "B", BX + x, 0, z, 0);
  await put("v", "Wall_UnevenBrick_Straight", "B", BX - 1, 0, -2, 0);
  await put("v", "Wall_UnevenBrick_Window_Thin_Round", "B", BX + 1, 0, -2, 0);
  for (const z of [-1, 1]) { await put("v", "Wall_UnevenBrick_Straight", "B", BX - 2, 0, z, Math.PI / 2); await put("v", "Wall_UnevenBrick_Straight", "B", BX + 2, 0, z, -Math.PI / 2); }
  for (let x = -5; x <= 5; x += 2) await put("v", "Wall_UnevenBrick_Straight", "B", BX + x, 0, 6, Math.PI);
  for (const z of [3, 5]) { await put("v", "Wall_UnevenBrick_Straight", "B", BX - 6, 0, z, Math.PI / 2); await put("v", "Wall_UnevenBrick_Straight", "B", BX + 6, 0, z, -Math.PI / 2); }
  for (let x = -5; x <= 5; x += 2) if (Math.abs(x) > 1) await put("v", "Wall_UnevenBrick_Straight", "B", BX + x, 0, 2.15, Math.PI);
  // plafon sa otvorom
  const HX = -0.9, HZ = -1.0, HS = 0.17;
  const pts = [[-7, -5], [7, -5], [7, 5], [-7, 5]];
  const shape = new THREE.Shape(); shape.moveTo(...pts[0]); for (const q of pts.slice(1)) shape.lineTo(...q); shape.lineTo(...pts[0]);
  // ShapeGeometry radi u XY; posle rotacije x=+90°: lokalno y -> svetsko z
  const hy = HZ - 2;
  const hole = new THREE.Path(); hole.moveTo(HX - HS, hy - HS); hole.lineTo(HX + HS, hy - HS); hole.lineTo(HX + HS, hy + HS); hole.lineTo(HX - HS, hy + HS); hole.lineTo(HX - HS, hy - HS);
  shape.holes.push(hole);
  const ceil = new THREE.Mesh(new THREE.ShapeGeometry(shape), new THREE.MeshStandardMaterial({ color: 0x2a2420, roughness: 1, side: THREE.DoubleSide }));
  ceil.rotation.x = Math.PI / 2; ceil.position.set(BX, 3.02, 2); ceil.receiveShadow = true; ceil.castShadow = true; S.add(ceil);
  const hatchSky = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), glow(0x8ea6e8, 1.2)); hatchSky.rotation.x = Math.PI / 2; hatchSky.position.set(BX + HX, 3.4, HZ); S.add(hatchSky);
  for (const [dx, dz, w, d] of [[0, -HS, 2 * HS + 0.06, 0.04], [0, HS, 2 * HS + 0.06, 0.04], [-HS, 0, 0.04, 2 * HS], [HS, 0, 0.04, 2 * HS]]) { const f = new THREE.Mesh(new THREE.BoxGeometry(w, 0.05, d), rustIron); f.position.set(BX + HX + dx, 3.0, HZ + dz); S.add(f); }
  const lidG = new THREE.BoxGeometry(2 * HS, 0.025, 2 * HS); lidG.translate(HS, 0, 0);
  B.hatchLid = new THREE.Mesh(lidG, rustIron); B.hatchLid.position.set(BX + HX - HS, 3.04, HZ); S.add(B.hatchLid);
  const outside = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), glow(0x8ea6e8, 1.4)); outside.position.set(BX + 1, 2.0, -2.6); S.add(outside); B.outside = outside;
  // rešetke
  const bars = new THREE.Group(); bars.position.set(BX, 0, 2.0); S.add(bars);
  const barG = new THREE.CylinderGeometry(0.022, 0.022, 3.0, 10);
  for (let x = -1.95; x <= 1.951; x += 0.155) { const b = new THREE.Mesh(barG, iron); b.position.set(x, 1.5, 0); b.castShadow = true; bars.add(b); }
  for (const y of [0.12, 1.05, 2.1, 2.96]) { const h = new THREE.Mesh(new THREE.BoxGeometry(4.0, 0.035, 0.05), rustIron); h.position.set(0, y, 0); h.castShadow = true; bars.add(h); }
  // katanac sa pokretnom karikom
  const lock = new THREE.Group();
  const lbody = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.1, 0.04, 4, 0.012), new THREE.MeshStandardMaterial({ color: 0x3b3430, metalness: 0.75, roughness: 0.38 }));
  const shM = new THREE.MeshStandardMaterial({ color: 0x777069, metalness: 0.9, roughness: 0.3 });
  const shack = new THREE.Group(); shack.position.set(-0.035, 0, 0);
  const tor = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.008, 10, 24, Math.PI), shM); tor.position.set(0.035, 0.07, 0);
  const s1 = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.03, 8), shM); s1.position.set(0.07, 0.06, 0); const s2 = s1.clone(); s2.position.x = 0;
  shack.add(tor, s1, s2);
  const kh = new THREE.Mesh(new THREE.CircleGeometry(0.008, 12), new THREE.MeshBasicMaterial({ color: 0x050505 })); kh.position.set(0, -0.015, 0.021);
  lock.add(lbody, shack, kh); lock.traverse((n) => n.isMesh && (n.castShadow = true));
  lock.position.set(0.62, 1.0, 0.06); lock.rotation.z = 0.06; bars.add(lock);
  const hasp = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.05, 0.02), rustIron); hasp.position.set(0.62, 1.07, 0.04); bars.add(hasp);
  B.lock = lock; B.shack = shack;
  // žica u ključaonici (dolazi iz ćelije, kroz rešetke)
  const curve = new THREE.CatmullRomCurve3([V(0, -0.015, 0.022), V(0.006, -0.02, 0.05), V(-0.02, -0.05, 0.06), V(-0.08, -0.06, 0.02), V(-0.14, -0.1, -0.12)]);
  B.wire = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.0016, 6, false), new THREE.MeshStandardMaterial({ color: 0xb0aca4, metalness: 0.9, roughness: 0.25 }));
  B.wire.castShadow = true; lock.add(B.wire);
  await put("p", "Bed_Twin1", "B", BX - 1.4, 0, -0.55, 0, [0.52, 0.78, 0.82]);
  await put("p", "Bucket_Wooden_1", "B", BX + 1.55, 0, -1.5, 0.4);
  await put("p", "Stool", "B", BX + 1.4, 0, -0.4, 0.3, 0.9);
  B.stool = await put("p", "Stool", "B", BX - 0.3, 0, 1.42, 0.2, 0.9);
  await put("p", "Lantern_Wall", "B", BX + 0.4, 1.0, 5.95, Math.PI);
  // lisice na podu (jutro)
  B.floorCuffs = new THREE.Group(); S.add(B.floorCuffs);
  const c1 = makeCuff(), c2 = makeCuff();
  c1.position.set(BX + 0.36, 0.012, 0.12); c1.rotation.set(-Math.PI / 2, 0, 0.3); c2.position.set(BX + 0.62, 0.012, 0.32); c2.rotation.set(-Math.PI / 2, 0, -0.9);
  B.floorCuffs.add(c1, c2);
  const fch = makeChain(12); B.floorCuffs.add(fch);
  layChain(fch, V(BX + 0.39, 0.004, 0.17), V(BX + 0.58, 0.004, 0.27), 0.0);
  // činija i kapi supe
  const bowlPts = []; for (let i = 0; i <= 10; i++) { const u = i / 10; bowlPts.push(new THREE.Vector2(0.03 + Math.sin(u * Math.PI / 2) * 0.07, u * 0.055)); }
  B.bowlG = new THREE.LatheGeometry(bowlPts, 28);
  B.bowlM = new THREE.MeshStandardMaterial({ color: 0x6a4a32, roughness: 0.55, side: THREE.DoubleSide });
  B.bowl = new THREE.Group(); const bw = new THREE.Mesh(B.bowlG, B.bowlM); bw.castShadow = true;
  const soup = new THREE.Mesh(new THREE.CircleGeometry(0.088, 28), new THREE.MeshStandardMaterial({ color: 0x8a5a24, roughness: 0.2 })); soup.rotation.x = -Math.PI / 2; soup.position.y = 0.04;
  B.bowl.add(bw, soup); S.add(B.bowl); B.bowl.visible = false;
  B.drops = [];
  const dropM = new THREE.MeshStandardMaterial({ color: 0xa06a2a, roughness: 0.1 });
  for (let i = 0; i < 4; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.0045, 10, 8), dropM); d.scale.set(1, 1.5, 1); S.add(d); B.drops.push(d); }
  // svetla
  B.hemi = new THREE.HemisphereLight(0x34405e, 0x1a1612, 0.3); S.add(B.hemi);
  B.moon = new THREE.SpotLight(0xa9c0ff, 120, 14, 0.32, 0.55, 1.6);
  B.moon.position.set(BX + 1.3, 3.6, -4.2); B.moon.target.position.set(BX - 0.6, 0.2, 0.8); S.add(B.moon, B.moon.target);
  B.moon.castShadow = true; B.moon.shadow.mapSize.set(1536, 1536); B.moon.shadow.bias = -0.0005; B.moon.shadow.camera.near = 0.5;
  B.lamp = new THREE.SpotLight(0xffb27a, 20, 16, 0.85, 0.85, 1.7);
  B.lamp.position.set(BX + 0.4, 2.25, 4.85); B.lamp.target.position.set(BX - 0.3, 0.3, -1.2); S.add(B.lamp, B.lamp.target);
  B.lamp.castShadow = true; B.lamp.shadow.mapSize.set(1536, 1536); B.lamp.shadow.bias = -0.0005; B.lamp.shadow.camera.near = 0.3;
  B.bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), glow(0xffc27a, 7)); B.bulb.position.set(BX + 0.4, 2.45, 5.0); S.add(B.bulb);
  B.fill = new THREE.PointLight(0xffb27a, 0.8, 6, 2); B.fill.position.set(BX + 0.4, 2.2, 4.4); S.add(B.fill);
  B.hatchL = new THREE.SpotLight(0xa9c0ff, 0, 6, 0.45, 0.6, 1.5); B.hatchL.position.set(BX + HX, 3.6, HZ); B.hatchL.target.position.set(BX + HX, 0, HZ); S.add(B.hatchL, B.hatchL.target);
  const beamM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: { uCol: { value: new THREE.Color(0.55, 0.65, 1.0) } },
    vertexShader: `varying vec3 vL; varying vec3 vN; varying vec3 vV; void main(){ vL = position; vec4 mv = modelViewMatrix*vec4(position,1.0); vV = normalize(-mv.xyz); vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform vec3 uCol; varying vec3 vL; varying vec3 vN; varying vec3 vV;
      void main(){ float along = clamp(0.5 - vL.y/5.0, 0.0, 1.0); float edge = pow(abs(dot(vN, vV)), 1.6);
        float a = edge * (1.0-along*0.75) * 0.07; gl_FragColor = vec4(uCol*a, a); }` });
  B.beamM = beamM;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 1.25, 5.0, 32, 1, true), beamM);
  const from = V(BX + 1.0, 2.1, -2.1), to = V(BX - 0.6, 0.0, 0.8);
  beam.position.copy(from.clone().lerp(to, 0.5)); beam.lookAt(to); beam.rotateX(Math.PI / 2); S.add(beam);
  B.dust = particles(500, V(3, 3, 3), 0.012, 0.05, "snow"); B.dust.material.uniforms.uOrigin.value.set(BX - 0.2, 0, -0.3); B.dust.material.uniforms.uCol.value.set(0.5, 0.55, 0.7); S.add(B.dust);
}
function applyB(mode) {
  const morning = mode === "morning";
  B.moon.color.set(morning ? 0xffcf9a : 0xa9c0ff);
  B.moon.intensity = morning ? 170 : 120;
  B.outside.material.color.set(morning ? 0xffd7a8 : 0x8ea6e8).multiplyScalar(1.4);
  B.beamM.uniforms.uCol.value.set(...(morning ? [1.0, 0.75, 0.5] : [0.55, 0.65, 1.0]));
  B.lamp.intensity = morning ? 3 : mode === "dim" ? 8 : 20; B.bulb.visible = !morning;
  B.hemi.intensity = morning ? 0.55 : 0.3;
}

// =====================================================================
// SET C: sto, cigareta, sveća
// =====================================================================
const C = {};
const CX = 400;
function makeSmokeMat() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
    uniforms: { uT: { value: 0 }, uA: { value: 0.55 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uT; uniform float uA; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float s=0.0, a=0.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.03; a*=0.5; } return s; }
      void main(){ vec2 p = vUv; float y = p.y;
        float wob = (fbm(vec2(y*3.0 - uT*0.6, uT*0.2))-0.5) * (0.15 + y*0.9);
        float x = p.x - 0.5 - wob;
        float width = 0.012 + y*y*0.22;
        float core = exp(-x*x/(width*width));
        float breakup = smoothstep(0.25, 0.75, fbm(vec2(p.x*6.0, y*5.0 - uT*0.9)));
        float a = core * mix(1.0, breakup, smoothstep(0.1, 0.6, y)) * smoothstep(0.0, 0.04, y) * (1.0 - smoothstep(0.55, 1.0, y)) * uA;
        gl_FragColor = vec4(vec3(0.78,0.78,0.8)*a, a); }` });
}
async function buildC() {
  const S = SETS.C;
  await put("p", "Table_Large", "C", CX, 0, 0, 0);
  for (const x of [-3, -1, 1, 3]) await put("v", "Wall_UnevenBrick_Straight", "C", CX + x, 0, -1.6, 0);
  for (const x of [-3, -1, 1, 3]) for (const z of [-1, 1]) await put("v", "Floor_WoodDark", "C", CX + x, 0, z, 0);
  await put("p", "CandleStick", "C", CX - 0.55, 0.81, -0.22, 0.4, 1.3);
  await put("p", "Mug", "C", CX + 0.55, 0.81, -0.25, 2.2, 1.0);
  await put("p", "Key_Metal", "C", CX - 0.12, 0.815, 0.18, 1.1, 1.6);
  await put("p", "Book_Stack_1", "C", CX + 1.0, 0.81, -0.1, 0.3, 1.0);
  C.flame = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 10), glow(0xffc070, 9)); C.flame.scale.set(1, 2.2, 1);
  C.flame.position.set(CX - 0.55 - 0.05, 0.81 + 0.21, -0.22); S.add(C.flame);
  C.candle = new THREE.PointLight(0xffb070, 1.6, 5, 2); C.candle.position.copy(C.flame.position).add(V(0, 0.04, 0)); C.candle.castShadow = true;
  C.candle.shadow.mapSize.set(1024, 1024); C.candle.shadow.bias = -0.002; S.add(C.candle);
  const tin = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.042, 0.016, 32), new THREE.MeshStandardMaterial({ color: 0x5a5550, metalness: 0.8, roughness: 0.35 }));
  tin.position.set(CX + 0.05, 0.81 + 0.009, 0.02); tin.castShadow = tin.receiveShadow = true; S.add(tin);
  const cig = makeCigarette();
  cig.rotation.z = Math.PI / 2 - 0.12; cig.rotation.y = 0.5; cig.position.set(CX + 0.06, 0.81 + 0.024, 0.03); S.add(cig);
  C.cig = cig; C.ember = cig.userData.ember;
  C.smokeM = makeSmokeMat();
  C.smoke = [];
  for (let i = 0; i < 2; i++) {
    const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.6), C.smokeM);
    sm.position.set(CX + 0.06 + Math.cos(0.5) * 0.034, 0.81 + 0.03 + 0.3, 0.03 - Math.sin(0.5) * 0.034); S.add(sm); C.smoke.push(sm);
  }
  C.hemi = new THREE.HemisphereLight(0x223048, 0x120c08, 0.12); S.add(C.hemi);
  C.rim = new THREE.SpotLight(0x8aa0ff, 10, 8, 0.5, 0.8, 1.5); C.rim.position.set(CX + 1.4, 2.2, -1.2); C.rim.target.position.set(CX, 0.8, 0); S.add(C.rim, C.rim.target);
}

// =====================================================================
// SET D: Akita — uska metalna ćelija, prozorčić visoko
// =====================================================================
const D = {};
const DX = 800;
async function buildD() {
  const S = SETS.D;
  const HW = 0.34, HD = 0.85, HT = 7.2;
  const floor = new THREE.Mesh(new THREE.BoxGeometry(2 * HW, 0.05, 2 * HD), plateMat); floor.position.set(DX, -0.025, 0); floor.receiveShadow = true; S.add(floor);
  for (const sx of [-1, 1]) for (let y = 0; y < HT; y += 1.2) for (let z = -HD + 0.425; z < HD; z += 0.85)
    rivetPlate(0.84, 1.18, 0.03, S, V(DX + sx * (HW + 0.015), y + 0.6, z), -sx * Math.PI / 2);
  const WY = 6.35, WW = 0.2, WH = 0.26;
  for (let y = 0; y < HT; y += 1.2) {
    if (y + 1.2 > WY - WH && y < WY + WH) {
      const lo = WY - WH - y, hi = y + 1.2 - (WY + WH);
      if (lo > 0.02) rivetPlate(2 * HW, lo, 0.03, S, V(DX, y + lo / 2, -HD - 0.015), 0);
      if (hi > 0.02) rivetPlate(2 * HW, hi, 0.03, S, V(DX, WY + WH + hi / 2, -HD - 0.015), 0);
      const sw = HW - WW; for (const sx of [-1, 1]) { const b = new THREE.Mesh(new THREE.BoxGeometry(sw, 2 * WH, 0.03), plateMat); b.position.set(DX + sx * (WW + sw / 2), WY, -HD - 0.015); b.castShadow = b.receiveShadow = true; S.add(b); }
    } else rivetPlate(2 * HW, 1.18, 0.03, S, V(DX, y + 0.6, -HD - 0.015), 0);
  }
  const top = new THREE.Mesh(new THREE.BoxGeometry(2 * HW + 0.1, 0.05, 2 * HD + 0.1), plateMat); top.position.set(DX, HT, 0); S.add(top);
  D.bars = new THREE.Group(); D.bars.position.set(DX, WY - WH, -HD - 0.03); S.add(D.bars);
  for (let i = 0; i < 4; i++) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 2 * WH, 8), iron); b.position.set(-WW + 0.08 + i * 0.08, WH, 0); b.castShadow = true; D.bars.add(b); }
  D.cut = new THREE.Mesh(new THREE.TorusGeometry(0.013, 0.003, 6, 16), glow(0xffd8a0, 2)); D.cut.rotation.x = Math.PI / 2; D.cut.position.set(DX - WW + 0.16, WY - 0.06, -HD - 0.03); S.add(D.cut);
  D.tin = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.018, 0.0025), new THREE.MeshStandardMaterial({ color: 0xb8b4aa, metalness: 0.9, roughness: 0.25 })); D.tin.castShadow = true; S.add(D.tin);
  D.filings = particles(120, V(0.06, 0.5, 0.06), 0.006, 0.4, "snow"); D.filings.material.uniforms.uCol.value.set(0.9, 0.85, 0.75); D.filings.material.uniforms.uOrigin.value.set(DX - WW + 0.16, WY - 0.56, -HD + 0.0); S.add(D.filings);
  D.sky = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 1.2), glow(0x8aa0d0, 2.6)); D.sky.position.set(DX, WY, -HD - 0.4); S.add(D.sky);
  D.hemi = new THREE.HemisphereLight(0x3a4660, 0x101214, 0.4); S.add(D.hemi);
  D.moon = new THREE.SpotLight(0xa9c0ff, 160, 12, 0.3, 0.5, 1.4); D.moon.position.set(DX, WY + 0.3, -HD - 1.2); D.moon.target.position.set(DX + 0.1, 0, 0.5); S.add(D.moon, D.moon.target);
  D.moon.castShadow = true; D.moon.shadow.mapSize.set(1024, 1024); D.moon.shadow.bias = -0.0006;
  D.fill = new THREE.PointLight(0x8a9ac8, 5, 7, 2); D.fill.position.set(DX, 1.5, 1.6); S.add(D.fill);
  D.WY = WY; D.HD = HD; D.WW = WW;
}

// =====================================================================
// SET G: Sapporo — oklopljeni plafon, rupa u podu, tunel
// =====================================================================
const G = {};
const GX = 600, TZ = 30;
async function buildG() {
  const S = SETS.G;
  for (const x of [-1, 1]) for (const z of [-1, 1]) await put("v", "Floor_WoodDark", "G", GX + x, 0, z, 0);
  for (const x of [-1, 1]) await put("v", "Wall_Plaster_Straight", "G", GX + x, 0, -2, 0);
  for (const z of [-1, 1]) { await put("v", "Wall_Plaster_Straight", "G", GX - 2, 0, z, Math.PI / 2); await put("v", "Wall_Plaster_Straight", "G", GX + 2, 0, z, -Math.PI / 2); }
  await put("v", "Wall_Plaster_Door_Flat", "G", GX - 1, 0, 2, Math.PI); await put("v", "Wall_Plaster_Straight", "G", GX + 1, 0, 2, Math.PI);
  for (let x = -1.5; x <= 1.51; x += 1) for (let z = -1.5; z <= 1.51; z += 1) rivetPlate(0.98, 0.98, 0.04, S, V(GX + x, 2.98, z), 0, Math.PI / 2);
  for (let x = -2; x <= 2.01; x += 1) { const beam = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.12, 4), plateMat); beam.position.set(GX + x, 2.92, 0); beam.castShadow = true; S.add(beam); }
  const holeM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uR: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uR; varying vec2 vUv; void main(){ vec2 c = vUv-0.5; float d = length(c*vec2(1.0,1.3))*2.0/uR; float a = smoothstep(1.0, 0.75, d); vec3 col = mix(vec3(0.0), vec3(0.16,0.1,0.06), smoothstep(0.2, 1.0, d)); gl_FragColor = vec4(col, a); }` });
  G.holeM = holeM;
  G.hole = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.9), holeM); G.hole.rotation.x = -Math.PI / 2; G.hole.position.set(GX + 0.5, 0.015, -0.75); S.add(G.hole);
  G.pile = new THREE.Mesh(new THREE.SphereGeometry(0.3, 18, 10), dirtMat); G.pile.scale.set(1, 0.3, 0.8); G.pile.position.set(GX + 1.2, 0.0, -0.4); G.pile.castShadow = G.pile.receiveShadow = true; S.add(G.pile);
  const plankM = new THREE.MeshStandardMaterial({ color: 0x3a2a1e, roughness: 0.9 });
  for (let i = 0; i < 4; i++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.02, 0.12), plankM); pl.position.set(GX - 0.3 + i * 0.12, 0.012 + i * 0.012, 0.35 - i * 0.05); pl.rotation.y = 0.3 + i * 0.4; pl.castShadow = true; S.add(pl); }
  await put("p", "Bed_Twin2", "G", GX - 1.3, 0, -0.6, 0, [0.52, 0.78, 0.82]);
  G.hemi = new THREE.HemisphereLight(0x3a4058, 0x141210, 0.6); S.add(G.hemi);
  G.key = new THREE.SpotLight(0xffc890, 40, 10, 0.7, 0.7, 1.6); G.key.position.set(GX - 1.2, 2.6, 1.6); G.key.target.position.set(GX + 0.5, 0, -0.5); S.add(G.key, G.key.target);
  G.key.castShadow = true; G.key.shadow.mapSize.set(1536, 1536); G.key.shadow.bias = -0.0005;
  G.cool = new THREE.PointLight(0x8aa0d8, 5, 6, 2); G.cool.position.set(GX + 1.5, 2.2, -1.5); S.add(G.cool);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), glow(0xffd2a0, 6)); bulb.position.copy(G.key.position); S.add(bulb);
  // tunel
  const tg = new THREE.CylinderGeometry(0.6, 0.6, 12, 24, 30, true); tg.rotateX(Math.PI / 2);
  const tp = tg.attributes.position;
  for (let i = 0; i < tp.count; i++) { const x = tp.getX(i), y = tp.getY(i), z = tp.getZ(i); const a = Math.atan2(y, x); const n = vnoise(z * 2.5 + 3, a * 3 + 10, 7) * 0.14 + vnoise(z * 7, a * 8 + 10, 8) * 0.05; const f = 1 + n - 0.08; tp.setXYZ(i, x * f, y * f, z); }
  tg.computeVertexNormals();
  const tm = new THREE.MeshStandardMaterial({ color: 0xffffff, map: dirtTex.clone(), roughness: 1, side: THREE.BackSide }); tm.map.repeat.set(4, 6); tm.map.needsUpdate = true;
  G.tunnel = new THREE.Mesh(tg, tm); G.tunnel.position.set(GX, 0.5, TZ); G.tunnel.receiveShadow = true; S.add(G.tunnel);
  G.exitGlow = new THREE.Mesh(new THREE.CircleGeometry(0.62, 24), glow(0x9ab0e8, 1.6)); G.exitGlow.position.set(GX, 0.5, TZ - 5.9); S.add(G.exitGlow);
  G.exitL = new THREE.SpotLight(0xa9c0ff, 30, 12, 0.6, 0.8, 1.4); G.exitL.position.set(GX, 0.6, TZ - 6.2); G.exitL.target.position.set(GX, 0.2, TZ + 2); S.add(G.exitL, G.exitL.target);
  G.exitL.castShadow = true; G.exitL.shadow.mapSize.set(1024, 1024);
  G.candle = new THREE.PointLight(0xffa060, 1.2, 4, 2); G.candle.position.set(GX + 0.25, 0.25, TZ + 3.2); S.add(G.candle);
}

// =====================================================================
// KADROVI
// [start, end, set, camFrom, lookFrom, camTo, lookTo, fov, focus, aperture, extra]
// =====================================================================
const PRB = V(BX - 1.3, 0.16, -0.3);
const SEATF = V(PARK.x, 0.08, PARK.z - 0.55), SEATC = V(PARK.x, 0.08, PARK.z + 0.55);
const gy = (x, z, dy = 0) => V(x, groundY(x, z) + dy, z);
// Šabloni kadrova: [set, camFrom, lookFrom, camTo, lookTo, fov, focus, aperture, extra]
// Vremena u extra (open, pull, hatch, blackout, flash, from, holeGrow) su udeo kadra 0..1.
const TORCH_GD = ["gd", "Idle_Torch_Loop", V(-6, 0, 11.4), 0.3, { torch: 1 }];
const TPL = {
  aerial: ["A", V(-6, 38, 62), V(0, 2, -2), V(-3, 24, 44), V(0, 3, -1), 34, null, 0.00004, { mode: "night", cast: [TORCH_GD] }],
  aerial2: ["A", V(26, 30, -46), V(0, 2, 0), V(20, 24, -38), V(0, 3, 0), 36, null, 0.00004, { mode: "night" }],
  aerialEnd: ["A", V(-3, 24, 44), V(0, 3, -1), V(-4, 27, 48), V(0, 2, -1), 34, null, 0.00004, { mode: "night", cast: [TORCH_GD] }],
  aerialQuiet: ["A", V(40, 30, 64), V(0, 0, 22), V(35, 27, 58), V(0, 0, 20), 38, null, 0.00004, { mode: "night" }],
  bFace: ["B", null, null, null, null, 32, "head:pr", 0.0014, { cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9]], rel: ["pr", [0.95, 0.35, -0.02], [0.82, 0.3, -0.03], -0.04] }],
  bFace2: ["B", null, null, null, null, 30, "head:pr", 0.0016, { cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.6 }]], rel: ["pr", [0.7, -0.35, 0.0], [0.62, -0.3, -0.01], -0.04] }],
  bFaceDim: ["B", null, null, null, null, 32, "head:pr", 0.0014, { bMode: "dim", cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.5 }]], rel: ["pr", [0.9, 0.6, 0.0], [0.8, 0.5, -0.02], -0.04] }],
  gate: ["A", V(9, 1.2, 30), V(0, 5, 9), V(7, 1.5, 24), V(0, 5.5, 9), 38, V(0, 3, 10), 0.00025, { mode: "night", cast: [TORCH_GD] }],
  gateDay: ["A", V(-8, 1.3, 29), V(0, 4.5, 9), V(-6, 1.5, 23), V(0, 5, 9), 38, V(0, 3, 10), 0.00025, { mode: "day" }],
  guardWalk: ["A", null, null, null, null, 36, "head:gd", 0.0009, { mode: "night", cast: [["gd", "Walk_Loop", null, Math.PI / 2, { walk: [V(-10.5, 0, 11.6), V(-6.0, 0, 11.6), 1.2], torch: 1 }]], rel: ["gd", [3.2, -0.75, -0.15], [2.8, -0.55, -0.12], -0.25] }],
  guardWalk2: ["A", null, null, null, null, 34, "head:gd", 0.0009, { mode: "night", cast: [["gd", "Walk_Loop", null, -Math.PI / 2, { walk: [V(6.0, 0, 11.7), V(1.5, 0, 11.7), 1.1], torch: 1 }]], rel: ["gd", [2.6, 0.6, 0.1], [2.3, 0.4, 0.05], -0.15] }],
  lockPull: ["B", V(BX + 0.88, 1.02, 2.55), V(BX + 0.62, 1.0, 2.06), V(BX + 0.8, 1.04, 2.5), V(BX - 0.6, 1.1, 0.0), 30, "pull", 0.0016, { cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9]], pull: [0.24, 0.71] }],
  lockClose: ["B", V(BX + 0.86, 1.06, 2.42), V(BX + 0.62, 0.99, 2.06), V(BX + 0.82, 1.04, 2.36), V(BX + 0.62, 0.99, 2.06), 30, "lock", 0.0022, { bMode: "dim" }],
  cellWide: ["B", V(BX + 1.7, 1.6, 3.8), V(BX - 0.8, 0.9, 0.2), V(BX + 1.5, 1.55, 3.5), V(BX - 0.8, 0.9, 0.0), 38, "head:pr", 0.0008, { cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.5 }]] }],
  cig: ["C", V(CX + 0.21, 0.875, 0.2), V(CX + 0.05, 0.836, 0.025), V(CX + 0.17, 0.865, 0.16), V(CX + 0.05, 0.837, 0.025), 28, V(CX + 0.06, 0.835, 0.03), 0.006, {}],
  cigEnd: ["C", V(CX + 0.19, 0.87, 0.18), V(CX + 0.05, 0.84, 0.025), V(CX + 0.26, 0.9, 0.26), V(CX + 0.05, 0.85, 0.025), 28, V(CX + 0.06, 0.835, 0.03), 0.006, {}],
  table: ["C", V(CX + 1.0, 1.3, 1.1), V(CX, 0.85, -0.05), V(CX + 0.85, 1.22, 0.95), V(CX, 0.85, -0.05), 34, V(CX - 0.3, 0.9, -0.1), 0.0012, {}],
  table2: ["C", V(CX + 0.32, 0.96, 0.48), V(CX - 0.12, 0.82, 0.16), V(CX + 0.26, 0.93, 0.42), V(CX - 0.12, 0.82, 0.16), 30, V(CX - 0.12, 0.82, 0.18), 0.004, {}],
  street: ["A", V(0.5, 2.0, 64), V(0, 2.0, 30), V(0.2, 1.9, 58), V(0, 2.2, 28), 40, V(-3, 2, 40), 0.0002, { mode: "night" }],
  streetDay: ["A", V(-1.0, 2.4, 62), V(0, 2.2, 30), V(-0.6, 2.2, 56), V(0, 2.2, 28), 40, V(-3, 2, 40), 0.0002, { mode: "day" }],
  streetYoung: ["A", V(0.7, 1.6, 27.5), V(0.2, 1.4, 40), V(0.6, 1.6, 29), V(0.2, 1.4, 42), 38, "head:civ", 0.0005, { mode: "dawn", cast: [["civ", "Walk_Loop", null, 0, { walk: [V(0.3, 0, 30.5), V(0.3, 0, 40), 1.15] }]] }],
  houseNight: ["A", V(1.2, 1.8, 47.2), V(5, 1.5, 46), V(1.9, 1.7, 46.8), V(5, 1.5, 46), 40, V(5, 1.5, 46), 0.0004, { mode: "night" }],
  burglary: ["A", V(-1.0, 1.5, 36.0), V(-4.6, 1.5, 41.5), V(-0.8, 1.5, 37.0), V(-4.6, 1.5, 42.5), 38, "head:civ", 0.0006, { mode: "night", cast: [["civ", "Walk_Loop", null, 0, { walk: [V(-3.2, 0, 38.5), V(-3.2, 0, 45), 0.9] }]] }],
  bTalk: ["B", V(BX + 0.15, 1.72, 3.8), V(BX - 0.4, 1.45, 0.6), V(BX + 0.1, 1.7, 3.55), V(BX - 0.4, 1.48, 0.6), 34, "head:pr", 0.0009, { cast: [["pr", "Idle_Talking_Loop", V(BX - 0.35, 0, 0.6), 0.12], ["gd", "Idle_Loop", V(BX + 0.8, 0, 2.75), Math.PI - 0.3]] }],
  bMorningTalk: ["B", V(BX + 0.15, 1.72, 3.8), V(BX - 0.4, 1.45, 0.6), V(BX + 0.25, 1.7, 3.6), V(BX - 0.3, 1.48, 0.6), 34, "head:pr", 0.0009, { bMode: "morning", cast: [["pr", "Idle_Loop", V(BX - 0.35, 0, 0.6), 0.12], ["gd", "Idle_Talking_Loop", V(BX + 0.8, 0, 2.75), Math.PI - 0.3]] }],
  bMorningSit: ["B", null, null, null, null, 34, "head:pr", 0.0012, { bMode: "morning", cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.5 }]], rel: ["pr", [1.3, 0.55, 0.0], [1.1, 0.45, -0.02], -0.06] }],
  bListen: ["B", null, null, null, null, 34, "head:pr", 0.0014, { cast: [["pr", "Sitting_Idle_Loop", V(BX - 0.3, 0.07, 1.42), Math.PI / 2 + 0.15], ["gd", "Walk_Loop", null, -Math.PI / 2, { walk: [V(BX + 4.5, 0, 4.0), V(BX - 3.0, 0, 4.0), 1.25] }]], rel: ["pr", [0.95, 0.75, 0.0], [0.82, 0.62, 0.0], -0.04] }],
  boots: ["B", V(BX - 1.6, 0.22, 3.55), V(BX + 1.5, 0.2, 4.1), V(BX - 1.4, 0.22, 3.55), V(BX + 0.6, 0.22, 4.1), 40, "feet:gd", 0.0025, { cast: [["gd", "Walk_Loop", null, -Math.PI / 2, { walk: [V(BX + 4.0, 0, 4.15), V(BX - 1.0, 0, 4.15), 1.25] }]] }],
  corridor: ["B", V(BX + 0.2, 1.55, 1.2), V(BX + 0.4, 1.5, 6), V(BX + 0.25, 1.55, 1.55), V(BX + 0.4, 1.55, 6), 44, V(BX + 0.4, 1.4, 5.5), 0.0006, { bMode: "dim" }],
  beat: ["B", V(BX + 0.35, 1.5, 1.85), V(BX - 0.2, 1.2, 0.75), V(BX + 0.3, 1.45, 1.75), V(BX - 0.25, 1.15, 0.75), 38, "head:pr", 0.0012, { bMode: "dim", shake: 0.004, cast: [["pr", "Hit_Chest", V(BX - 0.55, 0, 0.75), Math.PI / 2, { once: 1, rate: 0.7, off: 0.1 }], ["gd", "Punch_Cross", V(BX + 0.25, 0, 0.75), -Math.PI / 2, { once: 1, rate: 0.8 }]] }],
  cold: ["B", null, null, null, null, 34, "head:pr", 0.0012, { bMode: "dim", shake: 0.0012, cast: [["pr", "Idle_Loop", V(BX - 0.3, 0, 0.4), 0.3, { rate: 0.4 }]], rel: ["pr", [1.6, 0.3, -0.2], [1.3, 0.25, -0.15], -0.2] }],
  lockPick: ["B", V(BX + 0.84, 1.05, 2.34), V(BX + 0.62, 0.99, 2.06), V(BX + 0.8, 1.03, 2.28), V(BX + 0.62, 0.99, 2.06), 30, "lock", 0.0022, { wire: 1, open: 0.72, cast: [["pr", "Idle_Loop", V(BX + 0.45, 0, 1.6), 0, { rate: 0.6 }]] }],
  sprint: ["A", V(1.5, 1.4, 30), V(0, 1.4, 45), V(1.2, 1.5, 32), V(0, 1.4, 47), 38, "head:pr", 0.0004, { mode: "dawn", cast: [["pr", "Sprint_Loop", null, 0, { walk: [V(0.5, 0, 32.5), V(0.5, 0, 48), 6.0] }]] }],
  cuffsB: ["B", null, null, null, null, 30, "cuff", 0.003, { cuffs: 1, cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9]], relB: ["pr", "hand_r", [0.55, 0.6, 0.18], [0.45, 0.5, 0.14], 0.03] }],
  rainWall: ["A", V(-24, 2.2, 6), V(-14, 4, -2), V(-22, 2.4, 4.5), V(-14, 4.2, -2), 40, V(-14, 4, 0), 0.0002, { mode: "rain" }],
  dStand: ["D", V(DX, 1.55, 2.6), V(DX, 1.4, -0.5), V(DX, 1.55, 1.7), V(DX, 1.5, -0.5), 44, "head:pr", 0.0007, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0]] }],
  dWall: ["D", V(DX + 0.1, 0.45, 1.7), V(DX, 1.7, -0.3), V(DX + 0.08, 0.5, 1.4), V(DX, 1.9, -0.3), 50, "head:pr", 0.0008, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0, { rate: 0.5 }]] }],
  dWallUp: ["D", V(DX + 0.05, 0.4, 0.6), V(DX, 4, -0.4), V(DX + 0.05, 0.4, 0.5), V(DX, 7, -0.6), 64, V(DX, 4, -0.5), 0.0002, {}],
  dTilt: ["D", V(DX, 1.4, 1.4), V(DX, 2.4, -0.6), V(DX, 1.45, 1.3), V(DX, 6.2, -0.85), 50, V(DX, 6.3, -0.85), 0.0002, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0]] }],
  dClimb: ["D", V(DX + 0.05, 2.1, 2.2), V(DX, 2.0, -0.2), V(DX + 0.05, 5.4, 2.0), V(DX, 5.4, -0.2), 46, "head:pr", 0.0006, { climb: [0.75, 4.2], cast: [["pr", "Sitting_Idle_Loop", V(DX - 0.2, 0.75, 0), Math.PI / 2, { rate: 0.5 }]] }],
  dClimbLow: ["D", V(DX + 0.05, 1.2, 1.9), V(DX, 1.6, -0.2), V(DX + 0.05, 2.2, 1.8), V(DX, 2.6, -0.2), 46, "head:pr", 0.0006, { climb: [0.2, 1.2], cast: [["pr", "Sitting_Idle_Loop", V(DX - 0.2, 0.2, 0), Math.PI / 2, { rate: 0.5 }]] }],
  dSaw: ["D", V(DX + 0.06, 6.12, -0.2), V(DX - 0.05, 6.3, -0.88), V(DX + 0.04, 6.14, -0.3), V(DX - 0.05, 6.3, -0.88), 38, "tin", 0.003, { saw: 1 }],
  dSaw2: ["D", V(DX - 0.12, 6.2, -0.5), V(DX - 0.03, 6.29, -0.88), V(DX - 0.1, 6.22, -0.58), V(DX - 0.03, 6.29, -0.88), 30, "tin", 0.004, { saw: 1 }],
  rainTower: ["A", V(-26, 4, 4), V(-14, 7, -2), V(-23, 3.6, 2), V(-14, 7.5, -4), 40, V(-14, 7, -2), 0.0002, { mode: "rain", flash: [0.4, 0.84] }],
  rainWalk: ["A", V(-14.9, 1.7, 2.6), V(-19, 1.2, -0.8), V(-15.3, 1.7, 2.3), V(-21, 1.1, -1.6), 40, "head:pr", 0.0006, { mode: "rain", flash: [0.3], cast: [["pr", "Walk_Loop", null, -Math.PI / 2 - 0.4, { walk: [V(-15.6, 0, 0.6), V(-22, 0, -2.2), 1.1] }]] }],
  doorKnock: ["A", V(1.4, 1.7, 28.4), V(5, 1.4, 34), V(1.8, 1.7, 29.2), V(5, 1.4, 34), 38, "head:civ", 0.0006, { mode: "night", cast: [["civ", "Walk_Loop", null, 0.74, { walk: [V(1.2, 0, 30.2), V(4.3, 0, 33.6), 1.1] }]] }],
  doorTalk: ["A", V(3.1, 1.75, 35.1), V(5.1, 1.55, 34), V(3.3, 1.72, 34.95), V(5.1, 1.55, 34), 36, "head:host", 0.0012, { mode: "night", cast: [["civ", "Idle_Talking_Loop", V(4.35, 0, 34), Math.PI / 2], ["host", "Idle_Loop", V(5.2, 0, 34), -Math.PI / 2]] }],
  doorFace: ["A", null, null, null, null, 32, "head:civ", 0.0016, { mode: "night", cast: [["civ", "Idle_Talking_Loop", V(4.35, 0, 34), Math.PI / 2, { rate: 0.8 }], ["host", "Idle_Loop", V(5.2, 0, 34), -Math.PI / 2]], rel: ["civ", [0.95, 0.5, 0.02], [0.82, 0.42, 0.02], -0.03] }],
  hostFace: ["A", null, null, null, null, 32, "head:host", 0.0016, { mode: "night", cast: [["civ", "Idle_Loop", V(4.35, 0, 34), Math.PI / 2], ["host", "Idle_Loop", V(5.2, 0, 34), -Math.PI / 2, { rate: 0.5 }]], rel: ["host", [0.95, -0.5, 0.02], [0.8, -0.42, 0.02], -0.03] }],
  north: ["A", V(4, 16, -22), V(0, 2, -80), V(3, 14, -34), V(0, 1, -95), 44, null, 0.00003, { mode: "night", heavy: 1 }],
  wideSnow: ["A", V(30, 20, 34), V(0, 2, -1), V(25, 16, 28), V(0, 2, -1), 40, null, 0.00005, { mode: "night", heavy: 1 }],
  laborWall: ["A", V(7, 1.5, 18.5), V(0, 0.8, 12.6), V(5.8, 1.6, 17.6), V(0, 0.8, 12.6), 38, V(0, 0.8, 12.6), 0.0004, { mode: "dawn", cast: [["pr", "Fixing_Kneeling", V(-2.5, 0, 12.6), 0.2], ["pr2", "Fixing_Kneeling", V(0.2, 0, 12.4), -0.3, { off: 1.4 }], ["pr3", "Fixing_Kneeling", V(2.8, 0, 12.8), 0.5, { off: 2.6 }], ["gd", "Idle_Torch_Loop", V(1.5, 0, 15.2), Math.PI + 0.3, { torch: 1 }]] }],
  laborForest: ["A", gy(16.6, 1.5, 2.2), gy(21.5, -8.5, 0.6), gy(16.9, 0.6, 2.1), gy(21.5, -8.5, 0.6), 38, gy(21.5, -8.5, 0.8), 0.0004, { mode: "day", cast: [["pr", "Fixing_Kneeling", gy(21, -7.5), 2.6], ["pr2", "Fixing_Kneeling", gy(23, -9.2), 2.2, { off: 1.6 }], ["pr3", "Crouch_Idle_Loop", gy(20.2, -9.8), 2.9]] }],
  laborForest2: ["A", gy(24.6, -3.6, 1.25), gy(21.4, -8.4, 0.7), gy(24.2, -3.9, 1.2), gy(21.4, -8.4, 0.7), 34, "head:pr", 0.0008, { mode: "day", cast: [["pr", "Fixing_Kneeling", gy(21, -7.5), 2.6], ["pr2", "Fixing_Kneeling", gy(23, -9.2), 2.2, { off: 1.6 }], ["pr3", "Crouch_Idle_Loop", gy(20.2, -9.8), 2.9]] }],
  spin: ["A", V(0, 48, -1.4), V(0, 0, -1.5), V(0, 36, -1.4), V(0, 0, -1.5), 46, null, 0.00002, { mode: "night", spin: 1 }],
  cuffs2: ["B", null, null, null, null, 28, "cuff", 0.0032, { cuffs: 1, cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9]], relB: ["pr", "hand_r", [0.42, 0.9, 0.16], [0.34, 0.8, 0.12], 0.02] }],
  miso: ["B", null, null, null, null, 28, "cuff", 0.0032, { cuffs: 1, bowl: 1, cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.4 }]], relB: ["pr", "hand_r", [0.4, 1.4, 0.12], [0.34, 1.3, 0.1], 0.04] }],
  rust: ["B", null, null, null, null, 26, "cuff", 0.004, { cuffs: 1, rust: [0.15, 1.0], cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9, { rate: 0.3 }]], relB: ["pr", "hand_r", [0.36, 0.9, 0.08], [0.3, 0.75, 0.07], 0.0] }],
  summer: ["A", V(-24, 18, 30), V(0, 2, -1), V(-19, 14, 24), V(0, 2, -1), 40, null, 0.00005, { mode: "summer", blackout: 0.6 }],
  hit: ["B", null, null, null, null, 34, "head:pr", 0.0012, { bMode: "dim", cuffs: 1, rust: [1, 1], cast: [["pr", "Hit_Chest", V(BX - 0.5, 0, 0.3), 0.9, { rate: 0.35, once: 1 }]], rel: ["pr", [0.9, 0.5, 0.05], [0.78, 0.4, 0.05], -0.08], shake: 0.006 }],
  hatch: ["B", V(BX - 0.55, 0.9, 0.0), V(BX - 0.9, 3.0, -1.0), V(BX - 0.6, 0.95, -0.1), V(BX - 0.9, 3.0, -1.0), 44, V(BX - 0.9, 3.0, -1.0), 0.0008, { bMode: "dim", hatch: [0.1, 0.42], cast: [["pr", "Jump_Loop", null, 0.9, { walk: [V(BX - 0.95, 1.0, -1.0), V(BX - 0.9, 3.4, -1.0), 1.4], from: 0.42 }]] }],
  morningCuffs: ["B", V(BX + 0.95, 0.45, 0.85), V(BX + 0.48, 0.02, 0.2), V(BX + 0.82, 0.38, 0.7), V(BX + 0.48, 0.02, 0.2), 30, V(BX + 0.48, 0.02, 0.2), 0.0025, { bMode: "morning", floorCuffs: 1, rust: [1, 1], hatchOpen: 1 }],
  mountainWide: ["A", V(CAMP.x + 13, 6.5, CAMP.z + 15), V(CAMP.x, 0.6, CAMP.z), V(CAMP.x + 11, 5.8, CAMP.z + 13), V(CAMP.x, 0.6, CAMP.z), 38, V(CAMP.x, 0.6, CAMP.z), 0.0001, { mode: "night", fire: 1, fogD: 0.016, cast: [["fug", "Sitting_Idle_Loop", V(CAMP.x - 1.15, -0.06, CAMP.z + 0.2), Math.PI / 2 + 0.2]] }],
  camp: ["A", V(CAMP.x - 3.6, 1.4, CAMP.z + 3.4), V(CAMP.x, 0.7, CAMP.z), V(CAMP.x - 3.0, 1.3, CAMP.z + 2.8), V(CAMP.x, 0.8, CAMP.z), 40, V(CAMP.x - 0.9, 1.0, CAMP.z + 0.2), 0.0007, { mode: "night", fire: 1, fogD: 0.02, cast: [["fug", "Sitting_Idle_Loop", V(CAMP.x - 1.15, -0.06, CAMP.z + 0.2), Math.PI / 2 + 0.2]] }],
  campFace: ["A", null, null, null, null, 32, "head:fug", 0.0016, { mode: "night", fire: 1, fogD: 0.02, cast: [["fug", "Sitting_Idle_Loop", V(CAMP.x - 1.15, -0.06, CAMP.z + 0.2), Math.PI / 2 + 0.2, { rate: 0.5 }]], rel: ["fug", [0.95, 0.55, 0.0], [0.82, 0.45, 0.0], -0.04] }],
  mine: ["G", V(GX + 0.15, 0.62, TZ + 3.7), V(GX, 0.42, TZ + 1.4), V(GX + 0.12, 0.6, TZ + 3.4), V(GX, 0.42, TZ + 1.4), 44, "head:fug", 0.0012, { cast: [["fug", "Crouch_Idle_Loop", V(GX, -0.05, TZ + 1.5), 0]] }],
  townLights: ["A", gy(-29, 70, 2.0), V(0, 2, 42), gy(-28, 69, 1.9), V(0, 2, 42), 40, V(0, 2, 42), 0.0001, { mode: "night", cast: [["fug", "Idle_Loop", gy(-26.2, 67.5), 2.3]] }],
  fugWalk: ["A", null, null, null, null, 36, "head:fug", 0.0009, { mode: "night", fogD: 0.02, cast: [["fug", "Walk_Loop", null, 0.4, { walk: [V(CAMP.x + 1.5, 0, CAMP.z + 1.5), V(CAMP.x + 4.5, 0, CAMP.z + 8.5), 1.0] }]], rel: ["fug", [3.0, 0.3, 0.05], [2.5, 0.25, 0.05], -0.15] }],
  farm: ["A", V(FARM.x - 4.2, 1.5, FARM.z + 2.6), V(FARM.x, 1.1, FARM.z - 0.4), V(FARM.x - 3.6, 1.4, FARM.z + 2.0), V(FARM.x, 1.0, FARM.z - 0.4), 38, V(FARM.x, 1.0, FARM.z - 0.4), 0.0006, { mode: "night", fogD: 0.018, cast: [["fug", "Punch_Cross", V(FARM.x - 0.55, 0, FARM.z - 0.3), Math.PI / 2, { once: 1, rate: 0.8 }], ["farmer", "Death01", V(FARM.x + 0.45, 0, FARM.z - 0.3), -Math.PI / 2, { once: 1, off: -0.6, rate: 0.9 }]] }],
  farm2: ["A", V(FARM.x + 0.2, 0.7, FARM.z + 1.6), V(FARM.x + 1.2, 0.2, FARM.z - 0.4), V(FARM.x + 0.3, 0.65, FARM.z + 1.4), V(FARM.x + 1.2, 0.2, FARM.z - 0.4), 36, V(FARM.x + 1.2, 0.2, FARM.z - 0.4), 0.0012, { mode: "night", fogD: 0.018, cast: [["farmer", "Death01", V(FARM.x + 0.45, 0, FARM.z - 0.3), -Math.PI / 2, { once: 1, off: 5 }], ["fug", "Idle_Loop", V(FARM.x - 0.55, 0, FARM.z - 0.3), Math.PI / 2]] }],
  gCeil: ["G", V(GX + 0.9, 1.0, 1.2), V(GX + 0.2, 3.0, -0.4), V(GX + 0.85, 1.0, 1.0), V(GX - 0.1, 3.0, -0.7), 58, V(GX, 2.95, -0.4), 0.0003, { cast: [["pr", "Idle_Loop", V(GX - 0.3, 0, 0.3), -0.6]] }],
  gCeil2: ["G", V(GX - 0.6, 1.4, 1.3), V(GX + 0.6, 2.9, -0.8), V(GX - 0.5, 1.35, 1.1), V(GX + 0.9, 2.9, -0.6), 54, V(GX + 0.6, 2.95, -0.7), 0.0003, {}],
  gGuard: ["G", V(GX + 1.4, 1.6, -1.2), V(GX - 0.8, 1.1, 0.8), V(GX + 1.3, 1.55, -1.0), V(GX - 0.8, 1.1, 0.8), 40, "head:gd", 0.0008, { cast: [["gd", "Idle_Loop", V(GX - 1.0, 0, 1.75), Math.PI], ["pr", "Sitting_Idle_Loop", V(GX - 1.3, -0.05, -0.3), 0, { rate: 0.5 }]] }],
  gCuffs: ["G", null, null, null, null, 30, "cuff", 0.003, { cuffs: 1, cast: [["pr", "Sitting_Idle_Loop", V(GX - 1.3, -0.05, -0.3), 0]], relB: ["pr", "hand_r", [0.5, 0.6, 0.15], [0.42, 0.5, 0.12], 0.03] }],
  gKneel: ["G", V(GX + 1.4, 2.4, 1.6), V(GX + 0.4, 0.2, -0.4), V(GX + 1.2, 2.1, 1.3), V(GX + 0.4, 0.2, -0.5), 44, "head:pr", 0.0008, { hole: 1, cast: [["pr", "Fixing_Kneeling", V(GX + 0.5, 0, -0.1), Math.PI]] }],
  gBowl: ["G", null, null, null, null, 32, "bowl", 0.0028, { hole: 1, holeGrow: [0, 1], bowlHand: 1, cast: [["pr", "Fixing_Kneeling", V(GX + 0.5, 0, -0.1), Math.PI]], relB: ["pr", "hand_r", [0.55, -0.9, 0.25], [0.48, -0.8, 0.2], -0.05] }],
  gEmpty: ["G", V(GX - 1.3, 1.75, 1.45), V(GX + 0.5, 0.0, -0.7), V(GX - 1.1, 1.65, 1.3), V(GX + 0.5, 0.0, -0.7), 42, V(GX + 0.5, 0.0, -0.7), 0.0006, { hole: 1, holeR: 1 }],
  tunnel: ["G", V(GX + 0.1, 0.55, TZ + 4.2), V(GX, 0.35, TZ), V(GX + 0.1, 0.55, TZ + 3.6), V(GX, 0.35, TZ - 1), 46, "head:pr", 0.0009, { cast: [["pr", "Crouch_Fwd_Loop", null, Math.PI, { walk: [V(GX, -0.05, TZ + 2.4), V(GX, -0.05, TZ + 0.4), 1.0] }]] }],
  tunnelExit: ["G", V(GX + 0.05, 0.5, TZ + 1.0), V(GX, 0.5, TZ - 5.9), V(GX + 0.05, 0.5, TZ - 1.5), V(GX, 0.5, TZ - 5.9), 44, V(GX, 0.5, TZ - 5.5), 0.0003, {}],
  park: ["A", V(PARK.x - 7.5, 2.6, PARK.z + 2.5), V(PARK.x, 0.9, PARK.z), V(PARK.x - 6.4, 2.3, PARK.z + 2.1), V(PARK.x, 0.9, PARK.z), 40, V(PARK.x, 1.0, PARK.z), 0.0003, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2]] }],
  copWalk: ["A", V(PARK.x - 4.4, 1.6, PARK.z - 2.6), V(PARK.x, 1.1, PARK.z + 1.5), V(PARK.x - 4.0, 1.6, PARK.z - 2.4), V(PARK.x, 1.1, PARK.z + 1.8), 40, "head:cop", 0.0005, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2], ["cop", "Walk_Loop", null, Math.PI, { walk: [V(PARK.x - 0.9, 0, PARK.z + 4.5), V(PARK.x - 0.9, 0, PARK.z + 2.4), 1.2] }]] }],
  copSit: ["A", V(PARK.x - 3.0, 1.25, PARK.z + 1.6), V(PARK.x, 0.95, PARK.z), V(PARK.x - 2.8, 1.2, PARK.z + 1.4), V(PARK.x, 0.95, PARK.z), 38, "head:cop", 0.0006, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2], ["cop", "Sitting_Enter", SEATC.clone().setY(0.0), -Math.PI / 2, { once: 1, off: 0.2 }]] }],
  belt: ["A", null, null, null, null, 34, "cuffBelt", 0.002, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2], ["cop", "Sitting_Idle_Loop", SEATC, -Math.PI / 2]], relB: ["cop", "pelvis", [0.85, -0.25, 0.15], [0.72, -0.2, 0.12], 0.0] }],
  cigHand: ["A", null, null, null, null, 32, "pullCig", 0.0024, { mode: "day", cigHand: 1, pull: [0.39, 0.71], cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2], ["cop", "Sitting_Talking_Loop", SEATC, -Math.PI / 2 - 0.3, { rate: 0.6 }]], relB: ["cop", "hand_r", [0.55, -1.4, 0.1], [0.48, -1.5, 0.08], 0.0] }],
  fugFace: ["A", null, null, null, null, 30, "head:fug", 0.0016, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2, { rate: 0.5 }], ["cop", "Sitting_Idle_Loop", SEATC, -Math.PI / 2 - 0.3]], rel: ["fug", [0.9, -0.55, 0.02], [0.75, -0.45, 0.02], -0.03] }],
  fugFace2: ["A", null, null, null, null, 28, "head:fug", 0.0018, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", SEATF, -Math.PI / 2, { rate: 0.3 }], ["cop", "Sitting_Idle_Loop", SEATC, -Math.PI / 2 - 0.3]], rel: ["fug", [0.62, -0.2, 0.0], [0.55, -0.15, 0.0], -0.03] }],
  parkWide: ["A", V(PARK.x - 3.2, 1.3, PARK.z + 0.6), V(PARK.x, 1.0, PARK.z), V(PARK.x - 7.5, 2.4, PARK.z + 1.4), V(PARK.x, 1.0, PARK.z), 38, V(PARK.x, 1.0, PARK.z), 0.0004, { mode: "day", cast: [["fug", "Sitting_Talking_Loop", SEATF, -Math.PI / 2 + 0.3, { rate: 0.7 }], ["cop", "Sitting_Idle_Loop", SEATC, -Math.PI / 2 - 0.3]] }],
  release: ["A", V(-4.6, 1.5, 22.5), V(0, 1.4, 14), V(-4.2, 1.5, 21.8), V(0, 1.5, 18), 36, "head:civ", 0.0007, { mode: "day", cast: [["civ", "Walk_Loop", null, 0, { walk: [V(0.1, 0, 11.2), V(0.1, 0, 21), 1.0] }]] }],
  homeDoor: ["A", V(0.9, 1.6, 26.6), V(-5, 1.4, 32), V(0.6, 1.6, 27.2), V(-5, 1.4, 32), 38, "head:civ", 0.0006, { mode: "dawn", cast: [["civ", "Walk_Loop", null, -0.87, { walk: [V(-0.8, 0, 28.8), V(-4.3, 0, 31.8), 1.0] }]] }],
  museum: ["B", V(BX + 0.9, 1.2, 1.6), V(BX - 0.2, 2.4, -0.4), V(BX + 0.8, 1.15, 1.4), V(BX - 0.2, 2.45, -0.4), 44, "head:pr", 0.0009, { bMode: "morning", museum: 1, cast: [["pr", "Crouch_Idle_Loop", V(BX - 0.2, 3.0, -0.4), 0.4, { rx: Math.PI, rate: 0.3 }]] }],
};
function instShot(t0, t1, name) {
  const T = TPL[name]; if (!T) throw new Error("nema sablona " + name);
  const R = (f) => t0 + f * (t1 - t0);
  const ex = { ...T[8] };
  for (const k of ["open", "blackout"]) if (ex[k] != null) ex[k] = R(ex[k]);
  for (const k of ["pull", "hatch", "flash", "holeGrow"]) if (ex[k]) ex[k] = ex[k].map(R);
  if (ex.cast) ex.cast = ex.cast.map((c) => (c[4] && c[4].from != null ? [c[0], c[1], c[2], c[3], { ...c[4], from: R(c[4].from) }] : c));
  return [t0, t1, T[0], T[1], T[2], T[3], T[4], T[5], T[6], T[7], ex];
}
const SH = (window.SHOT_PLAN || [[0, 10, "aerial"]]).map((p) => instShot(p[0], p[1], p[2]));

window.SHIRATORI_SHOTS = SH;

let composer, bokeh, bloom, grade, gtao, snowA, rainA;
const tmp = new THREE.Vector3();
const FOGS = { B: new THREE.FogExp2(0x0a0b10, 0.035), D: new THREE.FogExp2(0x07080c, 0.05), G: new THREE.FogExp2(0x0b0a0a, 0.05) };
let ACT = {};
const BG = new THREE.Color(0x040406);

function placeCast(ex, t, t0, t1) {
  for (const k in ACT) ACT[k].o.visible = false;
  for (const c of ex.cast || []) {
    const [who, anim, pos, rot, op = {}] = c;
    const a = ACT[who]; a.o.visible = true;
    let lt = (t - t0) * (op.rate ?? 1) + (op.off ?? 0.7);
    if (op.walk) {
      const [w0, w1, sp] = op.walk;
      const start = op.from ?? t0; const lw = Math.max(0, t - start);
      a.o.position.lerpVectors(w0, w1, Math.min(1, lw * sp / w0.distanceTo(w1)));
      if (op.from !== undefined) a.o.visible = t >= op.from;
    } else a.o.position.copy(pos);
    a.o.rotation.set(op.rx ?? 0, rot, 0);
    if (op.once) lt = (t - t0) * (op.rate ?? 1) + (op.off ?? 0);
    a.pose(anim, lt, !op.once);
  }
  if (ex.climb) { const u = ease((t - t0) / (t1 - t0)); ACT.pr.o.position.y = ex.climb[0] + (ex.climb[1] - ex.climb[0]) * u + Math.sin((t - t0) * 2.4) * 0.03; }
}

function renderAt(t) {
  let s = SH[SH.length - 1];
  for (const x of SH) if (t >= x[0] && t < x[1]) { s = x; break; }
  const [t0, t1, set, cf, lf, ct, lt, fov, focus, ap, ex] = s;
  const k = ease((t - t0) / (t1 - t0));
  for (const kk in SETS) SETS[kk].visible = kk === set;
  let mode = null;
  if (set === "A") { scene.fog = A.fog; scene.background = null; mode = applyMode(ex.mode || "night", t, ex); }
  else { scene.fog = FOGS[set] || null; scene.background = BG; }
  if (set === "B") applyB(ex.bMode || "night");

  placeCast(ex, t, t0, t1);
  const pr = ACT.pr;
  const cuffs = !!ex.cuffs && pr.o.visible;
  pr.props.cuffL.visible = pr.props.cuffR.visible = pr.props.chain.visible = cuffs;
  RUST.value = ex.rust ? ex.rust[0] + (ex.rust[1] - ex.rust[0]) * clamp01((t - t0) / (t1 - t0)) : 0.12;
  if (cuffs) { pr.o.updateMatrixWorld(true); layChain(pr.props.chain, pr.props.cuffL.getWorldPosition(new THREE.Vector3()), pr.props.cuffR.getWorldPosition(new THREE.Vector3()), 0.06); }
  pr.props.bowl.visible = !!ex.bowlHand;
  ACT.cop.props.cig.visible = !!ex.cigHand; ACT.cop.props.belt.visible = ex.mode === "day";
  const torchOn = !!(ex.cast || []).find((c) => c[0] === "gd" && c[4] && c[4].torch);

  if (set === "A") {
    A.torch.visible = A.torchFlame.visible = torchOn;
    A.torchLight.intensity = 0;
    if (torchOn) {
      const gd = ACT.gd; gd.o.updateMatrixWorld(true);
      A.torch.position.copy(gd.bones.hand_r.getWorldPosition(new THREE.Vector3()));
      A.torch.quaternion.copy(gd.bones.hand_r.getWorldQuaternion(new THREE.Quaternion())).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)));
      A.torch.updateMatrixWorld(true);
      const fl = A.torch.localToWorld(V(0, 0.08, 0.36));
      A.torchFlame.position.copy(fl); A.torchFlame.scale.set(1, 1.6 + Math.sin(t * 23) * 0.2, 1);
      A.torchLight.position.copy(fl); A.torchLight.intensity = 5.5 + Math.sin(t * 17) * 0.8 + Math.sin(t * 31) * 0.5;
    }
    const fire = !!ex.fire; A.fire.visible = A.sparks.visible = fire; A.fireL.intensity = fire ? 7 + Math.sin(t * 13) * 1.2 + Math.sin(t * 29) * 0.6 : 0;
    if (fire) { A.flames.forEach((f, i) => { f.scale.set(1, 1 + Math.sin(t * (11 + i * 3) + i) * 0.25, 1); f.rotation.y = t * (1 + i * 0.3); }); A.sparks.material.uniforms.uT.value = t; }
    snowA.material.uniforms.uT.value = t; rainA.material.uniforms.uT.value = t;
  }
  if (set === "B") {
    B.dust.material.uniforms.uT.value = t;
    if (ex.museum) { B.fill.position.set(BX + 0.4, 1.6, 0.6); B.fill.intensity = 9; } else { B.fill.position.set(BX + 0.4, 2.2, 4.4); B.fill.intensity = 0.8; }
    B.wire.visible = !!ex.wire;
    const open = ex.open && t > ex.open ? ease((t - ex.open) / 0.25) : 0;
    B.shack.position.y = open * 0.02; B.shack.rotation.y = open * 1.1;
    if (ex.wire) { B.wire.rotation.z = Math.sin(t * 9) * 0.05 * (1 - open); B.wire.rotation.y = Math.sin(t * 5.3) * 0.04; }
    const ho = ex.hatchOpen ? 1 : ex.hatch ? ease((t - ex.hatch[0]) / (ex.hatch[1] - ex.hatch[0])) : 0;
    B.hatchLid.rotation.z = ho * 1.9; B.hatchL.intensity = ho * 25;
    B.floorCuffs.visible = !!ex.floorCuffs;
    B.bowl.visible = !!ex.bowl; B.drops.forEach((d) => (d.visible = !!ex.bowl));
    if (ex.bowl) {
      pr.o.updateMatrixWorld(true);
      const nutW = pr.props.cuffR.userData.nut.getWorldPosition(new THREE.Vector3());
      B.bowl.position.copy(nutW).add(V(0.07, 0.19, 0.0)); B.bowl.rotation.set(0, 0, 0.75);
      const lip = nutW.clone().add(V(0.0, 0.15, 0));
      B.drops.forEach((d, i) => { const ph = ((t - t0) * 0.9 + i * 0.25) % 1; d.position.copy(lip).add(V(0, -ph * 0.15, 0)); d.visible = ph < 0.95; });
    }
  }
  if (set === "C") {
    C.smokeM.uniforms.uT.value = t;
    C.flame.scale.set(1, 2.2 + Math.sin(t * 19) * 0.15, 1);
    C.candle.intensity = 1.6 + Math.sin(t * 13) * 0.14 + Math.sin(t * 29) * 0.07;
    C.ember.material.color.setRGB(1, 0.32, 0.08).multiplyScalar(2.6 + Math.sin(t * 3.1) * 0.9);
  }
  if (set === "D") {
    const saw = !!ex.saw; D.tin.visible = D.filings.visible = D.cut.visible = saw;
    if (saw) {
      const lt2 = t - t0;
      D.tin.position.set(DX - D.WW + 0.16 + Math.sin(lt2 * 10) * 0.035, D.WY - 0.06, -D.HD - 0.012);
      D.tin.rotation.set(0, 0, 0.15);
      D.cut.material.color.setRGB(1, 0.85, 0.6).multiplyScalar(0.8 + 1.2 * clamp01(lt2 / 2.5) + Math.max(0, Math.sin(lt2 * 20)) * 0.6);
      D.filings.material.uniforms.uT.value = t;
    }
  }
  if (set === "D") {
    if (pr.o.visible) { D.fill.position.copy(headPos(pr)).add(V(0.12, 0.25, 0.9)); D.fill.intensity = 7; } else { D.fill.position.set(DX, 1.5, 1.6); D.fill.intensity = 5; }
  }
  if (set === "G") {
    G.hole.visible = G.pile.visible = !!ex.hole;
    G.holeM.uniforms.uR.value = ex.holeR ? 1 : ex.holeGrow ? 0.75 + 0.25 * clamp01((t - ex.holeGrow[0]) / (ex.holeGrow[1] - ex.holeGrow[0])) : 0.75;
  }

  // kamera
  camera.up.set(0, 1, 0);
  if (ex.rel) {
    const [who, f0, f1, ly] = ex.rel;
    const act = ACT[who]; const hp = headPos(act);
    const d = f0[0] + (f1[0] - f0[0]) * k, yaw = act.o.rotation.y + f0[1] + (f1[1] - f0[1]) * k, hh = f0[2] + (f1[2] - f0[2]) * k;
    camera.position.set(hp.x + Math.sin(yaw) * d, hp.y + hh, hp.z + Math.cos(yaw) * d);
    tmp.copy(hp).add(V(0, ly, 0));
  } else if (ex.relB) {
    const [who, bone, f0, f1, ly] = ex.relB;
    const act = ACT[who]; const bp = bonePos(act, bone);
    const d = f0[0] + (f1[0] - f0[0]) * k, yaw = act.o.rotation.y + f0[1] + (f1[1] - f0[1]) * k, hh = f0[2] + (f1[2] - f0[2]) * k;
    camera.position.set(bp.x + Math.sin(yaw) * d, bp.y + hh, bp.z + Math.cos(yaw) * d);
    tmp.copy(bp).add(V(0, ly, 0));
  } else {
    camera.position.lerpVectors(cf, ct, k);
    tmp.lerpVectors(lf, lt, k);
  }
  if (ex.spin) { const a = (t - t0) * 0.18 + 0.4; camera.up.set(Math.sin(a), 0, -Math.cos(a)); }
  const sh = ex.shake || 0;
  camera.position.x += Math.sin(t * 1.3) * 0.004 + Math.sin(t * 2.9) * 0.002 + Math.sin(t * 37) * sh;
  camera.position.y += Math.sin(t * 1.7 + 1) * 0.003 + Math.sin(t * 41 + 2) * sh;
  camera.lookAt(tmp);
  camera.fov = fov; camera.updateProjectionMatrix();
  if (set === "A") { snowA.material.uniforms.uOrigin.value.copy(camera.position).setY(0); rainA.material.uniforms.uOrigin.value.copy(camera.position).setY(0); }
  if (set === "C") for (const sm of C.smoke) sm.lookAt(camera.position.x, sm.position.y, camera.position.z);

  // fokus
  let fp = null;
  if (typeof focus === "string" && focus.startsWith("head:")) fp = headPos(ACT[focus.slice(5)]);
  else if (typeof focus === "string" && focus.startsWith("feet:")) fp = bonePos(ACT[focus.slice(5)], "foot_l");
  else if (focus === "pull") { const [p0, p1] = ex.pull; const u = ease((t - p0) / (p1 - p0)); fp = B.lock.getWorldPosition(new THREE.Vector3()).lerp(headPos(pr), u); }
  else if (focus === "pullCig") { const [p0, p1] = ex.pull; const u = ease((t - p0) / (p1 - p0)); fp = ACT.cop.props.cig.getWorldPosition(new THREE.Vector3()).lerp(headPos(ACT.fug), u); }
  else if (focus === "lock") fp = B.lock.getWorldPosition(new THREE.Vector3());
  else if (focus === "cuff") fp = pr.props.cuffR.getWorldPosition(new THREE.Vector3());
  else if (focus === "cuffBelt") fp = ACT.cop.props.belt.getWorldPosition(new THREE.Vector3());
  else if (focus === "bowl") fp = pr.props.bowl.getWorldPosition(new THREE.Vector3());
  else if (focus === "tin") fp = D.tin.position.clone();
  else if (focus) fp = focus;
  bokeh.uniforms.focus.value = fp ? camera.position.distanceTo(fp) : 60;
  bokeh.uniforms.aperture.value = ap;
  bokeh.uniforms.maxblur.value = set === "C" || ap > 0.0025 ? 0.012 : 0.008;
  renderer.toneMappingExposure = set === "A" ? mode.exp : set === "C" ? 0.78 : set === "D" ? 1.2 : set === "G" ? 1.1 : 1.15;
  bloom.strength = set === "A" ? (ex.mode === "day" ? 0.25 : 0.55) : set === "C" ? 0.7 : 0.45;
  grade.uniforms.uT.value = t;
  const tint = set === "A" ? mode.tint : set === "B" ? (ex.bMode === "morning" ? [1.04, 0.99, 0.94] : [0.93, 0.97, 1.06]) : set === "C" ? [1.0, 0.96, 0.92] : set === "D" ? [0.92, 0.97, 1.06] : [1.0, 0.97, 0.94];
  grade.uniforms.uTint.value.set(...tint);
  if (gtao) gtao.enabled = set !== "A" && AO_ON;
  composer.render();
}

const GradeShader = {
  uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uTint: { value: new THREE.Vector3(1, 1, 1) } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uT; uniform vec3 uTint; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)))*43758.5453); }
    void main(){ vec2 d = vUv-0.5; float r = dot(d,d);
      vec3 c; c.r = texture2D(tDiffuse, vUv - d*0.0025).r; c.g = texture2D(tDiffuse, vUv).g; c.b = texture2D(tDiffuse, vUv + d*0.0025).b;
      c *= uTint;
      c = mix(c, c*c*(3.0-2.0*c), 0.18);
      c += vec3(0.012,0.016,0.03) * (1.0 - smoothstep(0.0,0.3,dot(c,vec3(0.33))));
      c *= 1.0 - smoothstep(0.12, 0.62, r) * 0.55;
      float g = h(vUv*vec2(1920.0,1080.0) + fract(uT*24.0)*vec2(37.0,91.0)) - 0.5;
      c += g * 0.028;
      gl_FragColor = vec4(c, 1.0); }`,
};

function attach(actor, bone, obj, pos, rot) { obj.position.copy(pos); obj.rotation.set(...rot); actor.bones[bone].add(obj); return obj; }

async function build() {
  await loadCharacters();
  await Promise.all([buildA(), buildB(), buildC(), buildD(), buildG()]);
  snowA = particles(9000, V(60, 30, 60), 0.07, 1.1, "snow"); SETS.A.add(snowA);
  rainA = particles(14000, V(40, 22, 40), 0.22, 14, "rain"); rainA.material.uniforms.uCol.value.set(0.55, 0.6, 0.7); SETS.A.add(rainA);

  ACT = { pr: makeActor("prisoner"), gd: makeActor("guard"), cop: makeActor("cop"), fug: makeActor("fugitive"), farmer: makeActor("farmer"), pr2: makeActor("prisoner"), pr3: makeActor("prisoner"), civ: makeActor("civ"), host: makeActor("host") };
  const pr = ACT.pr;
  pr.props.cuffL = attach(pr, "hand_l", makeCuff(), V(0, 0.0, 0), [Math.PI / 2, 0, 0]);
  pr.props.cuffR = attach(pr, "hand_r", makeCuff(), V(0, 0.0, 0), [Math.PI / 2, 0, 0]);
  pr.props.chain = makeChain(16); scene.add(pr.props.chain);
  const bowl = new THREE.Group(); const bw = new THREE.Mesh(B.bowlG, B.bowlM); bw.castShadow = true; bw.scale.setScalar(0.9); bowl.add(bw);
  pr.props.bowl = attach(pr, "hand_r", bowl, V(0.0, 0.09, 0.04), [0.3, 0, 1.4]);
  const cop = ACT.cop;
  cop.props.cig = attach(cop, "hand_r", makeCigarette(1.0), V(0.02, 0.1, 0.03), [0, 0, 1.3]);
  const belt = new THREE.Group(); const bc1 = makeCuff(); const bc2 = makeCuff(); bc1.scale.setScalar(0.8); bc2.scale.setScalar(0.8); bc2.position.set(0.0, -0.07, 0.01); belt.add(bc1, bc2);
  cop.props.belt = attach(cop, "pelvis", belt, V(-0.16, 0.0, 0.02), [0, 0, 0]);

  const pm = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, color: 0x30406a })));
  const strip = new THREE.Mesh(new THREE.PlaneGeometry(8, 2), new THREE.MeshBasicMaterial({ color: 0xffffff })); strip.position.set(0, 6, -4); strip.lookAt(0, 0, 0); envScene.add(strip);
  const warm = new THREE.Mesh(new THREE.PlaneGeometry(4, 4), new THREE.MeshBasicMaterial({ color: 0xffa050 })); warm.position.set(6, 1, 4); warm.lookAt(0, 0, 0); envScene.add(warm);
  scene.environment = pm.fromScene(envScene, 0.04).texture;

  const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
  composer = new EffectComposer(renderer, rt);
  composer.setPixelRatio(1); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, camera));
  if (AO_ON) {
    gtao = new GTAOPass(scene, camera, W, H);
    gtao.output = GTAOPass.OUTPUT.Default;
    gtao.updateGtaoMaterial({ radius: 0.35, distanceExponent: 1.4, thickness: 1.0, scale: 1.0, samples: 12 });
    gtao.updatePdMaterial({ lumaPhi: 10, depthPhi: 2, normalPhi: 3, radius: 6, rings: 2, samples: 12 });
    gtao.blendIntensity = 0.9;
    composer.addPass(gtao);
  }
  bokeh = new BokehPass(scene, camera, { focus: 5, aperture: 0.0005, maxblur: 0.008 });
  composer.addPass(bokeh);
  bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), 0.5, 0.55, 0.92);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  grade = new ShaderPass(GradeShader); composer.addPass(grade);
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;

  Math.random = nativeRandom;
  for (const k of Object.keys(SETS)) { for (const kk in SETS) SETS[kk].visible = kk === k; for (const a in ACT) ACT[a].o.visible = true; await renderer.compileAsync(scene, camera); }
  renderAt(0);
  const px = new Uint8Array(4); const gl = renderer.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
}

const GATE = Symbol.for("hyperframes.webglDrawGate");
let pendingT = 0, queued = false;
window.__svetRender = (t) => {
  const g = window[GATE]; if (g && g.skip) { g.skipped = true; return; }
  pendingT = t;
  if (!queued) { queued = true; queueMicrotask(() => { queued = false; renderAt(pendingT); }); }
};
window.__svetBuild = build().then(() => { window.__svetReady = true; }).catch((e) => { console.error("SVET", e && e.stack ? e.stack : e); throw e; });
