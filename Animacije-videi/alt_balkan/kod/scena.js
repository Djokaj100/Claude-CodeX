// Granice Balkana v2: satelit + zastave država po granicama; glatki prelazi (razlivanje iz tačke), duhovi carstava, iskakanje država, isticanja, strelice
(function () {
  const D = window.__DATA, W = 1920, Hh = 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * (3 - 2 * x); }, eo = (x) => 1 - Math.pow(1 - cl(x), 3);
  const PXD = 256 * 256 / 360;
  const load = (s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { if (r.length < 2) continue; p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const mk = () => { const c = document.createElement("canvas"); c.width = W; c.height = Hh; return [c, c.getContext("2d")]; };
  const [FLc, fl] = mk(), [OLc, ol] = mk(), [NWc, nw] = mk(), [WLc, wlx] = mk();
  // polja širenja: 16-bitna mapa vremena dolaska -> maska po frejmu (meka ivica)
  const PL = {}; let RO = null;
  function plMask(F, q) { const P = PL[F.f]; if (!P) return null; const n = P.v.length, d = P.id.data, sw = Math.max(0.008, 9 / F.dm), thr = q * (1 + sw);
    for (let i = 0; i < n; i++) { let a = (thr - P.v[i]) / sw; a = a <= 0 ? 0 : a >= 1 ? 1 : a * a * (3 - 2 * a); d[4 * i + 3] = a * 255; P.rd[4 * i + 3] = 4 * a * (1 - a) * 255; }
    P.x.putImageData(P.id, 0, 0); P.rx.putImageData(P.rid, 0, 0); return P.c; }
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
  const bump = (t, a, up, hold, down) => sm((t - a) / up) * (1 - sm((t - a - up - hold) / down));
  const clampV = (x, y, w) => { const B = D.CB; if (!B) return [x, y, w]; w = Math.min(w, B[2] - B[0], (B[3] - B[1]) * W / Hh); const h = w * Hh / W;
    return [Math.min(Math.max(x, B[0] + w / 2), B[2] - w / 2), Math.min(Math.max(y, B[1] + h / 2), B[3] - h / 2), w]; };
  const camC = (t) => clampV(...cam(t));
  function wcam(t) {
    const K = D.WCAM || []; if (!K.length) return [0, 0, 1000]; if (t <= K[0][0]) return K[0].slice(1);
    for (let i = 0; i < K.length - 1; i++) { const a = K[i], b = K[i + 1]; if (t <= b[0]) { const u = sm((t - a[0]) / Math.max(1e-6, b[0] - a[0]));
      return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, Math.exp(Math.log(a[3]) + (Math.log(b[3]) - Math.log(a[3])) * u)]; } }
    return K[K.length - 1].slice(1);
  }
  const worldA = (t) => { let a = 0; for (const w of D.WIN || []) a = Math.max(a, sm((t - w[0] + 0.35) / 0.7) * (1 - sm((t - w[1] + 0.35) / 0.7))); return a; };
  let POPN = -1, CSS0 = "", FIL0 = "";
  const circ = (x, y, r) => { const p = new Path2D(); p.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2); return p; };
  // razlivanje: nepravilna ivica (prsti tečnosti) koja se blago talasa
  const blobP = (p, x, y, r, sd, tt) => { const N = 120; for (let i = 0; i <= N; i++) { const a = (i / N) * Math.PI * 2;
      const k = 1 + 0.16 * Math.sin(3 * a + sd) + 0.09 * Math.sin(5 * a + 2.1 * sd + tt * 0.9) + 0.06 * Math.sin(11 * a + 3.3 * sd - tt * 1.3) + 0.04 * Math.sin(17 * a + sd * 5);
      const rr = Math.max(0.01, r * k); const X = x + Math.cos(a) * rr, Y = y + Math.sin(a) * rr; i ? p.lineTo(X, Y) : p.moveTo(X, Y); } p.closePath(); return p; };
  const circB = (x, y, r, sd, tt) => blobP(new Path2D(), x, y, r, sd, tt);
  const outsideB = (x, y, r, V, sd, tt) => { const p = new Path2D(); p.rect(V[0] - 50, V[1] - 50, V[2] + 100, V[3] + 100); return blobP(p, x, y, r, sd, tt); };
  const outside = (x, y, r, V) => { const p = new Path2D(); p.rect(V[0] - 50, V[1] - 50, V[2] + 100, V[3] + 100); p.arc(x, y, Math.max(0.01, r), 0, Math.PI * 2, true); return p; };
  // ispuna zastavama jednog stanja (skup grupa) na sloju c, opciono kroz isečak
  function fills(c, gs, clip) {
    c.save(); if (clip) c.clip(clip, "evenodd");
    for (const g of gs) {
      const im = IMG[g.f];
      for (const id of g.m) { const o = REC[id]; if (!o) continue; c.save(); c.clip(o.P, "evenodd");
        if (g.bg) { c.fillStyle = g.bg; c.fill(o.P, "evenodd"); }
        const r = (RO && RO[g.k]) || g.r; if (im && r) c.drawImage(im, r[0], r[1], r[2], r[3]); else { c.fillStyle = "#8c8c8c"; c.fill(o.P, "evenodd"); } c.restore(); }
    }
    c.restore();
  }
  function lines(c, gs, clip, lw) {
    c.save(); if (clip) c.clip(clip, "evenodd"); c.strokeStyle = "#fff"; c.lineJoin = "round";
    for (const g of gs) { const pale = g.f === "hbk" && g.m.length > 1; c.globalAlpha = pale ? 0.4 : 1;
      for (const id of g.m) { const o = REC[id]; if (!o || o.p) continue; c.lineWidth = (o.lvl === 3 ? 2.2 : 2.6) * lw * (pale ? 0.6 : 1);
      if (o.lvl === 3) { c.setLineDash([9 * lw, 6 * lw]); c.stroke(o.P); c.setLineDash([]); } else c.stroke(o.P); } }
    c.globalAlpha = 1;
    c.restore();
  }
  function evAt(tt) { let n = 0; for (let i = 0; i < D.EV.length; i++) if (D.EV[i].t <= tt + 1e-6) n = i; return n; }
  // front: talasasta linija koja napreduje u pravcu fa (stepeni; 0 = istok, 90 = jug)
  const frontP = (O, fa, p, R, tt, sd, side) => { const a = fa * Math.PI / 180, dx = Math.cos(a), dy = Math.sin(a), ex = -dy, ey = dx, B = R * 6, N = 180, P = new Path2D(), L = [];
    for (let i = 0; i <= N; i++) { const t = -B + (2 * B * i) / N, k = t / R;
      const w = 26 * (Math.sin(k * 7 + sd) + 0.6 * Math.sin(k * 17 + 2 * sd) + 0.35 * Math.sin(k * 41 + 3 * sd) + 0.2 * Math.sin(k * 97 + 5 * sd)), d = p + w;
      L.push([O[0] + dx * d + ex * t, O[1] + dy * d + ey * t]); }
    if (side) { P.moveTo(L[0][0], L[0][1]); for (const q of L) P.lineTo(q[0], q[1]); P.lineTo(O[0] + dx * B * side + ex * B, O[1] + dy * B * side + ey * B); P.lineTo(O[0] + dx * B * side - ex * B, O[1] + dy * B * side - ey * B); P.closePath(); return P; }
    const Q = new Path2D(); L.forEach((q, i) => (i ? Q.lineTo(q[0], q[1]) : Q.moveTo(q[0], q[1]))); return Q; };
  function draw(t) {
    const tt = t + D.T0, wa = worldA(tt);
    // filmska kamera: blag nagib (dutch) na skokovima, 3D nagib na bitkama/karticama, zamućenje pri brzom pokretu
    let rz = 0.45 * Math.sin(tt * 0.21), rx = 0;
    for (const f of D.CFX || []) { if (f.rz) rz += f.rz * bump(tt, f.t, Math.max(0.2, f.d * 0.5), 0, 1.1); if (f.rx) rx += f.rx * bump(tt, f.t, 0.55, f.d, 0.8); }
    const [ax, ay, aw] = camC(tt), [bx, by, bw] = camC(tt - 1 / 30); const vel = (Math.hypot(ax - bx, ay - by) / aw + Math.abs(Math.log(aw / bw))) * 30;
    const blur = (wa > 0.001 && wa < 0.999 ? 0 : cl((vel - 1.1) / 2.2) * 8) + 7 * Math.sin(Math.PI * wa);
    const ar = Math.abs(rz) * Math.PI / 180, k = (Math.cos(ar) + 1.778 * Math.sin(ar)) * (1 + 0.0125 * rx) + 0.012;
    const css = `perspective(1700px) rotateX(${rx.toFixed(2)}deg) rotateZ(${rz.toFixed(2)}deg) scale(${k.toFixed(4)})`, fil = blur > 0.25 ? `blur(${blur.toFixed(1)}px)` : "none";
    if (css !== CSS0) { cv.style.transformOrigin = "50% 56%"; cv.style.transform = css; CSS0 = css; } if (fil !== FIL0) { cv.style.filter = fil; FIL0 = fil; }
    if (wa < 0.999) drawMap(tt, wa);
    if (wa > 0.001) drawWorld(tt, wa);
    counters(tt);
  }
  function drawMap(tt, wa) {
    if (!MASK) return;
    let [cx, cy, vw] = camC(tt); vw *= 1 + 0.9 * wa; cx += vw * 0.012 * Math.sin(tt * 0.23 + 1.3); cy += vw * 0.008 * Math.cos(tt * 0.19);
    for (const b of D.BL || []) vw *= 1 - 0.085 * bump(tt, b.t - 0.06, 0.1, 0.08, 0.9);
    [cx, cy, vw] = clampV(cx, cy, vw);
    let dark = 0;
    for (const z of D.SH || []) { const q = (tt - z.t) / z.d; if (q >= -0.3 && q < 1.4) dark = Math.max(dark, sm((q + 0.3) / 0.3) * (1 - sm((q - 0.9) / 0.5)));
      if (q >= 0 && q < 1) { const amp = (1 - q) * vw * 0.006; cx += amp * Math.sin(tt * 83.0); cy += amp * Math.cos(tt * 71.0); } } const s = W / vw, x0 = cx - vw / 2, y0 = cy - (vw * Hh / W) / 2, wdeg = vw / PXD, vh = vw * Hh / W, V = [x0, y0, vw, vh], lw = 1 / s;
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
    const xf = wiping && ev.m === "c";
    if (xf) A = [[NEW, null]];
    else if (wiping) {
      if (ev.lq && ev.fa != null) { const q = u * u * (3 - 2 * u); rr = ev.f0 + (ev.R - ev.f0) * (0.8 * u + 0.2 * q); const sd = ev.t * 1.7;
        A = [[OLD, frontP(ev.O, ev.fa, rr, ev.R, tt, sd, 1)], [NEW, frontP(ev.O, ev.fa, rr, ev.R, tt, sd, -1)]]; }
      else if (ev.lq) { const sd = ev.t * 1.7, q = u * u * (3 - 2 * u); rr = ev.R * 1.25 * (ev.m === "g" ? q : 1 - q);
        A = ev.m === "g" ? [[OLD, outsideB(ev.O[0], ev.O[1], rr, V, sd, tt)], [NEW, circB(ev.O[0], ev.O[1], rr, sd, tt)]] : [[NEW, outsideB(ev.O[0], ev.O[1], rr, V, sd, tt)], [OLD, circB(ev.O[0], ev.O[1], rr, sd, tt)]]; }
      else if (ev.m === "g") { rr = ev.R * eo(u); A = [[OLD, outside(ev.O[0], ev.O[1], rr, V)], [NEW, circ(ev.O[0], ev.O[1], rr)]]; }
      else { rr = ev.R * (1 - eo(u)); A = [[NEW, outside(ev.O[0], ev.O[1], rr, V)], [OLD, circ(ev.O[0], ev.O[1], rr)]]; }
    } else A = [[NEW, null]];
    // iskakanje država (uvod)
    const pop = D.POP.find((p) => tt >= p.t && tt < p.e);
    let popN = -1; POPN = -1;
    if (pop) {
      const L = pop.k.length, span = Math.max(0.5, pop.e - pop.t - 0.35); A = []; popN = 0;
      pop.k.forEach((k, i) => { const g = NEW.find((q) => q.f === k); const ts = pop.t + (i * span) / L; if (!g || !g.an || tt < ts) return; popN++;
        const v = eo((tt - ts) / 0.4), R = Math.max(g.r ? Math.hypot(g.r[2], g.r[3]) * 0.6 : 300, 200); A.push([[g], circ(g.an[0], g.an[1], R * v)]); }); POPN = popN;
    }
    const FF = wiping && ev.F && PL[ev.F.f] ? ev.F : null; let MK = null;
    RO = null;
    if (FF) { const q = 0.5 - 0.5 * Math.cos(Math.PI * u); MK = plMask(FF, q); A = [[OLD, null]]; RO = {};
      for (const g of NEW) { const o = OLD.find((h) => h.k === g.k); if (o && o.r && g.r) RO[g.k] = g.bg ? o.r.map((v, i) => v + (g.r[i] - v) * q) : g.r; } }
    const mdraw = (c) => { WT(c); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(MK, FF.x, FF.y, FF.w * FF.st, FF.h * FF.st); };
    ID(fl); fl.clearRect(0, 0, W, Hh); WT(fl); for (const [gs, cp] of A) fills(fl, gs, cp);
    if (xf) { ID(nw); nw.clearRect(0, 0, W, Hh); WT(nw); fills(nw, OLD, null); ID(fl); fl.globalAlpha = 1 - sm(u); fl.drawImage(NWc, 0, 0); fl.globalAlpha = 1; WT(fl); }
    if (MK) { ID(nw); nw.clearRect(0, 0, W, Hh); WT(nw); fills(nw, NEW, null); nw.globalCompositeOperation = "destination-in"; mdraw(nw); nw.globalCompositeOperation = "source-over";
      ID(fl); fl.globalCompositeOperation = "destination-out"; mdraw(fl); fl.globalCompositeOperation = "source-over"; ID(fl); fl.drawImage(NWc, 0, 0); WT(fl); }
    fl.globalCompositeOperation = "destination-in"; fl.drawImage(MASK, 0, 0, D.MW, D.MH); fl.globalCompositeOperation = "source-over";
    ID(ctx); ctx.globalAlpha = 0.74; ctx.drawImage(FLc, 0, 0); ctx.globalAlpha = 1;
    ID(ol); ol.clearRect(0, 0, W, Hh); WT(ol); ol.shadowColor = "rgba(0,0,0,.6)"; ol.shadowBlur = 5;
    for (const [gs, cp] of A) lines(ol, gs, cp, lw);
    if (xf) { ol.save(); ol.globalAlpha = 1 - sm(u); lines(ol, OLD, null, lw); ol.restore(); }
    if (MK) { ol.shadowBlur = 0; ID(ol); ol.globalCompositeOperation = "destination-out"; mdraw(ol); ol.globalCompositeOperation = "source-over";
      ID(nw); nw.clearRect(0, 0, W, Hh); WT(nw); nw.shadowColor = "rgba(0,0,0,.6)"; nw.shadowBlur = 5; lines(nw, NEW, null, lw); nw.shadowBlur = 0; nw.globalCompositeOperation = "destination-in"; mdraw(nw); nw.globalCompositeOperation = "source-over";
      ID(ol); ol.drawImage(NWc, 0, 0); WT(ol); ol.shadowColor = "rgba(0,0,0,.6)"; }
    ol.shadowBlur = 0;
    const inRep = D.REPI.some((w) => tt >= w[0] && tt < w[1]);
    if (inRep && !pop) { ol.save(); ol.globalAlpha = 0.6; ol.setLineDash([7 * lw, 6 * lw]); ol.strokeStyle = "#fff"; ol.lineWidth = 1.6 * lw; for (const o of REP) ol.stroke(o.P); ol.restore(); }
    ol.globalCompositeOperation = "destination-in"; ol.drawImage(MASK, 0, 0, D.MW, D.MH); ol.globalCompositeOperation = "source-over";
    ID(ctx); ctx.drawImage(OLc, 0, 0);
    if (false) { const P = PL[FF.f]; WT(ctx); ctx.save(); ctx.globalAlpha = 0.5 * Math.sin(Math.PI * cl(u * 1.15)); ctx.globalCompositeOperation = "screen"; ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
      ctx.drawImage(P.rc, FF.x, FF.y, FF.w * FF.st, FF.h * FF.st); ctx.restore(); }
    // front razlivanja + blesak posle
    WT(ctx);
    if (wiping && ev.GP && !FF) { ctx.save(); ctx.clip(ev.GP); ctx.globalAlpha = 0.9 * (1 - u * 0.6); ctx.strokeStyle = "#ffe066"; ctx.lineWidth = 16 * lw; ctx.shadowColor = "rgba(255,210,31,1)"; ctx.shadowBlur = 30;
      if (ev.lq && ev.fa != null) { ctx.restore(); ctx.save(); ctx.clip(ev.GP); ctx.globalAlpha = 1; const fp = frontP(ev.O, ev.fa, rr, ev.R, tt, ev.t * 1.7, 0); ctx.lineJoin = "round";
        ctx.strokeStyle = "rgba(255,170,20,.7)"; ctx.lineWidth = 9 * lw; ctx.shadowColor = "rgba(255,170,0,1)"; ctx.shadowBlur = 16; ctx.stroke(fp); ctx.shadowBlur = 0; ctx.strokeStyle = "#ffd84a"; ctx.lineWidth = 4 * lw; ctx.stroke(fp); }
      else if (ev.lq) { ctx.lineWidth = 9 * lw; ctx.globalAlpha = 0.75; ctx.stroke(circB(ev.O[0], ev.O[1], rr, ev.t * 1.7, tt)); }
      else { ctx.beginPath(); ctx.arc(ev.O[0], ev.O[1], Math.max(0.1, rr), 0, Math.PI * 2); ctx.stroke(); } ctx.restore(); }
    // žetoni na liniji fronta: napadači tik iza linije, branioci ispred
    if (wiping && !FF && ev.lq && ev.fa != null && ev.GP && (ev.fk || ev.fd)) {
      const a = ev.fa * Math.PI / 180, dx = Math.cos(a), dy = Math.sin(a), ex = -dy, ey = dx, sp = 150 / s, B = ev.R * 3, sd = ev.t * 1.7;
      const pt = (t, off) => { const k = t / ev.R, w = 26 * (Math.sin(k * 7 + sd) + 0.6 * Math.sin(k * 17 + 2 * sd) + 0.35 * Math.sin(k * 41 + 3 * sd) + 0.2 * Math.sin(k * 97 + 5 * sd)), d = rr + w + off; return [ev.O[0] + dx * d + ex * t, ev.O[1] + dy * d + ey * t]; };
      const ins = (x, y) => { WT(ctx); return ctx.isPointInPath(ev.GP, (x - x0) * s, (y - y0) * s); };
      const fin = cl((1 - u) / 0.08) * cl(u / 0.06);
      for (const [key, off, ph] of [[ev.fk, -46 / s, 0], [ev.fd, 62 / s, 0.5]]) { if (!key) continue; const im = IMG["tok_" + key]; if (!im) continue;
        for (let t = -B + ((ph * sp) % sp); t < B; t += sp) { const [x, y] = pt(t, off); let f = 0; for (const [ax, ay] of [[0, 0], [ex * sp * 0.45, ey * sp * 0.45], [-ex * sp * 0.45, -ey * sp * 0.45]]) f += ins(x + ax, y + ay) ? 1 / 3 : 0;
          if (f <= 0) continue; const X = (x - x0) * s, Y = (y - y0) * s, Rr = 40 * eo(f) * fin, bob = Math.sin(tt * 9 + t) * 3; if (Rr < 1) continue;
          ID(ctx); ctx.save(); ctx.shadowColor = "rgba(0,0,0,.55)"; ctx.shadowBlur = 12; ctx.shadowOffsetY = 5; ctx.drawImage(im, X - Rr, Y - Rr + bob, 2 * Rr, 2 * Rr); ctx.restore(); } }
      WT(ctx); }
    if (ev.GP && !ev.F && ev.D >= 1 && ev.fa == null && tt > ev.t + ev.D && tt < ev.t + ev.D + 0.7) { const q = (tt - ev.t - ev.D) / 0.7; ctx.save(); ctx.globalAlpha = (1 - q) * 0.14; ctx.fillStyle = "#ffd21f"; ctx.fill(ev.GP);
      ctx.globalAlpha = (1 - q) * 0.8; ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 4 * lw; ctx.stroke(ev.GP); ctx.restore(); }
    // duhovi carstava (uvod)
    let ghA = 0;
    for (const gh of D.GH) {
      const a = cl((tt - gh.t) / 0.35) * (1 - cl((tt - gh.e) / 0.6)); if (a <= 0) continue; ghA = Math.max(ghA, a); const z = 1 + 0.09 * eo((tt - gh.e) / 0.6);
      ID(fl); fl.clearRect(0, 0, W, Hh); fl.setTransform(s * z, 0, 0, s * z, -x0 * s * z - (z - 1) * W / 2, -y0 * s * z - (z - 1) * Hh / 2); fills(fl, gh.g, null);
      fl.globalCompositeOperation = "destination-in"; fl.drawImage(MASK, 0, 0, D.MW, D.MH); fl.globalCompositeOperation = "source-over";
      fl.strokeStyle = "#fff"; fl.lineWidth = 3 / (s * z); for (const g of gh.g) for (const id of g.m) if (REC[id] && !REC[id].p) fl.stroke(REC[id].P);
      ID(ctx); ctx.globalAlpha = a * 0.85; ctx.drawImage(FLc, 0, 0); ctx.globalAlpha = 1;
      for (const g of gh.g) { if (!g.an) continue; const X = ((g.an[0] - x0) * s - W / 2) * z + W / 2; let Y = ((g.an[1] - y0) * s - Hh / 2) * z + Hh / 2; if (X < 520 && Y < 250) Y = 260; drawLabel(g.lab, X, Y, 34, a); }
    }
    // isticanja: talas svetla preko države
    for (const h of D.HL) {
      const q = (tt - h.t) / 1.5; if (q < 0 || q > 1) continue; const gs = h.k === "*" ? NEW : NEW.filter((g) => g.f === h.k); if (!gs.length) continue;
      WT(ctx); ctx.save(); const cp = new Path2D(); for (const g of gs) for (const id of g.m) if (REC[id]) cp.addPath(REC[id].P); ctx.clip(cp, "nonzero");
      const g0 = gs[0], X = h.x != null ? h.x : (g0.an ? g0.an[0] : cx), Y = h.y != null ? h.y : (g0.an ? g0.an[1] : cy);
      const Rm = h.k === "*" ? vw * 0.75 : Math.max(...gs.map((g) => (g.r ? Math.hypot(g.r[2], g.r[3]) * 0.75 : 400))), r = Rm * eo(q), bw = Math.max(40 * lw, Rm * 0.18);
      const gr = ctx.createRadialGradient(X, Y, Math.max(0, r - bw), X, Y, r + 1); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.7, h.c + "cc"); gr.addColorStop(1, "rgba(255,255,255,0)");
      ctx.globalAlpha = (1 - q) * 0.28; ctx.fillStyle = gr; ctx.fillRect(X - r - 2, Y - r - 2, 2 * r + 4, 2 * r + 4);
      ctx.globalAlpha = 0.07 * Math.sin(q * Math.PI); ctx.fillStyle = h.c; ctx.fillRect(x0, y0, vw, vh); ctx.restore();
      ctx.save(); ctx.globalAlpha = (1 - q) * 0.4; ctx.strokeStyle = h.c; ctx.lineWidth = 2.5 * lw; ctx.stroke(cp); ctx.restore();
    }
    // zatamnjenje (izdaja / šok)
    if (dark > 0) { ID(ctx); ctx.fillStyle = "rgba(4,6,10," + (0.5 * dark).toFixed(3) + ")"; ctx.fillRect(0, 0, W, Hh); }
    // reke: svetleća plava linija se iscrtava, natpis, gašenje
    ID(ctx);
    for (const r of D.RV || []) {
      const p = (tt - r.t) / 1.2; if (p < 0) continue; const al = 1 - cl((tt - r.e) / 0.6); if (al <= 0) continue;
      const P = r.p.map((q) => [(q[0] - x0) * s, (q[1] - y0) * s]); let Lt = 0; for (let i = 1; i < P.length; i++) Lt += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      let rem = Lt * eo(p); const pts = [P[0]];
      for (let i = 1; i < P.length && rem > 0; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]), f = Math.min(1, rem / l); pts.push([P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f]); rem -= l; }
      ctx.save(); ctx.globalAlpha = al; ctx.lineCap = "round"; ctx.lineJoin = "round";
      const st = (w, c, b) => { ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); ctx.lineWidth = w; ctx.strokeStyle = c; ctx.shadowBlur = 0; ctx.stroke(); };
      ctx.shadowColor = "rgba(90,190,255,.9)"; st(16, "rgba(8,22,38,.55)", 0); ctx.shadowBlur = 14; ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); ctx.lineWidth = 9; ctx.strokeStyle = "#2f86c4"; ctx.stroke(); ctx.shadowBlur = 0; st(3.2, "#aee0ff", 0);
      if (p > 0.5) { const m = P[Math.floor(P.length / 2)], a2 = cl((p - 0.5) / 0.4); ctx.globalAlpha = al * a2; ctx.font = "italic 900 34px Montserrat"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
        const ox = r.n === "DRINA" ? -95 : 95; ctx.lineWidth = 7; ctx.strokeStyle = "rgba(8,22,38,.85)"; ctx.strokeText(r.n, m[0] + ox, m[1]); ctx.fillStyle = "#c9dbe6"; ctx.fillText(r.n, m[0] + ox, m[1]); }
      ctx.restore();
    }
    // strelice
    ID(ctx);
    for (const a of D.AR) {
      const p = (tt - a.t) / (a.w ? 1.25 : 1.0); if (p < 0) continue; const ae = a.e != null ? a.e : a.t + 4.1, al = 1 - cl((tt - (ae - 0.5)) / 0.5); if (al <= 0) continue;
      const brk = a.br ? cl((tt - (ae - 0.55)) / 0.5) : 0;
      const P = a.p.map((q) => [(q[0] - x0) * s, (q[1] - y0) * s]); let Ltot = 0; const seg = []; for (let i = 1; i < P.length; i++) { const l = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); seg.push(l); Ltot += l; }
      let rem = Ltot * eo(p); const pts = [P[0]]; let dir = [1, 0];
      for (let i = 1; i < P.length && rem > 0; i++) { const l = seg[i - 1], f = Math.min(1, rem / l); const q = [P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f]; pts.push(q); dir = [(P[i][0] - P[i - 1][0]) / l, (P[i][1] - P[i - 1][1]) / l]; rem -= l; }
      const tip = pts[pts.length - 1], K = a.w ? 1.7 : 1, hw = 22 * K;
      ctx.save(); ctx.globalAlpha = al * (1 - brk * 0.6); ctx.lineCap = "round"; ctx.lineJoin = "round";
      if (brk > 0) { const g = 40 * brk; ctx.translate(0, 0); ctx.setLineDash([Ltot * 0.55, g, Ltot]); } else if (a.d) ctx.setLineDash([22, 16]);
      const stroke = (w, c) => { ctx.beginPath(); pts.forEach((q, i) => (i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]))); ctx.lineWidth = w; ctx.strokeStyle = c; ctx.stroke(); };
      if (a.sh) { // brodić sa zastavicom: tanak trag, brod na vrhu
        ctx.setLineDash([16, 12]); stroke(9, "rgba(0,0,0,.45)"); stroke(4.5, "rgba(255,255,255,.85)"); ctx.setLineDash([]);
        const fx = dir[0] < 0 ? -1 : 1, bob = Math.sin(tt * 3.2 + a.t) * 3, S = 1.35;
        ctx.translate(tip[0], tip[1] + bob); ctx.scale(fx * S, S); ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = 8;
        ctx.beginPath(); ctx.moveTo(-36, -2); ctx.lineTo(38, -2); ctx.lineTo(26, 15); ctx.lineTo(-26, 15); ctx.closePath(); ctx.fillStyle = "#4a2c16"; ctx.fill(); ctx.shadowBlur = 0; ctx.lineWidth = 2.5; ctx.strokeStyle = "#1a0e05"; ctx.stroke();
        ctx.fillStyle = "#d9a520"; ctx.fillRect(-30, 2, 60, 3);
        ctx.beginPath(); ctx.moveTo(-2, -2); ctx.lineTo(-2, -64); ctx.lineWidth = 4; ctx.strokeStyle = "#2b1d0e"; ctx.stroke();
        ctx.beginPath(); ctx.moveTo(-6, -58); ctx.quadraticCurveTo(-30, -34, -6, -10); ctx.closePath(); ctx.fillStyle = "#f1ece0"; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = "rgba(0,0,0,.5)"; ctx.stroke();
        const im = IMG[a.sh]; if (im) { ctx.save(); if (fx < 0) ctx.scale(-1, 1); ctx.fillStyle = "#fff"; ctx.fillRect(0, -66, 46, 30); ctx.drawImage(im, 2, -64, 42, 26); ctx.restore(); }
        ctx.restore(); continue;
      }
      ctx.shadowColor = "rgba(0,0,0,.6)"; ctx.shadowBlur = 10; stroke(18 * K, "rgba(0,0,0,.55)"); ctx.shadowBlur = 0; stroke(11 * K, a.c); ctx.setLineDash([]);
      const nx = -dir[1], ny = dir[0];
      if (brk > 0) { ctx.translate(dir[0] * 26 * brk + nx * 10 * brk, dir[1] * 26 * brk + ny * 10 * brk); ctx.rotate(0.18 * brk); }
      if (a.kn) { // bodež: dugo uzano sečivo + štitnik
        const bl = 92, bx = tip[0] - dir[0] * bl, by = tip[1] - dir[1] * bl;
        ctx.beginPath(); ctx.moveTo(tip[0] + dir[0] * 14, tip[1] + dir[1] * 14); ctx.lineTo(bx + nx * 15, by + ny * 15); ctx.lineTo(bx - nx * 15, by - ny * 15); ctx.closePath();
        const gr = ctx.createLinearGradient(bx + nx * 15, by + ny * 15, bx - nx * 15, by - ny * 15); gr.addColorStop(0, "#f4f7fa"); gr.addColorStop(0.5, "#9aa6b2"); gr.addColorStop(1, "#dfe6ec");
        ctx.fillStyle = gr; ctx.strokeStyle = "rgba(0,0,0,.75)"; ctx.lineWidth = 3; ctx.fill(); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(bx + nx * 34, by + ny * 34); ctx.lineTo(bx - nx * 34, by - ny * 34); ctx.lineWidth = 12; ctx.strokeStyle = "#2b1d0e"; ctx.lineCap = "round"; ctx.stroke(); ctx.lineWidth = 7; ctx.strokeStyle = "#d9a520"; ctx.stroke();
      } else {
        const bx = tip[0] - dir[0] * 34 * K, by = tip[1] - dir[1] * 34 * K;
        ctx.beginPath(); ctx.moveTo(tip[0] + dir[0] * 10 * K, tip[1] + dir[1] * 10 * K); ctx.lineTo(bx + nx * hw, by + ny * hw); ctx.lineTo(bx - nx * hw, by - ny * hw); ctx.closePath();
        ctx.fillStyle = a.c; ctx.strokeStyle = "rgba(0,0,0,.6)"; ctx.lineWidth = 4; ctx.stroke(); ctx.fill();
      }
      ctx.restore();
      if (a.sw && p >= 0.95 && brk === 0) { // ukršteni mačevi na vrhu
        const q = eo((tt - a.t - 1.2) / 0.35), X = tip[0] + dir[0] * 44, Y = tip[1] + dir[1] * 44, Lm = 34 * (0.4 + 0.6 * q);
        ctx.save(); ctx.globalAlpha = al * cl(q * 1.5); ctx.translate(X, Y); ctx.lineCap = "round";
        for (const sg of [1, -1]) { ctx.save(); ctx.rotate(sg * Math.PI / 4);
          ctx.lineWidth = 10; ctx.strokeStyle = "rgba(0,0,0,.8)"; ctx.beginPath(); ctx.moveTo(0, -Lm); ctx.lineTo(0, Lm); ctx.stroke();
          ctx.lineWidth = 5.5; ctx.strokeStyle = "#eef2f6"; ctx.beginPath(); ctx.moveTo(0, -Lm); ctx.lineTo(0, Lm * 0.62); ctx.stroke();
          ctx.lineWidth = 6; ctx.strokeStyle = "#d9a520"; ctx.beginPath(); ctx.moveTo(-11, Lm * 0.62); ctx.lineTo(11, Lm * 0.62); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, Lm * 0.65); ctx.lineTo(0, Lm); ctx.stroke(); ctx.restore(); }
        ctx.restore();
      }
    }
    // ---------- raspored natpisa: ništa se ne preklapa (kartice, titl, godina > tačke > nazivi država) ----------
    const BKS = [[0, 0, 500, 250, 1], [170, 0, 1580, 150, 1]];
    for (const b of D.BK || []) { const w = cl((tt - b.a) / 0.25) * (1 - cl((tt - b.b) / 0.25)); if (w > 0) BKS.push([b.r[0], b.r[1], b.r[2], b.r[3], w]); }
    const occ = (r) => { const ar = Math.max(1, (r[2] - r[0]) * (r[3] - r[1])); let k = 0;
      for (const b of BKS) { const ix = Math.min(r[2], b[2]) - Math.max(r[0], b[0]), iy = Math.min(r[3], b[3]) - Math.max(r[1], b[1]); if (ix > 0 && iy > 0) k = Math.max(k, b[4] * cl((ix * iy) / (0.12 * ar))); } return k; };
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = "900 28px Montserrat";
    const MKA = [];
    for (const m of D.MK) { const a = cl((tt - m.a) / 0.3) * (1 - cl((tt - m.b) / 0.4)); if (a <= 0) continue; const X = (m.x - x0) * s, Y = (m.y - y0) * s; MKA.push({ m, a, X, Y, tw: ctx.measureText(m.n).width }); }
    MKA.sort((p, q) => q.m.a - p.m.a);
    for (const o of MKA) { const rR = [o.X - 16, o.Y - 19, o.X + 26 + o.tw, o.Y + 19], rL = [o.X - 26 - o.tw, o.Y - 19, o.X + 16, o.Y + 19], kR = occ(rR), kL = kR > 0.05 ? occ(rL) : 1;
      o.L = kL < kR - 0.15; const r = o.L ? rL : rR; o.a *= 1 - (o.L ? kL : kR); if (o.a > 0.02) BKS.push([r[0] - 4, r[1] - 3, r[2] + 4, r[3] + 3, o.a]); }
    ctx.restore();
    // natpisi na mapi ([[L:]])
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
    for (const l of D.LBS || []) { const a = cl((tt - l.t) / 0.35) * (1 - cl((tt - l.e) / 0.35)); if (a <= 0) continue; const X = (l.x - x0) * s, Y = (l.y - y0) * s - 10 * (1 - eo((tt - l.t) / 0.35));
      ctx.font = "italic 900 36px Montserrat"; const tw = ctx.measureText(l.n).width; const r = [X - tw / 2 - 10, Y - 24, X + tw / 2 + 10, Y + 24];
      ctx.globalAlpha = a; ctx.lineWidth = 8; ctx.strokeStyle = "rgba(0,0,0,.85)"; ctx.strokeText(l.n, X, Y); ctx.fillStyle = "#ffe27a"; ctx.fillText(l.n, X, Y); BKS.push([...r, a]); }
    ctx.restore();
    // natpisi (grupe), pretapanje tokom prelaza
    ID(ctx); const LB = {};
    const addL = (gs, w) => { for (const g of gs) { if (!g.lab || !g.an || w <= 0) continue; const key = g.k + "|" + g.lab; const e = (LB[key] = LB[key] || { g, a: 0, x: 0, y: 0, ws: 0 });
      e.a = Math.min(1, e.a + w); e.x += g.an[0] * w; e.y += g.an[1] * w; e.ws += w; if (w >= 0.5) e.g = g; } };
    if (pop) { for (const [gs] of A) addL(gs, 1); } else if (wiping) { addL(OLD, 1 - u); addL(NEW, u); } else addL(NEW, 1);
    const ord = Object.values(LB).sort((p, q) => q.g.ar - p.g.ar);
    for (const { g, a: a0, x: sx, y: sy, ws } of ord) {
      const a = a0 * (1 - ghA); if (a < 0.02) continue; let X = (sx / ws - x0) * s, Y = (sy / ws - y0) * s; if (X < 60 || X > W - 60 || Y < 150 || Y > Hh - 135 || (X < 480 && Y < 240)) continue;
      const ap = g.ar * Math.pow(1920 / wdeg, 2) * 0.62; let fs = Math.min(46, Math.max(18, Math.sqrt(ap) * 0.095));
      const lines_ = g.lab.split(" · "); ctx.font = `900 ${fs.toFixed(1)}px Montserrat`; const lw_ = Math.max(...lines_.map((t_) => ctx.measureText(t_).width)) + 10, lh_ = fs * 1.12 * lines_.length; X = Math.min(W - 24 - lw_ / 2, Math.max(24 + lw_ / 2, X));
      const R_ = (yy) => [X - lw_ / 2, yy - lh_ / 2, X + lw_ / 2, yy + lh_ / 2]; let Yl = Y; const k0 = occ(R_(Y));
      if (k0 > 0.01) { const d_ = lh_ * 1.25, kD = occ(R_(Y + d_)), kU = occ(R_(Y - d_)); Yl = Y + (kD <= kU + 0.3 ? 1 : -1) * d_ * cl(k0 * 2.5); }
      const a2 = a * (1 - occ(R_(Yl))); if (a2 < 0.02) continue; drawLabel(g.lab, X, Yl, fs, a2); BKS.push([...R_(Yl), a2]);
    }
    // stalni nazivi gradova: mala tačka + ime; ne preklapaju se sa ostalim natpisima, gubi se ako je isti grad već označen
    { const nk = (t_) => t_.normalize("NFD").replace(/[^A-Z]/gi, "").toUpperCase(); const act = MKA.filter((o) => o.a > 0.05).map((o) => nk(o.m.n)).concat(Object.values(LB).filter((e) => e.a > 0.1).map((e) => nk(e.g.lab.split(" · ")[0])));
      ctx.font = "800 19px Montserrat"; ctx.textBaseline = "middle";
      for (const c of D.GR || []) { let pu = 0; for (const q of c.pu || []) pu = Math.max(pu, bump(tt, q - 0.1, 0.22, 1.4, 0.6));
        if (c.t === 2 && wdeg > 15 && pu < 0.05) continue; if (act.some((q) => q.includes(nk(c.n)) || nk(c.n).includes(q))) continue;
        const X = (c.x - x0) * s, Y = (c.y - y0) * s; if (X < 30 || X > W - 30 || Y < 160 || Y > Hh - 140) continue;
        const tw = ctx.measureText(c.n).width, rR = [X - 7, Y - 13, X + 14 + tw, Y + 13], rL = [X - 14 - tw, Y - 13, X + 7, Y + 13];
        const kR = occ(rR), kL = kR > 0.05 ? occ(rL) : 1, lf = kL < kR - 0.15, k_ = lf ? kL : kR;
        const a = (1 - ghA) * Math.max(pu, (1 - k_) * (c.t === 2 ? cl((15 - wdeg) / 3) : 1)) * 0.95; if (a < 0.03) continue;
        if (pu > 0.02) { const ph = ((tt * 1.1) % 1); ctx.globalAlpha = a * pu * (1 - ph); ctx.strokeStyle = "#ffd21f"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X, Y, 9 + 26 * ph, 0, 7); ctx.stroke(); }
        ctx.globalAlpha = a; ctx.fillStyle = pu > 0.4 ? "#ffd21f" : "#fff"; ctx.strokeStyle = "rgba(0,0,0,.85)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X, Y, 5 + 3 * pu, 0, 7); ctx.fill(); ctx.stroke();
        ctx.font = `800 ${(19 + 7 * pu).toFixed(1)}px Montserrat`;
        ctx.textAlign = lf ? "right" : "left"; ctx.lineWidth = 5; ctx.strokeStyle = "rgba(0,0,0,.8)"; const tx_ = lf ? X - 11 : X + 11; ctx.strokeText(c.n, tx_, Y + 1); ctx.fillText(c.n, tx_, Y + 1);
        BKS.push([...(lf ? rL : rR), a]); ctx.font = "800 19px Montserrat"; }
      ctx.globalAlpha = 1; }
    // udar (bitka): blesak + talas
    for (const b of D.BL || []) { const q = (tt - b.t) / 1.1; if (q < 0 || q > 1) continue; const X = (b.x - x0) * s, Y = (b.y - y0) * s;
      ctx.save(); const R1 = 40 + 260 * eo(q), gr = ctx.createRadialGradient(X, Y, 0, X, Y, R1); gr.addColorStop(0, `rgba(255,236,200,${(1 - q) * 0.45})`); gr.addColorStop(0.35, `rgba(255,150,40,${(1 - q) * 0.28})`); gr.addColorStop(1, "rgba(255,80,20,0)");
      ctx.fillStyle = gr; ctx.fillRect(X - R1, Y - R1, 2 * R1, 2 * R1); ctx.globalAlpha = (1 - q) * 0.45; ctx.strokeStyle = "#fff3c4"; ctx.lineWidth = 3 * (1 - q) + 1; ctx.beginPath(); ctx.arc(X, Y, 30 + 330 * eo(q), 0, 7); ctx.stroke(); ctx.restore(); }
    // pulsirajuće tačke
    for (const { m, a, X, Y, L: lf } of MKA) { if (a <= 0.02) continue;
      ctx.globalAlpha = a; ctx.fillStyle = "#ff3b3b"; ctx.beginPath(); ctx.arc(X, Y, 10, 0, 7); ctx.fill(); ctx.strokeStyle = "#fff"; ctx.lineWidth = 3; ctx.stroke();
      ctx.strokeStyle = "rgba(255,59,59,.8)"; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X, Y, 14 + 22 * ((tt * 0.9) % 1), 0, 7); ctx.globalAlpha = a * (1 - ((tt * 0.9) % 1)); ctx.stroke();
      ctx.globalAlpha = a; ctx.font = "900 28px Montserrat"; ctx.textAlign = lf ? "right" : "left"; ctx.textBaseline = "middle"; ctx.lineWidth = 6; ctx.strokeStyle = "rgba(0,0,0,.8)"; ctx.fillStyle = "#fff"; const tx_ = lf ? X - 22 : X + 22; ctx.strokeText(m.n, tx_, Y + 1); ctx.fillText(m.n, tx_, Y + 1); }
    ctx.globalAlpha = 1;
    // žetoni vojske: krug sa zastavom i ikonom; izlete, idu putanjom, njišu se, nestanu
    for (const a of D.TK || []) { const q0 = tt - a.t; if (q0 < 0 || tt > a.e + 0.4) continue;
      const P = a.p.map(([x, y]) => [(x - x0) * s, (y - y0) * s]); let Ls = [0]; for (let i = 1; i < P.length; i++) Ls.push(Ls[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
      const u = P.length > 1 ? sm(cl((q0 - 0.25) / a.L)) * Ls[Ls.length - 1] : 0; let X = P[0][0], Y = P[0][1];
      for (let i = 1; i < P.length; i++) if (u <= Ls[i] || i === P.length - 1) { const f = cl((u - Ls[i - 1]) / Math.max(1e-6, Ls[i] - Ls[i - 1])); X = P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f; Y = P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f; break; }
      const pop = q0 < 0.35 ? 1 + 0.35 * Math.sin(Math.PI * cl(q0 / 0.35)) * (1 - cl(q0 / 0.35)) : 1, sc = eo(cl(q0 / 0.25)) * pop * (1 - eo(cl((tt - a.e) / 0.4)));
      const mv = P.length > 1 && q0 > 0.25 && q0 < a.L + 0.25, bob = mv ? Math.sin(tt * 14 + a.t) * 5 : Math.sin(tt * 2.2 + a.t) * 2, R = 52 * sc; if (R <= 0.5) continue;
      const im = IMG["tok_" + a.k]; ctx.save(); ctx.globalAlpha = 1; ctx.shadowColor = "rgba(0,0,0,.55)"; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
      if (im) ctx.drawImage(im, X - R, Y - R + bob, 2 * R, 2 * R); ctx.restore(); }
  }
  function counters(tt) {
    // brojač
    const gg0 = god(tt), gg = gg0 >= 3000 ? gg0 - 2000 : gg0, y = Math.floor(gg + 1e-6); const el = document.getElementById("god_n"); if (el && el.textContent !== String(y)) el.textContent = y; const ed = document.getElementById("god_d"); if (ed) { const r = (D.RD || []).find((q) => Math.abs(q[0] - gg0) < 0.0015); const tx = r ? r[1] : ""; if (ed.textContent !== tx) { ed.textContent = tx; ed.style.opacity = tx ? "1" : "0"; } }
    const bf = document.getElementById("tr_f"); if (bf) bf.style.transform = `scaleX(${cl((gg - 1340) / 700).toFixed(4)})`;
    const bm = document.getElementById("tr_m"); if (bm) bm.style.left = `${(cl((gg - 1340) / 700) * 100).toFixed(3)}%`;
    const bn = document.getElementById("brn"), pp = D.POP.find((p) => tt >= p.t - 0.1 && tt < p.e + 0.9);
    if (bn) { if (pp) { const k = POPN >= 0 ? POPN : pp.k.length; bn.style.opacity = String(cl((tt - pp.t + 0.1) / 0.25) * (1 - cl((tt - pp.e - 0.5) / 0.4))); const e2 = document.getElementById("brn_n"); if (e2.textContent !== "+" + k) e2.textContent = "+" + k; } else bn.style.opacity = "0"; }
    }
  function drawLabel(txt, X, Y, fs, a, cc) {
    const c = cc || ctx; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = a; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.fillStyle = "#fff"; c.strokeStyle = "rgba(0,0,0,.85)";
    const tx = txt.split(" · "); tx.forEach((ln, i) => { const f2 = i ? fs * 0.62 : fs; c.font = `900 ${f2.toFixed(1)}px Montserrat`; c.lineWidth = Math.max(3.5, f2 * 0.26); const yy = Y + (i - (tx.length - 1) / 2) * fs * 1.12; c.strokeText(ln, X, yy); c.fillText(ln, X, yy); });
    c.restore();
  }
  // brodić sa zastavicom (strelice i svetska mapa)
  function shipAt(c, X, Y, dx, im, S, tt, ph) {
    const fx = dx < 0 ? -1 : 1, bob = Math.sin(tt * 3.2 + ph) * 3; c.save(); c.translate(X, Y + bob); c.scale(fx * S, S); c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 8;
    c.beginPath(); c.moveTo(-36, -2); c.lineTo(38, -2); c.lineTo(26, 15); c.lineTo(-26, 15); c.closePath(); c.fillStyle = "#4a2c16"; c.fill(); c.shadowBlur = 0; c.lineWidth = 2.5; c.strokeStyle = "#1a0e05"; c.stroke();
    c.fillStyle = "#d9a520"; c.fillRect(-30, 2, 60, 3); c.beginPath(); c.moveTo(-2, -2); c.lineTo(-2, -64); c.lineWidth = 4; c.strokeStyle = "#2b1d0e"; c.stroke();
    c.beginPath(); c.moveTo(-6, -58); c.quadraticCurveTo(-30, -34, -6, -10); c.closePath(); c.fillStyle = "#f1ece0"; c.fill(); c.lineWidth = 1.5; c.strokeStyle = "rgba(0,0,0,.5)"; c.stroke();
    if (im) { c.save(); if (fx < 0) c.scale(-1, 1); c.fillStyle = "#fff"; c.fillRect(0, -66, 46, 30); c.drawImage(im, 2, -64, 42, 26); c.restore(); }
    c.restore();
  }
  // tačka na putanji (deo dužine f)
  function along(Q, f) { let Lt = 0; const sg = []; for (let i = 1; i < Q.length; i++) { const l = Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]); sg.push(l); Lt += l; }
    let rem = Lt * cl(f); for (let i = 1; i < Q.length; i++) { const l = sg[i - 1] || 1e-6; if (rem <= l || i === Q.length - 1) { const g = cl(rem / l); return [Q[i - 1][0] + (Q[i][0] - Q[i - 1][0]) * g, Q[i - 1][1] + (Q[i][1] - Q[i - 1][1]) * g, (Q[i][0] - Q[i - 1][0]) / l, (Q[i][1] - Q[i - 1][1]) / l]; } rem -= l; }
    return [Q[0][0], Q[0][1], 1, 0]; }
  function partial(Q, f) { const out = [Q[0]]; let Lt = 0; for (let i = 1; i < Q.length; i++) Lt += Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]); let rem = Lt * cl(f);
    for (let i = 1; i < Q.length && rem > 0; i++) { const l = Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]), g = Math.min(1, rem / l); out.push([Q[i - 1][0] + (Q[i][0] - Q[i - 1][0]) * g, Q[i - 1][1] + (Q[i][1] - Q[i - 1][1]) * g]); rem -= l; } return out; }
  // ---------- svetska mapa (Amerika, Timur) ----------
  function drawWorld(tt, a) {
    const WIm = IMG.__svet; if (!WIm) return;
    let [wx, wy, ww] = wcam(tt); ww *= 1 + 0.7 * (1 - a); wx += ww * 0.01 * Math.sin(tt * 0.23); wy += ww * 0.007 * Math.cos(tt * 0.19);
    const SW = D.SVW || [4096, 2304]; ww = Math.min(ww, SW[0], SW[1] * W / Hh); wx = Math.min(Math.max(wx, ww / 2), SW[0] - ww / 2); wy = Math.min(Math.max(wy, ww * Hh / W / 2), SW[1] - ww * Hh / W / 2);
    const s = W / ww, x0 = wx - ww / 2, y0 = wy - ww * Hh / W / 2, c = a >= 0.999 ? ctx : wlx, P = (p) => [(p[0] - x0) * s, (p[1] - y0) * s], WTw = () => c.setTransform(s, 0, 0, s, -x0 * s, -y0 * s);
    c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = "#0b1a2a"; c.fillRect(0, 0, W, Hh); WTw(); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(WIm, 0, 0);
    for (const q of D.SVD || []) { const im = IMG["__" + q.f]; if (!im || q.x > x0 + ww || q.x + q.w < x0 || q.y > y0 + ww * Hh / W || q.y + q.h < y0) continue; const fa = cl((s - 1.25) / 0.6); if (fa <= 0) continue;
      c.globalAlpha = fa; c.drawImage(im, q.x, q.y, q.w, q.h); c.globalAlpha = 1; }
    c.fillStyle = "rgba(8,16,26,.26)"; c.fillRect(x0, y0, ww, ww * Hh / W);
    const labs = [];
    for (const A of D.WA || []) { if (tt < A.t || tt > A.e + 0.5) continue; const q = eo((tt - A.t) / 1.3), al = 1 - cl((tt - A.e) / 0.5); const pth = path(A.R), R = Math.hypot(A.b[2] - A.b[0], A.b[3] - A.b[1]) * 1.1;
      c.save(); WTw(); c.clip(pth); const cp = new Path2D(); cp.arc(A.o[0], A.o[1], Math.max(0.01, R * q), 0, 7); c.clip(cp); c.globalAlpha = 0.66 * al; const im = IMG[A.fl];
      const bw_ = (A.b[2] - A.b[0]) * s;
      if (im && bw_ > 900) { const pt = c.createPattern(im, "repeat"), k_ = 900 / im.width / s; pt.setTransform(new DOMMatrix([k_, 0, 0, k_, A.c[0], A.c[1]])); c.fillStyle = pt; c.fill(pth); }
      else if (im) c.drawImage(im, A.b[0], A.b[1], A.b[2] - A.b[0], A.b[3] - A.b[1]); else { c.fillStyle = "#c8102e"; c.fill(pth); } c.restore();
      c.save(); WTw(); c.globalAlpha = al * q; c.strokeStyle = "#fff"; c.lineWidth = 2.6 / s; c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 5; c.stroke(pth); c.restore();
      if (A.lab) { const [X, Y] = P(A.c); labs.push([A.lab, X, Y, 40, al * cl(q * 1.4)]); } }
    c.setTransform(1, 0, 0, 1, 0, 0);
    for (const g of D.WG || []) { if (tt < g.t) continue; const al = cl((tt - g.t) / 0.4) * (1 - cl((tt - g.e) / 0.4)); if (al <= 0) continue; const Q = g.p.map(P);
      c.save(); c.globalAlpha = al * 0.8; c.setLineDash([10, 9]); c.lineWidth = 3; c.strokeStyle = "#ffd21f"; c.beginPath(); Q.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.stroke(); c.setLineDash([]);
      g.n.forEach((n, i) => { const f = ((tt - g.t) / 4.0 + i / g.n.length) % 1, [X, Y] = along(Q, f); c.font = "900 20px Montserrat"; const tw = c.measureText(n).width + 24; c.globalAlpha = al * cl(f / 0.08) * cl((1 - f) / 0.08);
        c.fillStyle = "rgba(10,14,20,.88)"; c.beginPath(); c.roundRect(X - tw / 2, Y - 17, tw, 34, 17); c.fill(); c.strokeStyle = "#ffd21f"; c.lineWidth = 2.5; c.stroke(); c.fillStyle = "#ffd21f"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(n, X, Y + 1); });
      c.restore(); }
    for (const r of D.WR || []) { if (tt < r.t) continue; const al = 1 - cl((tt - r.e) / 0.5); if (al <= 0) continue; const p = eo((tt - r.t) / r.L), Q = r.p.map(P), pts = partial(Q, p), tip = pts[pts.length - 1], [, , dx, dy] = along(Q, Math.max(0.001, p));
      c.save(); c.globalAlpha = al; c.lineCap = "round"; c.lineJoin = "round"; const st = (w, col) => { c.beginPath(); pts.forEach((q, i) => (i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]))); c.lineWidth = w; c.strokeStyle = col; c.stroke(); };
      if (r.k === "dash") { c.setLineDash([16, 12]); st(8, "rgba(0,0,0,.5)"); st(4, r.c); c.setLineDash([]); c.fillStyle = r.c; c.beginPath(); c.arc(tip[0], tip[1], 7, 0, 7); c.fill(); }
      else if (r.k === "ship") { c.setLineDash([16, 12]); st(9, "rgba(0,0,0,.45)"); st(4.5, "rgba(255,255,255,.9)"); c.setLineDash([]);
        const n = r.fl === "du" ? 3 : 1; for (let j = n - 1; j >= 0; j--) { const [X, Y, ddx] = along(Q, Math.max(0.001, p - j * 0.025)); if (p - j * 0.025 <= 0) continue; shipAt(c, X + j * 6, Y + j * 14, ddx, IMG[r.fl], j ? 1.0 : 1.3, tt, j * 1.7 + r.t); } }
      else { c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 10; st(20, "rgba(0,0,0,.55)"); c.shadowBlur = 0; st(12, r.c); const nx = -dy, ny = dx, bx = tip[0] - dx * 38, by = tip[1] - dy * 38;
        c.beginPath(); c.moveTo(tip[0] + dx * 12, tip[1] + dy * 12); c.lineTo(bx + nx * 26, by + ny * 26); c.lineTo(bx - nx * 26, by - ny * 26); c.closePath(); c.fillStyle = r.c; c.strokeStyle = "rgba(0,0,0,.6)"; c.lineWidth = 4; c.stroke(); c.fill();
        const im = IMG["tok_" + r.fl]; if (im) { const [X, Y] = along(Q, Math.max(0.001, p * 0.92)); c.shadowColor = "rgba(0,0,0,.55)"; c.shadowBlur = 14; c.drawImage(im, X - 46, Y - 46 + Math.sin(tt * 14) * 4, 92, 92); c.shadowBlur = 0; } }
      c.restore(); if (r.lab && p > 0.15) labs.push([r.lab, tip[0], tip[1] - 64, 26, al * cl((p - 0.15) / 0.2)]); }
    for (const m of D.WM || []) { const al = cl((tt - m.t) / 0.3) * (1 - cl((tt - m.e) / 0.4)); if (al <= 0) continue; const [X, Y] = P(m.p);
      c.save(); c.globalAlpha = al; c.fillStyle = "#ff3b3b"; c.beginPath(); c.arc(X, Y, 11, 0, 7); c.fill(); c.strokeStyle = "#fff"; c.lineWidth = 3; c.stroke(); const ph = (tt * 0.9) % 1;
      c.globalAlpha = al * (1 - ph); c.strokeStyle = "rgba(255,59,59,.85)"; c.beginPath(); c.arc(X, Y, 15 + 24 * ph, 0, 7); c.stroke(); c.globalAlpha = al;
      const im = IMG[m.fl]; let tx = X + 24; if (im) { c.fillStyle = "#fff"; c.fillRect(tx - 2, Y - 18, 52, 36); c.drawImage(im, tx, Y - 16, 48, 32); tx += 58; }
      c.font = "900 30px Montserrat"; c.textAlign = "left"; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = 7; c.strokeStyle = "rgba(0,0,0,.85)"; c.strokeText(m.n, tx, Y + 1); c.fillStyle = "#fff"; c.fillText(m.n, tx, Y + 1); c.restore(); }
    for (const l of D.WL || []) { const al = cl((tt - l.t) / 0.35) * (1 - cl((tt - l.e) / 0.4)); if (al <= 0) continue; const [X, Y] = P(l.p);
      c.save(); c.globalAlpha = al; c.font = "italic 900 40px Montserrat"; c.textAlign = "center"; c.textBaseline = "middle"; c.lineJoin = "round"; c.lineWidth = 9; c.strokeStyle = "rgba(0,0,0,.85)"; c.strokeText(l.n, X, Y); c.fillStyle = "#ffe27a"; c.fillText(l.n, X, Y); c.restore(); }
    for (const [tx, X, Y, fs, al] of labs) drawLabel(tx, X, Y, fs, al, c);
    if (c !== ctx) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a; ctx.drawImage(WLc, 0, 0); ctx.globalAlpha = 1; }
  }
  window.__draw = draw; window.__god = god;
  const fonts = document.fonts ? Promise.all(["900 40px Montserrat", "800 20px Montserrat"].map((f) => document.fonts.load(f))).catch(() => 0) : Promise.resolve();
  Promise.all([fonts, load("assets/sat/maska.png").then((im) => (MASK = im))]
    .concat(D.FL.map((k) => load("assets/fl/" + k + ".png").then((im) => (IMG[k] = im))))
    .concat([].concat(...Object.values(D.ST).map(() => [])), D.EV.filter((e) => e.F).map((e) => load("assets/pl/" + e.F.f).then((im) => { const c = document.createElement("canvas"); c.width = e.F.w; c.height = e.F.h; const x = c.getContext("2d", { willReadFrequently: true });
      x.drawImage(im, 0, 0); const r = x.getImageData(0, 0, c.width, c.height).data, v = new Float32Array(c.width * c.height); for (let i = 0; i < v.length; i++) v[i] = (r[4 * i] * 256 + r[4 * i + 1]) / 65535;
      const id = x.createImageData(c.width, c.height); for (let i = 0; i < v.length; i++) { id.data[4 * i] = 255; id.data[4 * i + 1] = 255; id.data[4 * i + 2] = 255; } const rc = document.createElement("canvas"); rc.width = c.width; rc.height = c.height; const rx = rc.getContext("2d"), rid = rx.createImageData(c.width, c.height);
      for (let i = 0; i < v.length; i++) { rid.data[4 * i] = 255; rid.data[4 * i + 1] = 238; rid.data[4 * i + 2] = 190; } PL[e.F.f] = { c, x, v, id, rc, rx, rid, rd: rid.data }; })))
    .concat((D.WIN || []).length ? [load("assets/sat/svet.jpg").then((im) => (IMG.__svet = im))].concat((D.SVD || []).map((q) => load("assets/sat/" + q.f).then((im) => (IMG["__" + q.f] = im)))) : [])
    .concat(D.T8.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im))), D.T9.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im)))))
    .then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
