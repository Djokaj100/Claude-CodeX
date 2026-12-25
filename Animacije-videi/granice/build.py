# "Granice Balkana kroz svaku godinu" (1920x1080): glas -> vreme; oznake iz scenarija -> brojač, kamera, kartice, tačke; strane p0..pN
import json, os, re, math, html, shutil, datetime, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); FPS = 30
D = json.load(open("sadrzaj.json")); G = json.load(open("data/granice.json")); Z8, Z9 = G["Z8"], G["Z9"]
R0 = 20037508.342789244; PXD = 256 * 256 / 360
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
def fy(d):  # datum -> decimalna godina
    d = datetime.date.fromisoformat(d); a = datetime.date(d.year, 1, 1); return d.year + (d - a).days / ((datetime.date(d.year + 1, 1, 1) - a).days)
# ---------- delovi i reči ----------
def parse(src):
    toks, marks, pend = [], [], []
    for m in re.finditer(r"\[\[(.*?)\]\]|(\S+)", src):
        if m.group(1) is not None: pend.append(m.group(1))
        else:
            for p in pend: marks.append((len(toks), p))
            pend = []; toks.append(m.group(2))
    for p in pend: marks.append((len(toks) - 1, p))
    return toks, marks
segs = []; t = 0.0
for i, x in enumerate(D["delovi"]):
    k = x["id"]; toks, marks = parse(x["src"]); f = f"glas/{k}.wav"
    if os.path.exists(f) and os.path.exists(f"glas/{k}.json"):
        a, r = sf.read(f); n = len(a) / r; W = json.load(open(f"glas/{k}.json"))["words"]; est = False
    else:  # glas još nije snimljen: procena 0.42 s po reči
        W = [[j * 0.42, j * 0.42 + 0.36, w] for j, w in enumerate(toks)]; n = len(toks) * 0.42 + 0.2; est = True
    assert len(W) == len(toks), (k, len(W), len(toks))
    pre = 0.4 if k == "hook" else 0.8; post = 3.8 if k == "outro" else 0.55
    s = {"key": k, "start": round(t, 3), "vo": round(t + pre, 3), "vo_dur": round(n, 3), "dur": round(pre + n + post, 3), "est": est, "toks": toks, "marks": marks,
         "w": [[round(t + pre + a, 3), round(t + pre + b, 3)] for a, b, _ in W]}
    segs.append(s); t += s["dur"]
DUR = round(t, 3)
# ---------- sidra brojača, kamera, kartice, tačke ----------
ANC, CAMK, CARDS, MKS = [], [], [], []
for s in segs:
    for ti, m in s["marks"]:
        tw = s["w"][ti][0]; typ, val = m.split(":", 1)
        if typ in ("Y", "D", "S"): ANC.append([tw, round(fy(val), 5), 1 if typ == "D" else 0, 1 if typ == "S" else 0])
        elif typ == "K":
            lo, la, w = map(float, val.split(",")); x, y = px(lo, la); CAMK.append([tw, x, y, w * PXD])
        elif typ == "C":
            a, b = (val.split("|") + [""])[:2]; CARDS.append({"t": tw, "a": a, "b": b, "big": a in ("GRANICE BALKANA", "37 GODINA")})
        elif typ == "M":
            lo, la, nm, do = val.split(","); x, y = px(float(lo), float(la)); MKS.append({"a": tw, "do": fy(do), "x": round(x, 1), "y": round(y, 1), "n": nm})
ANC.sort(key=lambda a: a[0])
if ANC[0][0] > 0: ANC.insert(0, [0, ANC[0][1], 0, 0])
def god(t):
    if t <= ANC[0][0]: return ANC[0][1]
    for a, b in zip(ANC, ANC[1:]):
        if t < b[0]:
            if b[2]: return a[1]
            g = b[0] - a[0]; ts = a[0] if b[3] else b[0] - min(2.6, 0.7 * g)
            return a[1] if t <= ts else a[1] + (b[1] - a[1]) * (t - ts) / max(1e-6, b[0] - ts)
    return ANC[-1][1]
# kamera: pokret kreće 0.3 s pre reči i traje do 2 s (kraće ako sledeći dolazi ranije)
CAMK.sort(key=lambda c: c[0]); CAM = [[0] + CAMK[0][1:]]
for i, c in enumerate(CAMK):
    nxt = CAMK[i + 1][0] if i + 1 < len(CAMK) else DUR; a = max(CAM[-1][0] + 0.05, c[0] - 0.3); b = min(a + 2.0, nxt - 0.35); b = max(b, a + 0.6)
    p = CAM[-1][1:]; CAM.append([round(a, 3)] + p); dist = math.hypot(c[1] - p[0], c[2] - p[1])
    if dist > 0.9 * max(p[2], c[3]) and b - a > 1.0:  # dug skok: odzumiraj na pola puta
        CAM.append([round((a + b) / 2, 3), (p[0] + c[1]) / 2, (p[1] + c[2]) / 2, min(21 * PXD, max(p[2], c[3], dist * 1.15))])
    CAM.append([round(b, 3)] + c[1:])
for m in MKS:
    tb = next((k / FPS for k in range(int(m["a"] * FPS), int(DUR * FPS)) if god(k / FPS) >= m["do"]), DUR); m["b"] = round(tb, 3)
# ---------- prozori vidljivosti svakog zapisa ----------
N = int(DUR * FPS) + 2; GY = [god(k / FPS) for k in range(N)]
def wins(s, e):
    s, e = fy(s), fy(min(e, "2100-01-01")); out = []; on = None
    for k, g in enumerate(GY):
        a = s <= g < e
        if a and on is None: on = k
        if not a and on is not None: out.append((on, k)); on = None
    if on is not None: out.append((on, N))
    res = []
    for a, b in out:
        ta, tb = a / FPS, b / FPS; f = max(0.03, min(0.35, 0.5 * (tb - ta)))
        rate = abs(GY[min(N - 1, a + 3)] - GY[max(0, a - 3)]) / (6 / FPS)
        res.append([round(ta, 3), round(tb, 3), round(f, 3), 1 if (rate < 12 and tb - ta > 1.5 and a > 0) else 0])
    return res
for o in G["F"]: o["w"] = wins(o["s"], o["e"])
REPW = wins("1945-05-15", "1991-06-25")
json.dump({"DUR": DUR, "segs": [{k: v for k, v in s.items() if k not in ("toks", "marks")} for s in segs], "CARDS": CARDS, "ANC": ANC,
           "YEARS": [[round(k / FPS, 3), int(GY[k])] for k in range(1, N) if int(GY[k]) != int(GY[k - 1])]}, open("vreme.json", "w"))
# ---------- natpisi (titlovi) ----------
CAPS = []
for s in segs:
    toks = s["toks"]; i = 0
    while i < len(toks):
        j = min(len(toks), i + 6)
        for q in range(i, j):
            if re.search(r"[.!?:]$", toks[q]) and q + 1 - i >= 2: j = q + 1; break
        CAPS.append((s["w"][i][0], s["w"][j - 1][1], toks[i:j], [s["w"][q][0] for q in range(i, j)])); i = j
# ---------- strane ----------
PAGES = []; a = 0; cur = 0.0
for i, s in enumerate(segs):
    e = s["start"] + s["dur"]
    if e - cur > 70 or i == len(segs) - 1: PAGES.append((round(cur, 3), round(e, 3))); cur = e
CSS = open("stil.css").read()
T8 = json.load(open("data/sat/z8.json")); T9all = json.load(open("data/sat/z9.json"))
ox9, oy9 = (Z9["W"] - Z8["W"]) / Z8["res"], (Z8["N"] - Z9["N"]) / Z8["res"]
def page(pi, T0, T1):
    d = f"p{pi}"; os.makedirs(f"{d}/assets/sat", exist_ok=True); L = lambda x: max(0, round(x - T0, 3)); inw = lambda a, b: b > T0 - 0.5 and a < T1 + 0.5
    for f in ("gsap.min.js",): shutil.copy(f"assets/{f}", f"{d}/assets/{f}")
    if not os.path.exists(f"{d}/assets/fonts"): shutil.copytree("assets/fonts", f"{d}/assets/fonts")
    # kamera u ovoj strani: koje z9 pločice trebaju
    need9 = set()
    for k in range(int(T0 * FPS), int(T1 * FPS), 5):
        tt = k / FPS; K = CAM; c = K[-1][1:]
        for p, q in zip(K, K[1:]):
            if tt <= q[0]: u = (tt - p[0]) / max(1e-6, q[0] - p[0]); u = max(0, min(1, u)); u = u * u * (3 - 2 * u); c = [p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u, math.exp(math.log(p[3]) + (math.log(q[3]) - math.log(p[3])) * u)]; break
        if c[2] / PXD >= 13: continue
        x0, y0, x1, y1 = c[0] - c[2] / 2, c[1] - c[2] * 9 / 32, c[0] + c[2] / 2, c[1] + c[2] * 9 / 32
        for T in T9all:
            tx, ty = ox9 + T["x"] / 2, oy9 + T["y"] / 2
            if tx < x1 and tx + 1250 > x0 and ty < y1 + 10 and ty + 1060 > y0: need9.add(T["f"])
    T9 = [{"f": T["f"], "x": round(ox9 + T["x"] / 2, 2), "y": round(oy9 + T["y"] / 2, 2), "k": 0.5} for T in T9all if T["f"] in need9]
    for T in T8 + T9:
        if not os.path.exists(f"{d}/assets/sat/{T['f']}"): os.link(f"data/sat/{T['f']}", f"{d}/assets/sat/{T['f']}")
    FF = []
    for o in G["F"]:
        w = [x for x in o["w"] if inw(x[0], x[1] + x[2])]
        if w: FF.append({k: v for k, v in o.items() if k not in ("w", "s", "e")} | {"w": w})
    H_, JS = [], []
    ticks = "".join(f'<div class="tk" style="left:{(y - 1800) / 225 * 100:.2f}%">{y}</div>' for y in (1800, 1850, 1900, 1950, 2000))
    H_.append(f'<div id="god"><b id="god_n">1800</b><span>GODINA</span></div><div id="tr"><div id="tr_f"></div><div id="tr_m"></div>{ticks}</div>')
    for i, c in enumerate(CARDS):
        nx = next((q["t"] for q in CARDS[i + 1:]), DUR); b = min(c["t"] + (4.2 if c["big"] else 3.4), nx - 0.15)
        if b <= T0 + 0.05 or c["t"] >= T1: continue
        H_.append(f'<div class="kt{" big" if c["big"] else ""}" id="k{i}"><div>{html.escape(c["a"])}<small>{html.escape(c["b"])}</small></div></div>')
        JS.append(f'tl.fromTo("#k{i}",{{opacity:0,x:{0 if c["big"] else -70},scale:{1.25 if c["big"] else 1}}},{{opacity:1,x:0,scale:1,duration:0.4,ease:"back.out(2)",immediateRender:false}},{L(c["t"] - 0.05)}); tl.to("#k{i}",{{opacity:0,x:{0 if c["big"] else -50},duration:0.3}},{L(b)});')
        if c["big"]: JS.append(f'tl.fromTo("#blic",{{opacity:0.35}},{{opacity:0,duration:0.3,immediateRender:false}},{L(c["t"] - 0.05)});')
    for ci, (a, e, ws, wt) in enumerate(CAPS):
        if not inw(a, e): continue
        if ci + 1 < len(CAPS): e = min(e + 0.25, CAPS[ci + 1][0] - 0.03)
        H_.append(f'<div class="cap" id="c{ci}">' + " ".join(f'<span id="w{ci}_{j}">{html.escape(w)}</span>' for j, w in enumerate(ws)) + '</div>')
        JS.append(f'cap({ci},{L(a - 0.05)},{L(e)},[{",".join(str(L(x)) for x in wt)}]);')
    if pi == len(PAGES) - 1:
        so = segs[-1]; tk = next((so["w"][j][0] for j, w in enumerate(so["toks"]) if w.startswith("Koja")), so["vo"] + 10)
        H_.append('<div id="kraj">KOJA PROMENA TE JE <b>IZNENADILA?</b><div>NAPIŠI U KOMENTARIMA</div></div>')
        JS.append(f'tl.fromTo("#kraj",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)",immediateRender:false}},{L(tk)});')
    data = {"T0": T0, "F": FF, "REP": G["REP"], "REPW": REPW, "ANC": ANC, "CAM": CAM, "MK": [m for m in MKS if inw(m["a"], m["b"])], "T8": T8, "T9": T9}
    DL = round(T1 - T0, 4)
    pg = f'''<!doctype html>
<html lang="sr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1920, height=1080" />
<link rel="stylesheet" href="assets/fonts/fonts.css" /><script src="assets/gsap.min.js"></script>
<script>window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["mapa"] = new Promise(function (res, rej) {{ window.__mapResolve = res; window.__mapReject = rej; }});</script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DL}" data-width="1920" data-height="1080" data-fps="{FPS}">
  <canvas id="mapa" class="clip" width="1920" height="1080" data-start="0" data-duration="{DL}" data-track-index="0"></canvas>
  <div id="vin" class="clip" data-start="0" data-duration="{DL}" data-track-index="1"></div>
  <div id="scn" class="clip" data-start="0" data-duration="{DL}" data-track-index="2" data-layout-allow-overlap>{"".join(H_)}</div>
  <div id="atr" class="clip" data-start="0" data-duration="{DL}" data-track-index="3">Satelit: Esri, Maxar, Earthstar Geographics · Granice: OpenHistoricalMap (ODbL), CShapes 2.0</div>
  <div id="blic" class="clip" data-start="0" data-duration="{DL}" data-track-index="4"></div>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script>
<script src="assets/scena.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.to({{v:0}},{{v:1,duration:{DL},ease:"none",onUpdate:function(){{window.__draw&&window.__draw(tl.time());}}}},0);
function cap(i,a,e,ws){{ tl.fromTo("#c"+i,{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.16,immediateRender:false}},a); tl.to("#c"+i,{{opacity:0,duration:0.14}},e);
  ws.forEach((w,j)=>{{ tl.set("#w"+i+"_"+j,{{className:"on"}},w); tl.set("#w"+i+"_"+j,{{className:""}},e); }}); }}
{"".join(JS)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
    open(f"{d}/index.html", "w").write(pg); shutil.copy("scena.js", f"{d}/assets/scena.js")
    for x in ("hyperframes.json", "package.json"):
        if not os.path.exists(f"{d}/{x}"): shutil.copy(f"/root/Animacije-videi/jugoslavija/sample/video/{x}", f"{d}/{x}")
    return len(FF), len(T9), os.path.getsize(f"{d}/index.html") // 1024
ONLY = [int(x) for x in os.environ.get("STR", "").split(",") if x]
for pi, (a, b) in enumerate(PAGES):
    if ONLY and pi not in ONLY: continue
    print("strana", pi, a, b, page(pi, a, b))
v = json.load(open("vreme.json")); v["PAGES"] = PAGES; json.dump(v, open("vreme.json", "w"))
print("trajanje", DUR, "procena glasa:", [s["key"] for s in segs if s["est"]])
