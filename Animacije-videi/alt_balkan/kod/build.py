# "Granice Balkana kroz svaku godinu" (1920x1080): glas -> vreme; oznake iz scenarija -> brojač, kamera, kartice, tačke; strane p0..pN
import json, os, re, math, html, shutil, datetime, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H); FPS = 30; Y0, YS = 1340, 700
D = json.load(open("sadrzaj.json")); G = json.load(open("data/granice.json")); Z8, Z9 = G["Z8"], G["Z9"]
R0 = 20037508.342789244; PXD = 256 * 256 / 360
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
# stalni nazivi gradova (1 = uvek, 2 = kad je kamera bliže)
GRL = [("CARIGRAD", 28.98, 41.01, 1), ("BEOGRAD", 20.46, 44.82, 1), ("BEČ", 16.37, 48.21, 1), ("BUDIM", 19.04, 47.50, 1), ("ATINA", 23.73, 37.98, 1),
       ("SOLUN", 22.94, 40.64, 1), ("SOFIJA", 23.32, 42.70, 1), ("BUKUREŠT", 26.10, 44.43, 1), ("VENECIJA", 12.34, 45.44, 1), ("RIM", 12.50, 41.90, 1),
       ("SARAJEVO", 18.41, 43.86, 1), ("ZAGREB", 15.98, 45.81, 1), ("SKOPLJE", 21.43, 42.00, 1), ("JEDRENE", 26.56, 41.68, 1),
       ("ANKARA", 32.85, 39.93, 1), ("KRAKOV", 19.94, 50.06, 1), ("NAPULJ", 14.27, 40.85, 1),
       ("NIŠ", 21.90, 43.32, 2), ("OHRID", 20.80, 41.12, 2), ("SKADAR", 19.51, 42.07, 2), ("CETINJE", 18.92, 42.39, 2), ("SPLIT", 16.44, 43.51, 2),
       ("ZADAR", 15.23, 44.12, 2), ("TRNOVO", 25.62, 43.08, 2), ("VARNA", 27.91, 43.21, 2), ("SMEDEREVO", 20.93, 44.66, 2), ("PRIZREN", 20.74, 42.21, 2),
       ("TEMIŠVAR", 21.23, 45.75, 2), ("JAŠI", 27.59, 47.16, 2), ("BURSA", 29.06, 40.18, 2), ("SMIRNA", 27.14, 38.42, 2), ("BRAŠOV", 25.60, 45.65, 2),
       ("PEČUJ", 18.23, 46.07, 2), ("POŽUN", 17.11, 48.15, 2), ("TRST", 13.77, 45.65, 2), ("KRF", 19.92, 39.62, 2), ("RODOS", 28.22, 36.43, 2),
       ("KANDIJA", 25.13, 35.34, 2), ("KOTOR", 18.77, 42.42, 2), ("NOVI SAD", 19.84, 45.25, 2), ("ODESA", 30.73, 46.48, 2), ("TRAPEZUNT", 39.72, 41.0, 2),
       ("SIVAS", 37.02, 39.75, 2), ("KONJA", 32.48, 37.87, 2), ("KAFA", 35.38, 45.03, 2), ("AZOV", 39.42, 47.1, 2), ("ALEP", 37.16, 36.2, 2), ("SINOP", 35.15, 42.02, 2), ("ZETA", 0, 0, 0)][:-1]
GR = [{"n": n, "x": round(px(lo, la)[0], 2), "y": round(px(lo, la)[1], 2), "t": t} for n, lo, la, t in GRL]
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
    k = x["id"]; toks, marks = parse(x["src"]); f = f"glas_b/{k}.wav"
    if os.path.exists(f) and os.path.exists(f"glas_b/{k}.json"):
        a, r = sf.read(f); n = len(a) / r; W = json.load(open(f"glas_b/{k}.json"))["words"]; est = False
    else:  # glas još nije snimljen: procena 0.42 s po reči
        W = [[j * 0.42, j * 0.42 + 0.36, w] for j, w in enumerate(toks)]; n = len(toks) * 0.42 + 0.2; est = True
    assert len(W) == len(toks), (k, len(W), len(toks))
    pre = 0.3 if k == "hook" else 0.12; post = 1.6 if k == "kraj" else 0.08
    s = {"key": k, "start": round(t, 3), "vo": round(t + pre, 3), "vo_dur": round(n, 3), "dur": round(pre + n + post, 3), "est": est, "toks": toks, "marks": marks,
         "w": [[round(t + pre + a, 3), round(t + pre + b, 3)] for a, b, _ in W]}
    segs.append(s); t += s["dur"]
DUR = round(t, 3)
# ---------- svetska mapa (z5 mozaik) ----------
SV = json.load(open("data/sat/svet.json")); WPD = 256 * 32 / 360
SVD = [{"f": q["f"], "x": round((q["W"] - SV["W"]) / SV["res"], 2), "y": round((SV["N"] - q["N"]) / SV["res"], 2), "w": round(q["w"] * q["res"] / SV["res"], 2), "h": round(q["h"] * q["res"] / SV["res"], 2)} for q in json.load(open("data/sat/svet_d.json"))]
def wpx(lon, lat):
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi; return (round((lon * R0 / 180 - SV["W"]) / SV["res"], 1), round((SV["N"] - y) / SV["res"], 1))
WLL = lambda v: [list(wpx(*map(float, q.split(",")))) for q in v.split(";")]
NPS, LBS, WOS, WCK, WAS, WMS, WLS, WRS, WGS = [], [], [], [], [], [], [], [], []
# ---------- sidra brojača, kamera, kartice, tačke ----------
ANC, CAMK, CARDS, MKS, EVG, POPS, OVR, HLS, ARS, ALLM, FOTS, RIV, SHK, BLS, BRK, FEND, TKS = [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], []
for s in segs:
    for ti, m in s["marks"]: ALLM.append(s["w"][ti][0])
ALLM.sort(); nxtm = lambda t: next((x for x in ALLM if x > t + 0.05), t + 4)
LL = lambda v: [list(px(*map(float, q.split(",")))) for q in v.split(";")]
for s in segs:
    for ti, m in s["marks"]:
        tw = s["w"][ti][0]; typ, val = m.split(":", 1)
        if typ in ("Y", "D", "S"): ANC.append([tw, round(fy(val), 5), 1 if typ == "D" else 0, 1 if typ == "S" else 0])
        elif typ == "K":
            lo, la, w = map(float, val.split(",")); x, y = px(lo, la); CAMK.append([tw, x, y, w * PXD])
        elif typ == "C":
            a, b, p_ = (val.split("|") + ["", ""])[:3]; CARDS.append({"t": tw, "a": a, "b": b, "big": a in ("ALTERNATIVNA ISTORIJA", "CARSTVO SRBA I ROMEJA", "BALKANSKA UNIJA", "GEO BALKAN"), "top": p_ == "T"})
        elif typ == "E": d_, k_ = val.split("|"); EVG.append({"t": tw, "d": d_, "k": k_.split(",")})
        elif typ == "P": POPS.append({"t": tw, "k": val.split(",")})
        elif typ == "O": v = val.split(","); x, y = px(float(v[0]), float(v[1])); OVR.append([tw, x, y, float(v[2]) if len(v) > 2 else 2.0, v[3] if len(v) > 3 else "", float(v[4]) if len(v) > 4 else 0.0, v[5] if len(v) > 5 else "", v[6] if len(v) > 6 else ""])
        elif typ == "R": v = val.split("|"); RIV.append({"t": tw, "n": v[0], "p": [[round(a, 1), round(b, 1)] for a, b in LL(v[1])], **({"L": float(v[2])} if len(v) > 2 else {})})
        elif typ == "N": v = (val.split("|") + ["", "", ""])[:4]; NPS.append({"t": tw, "v": v[0], "l": v[1], "i": v[2], "m": v[3]})
        elif typ == "L": lo, la, tx = val.split(",", 2); x, y = px(float(lo), float(la)); LBS.append({"t": tw, "x": round(x, 1), "y": round(y, 1), "n": tx})
        elif typ == "WO": WOS.append((tw, val == "1"))
        elif typ == "WK": lo, la, w = map(float, val.split(",")); WCK.append([tw, *wpx(lo, la), round(w * WPD, 1)])
        elif typ == "WA": WAS.append({"t": tw, "k": val})
        elif typ == "WM": lo, la, nm_, fl_ = val.split(","); WMS.append({"t": tw, "p": list(wpx(float(lo), float(la))), "n": nm_, "fl": fl_})
        elif typ == "WL": lo, la, tx = val.split(",", 2); WLS.append({"t": tw, "p": list(wpx(float(lo), float(la))), "n": tx})
        elif typ == "WR": k_, c_, fl_, p_, d_, lab_ = val.split("|"); WRS.append({"t": tw, "k": k_, "c": c_, "fl": fl_, "p": WLL(p_), "L": float(d_), "lab": lab_})
        elif typ == "WG": n_, p_ = val.split("|"); WGS.append({"t": tw, "n": n_.split(","), "p": WLL(p_)})
        elif typ == "Z": SHK.append({"t": tw, "d": float(val or 0.8)})
        elif typ == "X": x, y = px(*map(float, val.split(","))); BLS.append({"t": tw, "x": round(x, 1), "y": round(y, 1)})
        elif typ == "B": BRK.append(tw)
        elif typ == "T":
            v = val.split("|"); TKS.append({"t": round(tw, 3), "k": v[0], "p": [[round(a, 1), round(b, 1)] for a, b in LL(v[1])], "L": float(v[2]) if len(v) > 2 else 1.6, "h": float(v[3]) if len(v) > 3 else 3.5})
        elif typ == "G": FEND.append((tw, val))
        elif typ == "H":
            v = val.split(","); h = {"t": tw, "k": v[0], "c": v[3] if len(v) > 3 else "#ffffff"}
            if len(v) >= 3: h["x"], h["y"] = px(float(v[1]), float(v[2]))
            HLS.append(h)
        elif typ == "A":
            c_, p_, d_ = (val.split("|") + ["3.6"])[:3]; sh_ = ""
            if c_.startswith("^"): sh_, c_ = c_[1:].split(":", 1)
            st_ = "".join(ch for ch in c_ if ch in "~!%")
            ARS.append({"t": tw, "sh": sh_, "c": c_.lstrip("~!%"), "d": 1 if "~" in st_ else 0, "w": 1 if ("!" in st_ or "%" in st_) else 0, "sw": 1 if "!" in st_ else 0, "kn": 1 if "%" in st_ else 0, "L": float(d_), "p": [[round(a, 1), round(b, 1)] for a, b in LL(p_)]})
        elif typ == "F": v = (val.split("|") + ["", "", ""])[:4]; FOTS.append({"t": tw, "k": v[0], "a": v[1], "b": v[2], "m": v[3]})
        elif typ == "M":
            lo, la, nm, do = val.split(","); x, y = px(float(lo), float(la)); MKS.append({"a": tw, "do": fy(do), "x": round(x, 1), "y": round(y, 1), "n": nm})
ANC.sort(key=lambda a: a[0])
for a_ in TKS: a_["e"] = round(a_["t"] + a_["L"] + a_["h"], 3)
# strelice: lom na [[B:]] (prva oznaka B posle strelice, ako je pre njenog kraja)
for a_ in ARS:
    b_ = next((b for b in sorted(BRK) if b > a_["t"] + 0.3), None); a_["e"] = round(a_["t"] + a_["L"], 3); a_["br"] = 0
    if b_ is not None and b_ < a_["e"] + 0.01: a_["e"] = round(b_ + 0.55, 3); a_["br"] = 1
for r_ in RIV: r_["e"] = round(nxtm(r_["t"] + 0.6) if False else 0, 3)
# ---------- slike (Wikimedia Commons): polaroid sa strane ili velika slika ----------
FJ = json.load(open("slike/foto.json")); FOTS = [f for f in FOTS if f["k"].rsplit("_", 1)[0] in FJ]; FOTS.sort(key=lambda f: f["t"])
from PIL import Image as _Im
for i, f in enumerate(FOTS):
    ev, n = f["k"].rsplit("_", 1); f["src"] = FJ[ev][int(n)]["f"]; w_, h_ = _Im.open("slike/" + f["src"]).size; f["por"] = h_ > w_ * 1.05
    nx = FOTS[i + 1]["t"] if i + 1 < len(FOTS) else 1e9
    nc = next((c["t"] for c in CARDS if c["t"] > f["t"] + 0.3), 1e9)
    if "B" in f["m"] or "S" in f["m"]:
        f["e"] = round(min(nc - 0.1 if "B" in f["m"] else 1e9, f["t"] + (3.6 if "B" in f["m"] else 2.6), nx + (0.0 if "B" in f["m"] or "B" in FOTS[i + 1]["m"] else 0.7) if i + 1 < len(FOTS) else 1e9), 3)
    else:
        # slika traje do promene teme (veći pomak kamere), najviše 6.5 s; [[G:]] je zadati kraj; ista strana: nestaje pre sledeće
        ge = next((g_[0] for g_ in FEND if g_[1] == f["k"] and g_[0] > f["t"]), None)
        if ge is not None: e_ = ge - 0.05
        else:
            e_ = f["t"] + 6.5; prv = None
            for c_ in CAMK:
                if prv is not None and c_[0] > f["t"] + 0.3:
                    if math.hypot(c_[1] - prv[1], c_[2] - prv[2]) > 0.35 * max(c_[3], prv[3]) or max(c_[3], prv[3]) / min(c_[3], prv[3]) > 1.45: e_ = min(e_, c_[0] - 0.1); break
                prv = c_
        if i + 1 < len(FOTS):
            n_ = FOTS[i + 1]; same = ("L" in n_["m"]) == ("L" in f["m"])
            e_ = min(e_, n_["t"] - 0.05 if same or "B" in n_["m"] else 1e9)
        f["e"] = round(max(e_, f["t"] + 1.8), 3)
    pr = FOTS[i - 1] if i else None; f["st"] = (pr["st"] + 1) % 3 if pr and pr["e"] > f["t"] and "B" not in pr["m"] and ("L" in pr["m"]) == ("L" in f["m"]) else 0
if ANC[0][0] > 0: ANC.insert(0, [0, ANC[0][1], 0, 0])
for r_ in RIV:
    for s in segs:
        for i_, (a, b) in enumerate(s["w"]):
            if "L" in r_: r_["e"] = round(r_["t"] + r_["L"], 3); break
            if a >= r_["t"] - 0.01 and s["toks"][i_].endswith((".", "!", "?")): r_["e"] = round(max(b + 0.6, r_["t"] + 2.6), 3); break
        if r_["e"]: break
def god(t):
    if t <= ANC[0][0]: return ANC[0][1]
    for a, b in zip(ANC, ANC[1:]):
        if t < b[0]:
            if b[2]: return a[1]
            g = b[0] - a[0]; ts = a[0] if b[3] else b[0] - min(2.6, 0.7 * g)
            return a[1] if t <= ts else a[1] + (b[1] - a[1]) * (t - ts) / max(1e-6, b[0] - ts)
    return ANC[-1][1]
# zadržana kamera: svrsishodan lagani prilaz (zum + pomak ka mestu o kom se priča u tom trenutku)
def push(t0, t1, p):
    L_ = t1 - t0; F = [(m["x"], m["y"]) for m in MKS if t0 - 0.3 <= m["a"] <= t1] + [(b["x"], b["y"]) for b in BLS if t0 <= b["t"] <= t1] + [tuple(o[1:3]) for o in OVR if t0 - 0.3 <= o[0] <= t1] + [tuple(q) for a_ in TKS + ARS if t0 - 1.5 <= a_["t"] <= t1 for q in a_["p"]]
    FA = list(F); F = [f for f in F if abs(f[0] - p[0]) < p[2] * 0.45 and abs(f[1] - p[1]) < p[2] * 0.27]
    z = 0.92 if L_ < 3.5 else (0.84 if L_ < 7 else 0.76); k = 0.0 if L_ < 3.5 else 0.3
    fx, fy_ = (sum(f[0] for f in F) / len(F), sum(f[1] for f in F) / len(F)) if F else (p[0], p[1])
    if FA:  # sve važne tačke moraju ostati u kadru
        nx_, ny_ = p[0] + (fx - p[0]) * k, p[1] + (fy_ - p[1]) * k
        need = max(max(abs(f[0] - nx_) for f in FA) / (0.42 * p[2]), max(abs(f[1] - ny_) for f in FA) / (0.42 * p[2] * 9 / 16)); z = min(1.0, max(z, need))
        if need >= 0.97: return list(p)
    return [p[0] + (fx - p[0]) * k, p[1] + (fy_ - p[1]) * k, p[2] * z]
# duže mirovanje bez važnih tačaka: kamera ide od gore ka dole (bliže), pa odzumira da se vidi sve
def hold(t0, t1, p):
    L_ = t1 - t0; F = [(m["x"], m["y"]) for m in MKS if t0 - 0.3 <= m["a"] <= t1] + [(b["x"], b["y"]) for b in BLS if t0 <= b["t"] <= t1] + [tuple(o[1:3]) for o in OVR if t0 - 0.3 <= o[0] <= t1] + [tuple(q) for a_ in TKS + ARS if t0 - 1.5 <= a_["t"] <= t1 for q in a_["p"]]
    if L_ < 4.5 or F: return [push(t0, t1, p)]
    h = p[2] * 9 / 16; zi = 0.74; zo = min(25 * PXD / p[2], 1.1)
    return [[round(t0 + 0.24 * L_, 3), p[0], p[1] - 0.17 * h, p[2] * zi], [round(t0 + 0.68 * L_, 3), p[0], p[1] + 0.17 * h, p[2] * zi], [p[0], p[1], p[2] * zo]]
# kamera: pokret kreće 0.3 s pre reči i traje do 2 s (kraće ako sledeći dolazi ranije)
CAMK.sort(key=lambda c: c[0]); CAM = [[0] + CAMK[0][1:]]; WHIP = []
for i, c in enumerate(CAMK):
    nxt = CAMK[i + 1][0] if i + 1 < len(CAMK) else DUR; a = max(CAM[-1][0] + 0.05, c[0] - 0.2); p = CAM[-1][1:]; dist = math.hypot(c[1] - p[0], c[2] - p[1])
    far = dist > 0.9 * max(p[2], c[3]); zr = max(p[2], c[3]) / min(p[2], c[3])
    b = min(a + (0.8 if far else (0.9 if zr > 2.2 else 1.05)), nxt - 0.25); b = max(b, a + 0.45)
    if a - CAM[-1][0] > 2.5: kk = hold(CAM[-1][0], a, p); CAM.extend(kk[:-1]); p = kk[-1]
    CAM.append([round(a, 3)] + p)
    if dist > 2.6 * max(p[2], c[3]) and b - a > 0.7:  # vrlo dug skok: blago odzumiraj na pola puta
        CAM.append([round((a + b) / 2, 3), (p[0] + c[1]) / 2, (p[1] + c[2]) / 2, min(25 * PXD, max(p[2], c[3], dist * 0.8))])
    if far or zr > 2.2: WHIP.append([round(a, 3), round(b - a, 3)])
    CAM.append([round(b, 3)] + c[1:])
if DUR - CAM[-1][0] > 2.5: kk = hold(CAM[-1][0], DUR, CAM[-1][1:]); CAM.extend(kk[:-1]); CAM.append([DUR] + kk[-1])
# kamera nikad ne sme da pokaže ivicu mape
CB = [round(px(7.5, 50.3)[0], 1), round(px(7.5, 50.3)[1], 1), round(px(41.75, 33.65)[0], 1), round(px(41.75, 33.65)[1], 1)]
def clampc(x, y, w):
    w = min(w, CB[2] - CB[0], (CB[3] - CB[1]) * 16 / 9); h = w * 9 / 16
    return [round(min(max(x, CB[0] + w / 2), CB[2] - w / 2), 2), round(min(max(y, CB[1] + h / 2), CB[3] - h / 2), 2), round(w, 2)]
CAM = [[k[0]] + clampc(*k[1:]) for k in CAM]
for e_ in EVG: e_["e"] = next((p["t"] for p in POPS if p["t"] > e_["t"]), e_["t"] + 4)
for p in POPS: p["e"] = nxtm(p["t"])
for m in MKS:
    tb = next((k / FPS for k in range(int(m["a"] * FPS), int(DUR * FPS)) if god(k / FPS) >= m["do"]), DUR); m["b"] = round(tb, 3)
# ---------- provera: tačke, strelice, reke van zone titlova / kutije godine / ivice ----------
def camAt(tt):
    K = CAM
    if tt <= K[0][0]: return K[0][1:]
    for p, q in zip(K, K[1:]):
        if tt <= q[0]: u = max(0, min(1, (tt - p[0]) / max(1e-6, q[0] - p[0]))); u = u * u * (3 - 2 * u); return [p[1] + (q[1] - p[1]) * u, p[2] + (q[2] - p[2]) * u, math.exp(math.log(p[3]) + (math.log(q[3]) - math.log(p[3])) * u)]
    return K[-1][1:]
def scr(x, y, tt):
    cx, cy, vw = camAt(tt); s_ = 1920 / vw; return ((x - cx + vw / 2) * s_, (y - cy + vw * 1080 / 1920 / 2) * s_)
# tačka/udar se pojavi tek kad kamera stigne (ako je kamera u pokretu ka tom mestu)
def _vid(m_, k, f=0.4): return abs(m_["x"] - k[1]) < f * k[3] and abs(m_["y"] - k[2]) < f * k[3] * 9 / 16
for m_ in MKS + BLS:
    tk = "a" if "a" in m_ else "t"; t_ = m_[tk]; ca = camAt(t_)
    if _vid(m_, [0] + list(ca), 0.42): continue
    nk = next((k for k in CAM if t_ < k[0] <= t_ + 2.4 and _vid(m_, k)), None)
    if nk: m_[tk] = round(nk[0] - 0.1, 3)
LOS = []
def chk(nm, pts, a, b, pad=0):
    for k in range(int(a * 10), int(b * 10) + 1, 3):
        tt = k / 10
        for (x, y) in pts:
            X, Y = scr(x, y, tt)
            if Y > 1040 - pad or Y < 60 + pad or X < 40 + pad or X > 1880 - pad or (X < 430 and Y < 250) or (400 < X < 1520 and Y < 115) or (700 < X < 1220 and 760 < Y < 850): LOS.append((round(tt, 1), nm, round(X), round(Y))); return
for m in MKS: chk("M " + m["n"], [(m["x"], m["y"])], m["a"] + 0.5, min(m["b"], m["a"] + 3.5))
for a_ in ARS: chk("A " + a_["c"] + " " + str(a_["p"][-1]), [tuple(a_["p"][0]), tuple(a_["p"][-1])], a_["t"] + 1.0, a_["e"] - 0.1)
for r_ in RIV: chk("R " + r_["n"], [tuple(p) for p in r_["p"]], r_["t"] + 0.5, r_["e"] - 0.3)
for b_ in BLS: chk("X", [(b_["x"], b_["y"])], b_["t"], b_["t"] + 0.5)
open("provera/zona.txt", "w").write("\n".join(map(str, LOS)) + "\n"); print("zona titlova / ivica:", len(LOS))

# ---------- svetska mapa: prozori, kamera, stavke ----------
WOS.sort(); WIN = []
for t_, on in WOS:
    if on: WIN.append([t_, None])
    elif WIN and WIN[-1][1] is None: WIN[-1][1] = t_
WIN = [[round(a, 3), round(b if b is not None else DUR, 3)] for a, b in WIN]
def winof(t_): return next((w for w in WIN if w[0] - 0.05 <= t_ <= w[1]), None)
WCAM = []
for w in WIN:
    ks = sorted([k for k in WCK if w[0] - 0.05 <= k[0] <= w[1]])
    if not ks: continue
    WCAM.append([round(w[0] - 0.8, 3)] + ks[0][1:]); WCAM.append([round(w[0], 3)] + ks[0][1:])
    for k in ks[1:]:
        a = max(WCAM[-1][0] + 0.05, k[0] - 0.2); WCAM.append([round(a, 3)] + WCAM[-1][1:]); WCAM.append([round(min(a + 1.25, w[1]), 3)] + k[1:])
    WCAM.append([round(w[1] + 0.8, 3)] + WCAM[-1][1:])
from shapely.geometry import shape as _shp, Polygon as _Pg, Point as _Pt, box as _bx
from shapely.ops import unary_union as _uu
_NE = json.load(open("/root/Animacije-videi/granice/izvori/ne/land.geojson"))
_WL = _uu([_shp(f["geometry"]).buffer(0) for f in _NE["features"] if _shp(f["geometry"]).intersects(_bx(-110, -10, 85, 65))]).buffer(0)
WAD = {"timur": ([(44.5, 41.5), (48, 43.2), (52, 45.5), (58, 46), (66, 45), (72, 43.5), (76, 39.5), (74, 35), (71, 31), (66, 28), (61, 25.5), (57, 26), (53, 27.5), (49, 30), (46, 32.5), (42.5, 35.5), (39.5, 37.5), (38.8, 39.6), (40.5, 41.2)], "tim", "TIMUROVO CARSTVO"),
       "osm": ([(26.2, 41.2), (29.5, 41.2), (31.5, 41.3), (33.6, 41.9), (34.3, 40.2), (33.8, 38.3), (32.5, 37.2), (29.5, 36.6), (27.4, 37.0), (26.3, 38.5), (26.1, 39.9)], "tr", "OSMANLIJE"),
       "raguza": ([(-59.55 + 0.42 * math.cos(a_ / 20 * 6.283), 13.15 + 0.42 * math.sin(a_ / 20 * 6.283)) for a_ in range(20)], "du", ""),
       "spanija": ([(-82, 23.2), (-74, 20.5), (-68, 18.5), (-64, 18.2), (-61.5, 11), (-63, 10.6), (-70, 12), (-75, 10.5), (-77.5, 8.5), (-80, 8), (-83, 9.5), (-86, 13), (-91, 14), (-96, 16), (-105, 20), (-106, 24), (-101, 27), (-97, 26), (-97.5, 22), (-95, 19), (-91, 19), (-90, 21.5), (-87, 21.5), (-84.5, 22)], "es", "ŠPANSKI"),
       "engleska": ([(-81, 31), (-79, 33.5), (-76, 35), (-75.5, 37.5), (-74, 40), (-71, 41.3), (-70, 43.5), (-67, 44.8), (-69, 46), (-72, 45.5), (-75, 44), (-78, 42), (-80, 39), (-82, 35), (-83, 32)], "en", "ENGLESKI")}
def wrings(g):
    out = []
    for q in getattr(g, "geoms", [g]):
        if q.geom_type != "Polygon" or q.area < 0.02: continue
        out.append([list(wpx(a, b)) for a, b in q.exterior.coords])
    return out
WA2 = []
for a_ in WAS:
    pts, fl_, lab_ = WAD[a_["k"]]; P_ = _Pg(pts).buffer(0); g_ = P_ if a_["k"] == "raguza" else P_.intersection(_WL).buffer(0)
    bx = g_.bounds; c_ = {"timur": _Pt(60, 37), "spanija": _Pt(-99.5, 21.5), "engleska": _Pt(-77.5, 39.5), "osm": _Pt(30.2, 39.2)}.get(a_["k"]) or g_.representative_point()
    WA2.append({"t": a_["t"], "R": wrings(g_), "fl": fl_, "lab": lab_, "c": list(wpx(c_.x, c_.y)), "b": [*wpx(bx[0], bx[3]), *wpx(bx[2], bx[1])], "o": list(wpx(*pts[0]))})
for L_ in (WA2, WMS, WLS, WRS, WGS):
    for x in L_: w = winof(x["t"]); x["e"] = w[1] if w else x["t"] + 4
# ---------- natpisi na mapi ([[L:]]): traju do sledećeg pomeranja kamere, 2.5–4.5 s ----------
for l_ in LBS:
    nk = next((c[0] for c in CAMK if c[0] > l_["t"] + 0.3), DUR); l_["e"] = round(max(l_["t"] + 2.5, min(l_["t"] + 4.5, nk - 0.1)), 3)
# ---------- paneli sa brojevima: strana bez slike ----------
def fmtn(v): return f"{v:,}".replace(",", ".")
for i, n_ in enumerate(NPS):
    nx = NPS[i + 1]["t"] if i + 1 < len(NPS) else 1e9; n_["e"] = round(min(n_["t"] + 3.6, nx - 0.2), 3)
    occ_ = set("L" if "L" in f["m"] else "R" for f in FOTS if "B" not in f["m"] and f["t"] - 0.3 < n_["e"] and f["e"] > n_["t"] - 0.3)
    n_["side"] = "R" if "R" not in occ_ else ("L" if "L" not in occ_ else "C")
# ---------- automatsko isticanje država i gradova koje narator pominje ----------
import unicodedata
def fold(t_): return "".join(ch for ch in unicodedata.normalize("NFD", t_) if unicodedata.category(ch) != "Mn").upper().replace("Đ", "DJ")
LBF = {}
for o in G["F"]:
    if o["fk"] and o["gl"] and " " not in o["gl"].strip() and len(o["gl"]) >= 5: LBF.setdefault(fold(o["gl"])[:5], o["fk"])
HT = sorted(h["t"] for h in HLS); last_ = -9
for s in segs:
    for i_, tk in enumerate(s["toks"]):
        w_ = re.sub(r"[^\w]", "", tk)
        if not w_ or not w_[0].isupper(): continue
        f_ = LBF.get(fold(w_)[:5]) if len(w_) >= 5 else None; t_ = s["w"][i_][0]
        if f_ and t_ - last_ > 2.5 and all(abs(t_ - h) > 3 for h in HT): HLS.append({"t": round(t_, 3), "k": f_, "c": "#ffffff"}); last_ = t_
for c in GR:
    N_ = fold(c["n"].split()[0]); c["pu"] = []
    for s in segs:
        for i_, tk in enumerate(s["toks"]):
            w_ = re.sub(r"[^\w]", "", tk)
            if not w_ or not w_[0].isupper(): continue
            F_ = fold(w_)
            ok = (F_ == N_ or (F_.startswith(N_) and len(F_) <= len(N_) + 2)) if len(N_) <= 4 else (F_[:len(N_) - 1] == N_[:len(N_) - 1] and len(F_) <= len(N_) + 3)
            if ok and not winof(s["w"][i_][0]): c["pu"].append(round(s["w"][i_][0], 3))
# ---------- filmski efekti kamere: nagib (dutch) na brzim skokovima, 3D nagib na bitkama i velikim karticama ----------
CFX = []
for j_, (a_, d_) in enumerate(WHIP): CFX.append({"t": a_, "d": d_, "rz": 3.2 if j_ % 2 else -3.2, "rx": 0})
for z in SHK: CFX.append({"t": round(z["t"] - 0.25, 3), "d": 2.2, "rz": 0, "rx": 13})
for c in CARDS:
    if c["big"]: CFX.append({"t": round(c["t"] - 0.15, 3), "d": 2.6, "rz": 0, "rx": 10})
CFX.sort(key=lambda q: q["t"])
# ---------- vremenska linija: važni događaji ----------
MSL = [("1356-04-24", "CARIGRAD"), ("1402-07-28", "ANKARA"), ("1494-09-01", "BEOGRAD"), ("1508-06-01", "MOST"), ("1571-10-07", "LEPANT"), ("1700-06-01", "CRNO MORE"), ("1810-03-01", "MORAVA"), ("1856-05-01", "EKSPRES"), ("2026-01-01", "UNIJA")]
MS = []
_seen = next(s["start"] for s in segs if s["key"] == "razlaz")
for d_, nm_ in MSL:
    yv = fy(d_) - 0.004; t_ = next((k / FPS for k in range(int(_seen * FPS), int(DUR * FPS)) if god(k / FPS) >= yv), None)
    if t_ is None or t_ < 3: continue
    _seen = t_; MS.append({"t": round(t_, 3), "y": int(d_[:4]), "n": nm_, "x": round((fy(d_) - Y0) / YS * 100, 3)})
for i, m in enumerate(MS):
    m["up"] = i % 2 == 0; m["e"] = round(min(m["t"] + 4.0, MS[i + 1]["t"] - 0.25) if i + 1 < len(MS) else m["t"] + 4.0, 3)
    prv = [q for q in MS[:i] if q["up"] == m["up"] and q.get("ty")]; m["ty"] = not prv or (m["x"] - prv[-1]["x"]) * 11.2 >= 34
MES = ["JANUAR", "FEBRUAR", "MART", "APRIL", "MAJ", "JUN", "JUL", "AVGUST", "SEPTEMBAR", "OKTOBAR", "NOVEMBAR", "DECEMBAR"]
RD = [[round(fy(d_), 5), f"{int(d_[8:])}. {MES[int(d_[5:7]) - 1]}"] for d_ in ("1355-12-20", "1356-04-24", "1402-07-28", "1492-10-12", "1494-09-01", "1571-10-07", "1683-07-14", "1914-06-28", "1914-08-04", "1918-11-11", "3389-06-15", "3453-05-29", "3521-08-29", "3541-08-29")]
# ---------- stanja mape i prelazi (glatko razlivanje) ----------
from shapely.geometry import Polygon as SP, Point
from shapely.ops import unary_union, nearest_points
BALKP = SP([px(*p) for p in G["BALK"]])
N = int(DUR * FPS) + 2; GY = [god(k / FPS) for k in range(N)]
REC = [o for o in G["F"] if o["fk"] or o["L"] == "de"]; IDX = {o["id"]: o for o in REC}
for o in REC: o["_s"], o["_e"] = fy(o["s"]), fy(min(o["e"], "3998-12-31"))
alive = lambda g: tuple(o["id"] for o in REC if o["_s"] <= g + 2e-5 < o["_e"])
GC = {}
def rgeom(o):
    if o["id"] not in GC:
        acc = None
        for r in o["R"]:
            if len(r) < 3: continue
            p = SP(r).buffer(0); acc = p if acc is None else acc.symmetric_difference(p)
        GC[o["id"]] = (acc or SP()).intersection(BALKP).buffer(0)
    return GC[o["id"]]
gkey = lambda o: (o["fk"] or "de") + "|" + o["L"]
from PIL import Image as _I0
SOLID = {k: "#%02x%02x%02x" % _I0.open(f"data/fl/{k}.png").convert("RGB").getpixel((3, 3)) for k in ("rs", "csr", "vz", "bg", "tr", "bey", "bs", "ve", "wal", "mol", "hor", "ana", "uni", "au", "du")}
STRETCH = {"hu", "hun", "at", "fr", "ger", "ro", "it", "pl", "trn"}
def groups(ids):
    gs = {}
    for i in ids: gs.setdefault(gkey(IDX[i]), []).append(i)
    out = []
    for k, m in gs.items():
        bb = [IDX[i]["fb"] for i in m if IDX[i]["fb"]]; top = max(m, key=lambda i: IDX[i]["ar"]); f_ = k.split("|")[0]
        if bb:
            x0, y0, x1, y1 = min(b[0] for b in bb), min(b[1] for b in bb), max(b[2] for b in bb), max(b[3] for b in bb); w, h = x1 - x0, y1 - y0
            if f_ in STRETCH: r = [round(x0 - w * 0.01, 1), round(y0 - h * 0.01, 1), round(w * 1.02, 1), round(h * 1.02, 1)]
            else:
                an = IDX[top]["an"] or [(x0 + x1) / 2, (y0 + y1) / 2]; cx, cy = an
                hw, hh = max(cx - x0, x1 - cx) * 1.03, max(cy - y0, y1 - cy) * 1.03
                if hw / max(hh, 1) > 4 / 3: hh = hw * 3 / 4
                else: hw = hh * 4 / 3
                if f_ in SOLID and hw > 440: hw, hh = 440, 330
                r = [round(cx - hw, 1), round(cy - hh, 1), round(2 * hw, 1), round(2 * hh, 1)]
        else: r = None
        out.append({"k": k, "f": f_, "m": m, "r": r, **({"bg": SOLID[f_]} if f_ in SOLID else {}), "lab": IDX[top]["gl"], "an": IDX[top]["an"], "ar": round(sum(IDX[i]["ar"] for i in m), 3), "_a": sum(rgeom(IDX[i]).area for i in m)})
    out.sort(key=lambda g: -g["_a"]); return out
GGC = {}
def ggeom(k, m):
    key = (k, tuple(sorted(m)))
    if key not in GGC: GGC[key] = unary_union([rgeom(IDX[i]) for i in m]).buffer(0)
    return GGC[key]
def rings_of(g, tol=2.5):
    out = []
    for p in getattr(g.simplify(tol), "geoms", [g.simplify(tol)]):
        if p.geom_type == "Polygon" and p.area > 250: out.append([[round(a, 1), round(b, 1)] for a, b in p.exterior.coords])
    return out
STATES, EVS = [], []; cur = None
for k in range(N):
    a = alive(GY[k])
    if a != cur: STATES.append(a); EVS.append({"t": round(k / FPS, 3)}); cur = a
# kratkotrajna međustanja (< 0.2 s, npr. zapis se završi frejm pre nego što počne sledeći) spajaju se sa sledećim
_k = 1
while _k < len(EVS) - 1:
    if EVS[_k + 1]["t"] - EVS[_k]["t"] < 0.2: EVS[_k + 1]["t"] = EVS[_k]["t"]; del EVS[_k]; del STATES[_k]
    else: _k += 1
for o in OVR:  # razlivanje počinje od stanja koje sledi u narednih 0.35 s
    if o[4] not in ("l", "f", "c"): continue
    k0 = next((n for n, ev in enumerate(EVS) if o[0] - 0.25 <= ev["t"] <= o[0] + 4), None)
    while k0 is not None and k0 + 1 < len(EVS) and EVS[k0 + 1]["t"] - EVS[k0]["t"] < 0.35: EVS[k0 + 1]["t"] = EVS[k0]["t"]; del EVS[k0]; del STATES[k0]
for o in OVR:  # prelazi unutar razlivanja čekaju njegov kraj i spajaju se u jedan
    if o[4] not in ("l", "f", "c"): continue
    k0 = next((n for n, ev in enumerate(EVS) if o[0] - 0.25 <= ev["t"] <= o[0] + 4), None)
    if k0 is None: continue
    end = EVS[k0]["t"] + o[3]; ins = [n for n in range(k0 + 1, len(EVS)) if EVS[n]["t"] < end + 0.1]
    if ins:  # razlivanje ide pravo do stanja na kraju svog prozora
        STATES[k0] = STATES[ins[-1]]
        for n in ins[::-1]: del EVS[n]; del STATES[n]
_k = 1
while _k < len(EVS) - 1:
    if EVS[_k + 1]["t"] - EVS[_k]["t"] < 0.2 and not any(o[4] in ("l", "f", "c") and o[0] - 0.25 <= EVS[_k]["t"] <= o[0] + 4 for o in OVR): EVS[_k + 1]["t"] = EVS[_k]["t"]; del EVS[_k]; del STATES[_k]
    else: _k += 1
SG = [groups(s) for s in STATES]
import numpy as np
from skimage.graph import MCP_Geometric
from rasterio.features import rasterize
from affine import Affine
from scipy.ndimage import zoom, gaussian_filter, distance_transform_edt
from PIL import Image as _IP
os.makedirs("data/polja", exist_ok=True)
def polje(reg, src, O, n):
    x0, y0, x1, y1 = reg.bounds; pad = 8; x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    st = max(1.5, (x1 - x0) / 900, (y1 - y0) / 900); W_, H_ = int((x1 - x0) / st) + 2, int((y1 - y0) / st) + 2
    tr = Affine(st, 0, x0, 0, st, y0)
    m = rasterize([reg], out_shape=(H_, W_), transform=tr, all_touched=True).astype(bool)
    if m.sum() < 20: return None
    rng = np.random.default_rng(1000 + n); nz = np.zeros((H_, W_))
    for oc, amp in ((90, 1.0), (36, 0.55), (14, 0.3), (6, 0.15)):  # fbm šum (veličina u svetskim px)
        o_ = max(2, int(oc / st)); g = rng.random((H_ // o_ + 4, W_ // o_ + 4)); nz += amp * zoom(g, o_, order=3)[:H_, :W_]
    nz = (nz - nz.mean()) / (nz.std() + 1e-6); cost = np.exp(0.55 * nz)
    cost[~m] = -1
    sm_ = rasterize([src.buffer(3 * st)], out_shape=(H_, W_), transform=tr, all_touched=True).astype(bool) if not src.is_empty else np.zeros_like(m)
    s_ = sm_ & m
    if s_.sum() == 0:  # izvor: tačka u oblasti najbliža O
        yy, xx = np.nonzero(m); k = np.argmin((xx * st + x0 - O[0]) ** 2 + (yy * st + y0 - O[1]) ** 2); s_ = np.zeros_like(m); s_[yy[k], xx[k]] = True
    mcp = MCP_Geometric(cost, fully_connected=True); cum, _ = mcp.find_costs(list(zip(*np.nonzero(s_))))
    cum = cum * st; ok = m & np.isfinite(cum); dm = float(cum[ok].max()) if ok.any() else 1.0
    f = np.where(ok, cum / max(dm, 1e-6), 1.0); f[~m] = 0
    idx = distance_transform_edt(~m, return_distances=False, return_indices=True); f = f[idx[0], idx[1]]  # vrednost izvan oblasti = najbliža unutra
    f = gaussian_filter(f, 1.0); v = np.clip(np.round(f * 65535), 0, 65535).astype(np.uint32)
    im = np.zeros((H_, W_, 4), np.uint8); im[..., 0] = v >> 8; im[..., 1] = v & 255; im[..., 3] = 255
    fn = f"ev{n:03d}.png"; _IP.fromarray(im, "RGBA").save("data/polja/" + fn)
    return {"f": fn, "x": round(x0, 2), "y": round(y0, 2), "st": round(st, 4), "w": W_, "h": H_, "dm": round(dm, 1)}
# razlivanje ([[O:...,l]]): ništa drugo ne prekida sporo razlivanje — kasniji prelazi u tom prozoru čekaju njegov kraj
used_ovr = set()
for n, ev in enumerate(EVS):
    ev["m"] = "i"; ev["D"] = 0
    if n == 0: continue
    gap = (EVS[n + 1]["t"] if n + 1 < len(EVS) else DUR) - ev["t"]
    old = {g["k"]: ggeom(g["k"], g["m"]) for g in SG[n - 1]}; new = {g["k"]: ggeom(g["k"], g["m"]) for g in SG[n]}
    gains, losses = [], []
    for k_ in set(old) | set(new):
        A, B = old.get(k_, SP()), new.get(k_, SP())
        if A.equals(B): continue
        ga, lo = B.difference(A).buffer(-1).buffer(1), A.difference(B).buffer(-1).buffer(1)
        if ga.area > 0: gains.append((ga.area, k_, ga))
        if lo.area > 0: losses.append((lo.area, k_, lo))
    ov = next((o for o in OVR if o[0] - 0.25 <= ev["t"] <= o[0] + 4 and id(o) not in used_ovr), None)
    if ov: used_ovr.add(id(ov))
    TH = 400
    lq = bool(ov and ov[4] in ("l", "f"))
    if ov and ov[4] == "c" and (gains or losses): ev.update({"m": "c", "D": round(ov[3], 3)}); continue
    if ov and ov[4] in ("s", "g") and (gains or losses):
        mode = ov[4]; allq = gains + losses; _, mk_, mg = max(allq, key=lambda q: q[0]); reg = unary_union([q[2] for q in allq if q[0] > TH / 4]); base = None
    elif gains and max(gains)[0] > TH: mode = "g"; _, mk_, mg = max(gains, key=lambda q: q[0]); reg = unary_union([q[2] for q in gains if q[0] > TH / 4]); base = old.get(mk_)
    elif losses and max(losses)[0] > TH: mode = "s"; _, mk_, mg = max(losses, key=lambda q: q[0]); reg = unary_union([q[2] for q in losses if q[0] > TH / 4]); base = new.get(mk_)
    else: continue
    if ov: O = (ov[1], ov[2])
    elif base is not None and not base.is_empty: O = tuple(nearest_points(base, mg.centroid)[0].coords[0])
    else: c_ = mg.representative_point(); O = (c_.x, c_.y)
    bx = reg.bounds; R = max(math.hypot(x - O[0], y - O[1]) for x in (bx[0], bx[2]) for y in (bx[1], bx[3])) * 1.04 + 10
    D = ov[3] if lq else min(ov[3] if ov else 2.0, 0.85 * gap)
    F0 = None
    if ov and ov[4] == "f":  # front: domet duž pravca, samo kroz oblast koja se menja
        ca, sa = math.cos(math.radians(ov[5])), math.sin(math.radians(ov[5])); pts_ = [c for g_ in getattr(reg, "geoms", [reg]) if g_.geom_type == "Polygon" and g_.area > 250 for c in g_.exterior.coords]
        pr_ = [(x - O[0]) * ca + (y - O[1]) * sa for x, y in pts_] or [0, R]; F0 = round(max(0, min(pr_)) - 5, 1); R = max(pr_) + 8
    if D < 0.08: continue
    ev.update({"m": mode, "D": round(D, 3), "O": [round(O[0], 1), round(O[1], 1)], "R": round(R, 1), **({"lq": 1} if lq else {}), **({"fa": ov[5], "f0": F0, "fk": ov[6], "fd": ov[7]} if ov and ov[4] == "f" else {})})
    if D >= 0.5: ev["gr"] = rings_of(reg)
    if D >= 0.5:  # organsko širenje: mapa vremena dolaska (geodetska udaljenost kroz kopno + šum)
        if ov and ov[4] != "f": src_ = Point(O).buffer(12)
        elif mode == "g" and base is not None and not base.is_empty: src_ = base
        else: src_ = unary_union([v_ for k_, v_ in new.items() if k_ != mk_] or [SP()])
        F_ = polje(reg, src_, O, n)
        if F_: ev["F"] = F_
for n, ev in enumerate(EVS): ev["s"] = n
print("stanja", len(STATES), "prelaza", sum(1 for e in EVS if e["m"] != "i"))
GH = []
for e_ in EVG:
    gs = [g for g in groups(alive(fy(e_["d"]))) if g["f"] in e_["k"]]; GH.append({"t": e_["t"], "e": e_["e"], "g": gs})
REPI = []
for k in range(N):
    a = False
    if a and (not REPI or REPI[-1][1] is not None): REPI.append([k / FPS, None])
    if not a and REPI and REPI[-1][1] is None: REPI[-1][1] = k / FPS
if REPI and REPI[-1][1] is None: REPI[-1][1] = DUR
json.dump({"EVS": [[e["t"], e["D"], e["m"]] for e in EVS if e["m"] != "i"], "POPS": POPS, "ARS": [[a_["t"]] for a_ in ARS], "FOT": [[f["t"], 1 if "B" in f["m"] else 0] for f in FOTS], "SHK": SHK, "BLS": [[b["t"]] for b in BLS], "TKS": [[a_["t"], len(a_["p"])] for a_ in TKS], "BRK": [[a_["e"] - 0.55] for a_ in ARS if a_["br"]], "SW": [[a_["t"] + 1.0] for a_ in ARS if a_["sw"]], "KN": [[a_["t"]] for a_ in ARS if a_["kn"]], "RIV": [[r_["t"]] for r_ in RIV], "HLS": [[h["t"]] for h in HLS], "GH": [[x["t"], x["e"]] for x in GH], "DUR": DUR, "segs": [{k: v for k, v in s.items() if k not in ("toks", "marks")} for s in segs], "CARDS": CARDS, "ANC": ANC,
           "MS": [[m["t"]] for m in MS], "WH": WHIP, "NP": [[n_["t"], n_["m"]] for n_ in NPS], "WIN": WIN, "WR": [[x["t"], x["k"]] for x in WRS], "LB": [[l_["t"]] for l_ in LBS], "WA": [[x["t"]] for x in WA2], "WM": [[x["t"]] for x in WMS], "CFX": CFX, "YEARS": [[round(k / FPS, 3), int(GY[k])] for k in range(1, N) if int(GY[k]) != int(GY[k - 1])]}, open("vreme.json", "w"))
# ---------- natpisi (titlovi) ----------
CAPS = []
for s in segs:
    toks = s["toks"]; i = 0
    while i < len(toks):
        j = min(len(toks), i + 2)
        for q in range(i, j):
            if re.search(r"[.!?:,]$", toks[q]): j = q + 1; break
        if j - i == 2 and len(toks[i]) + len(toks[i + 1]) > 15: j = i + 1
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
    ev0 = max(n for n, e in enumerate(EVS) if e["t"] <= T0 + 0.01); ev1 = max(n for n, e in enumerate(EVS) if e["t"] <= T1 + 0.05)
    PE = [dict(EVS[n]) for n in range(max(0, ev0 - 1), ev1 + 1)]
    PS = {e["s"]: [{k: v for k, v in g.items() if not k.startswith("_")} for g in SG[e["s"]]] for e in PE}
    GHp = [{"t": x["t"], "e": x["e"], "g": [{k: v for k, v in g.items() if not k.startswith("_")} for g in x["g"]]} for x in GH if inw(x["t"], x["e"] + 0.8)]
    ids = set(i for st in PS.values() for g in st for i in g["m"]) | set(i for x in GHp for g in x["g"] for i in g["m"])
    FF = [{k: o[k] for k in ("id", "lvl", "L", "R", "p")} for o in REC if o["id"] in ids]
    FLK = sorted(set(g["f"] for st in PS.values() for g in st if g["f"] != "de") | set(g["f"] for x in GHp for g in x["g"]) | set(a_["sh"] for a_ in ARS if a_["sh"]) | set("tok_" + k_ for e_ in PE for k_ in (e_.get("fk"), e_.get("fd")) if k_) | set("tok_" + a_["k"] for a_ in TKS if a_["t"] < T1 + 0.5 and a_["e"] > T0 - 0.5))
    WINp = [w for w in WIN if inw(w[0] - 1, w[1] + 1)]
    Wp = {k_: [x for x in L_ if inw(x["t"], x["e"] + 1)] for k_, L_ in (("WA", WA2), ("WM", WMS), ("WL", WLS), ("WR", WRS), ("WG", WGS))} if WINp else {}
    if WINp:
        FLK = sorted(set(FLK) | set(x["fl"] for k_ in ("WA", "WM", "WR") for x in Wp[k_] if x["fl"]) | set("tok_" + x["fl"] for x in Wp["WR"] if x["k"] == "army" and x["fl"]))
        for f_ in ["svet.jpg"] + [q["f"] for q in SVD]:
            if not os.path.exists(f"{d}/assets/sat/{f_}"): os.link(f"data/sat/{f_}", f"{d}/assets/sat/{f_}")
    os.makedirs(f"{d}/assets/fl", exist_ok=True)
    for k_ in FLK:
        shutil.copy(f"data/fl/{k_}.png", f"{d}/assets/fl/{k_}.png")
    shutil.copy("data/sat/maska.png", f"{d}/assets/sat/maska.png")
    os.makedirs(f"{d}/assets/pl", exist_ok=True)
    for e_ in PE:
        if e_.get("F"): shutil.copy("data/polja/" + e_["F"]["f"], f"{d}/assets/pl/" + e_["F"]["f"])
    H_, JS = [], []
    ticks = "".join(f'<div class="tk" style="left:{(y - Y0) / YS * 100:.2f}%">{y}</div>' for y in (1400, 1500, 1600, 1700, 1800, 1900, 2000))
    msh = "".join(f'<div class="ms{" up" if m["up"] else " dn"}" id="ms{i}" style="left:{m["x"]}%"><i></i><em>{m["y"]}<b> · {html.escape(m["n"])}</b></em></div>' for i, m in enumerate(MS))
    H_.append(f'<div id="god"><b id="god_n">1355</b><span>GODINA</span></div><div id="god_d"></div><div id="tr"><div id="tr_f"></div>{msh}<div id="tr_m"></div>{ticks}</div>')
    for i, m in enumerate(MS):
        if m["t"] > T1: JS.append(f'tl.set("#ms{i}",{{opacity:0}},0);'); continue
        if m["e"] < T0:
            JS.append(f'tl.set("#ms{i}",{{opacity:0.62}},0); tl.set("#ms{i} b",{{display:"none"}},0);' + ('' if m["ty"] else f'tl.set("#ms{i} em",{{opacity:0}},0);')); continue
        JS.append(f'tl.set("#ms{i}",{{opacity:0}},0); tl.fromTo("#ms{i}",{{opacity:0,scale:0.3}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(3)",immediateRender:false}},{L(m["t"])});')
        JS.append(f'tl.to("#ms{i} b",{{opacity:0,duration:0.25}},{L(m["e"] - 0.25)}); tl.set("#ms{i} b",{{display:"none"}},{L(m["e"])}); tl.to("#ms{i}",{{opacity:0.62,duration:0.3}},{L(m["e"])});' + ('' if m["ty"] else f'tl.to("#ms{i} em",{{opacity:0,duration:0.3}},{L(m["e"])});'))
    for i, c in enumerate(CARDS):
        nx = next((q["t"] for q in CARDS[i + 1:]), DUR); b = min(c["t"] + (3.8 if c["big"] else 3.0), nx - 0.15)
        if b <= T0 + 0.05 or c["t"] >= T1: continue
        H_.append(f'<div class="kt{" big" if c["big"] else ""}{" t" if c.get("top") else ""}" id="k{i}"><div>{html.escape(c["a"])}<small>{html.escape(c["b"])}</small></div></div>')
        JS.append(f'tl.fromTo("#k{i}",{{opacity:0,x:{0 if c["big"] or c.get("top") else -70},y:{-40 if c.get("top") else 0},scale:{1.25 if c["big"] else 1}}},{{opacity:1,x:0,y:0,scale:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{L(c["t"] - 0.05)}); tl.to("#k{i}",{{opacity:0,x:{0 if c["big"] or c.get("top") else -50},duration:0.22}},{L(b)});')
        if c["big"]: JS.append(f'tl.fromTo("#blic",{{opacity:0.1}},{{opacity:0,duration:0.3,immediateRender:false}},{L(c["t"] - 0.05)});')
    for i, n_ in enumerate(NPS):
        if not inw(n_["t"] - 0.3, n_["e"] + 0.4): continue
        v_, m_, sd = n_["v"], n_["m"], n_["side"]; a_, b_ = (map(int, v_.split("/")) if "/" in v_ else (int(v_), None)); big_ = a_ >= 1_000_000; dv = a_ // 1_000_000 if big_ else a_
        inner = ""
        if m_ == "bar": inner = f'<div class="nb"><i id="nb{i}"></i></div><div class="ns">{fmtn(a_)} / {fmtn(b_)}</div><div class="ns2">{html.escape(n_["i"])}</div>'
        elif m_ == "god": y1, y2 = [q.strip() for q in n_["i"].split("–")]; inner = f'<div class="nb gd"><i id="nb{i}"></i></div><div class="ny"><em>{y1}</em><em>{y2}</em></div>'
        elif m_ == "plain": inner = f'<div class="ns">{html.escape(n_["i"])}</div>'
        else:
            cnt = max(1, min(40, round(a_ / float(m_ or 1)))); inner = '<div class="ni">' + "".join(f'<span class="ic">{n_["i"]}</span>' for _ in range(cnt)) + '</div>'
            if float(m_ or 1) > 1: inner += f'<div class="ns">1 {n_["i"]} = {fmtn(int(float(m_)))}</div>'
        H_.append(f'<div class="np {sd}" id="n{i}"><div class="nv"><b id="nv{i}">0</b>{"<u>MILIONA</u>" if big_ else ""}</div><div class="nl">{html.escape(n_["l"])}</div>{inner}</div>')
        dx = 80 if sd == "R" else (-80 if sd == "L" else 0)
        JS.append(f'tl.fromTo("#n{i}",{{opacity:0,x:{dx},scale:0.88}},{{opacity:1,x:0,scale:1,duration:0.3,ease:"back.out(2)",immediateRender:false}},{L(n_["t"] - 0.12)});')
        JS.append(f'(function(){{const o={{v:0}},el=document.getElementById("nv{i}");tl.fromTo(o,{{v:0}},{{v:{dv},duration:1.0,ease:"power2.out",immediateRender:false,onUpdate:function(){{el.textContent=fmt(Math.round(o.v));}}}},{L(n_["t"])});}})();')
        if m_ in ("bar", "god"): JS.append(f'tl.fromTo("#nb{i}",{{scaleX:0}},{{scaleX:{(a_ / b_) if m_ == "bar" else 1:.4f},duration:{1.0 if m_ == "bar" else 2.2},ease:"power2.out",immediateRender:false}},{L(n_["t"] + 0.1)});')
        elif m_ != "plain": JS.append(f'tl.fromTo("#n{i} .ic",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.16,stagger:{{amount:0.9}},ease:"back.out(3)",immediateRender:false}},{L(n_["t"] + 0.08)});')
        JS.append(f'tl.to("#n{i}",{{opacity:0,x:{int(dx * 0.7)},duration:0.24}},{L(n_["e"])});')
    for x in SHK:
        if inw(x["t"], x["t"] + 0.5): JS.append(f'tl.fromTo("#blic",{{opacity:0.14}},{{opacity:0,duration:0.35,immediateRender:false}},{L(x["t"])});')
    os.makedirs(f"{d}/assets/ph", exist_ok=True); H_.append('<div id="dim"></div>')
    for i, f in enumerate(FOTS):
        if not inw(f["t"] - 0.6, f["e"] + 0.5) or f["e"] - 0.35 <= T0 + 0.05: continue
        fn_ = os.path.basename(f["src"]); dst = f"{d}/assets/ph/{fn_}"
        if not os.path.exists(dst): shutil.copy("slike/" + f["src"], dst)
        big = "B" in f["m"]; lft = "L" in f["m"]; rot = [-3.2, 2.6, -1.4][f["st"]] if not big else 0
        rot = 0; cls = "ph" + (" big" if big else "") + (" lf" if lft else "") + (" por" if f["por"] and not big else "") + f" s{f['st']}"
        H_.append(f'<div class="{cls}" id="f{i}"><i class="pin"></i><div class="im"><img src="assets/ph/{fn_}" /></div><div class="t">{html.escape(f["a"])}</div><div class="s">{html.escape(f["b"])}</div></div>')
        if big:
            JS.append(f'tl.fromTo("#dim",{{opacity:0}},{{opacity:1,duration:0.35,immediateRender:false}},{L(f["t"] - 0.15)}); tl.to("#dim",{{opacity:0,duration:0.35}},{L(f["e"] - 0.3)});')
            JS.append(f'tl.fromTo("#f{i}",{{opacity:0,scale:0.55,rotation:-4}},{{opacity:1,scale:1,rotation:0,duration:0.4,ease:"power3.out",immediateRender:false}},{L(f["t"] - 0.15)}); tl.to("#f{i}",{{opacity:0,scale:1.12,duration:0.35,ease:"power2.in"}},{L(f["e"] - 0.3)});')
        else:
            JS.append(f'tl.fromTo("#f{i}",{{opacity:0,y:-90,rotation:{rot - 9},scale:1.18}},{{opacity:1,y:0,rotation:{rot},scale:1,duration:0.36,ease:"back.out(1.7)",immediateRender:false}},{L(f["t"] - 0.2)}); tl.to("#f{i}",{{opacity:0,x:{-160 if lft else 160},rotation:{rot + (-7 if lft else 7)},duration:0.35,ease:"power2.in"}},{L(f["e"] - 0.35)});')
        JS.append(f'tl.fromTo("#f{i} img",{{scale:1.0,xPercent:0}},{{scale:1.14,xPercent:{2 if i % 2 else -2},duration:{f["e"] - f["t"] + 0.2:.2f},ease:"none",immediateRender:false}},{L(f["t"] - 0.2)});')
    for ci, (a, e, ws, wt) in enumerate(CAPS):
        if not inw(a, e): continue
        if ci + 1 < len(CAPS): e = min(e + 0.25, CAPS[ci + 1][0] - 0.24)
        e = max(e, a + 0.12)
        H_.append(f'<div class="cap" id="c{ci}">' + " ".join(f'<span id="w{ci}_{j}">{html.escape(w.rstrip(",.:;"))}</span>' for j, w in enumerate(ws)) + '</div>')
        JS.append(f'cap({ci},{L(a - 0.05)},{L(e)},[{",".join(str(L(x)) for x in wt)}]);')
    if pi == len(PAGES) - 1:
        so = segs[-1]; tk = next((so["w"][j][0] for j, w in enumerate(so["toks"]) if w == "Da"), so["vo"] + 10)
        H_.append('<div id="kraj">BOLJI ILI <b>GORI?</b><div>NAPIŠI U KOMENTARIMA</div></div>')
        JS.append(f'tl.fromTo("#kraj",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)",immediateRender:false}},{L(tk)});')
        tg = next((c["t"] for c in CARDS if c["a"] == "GEO BALKAN"), None)
        if tg: JS.append(f'tl.to("#kraj",{{opacity:0,duration:0.25}},{L(tg - 0.3)});')
    BK = []
    for i_, c in enumerate(CARDS):
        nx = next((q["t"] for q in CARDS[i_ + 1:]), DUR); b_ = min(c["t"] + (3.8 if c["big"] else 3.0), nx - 0.15)
        if c["big"]: w_ = max(len(c["a"]) * 112 * 0.72, len(c["b"]) * 50); y_ = (320, 530)
        else: w_ = max(len(c["a"]) * 60 * 0.72, len(c["b"]) * 26); y_ = (185, 310)
        BK.append({"a": c["t"] - 0.05, "b": b_ + 0.2, "r": [960 - w_ / 2 - 30, y_[0], 960 + w_ / 2 + 30, y_[1]]})
    if pi == len(PAGES) - 1 and tg: BK.append({"a": tk, "b": tg - 0.05, "r": [960 - 520, 290, 960 + 520, 530]})
    for (a, e, ws, wt) in CAPS:
        w_ = len(" ".join(ws)) * 64 * 0.68 + 40; BK.append({"a": a - 0.05, "b": e + 0.1, "r": [960 - w_ / 2, 765, 960 + w_ / 2, 855]})
    for n_ in NPS:
        BK.append({"a": n_["t"] - 0.12, "b": n_["e"] + 0.25, "r": {"R": [1460, 250, 1890, 660], "L": [30, 260, 460, 670], "C": [740, 420, 1180, 750]}[n_["side"]]})
    BK = [q for q in BK if inw(q["a"], q["b"])]
    data = {"CB": CB, "CFX": [x for x in CFX if inw(x["t"], x["t"] + x["d"] + 1.5)], "LBS": [l_ for l_ in LBS if inw(l_["t"], l_["e"] + 0.5)], "WIN": WINp, "WCAM": WCAM if WINp else [], **Wp, "SVW": [SV["w"], SV["h"]], "SVD": SVD if WINp else [],
            "GR": GR, "BK": BK, "T0": T0, "F": FF, "REP": [o for o in G["REP"] if o in IDX], "REPI": REPI, "ANC": ANC, "CAM": CAM, "MK": [m for m in MKS if inw(m["a"], m["b"])], "T8": T8, "T9": T9,
            "EV": PE, "ST": PS, "FL": FLK, "GH": GHp, "POP": [p for p in POPS if inw(p["t"], p["e"] + 1)], "HL": [h for h in HLS if inw(h["t"], h["t"] + 1.8)],
            "AR": [a_ for a_ in ARS if inw(a_["t"], a_["e"] + 0.6)], "RV": [r_ for r_ in RIV if inw(r_["t"], r_["e"] + 0.8)], "SH": [x for x in SHK if inw(x["t"], x["t"] + x["d"] + 0.6)],
            "BL": [b for b in BLS if inw(b["t"], b["t"] + 1.6)], "TK": [a_ for a_ in TKS if inw(a_["t"], a_["e"] + 0.5)], "RD": RD, "MW": Z8["w"], "MH": Z8["h"]}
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
  <div id="blic" class="clip" data-start="0" data-duration="{DL}" data-track-index="4"></div>
</div>
<script>window.__DATA = {json.dumps(data, ensure_ascii=False, separators=(",", ":"))};</script>
<script src="assets/scena.js"></script>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.to({{v:0}},{{v:1,duration:{DL},ease:"none",onUpdate:function(){{window.__draw&&window.__draw(tl.time());}}}},0);
function fmt(v){{return String(v).replace(/\B(?=(\d{{3}})+(?!\d))/g,".");}}
function cap(i,a,e,ws){{ tl.fromTo("#c"+i,{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.16,immediateRender:false}},a); tl.to("#c"+i,{{opacity:0,duration:0.14}},e);
  ws.forEach((w,j)=>{{ tl.set("#w"+i+"_"+j,{{className:"on"}},w); tl.set("#w"+i+"_"+j,{{className:""}},e); }}); }}
{"".join(JS)}
window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
    open(f"{d}/index.html", "w").write(pg); shutil.copy("scena.js", f"{d}/assets/scena.js")
    for x in ("hyperframes.json", "package.json"):
        if not os.path.exists(f"{d}/{x}"): shutil.copy(f"/root/Animacije-videi/jugoslavija/sample/video/{x}", f"{d}/{x}")
    return len(FF), len(T9), os.path.getsize(f"{d}/index.html") // 1024
ONLY = [int(x) for x in os.environ.get("STR", "").split(",") if x] or ([-1] if os.environ.get("ISECAK") else [])
for pi, (a, b) in enumerate(PAGES):
    if ONLY and pi not in ONLY: continue
    print("strana", pi, a, b, page(pi, a, b))
v = json.load(open("vreme.json")); v["PAGES"] = PAGES; json.dump(v, open("vreme.json", "w"))
print("trajanje", DUR, "procena glasa:", [s["key"] for s in segs if s["est"]])
if os.environ.get("ISECAK"):
    a_, b_ = map(float, os.environ["ISECAK"].split(",")); print("isečak", page(9, a_, b_))
