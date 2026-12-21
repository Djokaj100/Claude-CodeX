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

const SETS = { A: new THREE.Group(), B: new THREE.Group(), C: new THREE.Group(), D: new THREE.Group(), G: new THREE.Group(), H: new THREE.Group(), K: new THREE.Group(), T: new THREE.Group() };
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
const brushTex = noiseTex(256, (u, v) => { const n = vnoise(u * 2, v * 260, 11) * 0.6 + vnoise(u * 6, v * 600, 12) * 0.4; const c = 150 + n * 50; return [c, c, c * 1.02, 255]; });
const steelMat = new THREE.MeshStandardMaterial({ color: 0xb4b8be, map: brushTex, metalness: 0.88, roughness: 0.2, envMapIntensity: 1.1 });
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
  for (const h of ["Hair_Buzzed", "Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular", "Hair_Buns", "Hair_Long", "Eyebrows_Female"]) HAIR[h] = (await load(`assets/m/c/${h}.gltf`)).scene;
  BASE = body;
}

const DIRT = { value: 0 };
function suitPatch(mat, cloth, shoe, opts) {
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uCloth = { value: new THREE.Color(cloth) };
    sh.uniforms.uCloth2 = { value: new THREE.Color(opts.pants ?? cloth) };
    sh.uniforms.uShoe = { value: new THREE.Color(shoe) };
    sh.uniforms.uNeck = { value: opts.neck }; sh.uniforms.uPatch = { value: opts.patch || 0 };
    sh.uniforms.uWrist = { value: opts.wrist }; sh.uniforms.uInfl = { value: opts.infl ?? 0.014 }; sh.uniforms.uNeckV = { value: opts.neck }; sh.uniforms.uWristV = { value: opts.wrist };
    sh.uniforms.uDirt = DIRT; sh.uniforms.uStripe = { value: opts.stripe || 0 };
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vBind;")
      .replace("#include <common>", "#include <common>\nuniform float uInfl; uniform float uNeckV; uniform float uWristV;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
vBind = position;
float sv = smoothstep(0.08, 0.16, position.y) * smoothstep(uNeckV + 0.01, uNeckV - 0.05, position.y) * smoothstep(uWristV + 0.01, uWristV - 0.06, abs(position.x));
float hand = smoothstep(uWristV - 0.04, uWristV, abs(position.x));
transformed += objectNormal * uInfl * sv;`);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", `#include <common>
uniform float uDirt; uniform float uStripe; uniform vec3 uCloth; uniform vec3 uCloth2; uniform vec3 uShoe; uniform float uPatch; uniform float uNeck; uniform float uWrist; varying vec3 vBind;
float hh(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719)))*43758.5453); }
float nn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y), f.z); }`)
      .replace("#include <map_fragment>", `#include <map_fragment>
float vneck = uNeck;
float suit = step(0.125, vBind.y) * step(vBind.y, vneck) * step(abs(vBind.x), uWrist);
float shoe = step(vBind.y, 0.125);
float weave = nn(vBind*180.0)*0.06 + nn(vBind*22.0)*0.10;
float fold = nn(vec3(vBind.x*9.0, vBind.y*26.0, vBind.z*9.0));
float legs = step(vBind.y, 0.98);
vec3 cl = mix(uCloth, uCloth2, legs) * (0.86 + weave + (fold-0.5)*0.16);
cl *= mix(0.72, 1.0, smoothstep(0.1, 0.45, vBind.y));
cl *= 1.0 - uStripe * 0.22 * step(0.5, fract(vBind.x * 14.0 + vBind.z * 14.0)) * (1.0 - legs);
float belt = smoothstep(0.018, 0.0, abs(vBind.y - 1.02)) * step(0.001, uStripe + uPatch);
cl = mix(cl, vec3(0.08,0.07,0.06), belt * 0.8);
float dn = nn(vBind*35.0); cl = mix(cl, vec3(0.24,0.17,0.11) * (0.7 + dn*0.5), uDirt * smoothstep(0.35, 0.75, dn + (1.0 - vBind.y) * 0.25));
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
  mat.customProgramCacheKey = () => "suit2" + (opts.infl ?? "") + "_" + (opts.stripe || 0) + "_" + cloth + "_" + shoe + "_" + (opts.pants ?? "") + "_" + (opts.patch || 0);
}

const LOOKS = {
  prisoner: { cloth: 0x56677e, pants: 0x3a4658, shoe: 0x14110e, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1410, patch: 1, stripe: 1, infl: 0.02 },
  guard: { cloth: 0x1d2740, pants: 0x161d30, shoe: 0x111111, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x14100c, cap: 0x8a1c1c, infl: 0.018, stripe: 0 },
  cop: { cloth: 0x1e2436, pants: 0x161b28, shoe: 0x0e0e0e, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x2a2018, cap: 0xb89a3a, coat: true, infl: 0.024, buttons: 1 },
  fugitive: { cloth: 0x4c4034, pants: 0x3a3430, shoe: 0x1c1712, hair: ["Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular"], hairTint: 0x1a1612, infl: 0.022, thin: 1 },
  oldprisoner: { cloth: 0x56677e, pants: 0x3a4658, shoe: 0x14110e, hair: ["Hair_Buzzed", "Hair_Beard", "Eyebrows_Regular"], hairTint: 0x9a9894, patch: 1, stripe: 1, infl: 0.02 },
  oldman: { cloth: 0x3a3a40, pants: 0x2a2a30, shoe: 0x1c1712, hair: ["Hair_SimpleParted", "Hair_Beard", "Eyebrows_Regular"], hairTint: 0x8a8884, infl: 0.024 },
  civ: { cloth: 0x3c3e44, pants: 0x2c2c30, shoe: 0x1a1612, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1612, infl: 0.02 },
  young: { cloth: 0x34465a, pants: 0x2a3240, shoe: 0x1a1612, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1612, infl: 0.022 },
  host: { cloth: 0x2e3448, pants: 0x262a36, shoe: 0x1c1712, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x221c16, infl: 0.02 },
  farmer: { cloth: 0x5c6346, pants: 0x403a2e, shoe: 0x241c14, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x2a2620, infl: 0.02 },
  mother: { cloth: 0x2a3550, pants: 0x2a3550, shoe: 0x2a1c14, hair: ["Hair_Buns", "Eyebrows_Female"], hairTint: 0x141010, infl: 0.03 },
  daughter: { cloth: 0x5a2e3e, pants: 0x5a2e3e, shoe: 0x2a1c14, hair: ["Hair_Long", "Eyebrows_Female"], hairTint: 0x1a1412, infl: 0.03 },
  child: { cloth: 0x4a5a4e, pants: 0x3a443c, shoe: 0x2a1c14, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x141010, infl: 0.022 },
  judge: { cloth: 0x121214, pants: 0x121214, shoe: 0x0a0a0a, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x403a36, infl: 0.035 },
  partner: { cloth: 0x2a2a2c, pants: 0x222224, shoe: 0x111111, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x111111, infl: 0.02 },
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
        suitPatch(m, look.cloth, look.shoe, { neck: look.coat ? 1.585 : 1.565, wrist: look.coat ? 0.72 : 0.7, patch: look.patch || 0, pants: look.pants, infl: (look.infl ?? 0.016) * 0.55, stripe: look.stripe || 0 });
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
  if (look.buttons) {
    const bm = new THREE.MeshStandardMaterial({ color: 0xc8a040, metalness: 0.9, roughness: 0.3 }); const sp3 = bones.spine_03; const inv3 = sp3.matrixWorld.clone().invert();
    const bg = new THREE.Group(); for (let i = 0; i < 5; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.011, 10, 8), bm); b.position.set(0, 1.08 + i * 0.075, 0.15 - Math.abs(i - 2.5) * 0.004); bg.add(b); }
    const belt = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.018, 6, 32), new THREE.MeshStandardMaterial({ color: 0x2a1e14, roughness: 0.6 })); belt.rotation.x = Math.PI / 2; belt.scale.set(1.05, 0.72, 1); belt.position.set(0, 1.02, 0.0);
    bg.add(belt); bg.applyMatrix4(inv3); sp3.add(bg);
  }
  const baseScale = kind === "child" ? V(0.62, 0.62, 0.62) : look.thin ? V(0.9, 1, 0.88) : kind === "mother" || kind === "daughter" ? V(0.92, 0.93, 0.92) : V(1, 1, 1);
  return { o, mixer, actions, bones, head, kind, props: {}, baseScale,
    pose(name, lt, loop = true, name2 = null, lt2 = 0, loop2 = true, w = 0) {
      mixer.stopAllAction();
      const set = (nm, tt, lp, wt) => { const act = actions[nm]; act.reset(); act.play(); act.setEffectiveWeight(wt); const d = CLIPS[nm].duration; act.time = lp ? ((tt % d) + d) % d : Math.min(d - 0.001, Math.max(0, tt)); };
      if (name2 && w > 0.001 && name2 !== name) { set(name, lt, loop, 1 - w); set(name2, lt2, loop2, w); } else set(name, lt, loop, 1);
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

// ---------- rekviziti u ruci (prave se po potrebi, kače se na kost šake) ----------
const woodM = new THREE.MeshStandardMaterial({ color: 0x5a3c24, roughness: 0.85 });
const darkWoodM = new THREE.MeshStandardMaterial({ color: 0x2e2016, roughness: 0.8 });
const clothWrapM = new THREE.MeshStandardMaterial({ color: 0x3a2c20, roughness: 1 });
function cyl(r0, r1, len, mat, seg = 12) { const m = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, len, seg), mat); m.castShadow = true; return m; }
function alongZ(m, z0, z1) { m.rotation.x = Math.PI / 2; m.position.z = (z0 + z1) / 2; return m; }
const packTex = (() => { const c = document.createElement("canvas"); c.width = 128; c.height = 192; const g = c.getContext("2d");
  g.fillStyle = "#efe9dc"; g.fillRect(0, 0, 128, 192); g.fillStyle = "#9c1f1a"; g.fillRect(0, 70, 128, 56); g.fillStyle = "#d8b25a"; g.fillRect(0, 66, 128, 4); g.fillRect(0, 126, 128, 4);
  g.fillStyle = "#efe9dc"; g.beginPath(); g.arc(64, 98, 18, 0, 7); g.fill(); g.fillStyle = "#9c1f1a"; g.font = "bold 22px serif"; g.textAlign = "center"; g.fillText("光", 64, 106);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const PROPMAKERS = {
  torch() { const g = new THREE.Group(); g.add(alongZ(cyl(0.017, 0.014, 0.62, woodM), -0.16, 0.46));
    const wrap = alongZ(cyl(0.034, 0.026, 0.12, clothWrapM), 0.4, 0.52); g.add(wrap);
    const char = alongZ(cyl(0.036, 0.034, 0.03, new THREE.MeshStandardMaterial({ color: 0x120c08, roughness: 1 })), 0.51, 0.54); g.add(char);
    g.userData.tip = V(0, 0, 0.56); g.userData.tilt = 0.55; return g; },
  lantern() { const g = new THREE.Group(); g.add(alongZ(cyl(0.008, 0.008, 0.42, darkWoodM), -0.05, 0.37));
    const lm = glow(0xffb060, 1.9); const body = new THREE.Mesh(new THREE.SphereGeometry(0.085, 16, 12), lm); body.scale.set(1, 1.35, 1); body.position.set(0, -0.19, 0.37); g.add(body);
    const cap = cyl(0.05, 0.05, 0.02, darkWoodM); cap.position.set(0, -0.07, 0.37); g.add(cap); const cap2 = cap.clone(); cap2.position.y = -0.31; g.add(cap2);
    g.userData.tip = V(0, -0.19, 0.37); g.userData.lantern = 1; return g; },
  axe() { const g = new THREE.Group(); g.add(alongZ(cyl(0.016, 0.019, 0.78, woodM), -0.12, 0.66));
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.16, 0.1), iron); head.position.set(0, 0.06, 0.6); g.add(head);
    const edge = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.05, 0.12), new THREE.MeshStandardMaterial({ color: 0xb8b8b8, metalness: 0.9, roughness: 0.25 })); edge.position.set(0, 0.14, 0.6); g.add(edge); return g; },
  shovel() { const g = new THREE.Group(); g.add(alongZ(cyl(0.016, 0.016, 1.0, woodM), -0.35, 0.65));
    const bl = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.01, 0.26), iron); bl.position.set(0, 0, 0.78); g.add(bl); return g; },
  baton() { const g = new THREE.Group(); g.add(alongZ(cyl(0.017, 0.02, 0.6, darkWoodM), -0.1, 0.5)); return g; },
  rifle() { const g = new THREE.Group(); const st = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.07, 0.9), woodM); st.position.z = 0.05; st.castShadow = true; g.add(st);
    const bar = alongZ(cyl(0.009, 0.009, 0.5, iron), 0.45, 0.95); bar.position.y = 0.02; g.add(bar); const butt = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.12, 0.22), woodM); butt.position.set(0, -0.03, -0.42); g.add(butt); return g; },
  log() { const g = new THREE.Group(); const l = alongZ(cyl(0.09, 0.1, 2.2, new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 1 }), 10), -1.1, 1.1); l.position.x = 0.12; g.add(l); return g; },
  beam() { const g = new THREE.Group(); const l = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 2.6), new THREE.MeshStandardMaterial({ color: 0x6a4e34, roughness: 0.9 })); l.position.x = 0.12; l.castShadow = true; g.add(l); return g; },
  bowl() { const g = new THREE.Group(); const bw = new THREE.Mesh(B.bowlG, B.bowlM); bw.castShadow = true; bw.scale.setScalar(0.9); bw.rotation.x = -Math.PI / 2; bw.position.set(-0.03, 0.02, 0.0); g.add(bw);
    const soil = new THREE.Mesh(new THREE.CircleGeometry(0.06, 16), dirtMat); soil.position.set(-0.03 + 0.045, 0.02, 0); soil.rotation.y = Math.PI / 2; g.add(soil); return g; },
  pack() { const g = new THREE.Group(); const pm = new THREE.MeshStandardMaterial({ map: packTex, roughness: 0.6 });
    const box = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.085, 0.056), [new THREE.MeshStandardMaterial({ color: 0xefe9dc, roughness: 0.6 }), new THREE.MeshStandardMaterial({ color: 0xefe9dc, roughness: 0.6 }), new THREE.MeshStandardMaterial({ color: 0xd8d0c0 }), new THREE.MeshStandardMaterial({ color: 0xd8d0c0 }), pm, pm]);
    box.position.set(-0.03, 0.07, 0.0); box.rotation.z = Math.PI / 2; box.castShadow = true; g.add(box);
    for (let i = 0; i < 3; i++) { const c = makeCigarette(1); c.position.set(-0.03 + 0.045 + i * 0.008, 0.07 + (i - 1) * 0.004, (i - 1) * 0.012); c.rotation.z = -Math.PI / 2; c.userData.ember.visible = false; c.children[3].visible = false; c.children[0].material = c.children[0].material.clone(); g.add(c); }
    return g; },
  cig() { const g = new THREE.Group(); const c = makeCigarette(1); c.position.set(-0.01, 0.11, 0.0); c.rotation.z = -Math.PI / 2 + 0.25; g.add(c); g.userData.ember = c.userData.ember; g.userData.cig = c; return g; },
  wire() { const g = new THREE.Group(); const curve = new THREE.CatmullRomCurve3([V(-0.01, 0.1, 0), V(0.03, 0.14, 0.02), V(0.08, 0.17, 0.03), V(0.14, 0.2, 0.03)]);
    const w = new THREE.Mesh(new THREE.TubeGeometry(curve, 24, 0.0018, 6, false), new THREE.MeshStandardMaterial({ color: 0xb0aca4, metalness: 0.9, roughness: 0.25 })); w.castShadow = true; g.add(w); return g; },
  gavel() { const g = new THREE.Group(); g.add(alongZ(cyl(0.012, 0.012, 0.3, darkWoodM), -0.05, 0.25)); const hd = cyl(0.035, 0.035, 0.13, darkWoodM, 16); hd.position.z = 0.25; hd.rotation.z = Math.PI / 2; g.add(hd); return g; },
  plant() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x4a6a2a, roughness: 0.8, side: THREE.DoubleSide });
    for (let i = 0; i < 5; i++) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.03, 0.12), m); l.position.set(0.0, 0.11, 0.0); l.rotation.set(i * 0.4, i * 1.3, 0.3); g.add(l); } return g; },
  frog() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x4a6a2a, roughness: 0.4 }); const b = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 8), m); b.scale.set(1, 0.6, 1.3); b.position.set(-0.04, 0.09, 0); g.add(b);
    for (const z of [-0.02, 0.02]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.009, 8, 6), m); e.position.set(-0.025, 0.105, z); g.add(e); } return g; },
  bundle() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x4a5a7a, roughness: 1 }); const b = new THREE.Mesh(new THREE.SphereGeometry(0.13, 14, 10), m); b.scale.set(1.2, 0.8, 1); b.position.set(-0.02, -0.12, 0); g.add(b);
    const k = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), m); k.position.set(-0.02, 0.0, 0); g.add(k); return g; },
  carrot() { const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0xc86a2a, roughness: 0.6 }); const c = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.16, 10), m); c.position.set(-0.02, 0.11, 0); c.rotation.z = Math.PI; g.add(c);
    const l = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.08, 6), new THREE.MeshStandardMaterial({ color: 0x3a6a2a })); l.position.set(-0.02, 0.22, 0); g.add(l); return g; },
};
// šaka: kost Y = prema prstima, Z = prema kažiprstu, -X (desna) / +X (leva) = dlan
const WPM = {
  wlog: () => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.11, 2.0, 12), new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 1 })); m.rotation.x = Math.PI / 2; const g = new THREE.Group(); g.add(m);
    for (const z of [-1, 1]) { const e = new THREE.Mesh(new THREE.CircleGeometry(0.1, 12), new THREE.MeshStandardMaterial({ color: 0xb08a5a, roughness: 1 })); e.position.z = z * 1.0; e.rotation.y = z > 0 ? 0 : Math.PI; g.add(e); } return g; },
  wbeam: () => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.15, 3.0), new THREE.MeshStandardMaterial({ color: 0x6a4e34, roughness: 0.9 })); g.add(m); return g; },
  trunk: () => { const g = new THREE.Group(); const m = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.22, 4.5, 12), new THREE.MeshStandardMaterial({ color: 0x5a4030, roughness: 1 })); m.position.y = 2.25; g.add(m);
    const cut = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.2), new THREE.MeshStandardMaterial({ color: 0xc8a070, roughness: 1 })); cut.position.set(0, 0.85, 0.15); g.add(cut); return g; },
};
const WP = {};
function placeWP(ex, u, rel) {
  for (const k in WP) WP[k].visible = false;
  for (const w of ex.wp || []) { if (!WP[w.k]) { WP[w.k] = WPM[w.make](); WP[w.k].traverse((n) => n.isMesh && (n.castShadow = n.receiveShadow = true)); scene.add(WP[w.k]); }
    const o = WP[w.k]; const r = w.at(u, rel); if (!r) continue; o.visible = true; o.position.copy(r.p); if (r.d) o.quaternion.setFromUnitVectors(V(0, 0, 1), r.d.clone().normalize()); else o.quaternion.identity(); if (r.spin) o.rotateZ(r.spin); }
}
function shoulderPt(a, side = "r") { return bonePos(a, "clavicle_" + side).add(actRight(a).multiplyScalar(side === "r" ? 0.1 : -0.1)).add(V(0, 0.13, 0)); }
const logOn = (who, side = 1) => { const a = ACT[who]; const f = a._wfwd || actFwd(a); const sd = V(-f.z, 0, f.x).multiplyScalar(-side); return { p: bonePos(a, "neck_01").add(sd.multiplyScalar(0.21)).add(V(0, 0.07, 0)).add(f.clone().multiplyScalar(0.15)), d: f.clone() }; };
function carryIK(getLog) { return [
  { side: "r", w: (u) => (getLog(u) ? 1 : 0), target: (u, a) => { const L = getLog(u); return L.p.clone().add(L.d.clone().normalize().multiplyScalar(0.22)).add(V(0, -0.02, 0)); }, pole: (u, a) => bonePos(a, "upperarm_r").add(V(0, -0.6, 0)).add(actRight(a).multiplyScalar(0.3)) },
  { side: "l", w: (u) => (getLog(u) ? 1 : 0), target: (u, a) => { const L = getLog(u); return L.p.clone().add(L.d.clone().normalize().multiplyScalar(0.42)).add(V(0, -0.02, 0)); }, pole: (u, a) => bonePos(a, "upperarm_l").add(V(0, -0.6, 0)).add(actRight(a).multiplyScalar(-0.3)) }]; }
function gripProp(actor, side, name) {
  const key = name + "_" + side; actor.held = actor.held || {};
  if (!actor.held[key]) { const p = PROPMAKERS[name](); p.position.set(side === "r" ? -0.028 : 0.028, 0.085, 0.0); p.rotation.x = p.userData.tilt || 0; p.traverse((n) => n.isMesh && (n.castShadow = true)); actor.bones["hand_" + side].add(p); actor.held[key] = p; }
  return actor.held[key];
}
const FX = { flames: [], lights: [] };
const FLAME_M = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
  uniforms: { uT: { value: 0 }, uSeed: { value: 0 } },
  vertexShader: `varying vec2 vUv; void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(0.0,0.0,0.0,1.0); vec3 sc = vec3(length(modelMatrix[0].xyz), length(modelMatrix[1].xyz), 1.0); mv.xy += position.xy * sc.xy; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `uniform float uT; uniform float uSeed; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
    float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
    void main(){ vec2 p = vUv - vec2(0.5, 0.12); float y = p.y;
      float wob = (n(vec2(y*6.0 - uT*9.0, uSeed)) - 0.5) * 0.18 * y;
      float x = p.x - wob; float w = 0.2 * (1.0 - smoothstep(0.0, 0.85, y)) * smoothstep(-0.12, 0.05, y) + 0.01;
      float body = smoothstep(w, w*0.2, abs(x));
      float fl = n(vec2(p.x*10.0, y*7.0 - uT*12.0 + uSeed));
      float a = body * smoothstep(0.85, 0.2, y + fl*0.25);
      vec3 col = mix(vec3(1.0,0.32,0.05), vec3(1.0,0.85,0.5), smoothstep(0.25, 0.0, y) * smoothstep(w, 0.0, abs(x)) );
      col *= 2.2; gl_FragColor = vec4(col*a, a); }` });
function initFX() {
  for (let i = 0; i < 4; i++) { const f = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.34), FLAME_M.clone()); f.material.uniforms = { uT: { value: 0 }, uSeed: { value: i * 3.7 } };
    f.visible = false; scene.add(f); FX.flames.push(f); }
  FX.fill = new THREE.PointLight(0xffe6c8, 0, 8, 2); scene.add(FX.fill);
  { const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, 128, 128);
    g.strokeStyle = "rgba(0,0,0,0.18)"; g.lineWidth = 6; for (let i = -128; i < 256; i += 22) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + 128, 128); g.stroke(); g.beginPath(); g.moveTo(i + 128, 0); g.lineTo(i, 128); g.stroke(); }
    const tx = new THREE.CanvasTexture(c); tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.repeat.set(3, 5); tx.colorSpace = THREE.SRGBColorSpace;
    FX.cover = new THREE.Mesh(new THREE.CapsuleGeometry(0.5, 1, 6, 16), new THREE.MeshStandardMaterial({ color: 0x6a3a44, map: tx, roughness: 1 })); FX.cover.castShadow = FX.cover.receiveShadow = true; FX.cover.visible = false; scene.add(FX.cover); }
  FX.fill2 = new THREE.SpotLight(0xffffff, 0, 30, 0.5, 0.6, 1.2); scene.add(FX.fill2, FX.fill2.target);
  for (let i = 0; i < 2; i++) { const l = new THREE.PointLight(0xff9a50, 0, 11, 2); l.castShadow = i === 0; if (i === 0) { l.shadow.mapSize.set(512, 512); l.shadow.bias = -0.002; } scene.add(l); FX.lights.push(l); }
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
  for (const [c, rr] of [[FUCHU, 18], [GRAVES, 6], [BUILD, 7]]) y *= THREE.MathUtils.smoothstep(Math.hypot(x - c.x, z - c.z), rr * 0.6, rr);
  const hd = Math.hypot(Math.max(0, Math.abs(z - 45) - 14), x + 45); y *= THREE.MathUtils.smoothstep(hd, 6, 16);
  if (x < -48.5 && Math.abs(z - 45) < 40) y -= Math.min(2.2, (-48.5 - x) * 0.9) * THREE.MathUtils.smoothstep(40 - Math.abs(z - 45), 0, 10);
  return y - 0.02;
}
const HARB = V(-45, 0, 45), MINE = V(-49, 0, -51), GRAVES = V(-24, 0, 17), CHOP = V(22, 0, -8), BUILD = V(-27, 0, -4), ROAD = V(31, 0, -27), FUCHU = V(42, 0, 22), GARDEN = V(38, 0, -32);
const CLEARS = [[HARB, 16], [MINE, 6], [GRAVES, 7], [CHOP, 6], [BUILD, 8], [ROAD, 7], [FUCHU, 17], [GARDEN, 6], [V(-34.6, 0, -38.6), 4.5], [V(-31.5, 0, -44), 3.5], [V(88, 0, -10), 34], [V(64, 0, -10), 8]];
function nearClear(x, z, r) { return [CAMP, FARM].some((c) => Math.hypot(x - c.x, z - c.z) < r) || CLEARS.some(([c, rr]) => Math.hypot(x - c.x, z - c.z) < rr); }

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
  async function house(cx, cz, rot, floors, lit, opts = {}) { return minka(S, cx, cz, rot, lit, opts); }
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
  for (const z of [29, 38, 47, 56]) { toro(S, -4.3, z, 0.9); toro(S, 4.3, z + 4, 0.9); }
  for (const [x, z, r] of [[-12.5, 37, 0.3], [12.6, 39, 2], [-12.8, 47.5, 1], [12.4, 49, 4], [-6.2, 58, 2.5], [6.5, 26.5, 1.2]]) await put("n", "TwistedTree_" + (1 + (Math.round(x * z) % 5 + 5) % 5), "A", x, groundY(x, z) - 0.05, z, r, 0.55);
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
  await buildA2(S);

}

// ---------- japanska kuća (minka) sa enterijerom ----------
function canvasTex(w, h, fn, rep) { const c = document.createElement("canvas"); c.width = w; c.height = h; fn(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; if (rep) t.repeat.set(...rep); return t; }
const shojiTex = canvasTex(256, 512, (g, w, h) => { g.fillStyle = "#f3ead6"; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(150,130,100,${Math.random() * 0.05})`; g.fillRect(Math.random() * w, Math.random() * h, 3, 3); }
  g.strokeStyle = "#3a2a1c"; g.lineWidth = 7; for (let x = 0; x <= w; x += w / 3) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } for (let y = 0; y <= h; y += h / 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.lineWidth = 16; g.strokeRect(0, 0, w, h); g.fillStyle = "#3a2a1c"; g.fillRect(0, h - 70, w, 70); });
const tatamiTex = canvasTex(256, 512, (g, w, h) => { g.fillStyle = "#b8b078"; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 3) { g.fillStyle = `rgba(${90 + Math.random() * 40},${90 + Math.random() * 30},40,0.25)`; g.fillRect(0, y, w, 1.5); }
  g.fillStyle = "#2a2418"; g.fillRect(0, 0, 18, h); g.fillRect(w - 18, 0, 18, h); }, [1, 1]);
const plankTex = canvasTex(512, 512, (g, w, h) => { for (let x = 0; x < w; x += 32) { const c = 70 + Math.random() * 30; g.fillStyle = `rgb(${c},${c * 0.66},${c * 0.42})`; g.fillRect(x, 0, 32, h); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(30,18,10,${Math.random() * 0.25})`; g.fillRect(x + Math.random() * 32, 0, 1, h); } g.fillStyle = "rgba(15,10,6,0.8)"; g.fillRect(x, 0, 2, h); } }, [2, 1]);
const thatchTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#6a5438"; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const x = Math.random() * w, y = Math.random() * h, c = 60 + Math.random() * 70; g.strokeStyle = `rgba(${c + 30},${c + 10},${c * 0.5},0.5)`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (Math.random() - 0.5) * 4, y + 14 + Math.random() * 10); g.stroke(); } }, [4, 3]);
const plasterTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#e6dfcf"; g.fillRect(0, 0, w, h); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(120,110,90,${Math.random() * 0.08})`; g.fillRect(Math.random() * w, Math.random() * h, 4, 4); } }, [1, 1]);
const MK = {
  post: new THREE.MeshStandardMaterial({ color: 0x3a2618, roughness: 0.75 }),
  plank: new THREE.MeshStandardMaterial({ map: plankTex, roughness: 0.85 }),
  plaster: new THREE.MeshStandardMaterial({ map: plasterTex, roughness: 0.95 }),
  tatami: new THREE.MeshStandardMaterial({ map: tatamiTex, roughness: 0.9 }),
  thatch: new THREE.MeshStandardMaterial({ map: thatchTex, roughness: 1, side: THREE.DoubleSide }),
  doma: new THREE.MeshStandardMaterial({ color: 0x3a3028, roughness: 1 }),
};
function hipRoofGeo(W, D, H) {
  const r = Math.max(0.2, D / 2 - W / 2);
  const a = [-W / 2, 0, -D / 2], b = [W / 2, 0, -D / 2], c = [W / 2, 0, D / 2], d = [-W / 2, 0, D / 2], r1 = [0, H, -r], r2 = [0, H, r];
  const tri = [d, c, r2, b, a, r1, a, d, r2, a, r2, r1, c, b, r1, c, r1, r2];
  const pos = new Float32Array(tri.flat()); const uv = new Float32Array(tri.length * 2);
  for (let i = 0; i < tri.length; i++) { uv[i * 2] = (tri[i][0] + tri[i][2]) / 3; uv[i * 2 + 1] = tri[i][1] / 2 + Math.abs(tri[i][2]) / 6; }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); g.computeVertexNormals(); return g;
}
function bx(w, h, d, mat, x, y, z, parent, ry = 0) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; }
function minka(S, cx, cz, rot, lit, opts = {}) {
  const g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; S.add(g);
  const W = opts.W || 6, D = opts.D || 7, FH = 0.45, WH = 2.5;
  const snow = (m) => snowMat(m, "A");
  // podijum (osim doma u sredini spreda)
  bx(W, FH, D - 2.2, snow(MK.plank), 0, FH / 2, -1.1, g);
  bx(W / 2 - 0.9, FH, 2.2, snow(MK.plank), -(W / 4 + 0.45), FH / 2, D / 2 - 1.1, g);
  bx(W / 2 - 0.9, FH, 2.2, snow(MK.plank), (W / 4 + 0.45), FH / 2, D / 2 - 1.1, g);
  bx(1.8, 0.04, 2.2, MK.doma, 0, 0.02, D / 2 - 1.1, g);
  // tatami unutra
  for (let ix = 0; ix < 3; ix++) for (let iz = 0; iz < 2; iz++) { const tm = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.8), MK.tatami); tm.rotation.x = -Math.PI / 2; tm.position.set(-1.6 + ix * 0.95 + (ix > 0 ? 0.5 : 0), FH + 0.006, -2.2 + iz * 1.85); tm.receiveShadow = true; g.add(tm); }
  // stubovi
  for (const x of [-W / 2, -0.9, 0.9, W / 2]) for (const z of [-D / 2, 0, D / 2]) bx(0.13, WH + FH, 0.13, MK.post, x, (WH + FH) / 2, z, g);
  // zidovi: dole daske, gore malter; zadnji i bočni puni
  const wall = (len, x, z, ry) => { bx(len, 1.0, 0.07, MK.plank, x, FH + 0.5, z, g, ry); bx(len, WH - 1.0, 0.06, MK.plaster, x, FH + 1.0 + (WH - 1.0) / 2, z, g, ry); };
  wall(W, 0, -D / 2, 0); wall(D, -W / 2, 0, Math.PI / 2); wall(D, W / 2, 0, Math.PI / 2);
  // shoji: prednja strana — svetli papir
  const sm = new THREE.MeshStandardMaterial({ map: shojiTex, emissive: 0xffa860, emissiveMap: shojiTex, emissiveIntensity: lit * 0.42, roughness: 0.9, side: THREE.DoubleSide, color: 0xd8d0c0 });
  sm.userData.baseE = lit * 0.42; A.emissives.push(sm);
  for (const sx of [-1, 1]) for (let i = 0; i < 2; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.9), sm); p.position.set(sx * (1.25 + i * 1.0), FH + 0.95, D / 2 + 0.02 + i * 0.03); g.add(p); }
  bx(W, 0.5, 0.08, MK.plaster, 0, FH + 2.2, D / 2, g);
  // ulazna klizna vrata (otvorena) + noren
  const dr = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.0), sm); dr.position.set(-0.45 - (opts.doorOpen ?? 0.75) * 0.9 + 0.45, 1.0, D / 2 + 0.05); g.add(dr);
  const dr2 = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.0), sm); dr2.position.set(0.45, 1.0, D / 2 + 0.08); g.add(dr2);
  const noren = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 0.55), new THREE.MeshStandardMaterial({ color: 0x23304a, roughness: 1, side: THREE.DoubleSide })); noren.position.set(0, 2.15, D / 2 + 0.12); g.add(noren);
  // engawa
  for (const sx of [-1, 1]) bx(W / 2 - 0.95, 0.06, 0.8, snow(MK.plank), sx * (W / 4 + 0.475), FH - 0.03, D / 2 + 0.42, g);
  // enterijer: irori, sto, jastuci, čajnik
  const ir = new THREE.Group(); ir.position.set(0, FH, -1.3); g.add(ir);
  bx(0.9, 0.06, 0.9, MK.post, 0, 0.0, 0, ir); const ash = bx(0.75, 0.05, 0.75, new THREE.MeshStandardMaterial({ color: 0x4a4440, roughness: 1 }), 0, 0.01, 0, ir);
  const emb = new THREE.Mesh(new THREE.SphereGeometry(0.12, 12, 8), glow(0xff5a1a, 2.2 * lit)); emb.scale.y = 0.35; emb.position.y = 0.05; ir.add(emb);
  const kettle = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), iron); kettle.scale.y = 0.8; kettle.position.y = 0.5; ir.add(kettle);
  const hook = cyl(0.01, 0.01, 1.4, iron); hook.position.y = 1.25; ir.add(hook);
  const tbl = bx(0.9, 0.05, 0.6, MK.post, 1.7, FH + 0.33, -2.3, g); for (const [dx, dz] of [[-0.4, -0.25], [0.4, -0.25], [-0.4, 0.25], [0.4, 0.25]]) bx(0.04, 0.32, 0.04, MK.post, 1.7 + dx, FH + 0.16, -2.3 + dz, g);
  for (const [x, z] of [[-0.65, -1.3], [0.65, -1.3], [1.7, -1.75]]) bx(0.5, 0.06, 0.5, new THREE.MeshStandardMaterial({ color: 0x5a2a2a, roughness: 1 }), x, FH + 0.03, z, g);
  const il = new THREE.PointLight(0xff9a50, 3.2 * lit, 7, 2); il.position.set(0, FH + 0.6, -1.2); il.userData.base = 3.2 * lit; g.add(il); A.lamps.push(il);
  const pl = new THREE.PointLight(0xff9a50, 1.1 * lit, 6, 2); pl.position.set(0, 2.4, D / 2 + 0.7); pl.userData.base = 1.1 * lit; g.add(pl); A.lamps.push(pl);
  // krov od slame sa snegom
  const roof = new THREE.Mesh(hipRoofGeo(W + 1.6, D + 1.6, 2.6), snow(MK.thatch)); roof.position.y = FH + WH; roof.castShadow = true; roof.receiveShadow = true; g.add(roof);
  const under = new THREE.Mesh(new THREE.PlaneGeometry(W + 1.6, D + 1.6), MK.post); under.rotation.x = Math.PI / 2; under.position.y = FH + WH - 0.01; g.add(under);
  const ridge = bx(0.35, 0.3, Math.max(0.6, D - W) + 0.8, snow(MK.post), 0, FH + WH + 2.6, 0, g);
  return g;
}
function toro(S, x, z, s = 1) {
  const g = new THREE.Group(); g.position.set(x, groundY(x, z), z); g.scale.setScalar(s); S.add(g);
  const st = snowMat(new THREE.MeshStandardMaterial({ color: 0x8a8880, roughness: 1 }), "A");
  bx(0.5, 0.12, 0.5, st, 0, 0.06, 0, g); const c = cyl(0.09, 0.11, 0.7, st, 8); c.position.y = 0.47; g.add(c);
  bx(0.45, 0.1, 0.45, st, 0, 0.86, 0, g); const box = bx(0.34, 0.3, 0.34, st, 0, 1.06, 0, g);
  const lm = glow(0xffb060, 1.6); lm.userData.base = 1.6; A.emissives.push(lm); const lgt = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.16, 0.36), lm); lgt.position.y = 1.06; g.add(lgt);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.28, 4), st); cap.rotation.y = Math.PI / 4; cap.position.y = 1.35; cap.castShadow = true; g.add(cap);
  return g;
}

// ---------- dodatne lokacije u setu A ----------
async function buildA2(S) {
  const snow = (m) => snowMat(m, "A");
  const wood = snow(new THREE.MeshStandardMaterial({ color: 0x5a4030, roughness: 0.9 }));
  const dwood = snow(new THREE.MeshStandardMaterial({ color: 0x3a2a1c, roughness: 0.9 }));
  const rock = snow(new THREE.MeshStandardMaterial({ color: 0x5a5a5c, roughness: 1 }));
  // --- luka: more, mol, čamci, mreže, kavezi za rakove, galebovi ---
  const waterM = new THREE.MeshStandardMaterial({ color: 0x1a2c3c, roughness: 0.12, metalness: 0.35 });
  waterM.onBeforeCompile = (sh) => { sh.uniforms.uT = A.waterT = { value: 0 }; sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vWp;").replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\nvWp = (modelMatrix*vec4(transformed,1.0)).xyz;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", "#include <common>\nuniform float uT; varying vec3 vWp;").replace("#include <normal_fragment_maps>", `#include <normal_fragment_maps>
      vec2 q = vWp.xz; float a = sin(q.x*1.7 + uT*1.3) + sin(q.y*2.3 - uT*1.1) + sin((q.x+q.y)*4.1 + uT*2.0)*0.5;
      float b = cos(q.x*2.1 - uT*0.9) + cos(q.y*1.5 + uT*1.4) + cos((q.x-q.y)*3.7 - uT*1.7)*0.5;
      normal = normalize(normal + (viewMatrix * vec4(a*0.06, 0.0, b*0.06, 0.0)).xyz);`); };
  const sea = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), waterM); sea.rotation.x = -Math.PI / 2; sea.position.set(-95, -0.45, 45); sea.receiveShadow = true; S.add(sea);
  for (let i = 0; i < 9; i++) { const x = HARB.x - 4 - i * 1.6; for (const z of [HARB.z - 1.1, HARB.z + 1.1]) { const p = cyl(0.09, 0.1, 3, dwood, 8); p.position.set(x, -0.9, z); S.add(p); } }
  const deck = new THREE.Mesh(new THREE.BoxGeometry(15, 0.12, 2.6), snow(MK.plank)); deck.position.set(HARB.x - 10.5, 0.42, HARB.z); deck.castShadow = deck.receiveShadow = true; S.add(deck);
  for (let i = 0; i < 6; i++) { const st = bx(1.2, 0.12 + i * 0.0, 2.6, snow(MK.plank), HARB.x - 2.6 + i * 0.35, 0.36 - i * 0.07, HARB.z, S); st.visible = i === 0; }
  const ramp = bx(3.2, 0.1, 2.6, snow(MK.plank), HARB.x - 1.6, 0.2, HARB.z, S); ramp.rotation.z = 0.14;
  function boat(x, z, ry, s) {
    const g = new THREE.Group(); g.position.set(x, -0.42, z); g.rotation.y = ry; g.scale.setScalar(s); S.add(g);
    const sh = new THREE.Shape(); sh.moveTo(-2.4, 0); sh.quadraticCurveTo(-2.2, -0.65, 0, -0.75); sh.quadraticCurveTo(2.2, -0.65, 2.9, 0.15); sh.lineTo(-2.4, 0.1);
    const hull = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.6, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 0.8, side: THREE.DoubleSide })); hull.position.z = -0.8; hull.position.y = 0.55; hull.castShadow = true; g.add(hull);
    const rim = bx(5.2, 0.08, 1.7, snow(MK.plank), 0.2, 0.68, 0, g);
    const mast = cyl(0.05, 0.06, 4.2, dwood, 8); mast.position.set(0.3, 2.7, 0); g.add(mast);
    const sail = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 2.4), new THREE.MeshStandardMaterial({ color: 0xcfc4a8, roughness: 1, side: THREE.DoubleSide })); sail.position.set(0.3, 3.0, 0.05); sail.rotation.y = Math.PI / 2; g.add(sail);
    return g;
  }
  A.boats = [boat(HARB.x - 9, HARB.z - 3.4, 0.08, 1), boat(HARB.x - 14, HARB.z + 3.6, -0.1, 1.15), boat(HARB.x - 24, HARB.z - 8, 0.6, 1.3)];
  const netTex = canvasTex(256, 256, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = "rgba(60,50,40,0.95)"; g.lineWidth = 2; for (let i = -w; i < w * 2; i += 16) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke(); g.beginPath(); g.moveTo(i, h); g.lineTo(i + h, 0); g.stroke(); } }, [3, 2]);
  const netM = new THREE.MeshStandardMaterial({ map: netTex, transparent: true, alphaTest: 0.3, side: THREE.DoubleSide, roughness: 1 });
  for (const [x, z, ry] of [[HARB.x - 6, HARB.z + 0.4, 0.3], [HARB.x - 3.2, HARB.z - 0.6, -0.5]]) { const ng = new THREE.PlaneGeometry(2.2, 1.6, 10, 8); const np = ng.attributes.position; for (let i = 0; i < np.count; i++) np.setZ(i, Math.sin(np.getX(i) * 3) * 0.12 + Math.cos(np.getY(i) * 4) * 0.08); ng.computeVertexNormals(); const n = new THREE.Mesh(ng, netM); n.rotation.set(-Math.PI / 2 + 0.05, 0, ry); n.position.set(x, 0.52, z); S.add(n); }
  for (let i = 0; i < 5; i++) await put("p", "Cage_Small", "A", HARB.x - 4.5 - (i % 3) * 0.7, 0.48 + Math.floor(i / 3) * 0.5, HARB.z - 0.85 + (i % 2) * 0.2, i * 0.7, 0.75);
  for (let i = 0; i < 6; i++) await put("p", i % 2 ? "Crate_Wooden" : "Barrel", "A", HARB.x + 1.5 + (i % 3) * 0.9, 0, HARB.z + 2.2 + Math.floor(i / 3) * 0.9, i, 0.8);
  await put("p", "Rope_2", "A", HARB.x - 2.4, 0.48, HARB.z + 0.6, 0.4, 0.8);
  // kućice na obali
  minka(S, HARB.x + 8, HARB.z - 9, Math.PI / 2 + 0.2, 0.6); minka(S, HARB.x + 9, HARB.z + 9, Math.PI / 2 - 0.2, 0.8);
  A.gulls = new THREE.Group(); S.add(A.gulls);
  const gm = new THREE.MeshBasicMaterial({ color: 0xe8e8ee, side: THREE.DoubleSide });
  for (let i = 0; i < 7; i++) { const gg = new THREE.Group(); for (const sd of [-1, 1]) { const wgt = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.12), gm); wgt.position.x = sd * 0.25; wgt.userData.sd = sd; gg.add(wgt); } gg.userData.ph = i * 1.7; A.gulls.add(gg); }
  // --- stari rudnik ---
  const M = new THREE.Group(); M.position.copy(MINE); M.position.y = groundY(MINE.x, MINE.z); M.rotation.y = 0.5; S.add(M); A.mine = M;
  for (const [x, y, z, sx, sy, sz] of [[0, -1, -3.5, 9, 7, 6], [-4.5, -1.5, -2, 6, 5, 6], [4.5, -1.5, -2.2, 6, 5.5, 6], [0, 2.5, -5, 8, 6, 5]]) { const r = new THREE.Mesh(new THREE.DodecahedronGeometry(1, 1), rock); r.scale.set(sx / 2, sy / 2, sz / 2); r.position.set(x, y, z); r.castShadow = r.receiveShadow = true; M.add(r); }
  const hole = bx(2.2, 2.6, 3, new THREE.MeshBasicMaterial({ color: 0x020202 }), 0, 1.25, -0.9, M);
  const timM = snow(new THREE.MeshStandardMaterial({ color: 0x4a3424, roughness: 1 }));
  for (const x of [-1.25, 1.25]) { const p = bx(0.26, 2.8, 0.26, timM, x, 1.4, 0.6, M); p.rotation.z = x * -0.04; }
  bx(3.1, 0.3, 0.32, timM, 0, 2.85, 0.6, M); for (const x of [-1.25, 1.25]) bx(0.22, 2.6, 0.22, timM, x * 0.95, 1.3, -0.5, M); bx(2.7, 0.24, 0.26, timM, 0, 2.62, -0.5, M);
  for (let i = 0; i < 9; i++) bx(1.5, 0.08, 0.18, dwood, 0, 0.04, 0.4 - i * 0.5 + 2.4, M);
  for (const x of [-0.5, 0.5]) bx(0.05, 0.06, 4.8, iron, x, 0.1, 1.2, M);
  const cart = new THREE.Group(); cart.position.set(1.8, 0.45, 2.6); cart.rotation.set(0.1, 0.6, 1.25); M.add(cart);
  bx(1.1, 0.6, 0.8, rustIron, 0, 0, 0, cart); for (const [x, z] of [[-0.4, -0.42], [0.4, -0.42], [-0.4, 0.42], [0.4, 0.42]]) { const w = cyl(0.16, 0.16, 0.06, iron, 12); w.rotation.x = Math.PI / 2; w.position.set(x, -0.35, z); cart.add(w); }
  const tp = bx(0.12, 1.8, 0.12, timM, -1.7, 0.9, 1.0, M);
  A.mineFlame = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.34), FLAME_M.clone()); A.mineFlame.material.uniforms = { uT: { value: 0 }, uSeed: { value: 9 } }; A.mineFlame.position.set(-1.7, 1.98, 1.0); M.add(A.mineFlame);
  A.mineL = new THREE.PointLight(0xff8a3a, 0, 10, 2); A.mineL.position.set(-1.7, 2.1, 1.3); M.add(A.mineL);
  await put("p", "Pickaxe_Bronze", "A", 0, 0, 0, 0, 0.9, { parent: M }).then((o) => { o.position.set(-0.9, 0.35, 2.2); o.rotation.set(0.2, 0.4, 1.4); });
  // --- velike planine sa snegom ---
  for (const [x, z, r, h] of [[-95, -105, 45, 52], [-30, -125, 40, 46], [-140, -40, 50, 58], [40, -130, 38, 40], [-120, 30, 34, 34], [100, -80, 40, 44]]) {
    const geo = new THREE.ConeGeometry(r, h, 40, 14); const pp = geo.attributes.position;
    for (let i = 0; i < pp.count; i++) { const vx = pp.getX(i), vy = pp.getY(i), vz = pp.getZ(i); const n = vnoise(vx * 0.08 + 7, vz * 0.08, 3) * 0.35 + vnoise(vx * 0.25, vz * 0.25 + vy * 0.1, 5) * 0.15; const f = 1 + (n - 0.25) * (vy < h / 2 - 0.1 ? 1 : 0); pp.setXYZ(i, vx * f, vy + (n - 0.25) * 6 * (vy < h / 2 - 0.1 ? 1 : 0), vz * f); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, rock); m.position.set(x, h / 2 - 6, z); m.receiveShadow = true; S.add(m);
  }
  // zaklon (sklonište od grana) kod vatre
  const lean = new THREE.Group(); lean.position.set(CAMP.x - 2.6, 0, CAMP.z - 1.2); lean.rotation.y = 0.5; S.add(lean);
  const ridgeP = cyl(0.05, 0.05, 2.6, dwood, 6); ridgeP.rotation.z = Math.PI / 2; ridgeP.position.y = 1.3; lean.add(ridgeP);
  for (const x of [-1.2, 1.2]) { const p = cyl(0.05, 0.05, 1.35, dwood, 6); p.position.set(x, 0.65, 0); lean.add(p); }
  const bough = snow(new THREE.MeshStandardMaterial({ color: 0x24341e, roughness: 1, side: THREE.DoubleSide }));
  for (let i = 0; i < 11; i++) { const b = cyl(0.03, 0.04, 1.8, dwood, 5); b.position.set(-1.2 + i * 0.24, 0.65, -0.55); b.rotation.x = -0.75; lean.add(b); }
  const cover = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 1.9), bough); cover.position.set(0, 0.68, -0.62); cover.rotation.x = -0.75 - Math.PI / 2 + Math.PI / 2; cover.rotation.x = 0.82; lean.add(cover);
  // potok i biljke
  const strM = waterM; const stream = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 34, 1, 20), strM); const sp = stream.geometry.attributes.position;
  for (let i = 0; i < sp.count; i++) sp.setX(i, sp.getX(i) + Math.sin(sp.getY(i) * 0.25) * 1.4); stream.rotation.x = -Math.PI / 2; stream.position.set(-32, 0.04, -45); S.add(stream); A.stream = stream;
  for (let i = 0; i < 14; i++) { const z = -60 + i * 2.2, x = -32 + Math.sin((z + 45) * 0.25) * 1.4 + (i % 2 ? 1.1 : -1.1); await put("n", "Pebble_Round_" + (1 + i % 5), "A", x, groundY(x, z), z, i, 1.4); }
  for (let i = 0; i < 16; i++) { const x = -36 + (i % 4) * 1.4 + Math.sin(i) * 0.4, z = -40 + Math.floor(i / 4) * 1.3; await put("n", ["Fern_1", "Bush_Common", "Plant_1", "Plant_7"][i % 4], "A", x, groundY(x, z), z, i, 0.6); }
  // bašta na farmi
  { const pk = snow(new THREE.MeshStandardMaterial({ color: 0x5a4632, roughness: 1 })); const gx0 = GARDEN.x - 3.8, gx1 = GARDEN.x + 3.6, gz0 = GARDEN.z - 2.3, gz1 = GARDEN.z + 2.4;
    const fence = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 0.3), ry = Math.atan2(x1 - x0, z1 - z0); for (let k = 0; k <= n; k++) { const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n; bx(0.06, 0.8 + (k % 2) * 0.06, 0.04, pk, x, groundY(x, z) + 0.4, z, S, ry); }
      for (const hh of [0.3, 0.62]) { const r = bx(0.03, 0.06, L, pk, (x0 + x1) / 2, groundY((x0 + x1) / 2, (z0 + z1) / 2) + hh, (z0 + z1) / 2, S, ry); } };
    fence(gx0, gz0, gx1, gz0); fence(gx0, gz0, gx0, gz1); fence(gx1, gz0, gx1, GARDEN.z + 0.3); fence(gx0, gz1, GARDEN.x + 1.6, gz1);
    const lf = new THREE.MeshStandardMaterial({ color: 0x3e6a2a, roughness: 0.8, side: THREE.DoubleSide }), rad = new THREE.MeshStandardMaterial({ color: 0xeae6dc, roughness: 0.6 }), car = new THREE.MeshStandardMaterial({ color: 0xd8742a, roughness: 0.6 });
    for (let i = 0; i < 12; i++) for (const [z, kind] of [[GARDEN.z - 1.0, 0], [GARDEN.z + 0.5, 1]]) { const x = GARDEN.x - 3 + i * 0.5; const y = groundY(x, z) + 0.06;
      const top = kind ? car : rad; const c = new THREE.Mesh(new THREE.CylinderGeometry(kind ? 0.03 : 0.05, kind ? 0.025 : 0.045, kind ? 0.05 : 0.12, 8), top); c.position.set(x, y + (kind ? 0.02 : 0.05), z); S.add(c);
      for (let k = 0; k < 5; k++) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.05, kind ? 0.22 : 0.3), lf); l.position.set(x, y + 0.14, z); l.rotation.set(0.35 * Math.cos(k * 1.3), k * 1.26, 0.35 * Math.sin(k * 1.3)); S.add(l); } } }
  minka(S, GARDEN.x + 0.5, GARDEN.z - 7.5, 0.1, 0.5);
  for (let r = 0; r < 4; r++) for (let i = 0; i < 7; i++) { const x = GARDEN.x - 3 + i * 0.8, z = GARDEN.z - 1.5 + r * 1.0; const cab = new THREE.Mesh(new THREE.SphereGeometry(0.17, 10, 8), snow(new THREE.MeshStandardMaterial({ color: 0x4c6a36, roughness: 0.8 }))); cab.scale.y = 0.7; cab.position.set(x, groundY(x, z) + 0.1, z); cab.castShadow = true; S.add(cab); }
  for (let r = 0; r < 4; r++) { const row = new THREE.Mesh(new THREE.BoxGeometry(6, 0.12, 0.5), snow(new THREE.MeshStandardMaterial({ color: 0x3a2c20, roughness: 1 }))); row.position.set(GARDEN.x, groundY(GARDEN.x, GARDEN.z - 1.5 + r) + 0.03, GARDEN.z - 1.5 + r); S.add(row); }
  // --- groblje: drveni znaci u snegu ---
  { const sotTex = canvasTex(64, 512, (g, w, h) => { g.fillStyle = "#c8b48c"; g.fillRect(0, 0, w, h); for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(90,70,40,${0.08 + Math.random() * 0.1})`; g.fillRect(0, Math.random() * h, w, 1 + Math.random() * 3); }
      g.fillStyle = "#1a1410"; for (let k = 0; k < 9; k++) { const y = 70 + k * 46; g.fillRect(w / 2 - 9, y, 18, 4); g.fillRect(w / 2 - 2, y - 6, 4, 26); if (k % 2) g.fillRect(w / 2 - 10, y + 12, 7, 3); else g.fillRect(w / 2 + 3, y + 12, 8, 3); g.fillRect(w / 2 - 8, y + 22, 16, 3); } });
    const sotM = snow(new THREE.MeshStandardMaterial({ map: sotTex, roughness: 0.95 }));
    const sotG = (hh) => { const sh = new THREE.Shape(); const w = 0.12; sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2, hh - 0.12); for (let k = 0; k < 3; k++) { const y = hh - 0.12 + k * 0.03; sh.lineTo(w / 2 - 0.01, y + 0.01); sh.lineTo(w / 2, y + 0.02); } sh.lineTo(0, hh); sh.lineTo(-w / 2, hh - 0.04);
      for (let k = 2; k >= 0; k--) { const y = hh - 0.12 + k * 0.03; sh.lineTo(-w / 2, y + 0.02); sh.lineTo(-w / 2 + 0.01, y + 0.01); } sh.lineTo(-w / 2, 0);
      const gg = new THREE.ExtrudeGeometry(sh, { depth: 0.016, bevelEnabled: false }); gg.translate(0, 0, -0.008); const uv = gg.attributes.uv; const pos = gg.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / w + 0.5, pos.getY(i) / hh); return gg; };
    const mound = snow(new THREE.MeshStandardMaterial({ color: 0xeef2f8, roughness: 0.9 })); const stoneM = snow(new THREE.MeshStandardMaterial({ color: 0x6a6a66, roughness: 0.95 }));
    A.candles = [];
    for (let r = 0; r < 3; r++) for (let i = 0; i < 6; i++) { const x = GRAVES.x - 4.2 + i * 1.5 + (r % 2) * 0.5, z = GRAVES.z - 2.4 + r * 1.9; const gy0 = groundY(x, z);
      const m = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 10), mound); m.scale.set(0.42, 0.16, 0.7); m.position.set(x, gy0 - 0.02, z + 0.55); m.receiveShadow = m.castShadow = true; S.add(m);
      const n = 1 + ((i + r * 2) % 3); for (let k = 0; k < n; k++) { const hh = 1.05 + ((i * 7 + r * 3 + k) % 5) * 0.1; const so = new THREE.Mesh(sotG(hh), sotM); so.position.set(x - (n - 1) * 0.07 + k * 0.14, gy0 - 0.05, z - k * 0.03); so.rotation.set(-0.03 + k * 0.02, (k - 1) * 0.06, ((i * 13 + r + k) % 7 - 3) * 0.02); so.castShadow = true; S.add(so); }
      if ((i + r) % 2 === 0) { const st = bx(0.22, 0.45, 0.16, stoneM, x + 0.32, gy0 + 0.2, z + 0.05, S); st.castShadow = true; bx(0.3, 0.06, 0.22, stoneM, x + 0.32, gy0 + 0.45, z + 0.05, S); }
      if ((i * 3 + r) % 3 !== 1) { const cx = x + 0.12, cz = z + 0.2; const c = cyl(0.018, 0.02, 0.11, new THREE.MeshStandardMaterial({ color: 0xf0e8d8, roughness: 0.6 }), 8); c.position.set(cx, gy0 + 0.05, cz); S.add(c);
        const f = new THREE.Mesh(new THREE.PlaneGeometry(0.04, 0.08), FLAME_M.clone()); f.material.uniforms = { uT: { value: 0 }, uSeed: { value: i + r * 7 } }; f.position.set(cx, gy0 + 0.14, cz); S.add(f); A.candles.push(f); } }
    const crowM = new THREE.MeshStandardMaterial({ color: 0x0c0c10, roughness: 0.6 }); A.crows = [];
    for (const [x, z, ry] of [[GRAVES.x - 1.2, GRAVES.z - 0.5, 0.6], [GRAVES.x + 1.85, GRAVES.z + 1.4, -1.2], [GRAVES.x - 2.6, GRAVES.z + 1.4, 2.2]]) { const c = new THREE.Group(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), crowM); b.scale.set(0.8, 0.8, 1.4); c.add(b); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 6), crowM); hd.position.set(0, 0.06, 0.09); c.add(hd);
      const bk = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.05, 6), crowM); bk.rotation.x = Math.PI / 2; bk.position.set(0, 0.055, 0.14); c.add(bk); const tl = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.01, 0.1), crowM); tl.position.set(0, -0.01, -0.12); tl.rotation.x = 0.3; c.add(tl);
      c.position.set(x, groundY(x, z) + 1.2, z); c.rotation.y = ry; S.add(c); A.crows.push(c); } }
  // --- gradilište (zatvorenici grade) ---
  const BG = new THREE.Group(); BG.position.copy(BUILD); BG.rotation.y = 0.3; S.add(BG);
  for (let i = 0; i < 4; i++) for (const z of [-2, 2]) bx(0.22, 3.6, 0.22, wood, -3 + i * 2, 1.8, z, BG);
  for (const z of [-2, 2]) bx(6.6, 0.22, 0.24, wood, 0, 3.55, z, BG); for (let i = 0; i < 3; i++) bx(0.2, 0.22, 4.4, wood, -2 + i * 2, 3.7, 0, BG);
  for (let i = 0; i < 6; i++) bx(3.2, 0.2, 0.2, wood, 3.6, 0.1 + i * 0.2, -0.6 + (i % 3) * 0.25, BG);
  for (let i = 0; i < 8; i++) { const st = new THREE.Mesh(new THREE.DodecahedronGeometry(0.28, 0), rock); st.position.set(-4.2 + (i % 4) * 0.5, 0.2 + Math.floor(i / 4) * 0.35, 3.2); BG.add(st); }
  // --- seča šume (put) i cepanje drva ---
  for (let i = 0; i < 6; i++) { const row = i < 3 ? 0 : i < 5 ? 1 : 2; const col = i < 3 ? i : i < 5 ? i - 3 + 0.5 : 1; const lg = cyl(0.18, 0.2, 4.5, new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 1 }), 10); lg.rotation.z = Math.PI / 2; lg.position.set(ROAD.x - 1, groundY(ROAD.x, ROAD.z + 3.4) + 0.19 + row * 0.33, ROAD.z + 3.4 + (col - 1) * 0.38); lg.castShadow = true; S.add(lg); }
  for (let i = 0; i < 5; i++) { const st = cyl(0.22, 0.26, 0.45, new THREE.MeshStandardMaterial({ color: 0x6a5038, roughness: 1 }), 10); st.position.set(ROAD.x - 3 + i * 2, groundY(ROAD.x - 3 + i * 2, ROAD.z - 0.9) + 0.2, ROAD.z - 0.9); S.add(st); }
  for (let i = 0; i < 10; i++) await put("n", "Pine_" + (1 + i % 5), "A", ROAD.x - 8 + i * 1.8, groundY(ROAD.x - 8 + i * 1.8, ROAD.z - 5.5) - 0.1, ROAD.z - 5.5 - (i % 3), i, 0.9 + (i % 3) * 0.15);
  const block = cyl(0.3, 0.33, 0.5, new THREE.MeshStandardMaterial({ color: 0x6a5038, roughness: 1 }), 12); block.position.set(CHOP.x, groundY(CHOP.x, CHOP.z) + 0.25, CHOP.z); block.castShadow = true; S.add(block);
  for (let i = 0; i < 12; i++) { const lg = cyl(0.1, 0.1, 1.2, new THREE.MeshStandardMaterial({ color: 0x5a4230, roughness: 1 }), 8); lg.rotation.z = Math.PI / 2; lg.position.set(CHOP.x + 1.6, groundY(CHOP.x + 1.6, CHOP.z) + 0.1 + Math.floor(i / 4) * 0.19, CHOP.z - 0.6 + (i % 4) * 0.2 + (Math.floor(i / 4) % 2) * 0.1); lg.rotation.y = Math.PI / 2; lg.castShadow = true; S.add(lg); }
  // --- Fuchu: moderan betonski zatvor ---
  const conc = snow(new THREE.MeshStandardMaterial({ color: 0xa8a8a4, roughness: 0.92 })); const concD = snow(new THREE.MeshStandardMaterial({ color: 0x8a8a88, roughness: 0.95 }));
  const F = new THREE.Group(); F.position.copy(FUCHU); S.add(F);
  bx(13, 5, 0.5, conc, -8.5, 2.5, 12, F); bx(13, 5, 0.5, conc, 8.5, 2.5, 12, F); bx(30, 5, 0.5, conc, 0, 2.5, -12, F); bx(0.5, 5, 24, conc, -15, 2.5, 0, F); bx(0.5, 5, 24, conc, 15, 2.5, 0, F);
  bx(4.4, 1.3, 0.8, concD, 0, 4.4, 12.1, F); for (const sx of [-1, 1]) bx(0.6, 5.4, 0.9, concD, sx * 2.25, 2.7, 12.1, F);
  { const plate = new THREE.MeshStandardMaterial({ color: 0x3a3e44, metalness: 0.6, roughness: 0.5 }); A.fuLeaves = [];
    for (const sx of [-1, 1]) { const pv = new THREE.Group(); pv.position.set(FUCHU.x + sx * 1.95, 0, FUCHU.z + 12.4); S.add(pv); A.fuLeaves.push(pv);
      const lf = new THREE.Group(); lf.position.x = -sx * 0.975; pv.add(lf); bx(1.95, 0.9, 0.1, plate, 0, 0.45, 0, lf); bx(1.95, 0.12, 0.12, plate, 0, 3.7, 0, lf); bx(1.95, 0.12, 0.12, plate, 0, 2.2, 0, lf);
      for (let k = 0; k < 9; k++) { const b = cyl(0.02, 0.02, 2.9, iron, 6); b.position.set(-0.88 + k * 0.22, 2.3, 0); lf.add(b); } lf.traverse((n) => n.isMesh && (n.castShadow = true)); } }
  { class Helix extends THREE.Curve { constructor(L) { super(); this.L = L; } getPoint(u) { const a = u * this.L / 0.28 * Math.PI * 2; return new THREE.Vector3(u * this.L - this.L / 2, Math.sin(a) * 0.2, Math.cos(a) * 0.2); } }
    const wireM = new THREE.MeshStandardMaterial({ color: 0x5a5a58, metalness: 0.7, roughness: 0.4 });
    for (const [x, L] of [[-8.75, 12.5], [8.75, 12.5]]) { const tb = new THREE.Mesh(new THREE.TubeGeometry(new Helix(L), 900, 0.007, 4, false), wireM); tb.position.set(x, 5.25, 12); F.add(tb);
      for (let k = 0; k <= 10; k++) { const po = bx(0.05, 0.6, 0.05, iron, x - L / 2 + k * L / 10, 5.25, 12, F); po.rotation.x = -0.35; } }
    const tw = new THREE.Group(); tw.position.set(-4.6, 0, 10.6); F.add(tw); for (const [a, b] of [[-0.9, -0.9], [0.9, -0.9], [-0.9, 0.9], [0.9, 0.9]]) bx(0.22, 7.4, 0.22, concD, a, 3.7, b, tw);
    bx(2.6, 1.0, 2.6, conc, 0, 7.6, 0, tw); const gl = glow(0xffd8a0, 1.4); bx(2.62, 0.45, 2.62, gl, 0, 8.35, 0, tw); bx(3.2, 0.25, 3.2, concD, 0, 8.7, 0, tw);
    const spot = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.2, 0.3, 10), iron); spot.position.set(0, 9.0, 1.0); spot.rotation.x = 0.8; tw.add(spot);
    for (const sx of [-1, 1]) { const lm = bx(0.3, 0.2, 0.2, glow(0xffd090, 2.0), sx * 2.25, 4.95, 12.6, F); } }
  const gateF = new THREE.Group();
  const winTex = canvasTex(512, 256, (g, w, h) => { g.fillStyle = "#b4b4b0"; g.fillRect(0, 0, w, h); for (let r = 0; r < 3; r++) for (let c = 0; c < 10; c++) { g.fillStyle = (r + c) % 4 === 0 ? "#e8c890" : "#2a2e34"; g.fillRect(14 + c * 50, 20 + r * 80, 26, 44); g.fillStyle = "#555"; for (let k = 0; k < 3; k++) g.fillRect(16 + c * 50 + k * 9, 20 + r * 80, 2, 44); } });
  const blk = new THREE.MeshStandardMaterial({ map: winTex, roughness: 0.9 });
  for (const [x, z, ry] of [[-5, 0, 0], [6, -3, Math.PI / 2]]) { const b = bx(16, 10, 6, blk, x, 5, z, F, ry); b.material = [conc, conc, conc, conc, blk, blk]; bx(16.6, 0.4, 6.6, concD, x, 10.2, z, F, ry); }
  bx(2.4, 9, 2.4, conc, 13.5, 4.5, 10.5, F); bx(3.4, 1.6, 3.4, concD, 13.5, 9.8, 10.5, F); bx(3.8, 0.3, 3.8, conc, 13.5, 10.7, 10.5, F);
  A.fuGate = new THREE.Group(); S.add(A.fuGate);
  { const road = new THREE.Mesh(new THREE.PlaneGeometry(4, 22), snow(new THREE.MeshStandardMaterial({ color: 0x6a665e, roughness: 1 }))); road.rotation.x = -Math.PI / 2; road.position.set(FUCHU.x, 0.03, FUCHU.z + 23.5); road.receiveShadow = true; S.add(road); }
  // dolina sa gradom (townLights) i litica
  A.town = new THREE.Group(); S.add(A.town); A.townWin = [];
  { const TC = V(88, 0, -10); const wallM = snow(new THREE.MeshStandardMaterial({ color: 0x5a4a3a, roughness: 1 })); const roofM = snow(new THREE.MeshStandardMaterial({ color: 0x3a3430, roughness: 1 }));
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 70; i++) { const st = i % 7; const x = TC.x - 16 + Math.floor(i / 7) * 3.4 + rnd() * 1.2, z = TC.z - 18 + st * 5.6 + rnd() * 1.4; const y = groundY(x, z); const w = 2 + rnd() * 1.2, d = 2.4 + rnd() * 1.4, hh = 1.6 + rnd() * 0.6;
      const h = new THREE.Group(); h.position.set(x, y, z); h.rotation.y = (rnd() - 0.5) * 0.2; A.town.add(h); bx(w, hh, d, wallM, 0, hh / 2, 0, h);
      const rf = new THREE.Mesh(new THREE.ConeGeometry(Math.max(w, d) * 0.78, 1.3, 4), roofM); rf.rotation.y = Math.PI / 4; rf.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); rf.position.y = hh + 0.62; h.add(rf);
      const m = new THREE.MeshBasicMaterial({ color: 0x000000 }); m.userData.on = rnd(); A.townWin.push(m); for (const sx of [-1, 1]) { const wn = new THREE.Mesh(new THREE.PlaneGeometry(0.75, 0.6), m); wn.position.set(sx * w * 0.25, hh * 0.55, d / 2 + 0.01); h.add(wn); const wb = wn.clone(); wb.position.z = -d / 2 - 0.01; wb.rotation.y = Math.PI; h.add(wb); } }
    for (let k = 0; k < 7; k++) for (let j = 0; j < 12; j++) { const x = TC.x - 17 + j * 3, z = TC.z - 15.4 + k * 5.6; const m = new THREE.MeshBasicMaterial({ color: 0x000000 }); m.userData.on = 0.15 + rnd() * 0.85; m.userData.lamp = 1; A.townWin.push(m); const l = new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), m); l.position.set(x, groundY(x, z) + 2.2, z); A.town.add(l); }
    const rockM = snow(new THREE.MeshStandardMaterial({ color: 0x4a4744, roughness: 1, flatShading: true }));
    const cl = new THREE.Mesh(new THREE.CylinderGeometry(6, 9, 12, 9, 3), rockM); const pa = cl.geometry.attributes.position; for (let i = 0; i < pa.count; i++) { const yy = pa.getY(i); if (yy < 5.9) { pa.setX(i, pa.getX(i) * (0.85 + ((i * 37) % 11) / 30)); pa.setZ(i, pa.getZ(i) * (0.85 + ((i * 53) % 13) / 34)); } }
    cl.geometry.computeVertexNormals(); cl.position.set(64, 6 + groundY(64, -10) - 0.4, -10); cl.castShadow = cl.receiveShadow = true; A.town.add(cl);
    const top = new THREE.Mesh(new THREE.CylinderGeometry(6.1, 6.1, 0.3, 9), snow(new THREE.MeshStandardMaterial({ color: 0xeef2f8, roughness: 0.9 }))); top.position.set(64, 12 + groundY(64, -10) - 0.3, -10); A.town.add(top);
    A.cliffTop = 12 + groundY(64, -10) - 0.15; }
  A.town.visible = false;
  // japanski park: kamena lampa i bor kod klupe
  toro(S, PARK.x + 1.2, PARK.z - 2.4, 0.9); await put("n", "TwistedTree_2", "A", PARK.x + 2.4, 0, PARK.z - 3.2, 0.6, 0.5);
  // ćebe, rupa u snegu, kontra svetlo
  A.blanket = new THREE.Mesh(new THREE.SphereGeometry(1, 20, 12), snowMat(new THREE.MeshStandardMaterial({ color: 0x5a4a3c, roughness: 1 }), "A")); A.blanket.castShadow = true; S.add(A.blanket);
  A.snowHole = new THREE.Group(); const sh1 = new THREE.Mesh(new THREE.CircleGeometry(0.45, 24), new THREE.MeshBasicMaterial({ color: 0x050403 })); sh1.rotation.x = -Math.PI / 2; A.snowHole.add(sh1);
  for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.DodecahedronGeometry(0.16, 0), snow(new THREE.MeshStandardMaterial({ color: 0x5a4a3a, roughness: 1 }))); const a = i * 0.7; c.position.set(Math.cos(a) * 0.6, 0.03, Math.sin(a) * 0.6); c.scale.y = 0.45; A.snowHole.add(c); } S.add(A.snowHole);
  A.rim = new THREE.SpotLight(0xb8c8ff, 0, 12, 0.5, 0.7, 1.2); S.add(A.rim, A.rim.target);
}

// =====================================================================
// SET H: japanska soba (detinjstvo) — bogata i siromašna varijanta
// =====================================================================
const HM = {}; const HX = 1400;
async function buildH() {
  const S = SETS.H;
  for (let ix = 0; ix < 4; ix++) for (let iz = 0; iz < 2; iz++) { const tm = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.8), MK.tatami); tm.rotation.x = -Math.PI / 2; tm.position.set(HX - 1.4 + ix * 0.92, 0.0, -0.9 + iz * 1.82); tm.receiveShadow = true; S.add(tm); }
  const sm = new THREE.MeshStandardMaterial({ map: shojiTex, emissive: 0x6080c0, emissiveMap: shojiTex, emissiveIntensity: 0.35, roughness: 0.9, side: THREE.DoubleSide });
  HM.shojiM = sm;
  for (let i = 0; i < 4; i++) { const p = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 2.0), sm); p.position.set(HX - 1.43 + i * 0.95, 1.0, -1.85); S.add(p); }
  const wall = (len, x, z, ry) => { bx(len, 1.0, 0.07, MK.plank, x, 0.5, z, S, ry); bx(len, 1.5, 0.06, MK.plaster, x, 1.75, z, S, ry); };
  wall(3.8, HX - 1.95, 0, Math.PI / 2); wall(3.8, HX + 1.95, 0, Math.PI / 2); bx(4, 0.5, 0.08, MK.plaster, HX, 2.25, -1.85, S);
  for (let i = 0; i < 4; i++) bx(0.12, 0.12, 4, MK.post, HX - 1.5 + i, 2.5, 0, S);
  for (const x of [-1.95, 1.95]) for (const z of [-1.85, 1.85]) bx(0.12, 2.6, 0.12, MK.post, HX + x, 1.3, z, S);
  // irori
  const ir = new THREE.Group(); ir.position.set(HX + 0.6, 0, 0.5); S.add(ir);
  bx(0.9, 0.06, 0.9, MK.post, 0, 0.01, 0, ir); bx(0.75, 0.05, 0.75, new THREE.MeshStandardMaterial({ color: 0x4a4440, roughness: 1 }), 0, 0.02, 0, ir);
  HM.embers = new THREE.Mesh(new THREE.SphereGeometry(0.11, 12, 8), glow(0xff5a1a, 2.0)); HM.embers.scale.y = 0.35; HM.embers.position.y = 0.05; ir.add(HM.embers);
  const kettle = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), iron); kettle.scale.y = 0.8; kettle.position.y = 0.45; ir.add(kettle); const hook = cyl(0.01, 0.01, 2, iron); hook.position.y = 1.5; ir.add(hook);
  // futon sa ocem
  HM.rich = new THREE.Group(); S.add(HM.rich);
  const futon = bx(1.0, 0.1, 2.0, new THREE.MeshStandardMaterial({ color: 0xe8e2d4, roughness: 1 }), HX - 0.9, 0.05, 0.2, HM.rich);
  HM.quilt = bx(1.04, 0.14, 1.2, new THREE.MeshStandardMaterial({ color: 0x6a3a44, roughness: 1 }), HX - 0.9, 0.24, 0.62, HM.rich);
  const pil = bx(0.4, 0.1, 0.22, new THREE.MeshStandardMaterial({ color: 0xd8d0c0, roughness: 1 }), HX - 0.9, 0.15, -0.65, HM.rich);
  await put("p", "CandleStick", "H", HX - 0.1, 0, -0.9, 0, 1.4, { parent: HM.rich });
  HM.cflame = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 0.12), FLAME_M.clone()); HM.cflame.material.uniforms = { uT: { value: 0 }, uSeed: { value: 3 } }; HM.cflame.position.set(HX - 0.1 - 0.064, 0.33, -0.9); HM.rich.add(HM.cflame);
  HM.candle = new THREE.PointLight(0xffb070, 3.5, 6, 2); HM.candle.position.set(HX - 0.16, 0.42, -0.9); HM.candle.castShadow = true; HM.candle.shadow.mapSize.set(512, 512); HM.candle.shadow.bias = -0.003; S.add(HM.candle);
  // siromašna varijanta: pocepani papir, prazna činija, kutija
  HM.poor = new THREE.Group(); S.add(HM.poor);
  for (let i = 0; i < 5; i++) { const t = new THREE.Mesh(new THREE.PlaneGeometry(0.18 + i * 0.03, 0.22), new THREE.MeshBasicMaterial({ color: 0x0a0e18 })); t.position.set(HX - 1.2 + i * 0.6, 0.8 + (i % 3) * 0.45, -1.83); HM.poor.add(t); }
  bx(0.5, 0.3, 0.38, MK.plank, HX - 0.6, 0.15, -0.3, HM.poor);
  await put("p", "Bucket_Wooden_1", "H", HX + 1.2, 0, -1.2, 0.3, 1, { parent: HM.poor });
  HM.hemi = new THREE.HemisphereLight(0x405070, 0x1a120c, 0.35); S.add(HM.hemi);
  HM.fire = new THREE.PointLight(0xff8a40, 3, 6, 2); HM.fire.position.set(HX + 0.6, 0.5, 0.5); S.add(HM.fire);
  HM.moon = new THREE.SpotLight(0x9ab0e8, 30, 9, 0.6, 0.8, 1.5); HM.moon.position.set(HX + 0.3, 2.2, -3.2); HM.moon.target.position.set(HX - 0.4, 0, 0.6); S.add(HM.moon, HM.moon.target);
}
// =====================================================================
// SET K: sudnica
// =====================================================================
const K = {}; const KX = 1000;
async function buildK() {
  const S = SETS.K;
  const panelTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#3a2618"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(10,6,3,0.8)"; g.lineWidth = 6; g.strokeRect(14, 14, w - 28, h - 28); g.strokeStyle = "rgba(120,80,50,0.25)"; g.lineWidth = 2; g.strokeRect(24, 24, w - 48, h - 48); for (let i = 0; i < 60; i++) { g.fillStyle = `rgba(20,10,4,${Math.random() * 0.2})`; g.fillRect(Math.random() * w, 0, 1, h); } }, [6, 2]);
  const panel = new THREE.MeshStandardMaterial({ map: panelTex, roughness: 0.6 });
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshStandardMaterial({ map: plankTex, roughness: 0.7 })); fl.rotation.x = -Math.PI / 2; fl.position.set(KX, 0, 0); fl.receiveShadow = true; S.add(fl);
  bx(12, 5, 0.2, panel, KX, 2.5, -4.2, S); bx(0.2, 5, 9, panel, KX - 6, 2.5, 0, S); bx(0.2, 5, 9, panel, KX + 6, 2.5, 0, S);
  bx(5.4, 0.6, 2.0, panel, KX, 0.3, -3.0, S); K.bench = bx(5.2, 1.15, 0.45, panel, KX, 1.17, -2.2, S); bx(5.4, 0.08, 0.7, MK.post, KX, 1.78, -2.3, S);
  const flagM = new THREE.MeshStandardMaterial({ color: 0xe8e2d4, roughness: 1 }); bx(1.8, 1.1, 0.03, flagM, KX, 3.6, -4.08, S); const sun = new THREE.Mesh(new THREE.CircleGeometry(0.3, 32), new THREE.MeshStandardMaterial({ color: 0xb01c1c })); sun.position.set(KX, 3.6, -4.06); S.add(sun);
  for (let i = 0; i < 3; i++) for (const x of [-3, 3]) { await put("p", "Bench", "K", KX + x, 0, 1.4 + i * 1.2, 0, 0.9); }
  bx(1.4, 0.95, 0.06, MK.post, KX, 0.48, 0.35, S); bx(1.4, 0.06, 0.4, MK.post, KX, 0.97, 0.2, S);
  K.block = bx(0.16, 0.04, 0.16, MK.post, KX + 0.9, 1.84, -2.25, S);
  K.gavel = new THREE.Group(); K.gavel.position.set(KX + 1.22, 1.9, -2.25); S.add(K.gavel);
  const gh = cyl(0.011, 0.013, 0.3, MK.post, 10); gh.rotation.z = Math.PI / 2; gh.position.x = -0.16; K.gavel.add(gh);
  const gd = cyl(0.035, 0.035, 0.12, new THREE.MeshStandardMaterial({ color: 0x2a1a10, roughness: 0.4 }), 18); gd.position.set(-0.32, 0, 0); K.gavel.add(gd); K.gavel.traverse((n) => n.isMesh && (n.castShadow = true));
  K.hemi = new THREE.HemisphereLight(0x504a46, 0x141010, 0.5); S.add(K.hemi);
  K.top = new THREE.SpotLight(0xffe0c0, 90, 10, 0.3, 0.55, 1.4); K.top.position.set(KX, 5.6, -0.2); K.top.target.position.set(KX, 0, -0.2); K.top.castShadow = true; K.top.shadow.mapSize.set(1024, 1024); K.top.shadow.bias = -0.0005; S.add(K.top, K.top.target);
  K.bench_l = new THREE.SpotLight(0xffd0a0, 50, 12, 0.6, 0.7, 1.5); K.bench_l.position.set(KX + 2, 4.6, 1.5); K.bench_l.target.position.set(KX, 1.6, -2.6); S.add(K.bench_l, K.bench_l.target);
  K.win = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 2.4), glow(0xc8d8f0, 0.9)); K.win.position.set(KX - 5.88, 2.8, -1.5); K.win.rotation.y = Math.PI / 2; S.add(K.win);
}
// =====================================================================
// SET T: zatvorski vagon voza
// =====================================================================
const T = {}; const TX = 1200;
async function buildT() {
  const S = SETS.T;
  const fl = bx(3, 0.1, 9, new THREE.MeshStandardMaterial({ map: plankTex, roughness: 0.8 }), TX, -0.05, 0, S);
  for (const sx of [-1, 1]) { bx(0.1, 2.5, 9, MK.plank, TX + sx * 1.45, 1.25, 0, S); bx(0.45, 0.45, 8.6, MK.plank, TX + sx * 1.15, 0.225, 0, S); }
  bx(3, 0.1, 9, MK.post, TX, 2.5, 0, S); bx(3, 2.5, 0.1, MK.plank, TX, 1.25, -4.5, S); bx(3, 2.5, 0.1, MK.plank, TX, 1.25, 4.5, S);
  for (let i = 0; i < 7; i++) bx(3, 0.08, 0.12, MK.post, TX, 2.42, -4 + i * 1.33, S);
  T.snowM = new THREE.ShaderMaterial({ uniforms: { uT: { value: 0 } }, vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uT; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      void main(){ vec3 c = mix(vec3(0.18,0.22,0.32), vec3(0.4,0.46,0.58), vUv.y); float s = 0.0;
        for (int i = 0; i < 3; i++) { float fi = float(i); vec2 p = vUv * vec2(6.0 + fi*4.0, 4.0 + fi*3.0); p.x += uT * (3.0 + fi*2.5); p.y += uT * (0.6 + fi*0.3) + p.x*0.15; vec2 id = floor(p); vec2 f = fract(p) - 0.5; float r = h(id + fi*7.0);
          f.x *= 0.35; s += smoothstep(0.08, 0.0, length(f - vec2(r - 0.5, h(id.yx) - 0.5) * 0.6)) * step(0.4, r); }
        float trees = step(vUv.y, 0.25 + 0.12 * sin(vUv.x * 17.0 + uT * 9.0) * sin(vUv.x * 5.0 + uT * 4.0));
        c = mix(c, vec3(0.08,0.1,0.12), trees * 0.8); c += s * 0.8; gl_FragColor = vec4(c, 1.0); }` });
  for (const sx of [-1, 1]) for (let i = 0; i < 3; i++) { const w = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 0.6), T.snowM); w.position.set(TX + sx * 1.39, 1.55, -2.6 + i * 2.6); w.rotation.y = -sx * Math.PI / 2; S.add(w);
    for (let k = 0; k < 4; k++) { const b = cyl(0.012, 0.012, 0.6, iron, 6); b.position.set(TX + sx * 1.37, 1.55, -2.6 + i * 2.6 - 0.33 + k * 0.22); S.add(b); } }
  T.lamp = new THREE.PointLight(0xffb070, 4, 7, 2); T.lamp.position.set(TX, 2.2, 0.5); S.add(T.lamp);
  T.bulb = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), glow(0xffc080, 5)); T.bulb.position.set(TX, 2.25, 0.5); S.add(T.bulb);
  T.hemi = new THREE.HemisphereLight(0x5a6a90, 0x1a140e, 0.45); S.add(T.hemi);
  T.cold = new THREE.SpotLight(0x9ab0e0, 25, 8, 0.7, 0.8, 1.5); T.cold.position.set(TX - 1.2, 1.6, -2.6); T.cold.target.position.set(TX + 0.8, 0.6, -1.5); S.add(T.cold, T.cold.target);
}

const MODES = {
  night: { zen: [0.025, 0.04, 0.11], hor: [0.16, 0.2, 0.36], glw: [0.32, 0.36, 0.55], stars: 1, moonC: 0xa8bcff, moonI: 1.5, moonP: [-40, 60, -30], hemi: [0x3a4c86, 0x9aa6c8, 0.55], fog: [0x1e2a50, 0.012], snow: 1, ground: 0xdfe6f6, gr: 0.82, em: 1, disc: 1, fall: 1, rain: 0, tint: [0.92, 0.98, 1.1], exp: 1.15 },
  dawn: { zen: [0.16, 0.2, 0.4], hor: [0.95, 0.6, 0.45], glw: [1.0, 0.55, 0.35], stars: 0.1, moonC: 0xffb890, moonI: 1.6, moonP: [60, 14, 10], hemi: [0x8a90c0, 0xd8c8c8, 0.75], fog: [0x8a7a8e, 0.011], snow: 1, ground: 0xe8e4ee, gr: 0.82, em: 0.35, disc: 0, fall: 0, rain: 0, tint: [1.0, 0.97, 1.0], exp: 1.05 },
  rain: { zen: [0.03, 0.035, 0.05], hor: [0.1, 0.11, 0.14], glw: [0.12, 0.13, 0.16], stars: 0, moonC: 0x8090a8, moonI: 0.55, moonP: [-30, 60, -20], hemi: [0x303848, 0x1c2026, 0.5], fog: [0x161a22, 0.03], snow: 0, ground: 0x24262a, gr: 0.28, em: 0.8, disc: 0, fall: 0, rain: 1, tint: [0.92, 0.97, 1.05], exp: 1.25 },
  summer: { zen: [0.02, 0.03, 0.08], hor: [0.1, 0.13, 0.22], glw: [0.2, 0.24, 0.36], stars: 1, moonC: 0x9fb0e0, moonI: 1.6, moonP: [-40, 60, -30], hemi: [0x3a4870, 0x1a2014, 0.8], fog: [0x101626, 0.012], snow: 0, ground: 0x283220, gr: 0.95, em: 1, disc: 1, fall: 0, rain: 0, tint: [0.94, 0.98, 1.08], exp: 1.45 },
  dusk: { zen: [0.1, 0.12, 0.28], hor: [0.7, 0.45, 0.42], glw: [0.8, 0.45, 0.3], stars: 0.3, moonC: 0xffb890, moonI: 1.1, moonP: [50, 16, 30], hemi: [0x6a70a0, 0xc8b8b8, 0.6], fog: [0x6a5a6e, 0.014], snow: 1, ground: 0xe0dce8, gr: 0.82, em: 1, disc: 0, fall: 0.7, rain: 0, tint: [1.03, 0.97, 0.98], exp: 1.1 },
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
function makePuffMat() {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, uniforms: { uT: { value: 0 }, uA: { value: 0.5 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uT; uniform float uA; varying vec2 vUv; float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      void main(){ vec2 c = vUv - 0.5; float r = length(c); float nz = n(c*5.0 + uT*0.7) * 0.6 + n(c*11.0 - uT) * 0.4; float a = smoothstep(0.5, 0.1, r + (nz - 0.5) * 0.3) * uA; gl_FragColor = vec4(vec3(0.85,0.88,0.92)*a, a); }` });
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
    cig.updateMatrixWorld(true); const ep = C.ember ? C.ember.getWorldPosition(new THREE.Vector3()) : V(CX + 0.06, 0.84, 0.03);
    sm.position.set(ep.x, ep.y + 0.3 + 0.005, ep.z); S.add(sm); C.smoke.push(sm);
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
  const sp = (w, h, pos, ry) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.03), steelMat); m.position.copy(pos); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; S.add(m); return m; };
  for (const sx of [-1, 1]) for (let y = 0; y < HT; y += 1.8) sp(2 * HD, 1.795, V(DX + sx * (HW + 0.015), y + 0.9, 0), -sx * Math.PI / 2);
  const WY = 6.35, WW = 0.2, WH = 0.26;
  sp(2 * HW, WY - WH, V(DX, (WY - WH) / 2, -HD - 0.015), 0); sp(2 * HW, HT - WY - WH, V(DX, WY + WH + (HT - WY - WH) / 2, -HD - 0.015), 0);
  for (const sx of [-1, 1]) sp(HW - WW, 2 * WH, V(DX + sx * (WW + (HW - WW) / 2), WY, -HD - 0.015), 0);
  const seamM = new THREE.MeshStandardMaterial({ color: 0x1a1c20, metalness: 0.5, roughness: 0.6 });
  for (let y = 1.8; y < HT; y += 1.8) for (const sx of [-1, 1]) { const sm = new THREE.Mesh(new THREE.BoxGeometry(0.006, 0.006, 2 * HD), seamM); sm.position.set(DX + sx * HW, y, 0); S.add(sm); }
  D.rain = particles(1400, V(2, 3, 1.2), 0.08, 9, "rain"); D.rain.material.uniforms.uOrigin.value.set(DX, 5.0, -HD - 0.9); D.rain.material.uniforms.uCol.value.set(0.6, 0.66, 0.8); S.add(D.rain);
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
  { const HXc = 0.5, HZc = -0.75, hw = 0.36, hd = 0.3;
    const sh = new THREE.Shape(); sh.moveTo(-2, -2); sh.lineTo(2, -2); sh.lineTo(2, 2); sh.lineTo(-2, 2); sh.lineTo(-2, -2);
    const hp = new THREE.Path(); hp.moveTo(HXc - hw, -HZc - hd); hp.lineTo(HXc + hw, -HZc - hd); hp.lineTo(HXc + hw, -HZc + hd); hp.lineTo(HXc - hw, -HZc + hd); hp.lineTo(HXc - hw, -HZc - hd); sh.holes.push(hp);
    const fm = new THREE.MeshStandardMaterial({ map: plankTex.clone(), roughness: 0.8, color: 0x8a7a6a }); fm.map.repeat.set(1.5, 1.5); fm.map.needsUpdate = true;
    const fl = new THREE.Mesh(new THREE.ShapeGeometry(sh), fm); fl.rotation.x = -Math.PI / 2; fl.position.set(GX, 0.0, 0); fl.receiveShadow = true; S.add(fl);
    G.cover = bx(2 * hw + 0.02, 0.02, 2 * hd + 0.02, fm, GX + HXc, 0.008, HZc, S);
    const pg = new THREE.BoxGeometry(2 * hw, 1, 2 * hd, 4, 6, 4); const pp = pg.attributes.position; for (let i = 0; i < pp.count; i++) { const y = pp.getY(i); const f = 1 - (0.5 - y) * 0.25; pp.setX(i, pp.getX(i) * f + vnoise(pp.getY(i) * 6, pp.getZ(i) * 6, 2) * 0.04); pp.setZ(i, pp.getZ(i) * f + vnoise(pp.getY(i) * 6, pp.getX(i) * 6, 3) * 0.04); } pg.computeVertexNormals();
    const pm = new THREE.MeshStandardMaterial({ map: dirtTex, roughness: 1, side: THREE.BackSide, color: 0x9a8a7a });
    G.pit = new THREE.Mesh(pg, pm); G.pit.position.set(GX + HXc, -0.5, HZc); G.pit.receiveShadow = true; S.add(G.pit);
    G.board = bx(2 * hw, 0.025, 0.14, fm, GX + HXc - hw + 0.02, 0.06, HZc + 0.1, S); G.board.geometry.translate(hw - 0.02, 0, 0); G.board.position.x = GX + HXc - hw; G.board.rotation.y = 0.0;
    G.splinters = new THREE.Group(); S.add(G.splinters);
    for (let i = 0; i < 10; i++) { const a = (i / 10) * Math.PI * 2; const sp = bx(0.12 + (i % 3) * 0.05, 0.012, 0.025, fm, GX + HXc + Math.cos(a) * (hw + 0.02), 0.012, HZc + Math.sin(a) * (hd + 0.02), G.splinters); sp.rotation.set(0.2 * (i % 2 ? 1 : -1), a + 0.4, 0.3); }
    for (let i = 0; i < 3; i++) bx(0.7, 0.02, 0.13, fm, GX + 1.25 + i * 0.05, 0.02 + i * 0.02, HZc + 0.55 + i * 0.16, G.splinters).rotation.y = 0.3 + i * 0.5;
    G.pileG = new THREE.Group(); G.pileG.position.set(GX + 1.25, 0, HZc + 0.1); S.add(G.pileG);
    for (let i = 0; i < 7; i++) { const c = new THREE.Mesh(new THREE.DodecahedronGeometry(0.22 - i * 0.02, 1), dirtMat); c.position.set(Math.cos(i * 2.1) * 0.12 * (i > 0), 0.02, Math.sin(i * 2.1) * 0.15 * (i > 0)); c.scale.y = 0.45; c.castShadow = c.receiveShadow = true; G.pileG.add(c); }
    G.dirt = particles(220, V(0.5, 0.7, 0.4), 0.02, -0.9, "snow"); G.dirt.material.uniforms.uCol.value.set(0.35, 0.26, 0.17); G.dirt.material.blending = THREE.NormalBlending; G.dirt.material.uniforms.uOrigin.value.set(GX + HXc + 0.35, -0.2, HZc); S.add(G.dirt);
  }
  for (const x of [-1, 1]) await put("v", "Wall_Plaster_Straight", "G", GX + x, 0, -2, 0);
  for (const z of [-1, 1]) { await put("v", "Wall_Plaster_Straight", "G", GX - 2, 0, z, Math.PI / 2); await put("v", "Wall_Plaster_Straight", "G", GX + 2, 0, z, -Math.PI / 2); }
  await put("v", "Wall_Plaster_Door_Flat", "G", GX - 1, 0, 2, Math.PI); await put("v", "Wall_Plaster_Straight", "G", GX + 1, 0, 2, Math.PI);
  for (let x = -1.5; x <= 1.51; x += 1) for (let z = -1.5; z <= 1.51; z += 1) rivetPlate(0.98, 0.98, 0.04, S, V(GX + x, 2.98, z), 0, Math.PI / 2);
  for (let x = -2; x <= 2.01; x += 1) { const beam = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.12, 4), plateMat); beam.position.set(GX + x, 2.92, 0); beam.castShadow = true; S.add(beam); }
  // mali prozor visoko na zidu (manji od mačke)
  { const wz = -1.93, wy = 2.48, wx = GX + 0.55; bx(0.26, 0.22, 0.08, plateMat, wx, wy, wz - 0.02, S).visible = false;
    const sky = new THREE.Mesh(new THREE.PlaneGeometry(0.18, 0.14), glow(0x9ab0e0, 1.6)); sky.position.set(wx, wy, wz + 0.001); S.add(sky);
    for (const [w, h, x, y] of [[0.24, 0.03, 0, 0.085], [0.24, 0.03, 0, -0.085], [0.03, 0.2, -0.105, 0], [0.03, 0.2, 0.105, 0]]) bx(w, h, 0.05, rustIron, wx + x, wy + y, wz + 0.02, S);
    for (let i = 0; i < 3; i++) { const b = cyl(0.007, 0.007, 0.15, iron, 6); b.position.set(wx - 0.05 + i * 0.05, wy, wz + 0.03); S.add(b); }
    G.winBeam = new THREE.SpotLight(0xb0c4f0, 30, 6, 0.25, 0.6, 1.5); G.winBeam.position.set(wx, wy, wz + 0.05); G.winBeam.target.position.set(GX + 0.2, 0, 0.4); S.add(G.winBeam, G.winBeam.target); }
  const holeM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uR: { value: 1 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uR; varying vec2 vUv; void main(){ vec2 c = vUv-0.5; float d = length(c*vec2(1.0,1.3))*2.0/uR; float a = smoothstep(1.0, 0.75, d); vec3 col = mix(vec3(0.0), vec3(0.16,0.1,0.06), smoothstep(0.2, 1.0, d)); gl_FragColor = vec4(col, a); }` });
  G.holeM = holeM;
  G.hole = new THREE.Group(); G.pile = new THREE.Group();
  const plankM = new THREE.MeshStandardMaterial({ color: 0x3a2a1e, roughness: 0.9 });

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
  const timM = new THREE.MeshStandardMaterial({ color: 0x4a3626, roughness: 1 });
  for (let z = TZ + 4.2; z > TZ - 5.5; z -= 1.25) { for (const sx of [-1, 1]) { const p = bx(0.08, 0.75, 0.08, timM, GX + sx * 0.36, 0.3, z, S); p.rotation.z = sx * 0.12; } bx(0.86, 0.08, 0.1, timM, GX, 0.7, z, S); }
  const rootM = new THREE.MeshStandardMaterial({ color: 0x3a2a1c, roughness: 1 });
  for (let i = 0; i < 18; i++) { const z = TZ + 4 - i * 0.55; const a = 0.6 + (i % 5) * 0.4; const pts = [V(Math.cos(a) * 0.5, 0.5 + Math.sin(a) * 0.5, 0), V(Math.cos(a) * 0.4, 0.5 + Math.sin(a) * 0.35, 0.05), V(Math.cos(a) * 0.35 + 0.03, 0.42 + Math.sin(a) * 0.25, 0.1)];
    const r = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, 0.008 + (i % 3) * 0.004, 5), rootM); r.position.set(GX, 0, z); S.add(r); }
  G.tunnelDust = particles(500, V(1.0, 1.0, 8), 0.012, 0.05, "snow"); G.tunnelDust.material.uniforms.uOrigin.value.set(GX, 0.0, TZ); G.tunnelDust.material.uniforms.uCol.value.set(0.6, 0.5, 0.4); S.add(G.tunnelDust);
  const tfloor = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 12), new THREE.MeshStandardMaterial({ map: dirtTex, roughness: 1 })); tfloor.rotation.x = -Math.PI / 2; tfloor.position.set(GX, 0.0, TZ); tfloor.receiveShadow = true; S.add(tfloor);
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
function hugW(u) { return ease((u - 0.5) / 0.16); }
function HUGIK(me, other, dy) {
  const mk = (side, sgn, lvl) => ({ side, w: (u) => hugW(u), target: (u, a) => { const o = ACT[other]; const c = bonePos(o, lvl); return c.add(actFwd(o).multiplyScalar(-0.12)).add(actRight(a).multiplyScalar(0.13 * sgn)).add(V(0, dy, 0)); },
    pole: (u, a) => bonePos(a, "upperarm_" + side).add(actRight(a).multiplyScalar(0.5 * sgn)).add(V(0, -0.45, 0)).add(actFwd(a).multiplyScalar(-0.1)) });
  return [mk("r", 1, "spine_03"), mk("l", -1, "spine_03")];
}
const SEATF = V(PARK.x + 0.04, 0.6, PARK.z - 0.55), SEATC = V(PARK.x + 0.04, 0.6, PARK.z + 0.55), SEATC_ROOT = V(PARK.x - 0.29, 0.058, PARK.z + 0.55);
const gy = (x, z, dy = 0) => V(x, groundY(x, z) + dy, z);
// Šabloni kadrova: [set, camFrom, lookFrom, camTo, lookTo, fov, focus, aperture, extra]
// Vremena u extra (open, pull, hatch, blackout, flash, from, holeGrow) su udeo kadra 0..1.
const TORCH_GD = ["gd", "Idle_Torch_Loop", V(-6, 0, 11.4), 0.3, { hold: { l: "torch" } }];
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
  guardWalk: ["A", null, null, null, null, 36, "head:gd", 0.0009, { mode: "night", cast: [["gd", "Walk_Loop", null, Math.PI / 2, { walk: [V(-10.5, 0, 11.6), V(-6.0, 0, 11.6), 1.2], hold: { l: "torch" } }]], rel: ["gd", [3.2, -0.75, -0.15], [2.8, -0.55, -0.12], -0.25] }],
  guardWalk2: ["A", null, null, null, null, 34, "head:gd", 0.0009, { mode: "night", cast: [["gd", "Walk_Loop", null, -Math.PI / 2, { walk: [V(6.0, 0, 11.7), V(1.5, 0, 11.7), 1.1], hold: { l: "torch" } }]], rel: ["gd", [2.6, 0.6, 0.1], [2.3, 0.4, 0.05], -0.15] }],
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
  beat: ["B", V(BX + 0.05, 1.45, 1.88), V(BX - 0.15, 1.15, 0.2), V(BX - 0.1, 1.4, 1.85), V(BX - 0.2, 1.1, 0.2), 58, "head:pr", 0.0012, { bMode: "dim", hits: [0.4], cast: [["pr", null, V(BX - 0.55, 0, 0.2), Math.PI / 2, { seq: [["Idle_Loop", 0], ["Hit_Head", [0.4, 0], { rate: 0.7 }], ["Crouch_Idle_Loop", [0.4, 0.55], { rate: 0.5 }]] }], ["gd", null, V(BX + 0.22, 0, 0.2), -Math.PI / 2, { seq: [["Idle_Loop", 0], ["Punch_Cross", [0.4, -0.32]], ["Idle_Loop", [0.4, 0.75]]], hold: { l: "baton" } }]] }],
  cold: ["B", null, null, null, null, 34, "head:pr", 0.0012, { bMode: "dim", breath: "pr", cast: [["pr", "Idle_Loop", V(BX - 0.3, 0, 0.4), 0.3, { rate: 0.4, shiver: 0.04 }]], rel: ["pr", [1.6, 0.3, -0.2], [1.3, 0.25, -0.15], -0.2] }],
  lockPick: ["B", V(BX + 0.75, 1.02, 2.3), V(BX + 0.58, 0.97, 2.02), V(BX + 0.72, 1.0, 2.24), V(BX + 0.58, 0.97, 2.02), 30, "lock", 0.0022, { wire: 1, jiggle: 1, cast: [["pr", "Pistol_Aim_Down", null, 0, { handTo: ["hand_r", V(BX + 0.46, 0.9, 1.9)], handJit: 0.006 }]] }],
  sprint: ["A", V(1.5, 1.4, 30), V(0, 1.4, 45), V(1.2, 1.5, 32), V(0, 1.4, 47), 38, "head:pr", 0.0004, { mode: "dawn", cast: [["pr", "Sprint_Loop", null, 0, { walk: [V(0.5, 0, 32.5), V(0.5, 0, 48), 6.0] }]] }],
  cuffsB: ["B", null, null, null, null, 30, "cuff", 0.003, { cuffs: 1, cast: [["pr", "Sitting_Idle_Loop", PRB, 0.9]], relB: ["pr", "hand_r", [0.55, 0.6, 0.18], [0.45, 0.5, 0.14], 0.03] }],
  rainWall: ["A", V(-24, 2.2, 6), V(-14, 4, -2), V(-22, 2.4, 4.5), V(-14, 4.2, -2), 40, V(-14, 4, 0), 0.0002, { mode: "rain" }],
  dStand: ["D", V(DX, 1.55, 2.6), V(DX, 1.4, -0.5), V(DX, 1.55, 1.7), V(DX, 1.5, -0.5), 44, "head:pr", 0.0007, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0]] }],
  dWall: ["D", V(DX + 0.1, 0.45, 1.7), V(DX, 1.7, -0.3), V(DX + 0.08, 0.5, 1.4), V(DX, 1.9, -0.3), 50, "head:pr", 0.0008, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0, { rate: 0.5 }]] }],
  dWallUp: ["D", V(DX + 0.05, 0.4, 0.6), V(DX, 4, -0.4), V(DX + 0.05, 0.4, 0.5), V(DX, 7, -0.6), 64, V(DX, 4, -0.5), 0.0002, {}],
  dTilt: ["D", V(DX, 1.4, 1.4), V(DX, 2.4, -0.6), V(DX, 1.45, 1.3), V(DX, 6.2, -0.85), 50, V(DX, 6.3, -0.85), 0.0002, { cast: [["pr", "Idle_Loop", V(DX, 0, -0.15), 0]] }],
  dClimb: ["D", V(DX + 0.05, 2.1, 2.2), V(DX, 2.0, -0.2), V(DX + 0.05, 5.4, 2.0), V(DX, 5.4, -0.2), 46, "head:pr", 0.0006, { climb: [0.75, 4.2], cast: [["pr", "Sitting_Idle_Loop", V(DX + 0.0, 0.75, 0), Math.PI / 2, { rate: 0.5, bones: [["thigh_l", [-0.15, 0, 0]], ["thigh_r", [-0.15, 0, 0]], ["upperarm_l", [0, 0, 0.5]], ["upperarm_r", [0, 0, -0.5]]] }]] }],
  dClimbLow: ["D", V(DX + 0.05, 1.2, 1.9), V(DX, 1.6, -0.2), V(DX + 0.05, 2.2, 1.8), V(DX, 2.6, -0.2), 46, "head:pr", 0.0006, { climb: [0.2, 1.2], cast: [["pr", "Sitting_Idle_Loop", V(DX + 0.0, 0.2, 0), Math.PI / 2, { rate: 0.5, bones: [["thigh_l", [-0.15, 0, 0]], ["thigh_r", [-0.15, 0, 0]], ["upperarm_l", [0, 0, 0.5]], ["upperarm_r", [0, 0, -0.5]]] }]] }],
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
  laborWall: ["A", V(7, 1.5, 18.5), V(0, 0.8, 12.6), V(5.8, 1.6, 17.6), V(0, 0.8, 12.6), 38, V(0, 0.8, 12.6), 0.0004, { mode: "dawn", cast: [["pr", "Fixing_Kneeling", V(-2.5, 0, 12.6), 0.2], ["pr2", "Fixing_Kneeling", V(0.2, 0, 12.4), -0.3, { off: 1.4 }], ["pr3", "Fixing_Kneeling", V(2.8, 0, 12.8), 0.5, { off: 2.6 }], ["gd", "Idle_Torch_Loop", V(1.5, 0, 15.2), Math.PI + 0.3, { hold: { l: "torch" } }]] }],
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
  // ======== NOVI KADROVI (ispravke) ========
  mapHold: ["X", V(0, 0, 0), V(0, 0, -1), V(0, 0, 0), V(0, 0, -1), 40, null, 0.0001, {}],
  village: ["A", V(-1.6, 1.75, 23.5), V(0.2, 1.5, 40), V(-0.7, 1.65, 26.5), V(0.2, 1.5, 42), 40, V(0, 1.5, 33), 0.0003, { mode: "dawn", cast: [["host", "Walk_Loop", null, Math.PI, { walk: [V(1.3, 0, 37), V(1.1, 0, 28), 1.0] }], ["mother", "Walk_Loop", null, 0, { walk: [V(-1.6, 0, 30.5), V(-1.6, 0, 37), 0.85] }], ["child", "Walk_Loop", null, 0, { walk: [V(-1.0, 0, 30.7), V(-1.0, 0, 37), 0.85], rate: 1.35 }], ["farmer", "Idle_Talking_Loop", V(2.6, 0, 33.5), -Math.PI / 2 - 0.3]] }],
  fatherDeath: ["H", V(HX - 1.8, 1.75, 1.65), V(HX - 0.75, 0.25, 0.0), V(HX - 1.65, 1.6, 1.4), V(HX - 0.75, 0.25, 0.05), 40, V(HX - 0.8, 0.3, -0.3), 0.0012, { hMode: "rich", cover: { who: "father", color: 0x7a3c48, w: 0.55, h: 0.2, lift: 0.02 }, fill: [V(HX - 1.4, 1.4, 0.6), 2.2, 0xffc890], cast: [["father", "Death01", null, 0, { once: 1, off: 2.39, pelvisAt: V(HX - 0.85, 0.2, 0.15), ik: [{ side: "r", target: (u, a) => bonePos(a, "spine_02").add(V(0, 0.16, 0)).add(actRight(a).multiplyScalar(0.06)), pole: (u, a) => bonePos(a, "upperarm_r").add(actRight(a).multiplyScalar(0.4)).add(V(0, 0.1, 0)) }, { side: "l", target: (u, a) => bonePos(a, "spine_02").add(V(0, 0.18, 0)).add(actRight(a).multiplyScalar(-0.05)), pole: (u, a) => bonePos(a, "upperarm_l").add(actRight(a).multiplyScalar(-0.4)).add(V(0, 0.1, 0)) }, { side: "r", leg: 1, target: (u, a) => { const p = bonePos(a, "pelvis"); const ax = p.clone().sub(bonePos(a, "neck_01")).setY(0).normalize(); const sd = new THREE.Vector3(-ax.z, 0, ax.x); return p.add(ax.multiplyScalar(0.86)).add(sd.multiplyScalar(0.09)).setY(p.y - 0.02); }, pole: (u, a) => bonePos(a, "pelvis").add(V(0, 0.8, 0)) }, { side: "l", leg: 1, target: (u, a) => { const p = bonePos(a, "pelvis"); const ax = p.clone().sub(bonePos(a, "neck_01")).setY(0).normalize(); const sd = new THREE.Vector3(-ax.z, 0, ax.x); return p.add(ax.multiplyScalar(0.86)).add(sd.multiplyScalar(-0.09)).setY(p.y - 0.02); }, pole: (u, a) => bonePos(a, "pelvis").add(V(0, 0.8, 0)) }] }], ["mother", "Crouch_Idle_Loop", V(HX - 0.15, 0, -0.25), -Math.PI / 2, { rate: 0.3, shiver: 0.015, post: (u, a) => a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(0.45, 0, 0))) }], ["child", "Idle_Loop", V(HX + 0.25, 0, 0.55), -Math.PI / 2 - 0.4, { rate: 0.4, post: (u, a) => a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(0.5, 0, 0))) }]] }],
  shack: ["H", V(HX - 0.05, 0.95, 1.15), V(HX - 0.62, 0.5, -0.2), V(HX - 0.15, 0.9, 0.95), V(HX - 0.62, 0.5, -0.2), 34, "head:child", 0.0016, { hMode: "poor", cast: [["child", "Sitting_Idle_Loop", null, 0.35, { rate: 0.5, pelvisAt: V(HX - 0.6, 0.36, -0.3), hold: { r: "bowl" } }]] }],
  harbor: ["A", V(HARB.x - 15, 2.3, HARB.z + 6.5), V(HARB.x - 5, 0.8, HARB.z), V(HARB.x - 13.6, 2.1, HARB.z + 5.6), V(HARB.x - 5, 0.8, HARB.z), 40, V(HARB.x - 4.5, 0.8, HARB.z), 0.0004, { mode: "dawn", harbor: 1, cast: [["young", "Fixing_Kneeling", V(HARB.x - 4.8, 0.48, HARB.z + 1.0), Math.PI, { rate: 0.6 }], ["farmer", "Walk_Loop", null, Math.PI / 2, { walk: [V(HARB.x - 13, 0.48, HARB.z - 0.3), V(HARB.x - 6, 0.48, HARB.z - 0.3), 1.0], hold: { r: "log" } }]] }],
  docksSleep: ["A", V(HARB.x + 3.7, 1.3, HARB.z + 5.0), V(HARB.x + 2.1, 0.25, HARB.z + 4.2), V(HARB.x + 3.5, 1.2, HARB.z + 4.8), V(HARB.x + 2.1, 0.25, HARB.z + 4.2), 38, V(HARB.x + 2.45, 0.3, HARB.z + 3.4), 0.0012, { mode: "night", heavy: 1, breath: "young", cover: { who: "young", color: 0x5a4a3c, w: 0.55, h: 0.2 }, fill: [V(HARB.x + 3.2, 1.6, HARB.z + 4.0), 2.5, 0xffb070], cast: [["young", "Death01", null, 0.2 + Math.PI, { once: 1, off: 2.39, pelvisAt: V(HARB.x + 2.1, 0.14, HARB.z + 3.95), ik: [{ side: "r", target: (u, a) => bonePos(a, "spine_02").add(V(0, 0.16, 0)).add(actRight(a).multiplyScalar(0.06)), pole: (u, a) => bonePos(a, "upperarm_r").add(actRight(a).multiplyScalar(0.4)).add(V(0, 0.1, 0)) }, { side: "l", target: (u, a) => bonePos(a, "spine_02").add(V(0, 0.18, 0)).add(actRight(a).multiplyScalar(-0.05)), pole: (u, a) => bonePos(a, "upperarm_l").add(actRight(a).multiplyScalar(-0.4)).add(V(0, 0.1, 0)) }, { side: "r", leg: 1, target: (u, a) => { const p = bonePos(a, "pelvis"); const ax = p.clone().sub(bonePos(a, "neck_01")).setY(0).normalize(); const sd = new THREE.Vector3(-ax.z, 0, ax.x); return p.add(ax.multiplyScalar(0.86)).add(sd.multiplyScalar(0.09)).setY(p.y - 0.02); }, pole: (u, a) => bonePos(a, "pelvis").add(V(0, 0.8, 0)) }, { side: "l", leg: 1, target: (u, a) => { const p = bonePos(a, "pelvis"); const ax = p.clone().sub(bonePos(a, "neck_01")).setY(0).normalize(); const sd = new THREE.Vector3(-ax.z, 0, ax.x); return p.add(ax.multiplyScalar(0.86)).add(sd.multiplyScalar(-0.09)).setY(p.y - 0.02); }, pole: (u, a) => bonePos(a, "pelvis").add(V(0, 0.8, 0)) }] }]] }],
  burglarySneak: ["A", V(0.6, 1.35, 38.2), V(-5.4, 1.0, 42), V(0.1, 1.3, 38.9), V(-5.4, 1.0, 42), 38, "head:young", 0.0006, { mode: "night", cast: [["young", "Crouch_Fwd_Loop", null, -1.17, { walk: [V(-1.4, 0, 40.4), V(-4.4, 0, 41.7), 0.8] }], ["partner", "Crouch_Fwd_Loop", null, -1.2, { walk: [V(-0.4, 0, 40.0), V(-3.4, 0, 41.3), 0.8], off: 1.1 }]] }],
  burglaryFight: ["A", V(-1.0, 1.35, 44.6), V(-5.0, 1.15, 42), V(-1.3, 1.3, 44.1), V(-5.0, 1.15, 42), 36, V(-4.6, 1.2, 42), 0.0008, { mode: "night", hits: [0.42], cast: [["host", null, V(-5.25, 0, 42), Math.PI / 2, { seq: [["Idle_Loop", 0], ["Hit_Head", [0.42, 0], { rate: 0.7 }], ["Death01", [0.42, 0.5], { rate: 1.1, off: 0.2 }]], hold: { l: "lantern" } }], ["partner", null, V(-4.55, 0, 42.15), -Math.PI / 2, { seq: [["Idle_Loop", 0], ["Punch_Cross", [0.42, -0.32], { rate: 1.0 }], ["Idle_Loop", [0.42, 0.7]]], hold: { r: "baton" } }], ["young", "Idle_Loop", V(-4.2, 0, 41.3), -Math.PI / 2 - 0.5, { rate: 0.6 }]] }],
  fleeSnow: ["A", V(1.6, 1.45, 27.2), V(-1.2, 1.2, 38), V(1.4, 1.4, 27.8), V(-0.8, 1.1, 36), 40, "head:young", 0.0005, { mode: "night", heavy: 1, cast: [["young", "Sprint_Loop", null, 2.88, { walk: [V(-2.6, 0, 42.5), V(0.4, 0, 29), 5.0] }]] }],
  partner: ["A", V(-5.3, 1.45, 43.9), V(-3.9, 1.15, 41.9), V(-5.2, 1.42, 43.6), V(-3.9, 1.15, 41.9), 34, "head:partner", 0.0012, { mode: "night", sepia: 1, cast: [["host", "Death01", V(-5.6, 0, 41.6), Math.PI / 2, { once: 1, off: 2.39 }], ["partner", "Idle_Loop", V(-4.4, 0, 42.3), -Math.PI / 2 - 0.4, { hold: { r: "baton" } }], ["young", "Idle_Loop", V(-3.6, 0, 41.4), -Math.PI / 2 + 0.3, { rate: 0.5 }]] }],
  court: ["K", V(KX + 1.8, 2.0, 4.6), V(KX, 1.45, -2.2), V(KX + 1.4, 1.9, 4.0), V(KX, 1.45, -2.2), 40, V(KX, 1.4, 0), 0.0005, { cuffs: 1, cast: [["pr", "Idle_Loop", V(KX, 0, -0.1), Math.PI, { rate: 0.5 }], ["gd", "Idle_Loop", V(KX + 0.9, 0, 0.8), Math.PI + 0.3, { hold: { r: "baton" } }], ["judge", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(KX, 1.42, -2.75) }], ["judge2", "Sitting_Talking_Loop", null, 0, { pelvisAt: V(KX - 1.5, 1.42, -2.75), rate: 0.6 }], ["judge3", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(KX + 1.5, 1.42, -2.75), off: 0.5 }]] }],
  court2: ["K", V(KX - 0.9, 1.75, 0.9), V(KX, 1.75, -2.6), V(KX - 0.7, 1.75, 0.6), V(KX, 1.8, -2.6), 36, "head:judge", 0.0008, { kWarm: 1, cast: [["judge", "Sitting_Talking_Loop", null, 0, { pelvisAt: V(KX, 1.42, -2.75), rate: 0.7 }], ["judge2", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(KX - 1.5, 1.42, -2.75) }], ["judge3", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(KX + 1.5, 1.42, -2.75), off: 0.5 }]] }],
  gavel: ["K", V(KX + 1.05, 2.12, -1.5), V(KX + 0.3, 1.98, -2.35), V(KX + 0.95, 2.08, -1.62), V(KX + 0.3, 1.96, -2.35), 36, V(KX + 0.22, 1.9, -2.25), 0.003, { red: 1, gavel: 0.62, gavelAt: V(KX + 0.55, 1.92, -2.25), hits: [0.62], kFlash: 0.62,
    cast: [["judge", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(KX, 1.42, -2.75), ik: [{ side: "l", target: () => K.gavel.localToWorld(V(0.03, 0, 0)), pole: (u, a) => bonePos(a, "upperarm_l").add(V(0.4, -0.5, 0)) }] }]] }],
  courtSentence: ["K", V(KX + 0.35, 1.58, 1.3), V(KX, 1.6, 0.0), V(KX + 0.1, 1.62, 0.42), V(KX, 1.62, 0.0), 36, "head:fug", 0.0016, { red: 1, cuffs: 1, cuffWho: "fug", shake: 0.004, kFlash: 0.02, cast: [["fug", "Idle_Loop", V(KX, 0, -0.1), 0, { rate: 0.3, shiver: 0.03, post: (u, a) => a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(-0.12 * ease(u / 0.3), 0, 0))) }]] }],
  laborChop: ["A", gy(CHOP.x - 4.2, CHOP.z + 3.8, 1.7), gy(CHOP.x + 0.5, CHOP.z, 0.9), gy(CHOP.x - 3.6, CHOP.z + 3.2, 1.6), gy(CHOP.x + 0.5, CHOP.z, 0.9), 40, gy(CHOP.x, CHOP.z, 1), 0.0005, { mode: "day", breath: "pr", cast: [["pr", "Sword_Attack", gy(CHOP.x - 0.75, CHOP.z), Math.PI / 2, { rate: 0.8, hold: { r: "axe" } }], ["pr2", "Push_Loop", null, -Math.PI / 2, { walk: [gy(CHOP.x + 4, CHOP.z + 1.5), gy(CHOP.x + 1.8, CHOP.z + 1.5), 0.7], hold: { r: "log" } }], ["pr3", "Sword_Attack", gy(CHOP.x + 2.2, CHOP.z - 2.2), 0.4, { rate: 0.6, off: 0.6, hold: { r: "shovel" } }], ["gd", "Idle_Loop", gy(CHOP.x - 1.6, CHOP.z - 2.6), 0.6, { hold: { r: "rifle" } }]] }],
  laborCollapse: ["A", gy(CHOP.x + 1.6, CHOP.z + 7.6, 1.4), gy(CHOP.x + 1.3, CHOP.z + 2.6, 0.7), gy(CHOP.x + 1.9, CHOP.z + 7.0, 1.2), gy(CHOP.x + 2.0, CHOP.z + 2.6, 0.4), 44, gy(CHOP.x + 1.6, CHOP.z + 2.6, 0.5), 0.0009, { mode: "day", wp: [{ k: "lcLog", make: "wlog", at: (u) => { const L = logOn("pr2"); if (u < 0.5) return L; const G = { p: gy(CHOP.x + 2.35, CHOP.z + 3.05, 0.11), d: V(0.95, 0, 0.3) }; const e = clamp01((u - 0.5) / 0.1); const pp = L.p.clone().lerp(G.p, e * e); const bounce = u > 0.6 ? Math.abs(Math.sin((u - 0.6) * 30)) * 0.05 * Math.exp(-(u - 0.6) * 25) : 0; return { p: pp.add(V(0, bounce, 0)), d: L.d.clone().lerp(G.d, e) }; } }],
    cast: [["pr2", null, null, 1.93, { walk: [gy(CHOP.x - 0.4, CHOP.z + 3.6), gy(CHOP.x + 2.6, CHOP.z + 2.5), 0.8], walkStop: 0.5, seq: [["Walk_Loop", 0, { rate: 0.7 }], ["Death01", [0.5, 0], { rate: 0.9 }]], blend: 0.25, ik: carryIK((u) => (u < 0.5 ? logOn("pr2") : null)) }],
    ["gd", "Walk_Loop", null, -2.3, { walk: [gy(CHOP.x + 4.6, CHOP.z + 0.6), gy(CHOP.x + 3.2, CHOP.z + 1.8), 1.1], fromU: 0.55, arrive: 1, hold: { r: "rifle" } }]] }],
  courtyard: ["A", V(-1.0, 1.55, 18.6), V(-5.4, 1.2, 13.4), V(-1.5, 1.5, 17.6), V(-5.4, 1.2, 13.4), 40, V(-5.2, 1.2, 13.4), 0.0005, { mode: "dawn", heavy: 1, cast: [["pr", "Idle_Loop", V(-8.4, 0, 12.6), 0, { shiver: 0.03 }], ["pr2", "Idle_Loop", V(-7.3, 0, 12.6), 0, { shiver: 0.035, off: 0.4 }], ["pr3", null, V(-6.2, 0, 12.6), 0, { seq: [["Idle_Loop", 0], ["Death01", 1.3, { rate: 0.9 }]] }], ["pr4", "Idle_Loop", V(-5.1, 0, 12.6), 0, { shiver: 0.03, off: 1.2 }], ["pr5", "Idle_Loop", V(-4.0, 0, 12.6), 0, { shiver: 0.04, off: 0.2 }], ["gd", null, null, -Math.PI / 2, { walk: [V(-2.0, 0, 14.2), V(-5.6, 0, 14.0), 1.4], seq: [["Walk_Loop", 0], ["Push_Loop", 2.6]], hold: { r: "baton" } }]] }],
  aerialAomori: ["A", V(-30, 22, 40), V(0, 2, 2), V(-24, 17, 32), V(0, 3, 2), 36, null, 0.00004, { mode: "night", cast: [TORCH_GD] }],
  aerialAkita: ["A", V(30, 16, 30), V(0, 3, 0), V(24, 13, 25), V(0, 4, 0), 38, null, 0.00004, { mode: "rain", flash: [0.6] }],
  beat2: ["B", V(BX - 0.2, 1.45, 1.88), V(BX - 0.25, 1.05, 0.25), V(BX - 0.35, 1.4, 1.85), V(BX - 0.3, 1.0, 0.25), 60, "head:pr", 0.0012, { bMode: "dim", hits: [0.3, 0.68], cast: [["pr", null, V(BX - 0.6, 0, 0.2), Math.PI / 2, { seq: [["Idle_Loop", 0], ["Hit_Head", [0.3, 0], { rate: 0.7 }], ["Hit_Chest", [0.68, 0], { rate: 0.6 }], ["Crouch_Idle_Loop", [0.68, 0.5]]] }], ["gd", null, V(BX + 0.2, 0, 0.15), -Math.PI / 2, { seq: [["Idle_Loop", 0], ["Punch_Cross", [0.3, -0.32]], ["Idle_Loop", [0.3, 0.7]]] }], ["gd2", null, V(BX - 1.15, 0, 0.75), Math.PI / 2 + 0.7, { seq: [["Idle_Loop", 0], ["Punch_Jab", [0.68, -0.3]], ["Idle_Loop", [0.68, 0.6]]], hold: { r: "baton" } }]] }],
  lockPick2: ["B", V(BX + 0.95, 1.25, 2.75), V(BX + 0.5, 0.98, 1.9), V(BX + 0.9, 1.2, 2.6), V(BX + 0.5, 0.98, 1.9), 36, "lock", 0.0016, { wire: 1, open: 0.55, cast: [["pr", "Pistol_Aim_Down", null, 0, { handTo: ["hand_r", V(BX + 0.46, 0.9, 1.9)] }]] }],
  dGuard: ["A", V(-24, 2.2, 6), V(-14, 4, -2), V(-22, 2.4, 4.5), V(-14, 4.2, -2), 40, V(-14, 4, 0), 0.0002, { mode: "rain", cast: [["gd", "Walk_Loop", null, Math.PI / 2 + 0.2, { walk: [V(-19, 0, -1.5), V(-16.5, 0, -0.8), 1.0], hold: { l: "lantern" } }]] }],
  dCold: ["D", V(DX + 0.12, 1.6, 0.75), V(DX, 1.5, -0.2), V(DX + 0.1, 1.58, 0.62), V(DX, 1.52, -0.2), 40, "head:pr", 0.001, { breath: "pr", cast: [["pr", "Idle_Loop", V(DX, 0, -0.25), 0, { shiver: 0.04, rate: 0.4 }]] }],
  dPush: ["D", V(DX + 0.1, 5.2, 0.1), V(DX, 6.3, -0.85), V(DX + 0.1, 5.3, 0.0), V(DX, 6.4, -0.95), 52, V(DX, 6.3, -0.85), 0.0004, { pushBars: [0.35, 0.6], flashD: [0.34] }],
  roofJump: ["A", V(-22.5, 2.2, 3.5), V(-15, 4.5, -2.5), V(-21.5, 1.8, 3.0), V(-16.5, 1.5, -2.8), 40, "head:pr", 0.0004, { mode: "rain", flash: [0.2], cast: [["pr", "Jump_Loop", null, -Math.PI / 2, { walk: [V(-14.4, 6.05, -2.3), V(-18.2, 0, -2.9), 4.2], arc: 1.4, from: 0.25 }]] }],
  hostCall: ["A", V(5.4, 1.65, 35.3), V(2.4, 1.2, 29), V(5.3, 1.65, 35.1), V(2.4, 1.2, 28), 38, "head:host", 0.0006, { mode: "night", cast: [["host", "Walk_Loop", null, Math.PI + 0.35, { walk: [V(4.6, 0, 33.6), V(2.3, 0, 27.5), 1.1], hold: { l: "lantern" } }]] }],
  train: ["T", V(TX + 1.0, 1.55, 3.0), V(TX - 0.9, 1.0, -1.0), V(TX + 0.9, 1.5, 2.6), V(TX - 0.9, 1.0, -1.2), 40, "head:pr", 0.0008, { train: 1, cuffs: 1, shake: 0.0015, breath: "pr", cast: [["pr", "Sitting_Idle_Loop", null, Math.PI / 2, { pelvisAt: V(TX - 1.05, 0.52, -0.9), rate: 0.4 }], ["pr2", "Sitting_Idle_Loop", null, Math.PI / 2, { pelvisAt: V(TX - 1.05, 0.52, 0.5), off: 0.6 }], ["pr3", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: V(TX + 1.05, 0.52, -2.2), off: 1.1 }], ["gd", "Idle_Loop", V(TX + 0.5, 0, 1.7), Math.PI + 0.4, { hold: { r: "rifle" } }]] }],
  abashiriArrive: ["A", V(15, 15, 40), V(0, 1, 18), V(9, 8.5, 31), V(0, 1.5, 15), 40, V(0, 1, 17), 0.00006, { mode: "day", heavy: 1, cast: [["pr", "Walk_Loop", null, Math.PI, { walk: [V(0.2, 0, 26), V(0.2, 0, 13), 0.9] }], ["pr2", "Walk_Loop", null, Math.PI, { walk: [V(-0.4, 0, 27.4), V(-0.4, 0, 14), 0.9], off: 0.4 }], ["pr3", "Walk_Loop", null, Math.PI, { walk: [V(0.3, 0, 28.8), V(0.3, 0, 15), 0.9], off: 0.8 }], ["pr4", "Walk_Loop", null, Math.PI, { walk: [V(-0.3, 0, 30.2), V(-0.3, 0, 16), 0.9], off: 1.1 }], ["pr5", "Walk_Loop", null, Math.PI, { walk: [V(0.2, 0, 31.6), V(0.2, 0, 17), 0.9], off: 0.2 }], ["gd", "Walk_Loop", null, Math.PI, { walk: [V(1.4, 0, 27), V(1.4, 0, 14), 0.9], hold: { r: "rifle" } }], ["gd2", "Walk_Loop", null, Math.PI, { walk: [V(-1.5, 0, 30.6), V(-1.5, 0, 17), 0.9], hold: { r: "rifle" } }]] }],
  buildCarry: ["A", gy(BUILD.x + 7.9, BUILD.z - 1.6, 1.6), gy(BUILD.x + 5.6, BUILD.z + 4.2, 1.3), gy(BUILD.x + 7.2, BUILD.z - 1.2, 1.6), gy(BUILD.x + 4.8, BUILD.z + 3.9, 1.3), 46, gy(BUILD.x + 5.4, BUILD.z + 4.0, 1.2), 0.0005, { mode: "day", heavy: 1, wp: [{ k: "bcBeam", make: "wbeam", at: (u) => { const A1 = ACT.pr, A2 = ACT.pr2; const p1 = logOn("pr").p, p2 = logOn("pr2").p; const d = p1.clone().sub(p2); const mid = p1.clone().lerp(p2, 0.5); return { p: mid, d }; } }],
    cast: [["pr", "Walk_Loop", null, -1.95, { walk: [gy(BUILD.x + 6.4, BUILD.z + 4.3), gy(BUILD.x + 3.6, BUILD.z + 3.2), 0.75], rate: 0.75, ik: carryIK(() => logOn("pr")) }],
    ["pr2", "Walk_Loop", null, -1.95, { walk: [gy(BUILD.x + 8.2, BUILD.z + 5.0), gy(BUILD.x + 5.4, BUILD.z + 3.9), 0.75], rate: 0.75, off: 0.5, ik: carryIK(() => logOn("pr2")) }],
    ["pr3", "Fixing_Kneeling", gy(BUILD.x + 1.4, BUILD.z + 1.6), 1.2, { rate: 0.8 }], ["gd", "Idle_Loop", gy(BUILD.x + 3.0, BUILD.z + 5.4), 2.6, { hold: { r: "rifle" } }]] }],
  graves: ["A", gy(GRAVES.x + 4.0, GRAVES.z + 3.4, 0.55), gy(GRAVES.x - 0.5, GRAVES.z - 0.2, 0.75), gy(GRAVES.x + 3.2, GRAVES.z + 2.9, 0.6), gy(GRAVES.x - 0.5, GRAVES.z - 0.2, 0.75), 40, gy(GRAVES.x + 1.2, GRAVES.z + 1.2, 0.6), 0.0012, { mode: "dusk", heavy: 1, fogD: 0.03, candles: 1 }],
  roadCut: ["A", gy(ROAD.x + 4.2, ROAD.z + 2.2, 1.6), gy(ROAD.x - 0.3, ROAD.z - 2.6, 1.1), gy(ROAD.x + 3.6, ROAD.z + 1.6, 1.5), gy(ROAD.x - 0.3, ROAD.z - 2.6, 1.1), 42, gy(ROAD.x - 0.4, ROAD.z - 2.6, 1), 0.0005, { mode: "day", wp: [{ k: "rcT1", make: "trunk", at: () => ({ p: gy(ROAD.x - 1.25, ROAD.z - 3.55) }) }, { k: "rcT2", make: "trunk", at: () => ({ p: gy(ROAD.x + 1.35, ROAD.z - 3.75) }) }, { k: "rcLog", make: "wlog", at: () => logOn("pr3") }],
    cast: [["pr", "Sword_Attack", gy(ROAD.x - 1.0, ROAD.z - 2.8), Math.PI + 0.25, { rate: 0.8, hold: { r: "axe" } }], ["pr2", "Sword_Attack", gy(ROAD.x + 1.6, ROAD.z - 3.0), Math.PI + 0.25, { rate: 0.75, off: 0.7, hold: { r: "axe" } }],
    ["pr3", "Walk_Loop", null, Math.PI / 2, { walk: [gy(ROAD.x - 4.5, ROAD.z + 0.6), gy(ROAD.x - 0.5, ROAD.z + 0.6), 0.75], rate: 0.75, ik: carryIK(() => logOn("pr3")) }],
    ["gd", "Idle_Loop", gy(ROAD.x - 3.2, ROAD.z - 1.6), 2.0, { hold: { r: "rifle" } }], ["gd2", "Idle_Loop", gy(ROAD.x + 2.7, ROAD.z - 1.7), -2.3, { rate: 0.5, hold: { r: "rifle" } }]] }],
  shoulder: ["B", V(BX - 0.15, 1.55, 0.85), V(BX - 0.9, 1.3, -0.6), V(BX - 0.2, 1.5, 0.75), V(BX - 0.9, 1.25, -0.6), 42, "head:pr", 0.002, { bMode: "dim", bFill: [V(BX - 0.2, 1.9, 0.3), 7], hits: [0.55], cast: [["pr", "Idle_Loop", V(BX - 0.9, 0, -0.6), 0.3, { rate: 0.3, bones: [["clavicle_r", [0, 0, -0.35], 0.4, 0.58], ["upperarm_r", [0.9, 0, -0.5], 0.42, 0.6], ["Head", [0.15, 0.35, 0.1], 0.3, 0.6]], shiver: 0.02 }]] }],
  hatch: ["B", V(BX - 0.25, 1.25, -0.35), V(BX - 0.9, 2.9, -1.0), V(BX - 0.3, 1.3, -0.4), V(BX - 0.9, 3.05, -1.0), 50, V(BX - 0.9, 2.9, -1.0), 0.0008, { bMode: "hatch", hatch: [0.02, 0.2],
    cast: [["pr", "Idle_Loop", null, 0.9, { rate: 0.4, pelvisAt: V(BX - 0.9, 2.05, -1.0), post: (u, a) => { const k = ease((u - 0.28) / 0.72); a.o.position.y += k * 1.45; const sq = 1 - 0.28 * Math.sin(Math.PI * clamp01((k - 0.25) / 0.6)); a.o.scale.x *= sq; a.o.scale.z *= sq; a.o.updateMatrixWorld(true); a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(-0.25, 0, 0))); },
      ik: [{ side: "r", target: (u, a) => { const k = ease((u - 0.28) / 0.72); return V(BX - 0.9 - 0.07, 3.12 + k * 1.2 + Math.sin(u * 30) * 0.01, -1.0 + 0.02); }, pole: (u, a) => bonePos(a, "upperarm_r").add(actRight(a).multiplyScalar(0.3)).add(actFwd(a).multiplyScalar(-0.2)) },
        { side: "l", target: (u, a) => { const k = ease((u - 0.28) / 0.72); return V(BX - 0.9 + 0.07, 3.14 + k * 1.2 + Math.cos(u * 27) * 0.01, -1.0 - 0.02); }, pole: (u, a) => bonePos(a, "upperarm_l").add(actRight(a).multiplyScalar(-0.3)).add(actFwd(a).multiplyScalar(-0.2)) }] }]] }],
  mountainWide: ["A", V(CAMP.x + 16, 7.5, CAMP.z + 18), V(CAMP.x - 4, 4, CAMP.z - 8), V(CAMP.x + 13, 6.2, CAMP.z + 15), V(CAMP.x - 3, 3, CAMP.z - 8), 40, V(CAMP.x, 0.6, CAMP.z), 0.0001, { mode: "night", fire: 1, fogD: 0.009, cast: [["fug", "Sitting_Idle_Loop", null, Math.PI / 2 + 0.2, { pelvisAt: V(CAMP.x - 1.15, 0.6, CAMP.z + 0.2) }]] }],
  camp: ["A", V(CAMP.x - 3.6, 1.4, CAMP.z + 3.4), V(CAMP.x, 0.7, CAMP.z), V(CAMP.x - 3.0, 1.3, CAMP.z + 2.8), V(CAMP.x, 0.8, CAMP.z), 40, V(CAMP.x - 0.9, 1.0, CAMP.z + 0.2), 0.0007, { mode: "night", fire: 1, fogD: 0.02, cast: [["fug", "Sitting_Idle_Loop", null, Math.PI / 2 + 0.2, { pelvisAt: V(CAMP.x - 1.15, 0.6, CAMP.z + 0.2) }]] }],
  campFace: ["A", null, null, null, null, 32, "head:fug", 0.0016, { mode: "night", fire: 1, fogD: 0.02, rim: "fug", cast: [["fug", "Sitting_Idle_Loop", null, Math.PI / 2 + 0.2, { rate: 0.5, pelvisAt: V(CAMP.x - 1.15, 0.6, CAMP.z + 0.2) }]], rel: ["fug", [0.95, 0.55, 0.0], [0.82, 0.45, 0.0], -0.04] }],
  mineEntrance: ["A", V(MINE.x + 3.4, 1.7, MINE.z + 6.4), V(MINE.x - 0.2, 1.3, MINE.z - 0.3), V(MINE.x + 2.8, 1.6, MINE.z + 5.4), V(MINE.x - 0.2, 1.3, MINE.z - 0.3), 40, "head:fug", 0.0004, { mode: "night", mine: 1, fogD: 0.02, rim: "fug", cast: [["fug", "Walk_Loop", null, 0.5, { walk: [V(MINE.x - 0.2, 0, MINE.z - 0.4), V(MINE.x + 0.75, 0, MINE.z + 1.4), 0.8], hold: { l: "torch" } }]] }],
  forage: ["A", gy(-31.6, -42.6, 1.25), gy(-29.6, -44.6, 0.55), gy(-31.3, -42.9, 1.15), gy(-29.6, -44.6, 0.5), 38, "head:fug", 0.0012, { mode: "summer", cast: [["fug", "Fixing_Kneeling", gy(-29.6, -44.6), -2.4, { rate: 0.5, hold: { r: "plant" } }]] }],
  frog: ["A", gy(-33.1, -43.2, 1.15), gy(-31.3, -44.0, 0.55), gy(-32.9, -43.4, 1.05), gy(-31.3, -44.0, 0.5), 40, gy(-31.6, -44.0, 0.4), 0.0016, { mode: "summer", cast: [["fug", "Crouch_Idle_Loop", gy(-31.1, -44.0), -Math.PI / 2 - 0.3, { rate: 0.5, hold: { r: "frog" } }]] }],
  steal: ["A", gy(GARDEN.x - 1.05, GARDEN.z - 0.55, 0.62), gy(GARDEN.x - 0.6, GARDEN.z + 0.8, 0.55), gy(GARDEN.x - 0.95, GARDEN.z - 0.4, 0.6), gy(GARDEN.x - 0.6, GARDEN.z + 0.8, 0.55), 46, gy(GARDEN.x - 0.6, GARDEN.z + 0.8, 0.5), 0.0012, { mode: "night", fill: [gy(GARDEN.x - 0.9, GARDEN.z - 0.2, 1.4), 2.2, 0xa8bcff], wp: [{ k: "gCar", make: "trunk", at: () => null }],
    cast: [["fug", "Crouch_Idle_Loop", gy(GARDEN.x - 0.62, GARDEN.z + 1.05), Math.PI + 0.3, { rate: 0.6, hold: { r: "carrot" }, holdIf: { r: (u) => u > 0.45 },
      ik: [{ side: "r", w: (u) => Math.min(ease(u / 0.25), 1), target: (u, a) => { const c = gy(GARDEN.x - 0.5, GARDEN.z + 0.5, 0.05); const up = bonePos(a, "spine_03").add(actFwd(a).multiplyScalar(0.25)).add(actRight(a).multiplyScalar(0.12)); return u < 0.45 ? c.clone().add(V(0, 0.12 * (1 - ease(u / 0.3)), 0)) : c.clone().add(V(0, Math.sin((u - 0.45) * 60) * 0.008, 0)).lerp(up, ease((u - 0.5) / 0.35)); }, pole: (u, a) => bonePos(a, "upperarm_r").add(V(0, 0.2, 0)).add(actRight(a).multiplyScalar(0.5)) }] }]] }],
  fugWalk: ["A", null, null, null, null, 36, "head:fug", 0.0009, { mode: "night", fogD: 0.016, rim: "fug", cast: [["fug", "Walk_Loop", null, 0.4, { walk: [V(CAMP.x + 1.5, 0, CAMP.z + 1.5), V(CAMP.x + 4.5, 0, CAMP.z + 8.5), 1.0], rate: 0.8 }]], rel: ["fug", [3.0, 0.3, 0.05], [2.5, 0.25, 0.05], -0.15] }],
  townLights: ["A", V(67.9, groundY(64, -10) + 11.85 + 2.5, -11.0), V(88, 0.5, -10), V(68.3, groundY(64, -10) + 11.85 + 2.3, -10.8), V(90, 0.5, -10), 50, V(88, 1, -10), 0.00002, { mode: "night", town: 1, cast: [["fug", "Idle_Loop", V(69.3, 0, -10.3), Math.PI / 2 - 0.15, { rate: 0.4, cliff: 1 }]] }],
  gSix: ["G", V(GX + 1.75, 2.55, -1.75), V(GX - 0.5, 0.95, 0.5), V(GX + 1.65, 2.45, -1.6), V(GX - 0.5, 0.95, 0.5), 52, V(GX - 0.3, 1.0, 0.4), 0.0003, { cuffs: 1, cast: [["pr", "Sitting_Idle_Loop", null, 0, { pelvisAt: V(GX - 1.3, 0.5, -0.45), rate: 0.4 }], ["gd", "Idle_Loop", V(GX - 1.55, 0, 1.25), Math.PI - 0.2], ["gd2", "Idle_Loop", V(GX - 0.7, 0, 1.45), Math.PI + 0.3, { off: 0.3 }], ["gd3", "Idle_Loop", V(GX + 0.15, 0, 1.45), Math.PI + 0.6, { off: 0.6, hold: { r: "baton" } }], ["gd4", "Idle_Loop", V(GX + 1.0, 0, 1.3), -Math.PI / 2 - 0.6, { off: 0.9 }], ["gd5", "Idle_Loop", V(GX + 1.45, 0, 0.45), -Math.PI / 2 - 0.3, { off: 1.2, hold: { r: "baton" } }], ["gd6", "Idle_Loop", V(GX + 0.2, 0, 0.35), -Math.PI / 2 - 0.9, { off: 1.5 }]] }],
  gWindow: ["G", V(GX - 0.45, 1.05, 0.9), V(GX + 0.55, 2.45, -1.95), V(GX - 0.4, 1.0, 0.75), V(GX + 0.55, 2.5, -1.95), 46, V(GX + 0.55, 2.4, -1.95), 0.0005, { cast: [["pr", "Idle_Loop", V(GX + 0.35, 0, -1.25), Math.PI - 0.15, { rate: 0.4, bones: [["Head", [-0.45, 0, 0]], ["neck_01", [-0.2, 0, 0]]] }]] }],
  gKneel: ["G", V(GX + 1.4, 2.0, 1.4), V(GX + 0.5, 0.15, -0.6), V(GX + 1.2, 1.8, 1.15), V(GX + 0.5, 0.15, -0.6), 44, V(GX + 0.5, 0.2, -0.6), 0.0008, { pry: [0.25, 0.7], cast: [["pr", "Fixing_Kneeling", V(GX + 0.5, 0, -0.05), Math.PI]] }],
  gBowl: ["G", V(GX + 1.0, 0.95, -1.85), V(GX + 0.5, 0.1, -0.5), V(GX + 0.9, 0.9, -1.8), V(GX + 0.5, 0.05, -0.5), 46, V(GX + 0.5, 0.1, -0.65), 0.0014, { hole: 0.35, dirtFly: 1, cast: [["pr", "Fixing_Kneeling", V(GX + 0.5, 0, -0.05), Math.PI, { rate: 1.2, hold: { r: "bowl" } }]] }],
  gDig2: ["G", V(GX + 0.95, 0.95, -1.85), V(GX + 0.5, -0.35, -0.65), V(GX + 0.85, 0.85, -1.8), V(GX + 0.5, -0.45, -0.65), 50, V(GX + 0.5, -0.4, -0.75), 0.0008, { hole: 1, dirtFly: 1, dirty: 0.6, cast: [["pr", "Fixing_Kneeling", V(GX + 0.5, -0.85, -0.6), Math.PI, { rate: 1.3, hold: { r: "bowl" } }]] }],
  tunnel: ["G", V(GX + 0.12, 0.42, TZ + 4.0), V(GX, 0.25, TZ), V(GX + 0.1, 0.42, TZ + 3.2), V(GX, 0.25, TZ - 1), 50, "head:pr", 0.0009, { dirty: 0.8, cast: [["pr", "Swim_Fwd_Loop", null, Math.PI, { walk: [V(GX, 0.2, TZ + 2.2), V(GX, 0.2, TZ + 0.6), 0.45], rate: 0.6 }]] }],
  gFound: ["G", V(GX - 1.4, 1.9, 1.55), V(GX + 0.5, 0.2, -0.7), V(GX - 1.2, 1.8, 1.35), V(GX + 0.5, 0.2, -0.7), 42, V(GX + 0.5, 0.3, -0.7), 0.0006, { hole: 1, gMorning: 1, cast: [["gd", "Fixing_Kneeling", V(GX + 0.5, 0, 0.15), Math.PI, { rate: 0.3, hold: { l: "lantern" } }], ["gd2", "Idle_Loop", V(GX + 1.3, 0, -0.2), -Math.PI / 2 - 0.4, { hold: { r: "lantern" } }], ["gd3", "Idle_Talking_Loop", V(GX - 0.3, 0, 0.8), Math.PI - 0.6, { rate: 0.8 }]] }],
  gEmpty: ["G", V(GX - 1.3, 1.75, 1.45), V(GX + 0.5, 0.0, -0.7), V(GX - 1.1, 1.65, 1.3), V(GX + 0.5, -0.2, -0.7), 42, V(GX + 0.5, 0.0, -0.7), 0.0006, { hole: 1, gMorning: 1 }],
  tunnelExit: ["G", V(GX + 0.05, 0.5, TZ + 0.5), V(GX, 0.5, TZ - 5.9), V(GX + 0.02, 0.5, TZ - 5.5), V(GX, 0.5, TZ - 7), 50, V(GX, 0.5, TZ - 5.5), 0.0003, { whiteOut: 0.7 }],
  park: ["A", V(PARK.x - 7.5, 2.6, PARK.z + 2.5), V(PARK.x, 0.9, PARK.z), V(PARK.x - 6.4, 2.3, PARK.z + 2.1), V(PARK.x, 0.9, PARK.z), 40, V(PARK.x, 1.0, PARK.z), 0.0003, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATF }]] }],
  copWalk: ["A", V(PARK.x - 4.4, 1.6, PARK.z - 2.6), V(PARK.x, 1.1, PARK.z + 1.5), V(PARK.x - 4.0, 1.6, PARK.z - 2.4), V(PARK.x, 1.1, PARK.z + 1.8), 40, "head:cop", 0.0005, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATF }], ["cop", "Walk_Loop", null, Math.PI, { walk: [V(PARK.x - 0.9, 0, PARK.z + 4.5), V(PARK.x - 0.9, 0, PARK.z + 2.4), 1.2] }]] }],
  copSit: ["A", V(PARK.x - 3.0, 1.25, PARK.z + 1.6), V(PARK.x, 0.95, PARK.z), V(PARK.x - 2.8, 1.2, PARK.z + 1.4), V(PARK.x, 0.95, PARK.z), 38, "head:cop", 0.0006, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATF }], ["cop", "Sitting_Enter", SEATC_ROOT, -Math.PI / 2, { once: 1, off: 0.2 }]] }],
  belt: ["A", V(PARK.x - 1.3, 0.85, PARK.z + 1.0), V(PARK.x - 0.05, 0.72, PARK.z + 0.55), V(PARK.x - 1.2, 0.82, PARK.z + 0.9), V(PARK.x - 0.05, 0.7, PARK.z + 0.55), 34, "cuffBelt", 0.002, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATF }], ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATC }]] }],
  cigPack: ["A", V(PARK.x - 1.35, 1.12, PARK.z + 1.05), V(PARK.x - 0.05, 0.98, PARK.z + 0.45), V(PARK.x - 1.2, 1.1, PARK.z + 0.95), V(PARK.x - 0.05, 0.98, PARK.z + 0.42), 34, "head:cop", 0.0018, { mode: "day", fill: [V(PARK.x - 1.0, 1.5, PARK.z + 0.6), 2.0], cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { pelvisAt: SEATF }], ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2 - 0.15, { pelvisAt: SEATC, rate: 0.5, hold: { r: "pack" }, holdIf: { r: (u) => u > 0.45 },
    ik: [{ side: "r", w: (u) => ease(u / 0.25), target: (u, a) => { const pk = bonePos(a, "spine_03").add(actFwd(a).multiplyScalar(0.13)).add(actRight(a).multiplyScalar(-0.09)).add(V(0, -0.06 + Math.sin(u * 40) * 0.006, 0)); const out = bonePos(a, "spine_02").add(actFwd(a).multiplyScalar(0.36)).add(actRight(a).multiplyScalar(0.06)).add(V(0, 0.06, 0)); return pk.lerp(out, ease((u - 0.55) / 0.45)); }, pole: (u, a) => bonePos(a, "upperarm_r").add(V(0, -0.5, 0)).add(actRight(a).multiplyScalar(0.25)) }] }]] }],
  cigHand: ["A", V(PARK.x - 1.55, 1.12, PARK.z + 0.1), V(PARK.x - 0.3, 0.95, PARK.z + 0.0), V(PARK.x - 1.4, 1.08, PARK.z + 0.05), V(PARK.x - 0.3, 0.95, PARK.z - 0.05), 34, V(PARK.x - 0.32, 0.92, PARK.z + 0.02), 0.0016, { mode: "day", fill: [V(PARK.x - 1.1, 1.5, PARK.z), 2.0], cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2 + 0.15, { pelvisAt: SEATF, hold: { l: "cig" }, holdIf: { l: (u) => u > 0.58 },
    ik: [{ side: "l", w: (u) => ease((u - 0.22) / 0.2), target: (u, a) => { const M = V(PARK.x - 0.34, 0.9, PARK.z + 0.04); const mouth = bonePos(a, "Head").add(actFwd(a).multiplyScalar(0.2)).add(actRight(a).multiplyScalar(-0.06)).add(V(0, -0.12, 0)); const rest = bonePos(a, "spine_02").add(actFwd(a).multiplyScalar(0.3)).add(actRight(a).multiplyScalar(-0.18)); return u < 0.6 ? rest.lerp(M, ease((u - 0.25) / 0.22)) : M.clone().lerp(mouth, ease((u - 0.64) / 0.3)); }, pole: (u, a) => bonePos(a, "upperarm_l").add(V(0, -0.5, 0)).add(actRight(a).multiplyScalar(-0.3)) }] }],
    ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2 - 0.2, { pelvisAt: SEATC, rate: 0.6, hold: { r: "pack" },
    ik: [{ side: "r", target: (u, a) => { const M = V(PARK.x - 0.3, 0.88, PARK.z + 0.1); const st = bonePos(a, "spine_02").add(actFwd(a).multiplyScalar(0.36)).add(actRight(a).multiplyScalar(0.06)).add(V(0, 0.06, 0)); const back = bonePos(a, "spine_02").add(actFwd(a).multiplyScalar(0.3)).add(V(0, -0.05, 0)); return u < 0.65 ? st.lerp(M, ease(u / 0.3)) : M.clone().lerp(back, ease((u - 0.66) / 0.3)); }, pole: (u, a) => bonePos(a, "upperarm_r").add(V(0, -0.5, 0)).add(actRight(a).multiplyScalar(0.25)) }] }]] }],
  fugFace: ["A", null, null, null, null, 30, "head:fug", 0.0016, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { rate: 0.5, pelvisAt: SEATF }], ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2 - 0.3, { pelvisAt: SEATC }]], rel: ["fug", [0.9, -0.55, 0.02], [0.75, -0.45, 0.02], -0.03] }],
  fugFace2: ["A", null, null, null, null, 28, "head:fug", 0.0018, { mode: "day", cast: [["fug", "Sitting_Idle_Loop", null, -Math.PI / 2, { rate: 0.3, pelvisAt: SEATF, bones: [["Head", [0.35, 0, 0], 0.1, 0.8]] }], ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2 - 0.3, { pelvisAt: SEATC }]], rel: ["fug", [0.62, -0.2, 0.0], [0.55, -0.15, 0.0], -0.03] }],
  parkWide: ["A", V(PARK.x - 3.2, 1.3, PARK.z + 0.6), V(PARK.x, 1.0, PARK.z), V(PARK.x - 7.5, 2.4, PARK.z + 1.4), V(PARK.x, 1.0, PARK.z), 38, V(PARK.x, 1.0, PARK.z), 0.0004, { mode: "day", cast: [["fug", "Sitting_Talking_Loop", null, -Math.PI / 2 + 0.3, { rate: 0.7, pelvisAt: SEATF }], ["cop", "Sitting_Idle_Loop", null, -Math.PI / 2 - 0.3, { pelvisAt: SEATC }]] }],
  exitSnow: ["A", gy(-21, 13.5, 0.3), gy(-21, 9.5, 1.0), gy(-21, 14, 4.0), gy(-19, 5, 1.0), 44, null, 0.00005, { mode: "night", snowHole: gy(-21, 13), heavy: 1 }],
  fuchu: ["A", V(FUCHU.x + 24, 17, FUCHU.z + 32), V(FUCHU.x, 3, FUCHU.z), V(FUCHU.x + 17, 12, FUCHU.z + 25), V(FUCHU.x, 3, FUCHU.z), 40, null, 0.00004, { mode: "day" }],
  bMorningTalk: ["B", V(BX + 0.15, 1.72, 3.8), V(BX - 0.4, 1.45, 0.6), V(BX + 0.25, 1.7, 3.6), V(BX - 0.3, 1.48, 0.6), 34, "head:pr", 0.0009, { bMode: "morning", cast: [["oldpr", "Idle_Loop", V(BX - 0.35, 0, 0.6), 0.12], ["gd", "Idle_Talking_Loop", V(BX + 0.8, 0, 2.75), Math.PI - 0.3]] }],
  release: ["A", V(FUCHU.x - 2.4, 1.2, FUCHU.z + 21.5), V(FUCHU.x, 2.2, FUCHU.z + 13), V(FUCHU.x - 1.9, 1.25, FUCHU.z + 20.2), V(FUCHU.x - 0.1, 2.0, FUCHU.z + 15.5), 40, "head:old", 0.0006, { mode: "dawn", gateAng: (u) => 1.45 * (1 - ease((u - 0.8) / 0.2)),
    cast: [["old", null, null, 0, { walk: [V(FUCHU.x, 0, FUCHU.z + 12.6), V(FUCHU.x - 0.1, 0, FUCHU.z + 16.4), 1.25], walkStop: 0.72, seq: [["Walk_Loop", 0, { rate: 1.1 }], ["Idle_Loop", [0.72, 0], { rate: 0.4 }]], blend: 0.35, hold: { l: "bundle" }, post: (u, a) => { const k = ease((u - 0.76) / 0.2); a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(-0.45 * k, 0, 0))); a.bones.neck_01.quaternion.multiply(_qq.setFromEuler(_ee.set(-0.2 * k, 0, 0))); } }],
    ["gd", "Idle_Loop", V(FUCHU.x + 1.2, 0, FUCHU.z + 11.6), Math.PI - 0.4, { rate: 0.4, hold: { r: "rifle" } }]] }],
  daughter: ["A", V(-2.0, 1.5, 46.0), V(-3.3, 1.35, 43.2), V(-2.3, 1.45, 45.3), V(-3.3, 1.38, 43.2), 34, V(-3.3, 1.4, 43.2), 0.0007, { mode: "dusk", heavy: 1, fill: [V(-2.4, 1.9, 44.6), 5, 0xffd2a0], cast: [
    ["old", "Walk_Loop", null, -Math.PI / 2, { walk: [V(-1.4, 0, 43.2), V(-3.1, 0, 43.2), 0.8], rate: 0.85, arrive: 1, ik: HUGIK("old", "daughter", 0.0) }],
    ["daughter", "Walk_Loop", null, Math.PI / 2, { walk: [V(-4.8, 0, 43.2), V(-3.48, 0, 43.2), 0.75], arrive: 1, ik: HUGIK("daughter", "old", -0.12), post: (u, a) => { const w = hugW(u); a.bones.Head.quaternion.multiply(_qq.setFromEuler(_ee.set(0.25 * w, 0.5 * w, 0))); } }]] }],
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

const _qq = new THREE.Quaternion(), _ee = new THREE.Euler();
const CUFFED = ["pr", "pr2", "pr3", "fug"];
const BREATH = [];
let HUG = [["upperarm_l", [0, -1.4, -1.4]], ["upperarm_r", [0, 1.4, 1.4]], ["lowerarm_l", [0, 0.7, -1.2]], ["lowerarm_r", [0, -0.7, 1.2]]];
const _ikA = new THREE.Vector3(), _ikB = new THREE.Vector3(), _ikC = new THREE.Vector3(), _ikQ = new THREE.Quaternion(), _ikQ2 = new THREE.Quaternion();
function boneAim(bone, pivotW, curW, desW) {
  const from = curW.clone().sub(pivotW).normalize(), to = desW.clone().sub(pivotW).normalize();
  const qW = new THREE.Quaternion().setFromUnitVectors(from, to);
  const pq = bone.parent.getWorldQuaternion(new THREE.Quaternion()), bq = bone.getWorldQuaternion(new THREE.Quaternion());
  bone.quaternion.copy(pq.invert().multiply(qW.multiply(bq))); bone.updateMatrixWorld(true);
}
function armIK(a, side, target, pole, w = 1, leg = false) {
  if (w <= 0) return;
  a.o.updateMatrixWorld(true);
  const U = a.bones[(leg ? "thigh_" : "upperarm_") + side], L = a.bones[(leg ? "calf_" : "lowerarm_") + side], Hn = a.bones[(leg ? "foot_" : "hand_") + side];
  const q0 = U.quaternion.clone(), q1 = L.quaternion.clone();
  const pS = U.getWorldPosition(new THREE.Vector3()), pE = L.getWorldPosition(new THREE.Vector3()), pH = Hn.getWorldPosition(new THREE.Vector3());
  const l1 = pS.distanceTo(pE), l2 = pE.distanceTo(pH);
  const d = target.clone().sub(pS); const dist = Math.min(Math.max(d.length(), 0.05), l1 + l2 - 0.002); const dir = d.normalize();
  const pd = pole.clone().sub(pS); pd.sub(dir.clone().multiplyScalar(pd.dot(dir))); if (pd.lengthSq() < 1e-6) pd.set(0, -1, 0); pd.normalize();
  const ca = Math.min(1, Math.max(-1, (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist))); const an = Math.acos(ca);
  const elbow = pS.clone().add(dir.clone().multiplyScalar(Math.cos(an) * l1)).add(pd.multiplyScalar(Math.sin(an) * l1));
  boneAim(U, pS, pE, elbow);
  const pE2 = L.getWorldPosition(new THREE.Vector3()), pH2 = Hn.getWorldPosition(new THREE.Vector3());
  const tgt = pS.clone().add(dir.clone().multiplyScalar(dist));
  boneAim(L, pE2, pH2, tgt);
  if (!Number.isFinite(U.quaternion.x + L.quaternion.x)) { U.quaternion.copy(q0); L.quaternion.copy(q1); a.o.updateMatrixWorld(true); return; }
  if (w < 1) { U.quaternion.copy(q0.slerp(U.quaternion.clone(), w)); L.quaternion.copy(q1.slerp(L.quaternion.clone(), w)); }
  a.o.updateMatrixWorld(true);
}
function actFwd(a) { const r = a.o.rotation.y; return V(Math.sin(r), 0, Math.cos(r)); }
function actRight(a) { const r = a.o.rotation.y; return V(-Math.cos(r), 0, Math.sin(r)); }
function placeCast(ex, t, t0, t1) {
  for (const k in ACT) { const a = ACT[k]; a.o.visible = false; a.o.scale.copy(a.baseScale); if (a.held) for (const h in a.held) a.held[h].visible = false; }
  for (const f of FX.flames) f.visible = false; for (const l of FX.lights) l.intensity = 0;
  let fi = 0, li = 0;
  const rel = t - t0;
  for (const c of ex.cast || []) {
    const [who, anim, pos, rot, op = {}] = c;
    const a = ACT[who]; a.o.visible = true;
    let lt = rel * (op.rate ?? 1) + (op.off ?? 0.7);
    if (op.once) lt = rel * (op.rate ?? 1) + (op.off ?? 0);
    if (op.walk) {
      const [w0, w1, sp] = op.walk;
      const start = op.fromU != null ? t0 + op.fromU * (t1 - t0) : (op.from ?? t0); let lw = Math.max(0, t - start); if (op.walkStop != null) lw = Math.min(lw, op.walkStop * (t1 - t0));
      const wu = Math.min(1, lw * sp / w0.distanceTo(w1));
      a.o.position.lerpVectors(w0, w1, wu);
      if (op.arc) a.o.position.y += 4 * op.arc * wu * (1 - wu);
      if (op.from !== undefined) a.o.visible = t >= op.from;
      a._wfwd = w1.clone().sub(w0).setY(0).normalize();
      if (op.arrive || op.hug) { const tArr = (op.fromU != null ? op.fromU * (t1 - t0) : (op.from ?? t0) - t0) + w0.distanceTo(w1) / sp; if (!op.seq && rel > tArr) { const w = clamp01((rel - tArr) / 0.35); a.pose(anim, lt, true, "Idle_Loop", rel - tArr, true, w); a._posed = true; } }
    } else if (pos) a.o.position.copy(pos); else a.o.position.set(0, 0, 0);
    a.o.rotation.set(op.rx ?? 0, rot, op.rz ?? 0);
    if (op.scale) a.o.scale.multiply(V(...op.scale));
    if (op.seq) {
      const atOf = (x) => Array.isArray(x) ? x[0] * (t1 - t0) + x[1] : x;
      let i = 0; for (let j = 0; j < op.seq.length; j++) if (rel >= atOf(op.seq[j][1])) i = j;
      const segT = (j) => { const [nm, at0, o = {}] = op.seq[j]; const at = atOf(at0); const once = o.once ?? !/Loop/.test(nm); return [nm, Math.max(0, rel - at) * (o.rate ?? 1) + (o.off ?? 0), !once]; };
      const [n1, l1, lp1] = segT(i);
      const w = i > 0 ? clamp01((rel - atOf(op.seq[i][1])) / (op.blend ?? 0.2)) : 1;
      if (i > 0 && w < 1) { const [n0, l0, lp0] = segT(i - 1); a.pose(n0, l0, lp0, n1, l1, lp1, w); } else a.pose(n1, l1, lp1);
    } else if (!a._posed) a.pose(anim, lt, !op.once);
    a._posed = false;
    if (op.hug && ex.hug != null) { const w = ease((rel / (t1 - t0) - ex.hug) / 0.18); if (w > 0) for (const [bn, e] of HUG) a.bones[bn].quaternion.multiply(_qq.setFromEuler(_ee.set(e[0] * w, e[1] * w, e[2] * w))); }
    if (op.squeeze) { const u = clamp01((a.o.position.y - 1.9) / 0.9); const sq = 1 - 0.3 * Math.sin(Math.PI * u); a.o.scale.x *= sq; a.o.scale.z *= sq; }
    if (op.bones) for (const [bn, e, f0, f1] of op.bones) { const w = f0 == null ? 1 : ease((rel - f0) / (f1 - f0)); a.bones[bn].quaternion.multiply(_qq.setFromEuler(_ee.set(e[0] * w, e[1] * w, e[2] * w))); }
    if (op.shiver) { const s = op.shiver; a.bones.spine_02.quaternion.multiply(_qq.setFromEuler(_ee.set(Math.sin(t * 41) * s, Math.sin(t * 37 + 1) * s * 0.6, Math.sin(t * 47 + 2) * s)));
      for (const sd of ["l", "r"]) a.bones["upperarm_" + sd].quaternion.multiply(_qq.setFromEuler(_ee.set(Math.sin(t * 53 + 3) * s * 1.5, 0, Math.sin(t * 43) * s))); }
    if (op.cliff) a.o.position.y = A.cliffTop;
    if (op.pelvisAt || op.handTo) { a.o.updateMatrixWorld(true); const [bn, target] = op.pelvisAt ? ["pelvis", op.pelvisAt] : op.handTo; const bp = a.bones[bn].getWorldPosition(new THREE.Vector3()); a.o.position.add(target.clone().sub(bp));
      if (op.handJit) a.o.position.add(V(Math.sin(t * 13) * op.handJit, Math.sin(t * 9.7 + 1) * op.handJit * 0.6, Math.sin(t * 7.3) * op.handJit * 0.4)); }
    if (op.hold) for (const side in op.hold) {
      const nm = op.hold[side]; if (!nm) continue; if (op.holdIf && op.holdIf[side] && !op.holdIf[side](rel / (t1 - t0))) continue; const pr = gripProp(a, side, nm); pr.visible = true;
      if (nm === "torch" || nm === "lantern") {
        a.o.updateMatrixWorld(true); const tip = pr.localToWorld(pr.userData.tip.clone());
        if (nm === "torch" && fi < FX.flames.length) { const f = FX.flames[fi++]; f.visible = true; f.position.copy(tip).add(V(0, 0.06, 0)); f.scale.set(1, 1.05 + Math.sin(t * 23 + fi) * 0.12, 1); f.material.uniforms.uT.value = t; }
        if (li < FX.lights.length) { const l = FX.lights[li++]; l.position.copy(tip).add(V(0, 0.14, 0)); l.color.set(nm === "torch" ? 0xff8a3a : 0xffb060); l.distance = nm === "torch" ? 13 : 7; l.intensity = (nm === "torch" ? 7 : 3) * (1 + Math.sin(t * 17) * 0.12 + Math.sin(t * 31) * 0.08); }
      }
    }
  }
  const uS = (t - t0) / (t1 - t0);
  for (const c of ex.cast || []) { const op = c[4]; if (!op || !op.ik) continue; const a = ACT[c[0]];
    for (const k of op.ik) { const w = k.w ? k.w(uS, rel) : 1; if (w > 0) armIK(a, k.side, k.target(uS, a, rel), k.pole(uS, a, rel), w, !!k.leg); }
    if (op.post) op.post(uS, a, rel); }
  if (ex.post) ex.post(uS, rel);
  placeWP(ex, uS, rel);
  if (ex.climb) { const u = ease((t - t0) / (t1 - t0)); ACT.pr.o.position.y = ex.climb[0] + (ex.climb[1] - ex.climb[0]) * u + Math.sin((t - t0) * 2.4) * 0.03; }
}

function renderAt(t) {
  let s = SH[SH.length - 1];
  for (const x of SH) if (t >= x[0] && t < x[1]) { s = x; break; }
  const [t0, t1, set, cf, lf, ct, lt, fov, focus, ap, ex] = s;
  const k = ease((t - t0) / (t1 - t0));
  if (set === "X") { renderer.setRenderTarget(null); renderer.setClearColor(0x05080c, 1); renderer.clear(); return; }
  for (const kk in SETS) SETS[kk].visible = kk === set;
  DIRT.value = ex.dirty || 0;
  let mode = null;
  if (set === "A") { scene.fog = A.fog; scene.background = null; mode = applyMode(ex.mode || "night", t, ex); }
  else { scene.fog = FOGS[set] || null; scene.background = BG; }
  if (set === "B") applyB(ex.bMode || "night");

  placeCast(ex, t, t0, t1);
  FX.cover.visible = !!ex.cover; if (ex.cover) { const a = ACT[ex.cover.who]; const hp = bonePos(a, "neck_01").add(bonePos(a, "spine_03")).multiplyScalar(0.5), fp = bonePos(a, "foot_l").add(bonePos(a, "foot_r")).multiplyScalar(0.5);
    const dir = fp.clone().sub(hp); const Lg = dir.length() + 0.1; dir.normalize(); const up = V(0, 1, 0); up.sub(dir.clone().multiplyScalar(up.dot(dir))).normalize(); const X = new THREE.Vector3().crossVectors(dir, up);
    FX.cover.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, dir, up)); FX.cover.position.copy(hp.clone().lerp(fp, 0.5)).add(V(0, ex.cover.lift ?? 0.03, 0)); FX.cover.scale.set(ex.cover.w ?? 0.5, Lg / 2, ex.cover.h ?? 0.16); FX.cover.material.color.set(ex.cover.color ?? 0x6a3a44); }
  if (ex.fill) { FX.fill.position.copy(ex.fill[0]); FX.fill.intensity = ex.fill[1]; FX.fill.color.set(ex.fill[2] ?? 0xffe6c8); } else FX.fill.intensity = 0;
  if (ex.spot) { FX.fill2.position.copy(ex.spot[0]); FX.fill2.target.position.copy(ex.spot[1]); FX.fill2.intensity = typeof ex.spot[2] === "function" ? ex.spot[2]((t - t0) / (t1 - t0)) : ex.spot[2]; FX.fill2.color.set(ex.spot[3] ?? 0xffffff); FX.fill2.angle = ex.spot[4] ?? 0.5; } else FX.fill2.intensity = 0;
  const pr = ACT.pr;
  for (const who of CUFFED) { const a = ACT[who]; const on = !!ex.cuffs && a.o.visible && (ex.train ? who.startsWith("pr") : who === (ex.cuffWho || "pr"));
    a.props.cuffL.visible = a.props.cuffR.visible = a.props.chain.visible = on;
    if (on) { a.o.updateMatrixWorld(true); layChain(a.props.chain, a.props.cuffL.getWorldPosition(new THREE.Vector3()), a.props.cuffR.getWorldPosition(new THREE.Vector3()), 0.06); } }
  RUST.value = ex.rust ? ex.rust[0] + (ex.rust[1] - ex.rust[0]) * clamp01((t - t0) / (t1 - t0)) : 0.12;
  // dah na hladnoći
  for (const b of BREATH) b.visible = false;
  if (ex.breath && ACT[ex.breath].o.visible) { const hp = headPos(ACT[ex.breath]); const a = ACT[ex.breath]; const fwd = V(Math.sin(a.o.rotation.y), 0, Math.cos(a.o.rotation.y));
    BREATH.forEach((b, i) => { const ph = ((t * 0.42 + i * 0.5) % 1); b.visible = true; b.position.copy(hp).add(fwd.clone().multiplyScalar(0.14 + ph * 0.4)).add(V(0, -0.15 + ph * 0.1, 0)); b.scale.setScalar(0.05 + ph * 0.36); b.material.uniforms.uA.value = (1 - ph) * Math.min(1, ph * 6) * 0.32; b.material.uniforms.uT.value = t + i; b.lookAt(camera.position); }); }
  // udarci: trzaj kamere
  let hitShake = 0; for (const hf of ex.hits || []) { const th = t0 + hf * (t1 - t0); if (t > th) hitShake += Math.exp(-(t - th) * 9) * 0.03; }
  pr.props.bowl.visible = !!ex.bowlHand;
  ACT.cop.props.cig.visible = !!ex.cigHand; ACT.cop.props.belt.visible = ex.mode === "day";

  if (set === "A") {
    const fire = !!ex.fire; A.fire.visible = A.sparks.visible = fire; A.fireL.intensity = fire ? 7 + Math.sin(t * 13) * 1.2 + Math.sin(t * 29) * 0.6 : 0;
    if (fire) { A.flames.forEach((f, i) => { f.scale.set(1, 1 + Math.sin(t * (11 + i * 3) + i) * 0.25, 1); f.rotation.y = t * (1 + i * 0.3); }); A.sparks.material.uniforms.uT.value = t; }
    snowA.material.uniforms.uT.value = t; rainA.material.uniforms.uT.value = t;
  }
  if (set === "B") {
    B.dust.material.uniforms.uT.value = t;
    if (ex.museum) { B.fill.position.set(BX + 0.4, 1.6, 0.6); B.fill.intensity = 9; } else if (ex.bFill) { B.fill.position.copy(ex.bFill[0]); B.fill.intensity = ex.bFill[1]; } else { B.fill.position.set(BX + 0.4, 2.2, 4.4); B.fill.intensity = 0.8; }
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

  if (set === "A") {
    const hb = !!ex.harbor; A.gulls.visible = hb || ex.mode === "dawn";
    if (A.waterT) A.waterT.value = t;
    A.gulls.children.forEach((g, i) => { const ph = g.userData.ph + t * 0.35; g.position.set(HARB.x - 10 + Math.cos(ph) * (6 + i), 7 + i * 0.6 + Math.sin(ph * 2) * 0.6, HARB.z + Math.sin(ph) * (5 + i * 0.5)); g.rotation.y = -ph; g.children.forEach((w) => (w.rotation.x = 0, w.rotation.z = w.userData.sd * Math.sin(t * 9 + i) * 0.5)); });
    A.blanket.visible = !!ex.blanket; if (ex.blanket) { const a = ACT[ex.blanket]; const hp = bonePos(a, "neck_01"), fp = bonePos(a, "calf_l").add(bonePos(a, "calf_r")).multiplyScalar(0.5); const mid = hp.clone().lerp(fp, 0.5); A.blanket.position.copy(mid).add(V(0, -0.03, 0)); A.blanket.rotation.set(0, Math.atan2(fp.x - hp.x, fp.z - hp.z), 0); A.blanket.scale.set(0.36, 0.13, hp.distanceTo(fp) * 0.62 + 0.15); }
    const mn = !!ex.mine; A.mineFlame.visible = true; A.mineFlame.material.uniforms.uT.value = t; A.mineL.intensity = 5 * (1 + Math.sin(t * 15) * 0.1);
    A.snowHole.visible = !!ex.snowHole; if (ex.snowHole) A.snowHole.position.copy(ex.snowHole).add(V(0, 0.03, 0));
    A.rim.intensity = 0; if (ex.rim && ACT[ex.rim].o.visible) { const hp = headPos(ACT[ex.rim]); const back = hp.clone().sub(camera.position).setY(0).normalize(); A.rim.position.copy(hp).add(back.multiplyScalar(3)).add(V(0, 1.6, 0)); A.rim.target.position.copy(hp).add(V(0, -0.5, 0)); A.rim.intensity = ex.mode === "summer" ? 60 : 45; }
    { const ga = ex.gateAng ? ex.gateAng((t - t0) / (t1 - t0)) : 0; A.fuLeaves[0].rotation.y = -ga; A.fuLeaves[1].rotation.y = ga; }
    A.town.visible = !!ex.town; if (ex.town) { const u = (t - t0) / (t1 - t0); for (const m of A.townWin) { const k = clamp01((u - 0.12 - m.userData.on * 0.6) / 0.06); const fl = k * (0.9 + 0.1 * Math.sin(t * 9 + m.userData.on * 40)); m.color.setRGB(1.6 * fl, (m.userData.lamp ? 1.1 : 0.95) * fl, 0.45 * fl); } }
    for (const f of A.candles) { f.visible = !!ex.candles; f.material.uniforms.uT.value = t; }
    for (const c of A.crows) c.visible = !!ex.candles;
  }
  if (set === "B") {
    if (ex.jiggle) { B.lock.rotation.z = 0.06 + Math.sin(t * 17) * 0.05 + Math.sin(t * 31) * 0.02; B.lock.position.x = 0.62 + Math.sin(t * 23) * 0.003; } else { B.lock.rotation.z = 0.06; B.lock.position.x = 0.62; }
    if (ex.bMode === "hatch") { B.hatchL.intensity = 60; B.fill.intensity = 3; B.fill.position.set(BX - 0.4, 1.4, 0.2); }
  }
  if (set === "D") {
    const pb = ex.pushBars ? ease((t - (t0 + ex.pushBars[0] * (t1 - t0))) / ((ex.pushBars[1] - ex.pushBars[0]) * (t1 - t0))) : 0;
    D.bars.rotation.x = -pb * 1.4; D.bars.position.z = -D.HD - 0.03 - pb * 0.25;
    let fl = 0; for (const f of ex.flashD || []) { const tf = t0 + f * (t1 - t0); if (t > tf) fl += Math.exp(-(t - tf) * 6) * (Math.sin((t - tf) * 50) > -0.2 ? 1 : 0.3); }
    D.sky.material.color.setRGB(0.54, 0.63, 0.82).multiplyScalar(1.15 + fl * 6); D.moon.intensity = 75 + fl * 500;
    D.rain.visible = !!ex.pushBars; D.rain.material.uniforms.uT.value = t;
  }
  if (set === "G") {
    const hd = ex.hole === 1 || ex.hole === true ? 1 : ex.hole || 0;
    G.cover.visible = !hd && !ex.pry; G.pit.visible = G.pileG.visible = hd > 0 || !!ex.pry; G.pit.scale.y = Math.max(0.05, hd); G.pit.position.y = -0.5 * Math.max(0.05, hd); G.pileG.scale.setScalar(0.4 + hd * 0.6);
    G.splinters.visible = hd > 0 || !!ex.pry; G.board.visible = !!ex.pry || hd > 0;
    if (ex.pry) { const u = ease((t - (t0 + ex.pry[0] * (t1 - t0))) / ((ex.pry[1] - ex.pry[0]) * (t1 - t0))); G.board.rotation.z = -u * 1.4; G.board.position.y = 0.02 + u * 0.12; G.pit.scale.y = 0.05; G.pit.position.y = -0.03; } else { G.board.rotation.z = -1.6; G.board.position.y = 0.06; }
    G.dirt.visible = !!ex.dirtFly; G.dirt.material.uniforms.uT.value = t;
    G.key.intensity = ex.gMorning ? 18 : 40; G.cool.intensity = ex.gMorning ? 14 : 5; G.winBeam.visible = !!ex.gMorning;
    G.tunnelDust.material.uniforms.uT.value = t;
    G.exitGlow.material.color.setRGB(0.6, 0.69, 0.91).multiplyScalar(1.6 + (ex.whiteOut ? Math.pow(clamp01((k - ex.whiteOut) / (1 - ex.whiteOut)), 2) * 10 : 0));
  }
  if (set === "H") {
    const rich = ex.hMode !== "poor"; HM.rich.visible = rich; HM.poor.visible = !rich; HM.quilt.visible = !ex.cover;
    HM.candle.intensity = rich ? 3.5 * (1 + Math.sin(t * 13) * 0.08 + Math.sin(t * 29) * 0.05) : 0; HM.cflame.material.uniforms.uT.value = t;
    HM.fire.intensity = rich ? 1.2 : 2.2 * (1 + Math.sin(t * 11) * 0.12); HM.shojiM.emissiveIntensity = rich ? 0.2 : 0.45;
  }
  if (set === "K") {
    const red = !!ex.red; K.top.color.set(red ? 0xff5a4a : 0xffe0c0); K.top.intensity = red ? 160 : 90; K.hemi.intensity = red ? 0.08 : ex.kWarm ? 0.7 : 0.5; K.bench_l.intensity = red ? 34 : ex.kWarm ? 70 : 50;
    K.gavel.visible = ex.gavel != null; K.block.position.set(KX + 0.9, 1.84, -2.25); if (ex.gavel != null) { if (ex.gavelAt) { K.gavel.position.copy(ex.gavelAt).add(V(0.3, 0, 0)); K.block.position.set(ex.gavelAt.x - 0.02, 1.84, ex.gavelAt.z); } else K.gavel.position.set(KX + 1.22, 1.92, -2.25);
      const th = t0 + ex.gavel * (t1 - t0); const d = t - th; const lift = d < 0 ? 1.35 * ease(clamp01((t - t0) / ((th - t0) * 0.55))) * (1 - Math.pow(clamp01(1 + d / 0.09), 2)) : 0.12 * Math.abs(Math.sin(d * 18)) * Math.exp(-d * 9); K.gavel.rotation.z = -lift; K.gavel.updateMatrixWorld(true); }
    if (ex.kFlash != null) { const d = t - (t0 + ex.kFlash * (t1 - t0)); if (d > 0) K.top.intensity += 350 * Math.exp(-d * 12); }
  }
  if (set === "T") { T.snowM.uniforms.uT.value = t; T.lamp.intensity = 4 * (1 + Math.sin(t * 7) * 0.05); T.bulb.position.x = TX + Math.sin(t * 2.1) * 0.03; }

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
  const sh = (ex.shake || 0) + hitShake;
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
  else if (focus === "packHand") fp = bonePos(ACT.cop, "hand_r");
  else if (focus === "cigFug") fp = bonePos(ACT.fug, "hand_r");
  else if (focus === "cuff") fp = pr.props.cuffR.getWorldPosition(new THREE.Vector3());
  else if (focus === "cuffBelt") fp = ACT.cop.props.belt.getWorldPosition(new THREE.Vector3());
  else if (focus === "bowl") fp = pr.props.bowl.getWorldPosition(new THREE.Vector3());
  else if (focus === "tin") fp = D.tin.position.clone();
  else if (focus) fp = focus;
  bokeh.uniforms.focus.value = fp ? camera.position.distanceTo(fp) : 60;
  bokeh.uniforms.aperture.value = ap;
  bokeh.uniforms.maxblur.value = set === "C" || ap > 0.0025 ? 0.012 : 0.008;
  renderer.toneMappingExposure = set === "A" ? mode.exp : set === "C" ? 0.78 : set === "D" ? 1.3 : set === "G" ? 1.15 : set === "H" ? 1.25 : set === "K" ? 1.05 : set === "T" ? 1.2 : 1.15;
  bloom.strength = set === "A" ? (ex.mode === "day" ? 0.25 : 0.55) : set === "C" ? 0.7 : 0.45;
  grade.uniforms.uT.value = t;
  const tint = ex.red ? [1.15, 0.82, 0.78] : ex.sepia ? [1.08, 0.95, 0.8] : set === "A" ? mode.tint : set === "B" ? (ex.bMode === "morning" ? [1.04, 0.99, 0.94] : [0.93, 0.97, 1.06]) : set === "C" ? [1.0, 0.96, 0.92] : set === "D" ? [0.92, 0.97, 1.06] : [1.0, 0.97, 0.94];
  grade.uniforms.uTint.value.set(...tint);
  if (gtao) gtao.enabled = set !== "A" && AO_ON;
  if (!window.__noDraw) composer.render();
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
  await Promise.all([buildA(), buildB(), buildC(), buildD(), buildG(), buildH(), buildK(), buildT()]);
  snowA = particles(9000, V(60, 30, 60), 0.07, 1.1, "snow"); SETS.A.add(snowA);
  rainA = particles(14000, V(40, 22, 40), 0.22, 14, "rain"); rainA.material.uniforms.uCol.value.set(0.55, 0.6, 0.7); SETS.A.add(rainA);

  initFX();
  ACT = { pr: makeActor("prisoner"), gd: makeActor("guard"), cop: makeActor("cop"), fug: makeActor("fugitive"), farmer: makeActor("farmer"), pr2: makeActor("prisoner"), pr3: makeActor("prisoner"), civ: makeActor("civ"), host: makeActor("host"),
    pr4: makeActor("prisoner"), pr5: makeActor("prisoner"), gd2: makeActor("guard"), gd3: makeActor("guard"), gd4: makeActor("guard"), gd5: makeActor("guard"), gd6: makeActor("guard"),
    father: makeActor("host"), mother: makeActor("mother"), child: makeActor("child"), young: makeActor("young"), partner: makeActor("partner"), judge: makeActor("judge"), judge2: makeActor("judge"), judge3: makeActor("judge"),
    old: makeActor("oldman"), oldpr: makeActor("oldprisoner"), daughter: makeActor("daughter") };
  const pr = ACT.pr;
  for (const who of CUFFED) { const a = ACT[who];
    a.props.cuffL = attach(a, "hand_l", makeCuff(), V(0, 0.0, 0), [Math.PI / 2, 0, 0]);
    a.props.cuffR = attach(a, "hand_r", makeCuff(), V(0, 0.0, 0), [Math.PI / 2, 0, 0]);
    a.props.chain = makeChain(16); scene.add(a.props.chain); a.props.cuffL.visible = a.props.cuffR.visible = a.props.chain.visible = false; }
  for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), makePuffMat()); b.visible = false; scene.add(b); BREATH.push(b); }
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

window.__svetDebug = { setHug: (h) => { HUG = h; }, renderAt, get ACT() { return ACT; }, THREE, V, bonePos, headPos, A, B, C, D, G, CLIPS: () => CLIPS };
const GATE = Symbol.for("hyperframes.webglDrawGate");
let pendingT = 0, queued = false;
window.__svetRender = (t) => {
  const g = window[GATE]; if (g && g.skip) { g.skipped = true; return; }
  pendingT = t;
  if (!queued) { queued = true; queueMicrotask(() => { queued = false; renderAt(pendingT); }); }
};
window.__svetBuild = build().then(() => { window.__svetReady = true; }).catch((e) => { console.error("SVET", e && e.stack ? e.stack : e); throw e; });
