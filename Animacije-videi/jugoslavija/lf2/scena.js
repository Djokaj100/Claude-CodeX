// Kamera nad satelitskom mapom (pločice + snimci fabrika) + polaroidi, natpisi i obrisi; sve je čista funkcija vremena t
(function () {
  const D = window.__DATA, W = 1920, Hh = 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * x * (x * (6 * x - 15) + 10); };
  const back = (x) => { x = cl(x); const c1 = 2.0, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const load = (s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const CP = path(D.GEO.country), RP = {}; for (const k in D.GEO.countries) RP[k] = path(D.GEO.countries[k]);
  const PPS = D.POLY.map((q) => (q.P ? path([q.P]) : null));
  let OVI = null; const LI = [];
  function cam(t) {
    const K = D.CAM; if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) { const a = K[i], b = K[i + 1]; if (t <= b[0]) { const u = sm((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; } }
    return K[K.length - 1].slice(1);
  }
  const win = (t, a, b, fi, fo) => cl((t - a) / fi) * (1 - cl((t - b) / fo));
  function draw(t) {
    if (!OVI) return;
    let [cx, cy, vw] = cam(t); vw *= 1 + 0.01 * Math.sin((t + D.T0) * 0.9); const s = W / vw, x0 = cx - vw / 2, y0 = cy - (vw * Hh / W) / 2, ve = vw;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#0b1a2a"; ctx.fillRect(0, 0, W, Hh);
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s); ctx.imageSmoothingQuality = "high";
    ctx.drawImage(OVI, D.OV.x, D.OV.y, OVI.width * D.OV.k, OVI.height * D.OV.k);
    const am = cl((16000 - ve) / 6000), ar = cl((3300 - ve) / 1400), af = cl((560 - ve) / 280);
    const vis = (x, y, w, h) => x < x0 + vw && x + w > x0 && y < y0 + vw * Hh / W && y + h > y0;
    for (const kind of ["mid", "reg", "fab"]) {
      const a = kind === "mid" ? am : kind === "reg" ? ar : af; if (a <= 0.003) continue; ctx.globalAlpha = a;
      for (const L of LI) { if (L.kind !== kind) continue; const w = L.im.width * L.k, h = L.im.height * L.k; if (vis(L.x, L.y, w, h)) ctx.drawImage(L.im, L.x, L.y, w, h); }
      ctx.globalAlpha = 1;
    }
    // granice i republika u fokusu
    const bw = cl((ve - 600) / 1500);
    for (const z of D.ZW) { const a = win(t, z.a + 0.6, z.b - 0.2, 0.6, 0.6) * bw; if (a > 0) { ctx.globalAlpha = a; ctx.fillStyle = "rgba(255,210,31,.14)"; ctx.fill(RP[z.z]); ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 4 / s; ctx.stroke(RP[z.z]); ctx.globalAlpha = 1; } }
    if (bw > 0) { ctx.globalAlpha = 0.85 * bw; ctx.strokeStyle = "rgba(255,255,255,.75)"; ctx.lineWidth = 2.2 / s; for (const k in RP) ctx.stroke(RP[k]);
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 3.4 / s; ctx.stroke(CP); ctx.globalAlpha = 1; }
    // obrisi fabrika
    D.POLY.forEach((q, i) => { let a = win(t, q.a, q.b, 0.8, 0.4); if (q.o) a *= 1 - win(t, q.o[0], q.o[1], 0.3, 0.5); a *= cl((900 - ve) / 400); if (a <= 0) return;
      ctx.save(); ctx.globalAlpha = a; ctx.setLineDash([12 / s, 8 / s]); ctx.lineDashOffset = -(t + D.T0) * 30 / s; ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 5 / s; ctx.shadowColor = "rgba(255,210,31,.8)"; ctx.shadowBlur = 18;
      if (PPS[i]) { ctx.fillStyle = "rgba(255,210,31,.16)"; ctx.fill(PPS[i]); ctx.stroke(PPS[i]); }
      else { const r = q.ring; ctx.beginPath(); ctx.arc(r[0], r[1], r[2] * (1 + 0.04 * Math.sin((t + D.T0) * 3)), 0, 7); ctx.fillStyle = "rgba(255,210,31,.12)"; ctx.fill(); ctx.stroke(); }
      ctx.restore(); });
    // tačke fabrika na velikoj mapi
    const ka = cl((ve - 1800) / 1500);
    if (ka > 0) { ctx.setTransform(1, 0, 0, 1, 0, 0);
      D.DOTS.forEach((p) => { const X = (p.x - x0) * s, Y = (p.y - y0) * s; if (X < -50 || X > W + 50 || Y < -50 || Y > Hh + 50) return;
        let act = 0; for (const q of D.ACT) if (q.n === p.n) act = Math.max(act, win(t, q.a, q.b, 0.3, 0.3));
        ctx.globalAlpha = ka; const r = 7 + 5 * act; ctx.fillStyle = act > 0.5 ? "#ff3b3b" : "#ffd21f"; ctx.beginPath(); ctx.arc(X, Y, r, 0, 7); ctx.fill();
        ctx.strokeStyle = "rgba(0,0,0,.6)"; ctx.lineWidth = 2; ctx.stroke();
        ctx.strokeStyle = "rgba(255,210,31,.75)"; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.arc(X, Y, r + 4 + 10 * (((t + D.T0) * 1.1 + p.x * 0.001) % 1), 0, 7); ctx.stroke();
        if (ve < 30000 || act > 0) { ctx.font = `800 ${act > 0.5 ? 26 : 19}px Montserrat`; ctx.lineWidth = 5; ctx.strokeStyle = "rgba(0,0,0,.75)"; ctx.fillStyle = "#fff"; ctx.textAlign = "left"; ctx.strokeText(p.n, X + r + 6, Y + 7); ctx.fillText(p.n, X + r + 6, Y + 7); }
        ctx.globalAlpha = 1; }); }
    // natpisi fabrika
    D.TAG.forEach((g) => { const el = document.getElementById(g.id); if (!el) return; const a = win(t, g.a, g.b, 0.3, 0.3); el.style.opacity = a.toFixed(3); if (a <= 0) return;
      el.style.transform = `translate(${Math.min(1250, Math.max(620, (g.x - x0) * s)).toFixed(1)}px,${Math.min(900, Math.max(200, (g.y - y0) * s)).toFixed(1)}px) scale(${(0.9 + 0.1 * back((t - g.a) / 0.4)).toFixed(3)})`; });
    // polaroidi (veličina u jedinicama mape -> rastu sa zumom)
    D.POL.forEach((p, i) => { const el = document.getElementById(p.id); if (!el) return; let a = cl((t - p.t) / 0.12) * (1 - cl((t - p.b) / 0.4)); if (p.h && t > p.h[0] && t < p.h[1]) a = 0;
      el.style.opacity = a.toFixed(3); if (a <= 0) return; const k = p.w * s / 300 * back((t - p.t) / 0.5);
      el.style.transform = `translate(${((p.x - x0) * s).toFixed(1)}px,${((p.y - y0) * s).toFixed(1)}px) rotate(${p.r}deg) scale(${k.toFixed(4)})`; });
  }
  window.__draw = draw;
  Promise.all([load("assets/over.jpg").then((i) => (OVI = i))].concat(D.LAY.map((L, i) => load(L.src).then((im) => { LI[i] = Object.assign({ im }, L); }))))
    .then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
