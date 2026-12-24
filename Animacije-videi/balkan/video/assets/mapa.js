// Mapa Balkana (1920x1080): satelitske pločice, granice, kamera kroz segmente, logotipi. Sve je funkcija vremena t.
(function () {
  const D = window.__DATA, G = D.G, B = D.B, SEG = D.SEG;
  const cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const W = 1920, Hh = 1080, AS = Hh / W;
  const clamp01 = (x) => Math.min(1, Math.max(0, x));
  const ease = (x) => { x = clamp01(x); return x * x * x * (x * (6 * x - 15) + 10); };
  const sm = (x) => { x = clamp01(x); return x * x * (3 - 2 * x); };
  const backOut = (x) => { x = clamp01(x); const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const tiles = {}; let over = null;
  const load = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => res(im); im.onerror = () => rej(new Error("slika " + src)); im.src = src; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const bbox = (rings) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const r of rings) for (const q of r) { a = Math.min(a, q[0]); b = Math.min(b, q[1]); c = Math.max(c, q[0]); d = Math.max(d, q[1]); } return [a, b, c, d]; };
  const DP = {}; for (const k in G.districts) DP[k] = path(G.districts[k]);
  const CPs = {}, CB = {}; for (const c in G.countries) { CPs[c] = path(G.countries[c]); CB[c] = bbox(G.countries[c]); }
  const ALL = path(G.country), AB = bbox(G.country);
  const ORDER = ["SVN", "HRV", "BIH", "SRB", "MNE", "MKD"];
  const FLAG = { SVN: "40,90,190", HRV: "220,30,40", BIH: "20,50,170", SRB: "200,40,50", MNE: "200,20,20", MKD: "230,60,20" };
  const fit = (b, m) => { const w = (b[2] - b[0]) * m, h = (b[3] - b[1]) * m; const vw = Math.max(w, h / AS); return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, vw]; };
  const FULL = fit(AB, 1.08);
  // kamera: ključne tačke [t, cx, cy, vw]
  const K = []; let cur = [FULL[0], FULL[1], FULL[2] * 1.05]; K.push([0, ...cur]);
  let bi = 0;
  for (const s of SEG) {
    let tgt, mv;
    if (s.kind === "hook") {
      for (const h of D.HK) { const b = B[h.bi]; K.push([h.t, ...cur]); cur = [b.px[0], b.px[1] + 120, 1500]; K.push([h.t + 0.42, ...cur]); cur = [cur[0], cur[1], cur[2] * 0.93]; K.push([h.end, ...cur]); }
      tgt = [FULL[0], FULL[1], FULL[2] * 1.0]; const last = D.HK[D.HK.length - 1].end; K.push([last, ...cur]); K.push([Math.min(s.start + s.dur, last + 2.2), ...tgt]); cur = tgt; continue;
    }
    if (s.kind === "intro") { tgt = [FULL[0], FULL[1], FULL[2] * 0.97]; mv = 0.6; }
    else if (s.kind === "zemlja") { const f = fit(CB[s.z], 1.3); tgt = [f[0] - f[2] * 0.04, f[1], f[2]]; mv = 2.6; }
    else if (s.kind === "brend") { const b = B[bi++]; const vw = b.view; tgt = [b.px[0] + b.off[0] * 0.5 - vw * 0.12, b.px[1] + b.off[1] * 0.5 + vw * AS * 0.03, vw]; mv = 1.9; }
    else { tgt = [FULL[0], FULL[1], FULL[2] * 1.02]; mv = 2.8; }
    K.push([s.start, ...cur]); K.push([s.start + mv, ...tgt]);
    const dr = s.kind === "brend" ? (bi % 2 ? 1 : -1) * tgt[2] * 0.035 : 0;
    cur = [tgt[0] + dr, tgt[1] - (s.kind === "brend" ? tgt[2] * AS * 0.018 : 0), tgt[2] * (s.kind === "outro" ? 0.97 : s.kind === "brend" ? 0.93 : 0.955)]; K.push([s.start + s.dur, ...cur]);
  }
  K.sort((a, b) => a[0] - b[0]);
  function cam(t) {
    if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) {
      const a = K[i], b = K[i + 1];
      if (t <= b[0]) {
        const span = b[0] - a[0]; if (span <= 1e-6) continue;
        const fly = span < 3.2; const u = fly ? ease((t - a[0]) / span) : sm((t - a[0]) / span);
        const dx = b[1] - a[1], dy = b[2] - a[2], dist = Math.hypot(dx, dy);
        let lv = Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u;
        if (fly) { const need = Math.log(Math.max(a[3], b[3], dist * 1.15)) - Math.log(Math.max(a[3], b[3])); lv += need * Math.sin(Math.PI * u) * 0.9; }
        return [a[1] + dx * u, a[2] + dy * u, Math.exp(lv)];
      }
    }
    return K[K.length - 1].slice(1);
  }
  function segAt(t) { let r = SEG[0]; for (const s of SEG) if (t >= s.start) r = s; return r; }
  const logoEl = B.map((b, i) => document.getElementById("L" + i)); const LW = {};
  function lw(i) { if (!LW[i]) { const c = logoEl[i].firstElementChild; LW[i] = [c.offsetWidth || 300, c.offsetHeight || 80]; } return LW[i]; }
  function draw(t) {
    let [cx, cy, vw] = cam(t);
    { const kb = 0.045 * Math.sin(t * 2 * Math.PI / 11) + 0.02 * Math.sin(t * 2 * Math.PI / 4.7 + 1.3); vw *= 1 + kb; cx += vw * 0.012 * Math.sin(t * 2 * Math.PI / 13 + 0.7); cy += vw * 0.008 * Math.cos(t * 2 * Math.PI / 17); }
    for (const b of B) { const u = (t - b.t) / 0.7; if (u > 0 && u < 1) vw *= 1 - 0.028 * Math.sin(Math.PI * u); } const vh = vw * AS, s = W / vw, x0 = cx - vw / 2, y0 = cy - vh / 2;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#13202c"; ctx.fillRect(0, 0, W, Hh);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s);
    ctx.drawImage(over, G.OV.x, G.OV.y, over.width * G.OV.k, over.height * G.OV.k);
    if (vw < 12500) {
      const ta = clamp01((12500 - vw) / 2500); ctx.globalAlpha = ta;
      const T = G.T, c0 = Math.floor(x0 / T), c1 = Math.floor((x0 + vw) / T), r0 = Math.floor(y0 / T), r1 = Math.floor((y0 + vh) / T);
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) { const im = tiles[r + "_" + c]; if (im) ctx.drawImage(im, c * T, r * T, im.width / G.F + 0.9, im.height / G.F + 0.9); }
      ctx.globalAlpha = 1;
    }
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s);
    const sg = segAt(t);
    // uvod: zemlje zasvetle redom u bojama zastave
    const I = SEG.find((x) => x.kind === "intro");
    ORDER.forEach((c, i) => {
      const st = I.start + 1.2 + i * 0.55; const a = Math.max(0, Math.sin(Math.PI * clamp01((t - st) / 0.9))) * 0.45;
      if (a > 0.003) { ctx.fillStyle = `rgba(${FLAG[c]},${a})`; ctx.fill(CPs[c]); }
    });
    // aktivna zemlja
    if (sg.z && CPs[sg.z]) {
      const zs = SEG.find((x) => x.z === sg.z); const a = sm((t - zs.start) / 0.8);
      ctx.fillStyle = `rgba(255,255,255,${0.07 * a})`; ctx.fill(CPs[sg.z]);
      const zf = SEG.find((x) => x.kind === "zemlja" && x.z === sg.z);
      if (sg === zf) { const p = Math.max(0, Math.sin(Math.PI * clamp01((t - zf.start - 0.6) / 1.6))) * 0.32; ctx.fillStyle = `rgba(${FLAG[sg.z]},${p})`; ctx.fill(CPs[sg.z]); }
    }
    // okrug trenutnog brenda
    for (const b of B) {
      if (!b.district || t < b.t - 0.2 || t > b.end + 0.6) continue;
      const a = 0.13 * sm((t - b.t + 0.2) / 0.35) * (1 - sm((t - b.end) / 0.6));
      if (a > 0.003) { ctx.fillStyle = `rgba(245,246,240,${a})`; ctx.fill(DP[b.district]); }
    }
    ctx.lineJoin = "round";
    if (vw < 9000) { ctx.strokeStyle = `rgba(255,255,255,${0.42 * (1 - sm((vw - 6000) / 3000))})`; ctx.lineWidth = 1.4 / s; for (const k in DP) ctx.stroke(DP[k]); }
    ctx.strokeStyle = "rgba(0,0,0,0.35)"; ctx.lineWidth = 8 / s; for (const c in CPs) ctx.stroke(CPs[c]);
    ctx.strokeStyle = "rgba(255,255,255,0.92)"; ctx.lineWidth = 3.2 / s; for (const c in CPs) ctx.stroke(CPs[c]);
    if (sg.z && CPs[sg.z]) { ctx.strokeStyle = "rgba(255,214,40,0.95)"; ctx.lineWidth = 4.2 / s; ctx.stroke(CPs[sg.z]); }
    // tačke i talas
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    const act = B.find((b) => t >= b.seg && t < b.end), cardOn = !!act && t > act.t - 0.1;
    const aX = act ? (act.px[0] + act.off[0] - x0) * s : -1e4, aY = act ? (act.px[1] + act.off[1] - y0) * s : -1e4;
    let aHW = 0, aHH = 0, aXs = aX, aYs = aY;
    if (act) { const ia = B.indexOf(act); const ws = lw(ia); const sca = Math.pow(D.VBASE / vw, 0.72) * act.sz; aHW = ws[0] * sca / 2; aHH = ws[1] * sca / 2;
      if (cardOn) { aYs = Math.min(aY, 390 - aHH); if (aYs + aHH > 440) aXs = Math.max(aX, 900 + aHW); aXs = Math.min(aXs, 1840 - aHW); } }
    ctx.textBaseline = "middle"; ctx.lineJoin = "round";
    for (const [nm, gx, gy, lv] of D.CITY) {
      const lim = lv === 1 ? 60000 : lv === 2 ? 13000 : 6500; let a = clamp01((lim - vw) / (lim * 0.25));
      if (a <= 0.01) continue; const X = (gx - x0) * s, Y = (gy - y0) * s;
      if (X < -100 || X > W + 100 || Y < -40 || Y > Hh + 40) continue;
      if (X < 700 && Y < 170) a *= 0; if (cardOn && X < 900 && Y > 420 && Y < 820) a *= 0; if (act && Math.abs(X + 60 - aXs) < aHW + 90 && Math.abs(Y - aYs) < aHH + 30) a = 0;
      if (Math.hypot(X - aX, Y - aY) < 220) a *= 0.1;
      if (a <= 0.01) continue;
      const fs = lv === 1 ? 34 : lv === 2 ? 30 : 27; ctx.globalAlpha = a * (lv === 1 ? 0.95 : 0.85);
      ctx.beginPath(); ctx.arc(X, Y, lv === 1 ? 6 : 5, 0, 7); ctx.fillStyle = "#fff"; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = "rgba(0,0,0,.7)"; ctx.stroke();
      ctx.font = `${lv === 1 ? 700 : 600} ${fs}px "Open Sans", sans-serif`; ctx.lineWidth = 5; ctx.strokeStyle = "rgba(0,0,0,.7)"; ctx.strokeText(nm, X + 12, Y - 1); ctx.fillStyle = "#f2f4f6"; ctx.fillText(nm, X + 12, Y - 1);
    }
    ctx.globalAlpha = 1;
    for (const b of B) {
      if (t < b.t) continue; const X = (b.px[0] - x0) * s, Y = (b.px[1] - y0) * s; const d = t - b.t;
      if (d < 0.9) { const u = d / 0.9; ctx.beginPath(); ctx.arc(X, Y, 26 + 210 * ease(u), 0, 7); ctx.strokeStyle = `rgba(255,214,40,${0.95 * (1 - u)})`; ctx.lineWidth = 5; ctx.stroke(); ctx.fillStyle = `rgba(255,214,40,${0.14 * (1 - u)})`; ctx.fill(); }
      const r = Math.max(3, Math.min(9, 7 * Math.sqrt(D.VBASE / vw)));
      ctx.beginPath(); ctx.arc(X, Y, r, 0, 7); ctx.fillStyle = "#ffd21f"; ctx.fill(); ctx.lineWidth = 2.2; ctx.strokeStyle = "#fff"; ctx.stroke();
    }
    const outro = SEG[SEG.length - 1], inOut = t >= outro.start;
    for (let i = 0; i < B.length; i++) {
      const b = B[i], el = logoEl[i]; if (t < b.t) { el.style.opacity = "0"; continue; }
      let X = (b.px[0] + b.off[0] - x0) * s, Y = (b.px[1] + b.off[1] - y0) * s; if (b === act) { const u = sm((t - act.t + 0.1) / 0.5); X += (aXs - X) * u; Y += (aYs - Y) * u; } const pop = backOut((t - b.t) / 0.55);
      const k = sm((t - b.end) / 0.6), isAct = b === act;
      let sc = Math.pow(D.VBASE / vw, 0.72) * b.sz * pop * (1 - 0.35 * k);
      let op = clamp01((t - b.t) / 0.08) * (1 - 0.6 * k);
      if (!isAct) {
        if (act && t > act.t - 0.3) op *= clamp01((Math.hypot(X - aX, Y - aY) - 230) / 160);
        if (X < 620 && Y < 170) op = 0;
        if (cardOn && X < 940 && Y > 400 && Y < 840) op = 0;
        if (X > 1240 && Y > 560 && Y < 960 && act && t > act.t) op *= 0.25;
        if (inOut) { const u = sm((t - outro.start - 0.5) / 1.0); op = Math.max(op, 0.9 * u); sc *= 1 + 0.9 * u; }
      }
      el.style.opacity = op.toFixed(3); el.style.zIndex = isAct ? "5" : "1"; el.style.transform = `translate(${X.toFixed(2)}px, ${Y.toFixed(2)}px) scale(${sc.toFixed(4)})`;
    }
  }
  async function build() {
    await document.fonts.ready;
    over = await load("assets/tiles/over.jpg"); if (over.decode) await over.decode();
    await Promise.all(G.tiles.map(([r, c]) => load(`assets/tiles/t_${r}_${c}.jpg`).then((im) => { tiles[r + "_" + c] = im; })));
    window.__mapDraw = draw; draw(0);
  }
  build().then(() => window.__mapResolve(), (e) => { console.error(e); window.__mapReject(e); });
})();
