# "Fabrike Jugoslavije" v2 (1920x1080): stil iz Zastava sample-a za svih 19 fabrika.
# Pravi stranice p0..p6 (svaka renderuje svoj deo vremena; kamera i sve animacije su na zajedničkom vremenu) + vreme.json za miks.
import json, os, html, re, math, shutil, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
J = os.path.dirname(H); FPS = 30
D = json.load(open(f"{J}/video/assets/sadrzaj.json")); GEO = json.load(open(f"{J}/video/assets/geo.json"))
M = json.load(open("/root/Animacije-videi/balkan/sat/mozaik.json")); SM = json.load(open("sat_meta.json")); FOTO = json.load(open("foto.json"))
GL = f"{J}/glas4"
def dur(k): d, r = sf.read(f"{GL}/{k}.wav"); return len(d) / r
def words(k): return json.load(open(f"{GL}/{k}.json"))
mx = lambda X: (X - M["W"]) / 50.0; my = lambda Y: (M["N"] - Y) / 50.0
def gref(g, px): return {"x": mx(g["W"]), "y": my(g["N"]), "k": g["res"] / 50.0, "n": px}
FN = {"SVN": "svn", "HRV": "hrv", "BIH": "bih", "SRB": "srb", "MNE": "mne", "MKD": "mkd"}
# ---------- podaci o fabrikama (samo iz naracije) ----------
X = {  # god kraja ili None, tekst kraja, [(okidač, natpis)] za slike, hero indeks
 "Iskra": (None, "DEVEDESETE · RASPAD", [("Telefoni", "ISKRA TELEFON"), ("Iskrini", "TELEFON"), ("radilo", "KRANJ · 1961.")], 0),
 "Rog": (None, "FABRIKA ZATVORENA", [("Poni", "ROG PONI"), ("sklopivi", "PONI · 1950-IH"), ("hala", "ROG")], 1),
 "Tomos": (None, "PROIZVODNJA UGAŠENA", [("moped", "TOMOS"), ("Automatik", "TOMOS 14 TLS"), ("A-Pe-En", "TOMOS 15 SLC")], 0),
 "Torpedo": (None, "FABRIKA ZATVORENA", [("torpedo", "TORPEDO"), ("Vajthed", "R. WHITEHEAD")], 0),
 "Uljanik": (2019, "2019. · STEČAJ", [("Uljanik", "ULJANIK · PULA"), ("građeni", "DIZALICE"), ("plovili", "PORINUĆE")], 0),
 "Jugoplastika": (None, "DEVEDESETE · PROPALA", [("košarkaški", "KUKOČ I RAĐA"), ("Generacija", "GRIPE · SPLIT")], 0),
 "Borovo": (None, "RAT · OSTAO MALI DEO", [("patike", "STARTAS"), ("radilo", "BOROVO"), ("Borovke", "PRODAVNICA")], 0),
 "TAS": (1992, "1992. · RAT", [("Golf.", "VW GOLF 1"), ("Bubu", "GOLF 1"), ("jedinicu", "GOLF 1")], 0),
 "Energoinvest": (None, "SENKA GIGANTA", [("Energoinvest", "ENERGOINVEST"), ("inženjeri", "EMERIK BLUM")], 0),
 "Soko": (None, "RAT · MAŠINE ODNETE", [("Galeb", "GALEB"), ("Super", "SUPER GALEB"), ("Orao", "ORAO")], 2),
 "Aluminij": (2019, "2019. · PEĆI UGAŠENE", [("Hercegovini", "ALUMINIJ MOSTAR"), ("peći", "ALUMINIJUM")], 0),
 "IMT": (None, "STEČAJ", [("Traktori", "IMT TRAKTOR"), ("539", "IMT 539"), ("njivama", "TRAKTORI")], 1),
 "Beko": (None, "POSLE PRIVATIZACIJE · UGAŠENA", [], 0),
 "Zastava": (2008, "2008. · POSLEDNJI JUGO", [("Fića", "FIĆA"), ("Stojadin", "STOJADIN"), ("Jugo", "JUGO")], 2),
 "FAP": (None, "HALE SKORO PRAZNE", [("kamione", "FAP 2026"), ("Vojska", "FAP"), ("hale", "FAP · PRIBOJ")], 0),
 "Ei Niš": (None, "SKORO NIŠTA NIJE OSTALO", [("Televizori", "EI ELEKTRONKA"), ("kompjuteri", "EI TRANZISTORI")], 0),
 "Obod": (None, "FABRIKA STOJI PRAZNA", [], 0), "KAP": (2021, "2021. · KRAJ PROIZVODNJE", [], 0), "OHIS": (None, "OPASNA DEPONIJA", [], 0)}
ZASF = {"FIĆA": "fica", "STOJADIN": "stojadin", "JUGO": "jugo"}
# ---------- raspored glasa ----------
segs = []; t = 0.0
def add(kind, key, pre, post, **kw):
    global t
    n = dur(key); s = {"kind": kind, "key": key, "start": round(t, 3), "vo": round(t + pre, 3), "vo_dur": round(n, 3), "dur": round(pre + n + post, 3)}; s.update(kw)
    segs.append(s); t += s["dur"]; return s
add("hook", "hook", 0.3, 0.5); add("intro", "intro", 0.5, 0.4)
FL = []  # fabrike redom
for z in D["zemlje"]:
    add("zemlja", f"z_{z['id']}", 1.5, 0.35, z=z["id"])
    for i, b in enumerate(z["brendovi"]):
        FL.append(b["name"]); add("fab", f"b_{z['id']}_{i}", 1.45, 0.8, z=z["id"], i=i, n=len(FL), name=b["name"])
add("outro", "outro", 1.0, 3.6)
DUR = round(t, 3)
def wt(s, pre, n=1, frac=None):
    w = words(s["key"]); c = 0
    for (a, b, _), tok in zip(w["words"], w["tokens"]):
        if re.sub(r"[^\w-]", "", tok).lower().startswith(pre.lower().rstrip(".")):
            c += 1
            if c == n: return round(s["vo"] + a, 3)
    return None
def wend(s): return round(s["vo"] + words(s["key"])["words"][-1][1], 3)
# ---------- geometrija fabrika ----------
xs = [p[0] for r in GEO["country"] for p in r]; ys = [p[1] for r in GEO["country"] for p in r]
FULL = [(min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(max(xs) - min(xs), (max(ys) - min(ys)) * 16 / 9) * 1.08]
F = {}
for z in D["zemlje"]:
    for b in z["brendovi"]:
        m = SM[b["name"]]; fw = m["fab"]["res"] * 3000 / 50.0
        P = [[mx(x), my(y)] for x, y in m["poly"]] if m["poly"] else None
        C = [mx(m["cx"]), my(m["cy"])]
        if P: C = [(min(p[0] for p in P) + max(p[0] for p in P)) / 2, (min(p[1] for p in P) + max(p[1] for p in P)) / 2]
        if P:
            pw = max(p[0] for p in P) - min(p[0] for p in P); ph = max(p[1] for p in P) - min(p[1] for p in P)
            vw = max(pw / 0.30, ph * 16 / 9 / 0.5)
        else: pw = ph = 0; vw = 90 if m["tip"] == "grad" else 30
        vw = max(min(50, 0.8 * fw), min(vw, 170, 0.8 * fw))
        F[b["name"]] = {"b": b, "z": z["id"], "P": P, "C": C, "vw": vw, "hold": [C[0] + 0.03 * vw, C[1]], "pw": pw, "ph": ph,
                        "reg": gref(m["reg"], 2400), "fab": gref(m["fab"], 3000), "key": m["key"], "tip": m["tip"]}
def zone_view(zid):
    rr = GEO["countries"][zid]; qx = [p[0] for r in rr for p in r]; qy = [p[1] for r in rr for p in r]
    vw = max(max(qx) - min(qx), (max(qy) - min(qy)) * 16 / 9) * 1.75
    return [(min(qx) + max(qx)) / 2 - 0.16 * vw, (min(qy) + max(qy)) / 2, vw]
# ---------- kamera i događaji ----------
CAM = []
def K(t, x, y, v): CAM.append([round(t, 3), x, y, v])
EVF = []  # podaci za scenu fabrike (polaroidi, natpisi, obris) u globalnom vremenu
hk = segs[0]; it = segs[1]; hw = words("hook")
HS = [("Automobili", "Zastava", "jugo", "AUTOMOBILI"), ("Kamioni", "FAP", 0, "KAMIONI"), ("Avioni", "Soko", 0, "AVIONI"), ("Televizori", "Ei Niš", 0, "TELEVIZORI")]
t_sve = wt(hk, "Sve"); t_ovo = wt(hk, "Ovo"); t_dan = wt(hk, "danas")
zf = F["Zastava"]
K(0, zf["hold"][0] + 8, zf["hold"][1], zf["vw"] * 1.25); hcut = []
for j, (w0, nm, ph, lab) in enumerate(HS):
    ta = wt(hk, w0) - 0.08; f = F[nm]; tb = wt(hk, HS[j + 1][0]) - 0.08 if j + 1 < len(HS) else t_sve - 0.05
    if j == 0: K(ta, zf["hold"][0], zf["hold"][1], zf["vw"] * 0.9)
    else: K(ta - 0.001, *CAM[-1][1:]); K(ta, f["hold"][0] + 4, f["hold"][1], f["vw"] * 1.05)
    K(tb - 0.001 if j + 1 < len(HS) else tb, f["hold"][0], f["hold"][1], f["vw"] * 0.88); hcut.append([ta, tb, nm, ph, lab])
K(t_sve + 1.6, FULL[0], FULL[1], FULL[2] * 0.98); K(it["start"], FULL[0], FULL[1], FULL[2] * 0.95)
K(wend(it) - 0.3, FULL[0], FULL[1], FULL[2] * 0.93)
prev = None
for s in segs[2:]:
    if s["kind"] == "zemlja":
        zv = zone_view(s["z"]); a = s["start"]
        if prev: K(a + 0.15, *CAM[-1][1:])
        K(a + 1.25, *zv); K(s["start"] + s["dur"], zv[0] + 0.02 * zv[2], zv[1], zv[2] * 0.96); prev = ("z", zv)
    elif s["kind"] == "fab":
        f = F[s["name"]]; a = s["start"]; L = CAM[-1]; hx, hy = f["hold"]; v = f["vw"]
        dist = math.hypot(hx - L[1], hy - L[2]); vmid = max(min(L[3], max(dist * 1.5, 900)), 600)
        K(a + 0.65, (L[1] + hx) / 2, (L[2] + hy) / 2, vmid); K(s["vo"] - 0.05, hx, hy, max(v * 4.5, 260)); K(s["vo"] + 0.55, hx, hy, v * 1.06)
        e = {"name": s["name"], "s": s, "f": f, "pol": [], "ovl": None}
        nb, lb_, phs, hero = X[s["name"]][2], X[s["name"]][1], X[s["name"]][2], X[s["name"]][3]
        fots = FOTO.get(s["name"], []) if s["name"] != "Zastava" else [{"f": None} for _ in range(3)]
        n = min(len(phs), len(fots)); spots = [(0.75, 0.30, -6), (0.885, 0.52, 5), (0.765, 0.745, -3)]
        tw = []; lastt = s["vo"] + 0.5
        for q in range(n):
            tq = wt(s, phs[q][0]) or (lastt + 1.2); tq = max(tq, s["vo"] + 0.6 + 0.35 * q); lastt = tq; tw.append(tq)
            fx, fy, rot = spots[q]; ww = 0.125 * v
            src = f"assets/{ZASF[phs[q][1]]}.png" if s["name"] == "Zastava" else "assets/" + os.path.basename(fots[q]["f"])
            e["pol"].append({"x": hx + (fx - 0.5) * v, "y": hy + (fy - 0.5) * v * 9 / 16, "w": ww, "r": rot, "t": round(tq, 3), "lab": phs[q][1], "src": src, "cut": s["name"] == "Zastava"})
        tend = s["start"] + s["dur"]
        if n:
            hero = min(hero, n - 1); hp = e["pol"][hero]; T_IN = max(tw[hero] + 1.4, s["vo"] + 0.30 * s["vo_dur"]); T_IN = min(T_IN, s["vo"] + s["vo_dur"] - 6.8)
            T_IN = max(T_IN, tw[hero] + 0.6); T_OVL = T_IN + 0.75; T_OUT = min(s["vo"] + s["vo_dur"] - 0.9, T_OVL + 9.5); T_BACK = T_OUT + 0.65
            K(T_IN, hx + 0.01 * v, hy, v); K(T_OVL, hp["x"], hp["y"] + 0.012 * v, hp["w"] * 1.05); K(T_OUT, hp["x"], hp["y"] + 0.012 * v, hp["w"] * 1.05)
            K(T_BACK, hx, hy, v * 1.04); e["ovl"] = {"T_IN": T_IN, "T_OVL": T_OVL, "T_OUT": T_OUT, "T_BACK": T_BACK, "hero": hero}
        K(tend, hx + 0.02 * v, hy, v * 1.12)
        EVF.append(e); prev = ("f", f)
    elif s["kind"] == "outro":
        K(s["start"] + 1.4, FULL[0], FULL[1], FULL[2] * 0.97); K(s["start"] + s["dur"], FULL[0], FULL[1], FULL[2] * 0.92)
CAM.sort(key=lambda c: c[0])
# ---------- titlovi ----------
CAPS = []  # (id, a, e, [(w, t)])
for s in segs:
    w = words(s["key"]); toks, ws = w["tokens"], w["words"]; g = []
    def fl(g):
        if not g: return
        CAPS.append([len(CAPS), s["vo"] + ws[g[0]][0] - 0.05, s["vo"] + ws[g[-1]][1] + 0.3, [(toks[q], s["vo"] + ws[q][0]) for q in g]])
    for q in range(len(toks)):
        g.append(q)
        if len(g) >= 6 or toks[q].endswith((".", "!", "?")) or (toks[q].endswith(",") and len(g) >= 3): fl(g); g = []
    fl(g)
for j in range(len(CAPS) - 1): CAPS[j][2] = min(CAPS[j][2], CAPS[j + 1][1] - 0.02)
# ---------- mini mapa (SVG) ----------
x0s, y0s = min(xs), min(ys); SC = 300 / max(max(xs) - x0s, max(ys) - y0s)
def rd_(r): pts = r[::max(1, len(r) // 140)]; return "M" + " L".join(f"{(x - x0s) * SC:.1f} {(y - y0s) * SC:.1f}" for x, y in pts) + " Z"
def minimap(zid, pt):
    s_ = "".join(f'<path d="{rd_(r)}" fill="{"rgba(255,210,31,.22)" if k == zid else "rgba(255,255,255,.06)"}" stroke="rgba(255,255,255,.5)" stroke-width="1.5"/>' for k, c in GEO["countries"].items() for r in c if len(r) > 40)
    s_ += "".join(f'<path d="{rd_(r)}" fill="none" stroke="#fff" stroke-width="2.4"/>' for r in GEO["country"] if len(r) > 40)
    cx, cy = (pt[0] - x0s) * SC, (pt[1] - y0s) * SC
    return f'<svg viewBox="-10 -10 320 320" width="250" height="250">{s_}<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="#ffd21f"/><circle class="pu" cx="{cx:.1f}" cy="{cy:.1f}" r="16" fill="none" stroke="#ffd21f" stroke-width="3"/></svg>'
# ---------- stranice ----------
zs = [s for s in segs if s["kind"] == "zemlja"]
fr = lambda x: round(round(x * FPS) / FPS, 4)
PAGES = [(0.0, fr(zs[0]["start"]))] + [(fr(zs[i]["start"]), fr(zs[i + 1]["start"]) if i + 1 < len(zs) else fr(DUR)) for i in range(len(zs))]
def cam_at(t):
    if t <= CAM[0][0]: return CAM[0][1:]
    for i in range(len(CAM) - 1):
        a, b = CAM[i], CAM[i + 1]
        if t <= b[0]:
            u = (t - a[0]) / max(1e-6, b[0] - a[0]); u = u * u * u * (u * (6 * u - 15) + 10)
            return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)]
    return CAM[-1][1:]
CSS = open("stil.css").read()
TILES = GEO["tiles"]; T = GEO["T"]
def page(pi, T0, T1):
    d = f"p{pi}"; os.makedirs(f"{d}/assets", exist_ok=True)
    for x in ["fonts", "gsap.min.js"]:
        if not os.path.exists(f"{d}/assets/{x}"):
            (shutil.copytree if x == "fonts" else shutil.copy)(f"/root/Animacije-videi/jugoslavija/sample/video/assets/{x}", f"{d}/assets/{x}")
    def ln(src, dst):
        if not os.path.exists(dst): os.link(src, dst)
    ln("/root/Animacije-videi/jugoslavija/sample/video/assets/over.jpg", f"{d}/assets/over.jpg")
    for f_ in os.listdir(f"{J}/video/assets/zastave"): ln(f"{J}/video/assets/zastave/{f_}", f"{d}/assets/z_{f_}")
    # šta kamera vidi u ovom delu: pločice i fabrike
    need_t, need_f = set(), set()
    for i in range(int((T1 - T0) * 6) + 2):
        tt = min(T1, T0 + i / 6); cx, cy, vw = cam_at(tt); ve = vw; hh = vw * 9 / 16
        bx = (cx - vw / 2, cy - hh / 2, cx + vw / 2, cy + hh / 2)
        if ve < 16000:
            for r in range(int(bx[1] // T), int(bx[3] // T) + 1):
                for c in range(int(bx[0] // T), int(bx[2] // T) + 1):
                    if [r, c] in TILES: need_t.add((r, c))
        for nm, f in F.items():
            for lay, thr in (("reg", 3300), ("fab", 560)):
                g = f[lay]; w_ = g["k"] * g["n"]
                if ve < thr and bx[0] < g["x"] + w_ and bx[2] > g["x"] and bx[1] < g["y"] + w_ and bx[3] > g["y"]: need_f.add((nm, lay))
    layers = []
    for r, c in sorted(need_t):
        ln(f"{J}/video/assets/tiles/t_{r}_{c}.jpg", f"{d}/assets/t_{r}_{c}.jpg"); layers.append({"src": f"assets/t_{r}_{c}.jpg", "x": c * T, "y": r * T, "k": T / 717.0, "kind": "mid"})
    for nm, lay in sorted(need_f):
        f = F[nm]; ln(f"sat/{f['key']}_{lay}.webp", f"{d}/assets/{f['key']}_{lay}.webp"); g = f[lay]
        layers.append({"src": f"assets/{f['key']}_{lay}.webp", "x": g["x"], "y": g["y"], "k": g["k"], "kind": lay})
    inwin = lambda a, b: b > T0 - 0.5 and a < T1 + 0.5
    L = lambda x: round(x - T0, 3)  # lokalno vreme
    H_ = []; JS = []
    # --- titlovi
    for cid, a, e, ws in CAPS:
        if not (T0 - 0.01 <= a < T1): continue
        e = min(e, T1 - 0.03)
        H_.append(f'<div class="cap" id="c{cid}">' + "".join(f'<span id="w{cid}_{j}">{html.escape(w)}</span> ' for j, (w, _) in enumerate(ws)) + "</div>")
        JS.append(f'cap({cid},{L(a)},{L(e)},[{",".join(str(L(tw)) for _, tw in ws)}]);')
    # --- fabrike
    PD = []; POLYS = []; TAGS = []
    for e in EVF:
        s = e["s"]; f = e["f"]; nm = e["name"]; a, b = s["start"], s["start"] + s["dur"]
        if not inwin(a, b + 1.6): continue
        b_ = f["b"]; z = next(x for x in D["zemlje"] if x["id"] == f["z"]); fid = f["key"]
        if f["P"]: POLYS.append({"P": f["P"], "a": L(s["vo"] + 0.2), "b": L(b - 0.2), "o": e["ovl"] and [L(e["ovl"]["T_IN"]), L(e["ovl"]["T_BACK"])]})
        else: POLYS.append({"ring": [f["C"][0], f["C"][1], max(3.0, f["vw"] * 0.12)], "a": L(s["vo"] + 0.2), "b": L(b - 0.2), "o": e["ovl"] and [L(e["ovl"]["T_IN"]), L(e["ovl"]["T_BACK"])]})
        top = min(p[1] for p in f["P"]) if f["P"] else f["C"][1] - f["vw"] * 0.12
        TAGS.append({"id": f"tg_{fid}", "x": f["C"][0] - (f["pw"] * 0.18 if f["P"] else 0), "y": top - 0.012 * f["vw"], "a": L(s["vo"] + 0.35), "b": L((e["pol"][0]["t"] - 0.15) if e["pol"] else (b - 0.4))})
        H_.append(f'<div class="tag" id="tg_{fid}"><div>{html.escape(nm.upper())}<small>{html.escape(b_["city"].upper())} · OSNOVANA {b_["god"]}.</small></div></div>')
        for q, p in enumerate(e["pol"]):
            pid = f"P_{fid}_{q}"; ph = p["src"]
            if not p["cut"]: ln(FOTO[nm][q]["f"], f"{d}/{ph}")
            else: ln(f"/root/Animacije-videi/jugoslavija/sample/video/{ph}", f"{d}/{ph}")
            H_.append(f'<div class="pl" id="{pid}"><div class="pf"><div class="im{" cut" if p["cut"] else ""}"><img src="{ph}" /></div><div class="lb">{html.escape(p["lab"])}</div></div></div>')
            o = e["ovl"]; hide = [L(o["T_OVL"] + 0.3), L(o["T_OUT"] - 0.1)] if o else None
            PD.append({"id": pid, "x": p["x"], "y": p["y"], "w": p["w"], "r": p["r"], "t": L(p["t"]), "b": L(b - 0.3), "h": hide})
        st = b_.get("stat"); oslab = "OSNOVANA"
        if st and X[nm][1].startswith(st[0]): st = None
        if st and st[0].rstrip(".") == b_["god"]: oslab = st[1].upper() if st[1] != "osnovan Tomos" else "OSNOVANA"; st = None
        if a < T0 - 0.01: continue  # fabrika iz prethodnog dela: samo polaroidi/obris (pokreće ih crtanje), bez GSAP-a
        # levi panel fabrike
        H_.append(f'''<div class="lp2" id="lp_{fid}"><div class="lg">{b_["logo"]}</div><h4>{html.escape(b_["city"].upper())} · {html.escape(z["naziv"].upper())}</h4>{minimap(f["z"], b_["px"])}
<div class="rw"><b>{b_["god"]}.</b><span>{html.escape(oslab)}</span></div>{f'<div class="rw"><b>{html.escape(st[0])}</b><span>{html.escape(st[1])}</span></div>' if st else ""}<div class="rw kr"><b>KRAJ</b><span>{html.escape(X[nm][1])}</span></div></div>''')
        JS.append(f'tl.fromTo("#lp_{fid}",{{opacity:0,x:-60}},{{opacity:1,x:0,duration:0.45,ease:"power3.out",immediateRender:false}},{L(s["vo"] + 0.3)});')
        JS.append(f'tl.fromTo("#lp_{fid} .rw",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.3,stagger:0.25,immediateRender:false}},{L(s["vo"] + 0.6)});')
        if e["ovl"]: JS.append(f'tl.to("#lp_{fid}",{{opacity:0,x:-60,duration:0.3}},{L(e["ovl"]["T_IN"])}); tl.to("#lp_{fid}",{{opacity:1,x:0,duration:0.4}},{L(e["ovl"]["T_BACK"] + 0.1)});')
        JS.append(f'tl.to("#lp_{fid}",{{opacity:0,x:-60,duration:0.35}},{L(b - 0.45)});')
        JS.append(f'tl.fromTo("#zn",{{opacity:0}},{{opacity:1,duration:0.3,immediateRender:false}},{L(s["vo"])}); tl.set("#zn_t",{{textContent:{json.dumps(z["naziv"].upper() + " · " + b_["city"].upper())}}},{L(s["vo"])}); tl.set("#zn_f",{{attr:{{src:"assets/z_{FN[f["z"]]}.png"}}}},{L(s["vo"])}); tl.to("#zn",{{opacity:0,duration:0.3}},{L(b - 0.4)});')
        JS.append(f'tl.fromTo("#cnt",{{opacity:0,y:-20}},{{opacity:1,y:0,duration:0.35,immediateRender:false}},{L(s["vo"])}); tl.set("#cnt_n",{{textContent:"{s["n"]}"}},{L(s["vo"])}); tl.to("#cnt",{{opacity:0,duration:0.3}},{L(b - 0.4)});')
        # scena u slici (zum u glavnu fotografiju) ili kartica sa desne strane kad nema slika
        o = e["ovl"]; kg = X[nm][0]; y0, y1 = 1850, 2025; xp = lambda y: 160 + (y - y0) / (y1 - y0) * 1600
        ms = [(int(b_["god"]), "OSNOVANA", "y")] + ([(kg, X[nm][1].split("·")[-1].strip(), "r")] if kg else []) + ([(2025, "DANAS", "g")] if not (kg and kg > 2000) else [])
        tlh = '<div class="axis"></div><div class="axf" id="axf_' + fid + '"></div>' + "".join(f'<div class="tk" style="left:{xp(y):.0f}px">{y}</div>' for y in range(1850, 2026, 25))
        tlh += "".join(f'<div class="ms {c}" id="m_{fid}_{i}" style="left:{xp(y):.0f}px"><i></i><b>{y}.</b><span>{html.escape(t_)}</span></div>' for i, (y, t_, c) in enumerate(ms))
        cnt = f'<div class="cn"><b id="cg_{fid}">{b_["god"]}.</b><span>{html.escape(oslab)}</span></div>' + (f'<div class="cn"><b>{html.escape(st[0])}</b><span>{html.escape(st[1])}</span></div>' if st else "") + f'<div class="cn kr"><b>KRAJ</b><span>{html.escape(X[nm][1])}</span></div>'
        if o:
            hp = e["pol"][o["hero"]]
            H_.append(f'<div class="ovl" id="ov_{fid}"><div class="ovt">{html.escape(nm.upper())} <b>{b_["god"]}.</b></div><div class="ovs">{html.escape(b_["city"].upper())} · {html.escape(z["naziv"].upper())}</div><div class="ovj{" cut" if hp["cut"] else ""}"><img src="{hp["src"]}" /></div><div class="cns">{cnt}</div><div class="tlw">{tlh}</div></div>')
            JS.append(f'tl.fromTo("#ov_{fid}",{{opacity:0,scale:0.35}},{{opacity:1,scale:1,duration:0.55,ease:"power3.inOut",immediateRender:false}},{L(o["T_OVL"] - 0.45)});')
            JS.append(f'tl.fromTo("#ov_{fid} .ovj",{{x:-100,opacity:0}},{{x:0,opacity:1,duration:0.6,ease:"power3.out",immediateRender:false}},{L(o["T_OVL"] - 0.2)}); tl.to("#ov_{fid} .ovj",{{x:24,duration:{o["T_OUT"] - o["T_OVL"]:.2f},ease:"none"}},{L(o["T_OVL"] + 0.45)});')
            JS.append(f'tl.fromTo("#ov_{fid} .cn",{{opacity:0,x:40}},{{opacity:1,x:0,duration:0.35,stagger:0.45,ease:"back.out(2)",immediateRender:false}},{L(o["T_OVL"] + 0.1)});')
            JS.append(f'cnty("#cg_{fid}",{L(o["T_OVL"] + 0.1)},{b_["god"]});')
            for i, (y, _, _) in enumerate(ms):
                ti = o["T_OVL"] + 0.4 + i * 0.9; JS.append(f'mk("#m_{fid}_{i}",{L(ti)}); tl.to("#axf_{fid}",{{scaleX:{(xp(y) - 160) / 1600:.4f},duration:0.6,ease:"power2.out"}},{L(ti)});')
            JS.append(f'tl.to("#ov_{fid}",{{opacity:0,scale:0.35,duration:0.55,ease:"power3.inOut"}},{L(o["T_OUT"])});')
            JS.append(f'tl.to("#zn,#cnt",{{opacity:0,duration:0.3}},{L(o["T_OVL"] - 0.45)}); tl.to("#zn,#cnt",{{opacity:1,duration:0.3}},{L(o["T_OUT"] + 0.3)});')
        else:
            H_.append(f'<div class="rc" id="rc_{fid}"><div class="cns">{cnt}</div></div>')
            JS.append(f'tl.fromTo("#rc_{fid} .cn",{{opacity:0,x:60}},{{opacity:1,x:0,duration:0.4,stagger:0.6,ease:"back.out(2)",immediateRender:false}},{L(s["vo"] + 1.4)}); tl.to("#rc_{fid}",{{opacity:0,duration:0.35}},{L(b - 0.45)});')
    # --- republike
    for s in segs:
        if s["kind"] != "zemlja" or not inwin(s["start"], s["start"] + s["dur"]): continue
        z = next(x for x in D["zemlje"] if x["id"] == s["z"]); zid = z["id"]
        li = "".join(f'<div class="zi"><b>{bb["god"]}.</b>{html.escape(bb["name"].upper())}</div>' for bb in z["brendovi"])
        nn = len(z["brendovi"]); H_.append(f'<div class="lp1" id="lz_{zid}"><img src="assets/z_{FN[zid]}.png" /><div class="a">{html.escape(z["naziv"].upper())}</div><div class="b">{nn} {"FABRIKA" if nn != 1 else "FABRIKA"}</div>{li}</div>')
        JS.append(f'tl.fromTo("#lz_{zid}",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:0.5,ease:"power3.out",immediateRender:false}},{L(s["start"] + 0.5)}); tl.fromTo("#lz_{zid} .zi",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.3,stagger:0.3,immediateRender:false}},{L(s["vo"] + 0.6)}); tl.to("#lz_{zid}",{{opacity:0,x:-80,duration:0.4}},{L(s["start"] + s["dur"] - 0.1)});')
    # --- hook
    if pi == 0:
        for j, (ta, tb, nm, ph, lab) in enumerate(hcut):
            f = F[nm]; src = f"assets/{ph}.png" if nm == "Zastava" else "assets/" + os.path.basename(FOTO[nm][ph]["f"])
            if nm == "Zastava": ln(f"/root/Animacije-videi/jugoslavija/sample/video/{src}", f"{d}/{src}")
            else: ln(FOTO[nm][ph]["f"], f"{d}/{src}")
            H_.append(f'<div class="hw" id="hw{j}">{lab}</div><div class="hp" id="hp{j}"><div class="pf big"><div class="im{" cut" if nm == "Zastava" else ""}"><img src="{src}" /></div><div class="lb">{html.escape(nm.upper())}</div></div></div>')
            JS.append(f'tl.fromTo("#hw{j}",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(2)",immediateRender:false}},{L(ta + 0.05)}); tl.set("#hw{j}",{{opacity:0}},{L(tb)});')
            JS.append(f'tl.fromTo("#hp{j}",{{opacity:0,y:60,rotation:{-8 + 5 * j}}},{{opacity:1,y:0,rotation:{-4 + 3 * j},duration:0.3,ease:"back.out(2)",immediateRender:false}},{L(ta + 0.15)}); tl.set("#hp{j}",{{opacity:0}},{L(tb)});')
            JS.append(f'tl.fromTo("#blic",{{opacity:0.4}},{{opacity:0,duration:0.25,immediateRender:false}},{L(ta)});')
            if j == 0: POLYS.append({"P": F["Zastava"]["P"], "a": 0.0, "b": L(ta), "o": None})
        t30 = hk["vo"]; H_.append('<div class="hc" id="hc"><b id="hcn">0</b><span>RADNIKA U JEDNOJ FABRICI</span></div>')
        JS.append(f'tl.fromTo("#hc",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.35,immediateRender:false}},{L(t30)}); const oh={{v:0}}; tl.fromTo(oh,{{v:0}},{{v:30000,duration:1.6,ease:"power2.out",immediateRender:false,onUpdate:()=>{{document.getElementById("hcn").textContent=Math.round(oh.v).toLocaleString("de-DE");}}}},{L(t30 + 0.1)}); tl.set("#hc",{{opacity:0}},{L(hcut[0][0])});')
        H_.append('<div id="naslov"><div class="t1">FABRIKE <b>JUGOSLAVIJE</b></div><div class="t2">KOJE VIŠE NE POSTOJE</div></div>')
        JS.append(f'tl.fromTo("#naslov",{{opacity:0,scale:1.3}},{{opacity:1,scale:1,duration:0.6,ease:"power3.out",immediateRender:false}},{L(t_ovo)}); tl.to("#naslov .t2",{{opacity:0,duration:0.3}},{L(it["vo"])});')
        H_.append('<div class="ic" id="ic"><div><b>6</b>REPUBLIKA</div><div><b id="icn">0</b>FABRIKA</div></div>')
        JS.append(f'tl.fromTo("#ic div",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,stagger:{(wt(it, "Devetnaest") - wt(it, "Šest")):.2f},ease:"back.out(2)",immediateRender:false}},{L(wt(it, "Šest"))}); const oi={{v:0}}; tl.fromTo(oi,{{v:0}},{{v:19,duration:1.0,ease:"power2.out",immediateRender:false,onUpdate:()=>{{document.getElementById("icn").textContent=Math.round(oi.v);}}}},{L(wt(it, "Devetnaest"))}); tl.to("#naslov,#ic",{{opacity:0,duration:0.4}},{L(segs[2]["start"] - 0.2)});')
        JS.append(f'tl.fromTo("#siv",{{opacity:0}},{{opacity:0.7,duration:0.8,immediateRender:false}},{L(t_dan)}); tl.to("#siv",{{opacity:0,duration:0.8}},{L(t_ovo + 0.4)});')
    # --- outro: grafikon godina osnivanja
    so = segs[-1]
    if inwin(so["start"], so["start"] + so["dur"]):
        items = sorted([(int(F[n]["b"]["god"]), n, F[n]["z"]) for n in FL]); dec = sorted({y // 10 * 10 for y, _, _ in items})
        ch = '<div class="ch_t">KADA SU OSNOVANE</div><div class="ch_ax"></div>'; colw = 1620 / len(dec); k = 0
        for j, dd_ in enumerate(dec):
            xc = 150 + colw * (j + 0.5); its = [q for q in items if q[0] // 10 * 10 == dd_]
            ch += f'<div class="ch_tk" style="left:{xc:.0f}px">{dd_}-te</div><div class="ch_n" id="cn{j}" style="left:{xc:.0f}px;top:{790 - len(its) * 56 - 64}px">{len(its)}</div>'
            for q, (y, n, zid) in enumerate(its):
                ch += f'<div class="ch_d" id="cd{k}" style="left:{xc:.0f}px;top:{790 - (q + 1) * 56}px"><img src="assets/z_{FN[zid]}.png" />{html.escape(n.upper())} <b>{y}.</b></div>'; k += 1
        H_.append(f'<div id="chart">{ch}</div><div id="kraj">KOJA FABRIKA <b>NEDOSTAJE?</b><div>NAPIŠI U KOMENTARIMA</div></div>')
        tc = so["vo"] + 0.3; dd = max(0.12, min(0.35, (so["vo_dur"] * 0.55) / len(items)))
        JS.append(f'tl.fromTo("#chart",{{opacity:0}},{{opacity:1,duration:0.6,immediateRender:false}},{L(so["start"] + 0.6)});')
        JS.append(f'tl.fromTo(".ch_d",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.3,stagger:{dd:.3f},ease:"back.out(2)",immediateRender:false}},{L(tc)}); tl.fromTo(".ch_n",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.3,stagger:{dd * len(items) / len(dec):.3f},ease:"back.out(2)",immediateRender:false}},{L(tc + 0.3)});')
        tk = wt(so, "koja") or (so["vo"] + so["vo_dur"] - 6)
        JS.append(f'tl.to("#chart",{{opacity:0,y:-40,duration:0.5}},{L(tk - 0.3)}); tl.fromTo("#kraj",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)",immediateRender:false}},{L(tk)});')
    data = {"T0": T0, "CAM": [[round(c[0] - T0, 3)] + c[1:] for c in CAM], "LAY": layers, "OV": GEO["OV"], "GEO": {"country": GEO["country"], "countries": GEO["countries"]},
            "POL": PD, "POLY": POLYS, "TAG": TAGS, "DOTS": [{"x": F[n]["b"]["px"][0], "y": F[n]["b"]["px"][1], "n": n.upper()} for n in FL],
            "ACT": [{"n": e["name"].upper(), "a": L(e["s"]["start"] - 0.2), "b": L(e["s"]["start"] + e["s"]["dur"])} for e in EVF], "ZW": [{"z": s["z"], "a": L(s["start"]), "b": L(s["start"] + s["dur"])} for s in segs if s["kind"] == "zemlja"]}
    DL = round(T1 - T0, 4)
    pg = f'''<!doctype html>
<html lang="sr"><head><meta charset="UTF-8" /><meta name="viewport" content="width=1920, height=1080" />
<link rel="stylesheet" href="assets/fonts/fonts.css" /><script src="assets/gsap.min.js"></script>
<script>window.__hf = window.__hf || {{}}; window.__hf.buildReady = window.__hf.buildReady || {{}};
window.__hf.buildReady["mapa"] = new Promise(function (res, rej) {{ window.__mapResolve = res; window.__mapReject = rej; }});</script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DL}" data-width="1920" data-height="1080" data-fps="{FPS}">
  <canvas id="mapa" class="clip" width="1920" height="1080" data-start="0" data-duration="{DL}" data-track-index="0"></canvas>
  <div id="siv" class="clip" data-start="0" data-duration="{DL}" data-track-index="1"></div>
  <div id="scn" class="clip" data-start="0" data-duration="{DL}" data-track-index="2" data-layout-allow-overlap>{"".join(H_)}</div>
  <div id="vin" class="clip" data-start="0" data-duration="{DL}" data-track-index="3"></div>
  <div id="zn" class="clip" data-start="0" data-duration="{DL}" data-track-index="4"><img id="zn_f" src="assets/z_srb.png" /><span id="zn_t"></span></div>
  <div id="cnt" class="clip" data-start="0" data-duration="{DL}" data-track-index="5">FABRIKA <b id="cnt_n">1</b> / 19</div>
  <div id="atr" class="clip" data-start="0" data-duration="{DL}" data-track-index="6">Satelitski snimci: Esri, Maxar, Earthstar Geographics · Fotografije: Wikimedia Commons</div>
  <div id="blic" class="clip" data-start="0" data-duration="{DL}" data-track-index="7"></div>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script src="assets/scena.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.to({{v:0}},{{v:1,duration:{DL},ease:"none",onUpdate:function(){{window.__draw&&window.__draw(tl.time());}}}},0);
function cap(i,a,e,ws){{ tl.fromTo("#c"+i,{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.16,immediateRender:false}},a); tl.to("#c"+i,{{opacity:0,duration:0.14}},e);
  ws.forEach((w,j)=>{{ tl.set("#w"+i+"_"+j,{{className:"on"}},w); tl.set("#w"+i+"_"+j,{{className:""}},e); }}); }}
function mk(s,t){{ tl.fromTo(s,{{opacity:0,y:24}},{{opacity:1,y:0,duration:0.35,ease:"back.out(2.4)",immediateRender:false}},t); tl.fromTo(s+" i",{{scale:2.2}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},t); }}
function cnty(s,t,v){{ const o={{v:1900}},el=document.querySelector(s); tl.fromTo(o,{{v:v-60}},{{v:v,duration:1.0,ease:"power2.out",immediateRender:false,onUpdate:()=>{{el.textContent=Math.round(o.v)+".";}}}},t); }}
{"".join(JS)}
tl.fromTo(".pu",{{scale:0.6,opacity:1}},{{scale:1.9,opacity:0,duration:1.1,repeat:{int(DL / 1.1) + 1},ease:"power1.out",immediateRender:false}},0);
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
    open(f"{d}/index.html", "w").write(pg); shutil.copy("scena.js", f"{d}/assets/scena.js")
    if not os.path.exists(f"{d}/hyperframes.json"):
        for x in ("hyperframes.json", "package.json"): shutil.copy(f"/root/Animacije-videi/jugoslavija/sample/video/{x}", f"{d}/{x}")
    return len(layers)
ONLY = [int(x) for x in os.environ.get("STR", "").split(",") if x]
for pi, (a, b) in enumerate(PAGES):
    if ONLY and pi not in ONLY: continue
    print("strana", pi, a, b, "slojeva", page(pi, a, b))
pops = [p["t"] for e in EVF for p in e["pol"]]
json.dump({"DUR": DUR, "segs": segs, "PAGES": PAGES, "pops": pops, "ovl": [e["ovl"] for e in EVF if e["ovl"]], "hook": [h[0] for h in hcut]}, open("vreme.json", "w"), indent=1)
print("trajanje", DUR)
