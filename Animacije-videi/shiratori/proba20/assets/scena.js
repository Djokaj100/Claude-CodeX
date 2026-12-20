// Shiratori — proba 20 s. Pravi 3D svet od CC0 Quaternius modela, filmsko svetlo, DOF, bloom, AO.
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

// ---------- seeded random ----------
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const rnd = mulberry32(1936);
const nativeRandom = Math.random; Math.random = mulberry32(77);

// ---------- renderer ----------
const canvas = document.getElementById("svet");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: "high-performance", preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping; // tonemap u OutputPass
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.03, 600);

// ---------- loading ----------
const loader = new GLTFLoader();
const cache = {};
function load(path) {
  if (!cache[path]) cache[path] = loader.loadAsync(path);
  return cache[path];
}
const MODEL = (pack, name) => `assets/m/${pack}/${name}.gltf`;

// sneg na gornjim površinama (po setu)
const SNOW = { A: { value: 1.0 }, B: { value: 0.0 }, C: { value: 0.0 } };
const matCache = new Map();
function snowMat(m, set) {
  const key = m.uuid + set;
  if (matCache.has(key)) return matCache.get(key);
  const c = m.clone();
  if (c.metalness !== undefined) c.metalness = Math.min(c.metalness, 0.6);
  c.envMapIntensity = 0.55;
  if (set === "A") {
    c.onBeforeCompile = (sh) => {
      sh.uniforms.uSnow = SNOW.A;
      sh.vertexShader = sh.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec3 vWPos;")
        .replace("#include <worldpos_vertex>", "#include <worldpos_vertex>\nvWPos = (modelMatrix * vec4(transformed,1.0)).xyz;");
      sh.fragmentShader = sh.fragmentShader
        .replace("#include <common>", `#include <common>
uniform float uSnow; varying vec3 vWPos;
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
}
#include <lights_physical_fragment>`);
    };
    c.customProgramCacheKey = () => "snowA";
  }
  matCache.set(key, c);
  return c;
}

const SETS = { A: new THREE.Group(), B: new THREE.Group(), C: new THREE.Group() };
Object.values(SETS).forEach((g) => scene.add(g));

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

// ---------- characters ----------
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
    sh.uniforms.uShoe = { value: new THREE.Color(shoe) };
    sh.uniforms.uNeck = { value: opts.neck }; sh.uniforms.uPatch = { value: opts.patch || 0 };
    sh.uniforms.uWrist = { value: opts.wrist };
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nvarying vec3 vBind;")
      .replace("#include <begin_vertex>", "#include <begin_vertex>\nvBind = position;");
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", `#include <common>
uniform vec3 uCloth; uniform vec3 uShoe; uniform float uPatch; uniform float uNeck; uniform float uWrist; varying vec3 vBind;
float hh(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,37.719)))*43758.5453); }
float nn(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y), f.z); }`)
      .replace("#include <map_fragment>", `#include <map_fragment>
float vneck = uNeck - smoothstep(0.03, 0.0, abs(vBind.x)) * 0.0 - (vBind.z > 0.0 ? max(0.0, 0.075 - abs(vBind.x)*1.2) : 0.0);
float suit = step(0.105, vBind.y) * step(vBind.y, vneck) * step(abs(vBind.x), uWrist);
float shoe = step(vBind.y, 0.105);
float weave = nn(vBind*180.0)*0.06 + nn(vBind*22.0)*0.10;
float fold = nn(vec3(vBind.x*9.0, vBind.y*26.0, vBind.z*9.0));
vec3 cl = uCloth * (0.86 + weave + (fold-0.5)*0.16);
// prljavština pri dnu nogavica
cl *= mix(0.72, 1.0, smoothstep(0.1, 0.45, vBind.y));
// rub na kragni i rukavima
float hem = max(smoothstep(0.016,0.0,abs(vBind.y - vneck)), smoothstep(0.02,0.0,abs(abs(vBind.x) - uWrist)));
cl *= 1.0 - hem*0.35;
// broj na grudima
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
  mat.customProgramCacheKey = () => "suit" + cloth + shoe;
}

function makeActor(kind, set) {
  const o = SkeletonUtils.clone(BASE.scene);
  const look = {
    prisoner: { cloth: 0xa8562a, shoe: 0x2a2018, hair: ["Hair_Buzzed", "Eyebrows_Regular"], hairTint: 0x1a1410 },
    guard: { cloth: 0x1d2740, shoe: 0x111111, hair: ["Hair_SimpleParted", "Eyebrows_Regular"], hairTint: 0x14100c, cap: true },
  }[kind];
  let head = null, handR = null;
  o.traverse((n) => {
    if (n.isBone && n.name === "Head") head = n;
    if (n.isBone && n.name === "hand_r") handR = n;
    if (n.isMesh) {
      n.castShadow = true; n.receiveShadow = true; n.frustumCulled = false;
      if (n.material && n.material.name === "MI_Hair_1") { n.material = n.material.clone(); n.material.color = new THREE.Color(look.hairTint); }
      if (n.material && n.material.name === "MI_Superhero_Male") {
        const m = n.material.clone(); m.envMapIntensity = 0.6;
        suitPatch(m, look.cloth, look.shoe, { neck: 1.565, wrist: 0.7, patch: kind === "prisoner" ? 1 : 0 });
        n.material = m;
      }
    }
  });
  o.updateMatrixWorld(true);
  const inv = head.matrixWorld.clone().invert();
  for (const h of look.hair) {
    const hm = HAIR[h].clone(true);
    hm.traverse((n) => { if (n.isMesh) { n.castShadow = true; n.material = n.material.clone(); n.material.color = new THREE.Color(look.hairTint); n.material.envMapIntensity = 0.4; } });
    hm.applyMatrix4(inv); head.add(hm);
  }
  if (look.cap) {
    const capM = new THREE.MeshStandardMaterial({ color: 0x151b2c, roughness: 0.7 });
    const cap = new THREE.Group();
    const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.105, 0.112, 0.075, 28), capM);
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.008, 28, 1, false, -Math.PI * 0.5, Math.PI), capM);
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.113, 0.113, 0.02, 28), new THREE.MeshStandardMaterial({ color: 0x8a1c1c, roughness: 0.6 }));
    crown.position.y = 0.04; brim.position.set(0, 0.006, 0.03); brim.scale.set(1, 1, 0.9); band.position.y = 0.012;
    cap.add(crown, brim, band); cap.position.set(0, 1.77, -0.005); cap.rotation.x = -0.12;
    cap.traverse((n) => n.isMesh && (n.castShadow = true));
    cap.applyMatrix4(inv); head.add(cap);
  }
  const mixer = new THREE.AnimationMixer(o);
  const actions = {};
  for (const k in CLIPS) actions[k] = mixer.clipAction(CLIPS[k]);
  SETS[set].add(o);
  const a = { o, mixer, actions, handR, head,
    pose(name, lt) {
      mixer.stopAllAction();
      const act = actions[name]; act.play();
      const d = CLIPS[name].duration; act.time = ((lt % d) + d) % d;
      mixer.update(0);
    } };
  return a;
}

// ---------- materials / helpers ----------
const iron = new THREE.MeshStandardMaterial({ color: 0x2a2826, metalness: 0.65, roughness: 0.5 });
const rustIron = new THREE.MeshStandardMaterial({ color: 0x4a3426, metalness: 0.45, roughness: 0.62 });
function glow(color, intensity) { return new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(intensity), toneMapped: true, fog: false }); }

// noise canvas texture
function noiseTex(size, fn) {
  const c = document.createElement("canvas"); c.width = c.height = size;
  const g = c.getContext("2d"); const id = g.createImageData(size, size);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const [r, gg, b, a] = fn(x / size, y / size); const i = (y * size + x) * 4; id.data[i] = r; id.data[i + 1] = gg; id.data[i + 2] = b; id.data[i + 3] = a; }
  g.putImageData(id, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// ---------- SET A: Abashiri spolja, noć, sneg ----------
const A = {};
async function buildA() {
  const S = SETS.A;
  // nebo
  const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: {},
    vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `varying vec3 vP;
      float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
      void main(){ float y = clamp(vP.y, -0.2, 1.0);
        vec3 zen = vec3(0.025,0.04,0.11), hor = vec3(0.16,0.2,0.36), glow = vec3(0.32,0.36,0.55);
        vec3 c = mix(hor, zen, smoothstep(0.0, 0.55, y));
        c += glow * exp(-abs(y)*9.0) * 0.5;
        vec3 q = floor(vP*420.0); float s = step(0.9965, h(q)) * smoothstep(0.05, 0.4, y);
        c += vec3(0.8,0.85,1.0) * s * (0.4 + 0.6*h(q+3.1));
        gl_FragColor = vec4(c, 1.0); }` });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 48, 24), skyM); S.add(sky);
  // mesec
  const moon = new THREE.Mesh(new THREE.CircleGeometry(7, 48), glow(0xdfe6ff, 2.6));
  moon.position.set(-150, 120, -260); moon.lookAt(0, 0, 0); S.add(moon);

  // tlo: snežni nanosi
  const gGeo = new THREE.PlaneGeometry(420, 420, 260, 260); gGeo.rotateX(-Math.PI / 2);
  const p = gGeo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    let y = Math.sin(x * 0.11 + Math.sin(z * 0.07) * 2) * 0.35 + Math.sin(z * 0.05 + x * 0.03) * 0.6 + Math.sin(x * 0.6 + z * 0.4) * 0.05;
    const r = Math.hypot(x, z - 15);
    y *= THREE.MathUtils.smoothstep(r, 16, 34);
    if (r > 70) y += Math.pow((r - 70) / 60, 2) * 6;
    p.setY(i, y - 0.02);
  }
  gGeo.computeVertexNormals();
  const sparkle = noiseTex(512, (u, v) => { const n = Math.floor(rnd() * 255); const sp = rnd() > 0.996 ? 255 : 0; return [220 + n * 0.12 + sp * 0.1, 228 + n * 0.1, 255, 255]; });
  sparkle.wrapS = sparkle.wrapT = THREE.RepeatWrapping; sparkle.repeat.set(60, 60);
  const ground = new THREE.Mesh(gGeo, new THREE.MeshStandardMaterial({ color: 0xdfe6f6, map: sparkle, roughness: 0.82, metalness: 0 }));
  ground.receiveShadow = true; S.add(ground);

  // zid kompleksa x -14..14, z -10..10, dva sprata
  const wallT = ["Wall_UnevenBrick_Straight"];
  for (let lv = 0; lv < 2; lv++) {
    for (let i = 0; i < 14; i++) {
      const x = -13 + i * 2;
      const isGate = lv === 0 && (x === -1 || x === 1);
      await put("v", isGate ? "Wall_UnevenBrick_Door_Round" : wallT[0], "A", x, lv * 3, 10, 0);
      await put("v", wallT[0], "A", x, lv * 3, -10, Math.PI);
    }
    for (let i = 0; i < 10; i++) {
      const z = -9 + i * 2;
      await put("v", wallT[0], "A", -14, lv * 3, z, -Math.PI / 2);
      await put("v", wallT[0], "A", 14, lv * 3, z, Math.PI / 2);
    }
  }
  // kapija
  await put("v", "Door_8_Round", "A", -1.55, 0, 10.05, 0);
  await put("v", "Door_8_Round", "A", 1.55, 0, 10.05, Math.PI, [1, 1, -1]);
  // kule na prednjim uglovima
  async function tower(cx, cz, levels) {
    for (let lv = 0; lv < levels; lv++) {
      const name = lv === levels - 1 ? "Wall_UnevenBrick_Window_Thin_Round" : "Wall_UnevenBrick_Straight";
      for (const dx of [-1, 1]) { await put("v", name, "A", cx + dx, lv * 3, cz + 2, 0); await put("v", name, "A", cx + dx, lv * 3, cz - 2, Math.PI); }
      for (const dz of [-1, 1]) { await put("v", name, "A", cx - 2, lv * 3, cz + dz, -Math.PI / 2); await put("v", name, "A", cx + 2, lv * 3, cz + dz, Math.PI / 2); }
    }
    for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) for (let lv = 0; lv < levels; lv++) await put("v", "Corner_Exterior_Brick", "A", cx + sx * 2, lv * 3, cz + sz * 2, Math.atan2(sx, sz) - Math.PI / 4);
    await put("v", "Roof_Tower_RoundTiles", "A", cx, levels * 3, cz, 0, 0.82);
    // svetlo u prozoru kule
    const win = new THREE.Mesh(new THREE.BoxGeometry(3.4, 2.2, 3.4), glow(0xffa04a, 1.6));
    win.position.set(cx, (levels - 1) * 3 + 1.3, cz); S.add(win);
  }
  await tower(-14, 10, 3); await tower(14, 10, 3); await tower(-14, -10, 3); await tower(14, -10, 3);
  // centralna kula (Abashiri: krila i kula)
  await tower(0, -2.5, 4);
  // krila (blokovi ćelija)
  async function wing(cx, cz, nx, nz, rot) {
    const g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; S.add(g);
    for (let lv = 0; lv < 2; lv++) {
      for (let i = 0; i < nx; i++) {
        const x = -nx + 1 + i * 2;
        await put("v", "Wall_UnevenBrick_Window_Thin_Round", "A", x, lv * 3, nz, 0, 1, { parent: g });
        await put("v", "Wall_UnevenBrick_Window_Thin_Round", "A", x, lv * 3, -nz, Math.PI, 1, { parent: g });
      }
      for (let i = 0; i < nz; i++) {
        const z = -nz + 1 + i * 2;
        await put("v", "Wall_UnevenBrick_Straight", "A", -nx, lv * 3, z, -Math.PI / 2, 1, { parent: g });
      }
    }
    const roofs = Math.ceil(nx / 4);
    for (let r = 0; r < roofs; r++) {
      const ro = await put("v", "Roof_RoundTiles_8x12", "A", -nx + 4 + r * 8, 6, 0, Math.PI / 2, [1.0, 0.75, (nz * 2 + 1) / 9.96], { parent: g });
    }
    const inner = new THREE.Mesh(new THREE.BoxGeometry(nx * 2 - 0.9, 5.6, nz * 2 - 0.9), new THREE.MeshStandardMaterial({ color: 0x120c08, emissive: 0xff9440, emissiveIntensity: 0.55, roughness: 1 }));
    inner.position.set(0, 3, 0); g.add(inner);
  }
  await wing(-8.2, -2.5, 5, 2, 0);
  await wing(8.2, -2.5, 5, 2, Math.PI);
  // fenjeri na kapiji
  A.lamps = [];
  for (const sx of [-1, 1]) {
    const l = await put("p", "Lantern_Wall", "A", sx * 3.1, 2.1, 10.05, 0);
    const pl = new THREE.PointLight(0xffa155, 9, 14, 2); pl.position.set(sx * 3.1, 3.05, 11.05); S.add(pl);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), glow(0xffc27a, 6)); bulb.position.copy(pl.position); S.add(bulb);
    A.lamps.push(pl);
  }
  // borovi i stene unaokolo
  const pines = ["Pine_1", "Pine_2", "Pine_3", "Pine_4", "Pine_5"];
  for (let i = 0; i < 90; i++) {
    const ang = rnd() * Math.PI * 2, r = 22 + rnd() * 70;
    const x = Math.cos(ang) * r, z = Math.sin(ang) * r - 5;
    if (z > 22 && Math.abs(x) < 12) continue; // ulica Aomori
    await put("n", pines[i % 5], "A", x, -0.1, z, rnd() * 6.28, 0.8 + rnd() * 0.7);
  }
  for (let i = 0; i < 18; i++) {
    const ang = rnd() * Math.PI * 2, r = 20 + rnd() * 40;
    const rx = Math.cos(ang) * r, rz = Math.sin(ang) * r - 5;
    if (rz > 14 && Math.abs(rx) < 16) continue;
    await put("n", "Rock_Medium_" + (1 + (i % 3)), "A", rx, -0.3, rz, rnd() * 6.28, 0.6 + rnd() * 1.2);
  }
  for (let i = 0; i < 12; i++) {
    const ang = rnd() * Math.PI * 2, r = 130 + rnd() * 60;
    await put("n", "Rock_Medium_" + (1 + (i % 3)), "A", Math.cos(ang) * r, -6, Math.sin(ang) * r - 40, rnd() * 6.28, [18 + rnd() * 14, 10 + rnd() * 14, 18 + rnd() * 14], { cast: false });
  }
  // ---- Aomori ulica (z 26..60) ----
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
    const inner = new THREE.Mesh(new THREE.BoxGeometry(5.3, floors * 3 - 0.4, 7.3), new THREE.MeshStandardMaterial({ color: 0x100a06, emissive: 0xff8a3a, emissiveIntensity: lit, roughness: 1 }));
    inner.position.set(0, floors * 1.5, 0); g.add(inner);
    const pl = new THREE.PointLight(0xff9a50, 4 * lit, 9, 2); pl.position.set(0, 1.6, 5.4); g.add(pl);
  }
  await house(-9, 32, Math.PI / 2, 2, 1.1);
  await house(9, 34, -Math.PI / 2, 1, 0.9);
  await house(-9, 42, Math.PI / 2, 1, 0.7);
  await house(9, 44, -Math.PI / 2, 2, 1.2);
  await house(-9, 52, Math.PI / 2, 2, 0.5);
  await house(9, 54, -Math.PI / 2, 1, 1.0);
  for (let i = 0; i < 10; i++) await put("v", "Prop_WoodenFence_Single", "A", -5.4, 0, 27 + i * 2.6, Math.PI / 2);

  // svetla
  A.hemi = new THREE.HemisphereLight(0x3a4c86, 0x9aa6c8, 0.55); S.add(A.hemi);
  A.moon = new THREE.DirectionalLight(0xa8bcff, 1.5);
  A.moon.position.set(-40, 60, -30); A.moon.target.position.set(0, 0, 8); S.add(A.moon, A.moon.target);
  A.moon.castShadow = true; A.moon.shadow.mapSize.set(2048, 2048); A.moon.shadow.bias = -0.0004; A.moon.shadow.normalBias = 0.04;
  Object.assign(A.moon.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 200 });
  A.fog = new THREE.FogExp2(0x1e2a50, 0.012);

  // čuvar sa bakljom
  A.guard = makeActor("guard", "A");
  const torch = await put("p", "Torch_Metal", "A", 0, 0, 0, 0, 1, { parent: A.guard.handR });
  torch.rotation.set(Math.PI / 2, 0, 0); torch.position.set(0, 0.08, 0.02);
  A.torchLight = new THREE.PointLight(0xff8a3a, 6, 12, 2); S.add(A.torchLight);
  A.torchFlame = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), glow(0xffb060, 2.6)); S.add(A.torchFlame);
  A.torch = torch;
}

// ---------- SNEG koji pada (deterministički) ----------
function snowfall(count, box, size, speed) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3), ph = new Float32Array(count);
  for (let i = 0; i < count; i++) { pos[i * 3] = rnd() * box.x; pos[i * 3 + 1] = rnd() * box.y; pos[i * 3 + 2] = rnd() * box.z; ph[i] = rnd() * 6.28; }
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("ph", new THREE.BufferAttribute(ph, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { uT: { value: 0 }, uBox: { value: box }, uOrigin: { value: new THREE.Vector3() }, uSize: { value: size }, uSpeed: { value: speed }, uCol: { value: new THREE.Color(0.75, 0.82, 1.0) } },
    vertexShader: `uniform float uT; uniform vec3 uBox; uniform vec3 uOrigin; uniform float uSize; uniform float uSpeed; attribute float ph; varying float vA;
      void main(){ vec3 p = position;
        p.y = mod(p.y - uT*uSpeed*(0.7+0.6*fract(ph*3.7)), uBox.y);
        p.x = mod(p.x + uT*0.35 + sin(uT*0.9+ph)*0.4, uBox.x);
        p.z = mod(p.z + cos(uT*0.7+ph*1.3)*0.3, uBox.z);
        vec4 mv = modelViewMatrix * vec4(uOrigin + p - uBox*vec3(0.5,0.0,0.5), 1.0);
        gl_Position = projectionMatrix * mv;
        gl_PointSize = uSize * (0.6+0.8*fract(ph*7.1)) * (300.0 / -mv.z);
        vA = smoothstep(0.4, 2.0, -mv.z) * (1.0 - smoothstep(30.0, 60.0, -mv.z)); }`,
    fragmentShader: `uniform vec3 uCol; varying float vA; void main(){ vec2 c = gl_PointCoord-0.5; float d = length(c); float a = smoothstep(0.5, 0.0, d); gl_FragColor = vec4(uCol*a*vA*0.9, a*vA); }` });
  const pts = new THREE.Points(geo, m); pts.frustumCulled = false;
  return pts;
}

// ---------- SET B: ćelija ----------
const B = {};
const BX = 200;
async function buildB() {
  const S = SETS.B;
  for (const x of [-1, 1]) for (const z of [-1, 1]) await put("v", "Floor_UnevenBrick", "B", BX + x, 0, z, 0);
  for (let x = -5; x <= 5; x += 2) for (const z of [3, 5]) await put("v", "Floor_UnevenBrick", "B", BX + x, 0, z, 0); // hodnik
  // zidovi ćelije
  await put("v", "Wall_UnevenBrick_Straight", "B", BX - 1, 0, -2, 0);
  await put("v", "Wall_UnevenBrick_Window_Thin_Round", "B", BX + 1, 0, -2, 0);
  for (const z of [-1, 1]) { await put("v", "Wall_UnevenBrick_Straight", "B", BX - 2, 0, z, Math.PI / 2); await put("v", "Wall_UnevenBrick_Straight", "B", BX + 2, 0, z, -Math.PI / 2); }
  // susedne ćelije (pregrade) i zadnji zid hodnika
  for (let x = -5; x <= 5; x += 2) await put("v", "Wall_UnevenBrick_Straight", "B", BX + x, 0, 6, Math.PI);
  for (const z of [3, 5]) { await put("v", "Wall_UnevenBrick_Straight", "B", BX - 6, 0, z, Math.PI / 2); await put("v", "Wall_UnevenBrick_Straight", "B", BX + 6, 0, z, -Math.PI / 2); }
  for (let x = -5; x <= 5; x += 2) if (Math.abs(x) > 1) { await put("v", "Wall_UnevenBrick_Straight", "B", BX + x, 0, 2.15, Math.PI); }
  // plafon
  const ceil = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), new THREE.MeshStandardMaterial({ color: 0x2a2420, roughness: 1 }));
  ceil.rotation.x = Math.PI / 2; ceil.position.set(BX, 3.02, 2); ceil.receiveShadow = true; S.add(ceil);
  // nebo iza prozora
  const outside = new THREE.Mesh(new THREE.PlaneGeometry(3, 3), glow(0x8ea6e8, 1.4)); outside.position.set(BX + 1, 2.0, -2.6); S.add(outside);
  // rešetke
  const bars = new THREE.Group(); bars.position.set(BX, 0, 2.0); S.add(bars);
  const barG = new THREE.CylinderGeometry(0.022, 0.022, 3.0, 10);
  for (let x = -1.95; x <= 1.951; x += 0.155) { const b = new THREE.Mesh(barG, iron); b.position.set(x, 1.5, 0); b.castShadow = true; bars.add(b); }
  for (const y of [0.12, 1.05, 2.1, 2.96]) { const h = new THREE.Mesh(new THREE.BoxGeometry(4.0, 0.035, 0.05), rustIron); h.position.set(0, y, 0); h.castShadow = true; bars.add(h); }
  // katanac
  const lock = new THREE.Group();
  const lbody = new THREE.Mesh(new RoundedBoxGeometry(0.11, 0.1, 0.04, 4, 0.012), new THREE.MeshStandardMaterial({ color: 0x3b3430, metalness: 0.75, roughness: 0.38 }));
  const shackle = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.008, 10, 24, Math.PI), new THREE.MeshStandardMaterial({ color: 0x777069, metalness: 0.9, roughness: 0.3 }));
  shackle.position.y = 0.05 + 0.02; const s1 = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.03, 8), shackle.material); s1.position.set(0.035, 0.06, 0); const s2 = s1.clone(); s2.position.x = -0.035;
  const hole = new THREE.Mesh(new THREE.CircleGeometry(0.008, 12), new THREE.MeshBasicMaterial({ color: 0x050505 })); hole.position.set(0, -0.015, 0.021);
  lock.add(lbody, shackle, s1, s2, hole); lock.traverse((n) => n.isMesh && (n.castShadow = true));
  lock.position.set(0.62, 1.0, 0.06); lock.rotation.z = 0.06; bars.add(lock);
  const hasp = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.05, 0.02), rustIron); hasp.position.set(0.62, 1.07, 0.04); bars.add(hasp);
  B.lock = lock; B.bars = bars;
  // nameštaj
  await put("p", "Bed_Twin1", "B", BX - 1.4, 0, -0.55, Math.PI / 2 * 0, [0.52, 0.78, 0.82]);
  await put("p", "Bucket_Wooden_1", "B", BX + 1.55, 0, -1.5, 0.4);
  await put("p", "Chain_Coil", "B", BX + 1.2, 0.0, 0.7, 1.2, 0.7);
  await put("p", "Stool", "B", BX + 1.4, 0, -0.4, 0.3, 0.9);
  B.stool = await put("p", "Stool", "B", BX - 0.3, 0, 1.42, 0.2, 0.9);
  await put("p", "Lantern_Wall", "B", BX + 0.4, 1.0, 5.95, Math.PI);
  // svetla
  B.hemi = new THREE.HemisphereLight(0x34405e, 0x1a1612, 0.3); S.add(B.hemi);
  B.moon = new THREE.SpotLight(0xa9c0ff, 120, 14, 0.32, 0.55, 1.6);
  B.moon.position.set(BX + 1.3, 3.6, -4.2); B.moon.target.position.set(BX - 0.6, 0.2, 0.8); S.add(B.moon, B.moon.target);
  B.moon.castShadow = true; B.moon.shadow.mapSize.set(1536, 1536); B.moon.shadow.bias = -0.0005; B.moon.shadow.camera.near = 0.5;
  B.lamp = new THREE.SpotLight(0xffb27a, 20, 16, 0.85, 0.85, 1.7);
  B.lamp.position.set(BX + 0.4, 2.25, 4.85); B.lamp.target.position.set(BX - 0.3, 0.3, -1.2); S.add(B.lamp, B.lamp.target);
  B.lamp.castShadow = true; B.lamp.shadow.mapSize.set(1536, 1536); B.lamp.shadow.bias = -0.0005; B.lamp.shadow.camera.near = 0.3;
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 8), glow(0xffc27a, 7)); bulb.position.set(BX + 0.4, 2.45, 5.0); S.add(bulb);
  B.fill = new THREE.PointLight(0xffb27a, 0.8, 6, 2); B.fill.position.set(BX + 0.4, 2.2, 4.4); S.add(B.fill);
  // zrak meseca (volumetrijski konus)
  const beamM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false,
    uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec3 vL; varying vec3 vN; varying vec3 vV; void main(){ vL = position; vec4 mv = modelViewMatrix*vec4(position,1.0); vV = normalize(-mv.xyz); vN = normalize(normalMatrix*normal); gl_Position = projectionMatrix*mv; }`,
    fragmentShader: `uniform float uT; varying vec3 vL; varying vec3 vN; varying vec3 vV;
      void main(){ float along = clamp(0.5 - vL.y/5.0, 0.0, 1.0); float edge = pow(abs(dot(vN, vV)), 1.6);
        float a = edge * (1.0-along*0.75) * 0.07; gl_FragColor = vec4(vec3(0.55,0.65,1.0)*a, a); }` });
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 1.25, 5.0, 32, 1, true), beamM);
  const from = V(BX + 1.0, 2.1, -2.1), to = V(BX - 0.6, 0.0, 0.8);
  beam.position.copy(from.clone().lerp(to, 0.5)); beam.lookAt(to); beam.rotateX(Math.PI / 2); S.add(beam);
  // prašina u zraku
  B.dust = snowfall(500, V(3, 3, 3), 0.012, 0.05); B.dust.position.set(BX - 0.2, 0, -0.3); B.dust.material.uniforms.uCol.value.set(0.5, 0.55, 0.7); S.add(B.dust);
  // likovi
  B.pr = makeActor("prisoner", "B");
  B.gd = makeActor("guard", "B");
}

// ---------- SET C: sto, cigareta, sveća ----------
const C = {};
const CX = 400;
async function buildC() {
  const S = SETS.C;
  await put("p", "Table_Large", "C", CX, 0, 0, 0);
  for (const x of [-3, -1, 1, 3]) await put("v", "Wall_UnevenBrick_Straight", "C", CX + x, 0, -1.6, 0);
  for (const x of [-3, -1, 1, 3]) for (const z of [-1, 1]) await put("v", "Floor_WoodDark", "C", CX + x, 0, z, 0);
  await put("p", "CandleStick", "C", CX - 0.55, 0.81, -0.22, 0.4, 1.3);
  await put("p", "Mug", "C", CX + 0.55, 0.81, -0.25, 2.2, 1.0);
  await put("p", "Key_Metal", "C", CX - 0.12, 0.815, 0.18, 1.1, 1.6);
  await put("p", "Book_Stack_1", "C", CX + 1.0, 0.81, -0.1, 0.3, 1.0);
  // plamen sveće
  C.flame = new THREE.Mesh(new THREE.SphereGeometry(0.014, 12, 10), glow(0xffc070, 9)); C.flame.scale.set(1, 2.2, 1);
  C.flame.position.set(CX - 0.55 - 0.05, 0.81 + 0.21, -0.22); S.add(C.flame);
  C.candle = new THREE.PointLight(0xffb070, 1.6, 5, 2); C.candle.position.copy(C.flame.position).add(V(0, 0.04, 0)); C.candle.castShadow = true;
  C.candle.shadow.mapSize.set(1024, 1024); C.candle.shadow.bias = -0.002; S.add(C.candle);
  // pepeljara + cigareta
  const tin = new THREE.Mesh(new THREE.CylinderGeometry(0.046, 0.042, 0.016, 32), new THREE.MeshStandardMaterial({ color: 0x5a5550, metalness: 0.8, roughness: 0.35 }));
  tin.position.set(CX + 0.05, 0.81 + 0.009, 0.02); tin.castShadow = tin.receiveShadow = true; S.add(tin);
  const cig = new THREE.Group();
  const paper = new THREE.Mesh(new THREE.CylinderGeometry(0.0042, 0.0042, 0.06, 16), new THREE.MeshStandardMaterial({ color: 0xf2efe6, roughness: 0.75 }));
  const filter = new THREE.Mesh(new THREE.CylinderGeometry(0.0043, 0.0043, 0.022, 16), new THREE.MeshStandardMaterial({ color: 0xc99a5c, roughness: 0.8 }));
  const ash = new THREE.Mesh(new THREE.CylinderGeometry(0.0041, 0.0042, 0.008, 16), new THREE.MeshStandardMaterial({ color: 0x777370, roughness: 1 }));
  const ember = new THREE.Mesh(new THREE.CylinderGeometry(0.0043, 0.0043, 0.003, 16), glow(0xff5a1a, 5));
  paper.position.y = 0; filter.position.y = -0.041; ember.position.y = 0.0315; ash.position.y = 0.037;
  cig.add(paper, filter, ember, ash); cig.traverse((n) => n.isMesh && (n.castShadow = true));
  cig.rotation.z = Math.PI / 2 - 0.12; cig.rotation.y = 0.5; cig.position.set(CX + 0.06, 0.81 + 0.024, 0.03); S.add(cig);
  C.cig = cig; C.ember = ember;
  C.emberL = new THREE.PointLight(0xff5a20, 0.03, 0.3, 2); S.add(C.emberL);
  // dim
  const smokeM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
    uniforms: { uT: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uT; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      float fbm(vec2 p){ float s=0.0, a=0.5; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.03; a*=0.5; } return s; }
      void main(){ vec2 p = vUv; float y = p.y;
        float wob = (fbm(vec2(y*3.0 - uT*0.6, uT*0.2))-0.5) * (0.15 + y*0.9);
        float x = p.x - 0.5 - wob;
        float width = 0.012 + y*y*0.22;
        float core = exp(-x*x/(width*width));
        float breakup = smoothstep(0.25, 0.75, fbm(vec2(p.x*6.0, y*5.0 - uT*0.9)));
        float a = core * mix(1.0, breakup, smoothstep(0.1, 0.6, y)) * smoothstep(0.0, 0.04, y) * (1.0 - smoothstep(0.55, 1.0, y)) * 0.55;
        gl_FragColor = vec4(vec3(0.78,0.78,0.8)*a, a); }` });
  C.smoke = [];
  for (let i = 0; i < 2; i++) {
    const sm = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.6), smokeM);
    sm.position.set(CX + 0.06 + Math.cos(0.5) * 0.034, 0.81 + 0.03 + 0.3, 0.03 - Math.sin(0.5) * 0.034); sm.rotation.y = i * Math.PI / 2 + 0.3; S.add(sm); C.smoke.push(sm);
  }
  C.smokeM = smokeM;
  C.hemi = new THREE.HemisphereLight(0x223048, 0x120c08, 0.12); S.add(C.hemi);
  C.rim = new THREE.SpotLight(0x8aa0ff, 10, 8, 0.5, 0.8, 1.5); C.rim.position.set(CX + 1.4, 2.2, -1.2); C.rim.target.position.set(CX, 0.8, 0); S.add(C.rim, C.rim.target);
}

// ---------- SHOTS ----------
// [start, end, set, camFrom, lookFrom, camTo, lookTo, fov, focus target(Vector3|null), aperture, extra]
const SH = [
  [0.0, 3.3, "A", V(-6, 38, 62), V(0, 2, -2), V(-3, 24, 44), V(0, 3, -1), 34, null, 0.00004, { weather: 1 }],
  [3.3, 4.9, "B", null, null, null, null, 32, "prHead", 0.0014, { pr: ["Sitting_Idle_Loop", V(BX - 1.3, 0.16, -0.3), 0.9], rel: ["pr", [0.95, 0.35, -0.02], [0.82, 0.3, -0.03], -0.04] }],
  [4.9, 7.66, "A", V(9, 1.2, 30), V(0, 5, 9), V(7, 1.5, 24), V(0, 5.5, 9), 38, V(0, 3, 10), 0.00025, { weather: 1 }],
  [7.66, 9.9, "A", null, null, null, null, 36, "guardHead", 0.0009, { weather: 1, guard: [V(-10.5, 0, 11.6), V(-6.0, 0, 11.6)], rel: ["guard", [3.2, -0.75, -0.15], [2.8, -0.55, -0.12], -0.25] }],
  [9.9, 12.0, "B", V(BX + 0.88, 1.02, 2.55), V(BX + 0.62, 1.0, 2.06), V(BX + 0.8, 1.04, 2.5), V(BX - 0.6, 1.1, 0.0), 30, "pull", 0.0016, { pr: ["Sitting_Idle_Loop", V(BX - 1.3, 0.16, -0.3), 0.9], pull: [10.4, 11.4] }],
  [12.0, 14.64, "C", V(CX + 0.21, 0.875, 0.2), V(CX + 0.05, 0.836, 0.025), V(CX + 0.17, 0.865, 0.16), V(CX + 0.05, 0.837, 0.025), 28, V(CX + 0.06, 0.835, 0.03), 0.006, {}],
  [14.64, 16.48, "A", V(0.5, 2.0, 64), V(0, 2.0, 30), V(0.2, 1.9, 58), V(0, 2.2, 28), 40, V(-3, 2, 40), 0.0002, { weather: 1 }],
  [16.48, 19.02, "B", V(BX + 0.15, 1.72, 3.8), V(BX - 0.4, 1.45, 0.6), V(BX + 0.1, 1.7, 3.55), V(BX - 0.4, 1.48, 0.6), 34, "prHead", 0.0009, { pr: ["Idle_Talking_Loop", V(BX - 0.35, 0, 0.6), 0.12], gd: ["Idle_Loop", V(BX + 0.8, 0, 2.75), Math.PI - 0.3] }],
  [19.02, 21.6, "B", null, null, null, null, 34, "prHead", 0.0014, { pr: ["Sitting_Idle_Loop", V(BX - 0.3, 0.07, 1.42), Math.PI / 2 + 0.15], rel: ["pr", [0.95, 0.75, 0.0], [0.82, 0.62, 0.0], -0.04], gdWalk: [V(BX + 4.5, 0, 4.0), V(BX - 3.0, 0, 4.0)] }],
];
window.SHIRATORI_SHOTS = SH;

const ease = (x) => 0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, x)));
let composer, bokeh, bloom, grade, gtao, snowA;
const tmp = new THREE.Vector3();

function activate(set) {
  for (const k in SETS) SETS[k].visible = k === set;
  scene.fog = set === "A" ? A.fog : set === "B" ? new THREE.FogExp2(0x0a0b10, 0.04) : null;
  scene.background = set === "A" ? null : new THREE.Color(0x050507);
}
const fogB = new THREE.FogExp2(0x0a0b10, 0.035);

function headPos(actor) { actor.o.updateMatrixWorld(true); return actor.head.getWorldPosition(new THREE.Vector3()).add(V(0, 0.08, 0)); }

function renderAt(t) {
  let s = SH[SH.length - 1];
  for (const x of SH) if (t >= x[0] && t < x[1]) { s = x; break; }
  const [t0, t1, set, cf, lf, ct, lt, fov, focus, ap, ex] = s;
  const k = ease((t - t0) / (t1 - t0));
  for (const kk in SETS) SETS[kk].visible = kk === set;
  scene.fog = set === "A" ? A.fog : set === "B" ? fogB : null;
  scene.background = set === "A" ? null : new THREE.Color(0x040406);

  // likovi
  if (set === "B") {
    if (ex.pr) { const [an, p, r] = ex.pr; B.pr.o.visible = true; B.pr.o.position.copy(p); B.pr.o.rotation.y = r; B.pr.pose(an, t - t0 + 0.7); }
    if (ex.gd) { const [an, p, r] = ex.gd; B.gd.o.visible = true; B.gd.o.position.copy(p); B.gd.o.rotation.y = r; B.gd.pose(an, t - t0 + 1.3); }
    else if (ex.gdWalk) { const [a0, a1] = ex.gdWalk; const lt2 = t - t0; const u = Math.min(1, lt2 * 1.25 / a0.distanceTo(a1)); B.gd.o.visible = true; B.gd.o.position.lerpVectors(a0, a1, u); B.gd.o.rotation.y = -Math.PI / 2; B.gd.pose("Walk_Loop", lt2); }
    else B.gd.o.visible = false;
    B.dust.material.uniforms.uT.value = t;
  }
  if (set === "A") {
    const g = A.guard;
    if (ex.guard) { const [a0, a1] = ex.guard; const lt2 = t - t0; g.o.visible = true; g.o.position.lerpVectors(a0, a1, Math.min(1, lt2 * 1.2 / a0.distanceTo(a1))); g.o.rotation.y = Math.PI / 2; g.pose("Walk_Loop", lt2); }
    else { g.o.visible = true; g.o.position.set(-6, 0, 11.4); g.o.rotation.y = 0.3; g.pose("Idle_Torch_Loop", t); }
    g.o.updateMatrixWorld(true);
    A.torch.getWorldPosition(tmp); const fl = tmp.clone().add(V(0, 0.32, 0));
    A.torchFlame.position.copy(fl); A.torchFlame.scale.set(1, 1.6 + Math.sin(t * 23) * 0.2, 1);
    A.torchLight.position.copy(fl); A.torchLight.intensity = 5.5 + Math.sin(t * 17) * 0.8 + Math.sin(t * 31) * 0.5;
    snowA.visible = true; snowA.material.uniforms.uT.value = t; snowA.material.uniforms.uOrigin.value.copy(camera.position).setY(0);
  } else snowA.visible = false;
  if (set === "C") {
    C.smokeM.uniforms.uT.value = t;
    C.flame.scale.set(1, 2.2 + Math.sin(t * 19) * 0.15, 1);
    C.candle.intensity = 1.6 + Math.sin(t * 13) * 0.14 + Math.sin(t * 29) * 0.07;
    C.ember.getWorldPosition(C.emberL.position);
    C.ember.material.color.setRGB(1, 0.32, 0.08).multiplyScalar(2.6 + Math.sin(t * 3.1) * 0.9);
    for (const sm of C.smoke) sm.lookAt(camera.position.x, sm.position.y, camera.position.z);
  }

  // kamera
  if (ex.rel) {
    const [who, f0, f1, ly] = ex.rel;
    const act = who === "pr" ? B.pr : who === "gd" ? B.gd : A.guard;
    const hp = headPos(act);
    const d = f0[0] + (f1[0] - f0[0]) * k, yaw = act.o.rotation.y + f0[1] + (f1[1] - f0[1]) * k, hh = f0[2] + (f1[2] - f0[2]) * k;
    camera.position.set(hp.x + Math.sin(yaw) * d, hp.y + hh, hp.z + Math.cos(yaw) * d);
    tmp.copy(hp).add(V(0, ly, 0));
  } else {
    camera.position.lerpVectors(cf, ct, k);
    tmp.lerpVectors(lf, lt, k);
  }
  camera.position.x += Math.sin(t * 1.3) * 0.004 + Math.sin(t * 2.9) * 0.002;
  camera.position.y += Math.sin(t * 1.7 + 1) * 0.003;
  camera.lookAt(tmp);
  camera.fov = fov; camera.updateProjectionMatrix();
  if (set === "A") snowA.material.uniforms.uOrigin.value.copy(camera.position).setY(0);

  // fokus
  let fp = null;
  if (focus === "prHead") fp = headPos(B.pr);
  else if (focus === "guardHead") fp = headPos(A.guard);
  else if (focus === "pull") { const [p0, p1] = ex.pull; const u = ease((t - p0) / (p1 - p0)); B.lock.getWorldPosition(tmp); fp = tmp.clone().lerp(headPos(B.pr), u); }
  else if (focus) fp = focus;
  const dist = fp ? camera.position.distanceTo(fp) : 60;
  bokeh.uniforms.focus.value = dist;
  bokeh.uniforms.aperture.value = ap;
  bokeh.uniforms.maxblur.value = set === "C" ? 0.012 : 0.008;
  renderer.toneMappingExposure = set === "C" ? 0.78 : set === "B" ? 1.15 : 1.15;
  bloom.strength = set === "A" ? 0.55 : set === "B" ? 0.45 : 0.7;
  grade.uniforms.uT.value = t;
  grade.uniforms.uTint.value.set(...(set === "A" ? [0.92, 0.98, 1.1] : set === "B" ? [0.93, 0.97, 1.06] : [1.0, 0.96, 0.92]));
  gtao && (gtao.enabled = set !== "A" && AO_ON);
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

async function build() {
  await loadCharacters();
  await Promise.all([buildA(), buildB(), buildC()]);
  snowA = snowfall(9000, V(60, 30, 60), 0.07, 1.1); scene.add(snowA);

  // IBL za meke odsjaje
  const pm = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  const envSky = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.MeshBasicMaterial({ side: THREE.BackSide, color: 0x30406a }));
  envScene.add(envSky);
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
  const out = new OutputPass(); renderer.toneMappingExposure = 1.0; composer.addPass(out);
  grade = new ShaderPass(GradeShader); composer.addPass(grade);
  // ACES u OutputPass
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;

  Math.random = nativeRandom;
  // kompajliraj sve setove
  for (const k of ["A", "B", "C"]) { for (const kk in SETS) SETS[kk].visible = kk === k; await renderer.compileAsync(scene, camera); }
  renderAt(0);
  const px = new Uint8Array(4); const gl = renderer.getContext(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
}

window.__svetRender = (t) => renderAt(t);
window.__svetBuild = build().then(() => { window.__svetReady = true; }).catch((e) => { console.error("SVET", e); throw e; });
window.__dbg = () => {
  const out = { mats: [], heads: {} };
  B.pr.o.traverse((n) => { if (n.isMesh) out.mats.push([n.name, n.material.name, !!n.material.onBeforeCompile, n.isSkinnedMesh]); });
  for (const [nm, an, r] of [["Sitting_Idle_Loop", 0, 0], ["Crouch_Idle_Loop", 0, 0], ["Idle_Talking_Loop", 0, 0]]) { B.pr.o.position.set(0, 0, 0); B.pr.o.rotation.y = 0; B.pr.pose(nm, 0.7); out.heads[nm] = headPos(B.pr).toArray().map((v) => +v.toFixed(2)); }
  return out;
};
