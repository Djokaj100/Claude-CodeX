// Kamera nad satelitskom mapom (3 nivoa slika) + polaroidi i natpisi; sve je čista funkcija vremena t
(function () {
  const D = window.__DATA, W = D.W || 1920, Hh = D.H || 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * x * (x * (6 * x - 15) + 10); };
  const back = (x) => { x = cl(x); const c1 = 2.0, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
  const IM = {}; const load = (k, s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; IM[k] = i; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const CP = path(D.GEO.country), RP = Object.values(D.GEO.countries).map(path), PP = path([D.POLY]);
  function cam(t) {
    const K = D.CAM; if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) { const a = K[i], b = K[i + 1]; if (t <= b[0]) { const u = sm((t - a[0]) / (b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; } }
    return K[K.length - 1].slice(1);
  }
  const lay = (im, g, a) => { if (a <= 0.003) return; ctx.globalAlpha = a; ctx.drawImage(im, g.x, g.y, im.width * g.k, im.height * g.k); ctx.globalAlpha = 1; };
  function draw(t) {
    let [cx, cy, vw] = cam(t); vw *= 1 + 0.012 * Math.sin(t * 0.9); const s = W / vw, ve = vw * 1920 / W, x0 = cx - vw / 2, y0 = cy - (vw * Hh / W) / 2;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#0b1a2a"; ctx.fillRect(0, 0, W, Hh);
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s); ctx.imageSmoothingQuality = "high";
    lay(IM.over, D.GEO.OV, 1); lay(IM.mid, D.MID, cl((14000 - ve) / 6000)); lay(IM.reg, D.REG, cl((3200 - ve) / 1400)); lay(IM.fab, D.FAB, cl((520 - ve) / 260));
    // granice
    const bw = cl((ve - 600) / 1500); if (bw > 0) { ctx.globalAlpha = 0.85 * bw; ctx.strokeStyle = "rgba(255,255,255,.75)"; ctx.lineWidth = 2.2 / s; for (const p of RP) ctx.stroke(p);
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 3.4 / s; ctx.stroke(CP); ctx.globalAlpha = 1; }
    // obeležavanje hala
    const pa = cl((t - D.EV.slide) / 1.2) * (1 - cl((t - D.T_IN) / 0.4)) + cl((t - D.T_BACK) / 0.6) * (1 - cl((t - D.T_BACK - 2.6) / 0.6));
    if (pa > 0) { ctx.save(); ctx.globalAlpha = pa; ctx.fillStyle = "rgba(255,210,31,.16)"; ctx.fill(PP); ctx.setLineDash([12 / s, 8 / s]); ctx.lineDashOffset = -t * 30 / s;
      ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 5 / s; ctx.shadowColor = "rgba(255,210,31,.8)"; ctx.shadowBlur = 18; ctx.stroke(PP); ctx.restore(); }
    // mesto Kragujevca na velikoj mapi
    const ka = cl((ve - 1800) / 1500); const KX = (D.KG[0] - x0) * s, KY = (D.KG[1] - y0) * s;
    if (ka > 0) { const r = 10 + 4 * Math.sin(t * 5); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = ka; ctx.fillStyle = "#ffd21f"; ctx.beginPath(); ctx.arc(KX, KY, 8, 0, 7); ctx.fill();
      ctx.strokeStyle = "rgba(255,210,31,.8)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(KX, KY, r + 10 * ((t * 1.2) % 1), 0, 7); ctx.stroke(); ctx.globalAlpha = 1; }
    const lk = document.getElementById("logoK"); lk.style.opacity = (ka * cl((t - 0.3) / 0.5)).toFixed(3);
    lk.style.transform = `translate(${KX.toFixed(1)}px,${(KY - 70).toFixed(1)}px) scale(${(0.75 * back((t - 0.3) / 0.6)).toFixed(3)})`;
    // natpis fabrike
    const tg = document.getElementById("tag"); const ta = cl((t - D.EV.label) / 0.3) * (1 - cl((t - D.POL[0].t + 0.2) / 0.3)) + cl((t - D.T_BACK - 0.3) / 0.3) * (1 - cl((t - D.T_BACK - 2.6) / 0.4));
    const TX = (D.PC[0] - 8 - x0) * s, TY = (D.PC[1] - 14 - y0) * s; tg.style.opacity = ta.toFixed(3); tg.style.transform = `translate(${TX.toFixed(1)}px,${TY.toFixed(1)}px) scale(${(0.9 + 0.1 * back((t - D.EV.label) / 0.4)).toFixed(3)})`;
    // polaroidi (veličina u jedinicama mape -> rastu sa zumom)
    D.POL.forEach((p, i) => { const el = document.getElementById("P" + i); const a = cl((t - p.t) / 0.12) * (1 - cl((t - D.T_BACK - 2.4) / 0.6)) * (t > D.T_OVL + 0.3 && t < D.T_OUT - 0.1 ? 0 : 1);
      const k = p.w * s / 300 * back((t - p.t) / 0.5); const X = (p.x - x0) * s, Y = (p.y - y0) * s;
      el.style.opacity = a.toFixed(3); el.style.zIndex = String(i + 1); el.style.transform = `translate(${X.toFixed(1)}px,${Y.toFixed(1)}px) rotate(${p.r}deg) scale(${k.toFixed(4)})`; });
  }
  window.__draw = draw;
  Promise.all([load("over", "assets/over.jpg"), load("mid", "assets/mid.webp"), load("reg", "assets/reg.webp"), load("fab", "assets/fab.webp")]).then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
