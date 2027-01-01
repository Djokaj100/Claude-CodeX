# Alternativni Balkan 1340 -> 2026: oblasti (semena -> Voronoi sa šumom) + ko drži šta (pravi svet je pomeren za +2000 godina) -> data/granice.json
import json, math, os, numpy as np, rasterio.features as RF
from affine import Affine
from shapely.geometry import shape, box, mapping, Polygon
from shapely.ops import unary_union, polylabel
R0 = 20037508.342789244; Z8 = json.load(open("sat/z8.json"))
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
BB = (7.1, 33.3, 42.1, 50.65)
NE = json.load(open("/root/Animacije-videi/granice/izvori/ne/land.geojson"))
LAND = unary_union([shape(f["geometry"]).buffer(0) for f in NE["features"] if shape(f["geometry"]).intersects(box(*BB))]).intersection(box(*BB)).buffer(0)
S = {
 # Dušanovo carstvo 1355
 "ZET": [(19.3, 42.5)], "RAS": [(20.4, 43.25), (19.8, 43.4)], "KOS": [(20.9, 42.6)], "MAC": [(21.5, 41.85), (22.3, 41.6)], "OHR": [(20.8, 41.0)], "ALB": [(19.8, 41.6)], "ALS": [(20.0, 40.4)],
 "EPI": [(20.8, 39.5)], "TES": [(22.1, 39.6)], "SER": [(23.6, 41.1), (24.5, 41.2)], "BRA": [(21.3, 44.2), (21.0, 43.8)], "NIS": [(21.9, 43.3)],
 # Vizantija
 "CON": [(28.6, 41.15)], "THR": [(26.9, 41.5), (27.5, 41.0)], "ADR": [(25.8, 41.8)], "GLP": [(26.35, 40.25), (26.65, 40.45)], "SAL": [(22.9, 40.75)], "CHA": [(23.5, 40.3)], "ATT": [(23.3, 38.3)], "PEL": [(22.2, 37.5)],
 # Bugarska
 "VID": [(22.9, 43.8)], "TAR": [(25.6, 43.1)], "SOF": [(23.3, 42.6)], "PLO": [(24.8, 42.1)], "VAR": [(27.6, 43.2)], "DOB": [(28.2, 44.1)],
 # Anadolija
 "OSM": [(29.6, 40.2), (30.4, 40.6)], "KAR": [(27.6, 39.6), (26.5, 39.85)], "AYD": [(27.8, 37.9)], "SAR": [(28.3, 38.7)], "GER": [(29.9, 39.1)], "KAS": [(33.5, 41.4)], "ANK": [(32.8, 39.8)],
 "KRM": [(33.4, 37.4)], "TEK": [(30.7, 37.0)], "MNT": [(28.4, 37.0)], "CYP": [(33.2, 35.05)], "RHO": [(28.0, 36.2)],
 # Bosna, Dubrovnik, Venecija
 "BOS": [(17.9, 44.1)], "USO": [(18.7, 44.6)], "HUM": [(17.9, 43.3)], "DUB": [(18.1, 42.66), (17.7, 42.85)],
 "DAL": [(16.1, 43.7), (16.8, 43.3), (15.4, 44.2)], "IST": [(13.9, 45.25)], "VEN": [(12.2, 45.6)], "FRI": [(13.1, 46.2)], "CRE": [(24.8, 35.25)], "EUB": [(23.8, 38.6)],
 # Ugarska
 "HUN": [(19.1, 47.4)], "HUW": [(17.2, 47.2)], "HUE": [(21.6, 47.6)], "SLV": [(19.3, 48.7), (21.0, 48.8)], "TRA": [(24.2, 46.6), (23.0, 46.4)], "BAN": [(21.3, 45.6)], "BAC": [(19.6, 45.7)],
 "SRE": [(19.6, 45.05)], "SLA": [(17.6, 45.5)], "CRO": [(15.6, 45.25), (16.4, 46.0)], "MCV": [(19.5, 44.6)], "BEO": [(20.55, 44.7)],
 # Vlaška, Moldavija, stepa, Poljska
 "WAL": [(25.6, 44.6)], "WAO": [(23.6, 44.5)], "MOL": [(26.9, 47.0)], "BES": [(28.6, 46.9)], "BUD": [(29.6, 45.9)], "ODE": [(30.8, 46.8)], "ZAP": [(33.6, 47.2), (35.0, 46.5)], "CRI": [(34.2, 45.2)],
 "KIE": [(30.8, 50.0), (33.5, 49.5)], "POD": [(27.8, 48.8)], "GAL": [(24.5, 49.5)], "PLM": [(21.0, 50.2)],
 # Srednja Evropa
 "AUS": [(15.9, 48.1)], "STY": [(15.3, 47.2)], "CAR": [(13.9, 46.7)], "KRA": [(14.6, 45.95)], "TIR": [(11.3, 47.1)], "BOH": [(14.4, 49.9)], "MOR": [(17.0, 49.3)],
 "BAV": [(11.6, 48.5)], "SWA": [(9.0, 48.5)], "FRK": [(8.5, 49.9), (10.5, 50.1)], "SUI": [(8.0, 46.8)],
 # Italija i ostalo
 "MIL": [(9.4, 45.4)], "GEN": [(8.6, 44.4)], "TOS": [(11.1, 43.4)], "PAP": [(12.6, 42.6), (12.4, 44.2)], "NAP": [(14.6, 41.0)], "PUG": [(16.6, 40.8)], "CAL": [(16.2, 39.0)], "SIC": [(14.2, 37.5)],
 "SAR": [(9.0, 40.0)], "COR": [(9.1, 42.1)], "TUN": [(9.6, 35.8)],
 # istok (proširenje mape)
 "SIV": [(37.0, 39.8), (36.0, 40.6)], "TRB": [(39.7, 40.8), (41.3, 41.2)], "ARM": [(40.5, 39.2), (41.5, 38.4)], "SYR": [(37.0, 36.6), (39.0, 36.0)],
 "KUB": [(39.0, 45.0), (40.5, 44.3)], "DON": [(39.5, 47.3), (41.0, 48.6)], "KHA": [(36.5, 49.6), (38.5, 50.2)], "AZV": [(37.0, 47.0)],
}
keys = list(S); KI = {k: i for i, k in enumerate(keys)}
def warp(LO, LA):
    rng = np.random.default_rng(7); dx = np.zeros_like(LO); dy = np.zeros_like(LO)
    for out in (dx, dy):
        for k in range(7):
            a, b, f, ph = rng.normal(), rng.normal(), (1.7 ** k) / 1.6, rng.uniform(0, 6.28)
            out += 0.09 / (1.55 ** k) * np.sin((a * LO + b * LA) * f * 6.28 / math.hypot(a, b) + ph)
    return LO + dx, LA + dy
res = 0.014; Wg = int(round((BB[2] - BB[0]) / res)); Hg = int(round((BB[3] - BB[1]) / res)); tr = Affine(res, 0, BB[0], 0, -res, BB[3])
lon = BB[0] + (np.arange(Wg) + 0.5) * res; lat = BB[3] - (np.arange(Hg) + 0.5) * res; LO, LA = np.meshgrid(lon, lat); WX, WY = warp(LO, LA)
best = np.full(LO.shape, 1e9); lab = np.zeros(LO.shape, np.int32)
for k in keys:
    for (x, y) in S[k]:
        d = ((WX - x) * math.cos(math.radians(y))) ** 2 + (WY - y) ** 2; m = d < best; best[m] = d[m]; lab[m] = KI[k]
REG = {}
for k in keys:
    i = KI[k]; g = unary_union([shape(q) for q, v in RF.shapes((lab == i).astype(np.uint8), mask=(lab == i), transform=tr) if v == 1])
    g = g.buffer(0.004).buffer(-0.004).simplify(0.01).intersection(LAND).buffer(0)
    if not g.is_empty: REG[k] = g
print("oblasti", len(REG))
I0 = [("srp", "ZET RAS KOS MAC OHR ALB ALS EPI TES SER BRA NIS"), ("vz", "CON THR ADR GLP SAL CHA ATT PEL"), ("bg", "VID TAR SOF PLO VAR DOB"),
      ("tr", "OSM KAR"), ("bey", "AYD SAR GER KAS ANK KRM TEK MNT SIV"), ("xx2", "TRB ARM SYR DON KHA"), ("bos", "BOS USO HUM"), ("du", "DUB"), ("ve", "DAL IST VEN FRI CRE EUB"),
      ("hu", "HUN HUW HUE SLV TRA BAN BAC SRE SLA CRO MCV BEO"), ("wal", "WAL WAO"), ("mol", "MOL BES BUD"), ("hor", "CRI ZAP ODE KUB AZV"), ("pol", "KIE POD GAL PLM"),
      ("at", "AUS STY CAR KRA TIR"), ("de", "BOH MOR BAV SWA FRK SUI"), ("xx", "MIL GEN TOS PAP NAP PUG CAL SIC SAR COR TUN RHO CYP")]
T = [("1340-01-01", o, r) for o, r in I0] + [("1354-03-02", "tr", "GLP")]
# ---- pravi svet (godina + 2000) ----
T += [("3340-01-01", o, r) for o, r in I0] + [("3354-03-02", "tr", "GLP"),
      ("3371-09-26", "tr", "SER MAC OHR TES ADR PLO"), ("3389-06-15", "tr", "KOS NIS VID TAR SOF VAR DOB BRA SAL CHA AYD SAR GER KAS ANK KRM TEK MNT"),
      ("3453-05-29", "tr", "CON THR ATT PEL RAS ZET ALB ALS EPI EUB SIV TRB ARM SYR"), ("3521-08-29", "tr", "BEO MCV SRE BOS USO HUM WAL WAO MOL BES BUD CRI"),
      ("3541-08-29", "tr", "HUN BAC BAN SLA HUE"), ("3541-08-29", "au", "HUW SLV CRO"), ("3541-08-29", "trn", "TRA"), ("3669-09-06", "tr", "CRE")]
# ---- alternativni svet ----
T += [("1356-04-24", "csr", "ZET RAS KOS MAC OHR ALB ALS EPI TES SER BRA NIS CON THR ADR SAL CHA ATT PEL"), ("1356-05-20", "csr", "GLP"),
      ("1402-09-01", "b_osm", "OSM"), ("1402-09-01", "b_kre", "KAR"), ("1402-09-01", "b_ayd", "AYD"), ("1402-09-01", "b_sar", "SAR"), ("1402-09-01", "b_ger", "GER"), ("1402-09-01", "b_isf", "KAS"), ("1402-09-01", "b_ank", "ANK"), ("1402-09-01", "b_krm", "KRM"), ("1402-09-01", "b_tek", "TEK"), ("1402-09-01", "b_mnt", "MNT"), ("1402-09-01", "b_ere", "SIV"), ("1410-06-01", "csr", "VID TAR SOF PLO VAR DOB CRE EUB"),
      ("1494-09-01", "csr", "BEO MCV SRE BAN BAC"), ("1494-09-01", "trn", "TRA"),
      ("1569-07-01", "pol", "KIE POD GAL PLM"), ("1571-10-07", "csr", "DAL"), ("1700-06-01", "csr", "CRI ZAP ODE BUD KUB AZV"),
      ("1797-10-17", "fr", "VEN IST FRI"), ("1806-07-12", "fr", "MIL GEN TOS PAP NAP PUG CAL BAV SWA FRK SUI AUS STY CAR KRA TIR"),
      ("1811-06-01", "at", "AUS STY CAR TIR"), ("1811-06-01", "de", "BAV SWA FRK"), ("1811-06-01", "xx", "VEN FRI MIL GEN TOS PAP NAP PUG CAL SUI"), ("1811-06-01", "csr", "DAL IST KRA"),
      ("1859-01-24", "ro", "WAL WAO MOL BES"), ("1861-03-17", "ita", "MIL GEN TOS PAP NAP PUG CAL SIC SAR VEN FRI"), ("1871-01-18", "ger", "BAV SWA FRK BOH MOR"),
      ("1918-11-11", "hun", "HUN HUW HUE SLV CRO SLA"), ("1918-11-11", "ro", "TRA"), ("1923-10-29", "ana", "OSM KAR AYD SAR GER KAS ANK KRM TEK MNT SIV"),
      ("2026-01-01", "uni", "ZET RAS KOS MAC OHR ALB ALS EPI TES SER BRA NIS CON THR ADR GLP SAL CHA ATT PEL VID TAR SOF PLO VAR DOB CRE EUB BEO MCV SRE BAN BAC CRI ZAP ODE BUD KUB AZV DAL IST KRA CRO SLA BOS USO HUM DUB")]
END = "3999-01-01"
NAME = {"srp": [("1340", "SRPSKO CARSTVO")], "csr": [("1340", "CARSTVO SRBA I ROMEJA")], "vz": [("1340", "VIZANTIJA")], "bg": [("1340", "BUGARSKA")],
        "tr": [("1340", "OSMANLIJE"), ("3453", "OSMANSKO CARSTVO")], "bey": [("1340", "ANADOLSKI BEGOVI")], "bos": [("1340", "BOSNA")], "du": [("1340", "DUBROVNIK")], "ve": [("1340", "VENECIJA")],
        "hu": [("1340", "UGARSKA")], "hun": [("1340", "MAĐARSKA")], "wal": [("1340", "VLAŠKA")], "mol": [("1340", "MOLDAVIJA")], "hor": [("1340", "ZLATNA HORDA"), ("1441", "KRIMSKI KANAT"), ("1701", "")],
        "pol": [("1340", "POLJSKA"), ("1569", "POLJSKO-LITVANSKA UNIJA")], "at": [("1340", "AUSTRIJA")], "de": [("1340", "SVETO RIMSKO CARSTVO")], "au": [("1340", "HABZBURZI")],
        "trn": [("1340", "TRANSILVANIJA")], "fr": [("1340", "FRANCUSKA")], "ger": [("1340", "NEMAČKA")], "ro": [("1340", "RUMUNIJA")], "ita": [("1340", "ITALIJA")],
        "ana": [("1340", "ANADOLIJSKA REPUBLIKA")], "uni": [("1340", "BALKANSKA UNIJA")], "xx": [("1340", "")], "b_osm": [("1340", "OSMANLIJE"), ("1500", "")], "b_kre": [("1340", "KARESI"), ("1500", "")], "b_ayd": [("1340", "AJDIN"), ("1500", "")], "b_sar": [("1340", "SARUHAN"), ("1500", "")], "b_ger": [("1340", "GERMIJAN"), ("1500", "")], "b_isf": [("1340", "ISFENDIJAR"), ("1500", "")], "b_ank": [("1340", "ANKARA"), ("1500", "")], "b_krm": [("1340", "KARAMAN"), ("1500", "")], "b_tek": [("1340", "TEKE"), ("1500", "")], "b_mnt": [("1340", "MENTEŠE"), ("1500", "")], "b_ere": [("1340", "ERETNA"), ("1500", "")], "hor2": [("1340", ""), ("1441", "")], "xx2": [("1340", "")]}
FK = {"srp": "rs", "csr": "csr", "vz": "vz", "bg": "bg", "tr": "tr", "bey": "bey", "bos": "bs", "du": "du", "ve": "ve", "hu": "hu", "hun": "hun", "wal": "wal", "mol": "mol", "hor": "hor",
      "pol": "pl", "at": "at", "de": "au", "au": "au", "trn": "trn", "fr": "fr", "ger": "ger", "ro": "ro", "ita": "it", "ana": "ana", "uni": "uni", "xx": None, **{k: k for k in ("b_osm", "b_kre", "b_ayd", "b_sar", "b_ger", "b_isf", "b_ank", "b_krm", "b_tek", "b_mnt", "b_ere")}, "hor2": "hor", "xx2": None}
T.sort(key=lambda r: r[0])
HIST = {k: [] for k in REG}
for d, o, rs_ in T:
    for r in rs_.split():
        assert r in S, r
        if r not in REG: continue
        if HIST[r] and HIST[r][-1][1] == o: continue
        HIST[r].append((d, o))
for r in REG: assert HIST[r] and HIST[r][0][0] == "1340-01-01", r
DTS = sorted({d for d, _, _ in T} | {(d if len(d) == 10 else d + "-01-01") for v in NAME.values() for d, _ in v})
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
    g = unary_union([REG[k] for k in r["rr"]]).buffer(0.008).buffer(-0.008).intersection(LAND).buffer(0)
    polys_ = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    rings = []
    for q in polys_:
        if q.area < 0.0004: continue
        rings.append(ring(q.exterior.coords)); rings += [ring(h.coords) for h in q.interiors if Polygon(h).area > 0.01]
    if not rings: continue
    vis = g.intersection(box(8.0, 34.5, 41.3, 50.0))
    big = max([vis] if vis.geom_type == "Polygon" else [q for q in getattr(vis, "geoms", []) if q.geom_type == "Polygon"], key=lambda q: q.area, default=None)
    if big is None: big = max(polys_, key=lambda q: q.area)
    pl = polylabel(big, tolerance=0.01); an = [round(v, 1) for v in px(pl.x, pl.y)]
    bx = g.bounds; p0, p1 = px(bx[0], bx[3]), px(bx[2], bx[1])
    OUT.append({"id": f"{r['o']}{n}", "lvl": 2, "L": r["o"], "lab": r["lab"], "s": r["s"], "e": r["e"], "R": rings, "an": an, "ar": round(big.area, 3), "p": 0,
                "fk": FK[r["o"]], "fb": [round(p0[0], 1), round(p0[1], 1), round(p1[0], 1), round(p1[1], 1)], "gl": r["lab"], "rr": r["rr"]})
BALK = [(7.25, 33.4), (42.0, 33.4), (42.0, 50.55), (7.25, 50.55)]
json.dump({"BALK": [list(p) for p in BALK], "F": OUT, "REP": [], "Z8": Z8, "Z9": json.load(open("sat/z9.json"))}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump({k: mapping(v) for k, v in REG.items()}, open("data/oblasti.json", "w"))
# maska (meka ivica), z8 piksela / 4
from PIL import Image, ImageDraw, ImageFilter
mk = Image.new("L", (Z8["w"] // 4, Z8["h"] // 4), 0); ImageDraw.Draw(mk).polygon([tuple(v / 4 for v in px(*p)) for p in BALK], fill=255)
mk = mk.filter(ImageFilter.GaussianBlur(9)); rgba = Image.new("RGBA", mk.size, (255, 255, 255, 0)); rgba.putalpha(mk); rm = "data/sat/maska.png"
if os.path.exists(rm): os.remove(rm)
rgba.save(rm)
print(len(OUT), os.path.getsize("data/granice.json") // 1024, "KB")
