// Granice Balkana: satelit + granice država za datum koji pokazuje brojač; sve je čista funkcija vremena t
(function () {
  const D = window.__DATA, W = 1920, Hh = 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * (3 - 2 * x); };
  const PXD = 256 * 256 / 360; // z8 piksela po stepenu dužine
  const load = (s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const COL = { os: "#2f8f5b", hb: "#f7e15a", hu: "#4fc3b0", rs: "#d0213a", vo: "#f08a7e", me: "#b48be0", yu: "#4f6fe0", gr: "#3fa9f5", kr: "#8fd0ff", bg: "#a5cf4a",
    er: "#c9e38f", ro: "#ff8f2e", al: "#9c6b4e", ndh: "#f26d9a", hr: "#f26d9a", si: "#7fd0e8", ba: "#ffd84d", mk: "#ff8a65", xk: "#b0bec5", md: "#d39be0",
    du: "#ffffff", jo: "#cfd8dc", fr: "#2e86de", ru: "#8a9a8a", de: "#8c8c8c", ft: "#d0d0d0", it: "#9e9e9e", xx: "#9e9e9e" };
  const NEU = { ru: 1, de: 1, it: 1, xx: 1, ft: 1 };
  const F = D.F.map((o) => Object.assign({}, o, { P: path(o.R), GP: o.G ? path(o.G) : null }));
  const REP = F.filter((o) => D.REP.indexOf(o.id) >= 0);
  // brojač: datum (decimalna godina) u trenutku t, iz sidara [t, godina, skok]
  function god(t) {
    const A = D.ANC; if (t <= A[0][0]) return A[0][1];
    for (let i = 0; i < A.length - 1; i++) { const a = A[i], b = A[i + 1]; if (t < b[0]) { if (b[2]) return a[1]; const g = b[0] - a[0], ts = b[3] ? a[0] : b[0] - Math.min(2.6, 0.7 * g);
      return t <= ts ? a[1] : a[1] + (b[1] - a[1]) * ((t - ts) / Math.max(1e-6, b[0] - ts)); } }
    return A[A.length - 1][1];
  }
  window.__god = god;
  function cam(t) {
    const K = D.CAM; if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) { const a = K[i], b = K[i + 1]; if (t <= b[0]) { const u = sm((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; } }
    return K[K.length - 1].slice(1);
  }
  function alpha(o, t) { let a = 0; for (const w of o.w) { const f = w[2]; const v = cl((t - w[0]) / f) * (1 - cl((t - w[1]) / f)); if (v > a) a = v; } return a; }
  const T8 = [], T9 = [];
  function draw(t) {
    if (!T8.length) return; const tt = t + D.T0;
    let [cx, cy, vw] = cam(tt); vw *= 1 + 0.006 * Math.sin(tt * 0.5); const s = W / vw, x0 = cx - vw / 2, y0 = cy - (vw * Hh / W) / 2, wdeg = vw / PXD;
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = "#0b1a2a"; ctx.fillRect(0, 0, W, Hh);
    ctx.setTransform(s, 0, 0, s, -x0 * s, -y0 * s); ctx.imageSmoothingQuality = "high";
    const vis = (x, y, w, h) => x < x0 + vw && x + w > x0 && y < y0 + vw * Hh / W && y + h > y0;
    for (const T of T8) if (vis(T.x, T.y, T.im.width, T.im.height)) ctx.drawImage(T.im, T.x, T.y);
    const a9 = cl((13 - wdeg) / 4);
    if (a9 > 0) { ctx.globalAlpha = a9; for (const T of T9) { const k = T.k; if (vis(T.x, T.y, T.im.width * k, T.im.height * k)) ctx.drawImage(T.im, T.x, T.y, T.im.width * k, T.im.height * k); } ctx.globalAlpha = 1; }
    ctx.fillStyle = "rgba(8,16,26,.22)"; ctx.fillRect(x0, y0, vw, vw * Hh / W);
    const lw = 1 / s, live = [];
    for (const o of F) { const a = alpha(o, tt); if (a > 0.004) live.push([o, a]); }
    // ispune
    for (const [o, a] of live) {
      const neu = NEU[o.L]; ctx.globalAlpha = a * (neu ? 0.28 : o.lvl === 3 ? 0.56 : 0.52); ctx.fillStyle = COL[o.L] || "#999"; ctx.fill(o.P, "evenodd");
    }
    ctx.globalAlpha = 1;
    // unutrašnje granice republika SFRJ
    const ra = alpha({ w: D.REPW }, tt);
    if (ra > 0) { ctx.save(); ctx.globalAlpha = ra * 0.55; ctx.setLineDash([7 * lw, 6 * lw]); ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.6 * lw; for (const o of REP) ctx.stroke(o.P); ctx.restore(); }
    // obrisi
    for (const [o, a] of live) {
      if (o.p) continue; ctx.globalAlpha = a * (NEU[o.L] ? 0.45 : 0.95); ctx.strokeStyle = "#fff"; ctx.lineWidth = (o.lvl === 3 ? 2.2 : 2.4) * lw;
      if (o.lvl === 3 || o.L === "xk") { ctx.setLineDash([9 * lw, 6 * lw]); ctx.stroke(o.P); ctx.setLineDash([]); } else ctx.stroke(o.P);
    }
    ctx.globalAlpha = 1;
    // žuti blesak: nova / osvojena teritorija
    for (const o of F) { if (!o.GP) continue; for (const w of o.w) { if (!w[3]) continue; const u = (tt - w[0]) / 2.4; if (u < 0 || u > 1 || tt > w[1] + 0.3) continue;
      const a = (1 - u) * (0.55 + 0.45 * Math.sin(u * 18)); ctx.save(); ctx.globalAlpha = cl(a) * 0.55; ctx.fillStyle = "#ffd21f"; ctx.fill(o.GP, "evenodd");
      ctx.globalAlpha = cl(1 - u); ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 4 * lw; ctx.shadowColor = "rgba(255,210,31,.9)"; ctx.shadowBlur = 16; ctx.stroke(o.GP); ctx.restore(); } }
    // natpisi država
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = "center"; ctx.textBaseline = "middle"; const seen = {};
    live.sort((p, q) => (q[0].p - p[0].p) || (q[0].ar - p[0].ar));
    for (const [o, a] of live) {
      if (!o.lab || !o.an || NEU[o.L] && o.L !== "ru" && o.L !== "it" && o.L !== "de") continue;
      const key = o.p ? o.L : o.lab; if (seen[key] || (o.p && seen["L" + o.L])) continue; seen[key] = 1; seen["L" + o.L] = 1;
      const X = (o.an[0] - x0) * s, Y = (o.an[1] - y0) * s; if (X < 60 || X > W - 60 || Y < 115 || Y > Hh - 140 || (X < 470 && Y < 240)) continue;
      const ap = o.ar * Math.pow(1920 / wdeg, 2) * 0.62; let fs = Math.min(40, Math.sqrt(ap) * 0.085); if (NEU[o.L]) fs = Math.min(fs, 24);
      if (fs < 15) continue; const al = a * cl((fs - 15) / 4);
      ctx.globalAlpha = al * (NEU[o.L] ? 0.6 : 1); ctx.font = `900 ${fs.toFixed(1)}px Montserrat`; ctx.lineJoin = "round"; ctx.lineWidth = Math.max(3, fs * 0.22); ctx.strokeStyle = "rgba(0,0,0,.72)"; ctx.fillStyle = "#fff";
      const tx = o.lab.split(" · "); tx.forEach((ln, i) => { const yy = Y + (i - (tx.length - 1) / 2) * fs * 1.12; const f2 = i ? fs * 0.62 : fs; if (i) ctx.font = `800 ${f2.toFixed(1)}px Montserrat`; ctx.strokeText(ln, X, yy); ctx.fillText(ln, X, yy); });
    }
    ctx.globalAlpha = 1;
    // pulsirajuće tačke
    for (const m of D.MK) { const a = cl((tt - m.a) / 0.3) * (1 - cl((tt - m.b) / 0.4)); if (a <= 0) continue; const X = (m.x - x0) * s, Y = (m.y - y0) * s;
      ctx.globalAlpha = a; ctx.fillStyle = "#ff3b3b"; ctx.beginPath(); ctx.arc(X, Y, 10, 0, 7); ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 3; ctx.stroke();
      ctx.strokeStyle = "rgba(255,59,59,.8)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X, Y, 14 + 22 * ((tt * 0.9) % 1), 0, 7); ctx.globalAlpha = a * (1 - ((tt * 0.9) % 1)); ctx.stroke();
      ctx.globalAlpha = a; ctx.font = "900 28px Montserrat"; ctx.textAlign = "left"; ctx.lineWidth = 6; ctx.strokeStyle = "rgba(0,0,0,.8)"; ctx.fillStyle = "#fff"; ctx.strokeText(m.n, X + 22, Y + 1); ctx.fillText(m.n, X + 22, Y + 1); }
    ctx.globalAlpha = 1;
    // brojač godina i traka
    const g = god(tt), y = Math.floor(g + 1e-6); const el = document.getElementById("god_n"); if (el && el.textContent !== String(y)) el.textContent = y;
    const bf = document.getElementById("tr_f"); if (bf) bf.style.transform = `scaleX(${cl((g - 1800) / 225).toFixed(4)})`;
    const bm = document.getElementById("tr_m"); if (bm) bm.style.left = `${(cl((g - 1800) / 225) * 100).toFixed(3)}%`;
  }
  window.__draw = draw;
  const fonts = document.fonts ? Promise.all(["900 40px Montserrat", "800 20px Montserrat"].map((f) => document.fonts.load(f))).catch(() => 0) : Promise.resolve();
  Promise.all([fonts].concat(D.T8.map((T) => load("assets/sat/" + T.f).then((im) => T8.push(Object.assign({ im }, T)))),
    D.T9.map((T) => load("assets/sat/" + T.f).then((im) => T9.push(Object.assign({ im }, T))))))
    .then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
