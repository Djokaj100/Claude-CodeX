# Crna Gora 1480 -> 2006: oblasti (semena -> Voronoi sa šumom; prave granice CG 1789/1878/1913/2006 iz OHM) + ko drži šta -> data/granice.json
import json, math, os, numpy as np, rasterio.features as RF
from affine import Affine
from shapely.geometry import shape, box, mapping, Polygon, Point
from shapely.ops import unary_union, polylabel
from shapely import vectorized as SV
R0 = 20037508.342789244; Z8 = json.load(open("sat/z8.json"))
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
BB = (12.6, 34.4, 31.5, 49.2); WB = (17.6, 41.5, 21.2, 44.1)
NE = json.load(open("/root/Animacije-videi/granice/izvori/ne/land.geojson"))
LAND = unary_union([shape(f["geometry"]).buffer(0) for f in NE["features"] if shape(f["geometry"]).intersects(box(*BB))]).intersection(box(*BB)).buffer(0)
exec(open("seme.py").read())
MK = {k: shape(v).buffer(0) for k, v in json.load(open("data/maske.json")).items()}; MKN = ("m1789", "m1878", "m1913", "m2006")
S = {**S_CG, **S_OK, **S_FAR}
def cat(lo, la): return tuple(int(MK[m].contains(Point(lo, la))) for m in MKN)
# dopunska semena: delovi maski (po kategoriji) bez ijednog semena
CATP = {}
win = box(*WB)
for c in [(a, b, c_, d) for a in (0, 1) for b in (0, 1) for c_ in (0, 1) for d in (0, 1)]:
    g = win
    for m, v in zip(MKN, c): g = g.intersection(MK[m]) if v else g.difference(MK[m])
    if not g.is_empty and any(c): CATP[c] = g.buffer(0)
SC = {k: cat(*v[0]) for k, v in S.items()}
nf = 0
for c, g in CATP.items():
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < 0.004: continue
        if any(SC[k] == c and p.contains(Point(q)) for k in S for q in S[k]): continue
        rp = p.representative_point(); k = f"F{nf}"; nf += 1; S[k] = [(rp.x, rp.y)]; SC[k] = c; print("dopuna", k, c, round(p.area, 4), (round(rp.x, 2), round(rp.y, 2)))
keys = list(S); KI = {k: i for i, k in enumerate(keys)}
CC = [(19.3, 42.7)]
def warp(LO, LA):
    rng = np.random.default_rng(7); dx = np.zeros_like(LO); dy = np.zeros_like(LO)
    dist = np.hypot((LO - 19.3) * 0.74, LA - 42.7); amp = 0.022 + 0.07 * np.clip((dist - 1.2) / 1.8, 0, 1)
    for out in (dx, dy):
        for k in range(7):
            a, b, f, ph = rng.normal(), rng.normal(), (1.7 ** k) / 1.0, rng.uniform(0, 6.28)
            out += amp / (1.55 ** k) * np.sin((a * LO + b * LA) * f * 6.28 / math.hypot(a, b) + ph)
    return LO + dx, LA + dy
def label(bb, res, usecat):
    W = int(round((bb[2] - bb[0]) / res)); H = int(round((bb[3] - bb[1]) / res)); tr = Affine(res, 0, bb[0], 0, -res, bb[3])
    lon = bb[0] + (np.arange(W) + 0.5) * res; lat = bb[3] - (np.arange(H) + 0.5) * res; LO, LA = np.meshgrid(lon, lat); WX, WY = warp(LO, LA)
    if usecat:
        pc = np.zeros(LO.shape, np.int32)
        for j, m in enumerate(MKN): pc |= SV.contains(MK[m], LO, LA).astype(np.int32) << j
    best = np.full(LO.shape, 1e9); lab = np.zeros(LO.shape, np.int32); bany = np.full(LO.shape, 1e9); lany = np.zeros(LO.shape, np.int32)
    for k in keys:
        ck = sum(v << j for j, v in enumerate(SC[k])) if usecat else 0
        for (x, y) in S[k]:
            d = ((WX - x) * math.cos(math.radians(y))) ** 2 + (WY - y) ** 2
            m = d < bany; bany[m] = d[m]; lany[m] = KI[k]
            if usecat:
                mm = (d < best) & (pc == ck); best[mm] = d[mm]; lab[mm] = KI[k]
    if usecat:
        far = best > 0.45 ** 2; lab[far] = lany[far]
    else: lab = lany
    return lab, tr
labC, trC = label(BB, 0.012, False); labF, trF = label(WB, 0.003, True)
def polys(lab, tr, i): return [shape(g) for g, v in RF.shapes((lab == i).astype(np.uint8), mask=(lab == i), transform=tr) if v == 1]
REG = {}
for k in keys:
    i = KI[k]; a = unary_union(polys(labC, trC, i)).difference(win); b = unary_union(polys(labF, trF, i)).intersection(win)
    g = unary_union([a, b]).buffer(0.002).buffer(-0.002); g = g.simplify(0.004 if k in S_CG or k in S_OK or k.startswith("F") else 0.014).intersection(LAND).buffer(0)
    if not g.is_empty: REG[k] = g
print("oblasti", len(REG), "dopunskih", nf)
def inm(k, m): g = REG[k]; return g.intersection(MK[m]).area > 0.5 * g.area
# ---- ko drži šta ----
CG_STARA = "CET NJE CUC RIJ CRM LJE PJE"
T = [
("1480-01-01", "zet", CG_STARA),
("1480-01-01", "tr", "BJE PIP KUC ROV MOR VAS DRO USK GRA BNJ RUD NIK POD SPU ZAB KOL PIV PLG PLJ BPO BER ROZ PEC DJA HNO TRB GAC HER FOC BOS SJE PRP KOS PRZ SKA MAL LEZ ELB VAL ALS MAC GRM EPI TES GRS THR WTH ADR CON ANA BGN SOF VAR DOB SRB SRS"),
("1480-01-01", "ve", "KOT BUD PAS SPI BAR ULC DAL IST CRI DUR"), ("1480-01-01", "du", "DUB"), ("1480-01-01", "hu", "HUN HUC TRA CRO SLA SRE BAC BAN BAE BGD"),
("1480-01-01", "wal", "WAL"), ("1480-01-01", "mol", "MOL"), ("1480-01-01", "au", "AUS"), ("1480-01-01", "xx", "ITA"),
("1496-06-01", "tr", CG_STARA), ("1501-08-15", "tr", "DUR"), ("1514-01-01", "sdz", CG_STARA),
("1521-08-29", "tr", "BGD SRE"), ("1527-01-01", "au", "HUN CRO"), ("1541-08-29", "tr", "HUC BAC SLA"), ("1541-08-29", "trn", "TRA"), ("1552-07-26", "tr", "BAN BAE"),
("1571-08-01", "tr", "BAR ULC SPI"), ("1669-09-06", "tr", "CRI"), ("1686-09-02", "au", "HUC"), ("1687-09-30", "ve", "HNO"),
("1697-01-01", "cg", CG_STARA), ("1699-01-26", "au", "BAC SLA TRA SRE"),
("1714-08-01", "tr", CG_STARA), ("1715-01-01", "cg", CG_STARA),
("1717-08-16", "au", "BGD"), ("1718-07-21", "au", "BAN BAE SRB"), ("1739-09-18", "tr", "BGD SRB"),
("1796-09-23", "cg", "BJE PIP"),
("1797-10-17", "au", "KOT BUD PAS HNO DAL IST"), ("1804-02-15", "srb", "SRB"), ("1806-02-28", "fr", "DAL"), ("1807-08-12", "fr", "KOT BUD PAS HNO"), ("1808-01-31", "fr", "DUB"),
("1809-10-14", "fr", "IST"), ("1813-10-07", "tr", "SRB"), ("1813-11-10", "cg", "KOT BUD PAS HNO"), ("1814-06-11", "au", "KOT BUD PAS HNO DAL DUB IST"), ("1815-04-23", "srb", "SRB"),
("1820-01-01", "cg", "ROV MOR USK"), ("1830-02-03", "gr", "GRS"),
("1852-03-13", "cgk", CG_STARA + " BJE PIP ROV MOR USK"),
("1858-05-13", "cgk", "GRA"), ("1859-01-24", "ro", "WAL MOL"), ("1859-11-08", "cgk", "BNJ RUD KUC VAS DRO"),
("1867-04-18", "srb", "BGD"), ("1877-09-08", "cgk", "NIK PIV"), ("1878-01-10", "cgk", "BAR SPI"),
("1878-07-13", "cgk", "POD SPU ZAB KOL"), ("1878-07-13", "srb", "SRS"), ("1878-07-13", "bgm", "BGN SOF VAR"), ("1878-07-13", "ro", "DOB"),
("1878-07-29", "au", "BOS HER TRB GAC FOC"), ("1880-11-26", "cgk", "ULC"), ("1881-07-02", "gr", "TES"), ("1885-09-06", "bgm", "THR"),
("1912-10-31", "cgk", "PLG PLJ BPO BER ROZ PEC DJA"), ("1912-11-01", "srb", "SJE PRP KOS PRZ MAC"), ("1912-11-08", "gr", "GRM"), ("1912-11-28", "al", "LEZ DUR ELB VAL ALS MAL"),
("1913-02-21", "gr", "EPI"), ("1913-04-23", "cgk", "SKA"), ("1913-05-14", "al", "SKA"), ("1913-08-10", "bgm", "WTH"), ("1913-12-01", "gr", "CRI"),
("1915-11-30", "auo", "SRB BGD SRS SJE PRP KOS PRZ MAC"),
("1918-11-01", "srb", "SRB BGD SRS SJE PRP KOS PRZ MAC"),
("1918-12-01", "yu", "BOS HER TRB GAC FOC DAL DUB CRO SLA SRE BAC BAN KOT BUD PAS HNO IST"), ("1918-12-01", "ro", "BAE TRA"), ("1918-12-01", "hun", "HUN HUC"), ("1918-12-01", "at", "AUS"),
("1920-08-10", "gr", "WTH"),
("2006-06-03", "rsm", "SRB BGD SRS SJE PRP KOS PRZ BAC SRE BAN"), ("2006-06-03", "ba", "BOS HER TRB GAC FOC"), ("2006-06-03", "hr", "CRO SLA DAL DUB IST"),
("2006-06-03", "al", "SKA MAL LEZ DUR ELB VAL ALS"), ("2006-06-03", "mk", "MAC"), ("2006-06-03", "trm", "ADR CON ANA"), ("2006-06-03", "bgm", "THR BGN SOF VAR"),
]
F_CG = [k for k in REG if k in S_CG or k.startswith("F")]
# granice CG prate prave karte: 1859 (sve u m1789), 1880 (m1878), 1912 (m1913); okupacija 1916, oslobođenje i ujedinjenje 1918; 2006
T += [("1859-11-08", "cgk", " ".join(k for k in F_CG if inm(k, "m1789")))]
T += [("1880-11-26", "cgk", " ".join(k for k in F_CG if inm(k, "m1878")))]
c1913 = [k for k in REG if (k in S_CG or k.startswith("F") or k in S_OK) and inm(k, "m1913") and k != "SKA"]
T += [("1912-10-31", "cgk", " ".join(c1913))]
def own_at(r, d):
    o = None
    for dd, oo, rr in sorted(T, key=lambda q: q[0]):
        if dd <= d and r in rr.split(): o = oo
    return o
c1913 = [k for k in REG if own_at(k, "1913-06-01") == "cgk"]
T += [("1916-01-20", "auo", " ".join(c1913)), ("1918-11-01", "cgk", " ".join(c1913)), ("1918-11-26", "srb", " ".join(c1913)),
      ("1918-12-01", "yu", " ".join(c1913) + " SRB BGD SRS SJE PRP KOS PRZ MAC")]
c2006 = [k for k in REG if inm(k, "m2006")]
T += [("2006-06-03", "me", " ".join(c2006)), ("2006-06-03", "rsm", " ".join(k for k in c1913 if k not in c2006 and REG[k].centroid.x > 19.9))]
T += [("2006-06-03", "al", " ".join(k for k in c1913 if k not in c2006 and REG[k].centroid.x <= 19.9))]
# dopunske oblasti van maski: vlasnik najbližeg imenovanog semena
named = [k for k in REG if not k.startswith("F")]
for k in REG:
    if not k.startswith("F") or any(k in r[2].split() for r in T if r[0] == "1480-01-01"): continue
    c = REG[k].centroid; nb = min(named, key=lambda n: REG[n].distance(c))
    T += [(d, o, k) for d, o, rr in T if nb in rr.split() and not any(k in r2[2].split() for r2 in T if r2[0] == d)]
END = "2010-01-01"
NAME = {"zet": [("1480", "ZETA")], "tr": [("1480", "OSMANSKO CARSTVO")], "trm": [("1480", "TURSKA")], "sdz": [("1480", "CRNOGORSKI SANDŽAK")], "cg": [("1480", "CRNA GORA")],
        "cgk": [("1480", "KNEŽEVINA CRNA GORA"), ("1910-08-28", "KRALJEVINA CRNA GORA")], "ve": [("1480", "VENECIJA")], "du": [("1480", "DUBROVNIK")], "hu": [("1480", "UGARSKA")],
        "au": [("1480", "AUSTRIJA"), ("1867-03-15", "AUSTROUGARSKA")], "auo": [("1480", "OKUPACIJA")], "fr": [("1480", "FRANCUSKA"), ("1809-10-14", "ILIRSKE PROVINCIJE")],
        "srb": [("1480", "SRBIJA"), ("1815-04-23", "KNEŽEVINA SRBIJA"), ("1882-03-06", "KRALJEVINA SRBIJA")], "gr": [("1480", "GRČKA")], "bgm": [("1480", "BUGARSKA")],
        "ro": [("1480", "RUMUNIJA")], "trn": [("1480", "TRANSILVANIJA")], "wal": [("1480", "VLAŠKA")], "mol": [("1480", "MOLDAVIJA")], "al": [("1480", "ALBANIJA")],
        "yu": [("1480", "KRALJEVINA SHS")], "at": [("1480", "AUSTRIJA")], "hun": [("1480", "MAĐARSKA")], "me": [("1480", "CRNA GORA")], "rsm": [("1480", "SRBIJA")],
        "ba": [("1480", "BOSNA I HERCEGOVINA")], "hr": [("1480", "HRVATSKA")], "mk": [("1480", "MAKEDONIJA")], "xx": [("1480", "")]}
FK = {"zet": "zet", "tr": "tr", "trm": "tr", "sdz": "tr", "cg": "cg", "cgk": "cgk", "ve": "ve", "du": "du", "hu": "hu", "au": "au", "auo": "au", "fr": "fr", "srb": "srb", "gr": "gr",
      "bgm": "bgm", "ro": "ro", "trn": "trn", "wal": "wal", "mol": "mol", "al": "al", "yu": "yu", "at": "at", "hun": "hun", "me": "me", "rsm": "rsm", "ba": "ba", "hr": "hr", "mk": "mk", "xx": None}
T.sort(key=lambda r: r[0])
T += [("1918-12-01", "yu", " ".join(r for r in REG if own_at(r, "1918-11-30") in ("cgk", "srb", "auo")))]
T.sort(key=lambda r: r[0])
T += [("2006-06-03", "rsm", " ".join(r for r in REG if own_at(r, "2006-06-03") == "yu" and REG[r].centroid.x > 19.0))]
T.sort(key=lambda r: r[0])
T += [("2006-06-03", "me", " ".join(r for r in REG if own_at(r, "2006-06-03") == "yu"))]
T.sort(key=lambda r: r[0])
HIST = {k: [] for k in REG}
for d, o, rs_ in T:
    for r in rs_.split():
        if r not in REG: continue
        if HIST[r] and HIST[r][-1][1] == o: continue
        HIST[r].append((d, o))
for r in REG: assert HIST[r] and HIST[r][0][0] == "1480-01-01", r
DTS = sorted({d for d, _, _ in T} | {d for v in NAME.values() for d, _ in v if len(d) == 10})
def owner(r, d): o = None; [o := oo for dd, oo in HIST[r] if dd <= d]; return o
def nm(o, d): n = ""; [n := nn for dd, nn in NAME[o] if (dd if len(dd) == 10 else dd + "-01-01") <= d]; return n
REC = []; prev = {}
for a, b in zip(DTS, DTS[1:] + [END]):
    cur = {}
    for r in REG: cur.setdefault(owner(r, a), []).append(r)
    for o, rr in cur.items():
        key = (o, tuple(sorted(rr)), nm(o, a))
        if o in prev and prev[o][0] == key: prev[o][1]["e"] = b; continue
        rec = {"o": o, "rr": sorted(rr), "lab": key[2], "s": a, "e": b}; REC.append(rec); prev[o] = (key, rec)
    for o in list(prev):
        if o not in cur: del prev[o]
print("zapisa", len(REC))
def ring(c): return [[round(a, 1), round(b, 1)] for a, b in (px(*p) for p in c)]
OUT = []
for n, r in enumerate(REC):
    g = unary_union([REG[k] for k in r["rr"]]).buffer(0.006).buffer(-0.006).intersection(LAND).buffer(0)
    polys_ = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    rings = []
    for q in polys_:
        if q.area < 0.0002: continue
        rings.append(ring(q.exterior.coords)); rings += [ring(h.coords) for h in q.interiors if Polygon(h).area > 0.01]
    if not rings: continue
    vis = g.intersection(box(13.5, 36.0, 30.0, 47.6))
    big = max([vis] if vis.geom_type == "Polygon" else [q for q in getattr(vis, "geoms", []) if q.geom_type == "Polygon"], key=lambda q: q.area, default=None)
    if big is None: big = max(polys_, key=lambda q: q.area)
    pl = polylabel(big, tolerance=0.01); an = [round(v, 1) for v in px(pl.x, pl.y)]
    bx = g.bounds; p0, p1 = px(bx[0], bx[3]), px(bx[2], bx[1])
    OUT.append({"id": f"{r['o']}{n}", "lvl": 2, "L": r["o"], "lab": r["lab"], "s": r["s"], "e": r["e"], "R": rings, "an": an, "ar": round(big.area, 3), "p": 0,
                "fk": FK[r["o"]], "fb": [round(p0[0], 1), round(p0[1], 1), round(p1[0], 1), round(p1[1], 1)], "gl": r["lab"], "rr": r["rr"]})
BALK = [(13.0, 46.4), (12.9, 47.6), (13.6, 48.6), (16.0, 49.4), (18.8, 49.7), (22.9, 49.8), (26.6, 49.9), (29.0, 50.2), (32.6, 50.2), (34.3, 48.6), (34.3, 46.0),
  (33.2, 45.3), (31.0, 45.0), (30.6, 41.6), (30.9, 39.0), (29.8, 35.6), (29.0, 33.0), (19.4, 33.0), (18.9, 39.3), (19.0, 40.6), (17.9, 41.9), (16.2, 42.9), (14.6, 43.9), (12.9, 45.3), (13.35, 45.75)]
json.dump({"BALK": [list(p) for p in BALK], "F": OUT, "REP": [], "Z8": Z8, "Z9": json.load(open("sat/z9.json"))}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump({k: mapping(v) for k, v in REG.items()}, open("data/oblasti.json", "w"))
print(len(OUT), os.path.getsize("data/granice.json") // 1024, "KB")
