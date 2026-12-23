// Mapa Srbije: satelitske pločice + okruzi + brendovi. Sve je funkcija vremena t (bez satova).
(function () {
  const D = window.__DATA, G = D.G, B = D.B;
  const cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const W = 1080, Hh = 1920, AS = Hh / W;
  const clamp01 = (x) => Math.min(1, Math.max(0, x));
  const ease = (x) => { x = clamp01(x); return x * x * x * (x * (6 * x - 15) + 10); };
  const backOut = (x) => { x = clamp01(x); const c1 = 2.2, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const tiles = {}; let over = null;
  const load = (src) => new Promise((res, rej) => { const im = new Image(); im.onload = () => (im.decode ? im.decode().then(() => res(im), () => res(im)) : res(im)); im.onerror = () => rej(new Error("slika " + src)); im.src = src; });
  // putanje okruga i granice
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const DP = {}, DC = {};
  for (const k in G.districts) { DP[k] = path(G.districts[k]); let sy = 0, n = 0; for (const r of G.districts[k]) for (const q of r) { sy += q[1]; n++; } DC[k] = sy / n; }
  const CP = path(G.country);
  let minY = 1e9, maxY = -1e9, minX = 1e9, maxX = -1e9; for (const r of G.country) for (const q of r) { minY = Math.min(minY, q[1]); maxY = Math.max(maxY, q[1]); minX = Math.min(minX, q[0]); maxX = Math.max(maxX, q[0]); }
  const FVH = Math.max((maxY - minY) / D.FIT, (maxX - minX) * 1.08 * AS), FVW = FVH / AS; const FULL = [(minX + maxX) / 2, (maxY - minY) / D.FIT >= (maxX - minX) * 1.08 * AS ? minY - 0.17 * FVH + FVH / 2 : (minY + maxY) / 2 - 0.03 * FVH];
  const visitT = {}; const visitE = {};
  for (const b of B) if (b.district) { if (visitT[b.district] == null) visitT[b.district] = b.t; visitE[b.district] = b.t + D.SLOT; }
  // kamera: ključne tačke [t, cx, cy, vw]
  const HC = D.HC || [B[0].px[0], B[0].px[1] + 60], HV = D.HV || 760;
  const K = [[0, FULL[0], FULL[1], FVW * 1.06], [D.T_ZOOM - 0.05, FULL[0], FULL[1], FVW * 0.95], [D.T_ZOOM + 0.75, HC[0], HC[1], HV], [D.T_OUT, HC[0], HC[1], HV * 0.86], [D.T_FULL, FULL[0], FULL[1], FVW * 1.04], [D.T_INTRO - 0.5, FULL[0], FULL[1] - 0.03 * FVH, FVW * 0.97]];
  for (const b of B.slice(D.NH || 1)) { const X = b.px[0] + b.off[0] * 0.45, Y = b.px[1] + b.off[1] * 0.45 + 120; K.push([b.t + 0.12, X, Y, b.view]); K.push([b.t + D.SLOT - 0.34, X, Y, b.view * 0.94]); }
  K.push([D.T_END + 0.25, K[K.length - 1][1], K[K.length - 1][2], K[K.length - 1][3]]);
  K.push([D.T_END + 1.6, FULL[0], FULL[1], FVW * 1.02]); K.push([D.DUR, FULL[0], FULL[1], FVW * 0.98]);
  function cam(t) {
    if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) {
      const a = K[i], b = K[i + 1];
      if (t <= b[0]) { const u = ease((t - a[0]) / (b[0] - a[0])); return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; }
    }
    return K[K.length - 1].slice(1);
  }
  const logoEl = B.map((b, i) => document.getElementById("L" + i));
  function draw(t) {
    const [cx, cy, vw] = cam(t); const vh = vw * AS, s = W / vw, x0 = cx - vw / 2, y0 = cy - vh / 2;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#13202c"; ctx.fillRect(0, 0, W, Hh);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    if (vw > 2400) { const cs = Math.max(W / over.width, Hh / over.height) * 1.08; ctx.save(); ctx.filter = "blur(26px) brightness(0.45)";
      ctx.drawImage(over, (W - over.width * cs) / 2, (Hh - over.height * cs) / 2, over.width * cs, over.height * cs); ctx.restore(); }
    if (vw > 5000) { ctx.setTransform(s * 4, 0, 0, s * 4, -x0 * s, -y0 * s); ctx.drawImage(window.__overF, 0, 0); ctx.setTransform(1, 0, 0, 1, 0, 0); }
    else {
      ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s);
      const T = G.T, c0 = Math.floor(x0 / T), c1 = Math.floor((x0 + vw) / T), r0 = Math.floor(y0 / T), r1 = Math.floor((y0 + vh) / T);
      for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) { const im = tiles[r + "_" + c]; if (im) ctx.drawImage(im, c * T, r * T, im.width / G.F + 0.8, im.height / G.F + 0.8); }
    }
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s);
    // uvodni crveni talas preko okruga, od severa ka jugu
    for (const k in DP) {
      const yn = (DC[k] - minY) / (maxY - minY), st = D.T_WAVE + yn * 0.9; const a = Math.max(0, Math.sin(Math.PI * clamp01((t - st) / 0.55))) * 0.5;
      if (a > 0.003) { ctx.fillStyle = `rgba(200,30,40,${a})`; ctx.fill(DP[k]); }
      const v = visitT[k], ve = visitE[k]; if (v != null && t > v) { const on = ease((t - v) / 0.3), off = t > ve ? ease((t - ve) / 0.4) : 0; const a2 = on * (0.26 - 0.18 * off); ctx.fillStyle = `rgba(245,246,240,${a2})`; ctx.fill(DP[k]); }
    }
    ctx.lineJoin = "round";
    ctx.strokeStyle = "rgba(255,255,255,0.55)"; ctx.lineWidth = 1.7 / s; for (const k in DP) ctx.stroke(DP[k]);
    ctx.strokeStyle = "rgba(0,0,0,0.35)"; ctx.lineWidth = 9 / s; ctx.stroke(CP);
    ctx.strokeStyle = "rgba(255,255,255,0.95)"; ctx.lineWidth = 3.6 / s; ctx.stroke(CP);
    // tačke gradova i talas
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    for (const b of B) {
      if (t < b.t) continue; const X = (b.px[0] - x0) * s, Y = (b.px[1] - y0) * s; const d = t - b.t;
      if (d < 0.8) { const u = d / 0.8; ctx.beginPath(); ctx.arc(X, Y, 30 + 230 * ease(u), 0, 7); ctx.strokeStyle = `rgba(255,214,40,${0.95 * (1 - u)})`; ctx.lineWidth = 5; ctx.stroke(); ctx.fillStyle = `rgba(255,214,40,${0.14 * (1 - u)})`; ctx.fill(); }
      const r = Math.max(3.5, Math.min(9, 7 * Math.sqrt(D.VBASE / vw)));
      ctx.beginPath(); ctx.arc(X, Y, r, 0, 7); ctx.fillStyle = "#ffd21f"; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = "#fff"; ctx.stroke();
    }
    // logotipi prate mapu
    for (let i = 0; i < B.length; i++) {
      const b = B[i], el = logoEl[i]; if (t < b.t) { el.style.opacity = "0"; continue; }
      const X = (b.px[0] + b.off[0] - x0) * s, Y = (b.px[1] + b.off[1] - y0) * s; const pop = backOut((t - b.t) / 0.38);
      const sc = Math.pow(D.VBASE / vw, 0.72) * b.sz * pop;
      el.style.opacity = String(clamp01((t - b.t) / 0.08)); el.style.transform = `translate(${X.toFixed(2)}px, ${Y.toFixed(2)}px) scale(${sc.toFixed(4)})`;
    }
  }
  async function build() {
    await document.fonts.ready;
    over = await load("assets/tiles/over.jpg"); { const oc = document.createElement("canvas"); oc.width = over.width; oc.height = over.height; const o = oc.getContext("2d"); o.drawImage(over, 0, 0);
      o.globalCompositeOperation = "destination-in"; const f = 0.07; for (const [x0, y0, x1, y1] of [[0, 0, oc.width * f, 0], [oc.width, 0, oc.width * (1 - f), 0], [0, 0, 0, oc.height * f], [0, oc.height, 0, oc.height * (1 - f)]]) {
        const g = o.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,1)"); o.fillStyle = g; o.fillRect(0, 0, oc.width, oc.height); } window.__overF = oc; }
    await Promise.all(G.tiles.map(([r, c]) => load(`assets/tiles/t_${r}_${c}.jpg`).then((im) => { tiles[r + "_" + c] = im; })));
    window.__mapDraw = draw; draw(0);
  }
  build().then(() => window.__mapResolve(), (e) => { console.error(e); window.__mapReject(e); });
})();
