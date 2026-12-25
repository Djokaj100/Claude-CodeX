// Granice Balkana v2: satelit + zastave država po granicama; glatki prelazi (razlivanje iz tačke), duhovi carstava, iskakanje država, isticanja, strelice
(function () {
  const D = window.__DATA, W = 1920, Hh = 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * (3 - 2 * x); }, eo = (x) => 1 - Math.pow(1 - cl(x), 3);
  const PXD = 256 * 256 / 360;
  const load = (s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { if (r.length < 2) continue; p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const mk = () => { const c = document.createElement("canvas"); c.width = W; c.height = Hh; return [c, c.getContext("2d")]; };
  const [FLc, fl] = mk(), [OLc, ol] = mk();
  const REC = {}; for (const o of D.F) REC[o.id] = Object.assign({}, o, { P: path(o.R) });
  const REP = D.REP.map((i) => REC[i]).filter(Boolean);
  for (const e of D.EV) if (e.gr) e.GP = path(e.gr);
  const IMG = {}; let MASK = null;
  function god(t) {
    const A = D.ANC; if (t <= A[0][0]) return A[0][1];
    for (let i = 0; i < A.length - 1; i++) { const a = A[i], b = A[i + 1]; if (t < b[0]) { if (b[2]) return a[1]; const g = b[0] - a[0], ts = b[3] ? a[0] : b[0] - Math.min(2.6, 0.7 * g);
      return t <= ts ? a[1] : a[1] + (b[1] - a[1]) * ((t - ts) / Math.max(1e-6, b[0] - ts)); } }
    return A[A.length - 1][1];
  }
  function cam(t) {
    const K = D.CAM; if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) { const a = K[i], b = K[i + 1]; if (t <= b[0]) { const u = sm((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; } }
    return K[K.length - 1].slice(1);
  }
  const circ = (x, y, r) => { const p = new Path2D(); p.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2); return p; };
  const outside = (x, y, r, V) => { const p = new Path2D(); p.rect(V[0] - 50, V[1] - 50, V[2] + 100, V[3] + 100); p.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2, true); return p; };
  // ispuna zastavama jednog stanja (skup grupa) na sloju c, opciono kroz isečak
  function fills(c, gs, clip) {
    c.save(); if (clip) c.clip(clip, "evenodd");
    for (const g of gs) {
      const im = IMG[g.k];
      for (const id of g.m) { const o = REC[id]; if (!o) continue; c.save(); c.clip(o.P, "evenodd");
        if (im && g.r) c.drawImage(im, g.r[0], g.r[1], g.r[2], g.r[3]); else { c.fillStyle = "#8c8c8c"; c.fill(o.P, "evenodd"); } c.restore(); }
    }
    c.restore();
  }
  function lines(c, gs, clip, lw) {
    c.save(); if (clip) c.clip(clip, "evenodd"); c.strokeStyle = "#fff"; c.lineJoin = "round";
    for (const g of gs) for (const id of g.m) { const o = REC[id]; if (!o || o.p) continue; c.lineWidth = (o.lvl === 3 ? 2.2 : 2.6) * lw;
      if (o.lvl === 3) { c.setLineDash([9 * lw, 6 * lw]); c.stroke(o.P); c.setLineDash([]); } else c.stroke(o.P); }
    c.restore();
  }
  function evAt(tt) { let n = 0; for (let i = 0; i < D.EV.length; i++) if (D.EV[i].t <= tt + 1e-6) n = i; return n; }
  function draw(t) {
    if (!MASK) return; const tt = t + D.T0;
    let [cx, cy, vw] = cam(tt); vw *= 1 + 0.005 * Math.sin(tt * 0.5); const s = W / vw, x0 = cx - vw / 2, y0 = cy - (vw * Hh / W) / 2, wdeg = vw / PXD, vh = vw * Hh / W, V = [x0, y0, vw, vh], lw = 1 / s;
    const WT = (c) => c.setTransform(s, 0, 0, s, -x0 * s, -y0 * s), ID = (c) => c.setTransform(1, 0, 0, 1, 0, 0);
    ID(ctx); ctx.globalAlpha = 1; ctx.fillStyle = "#0b1a2a"; ctx.fillRect(0, 0, W, Hh); WT(ctx); ctx.imageSmoothingQuality = "high";
    const vis = (x, y, w, h) => x < x0 + vw && x + w > x0 && y < y0 + vh && y + h > y0;
    for (const T of D.T8) if (T.im && vis(T.x, T.y, T.im.width, T.im.height)) ctx.drawImage(T.im, T.x, T.y);
    const a9 = cl((13 - wdeg) / 4);
    if (a9 > 0) { ctx.globalAlpha = a9; for (const T of D.T9) { const k = T.k; if (T.im && vis(T.x, T.y, T.im.width * k, T.im.height * k)) ctx.drawImage(T.im, T.x, T.y, T.im.width * k, T.im.height * k); } ctx.globalAlpha = 1; }
    ctx.fillStyle = "rgba(8,16,26,.26)"; ctx.fillRect(x0, y0, vw, vh);
    // --- stanje i prelaz ---
    const n = evAt(tt), ev = D.EV[n], NEW = D.ST[ev.s] || [], prev = n > 0 ? D.EV[n - 1] : null, OLD = prev ? D.ST[prev.s] || [] : null;
    let u = ev.D > 0 ? (tt - ev.t) / ev.D : 1; const wiping = OLD && ev.m !== "i" && u < 1; u = cl(u);
    let rr = 0, A = [];
    if (wiping) {
      if (ev.m === "g") { rr = ev.R * eo(u); A = [[OLD, outside(ev.O[0], ev.O[1], rr, V)], [NEW, circ(ev.O[0], ev.O[1], rr)]]; }
      else { rr = ev.R * (1 - eo(u)); A = [[NEW, outside(ev.O[0], ev.O[1], rr, V)], [OLD, circ(ev.O[0], ev.O[1], rr)]]; }
    } else A = [[NEW, null]];
    // iskakanje država (uvod)
    const pop = D.POP.find((p) => tt >= p.t && tt < p.e);
    let popN = -1;
    if (pop) {
      const L = pop.k.length, span = Math.max(0.5, pop.e - pop.t - 0.35); A = []; popN = 0;
      pop.k.forEach((k, i) => { const g = NEW.find((q) => q.k === k); const ts = pop.t + (i * span) / L; if (!g || !g.an || tt < ts) return; popN++;
        const v = eo((tt - ts) / 0.4), R = Math.max(g.r ? Math.hypot(g.r[2], g.r[3]) * 0.6 : 300, 200); A.push([[g], circ(g.an[0], g.an[1], R * v)]); });
    }
    ID(fl); fl.clearRect(0, 0, W, Hh); WT(fl); for (const [gs, cp] of A) fills(fl, gs, cp);
    fl.globalCompositeOperation = "destination-in"; fl.drawImage(MASK, 0, 0, D.MW, D.MH); fl.globalCompositeOperation = "source-over";
    ID(ctx); ctx.globalAlpha = 0.74; ctx.drawImage(FLc, 0, 0); ctx.globalAlpha = 1;
    ID(ol); ol.clearRect(0, 0, W, Hh); WT(ol); ol.shadowColor = "rgba(0,0,0,.6)"; ol.shadowBlur = 5;
    for (const [gs, cp] of A) lines(ol, gs, cp, lw);
    ol.shadowBlur = 0;
    const inRep = D.REPI.some((w) => tt >= w[0] && tt < w[1]);
    if (inRep && !pop) { ol.save(); ol.globalAlpha = 0.6; ol.setLineDash([7 * lw, 6 * lw]); ol.strokeStyle = "#fff"; ol.lineWidth = 1.6 * lw; for (const o of REP) ol.stroke(o.P); ol.restore(); }
    ol.globalCompositeOperation = "destination-in"; ol.drawImage(MASK, 0, 0, D.MW, D.MH); ol.globalCompositeOperation = "source-over";
    ID(ctx); ctx.drawImage(OLc, 0, 0);
    // front razlivanja + blesak posle
    WT(ctx);
    if (wiping && ev.GP) { ctx.save(); ctx.clip(ev.GP); ctx.globalAlpha = 0.9 * (1 - u * 0.6); ctx.strokeStyle = "#ffe066"; ctx.lineWidth = 16 * lw; ctx.shadowColor = "rgba(255,210,31,1)"; ctx.shadowBlur = 30;
      ctx.beginPath(); ctx.arc(ev.O[0], ev.O[1], Math.max(0.1, rr), 0, Math.PI * 2); ctx.stroke(); ctx.restore(); }
    if (ev.GP && ev.D >= 1 && tt > ev.t + ev.D && tt < ev.t + ev.D + 1.3) { const q = (tt - ev.t - ev.D) / 1.3; ctx.save(); ctx.globalAlpha = (1 - q) * 0.35 * (0.6 + 0.4 * Math.sin(q * 16)); ctx.fillStyle = "#ffd21f"; ctx.fill(ev.GP);
      ctx.globalAlpha = 1 - q; ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 4 * lw; ctx.stroke(ev.GP); ctx.restore(); }
    // duhovi carstava (uvod)
    for (const gh of D.GH) {
      const a = cl((tt - gh.t) / 0.35) * (1 - cl((tt - gh.e) / 0.6)); if (a <= 0) continue; const z = 1 + 0.09 * eo((tt - gh.e) / 0.6);
      ID(fl); fl.clearRect(0, 0, W, Hh); fl.setTransform(s * z, 0, 0, s * z, -x0 * s * z - (z - 1) * W / 2, -y0 * s * z - (z - 1) * Hh / 2); fills(fl, gh.g, null);
      fl.globalCompositeOperation = "destination-in"; fl.drawImage(MASK, 0, 0, D.MW, D.MH); fl.globalCompositeOperation = "source-over";
      fl.strokeStyle = "#fff"; fl.lineWidth = 3 / (s * z); for (const g of gh.g) for (const id of g.m) if (REC[id] && !REC[id].p) fl.stroke(REC[id].P);
      ID(ctx); ctx.globalAlpha = a * 0.85; ctx.drawImage(FLc, 0, 0); ctx.globalAlpha = 1;
      for (const g of gh.g) { if (!g.an) continue; const X = ((g.an[0] - x0) * s - W / 2) * z + W / 2, Y = ((g.an[1] - y0) * s - Hh / 2) * z + Hh / 2; drawLabel(g.lab, X, Y, 34, a); }
    }
    // isticanja: talas svetla preko države
    for (const h of D.HL) {
      const q = (tt - h.t) / 1.5; if (q < 0 || q > 1) continue; const gs = h.k === "*" ? NEW : NEW.filter((g) => g.k === h.k); if (!gs.length) continue;
      WT(ctx); ctx.save(); const cp = new Path2D(); for (const g of gs) for (const id of g.m) if (REC[id]) cp.addPath(REC[id].P); ctx.clip(cp, "nonzero");
      const g0 = gs[0], X = h.x != null ? h.x : (g0.an ? g0.an[0] : cx), Y = h.y != null ? h.y : (g0.an ? g0.an[1] : cy);
      const Rm = h.k === "*" ? vw * 0.75 : Math.max(...gs.map((g) => (g.r ? Math.hypot(g.r[2], g.r[3]) * 0.75 : 400))), r = Rm * eo(q), bw = Math.max(40 * lw, Rm * 0.18);
      const gr = ctx.createRadialGradient(X, Y, Math.max(0, r - bw), X, Y, r + 1); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.7, h.c + "cc"); gr.addColorStop(1, "rgba(255,255,255,0)");
      ctx.globalAlpha = (1 - q) * 0.75; ctx.fillStyle = gr; ctx.fillRect(X - r - 2, Y - r - 2, 2 * r + 4, 2 * r + 4);
      ctx.globalAlpha = 0.22 * Math.sin(q * Math.PI); ctx.fillStyle = h.c; ctx.fillRect(x0, y0, vw, vh); ctx.restore();
      ctx.save(); ctx.globalAlpha = (1 - q); ctx.strokeStyle = h.c; ctx.lineWidth = 5 * lw; ctx.shadowColor = h.c; ctx.shadowBlur = 18; ctx.stroke(cp); ctx.restore();
    }
    // strelice
    ID(ctx);
    for (const a of D.AR) {
      const p = (tt - a.t) / 1.0; if (p < 0) continue; const al = 1 - cl((tt - a.t - 3.6) / 0.5); if (al <= 0) continue;
      const P = a.p.map((q) => [(q[0] - x0) * s, (q[1] - y0) * s]); let Ltot = 0; const seg = []; for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); seg.push(l); Ltot += l; }
      let rem = Ltot * eo(p); const pts = [P[0]]; let dir = [1, 0];
      for (let i = 1; i < P.length && rem > 0; i++) { const l = seg[i - 1], f = Math.min(1, rem / l); const q = [P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f]; pts.push(q); dir = [(P[i][0] - P[i - 1][0]) / l, (P[i][1] - P[i - 1][1]) / l]; rem -= l; }
      const tip = pts[pts.length - 1], hw = 22;
      ctx.save(); ctx.globalAlpha = al; ctx.lineCap = "round"; ctx.lineJoin = "round"; if (a.d) ctx.setLineDash([22, 16]);
      const stroke = (w, c) => { ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); ctx.lineWidth = w; ctx.strokeStyle = c; ctx.stroke(); };
      ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = 10; stroke(18, "rgba(0,0,0,.55)"); ctx.shadowBlur = 0; stroke(11, a.c); ctx.setLineDash([]);
      const nx = -dir[1], ny = dir[0], bx = tip[0] - dir[0] * 34, by = tip[1] - dir[1] * 34;
      ctx.beginPath(); ctx.moveTo(tip[0] + dir[0] * 10, tip[1] + dir[1] * 10); ctx.lineTo(bx + nx * hw, by + ny * hw); ctx.lineTo(bx - nx * hw, by - ny * hw); ctx.closePath();
      ctx.fillStyle = a.c; ctx.strokeStyle = "rgba(0,0,0,.6)"; ctx.lineWidth = 4; ctx.stroke(); ctx.fill(); ctx.restore();
    }
    // natpisi (grupe), pretapanje tokom prelaza
    ID(ctx); const LB = {};
    const addL = (gs, w) => { for (const g of gs) { if (!g.lab || !g.an) continue; const key = g.lab + "|" + Math.round(g.an[0] / 40) + "," + Math.round(g.an[1] / 40); LB[key] = LB[key] || { g, a: 0 }; LB[key].a = Math.min(1, LB[key].a + w); } };
    if (pop) { for (const [gs] of A) addL(gs, 1); } else if (wiping) { addL(OLD, 1 - u); addL(NEW, u); } else addL(NEW, 1);
    const ord = Object.values(LB).sort((p, q) => q.g.ar - p.g.ar);
    for (const { g, a } of ord) {
      if (a < 0.02) continue; const X = (g.an[0] - x0) * s, Y = (g.an[1] - y0) * s; if (X < 60 || X > W - 60 || Y < 120 || Y > Hh - 135 || (X < 480 && Y < 240)) continue;
      const ap = g.ar * Math.pow(1920 / wdeg, 2) * 0.62; let fs = Math.min(40, Math.max(16, Math.sqrt(ap) * 0.085)); drawLabel(g.lab, X, Y, fs, a);
    }
    // pulsirajuće tačke
    for (const m of D.MK) { const a = cl((tt - m.a) / 0.3) * (1 - cl((tt - m.b) / 0.4)); if (a <= 0) continue; const X = (m.x - x0) * s, Y = (m.y - y0) * s;
      ctx.globalAlpha = a; ctx.fillStyle = "#ff3b3b"; ctx.beginPath(); ctx.arc(X, Y, 10, 0, 7); ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 3; ctx.stroke();
      ctx.strokeStyle = "rgba(255,59,59,.8)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X, Y, 14 + 22 * ((tt * 0.9) % 1), 0, 7); ctx.globalAlpha = a * (1 - ((tt * 0.9) % 1)); ctx.stroke();
      ctx.globalAlpha = a; ctx.font = "900 28px Montserrat"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.lineWidth = 6; ctx.strokeStyle = "rgba(0,0,0,.8)"; ctx.fillStyle = "#fff"; ctx.strokeText(m.n, X + 22, Y + 1); ctx.fillText(m.n, X + 22, Y + 1); }
    ctx.globalAlpha = 1;
    // brojač
    const gg = god(tt), y = Math.floor(gg + 1e-6); const el = document.getElementById("god_n"); if (el && el.textContent !== String(y)) el.textContent = y;
    const bf = document.getElementById("tr_f"); if (bf) bf.style.transform = `scaleX(${cl((gg - 1800) / 225).toFixed(4)})`;
    const bm = document.getElementById("tr_m"); if (bm) bm.style.left = `${(cl((gg - 1800) / 225) * 100).toFixed(3)}%`;
    const bn = document.getElementById("brn"), pp = D.POP.find((p) => tt >= p.t - 0.1 && tt < p.e + 0.9);
    if (bn) { if (pp) { const k = popN >= 0 ? popN : pp.k.length; bn.style.opacity = String(cl((tt - pp.t + 0.1) / 0.25) * (1 - cl((tt - pp.e - 0.5) / 0.4))); const e2 = document.getElementById("brn_n"); if (e2.textContent !== "+" + k) e2.textContent = "+" + k; } else bn.style.opacity = "0"; }
  }
  function drawLabel(txt, X, Y, fs, a) {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round"; ctx.fillStyle = "#fff"; ctx.strokeStyle = "rgba(0,0,0,.85)";
    const tx = txt.split(" · "); tx.forEach((ln, i) => { const f2 = i ? fs * 0.62 : fs; ctx.font = `900 ${f2.toFixed(1)}px Montserrat`; ctx.lineWidth = Math.max(3.5, f2 * 0.26); const yy = Y + (i - (tx.length - 1) / 2) * fs * 1.12; ctx.strokeText(ln, X, yy); ctx.fillText(ln, X, yy); });
    ctx.restore();
  }
  window.__draw = draw; window.__god = god;
  const fonts = document.fonts ? Promise.all(["900 40px Montserrat", "800 20px Montserrat"].map((f) => document.fonts.load(f))).catch(() => 0) : Promise.resolve();
  Promise.all([fonts, load("assets/sat/maska.png").then((im) => (MASK = im))]
    .concat(D.FL.map((k) => load("assets/fl/" + k + ".png").then((im) => (IMG[k] = im))))
    .concat(D.T8.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im))), D.T9.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im)))))
    .then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
