// Granice Balkana v2: satelit + zastave država po granicama; glatki prelazi (razlivanje iz tačke), duhovi carstava, iskakanje država, isticanja, strelice
(function () {
  const D = window.__DATA, W = 1920, Hh = 1080, cv = document.getElementById("mapa"), ctx = cv.getContext("2d");
  const cl = (x) => Math.min(1, Math.max(0, x)), sm = (x) => { x = cl(x); return x * x * (3 - 2 * x); }, eo = (x) => 1 - Math.pow(1 - cl(x), 3);
  const PXD = 256 * 256 / 360;
  const load = (s) => new Promise((r, j) => { const i = new Image(); i.onload = () => (i.decode ? i.decode().then(() => r(i), () => r(i)) : r(i)); i.onerror = () => j(new Error(s)); i.src = s; });
  const path = (rings) => { const p = new Path2D(); for (const r of rings) { if (r.length < 2) continue; p.moveTo(r[0][0], r[0][1]); for (let i = 1; i < r.length; i++) p.lineTo(r[i][0], r[i][1]); p.closePath(); } return p; };
  const mk = () => { const c = document.createElement("canvas"); c.width = W; c.height = Hh; return [c, c.getContext("2d")]; };
  const [FLc, fl] = mk(), [OLc, ol] = mk(), [NWc, nw] = mk();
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
    if (!MASK) return; const tt = t + D.T0;
    let [cx, cy, vw] = cam(tt); vw *= 1 + 0.005 * Math.sin(tt * 0.5);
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
    if (wiping) {
      if (ev.lq && ev.fa != null) { const q = u * u * (3 - 2 * u); rr = ev.f0 + (ev.R - ev.f0) * (0.8 * u + 0.2 * q); const sd = ev.t * 1.7;
        A = [[OLD, frontP(ev.O, ev.fa, rr, ev.R, tt, sd, 1)], [NEW, frontP(ev.O, ev.fa, rr, ev.R, tt, sd, -1)]]; }
      else if (ev.lq) { const sd = ev.t * 1.7, q = u * u * (3 - 2 * u); rr = ev.R * 1.25 * (ev.m === "g" ? q : 1 - q);
        A = ev.m === "g" ? [[OLD, outsideB(ev.O[0], ev.O[1], rr, V, sd, tt)], [NEW, circB(ev.O[0], ev.O[1], rr, sd, tt)]] : [[NEW, outsideB(ev.O[0], ev.O[1], rr, V, sd, tt)], [OLD, circB(ev.O[0], ev.O[1], rr, sd, tt)]]; }
      else if (ev.m === "g") { rr = ev.R * eo(u); A = [[OLD, outside(ev.O[0], ev.O[1], rr, V)], [NEW, circ(ev.O[0], ev.O[1], rr)]]; }
      else { rr = ev.R * (1 - eo(u)); A = [[NEW, outside(ev.O[0], ev.O[1], rr, V)], [OLD, circ(ev.O[0], ev.O[1], rr)]]; }
    } else A = [[NEW, null]];
    // iskakanje država (uvod)
    const pop = D.POP.find((p) => tt >= p.t && tt < p.e);
    let popN = -1;
    if (pop) {
      const L = pop.k.length, span = Math.max(0.5, pop.e - pop.t - 0.35); A = []; popN = 0;
      pop.k.forEach((k, i) => { const g = NEW.find((q) => q.f === k); const ts = pop.t + (i * span) / L; if (!g || !g.an || tt < ts) return; popN++;
        const v = eo((tt - ts) / 0.4), R = Math.max(g.r ? Math.hypot(g.r[2], g.r[3]) * 0.6 : 300, 200); A.push([[g], circ(g.an[0], g.an[1], R * v)]); });
    }
    const FF = wiping && ev.F && PL[ev.F.f] ? ev.F : null; let MK = null;
    RO = null;
    if (FF) { const q = 0.5 - 0.5 * Math.cos(Math.PI * u); MK = plMask(FF, q); A = [[OLD, null]]; RO = {};
      for (const g of NEW) { const o = OLD.find((h) => h.k === g.k); if (o && o.r && g.r) RO[g.k] = g.bg ? o.r.map((v, i) => v + (g.r[i] - v) * q) : g.r; } }
    const mdraw = (c) => { WT(c); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = "high"; c.drawImage(MK, FF.x, FF.y, FF.w * FF.st, FF.h * FF.st); };
    ID(fl); fl.clearRect(0, 0, W, Hh); WT(fl); for (const [gs, cp] of A) fills(fl, gs, cp);
    if (MK) { ID(nw); nw.clearRect(0, 0, W, Hh); WT(nw); fills(nw, NEW, null); nw.globalCompositeOperation = "destination-in"; mdraw(nw); nw.globalCompositeOperation = "source-over";
      ID(fl); fl.globalCompositeOperation = "destination-out"; mdraw(fl); fl.globalCompositeOperation = "source-over"; ID(fl); fl.drawImage(NWc, 0, 0); WT(fl); }
    fl.globalCompositeOperation = "destination-in"; fl.drawImage(MASK, 0, 0, D.MW, D.MH); fl.globalCompositeOperation = "source-over";
    ID(ctx); ctx.globalAlpha = 0.74; ctx.drawImage(FLc, 0, 0); ctx.globalAlpha = 1;
    ID(ol); ol.clearRect(0, 0, W, Hh); WT(ol); ol.shadowColor = "rgba(0,0,0,.6)"; ol.shadowBlur = 5;
    for (const [gs, cp] of A) lines(ol, gs, cp, lw);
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
      st(10, "rgba(8,22,38,.55)", 0); st(5.5, "#2c6488", 0); st(1.8, "#78a9c4", 0);
      if (p > 0.5) { const m = P[Math.floor(P.length / 2)], a2 = cl((p - 0.5) / 0.4); ctx.globalAlpha = al * a2; ctx.font = "italic 800 30px Montserrat"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.lineJoin = "round";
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
    // brojač
    const gg0 = god(tt), gg = gg0 >= 3000 ? gg0 - 2000 : gg0, y = Math.floor(gg + 1e-6); const el = document.getElementById("god_n"); if (el && el.textContent !== String(y)) el.textContent = y; const ed = document.getElementById("god_d"); if (ed) { const r = (D.RD || []).find((q) => Math.abs(q[0] - gg0) < 0.0015); const tx = r ? r[1] : ""; if (ed.textContent !== tx) { ed.textContent = tx; ed.style.opacity = tx ? "1" : "0"; } }
    const bf = document.getElementById("tr_f"); if (bf) bf.style.transform = `scaleX(${cl((gg - 1340) / 700).toFixed(4)})`;
    const bm = document.getElementById("tr_m"); if (bm) bm.style.left = `${(cl((gg - 1340) / 700) * 100).toFixed(3)}%`;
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
    .concat([].concat(...Object.values(D.ST).map(() => [])), D.EV.filter((e) => e.F).map((e) => load("assets/pl/" + e.F.f).then((im) => { const c = document.createElement("canvas"); c.width = e.F.w; c.height = e.F.h; const x = c.getContext("2d", { willReadFrequently: true });
      x.drawImage(im, 0, 0); const r = x.getImageData(0, 0, c.width, c.height).data, v = new Float32Array(c.width * c.height); for (let i = 0; i < v.length; i++) v[i] = (r[4 * i] * 256 + r[4 * i + 1]) / 65535;
      const id = x.createImageData(c.width, c.height); for (let i = 0; i < v.length; i++) { id.data[4 * i] = 255; id.data[4 * i + 1] = 255; id.data[4 * i + 2] = 255; } const rc = document.createElement("canvas"); rc.width = c.width; rc.height = c.height; const rx = rc.getContext("2d"), rid = rx.createImageData(c.width, c.height);
      for (let i = 0; i < v.length; i++) { rid.data[4 * i] = 255; rid.data[4 * i + 1] = 238; rid.data[4 * i + 2] = 190; } PL[e.F.f] = { c, x, v, id, rc, rx, rid, rd: rid.data }; })))
    .concat(D.T8.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im))), D.T9.map((T) => load("assets/sat/" + T.f).then((im) => (T.im = im)))))
    .then(() => { draw(0); window.__mapResolve && window.__mapResolve(); }, (e) => window.__mapReject && window.__mapReject(e));
})();
