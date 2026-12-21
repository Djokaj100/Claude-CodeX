// Animirana mapa Japana (overlay) — sve je funkcija vremena t.
(function () {
  const CITY = { aomori: [140.74, 40.82, "AOMORI"], akita: [140.1, 39.72, "AKITA"], tokyo: [139.69, 35.69, "TOKYO"], abashiri: [144.27, 44.02, "ABASHIRI"], sapporo: [141.35, 43.06, "SAPPORO"], fuchu: [139.48, 35.67, "FUCHU"] };
  const cv = document.getElementById("mapa"); const g = cv.getContext("2d"); g.lineJoin = "round"; const Wd = 1920, Hd = 1080;
  const merc = (lon, lat) => [lon, (180 / Math.PI) * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360))];
  const POLY = (window.MAPA || []).map((p) => ({ n: p.n, r: p.r.map(([x, y]) => merc(x, y)) }));
  const nc = document.createElement("canvas"); nc.width = nc.height = 256; const ng = nc.getContext("2d");
  for (let i = 0; i < 2600; i++) { const v = Math.random(); ng.fillStyle = v > 0.5 ? `rgba(255,250,235,${Math.random() * 0.16})` : `rgba(90,70,40,${Math.random() * 0.14})`; const r = 2 + Math.random() * 7; ng.beginPath(); ng.arc(Math.random() * 256, Math.random() * 256, r, 0, 7); ng.fill(); }
  const PAT = g.createPattern(nc, "repeat");
  const ease = (x) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
  const lerp = (a, b, u) => a + (b - a) * u;
  function view(cx, cy, span) { const s = Wd / span; return { s, f: ([x, y]) => [Wd / 2 + (x - cx) * s, Hd / 2 - (y - cy) * s] }; }
  function drawBase(V, u) {
    const sea = g.createRadialGradient(Wd / 2, Hd / 2, 100, Wd / 2, Hd / 2, 1200); sea.addColorStop(0, "#14283c"); sea.addColorStop(1, "#060c14");
    g.fillStyle = sea; g.fillRect(0, 0, Wd, Hd);
    // mreža (graticule)
    g.strokeStyle = "rgba(140,180,220,0.10)"; g.lineWidth = 1;
    for (let lon = 110; lon <= 160; lon += 2) { const a = V.f(merc(lon, 20)), b = V.f(merc(lon, 55)); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    for (let lat = 20; lat <= 55; lat += 2) { const a = V.f(merc(100, lat)), b = V.f(merc(170, lat)); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    // kopno: senka, ispuna, obala
    for (const pass of [0, 1, 2]) {
      for (const p of POLY) {
        const jp = p.n === "Japan";
        g.beginPath(); let first = true;
        for (const q of p.r) { const [x, y] = V.f(q); if (first) { g.moveTo(x, y); first = false; } else g.lineTo(x, y); }
        g.closePath();
        if (pass === 0) { g.save(); g.translate(0, 6); g.fillStyle = "rgba(0,0,0,0.45)"; g.fill(); g.restore(); }
        else if (pass === 1) { g.fillStyle = jp ? "#d8ccae" : "#6f6a5e"; g.fill(); g.fillStyle = PAT; g.fill(); }
        else { g.strokeStyle = jp ? "rgba(255,248,230,0.9)" : "rgba(200,200,190,0.35)"; g.lineWidth = jp ? 1.6 : 1; g.stroke(); }
      }
    }
    // obalni talasi
    g.globalAlpha = 0.18; g.strokeStyle = "#9fc6e8"; g.lineWidth = 1;
    for (const p of POLY) { if (p.n !== "Japan" || p.r.length < 30) continue; g.save(); g.translate(0, 0); g.beginPath(); let first = true; for (const q of p.r) { const [x, y] = V.f(q); if (first) { g.moveTo(x, y); first = false; } else g.lineTo(x, y); } g.closePath(); g.lineWidth = 7; g.stroke(); g.restore(); }
    g.globalAlpha = 1;
  }
  function city(V, k, a, big, pulse) {
    const c = CITY[k]; const [x, y] = V.f(merc(c[0], c[1]));
    g.globalAlpha = a;
    if (pulse > 0) { for (let i = 0; i < 2; i++) { const ph = (pulse + i * 0.5) % 1; g.strokeStyle = `rgba(230,60,40,${(1 - ph) * 0.8})`; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 10 + ph * 46, 0, 7); g.stroke(); } }
    g.fillStyle = big ? "#e23c28" : "#f4efe4"; g.strokeStyle = "#1a1410"; g.lineWidth = 3; g.beginPath(); g.arc(x, y, big ? 11 : 6, 0, 7); g.fill(); g.stroke();
    g.font = `900 ${big ? 46 : 26}px Nunito, sans-serif`; g.textAlign = "left"; g.lineWidth = big ? 8 : 5; g.strokeStyle = "rgba(10,10,14,0.85)";
    g.strokeText(c[2], x + (big ? 22 : 14), y + (big ? 16 : 9)); g.fillStyle = big ? "#ffffff" : "rgba(255,255,255,0.85)"; g.fillText(c[2], x + (big ? 22 : 14), y + (big ? 16 : 9));
    g.globalAlpha = 1;
  }
  function route(V, a, b, u, faint) {
    const A = merc(CITY[a][0], CITY[a][1]), B = merc(CITY[b][0], CITY[b][1]);
    const mx = (A[0] + B[0]) / 2 + (B[1] - A[1]) * 0.25, my = (A[1] + B[1]) / 2 - (B[0] - A[0]) * 0.25;
    const N = 60, n = Math.max(1, Math.floor(N * u)); const pts = [];
    for (let i = 0; i <= n; i++) { const s = (i / N); const x = (1 - s) * (1 - s) * A[0] + 2 * (1 - s) * s * mx + s * s * B[0]; const y = (1 - s) * (1 - s) * A[1] + 2 * (1 - s) * s * my + s * s * B[1]; pts.push(V.f([x, y])); }
    g.lineCap = "round";
    if (!faint) { g.strokeStyle = "rgba(230,60,40,0.35)"; g.lineWidth = 14; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); }
    g.setLineDash(faint ? [8, 10] : [18, 12]); g.lineDashOffset = 0;
    g.strokeStyle = faint ? "rgba(230,90,70,0.45)" : "#e8402c"; g.lineWidth = faint ? 3 : 6; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); g.setLineDash([]);
    if (!faint && u > 0.02 && u < 0.999) { const p = pts[pts.length - 1], q = pts[Math.max(0, pts.length - 3)]; const ang = Math.atan2(p[1] - q[1], p[0] - q[0]);
      g.save(); g.translate(p[0], p[1]); g.rotate(ang); g.fillStyle = "#e8402c"; g.beginPath(); g.moveTo(14, 0); g.lineTo(-10, -11); g.lineTo(-10, 11); g.closePath(); g.fill(); g.restore(); }
  }
  window.drawMap = function (t) {
    g.lineJoin = "round"; g.miterLimit = 2;
    const M = window.MAP_PLAN || []; let m = null;
    for (const x of M) if (t >= x.t0 - 0.35 && t < x.t1 + 0.75) { m = x; break; }
    if (!m) { cv.style.opacity = 0; return; }
    const op = t < m.t0 ? ease((t - m.t0 + 0.35) / 0.35) : t > m.t1 ? 1 - ease((t - m.t1) / 0.75) : 1;
    cv.style.opacity = op;
    const u = Math.max(0, Math.min(1, (t - m.t0) / (m.t1 - m.t0)));
    const to = CITY[m.to], from = m.from ? CITY[m.from] : null;
    const routeU = from ? ease(u / 0.5) : 1;
    const zoomU = ease((u - (from ? 0.42 : 0.15)) / (from ? 0.58 : 0.85));
    const zEnd = t > m.t1 ? 1 + (t - m.t1) * 2.2 : 1;
    const c0 = from ? merc((from[0] + to[0]) / 2, (from[1] + to[1]) / 2) : merc(m.c0 ? m.c0[0] : 138, m.c0 ? m.c0[1] : 38);
    const span0 = m.span0 || (from ? Math.max(9, Math.abs(from[0] - to[0]) * 2.2, Math.abs(from[1] - to[1]) * 3.4) : 24);
    const c1 = merc(to[0], to[1]); const span1 = (m.span1 || 3.2) / zEnd;
    const span = Math.exp(lerp(Math.log(span0), Math.log(span1), zoomU));
    const V = view(lerp(c0[0], c1[0], zoomU), lerp(c0[1], c1[1], zoomU), span);
    drawBase(V, u);
    for (const leg of m.past || []) route(V, leg[0], leg[1], 1, true);
    for (const k of m.known || []) if (k !== m.to && k !== m.from) city(V, k, 0.7, false, 0);
    if (from) { route(V, m.from, m.to, routeU, false); city(V, m.from, 1, false, 0); }
    city(V, m.to, from ? ease((u - 0.4) / 0.12) : ease(u / 0.12), true, (t * 0.9) % 1);
    // naslov
    g.globalAlpha = ease((u - 0.05) / 0.1);
    g.textAlign = "right"; g.font = "900 28px Nunito, sans-serif"; g.fillStyle = "rgba(255,255,255,0.75)"; g.fillText(m.kicker || "JAPAN", 1800, 902);
    g.font = "900 72px Nunito, sans-serif"; g.lineWidth = 10; g.strokeStyle = "rgba(6,10,16,0.8)"; g.strokeText(m.title, 1800, 978); g.fillStyle = "#ffffff"; g.fillText(m.title, 1800, 978);
    g.fillStyle = "#e23c28"; g.fillRect(1680, 996, 120, 7);
    g.globalAlpha = 1;
    const vg = g.createRadialGradient(Wd / 2, Hd / 2, 500, Wd / 2, Hd / 2, 1150); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.55)"); g.fillStyle = vg; g.fillRect(0, 0, Wd, Hd);
  };
})();
