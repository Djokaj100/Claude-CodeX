/* Diorama svet za "Shiratori": niski poligoni, sve je funkcija vremena t (deterministicno). */
(function () {
  const W = 1920, H = 1080;
  const canvas = document.getElementById("svet");
  canvas.width = W; canvas.height = H;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(W, H, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.35;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, W / H, 0.05, 400);

  // ---------- pomocnici ----------
  function rng(seed) { return function () { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const MATS = {};
  function mat(hex, o = {}) {
    const k = hex + JSON.stringify(o);
    if (!MATS[k]) { const oo = Object.assign({}, o); if (oo.metalness) oo.metalness = Math.min(oo.metalness, 0.15); o = oo; } if (!MATS[k]) MATS[k] = new THREE.MeshStandardMaterial(Object.assign({ color: hex, roughness: 0.85, metalness: 0.0, flatShading: !!o.flat }, Object.fromEntries(Object.entries(o).filter(([k]) => k !== "flat"))));
    return MATS[k];
  }
  function box(w, h, d, hex, o) { return new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat(hex, o)); }
  function cap(r, len, hex, o) { return new THREE.Mesh(new THREE.CapsuleGeometry(r, len, 4, 10), mat(hex, o)); }
  function cyl(rt, rb, h, hex, seg = 16, o) { return new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat(hex, o)); }
  function sph(r, hex, o) { return new THREE.Mesh(new THREE.SphereGeometry(r, 18, 12), mat(hex, o)); }
  function at(m, x, y, z) { m.position.set(x, y, z); return m; }
  function add(g, ...ms) { ms.forEach((m) => g.add(m)); return g; }
  const lerp = (a, b, u) => a + (b - a) * u;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = (u) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(u));
  const back = (u) => { u = clamp(u); const c = 1.9; return 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
  function shadowDisc(r, op = 0.35) {
    const m = new THREE.Mesh(new THREE.CircleGeometry(r, 24), new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: op, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.y = 0.005; return m;
  }
  function glowSprite(hex, size, op = 0.6) {
    const c = document.createElement("canvas"); c.width = c.height = 128;
    const g = c.getContext("2d"); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.35, "rgba(255,255,255,0.45)"); gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), color: hex, transparent: true, opacity: op, depthWrite: false, blending: THREE.AdditiveBlending }));
    s.scale.set(size, size, 1); return s;
  }
  function textPlane(lines, w, h, opts = {}) {
    const c = document.createElement("canvas"); c.width = 512; c.height = Math.round(512 * h / w);
    const g = c.getContext("2d"); g.fillStyle = opts.bg || "#efe6d2"; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = opts.ink || "#2b1d14"; g.textAlign = "center";
    lines.forEach((l, i) => { g.font = (l.w || 900) + " " + (l.s || 60) + "px Nunito, sans-serif"; g.fillText(l.t, c.width / 2, l.y); });
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }));
  }

  // ---------- lik (niski poligoni) ----------
  const C = { orange: 0xd38147, orangeD: 0xa85f30, skin: 0xefc193, skinD: 0xd49d70, hair: 0x1e1714, white: 0xeae3d6, belt: 0x5a3a24, sandal: 0xb59c78, guard: 0x1f2a44, guardD: 0x151c30, gold: 0xc9a227 };
  function man(kind = "prisoner") {
    const g = new THREE.Group();
    const body = kind === "prisoner" ? C.orange : kind === "police" ? C.guard : kind === "fugitive" ? 0x5b4636 : 0x6b6f78;
    const legC = kind === "prisoner" ? C.orangeD : kind === "police" ? C.guardD : kind === "fugitive" ? 0x3a2e26 : 0x4a4d55;
    const parts = {};
    const hips = new THREE.Group(); hips.position.y = 0.95; g.add(hips); parts.hips = hips;
    const torso = at(box(0.56, 0.62, 0.32, body), 0, 0.33, 0); hips.add(torso); parts.torso = torso;
    if (kind === "prisoner") { hips.add(at(box(0.2, 0.3, 0.33, C.white), 0, 0.47, 0.003)); hips.add(at(box(0.58, 0.08, 0.34, C.belt), 0, 0.05, 0)); }
    if (kind === "police") { hips.add(at(box(0.58, 0.07, 0.34, 0x0d111d), 0, 0.05, 0)); for (let i = 0; i < 3; i++) hips.add(at(box(0.04, 0.04, 0.02, C.gold), 0, 0.2 + i * 0.13, 0.17)); }
    const head = new THREE.Group(); head.position.y = 0.82; hips.add(head); parts.head = head;
    head.add(at(box(0.36, 0.4, 0.36, C.skin), 0, 0.18, 0));
    head.add(at(box(0.38, 0.12, 0.38, C.hair), 0, 0.4, -0.01));
    if (kind === "prisoner" || kind === "fugitive") { head.add(at(box(0.37, 0.16, 0.12, C.hair), 0, 0.03, 0.13)); head.add(at(box(0.12, 0.05, 0.02, C.skinD), 0, 0.1, 0.19)); }
    if (kind === "police") { head.add(at(cyl(0.23, 0.23, 0.12, C.guardD), 0, 0.45, 0)); head.add(at(box(0.36, 0.03, 0.14, 0x0d111d), 0, 0.39, 0.2)); }
    // oci i obrve
    for (const s of [-1, 1]) { head.add(at(box(0.05, 0.05, 0.02, 0x1a1210), s * 0.085, 0.22, 0.185)); head.add(at(box(0.1, 0.03, 0.02, C.hair), s * 0.085, 0.29, 0.185)); }
    // ruke
    parts.arms = [];
    for (const s of [-1, 1]) {
      const sh = new THREE.Group(); sh.position.set(s * 0.36, 0.58, 0); hips.add(sh);
      const up = at(cap(0.085, 0.3, body), 0, -0.2, 0); sh.add(up);
      const el = new THREE.Group(); el.position.y = -0.4; sh.add(el);
      el.add(at(cap(0.08, 0.26, body), 0, -0.17, 0)); el.add(at(box(0.13, 0.15, 0.1, C.skin), 0, -0.4, 0));
      parts.arms.push({ sh, el });
    }
    // noge
    parts.legs = [];
    for (const s of [-1, 1]) {
      const hp = new THREE.Group(); hp.position.set(s * 0.15, 0, 0); hips.add(hp);
      hp.add(at(cap(0.11, 0.36, legC), 0, -0.24, 0));
      const kn = new THREE.Group(); kn.position.y = -0.48; hp.add(kn);
      kn.add(at(cap(0.1, 0.3, legC), 0, -0.2, 0)); kn.add(at(box(0.18, 0.08, 0.3, kind === "prisoner" ? C.sandal : 0x111111), 0, -0.44, 0.06));
      parts.legs.push({ hp, kn });
    }
    g.add(shadowDisc(0.45, 0.3));
    g.userData = parts;
    return g;
  }
  function breathe(m, t, amt = 0.012) { m.userData.torso.scale.set(1, 1 + Math.sin(t * 2.2) * amt, 1); m.userData.head.rotation.y = Math.sin(t * 0.7) * 0.12; }
  function sitPose(m) { const p = m.userData; p.hips.position.y = 0.55; p.legs.forEach((l) => { l.hp.rotation.x = -1.45; l.kn.rotation.x = 1.45; }); p.arms.forEach((a) => { a.sh.rotation.x = -0.5; a.el.rotation.x = -0.6; }); }
  function walkPose(m, t, sp = 6) { const p = m.userData; const a = Math.sin(t * sp) * 0.5; p.legs[0].hp.rotation.x = a; p.legs[1].hp.rotation.x = -a; p.legs[0].kn.rotation.x = Math.max(0, -a) * 0.8; p.legs[1].kn.rotation.x = Math.max(0, a) * 0.8; p.arms[0].sh.rotation.x = -a * 0.7; p.arms[1].sh.rotation.x = a * 0.7; p.hips.position.y = 0.95 + Math.abs(Math.cos(t * sp)) * 0.03; }
  function armsUp(m, u) { const p = m.userData; p.arms.forEach((a, i) => { a.sh.rotation.z = (i ? 1 : -1) * lerp(0, 2.7, u); a.el.rotation.z = (i ? 1 : -1) * lerp(0, 0.3, u); }); }

  // ---------- sneg / kisa / cestice ----------
  const DOT = (function () { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'); const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.6, 'rgba(255,255,255,0.8)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
  function particles(n, seed, box3, hex, size, op = 0.85) {
    const r = rng(seed); const geo = new THREE.BufferGeometry(); const base = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { base[i * 3] = (r() - 0.5) * box3[0]; base[i * 3 + 1] = r() * box3[1]; base[i * 3 + 2] = (r() - 0.5) * box3[2]; }
    geo.setAttribute("position", new THREE.BufferAttribute(base.slice(), 3));
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({ color: hex, size, map: DOT, alphaTest: 0.01, transparent: true, opacity: op, depthWrite: false, sizeAttenuation: true }));
    pts.userData = { base, box3, n };
    pts.userData.step = function (t, fall, drift = 0.3) {
      const a = geo.attributes.position.array;
      for (let i = 0; i < n; i++) {
        const y = base[i * 3 + 1] - t * fall; a[i * 3 + 1] = ((y % box3[1]) + box3[1]) % box3[1];
        a[i * 3] = base[i * 3] + Math.sin(t * 0.8 + i) * drift; a[i * 3 + 2] = base[i * 3 + 2];
      }
      geo.attributes.position.needsUpdate = true;
    };
    return pts;
  }

  // ---------- SETOVI ----------
  const SETS = {};
  function set(name, bg, fogNear, fogFar, build) {
    const g = new THREE.Group(); g.visible = false; scene.add(g);
    const s = { g, bg: new THREE.Color(bg), fog: [fogNear, fogFar], upd: () => {} };
    build(g, s); SETS[name] = s; return s;
  }
  function nightLights(g, key = 0x9fb2ff, ki = 0.9, amb = 0x3a4a80, ai = 0.9) {
    g.add(new THREE.HemisphereLight(amb, 0x2a2a3a, ai * 1.5));
    const d = new THREE.DirectionalLight(key, ki); d.position.set(-8, 14, 6); g.add(d);
  }
  function warmLights(g, ki = 1.1, ai = 0.75, key = 0xffd29a) {
    g.add(new THREE.HemisphereLight(0xffe2c0, 0x3a2a20, ai * 1.6));
    const d = new THREE.DirectionalLight(key, ki * 1.3); d.position.set(3, 8, 6); g.add(d);
  }

  // A. Zatvor u obliku zvezde (noc ili dan)
  function starPrison(g, opts) {
    const ground = box(120, 0.2, 120, opts.ground); ground.position.y = -0.1; g.add(ground);
    const wallC = 0x6e2a22;
    for (const [x, z, w, d] of [[0, -22, 44, 0.8], [0, 22, 44, 0.8], [-22, 0, 0.8, 44], [22, 0, 0.8, 44]]) { const wm = box(w, 2.4, d, wallC); wm.position.set(x, 1.2, z); g.add(wm); }
    g.add(at(cyl(2.2, 2.6, 3.4, 0x3c3f52, 6), 0, 1.7, 0));
    g.add(at(cyl(0.1, 2.9, 1.6, 0x2a2d3e, 6), 0, 4.2, 0));
    const lamp = at(sph(0.35, 0xffffff, { emissive: 0xffffff, emissiveIntensity: 2 }), 0, 5.2, 0); g.add(lamp);
    g.add(at(glowSprite(0xfff2c8, 7, 0.9), 0, 5.2, 0));
    const winM = mat(0xffcf7a, { emissive: 0xffb84a, emissiveIntensity: opts.lit ? 1.4 : 0.0 });
    const wings = [];
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2 + 0.3; const wg = new THREE.Group(); wg.rotation.y = a; g.add(wg);
      wg.add(at(box(2.6, 2.2, 16, opts.wing), 0, 1.1, 10.5));
      const roof = box(2.9, 0.25, 16.2, opts.roof); roof.position.set(0, 2.35, 10.5); wg.add(roof);
      const sky = box(0.7, 0.1, 15, 0xffe7a8, { emissive: 0xffc860, emissiveIntensity: opts.lit ? 1.2 : 0 }); sky.position.set(0, 2.5, 10.5); wg.add(sky);
      for (let k = 0; k < 10; k++) for (const s of [-1, 1]) { const w = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.35, 0.5), winM); w.position.set(s * 1.31, 1.2, 3.5 + k * 1.5); wg.add(w); }
      wings.push(wg);
    }
    const r = rng(11);
    for (let i = 0; i < 90; i++) { const x = (r() - 0.5) * 110, z = (r() - 0.5) * 110; if (Math.abs(x) < 25 && Math.abs(z) < 25) continue; const tr = at(new THREE.Mesh(new THREE.ConeGeometry(0.9, 2.6 + r() * 1.5, 6), mat(0x1d3a33, { flat: true })), x, 1.4, z); g.add(tr); }
    // reflektor
    const beam = new THREE.Mesh(new THREE.ConeGeometry(3.2, 16, 24, 1, true), new THREE.MeshBasicMaterial({ color: 0xfff2c8, transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    beam.geometry.translate(0, -8, 0); const beamPivot = new THREE.Group(); beamPivot.position.set(0, 5.2, 0); beamPivot.add(beam); g.add(beamPivot);
    return { lamp, beamPivot, winM, wings };
  }
  set("zvezdaNoc", 0x1c2a55, 30, 95, (g, s) => {
    nightLights(g); const p = starPrison(g, { ground: 0x3a4871, wing: 0x4b5690, roof: 0xdfe6f5, lit: true });
    const snow = particles(900, 5, [70, 30, 70], 0xffffff, 0.12); g.add(snow);
    s.upd = (t, L) => { snow.userData.step(t, 1.2, 0.6); p.beamPivot.rotation.set(1.0, t * 0.6, 0);
      const off = L && L.blackout ? clamp((t - L.blackout) / 0.6) : 0; p.winM.emissiveIntensity = 1.4 * (1 - off); p.lamp.visible = off < 0.5; p.beamPivot.visible = off < 0.5; };
  });
  set("zvezdaSneg", 0x8f9db8, 25, 90, (g, s) => {
    g.add(new THREE.HemisphereLight(0xdfe8ff, 0x7a8099, 1.25)); const d = new THREE.DirectionalLight(0xffffff, 0.7); d.position.set(5, 10, 3); g.add(d);
    const p = starPrison(g, { ground: 0xe9eef6, wing: 0x6f6a72, roof: 0xf4f7fb, lit: false }); p.beamPivot.visible = false;
    const snow = particles(1200, 6, [70, 30, 70], 0xffffff, 0.14); g.add(snow);
    s.upd = (t) => snow.userData.step(t, 1.6, 0.8);
  });

  // B. Krov sa otvorom; lik izlece
  set("krov", 0x1c2a55, 6, 30, (g, s) => {
    nightLights(g, 0xb8c6ff, 0.9, 0x5a6ab0, 1.0);
    const roof = box(14, 0.3, 14, 0x5a659e); roof.position.y = -0.15; g.add(roof);
    const beam = box(14, 0.5, 1.2, 0xffd88a, { emissive: 0xffc860, emissiveIntensity: 0.9 }); beam.position.set(0, 0.25, -2.6); g.add(beam);
    const frame = new THREE.Group(); g.add(frame);
    for (const [x, z, w, d] of [[0, -0.7, 1.7, 0.15], [0, 0.7, 1.7, 0.15], [-0.8, 0, 0.15, 1.55], [0.8, 0, 0.15, 1.55]]) frame.add(at(box(w, 0.12, d, 0x3b2a20), x, 0.06, z));
    const hole = box(1.5, 0.31, 1.3, 0x0d0a12); hole.position.y = -0.15; g.add(hole);
    const panes = [];
    for (let i = 0; i < 3; i++) { const p = box(0.45, 0.04, 1.25, 0xd8b58a); p.position.set(-0.48 + i * 0.48, 0.1, 0); g.add(p); panes.push(p); }
    const m = man("prisoner"); g.add(m); m.children.find((c) => c.geometry && c.geometry.type === "CircleGeometry").visible = false;
    const shards = []; const r = rng(3);
    for (let i = 0; i < 26; i++) { const sh = new THREE.Mesh(new THREE.TetrahedronGeometry(0.08 + r() * 0.08), mat(0xe8eef8, { flat: true, emissive: 0x8090c0, emissiveIntensity: 0.3 })); sh.userData.v = [(r() - 0.5) * 4, 2 + r() * 3, (r() - 0.5) * 4, r() * 6]; g.add(sh); shards.push(sh); }
    const snow = particles(500, 9, [16, 10, 16], 0xffffff, 0.06); snow.position.y = -1; g.add(snow);
    s.upd = (t, L) => {
      snow.userData.step(t, 0.8);
      const bt = L.burst != null ? L.lt - L.burst : -1;
      const u = clamp(bt / 0.5);
      m.position.y = lerp(-2.2, -0.75, back(u)); armsUp(m, ease(clamp(bt / 0.35)));
      m.visible = bt > -0.05; breathe(m, t, 0.02);
      panes.forEach((p, i) => { p.visible = bt < 0; });
      shards.forEach((sh) => { const v = sh.userData.v; const k = Math.max(0, bt); sh.visible = bt >= 0 && bt < 1.6; sh.position.set(v[0] * k * 0.6, 0.2 + v[1] * k - 4.9 * k * k * 0.5, v[2] * k * 0.6); sh.rotation.set(v[3] * k, v[3] * k * 0.7, 0); });
    };
  });

  // C. Vrata sa katancem (krupni plan)
  set("vrata", 0x2a1c16, 3, 12, (g, s) => {
    warmLights(g, 0.9, 0.7);
    for (let i = 0; i < 9; i++) { const pl = box(0.62, 6, 0.2, i % 2 ? 0x6b4632 : 0x5a3a2a); pl.position.set(-2.6 + i * 0.64, 0, -0.1); g.add(pl); }
    for (const y of [1.25, -1.25]) { const st = box(6, 0.32, 0.08, 0x21253e, { metalness: 0.4, roughness: 0.5 }); st.position.set(0, y, 0.04); g.add(st); for (let k = 0; k < 7; k++) g.add(at(sph(0.06, 0x4b5177, { metalness: 0.5, roughness: 0.4 }), -2.6 + k * 0.85, y, 0.1)); }
    const hasp = box(1.3, 0.3, 0.1, 0x2a2e48, { metalness: 0.5, roughness: 0.4 }); hasp.position.set(0, 0.35, 0.1); g.add(hasp);
    const body = new THREE.Group(); body.position.set(0, -0.15, 0.2); g.add(body);
    body.add(box(0.9, 0.8, 0.28, 0x4a5277, { metalness: 0.5, roughness: 0.45 }));
    const rust = rng(4); for (let i = 0; i < 9; i++) body.add(at(new THREE.Mesh(new THREE.CircleGeometry(0.012 + rust() * 0.025, 10), mat(0x5a3a2a)), (rust() - 0.5) * 0.75, (rust() - 0.5) * 0.65, 0.145));
    body.add(at(new THREE.Mesh(new THREE.CircleGeometry(0.12, 20), mat(0x0c0d14)), 0, 0.05, 0.145));
    body.add(at(box(0.07, 0.22, 0.02, 0x0c0d14), 0, -0.09, 0.145));
    const shackle = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.06, 10, 24, Math.PI), mat(0x4b5177, { metalness: 0.7, roughness: 0.3 })); shackle.position.set(0, 0.4, 0); body.add(shackle);
    // ruka sa zicom
    const hand = new THREE.Group(); g.add(hand);
    hand.add(at(box(0.7, 0.38, 0.3, C.skin), 0, 0, 0)); for (let i = 0; i < 3; i++) hand.add(at(cap(0.065, 0.28, C.skin), 0.45, 0.12 - i * 0.12, 0).rotateZ(Math.PI / 2));
    hand.add(at(cap(0.07, 0.22, C.skinD), 0.22, 0.24, 0.05).rotateZ(0.6));
    const wire = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.012, 6, 30, 3.6), mat(0xb8bccc, { metalness: 0.8, roughness: 0.3 })); wire.position.set(0.75, 0.05, 0.05); hand.add(wire);
    s.upd = (t, L) => {
      const open = L.open != null ? clamp((L.lt - L.open) / 0.25) : 0;
      shackle.position.y = 0.4 + back(open) * 0.22;
      body.rotation.z = Math.sin(L.lt * 9) * 0.015 * (1 - open);
      hand.position.set(lerp(-1.9, -1.35, ease(L.lt / 1.2)) + Math.sin(L.lt * 11) * 0.02 * (1 - open), -0.1, 0.4);
      hand.rotation.z = Math.sin(L.lt * 7) * 0.05 * (1 - open);
    };
  });

  // D. Celija (varijante boja)
  function cell(name, opts) {
    set(name, opts.bg, 9, 30, (g, s) => {
      if (opts.warm) warmLights(g, opts.ki || 1.0, opts.ai || 0.75); else nightLights(g, 0xc9d4ff, 0.8, 0x6a7090, 0.9);
      const Wd = opts.w || 3.2, Ht = opts.h || 3.6, D = opts.d || 3.2;
      g.add(at(box(Wd, 0.1, D, opts.floor), 0, -0.05, 0));
      g.add(at(box(Wd, Ht, 0.1, opts.wall), 0, Ht / 2, -D / 2));
      g.add(at(box(0.1, Ht, D, opts.wall2 || opts.wall), -Wd / 2, Ht / 2, 0));
      g.add(at(box(0.1, Ht, D, opts.wall2 || opts.wall), Wd / 2, Ht / 2, 0));
      if (opts.plates) { for (let x = 0; x < 6; x++) for (let y = 0; y < Math.ceil(Ht / 0.6); y++) { g.add(at(box(Wd / 6 - 0.02, 0.58, 0.02, (x + y) % 2 ? opts.wall : opts.plates), -Wd / 2 + Wd / 12 + x * Wd / 6, 0.3 + y * 0.6, -D / 2 + 0.06)); } }
      if (opts.ceiling) { const ce = box(Wd, 0.12, D, opts.ceiling, { metalness: 0.3, roughness: 0.5, emissive: 0x30364a, emissiveIntensity: 1.0 }); ce.position.y = Ht; g.add(ce); for (let x = 0; x < 5; x++) for (let z = 0; z < 5; z++) g.add(at(sph(0.04, 0x8c95b0, { metalness: 0.6 }), -Wd / 2 + 0.3 + x * (Wd - 0.6) / 4, Ht - 0.07, -D / 2 + 0.3 + z * (D - 0.6) / 4)); }
      // prozor visoko
      const win = new THREE.Group(); win.position.set(0.3, Ht - 0.55, -D / 2 + 0.06); g.add(win);
      win.add(box(0.62, 0.42, 0.04, opts.sky || 0x2d3e7a, { emissive: opts.sky || 0x2d3e7a, emissiveIntensity: 0.6 }));
      const bars = []; for (let i = 0; i < 4; i++) { const b = at(cyl(0.018, 0.018, 0.44, 0x2a2b33, 8), -0.21 + i * 0.14, 0, 0.04); win.add(b); bars.push(b); }
      g.add(at(glowSprite(0x9fb2ff, 1.2, 0.35), 0.3, Ht - 0.55, -D / 2 + 0.2));
      // krevet / dasce
      if (opts.bed) { g.add(at(box(0.9, 0.14, 1.9, 0x6b4a33), 1.0, 0.07, 0.2)); g.add(at(box(0.85, 0.08, 1.7, opts.blanket || 0x8c7a62), 1.0, 0.18, 0.25)); }
      const m = man("prisoner"); m.position.set(opts.manX || -0.4, 0, opts.manZ || 0.2); g.add(m);
      if (opts.sit) sitPose(m);
      const cuffs = new THREE.Group(); cuffs.visible = false; g.add(cuffs);
      for (const x of [-0.12, 0.12]) cuffs.add(at(new THREE.Mesh(new THREE.TorusGeometry(0.09, 0.025, 8, 18), mat(0x4b5177, { metalness: 0.7, roughness: 0.35 })), x, 0.03, 0.4).rotateX(Math.PI / 2));
      cuffs.add(at(box(0.16, 0.02, 0.02, 0x4b5177, { metalness: 0.7 }), 0, 0.03, 0.4));
      const tin = new THREE.Group(); tin.visible = false; win.add(tin);
      const blade = box(0.34, 0.06, 0.012, 0xc7ccd8, { metalness: 0.7, roughness: 0.3 }); tin.add(blade);
      for (let i = 0; i < 9; i++) tin.add(at(new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.025, 3), mat(0xc7ccd8, { metalness: 0.7 })), -0.15 + i * 0.037, -0.04, 0).rotateZ(Math.PI));
      const fist = box(0.12, 0.12, 0.1, C.skin); fist.position.set(0.21, 0, 0); tin.add(fist);
      const dust = particles(160, 21, [Wd, Ht, D], 0xffe8c0, 0.025, 0.5); dust.position.set(0, 0, 0); g.add(dust);
      s.parts = { m, bars, cuffs, win };
      s.upd = (t, L) => {
        dust.userData.step(t, 0.05, 0.2); breathe(m, t);
        m.visible = !(L && L.empty); cuffs.visible = !!(L && L.empty);
        if (L && L.climb) { const u = clamp(L.lt / L.climb); m.position.y = lerp(0, opts.h - 1.9, ease(u)); m.position.x = -Wd / 2 + 0.45; m.position.z = -D / 2 + 0.45; m.rotation.y = Math.PI / 4; const p = m.userData; p.legs[0].hp.rotation.x = -1.2; p.legs[0].kn.rotation.x = 1.1; p.legs[1].hp.rotation.x = -0.4 + Math.sin(t * 3) * 0.2; p.arms.forEach((a, i) => { a.sh.rotation.z = (i ? 1 : -1) * 1.2; a.sh.rotation.x = Math.sin(t * 3 + i) * 0.2; }); }
        if (L && L.twist) { const k = Math.sin(L.lt * 3.5); m.userData.arms.forEach((a, i) => { a.sh.rotation.z = (i ? 1 : -1) * (0.4 + Math.abs(k) * 1.6); a.sh.rotation.x = -k * 0.8; }); m.userData.torso.scale.x = 1 - Math.abs(k) * 0.18; m.userData.head.rotation.z = k * 0.15; }
        tin.visible = !!(L && L.saw); if (tin.visible) tin.position.set(-0.07 + Math.sin(t * 10) * 0.07, 0.02, 0.07);
      };
    });
  }
  cell("celijaAomori", { bg: 0x1e1916, warm: true, wall: 0x5d5552, wall2: 0x4a4547, floor: 0x432f1f, bed: true, sit: true, ki: 0.9, ai: 0.7 });
  cell("celijaAkita", { bg: 0x2a160e, warm: true, wall: 0xc97a4e, plates: 0xe3a17a, wall2: 0xb9693f, floor: 0x5a3622, h: 7.5, w: 2.6, d: 2.6, sit: false, ki: 1.2, ai: 0.9, manX: 0.0 });
  cell("celijaAbashiri", { bg: 0x120f0e, warm: true, wall: 0x4a342e, wall2: 0x3d2a26, floor: 0x3a281c, sit: true, ki: 0.85, ai: 0.8 });
  cell("celijaSapporo", { bg: 0x1a1f1e, warm: true, wall: 0x4f6e64, wall2: 0x45625a, floor: 0x6a4a30, ceiling: 0x5a6078, sit: true, sky: 0x1c2a55, ki: 1.0, ai: 0.85 });

  // E. Hodnik
  set("hodnik", 0x241811, 4, 28, (g, s) => {
    warmLights(g, 0.7, 0.6);
    g.add(at(box(4, 0.1, 40, 0x5a3d26), 0, -0.05, -15));
    for (const sx of [-1, 1]) {
      g.add(at(box(0.2, 4, 40, 0x4a3322), sx * 2, 2, -15));
      for (let i = 0; i < 14; i++) {
        const z = 3 - i * 2.6; const d = box(0.08, 2.1, 1.1, 0x6b4632); d.position.set(sx * 1.9, 1.05, z); g.add(d);
        g.add(at(box(0.09, 0.15, 0.4, 0x15100c), sx * 1.88, 1.6, z));
        g.add(at(box(0.1, 0.1, 1.15, 0x2a2e48), sx * 1.88, 0.5, z)); g.add(at(box(0.1, 0.1, 1.15, 0x2a2e48), sx * 1.88, 1.7, z));
      }
    }
    g.add(at(box(4.2, 0.2, 40, 0x3a2618), 0, 4, -15));
    const lamps = [];
    for (let i = 0; i < 7; i++) { const z = 1 - i * 5.5; g.add(at(cyl(0.012, 0.012, 0.8, 0x111111), 0, 3.6, z)); const l = at(sph(0.12, 0xffe0a0, { emissive: 0xffc870, emissiveIntensity: 2 }), 0, 3.15, z); g.add(l); const gl = at(glowSprite(0xffcf7a, 2.4, 0.7), 0, 3.15, z); g.add(gl); lamps.push(gl); }
    const pl = new THREE.PointLight(0xffc870, 6, 14, 1.6); pl.position.set(0, 3, -3); g.add(pl);
    const guard = man("police"); g.add(guard);
    const keys = at(new THREE.Mesh(new THREE.TorusGeometry(0.08, 0.012, 6, 16), mat(0xc9a227, { metalness: 0.8, roughness: 0.3 })), 0.38, 0.55, 0.05); guard.userData.hips.add(keys);
    s.upd = (t, L) => {
      guard.visible = !(L && L.empty);
      const z = L && L.guardFrom != null ? lerp(L.guardFrom, L.guardTo, clamp(L.lt / L.dur)) : -8;
      guard.position.set(0, 0, z); guard.rotation.y = L && L.guardTo > L.guardFrom ? 0 : Math.PI; walkPose(guard, t, 5);
      const dim = L && L.dim ? clamp(L.lt / L.dur) : 0; pl.intensity = 6 * (1 - dim * 0.7); lamps.forEach((l) => (l.material.opacity = 0.7 * (1 - dim * 0.6)));
    };
  });

  // F. Grad Aomori (noc / zora)
  function town(name, bg, night) {
    set(name, bg, 10, 60, (g, s) => {
      if (night) nightLights(g, 0xb8c6ff, 0.8, 0x4a5a9a, 0.9); else { g.add(new THREE.HemisphereLight(0xffe0c8, 0x6a5a70, 1.1)); const d = new THREE.DirectionalLight(0xffc9a0, 0.9); d.position.set(-6, 5, -10); g.add(d); }
      g.add(at(box(14, 0.1, 80, night ? 0x3a4871 : 0xe3e6ef), 0, -0.05, -25));
      const r = rng(night ? 31 : 32); const lanterns = [];
      for (const sx of [-1, 1]) for (let i = 0; i < 16; i++) {
        const z = 4 - i * 4.2, h = 2.2 + r() * 1.2, hw = 3.2;
        const house = new THREE.Group(); house.position.set(sx * (3.6 + hw / 2), 0, z); g.add(house);
        house.add(at(box(hw, h, 3.8, r() > 0.5 ? 0x4a3a33 : 0x5b4a40), 0, h / 2, 0));
        const roof = box(hw + 0.6, 0.25, 4.3, 0xe8eef8); roof.position.y = h + 0.12; roof.rotation.z = sx * 0.18; house.add(roof);
        house.add(at(box(0.05, 0.9, 1.6, 0xffcf7a, { emissive: 0xffb04a, emissiveIntensity: night ? 1.2 : 0.3 }), -sx * hw / 2 - 0.01, 1.0, 0));
        if (i % 2 === 0) { const ln = at(cyl(0.16, 0.16, 0.34, 0xc0392b, 10, { emissive: 0xc0392b, emissiveIntensity: night ? 0.9 : 0.3 }), -sx * (hw / 2 + 0.3), 2.0, 1.2); house.add(ln); lanterns.push(ln); if (night) house.add(at(glowSprite(0xff8a5a, 1.4, 0.5), -sx * (hw / 2 + 0.3), 2.0, 1.2)); }
        if (i % 3 === 0) { g.add(at(cyl(0.05, 0.06, 6, 0x2a2420, 6), sx * 3.3, 3, z + 1.5)); g.add(at(box(1.3, 0.06, 0.06, 0x2a2420), sx * 3.3, 5.6, z + 1.5)); }
      }
      const people = [];
      for (let i = 0; i < 12; i++) { const p = man(i % 4 === 0 ? "police" : "civil"); p.scale.setScalar(0.9); p.position.set((r() - 0.5) * 5, 0, -r() * 40); p.userData.sp = 0.6 + r(); p.userData.dir = r() > 0.5 ? 1 : -1; g.add(p); people.push(p); }
      const runner = man("prisoner"); runner.visible = false; g.add(runner);
      const snow = particles(1100, night ? 41 : 42, [16, 14, 60], 0xffffff, 0.08); snow.position.z = -25; g.add(snow);
      s.upd = (t, L) => {
        snow.userData.step(t, 1.0, 0.5);
        people.forEach((p, i) => { p.position.z = -((i * 3.3 + t * p.userData.sp * p.userData.dir * 1.5) % 40 + 40) % 40; p.rotation.y = p.userData.dir > 0 ? Math.PI : 0; walkPose(p, t + i, 5); p.visible = !(L && L.noPeople); });
        runner.visible = !!(L && L.runner); if (runner.visible) { runner.position.set(0.6, 0, lerp(-6, -18, L.lt / L.dur)); runner.rotation.y = Math.PI; walkPose(runner, t, 11); }
      };
    });
  }
  town("gradNoc", 0x1c2a55, true);
  town("gradZora", 0xd9c3b0, false);

  // G. Cigareta izmedju dva prsta (bokeh)
  function cigaretteSet(name, warmBg) {
    set(name, warmBg, 2, 14, (g, s) => {
      warmLights(g, 0.9, 0.6, 0xffc890);
      const r = rng(77); const bokeh = [];
      for (let i = 0; i < 26; i++) { const b = glowSprite(r() > 0.3 ? 0xffb060 : 0xff8040, 0.8 + r() * 1.6, 0.18 + r() * 0.25); b.position.set((r() - 0.5) * 9, (r() - 0.5) * 5, -3 - r() * 4); b.userData.ph = r() * 6; g.add(b); bokeh.push(b); }
      const hand = new THREE.Group(); g.add(hand);
      hand.add(at(box(0.9, 1.0, 0.45, C.skin), 0, -0.9, 0));
      const sleeve = box(1.05, 1.4, 0.6, 0x2a2b33); sleeve.position.set(0.15, -2.0, -0.05); sleeve.rotation.z = -0.25; hand.add(sleeve);
      const f1 = new THREE.Group(); f1.position.set(-0.22, -0.4, 0); f1.rotation.z = 0.28; hand.add(f1); f1.add(at(cap(0.12, 0.62, C.skin), 0, 0.42, 0));
      const f2 = new THREE.Group(); f2.position.set(0.12, -0.4, 0); f2.rotation.z = -0.18; hand.add(f2); f2.add(at(cap(0.12, 0.68, C.skin), 0, 0.45, 0));
      for (let i = 0; i < 2; i++) hand.add(at(box(0.22, 0.32, 0.3, C.skinD), 0.15 + i * 0.22, -0.4, 0.15).rotateX(-0.8));
      hand.add(at(cap(0.11, 0.35, C.skinD), -0.48, -0.7, 0.12).rotateZ(0.9));
      const cig = new THREE.Group(); cig.position.set(-0.05, 0.05, 0.13); cig.rotation.z = -0.95; hand.add(cig);
      cig.add(at(cyl(0.05, 0.05, 1.5, 0xf2eee6, 12), 0, 0.5, 0));
      cig.add(at(cyl(0.052, 0.052, 0.38, 0xd8a35a, 12), 0, -0.1, 0));
      const ember = at(cyl(0.052, 0.052, 0.06, 0xff6a2a, 12, { emissive: 0xff5a1a, emissiveIntensity: 2.2 }), 0, 1.27, 0); cig.add(ember);
      const eg = at(glowSprite(0xff7a30, 0.6, 0.8), 0, 1.3, 0); cig.add(eg);
      const smoke = []; for (let i = 0; i < 18; i++) { const sm = glowSprite(0xd8cfc4, 0.5, 0.0); sm.material.blending = THREE.NormalBlending; g.add(sm); smoke.push(sm); }
      s.upd = (t, L) => {
        bokeh.forEach((b) => { b.material.opacity = 0.12 + 0.1 * (0.5 + 0.5 * Math.sin(t * 0.8 + b.userData.ph)); });
        hand.position.set(0.3, -0.2 + Math.sin(t * 0.9) * 0.03, 0); hand.rotation.z = Math.sin(t * 0.6) * 0.03;
        if (L && L.offer != null) { const u = ease(clamp((L.lt - L.offer) / 1.0)); hand.position.x = lerp(2.4, 0.3, u); hand.rotation.z = lerp(0.6, 0, u); }
        eg.material.opacity = 0.65 + 0.25 * Math.sin(t * 3.1);
        const tip = new THREE.Vector3(); ember.getWorldPosition(tip);
        smoke.forEach((sm, i) => { const k = ((t * 0.35 + i / smoke.length) % 1); sm.position.set(tip.x + Math.sin(k * 6 + i) * 0.25 * k, tip.y + k * 2.6, tip.z - k * 0.4); const sz = 0.25 + k * 1.3; sm.scale.set(sz, sz, 1); sm.material.opacity = 0.28 * Math.sin(Math.PI * k); });
      };
    });
  }
  cigaretteSet("cigareta", 0x1a0f0a);

  // H. Zid zatvora u kisi (Akita)
  set("zidKisa", 0x1e2433, 8, 40, (g, s) => {
    nightLights(g, 0xb9c6e6, 1.1, 0x6a76a0, 1.3);
    g.add(at(box(60, 0.1, 40, 0x3a4256), 0, -0.05, 0));
    const bld = box(12, 4, 6, 0x5a5e6e); bld.position.set(0, 2, -4); g.add(bld);
    const roof = box(12.6, 0.3, 6.6, 0x3c4152); roof.position.set(0, 4.15, -4); g.add(roof);
    for (let i = 0; i < 5; i++) g.add(at(box(0.6, 0.9, 0.05, 0x14161e), -4.5 + i * 2.2, 2.3, -0.98));
    const wall = box(40, 3, 0.5, 0x6e2a22); wall.position.set(0, 1.5, 6); g.add(wall);
    const m = man("prisoner"); m.position.set(-3, 4.3, -4); g.add(m);
    const log = box(0.25, 0.25, 4.2, 0x6b4632); log.position.set(2.5, 1.6, 5.2); log.rotation.x = -0.75; g.add(log);
    const rain = particles(3200, 51, [40, 16, 30], 0xcfdcff, 0.11, 0.8); rain.position.z = 2; g.add(rain);
    const flashL = new THREE.HemisphereLight(0xe8f0ff, 0x8090a0, 0); g.add(flashL);
    s.upd = (t, L) => {
      rain.userData.step(t, 14, 0.05);
      const fl = L && L.flash != null ? Math.max(0, 1 - Math.abs(L.lt - L.flash) / 0.18) : 0; flashL.intensity = fl * 3.5;
      if (L && L.walk) { const u = clamp(L.lt / L.dur); m.position.set(lerp(-3, 3.5, u), 4.3, -4); m.rotation.y = Math.PI / 2; walkPose(m, t, 7); } else breathe(m, t);
      m.visible = !(L && L.noMan);
    };
  });

  // I. Lisice i supa (krupni plan, toplo)
  set("lisice", 0x1a120d, 2, 10, (g, s) => {
    warmLights(g, 1.0, 0.65);
    g.add(at(box(8, 0.2, 5, 0x3d2a26), 0, -0.1, 0));
    for (let i = 0; i < 6; i++) g.add(at(box(8, 0.01, 0.03, 0x2a1d19), 0, 0.005, -2 + i * 0.8));
    const cuffs = new THREE.Group(); g.add(cuffs);
    const iron = mat(0x2f3555, { metalness: 0.55, roughness: 0.45 });
    for (const x of [-0.75, 0.75]) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.11, 10, 28), iron); c.rotation.x = Math.PI / 2; c.position.set(x, 0.12, 0); cuffs.add(c); }
    cuffs.add(at(box(0.9, 0.16, 0.24, 0x2f3555, { metalness: 0.55, roughness: 0.45 }), 0, 0.14, 0));
    const bolts = [];
    for (const x of [-0.25, 0.25]) { const b = new THREE.Group(); b.position.set(x, 0.24, 0); cuffs.add(b); const head = cyl(0.09, 0.09, 0.08, 0x4b5177, 6, { metalness: 0.6, roughness: 0.4 }); b.add(head); const rustD = at(new THREE.Mesh(new THREE.CircleGeometry(0.1, 16), new THREE.MeshStandardMaterial({ color: 0x8a4a26, transparent: true, opacity: 0, roughness: 1 })), 0, 0.045, 0); rustD.rotation.x = -Math.PI / 2; b.add(rustD); bolts.push({ b, head, rustD }); }
    const bowl = new THREE.Group(); bowl.position.set(0, 1.1, 0.0); g.add(bowl);
    bowl.add(new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat(0x7a2e22, { side: THREE.DoubleSide })));
    const soup = at(new THREE.Mesh(new THREE.CircleGeometry(0.39, 24), mat(0xb7864a)), 0, -0.06, 0); soup.rotation.x = -Math.PI / 2; bowl.add(soup);
    const drops = []; for (let i = 0; i < 6; i++) { const d = sph(0.035, 0xc99a5a, { emissive: 0x3a2410, emissiveIntensity: 0.3 }); g.add(d); drops.push(d); }
    const steam = []; for (let i = 0; i < 8; i++) { const st = glowSprite(0xffffff, 0.3, 0); st.material.blending = THREE.NormalBlending; g.add(st); steam.push(st); }
    s.upd = (t, L) => {
      const showBowl = !!(L && L.bowl); bowl.visible = showBowl;
      bowl.rotation.z = showBowl ? lerp(0, 0.45, ease(L.lt / 0.8)) : 0; bowl.position.x = -0.25;
      drops.forEach((d, i) => { const k = ((t * 0.9 + i / drops.length) % 1); d.visible = showBowl && L.lt > 0.6; d.position.set(-0.25 + 0.0, 0.95 - k * 0.75, 0); d.scale.setScalar(k > 0.92 ? 1.8 : 1); });
      steam.forEach((st, i) => { const k = ((t * 0.3 + i / steam.length) % 1); st.visible = showBowl; st.position.set(-0.25 + Math.sin(i + k * 4) * 0.15, 1.15 + k * 1.2, 0); const z = 0.2 + k * 0.6; st.scale.set(z, z, 1); st.material.opacity = 0.18 * Math.sin(Math.PI * k); });
      const rustU = L && L.rust != null ? clamp(L.rust) : 0;
      bolts.forEach((bb) => { bb.rustD.material.opacity = rustU; bb.head.material = rustU > 0.6 ? mat(0x6a3a22, { roughness: 1 }) : bb.head.material; bb.head.scale.setScalar(1 - rustU * 0.25); });
      if (L && L.drop != null) { const u = clamp((L.lt - L.drop) / 0.35); cuffs.position.y = lerp(1.6, 0, u * u); cuffs.rotation.z = (1 - u) * 0.4; } else { cuffs.position.y = 0; cuffs.rotation.z = 0; }
    };
  });

  // J. Planine u snegu
  set("planine", 0xa7b3c9, 12, 80, (g, s) => {
    g.add(new THREE.HemisphereLight(0xe8eeff, 0x8088a0, 1.2)); const d = new THREE.DirectionalLight(0xfff0e0, 0.8); d.position.set(-10, 10, 5); g.add(d);
    g.add(at(box(200, 0.1, 200, 0xe9eef6), 0, -0.05, 0));
    const r = rng(61);
    for (let i = 0; i < 26; i++) { const h = 8 + r() * 14; const mnt = new THREE.Mesh(new THREE.ConeGeometry(6 + r() * 8, h, 6), mat(r() > 0.5 ? 0x6a7590 : 0x58627a, { flat: true })); mnt.position.set((r() - 0.5) * 120, h / 2 - 0.5, -20 - r() * 60); g.add(mnt); const cap2 = new THREE.Mesh(new THREE.ConeGeometry(2.3, h * 0.28, 6), mat(0xf6f8fc, { flat: true })); cap2.position.set(mnt.position.x, h - h * 0.14 - 0.5, mnt.position.z); g.add(cap2); }
    for (let i = 0; i < 160; i++) { const tr = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.8 + r(), 6), mat(0x2f4a40, { flat: true })); tr.position.set((r() - 0.5) * 60, 0.9, -r() * 40 + 8); g.add(tr); }
    const m = man("prisoner"); m.position.set(0, 0, 0); m.scale.setScalar(0.8); g.add(m);
    const farm = new THREE.Group(); farm.position.set(4, 0, -6); g.add(farm); farm.add(at(box(3, 2, 2.5, 0x6b4a33), 0, 1, 0)); const fr = box(3.6, 0.25, 3, 0xf4f7fb); fr.position.y = 2.15; farm.add(fr);
    const lantern = at(cyl(0.18, 0.18, 0.36, 0xc0392b, 10, { emissive: 0xc0392b, emissiveIntensity: 0.6 }), 2.2, 1.6, -4.2); g.add(lantern);
    const snow = particles(900, 62, [40, 16, 40], 0xffffff, 0.1); g.add(snow);
    s.upd = (t, L) => {
      snow.userData.step(t, 1.4, 0.7); farm.visible = !!(L && L.farm); lantern.visible = !!(L && L.farm);
      if (L && L.farm) { const u = clamp((L.lt - 1.0) / 0.5); lantern.position.y = lerp(1.6, 0.18, u * u); lantern.rotation.z = u * 1.4; }
      m.position.set(L && L.farm ? 1.2 : lerp(-2, 2, clamp(L.lt / L.dur)), 0, L && L.farm ? -3 : 0); m.rotation.y = Math.PI / 2; if (L && L.farm) breathe(m, t); else walkPose(m, t, 5);
    };
  });

  // K. Tunel (presek)
  set("tunel", 0x1c2a55, 6, 30, (g, s) => {
    warmLights(g, 0.9, 0.7);
    const dirt = box(14, 4, 2, 0x4a3220); dirt.position.set(0, -2, 0); g.add(dirt);
    const r = rng(71); for (let i = 0; i < 60; i++) g.add(at(box(0.08 + r() * 0.1, 0.05, 0.02, 0x2e1f14), (r() - 0.5) * 13, -r() * 3.8, 1.01));
    const floor = box(6, 0.18, 2.1, 0x8a5a3c); floor.position.set(-3, 0.09, 0); g.add(floor);
    for (let i = 0; i < 8; i++) g.add(at(box(0.02, 0.19, 2.12, 0x5a3a2a), -5.8 + i * 0.75, 0.09, 0));
    const cellW = box(0.3, 3, 2, 0x3e5a52); cellW.position.set(-0.15, 1.5, 0); g.add(cellW);
    g.add(at(box(6, 3, 0.1, 0x35504a), -3, 1.5, -1));
    const yard = box(8, 0.1, 2.1, 0xe9eef6); yard.position.set(4, 0.05, 0); g.add(yard);
    const sky = box(8, 4, 0.1, 0x1c2a55, { emissive: 0x1c2a55, emissiveIntensity: 0.5 }); sky.position.set(4, 2, -1); g.add(sky);
    const tunnelM = new THREE.MeshBasicMaterial({ color: 0x150d08 });
    const tunnel = new THREE.Mesh(new THREE.BoxGeometry(1, 0.8, 0.04), tunnelM); g.add(tunnel);
    const m = man("prisoner"); m.scale.setScalar(0.8); g.add(m);
    const clods = []; for (let i = 0; i < 12; i++) { const c = box(0.08, 0.08, 0.08, 0x6a4a30); g.add(c); clods.push(c); }
    s.upd = (t, L) => {
      const u = clamp(L.lt / L.dur);
      const len = lerp(1.2, 5.8, ease(u)); tunnel.scale.x = len; tunnel.position.set(-1.8 + len / 2 - 0.6, -0.7, 1.02);
      m.position.set(-2.4 + len - 0.4, -0.95, 1.15); m.rotation.set(0, Math.PI / 2, -1.1); const p = m.userData; p.arms.forEach((a, i) => { a.sh.rotation.x = -2.2 + Math.sin(t * 8 + i * 2) * 0.5; });
      clods.forEach((c, i) => { const k = ((t * 1.6 + i / clods.length) % 1); c.position.set(m.position.x - 0.3 - k * 0.8, -0.85 + Math.sin(k * Math.PI) * 0.5, 1.2); });
    };
  });

  // L. Klupa u parku, noc, sneg
  set("klupa", 0x18213f, 6, 30, (g, s) => {
    nightLights(g, 0x9fb2ff, 0.5, 0x3a4a80, 0.8);
    g.add(at(box(40, 0.1, 40, 0x3a4871), 0, -0.05, 0));
    const post = new THREE.Group(); post.position.set(1.8, 0, -0.6); g.add(post);
    post.add(at(cyl(0.06, 0.08, 3.2, 0x1a1a22, 8), 0, 1.6, 0)); const lampB = at(box(0.35, 0.45, 0.35, 0xffe0a0, { emissive: 0xffc870, emissiveIntensity: 2 }), 0, 3.3, 0); post.add(lampB);
    post.add(at(glowSprite(0xffcf7a, 4.5, 0.75), 0, 3.3, 0));
    const pl = new THREE.PointLight(0xffc070, 9, 9, 1.4); pl.position.set(1.8, 3.1, -0.4); g.add(pl);
    const pool = new THREE.Mesh(new THREE.CircleGeometry(2.6, 32), new THREE.MeshBasicMaterial({ color: 0xffc070, transparent: true, opacity: 0.18, depthWrite: false })); pool.rotation.x = -Math.PI / 2; pool.position.set(1.2, 0.01, -0.2); g.add(pool);
    const bench = new THREE.Group(); g.add(bench);
    bench.add(at(box(2.4, 0.08, 0.6, 0x6b4632), 0, 0.48, 0)); bench.add(at(box(2.4, 0.5, 0.06, 0x6b4632), 0, 0.8, -0.3));
    for (const x of [-1.05, 1.05]) bench.add(at(box(0.08, 0.48, 0.55, 0x1a1a22), x, 0.24, 0));
    const r = rng(81);
    for (let i = 0; i < 26; i++) { const tr = new THREE.Group(); tr.position.set((r() - 0.5) * 30, 0, -4 - r() * 18); g.add(tr); tr.add(at(cyl(0.08, 0.14, 3, 0x14141c, 6), 0, 1.5, 0)); for (let k = 0; k < 4; k++) { const br = cyl(0.02, 0.05, 1.4, 0x14141c, 5); br.position.set(0, 2.4 + k * 0.2, 0); br.rotation.z = (k % 2 ? 1 : -1) * (0.6 + r() * 0.4); br.rotation.y = r() * 3; tr.add(br); } }
    for (let i = 0; i < 14; i++) { const p = new THREE.Mesh(new THREE.CircleGeometry(0.5 + r(), 12), mat(0xe9eef6)); p.rotation.x = -Math.PI / 2; p.position.set((r() - 0.5) * 14, 0.012, -r() * 10); g.add(p); }
    const hero = man("fugitive"); sitPose(hero); hero.position.set(-0.45, 0, 0.05); g.add(hero);
    const cop = man("police"); g.add(cop);
    const snow = particles(900, 82, [20, 12, 20], 0xffffff, 0.06); g.add(snow);
    s.upd = (t, L) => {
      snow.userData.step(t, 0.7, 0.4); breathe(hero, t);
      const headDown = L && L.headDown ? ease(clamp(L.lt / 1.2)) : 0; hero.userData.head.rotation.x = headDown * 0.5;
      const mode = (L && L.cop) || "none";
      cop.visible = mode !== "none";
      if (mode === "walk") { const u = clamp(L.lt / (L.dur * 0.75)); cop.position.set(lerp(5, 0.55, u), 0, lerp(1.2, 0.05, u)); cop.rotation.y = -Math.PI / 2 * (1 - u); walkPose(cop, t, 5); if (u >= 1) { sitPose(cop); cop.rotation.y = 0; } }
      if (mode === "sit") { cop.position.set(0.55, 0, 0.05); cop.rotation.y = 0; sitPose(cop); breathe(cop, t + 2); if (L.offer) { const u = ease(clamp((L.lt - 0.4) / 0.9)); cop.userData.arms[0].sh.rotation.set(-0.5 - u * 0.9, 0, -u * 0.9); cop.userData.head.rotation.y = -0.6 * u; } }
    };
  });

  // M. Zid sa crtama (broj bekstava)
  set("crte", 0x1e1512, 2, 10, (g, s) => {
    warmLights(g, 0.9, 0.65);
    g.add(at(box(8, 5, 0.1, 0x4a4547), 0, 0, -0.05));
    const r = rng(91); for (let i = 0; i < 40; i++) g.add(at(box(0.4 + r() * 0.6, 0.01, 0.02, 0x3d393a), (r() - 0.5) * 7, (r() - 0.5) * 4.5, 0.005).rotateZ((r() - 0.5) * 0.3));
    const marks = [];
    for (let i = 0; i < 4; i++) { const mk = box(0.09, 1.3, 0.03, 0xe8dcc6); mk.position.set(-0.9 + i * 0.6, 0, 0.03); mk.rotation.z = (r() - 0.5) * 0.12; mk.scale.y = 0.001; g.add(mk); marks.push(mk); }
    s.upd = (t, L) => { marks.forEach((mk, i) => { const st = L.marks ? L.marks[i] : 99; mk.scale.y = Math.max(0.001, ease(clamp((L.lt - st) / 0.22))); mk.visible = L.lt >= st; }); };
  });

  // ---------- KADROVI ----------
  // [pocetak, kraj, set, kamera od [poz, cilj], kamera do [poz, cilj], fov, lokalni parametri]
  const V = (x, y, z) => [x, y, z];
  const SH = window.SHIRATORI_SHOTS = [
    [0.0, 3.3, "zvezdaNoc", [V(0, 34, 46), V(0, 0, 0)], [V(0, 26, 34), V(0, 0, 2)], 40, {}],
    [3.3, 4.9, "krov", [V(0, 2.2, 4.2), V(0, 0.2, 0)], [V(0, 1.9, 3.6), V(0, 0.6, 0)], 42, { burst: 0.15 }],
    [4.9, 7.66, "zvezdaSneg", [V(-30, 6, 30), V(0, 2, 0)], [V(-24, 5, 24), V(0, 2.5, 0)], 40, {}],
    [7.66, 9.9, "hodnik", [V(0, 1.6, 4.5), V(0, 1.5, -20)], [V(0, 1.6, 3.2), V(0, 1.5, -20)], 48, { guardFrom: -14, guardTo: -9 }],
    [9.9, 12.0, "celijaAbashiri", [V(1.2, 1.7, 3.2), V(-0.4, 1.2, 0)], [V(0.8, 1.65, 2.5), V(-0.4, 1.35, 0)], 40, {}],
    [12.0, 14.64, "cigareta", [V(0, 0.4, 5.2), V(0, 0.3, 0)], [V(0, 0.4, 4.4), V(0, 0.35, 0)], 38, {}],
    [14.64, 16.48, "gradNoc", [V(0, 14, 10), V(0, 0, -20)], [V(0, 10, 4), V(0, 0, -22)], 44, {}],
    [16.48, 19.02, "celijaAomori", [V(1.9, 2.0, 3.6), V(-0.3, 1.1, -0.2)], [V(1.5, 1.9, 3.0), V(-0.35, 1.2, -0.2)], 44, {}],
    [19.02, 21.82, "celijaAomori", [V(0.9, 1.75, 1.3), V(-0.4, 1.6, 0.2)], [V(0.65, 1.75, 1.0), V(-0.4, 1.62, 0.2)], 38, {}],
    [21.82, 24.24, "hodnik", [V(0.6, 0.35, 0.5), V(0, 0.4, -6)], [V(0.5, 0.35, 0.0), V(0, 0.45, -6)], 46, { guardFrom: -9, guardTo: -1.2 }],
    [24.24, 27.8, "hodnik", [V(0, 1.6, 3.5), V(0, 1.6, -20)], [V(0, 1.6, 0.8), V(0, 1.6, -20)], 48, { empty: true, dim: true }],
    [27.8, 31.78, "vrata", [V(0, -0.1, 3.0), V(0, -0.1, 0)], [V(0, -0.05, 2.4), V(0, -0.05, 0)], 40, { open: 2.8 }],
    [31.78, 33.42, "gradZora", [V(0, 6, 4), V(0, 0, -16)], [V(0, 5, 0), V(0, 0, -18)], 46, { runner: true, noPeople: true }],
    [33.42, 35.48, "lisice", [V(0, 2.4, 2.4), V(0, 0, 0)], [V(0, 2.0, 2.0), V(0, 0, 0)], 40, { drop: 0.25 }],
    [35.48, 37.26, "zidKisa", [V(-12, 5, 20), V(0, 2.5, -2)], [V(-10, 4.6, 17), V(0, 2.6, -2)], 40, { noMan: true }],
    [37.26, 40.66, "celijaAkita", [V(0.0, 1.4, 4.2), V(0, 1.6, -0.5)], [V(0.0, 1.4, 3.4), V(0, 1.8, -0.5)], 50, {}],
    [40.66, 44.04, "celijaAkita", [V(0.2, 1.6, 2.8), V(0.25, 3.5, -1.3)], [V(0.2, 1.6, 2.6), V(0.3, 6.9, -1.3)], 50, {}],
    [44.04, 49.78, "celijaAkita", [V(0.9, 2.2, 2.6), V(-0.8, 2.6, -0.8)], [V(0.8, 4.9, 2.4), V(-0.8, 5.0, -0.8)], 52, { climb: 5.7 }],
    [49.78, 52.72, "celijaAkita", [V(0.3, 6.95, 0.0), V(0.3, 6.95, -1.3)], [V(0.3, 6.95, -0.35), V(0.3, 6.95, -1.3)], 42, { saw: true }],
    [52.72, 55.68, "zidKisa", [V(-6, 5, 12), V(0, 3, -2)], [V(-5, 4.6, 10), V(0, 3.2, -2)], 42, { flash: 2.52 }],
    [55.68, 58.24, "zidKisa", [V(2, 6, 8), V(0, 4, -4)], [V(1, 5.5, 7), V(1, 4.2, -4)], 42, { walk: true }],
    [58.24, 59.52, "planine", [V(0, 14, 20), V(0, 4, -30)], [V(0, 12, 10), V(0, 4, -40)], 44, { noMan: true }],
    [59.52, 61.92, "zvezdaSneg", [V(26, 18, 26), V(0, 1, 0)], [V(21, 15, 21), V(0, 1, 0)], 40, {}],
    [61.92, 65.54, "zvezdaSneg", [V(0, 44, 0.1), V(0, 0, 0)], [V(0, 34, 0.1), V(0, 0, 0)], 45, { spin: true }],
    [65.54, 67.54, "lisice", [V(0, 1.6, 2.2), V(0, 0.1, 0)], [V(0, 1.3, 1.8), V(0, 0.15, 0)], 38, {}],
    [67.54, 71.22, "lisice", [V(0, 1.4, 2.6), V(0, 0.6, 0)], [V(0, 1.3, 2.1), V(0, 0.55, 0)], 40, { bowl: true }],
    [71.22, 75.3, "lisice", [V(0, 1.0, 1.1), V(0, 0.2, 0)], [V(0, 0.8, 0.8), V(0, 0.22, 0)], 36, { rustFrom: 0, rustTo: 1 }],
    [75.3, 78.72, "zvezdaNoc", [V(-20, 16, 26), V(0, 0, 0)], [V(-16, 13, 21), V(0, 0, 0)], 40, { blackout: 77.6 }],
    [78.72, 81.32, "celijaAbashiri", [V(1.1, 1.8, 3.0), V(-0.4, 1.25, 0)], [V(0.8, 1.7, 2.4), V(-0.4, 1.3, 0)], 42, { twist: true }],
    [81.32, 84.36, "krov", [V(1.8, 2.6, 3.6), V(0, 0.2, 0)], [V(1.4, 2.3, 3.0), V(0, 0.4, 0)], 42, { burst: 0.4 }],
    [84.36, 86.92, "celijaAbashiri", [V(0.8, 1.8, 2.0), V(-0.1, 0.1, 0.3)], [V(0.6, 1.5, 1.6), V(-0.1, 0.05, 0.35)], 40, { empty: true }],
    [86.92, 88.78, "planine", [V(-6, 3, 9), V(0, 1, 0)], [V(-5, 2.6, 7.5), V(0, 1, 0)], 42, {}],
    [88.78, 92.18, "planine", [V(-3, 2.2, 5), V(2, 1, -4)], [V(-2.4, 2, 4), V(2, 1, -4)], 42, { farm: true }],
    [92.18, 94.82, "celijaSapporo", [V(1.25, 1.0, 1.1), V(-0.2, 3.3, -0.6)], [V(1.2, 1.0, 0.9), V(-0.2, 3.5, -0.8)], 62, {}],
    [94.82, 96.48, "celijaSapporo", [V(1.2, 2.3, 2.6), V(-0.3, 0.3, -0.2)], [V(1.0, 2.0, 2.2), V(-0.3, 0.2, -0.2)], 46, {}],
    [96.48, 98.74, "tunel", [V(0.2, -0.1, 5.6), V(0.4, -0.6, 0)], [V(0.8, -0.2, 4.8), V(1.0, -0.65, 0)], 42, {}],
    [98.74, 100.58, "crte", [V(0, 0, 3.2), V(0, 0, 0)], [V(0, 0, 2.7), V(0, 0, 0)], 40, { marks: [0.0, 0.18, 0.36, 0.6] }],
    [100.58, 104.12, "klupa", [V(0, 2.6, 9), V(0.5, 1, 0)], [V(0, 2.3, 7.6), V(0.5, 1, 0)], 40, {}],
    [104.12, 106.94, "klupa", [V(-0.5, 1.6, 5.2), V(0.6, 0.9, 0)], [V(-0.4, 1.5, 4.5), V(0.5, 0.9, 0)], 40, { cop: "walk" }],
    [106.94, 109.12, "klupa", [V(2.8, 1.3, 2.6), V(0.1, 0.95, 0)], [V(2.4, 1.25, 2.2), V(0.1, 0.95, 0)], 40, { cop: "sit" }],
    [109.12, 112.88, "cigareta", [V(0, 0.3, 5.0), V(0, 0.3, 0)], [V(0, 0.35, 4.2), V(0, 0.35, 0)], 38, { offer: 0.2 }],
    [112.88, 116.22, "klupa", [V(-1.3, 1.6, 1.7), V(-0.45, 1.5, 0.05)], [V(-1.1, 1.58, 1.35), V(-0.45, 1.52, 0.05)], 38, { cop: "sit" }],
    [116.22, 120.42, "klupa", [V(0, 3.2, 10), V(0.4, 1, 0)], [V(0, 3.6, 12), V(0.4, 1, 0)], 40, { cop: "sit", headDown: true }],
    [120.42, 122.2, "zvezdaNoc", [V(0, 30, 40), V(0, 0, 0)], [V(0, 33, 44), V(0, 0, 0)], 40, {}],
    [122.2, 125.6, "cigareta", [V(0, 0.4, 4.4), V(0, 0.35, 0)], [V(0, 0.45, 3.7), V(0, 0.4, 0)], 38, {}],
  ];

  function shotAt(t) { for (let i = 0; i < SH.length; i++) if (t >= SH[i][0] && t < SH[i][1]) return SH[i]; return SH[SH.length - 1]; }
  let current = null;
  function render(t) {
    const sh = shotAt(t); const [s0, s1, name, from, to, fov, prm] = sh;
    const S = SETS[name];
    if (current !== S) { Object.values(SETS).forEach((x) => (x.g.visible = false)); S.g.visible = true; current = S; }
    scene.background = S.bg; scene.fog = new THREE.Fog(S.bg, S.fog[0], S.fog[1]);
    const lt = t - s0, dur = s1 - s0, u = ease(lt / dur);
    const L = Object.assign({ lt, dur, t }, prm);
    if (prm.rustFrom != null) L.rust = lerp(prm.rustFrom, prm.rustTo, clamp(lt / dur));
    if (prm.blackout != null) L.blackout = prm.blackout; // apsolutno vreme
    S.upd(name === "zvezdaNoc" ? t : t, L);
    camera.fov = fov; camera.updateProjectionMatrix();
    const p = from[0].map((v, i) => lerp(v, to[0][i], u)); const c = from[1].map((v, i) => lerp(v, to[1][i], u));
    if (prm.spin) { const a = lt * 0.18; const r = Math.hypot(p[0], p[2]); p[0] = Math.sin(a) * Math.max(r, 0.1); p[2] = Math.cos(a) * Math.max(r, 0.1); camera.up.set(Math.sin(a + Math.PI), 0, Math.cos(a + Math.PI)); } else camera.up.set(0, 1, 0);
    camera.position.set(p[0], p[1], p[2]); camera.lookAt(c[0], c[1], c[2]);
    if (name === "zvezdaNoc" && prm.blackout) { /* handled in upd */ }
    renderer.render(scene, camera);
  }
  // zvezdaNoc upd ocekuje apsolutno t za blackout
  const zn = SETS.zvezdaNoc; const znUpd = zn.upd; zn.upd = (t, L) => znUpd(t, L && L.blackout ? { blackout: L.blackout } : null);

  window.__svetRender = render;
  window.addEventListener("hf-seek", (e) => { if (e && e.detail && typeof e.detail.time === "number") render(e.detail.time); });
  render(0);
})();
