# Srednjovekovne granice: oblasti (semena -> Voronoi sa šumom na rasteru, isečeno kopnom) + ko drži koju oblast kada -> data/granice.json
import json, math, os, numpy as np, rasterio.features as RF
from affine import Affine
from shapely.geometry import shape, box, mapping, Polygon
from shapely.ops import unary_union, polylabel
R0 = 20037508.342789244; Z8 = json.load(open("sat/z8.json")); Z9 = json.load(open("sat/z9.json"))
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
BB = (12.6, 34.4, 31.5, 49.2)
NE = json.load(open("/root/Animacije-videi/granice/izvori/ne/land.geojson"))
LAND = unary_union([shape(f["geometry"]).buffer(0) for f in NE["features"] if shape(f["geometry"]).intersects(box(*BB))]).intersection(box(*BB)).buffer(0)
# ---- oblasti: kod -> semena (lon, lat) ----
S = {
 "RAS": [(20.45, 43.2), (20.15, 43.35), (20.7, 43.45), (20.05, 43.05)], "LIM": [(19.65, 43.2), (19.35, 43.45), (19.8, 42.95)],
 "ZET": [(19.25, 42.5), (19.0, 42.75), (19.6, 42.6)], "PRI": [(18.75, 42.42), (19.1, 42.12), (19.5, 42.05)],
 "HUM": [(17.85, 43.25), (17.6, 43.05), (18.25, 43.25)], "TRV": [(18.45, 42.75), (18.7, 42.9)], "DUB": [(18.12, 42.64)],
 "BOS": [(18.0, 44.0), (17.6, 44.3), (17.2, 43.85), (18.4, 43.8), (16.8, 44.3)], "USO": [(18.55, 44.6), (18.8, 44.35)],
 "MAC": [(19.55, 44.7), (19.35, 44.45)], "BGD": [(20.45, 44.65), (20.25, 44.45)], "SRE": [(19.6, 45.1), (19.1, 45.15), (20.1, 45.05)],
 "BRA": [(21.35, 44.5), (21.75, 44.25), (21.95, 44.6)], "SUM": [(20.85, 44.15), (20.55, 43.9)], "MOR": [(21.3, 43.75), (21.05, 43.5)],
 "NIS": [(21.9, 43.3), (21.6, 43.05), (22.25, 43.5)], "VID": [(22.85, 43.9), (22.6, 44.15)], "KOS": [(21.0, 42.7), (20.65, 42.6), (20.9, 42.95)],
 "PRZ": [(20.75, 42.2), (20.45, 42.35)], "SKO": [(21.45, 42.0), (21.15, 41.95), (20.95, 42.05)], "OVC": [(22.15, 41.75), (22.0, 42.05)],
 "DEB": [(20.5, 41.55), (20.65, 41.8)], "OHR": [(20.8, 41.1), (20.95, 40.85)], "PRL": [(21.55, 41.35), (21.85, 41.1)], "STR": [(22.65, 41.45)],
 "VEL": [(22.7, 42.3), (22.5, 42.55)], "SOF": [(23.3, 42.7), (23.6, 42.95), (23.1, 42.4)], "SER": [(23.55, 41.1), (24.05, 41.15), (24.4, 41.0)],
 "SOL": [(22.95, 40.65), (23.4, 40.5), (23.5, 40.25), (22.5, 40.85)], "DUR": [(19.6, 41.3), (19.95, 41.55)], "ELB": [(20.1, 41.05), (20.25, 40.7)],
 "VAL": [(19.6, 40.55), (19.95, 40.25), (20.15, 39.95)], "EPI": [(20.85, 39.65), (20.85, 39.2), (20.6, 39.4)], "AIT": [(21.4, 38.75), (21.1, 39.0), (21.9, 38.6)],
 "TES": [(22.2, 39.5), (22.0, 39.15), (22.6, 39.3), (21.8, 39.75), (22.75, 39.85)], "BEO": [(23.3, 38.4), (23.75, 38.1), (22.9, 38.55)], "EUB": [(23.6, 38.55), (24.1, 38.35)],
 "PEL": [(22.2, 37.5), (22.5, 37.1), (21.7, 37.7), (22.9, 37.6)], "CRI": [(24.9, 35.25), (24.0, 35.3), (25.8, 35.2)],
 "THR": [(25.0, 42.1), (24.6, 41.8), (25.6, 41.95)], "ADR": [(26.5, 41.65), (26.0, 41.2), (27.0, 42.1)], "CON": [(28.6, 41.15), (27.7, 41.0), (28.0, 41.55)],
 "ANA": [(28.0, 39.6), (29.2, 40.2), (27.4, 38.5), (29.5, 38.0), (30.5, 39.5), (28.3, 37.4), (30.0, 40.7), (27.0, 39.6)],
 "BGN": [(25.6, 43.1), (24.6, 43.3), (26.5, 43.2), (24.0, 43.5)], "VAR": [(27.6, 43.1), (27.4, 42.6)], "DOB": [(28.0, 44.0), (27.8, 43.6), (28.6, 44.4)],
 "WAL": [(24.5, 44.5), (26.0, 44.6), (23.5, 44.6), (25.2, 45.0), (27.2, 44.9), (23.0, 45.0)], "MOL": [(27.0, 46.8), (26.5, 47.5), (28.0, 47.2), (27.8, 46.0), (28.8, 46.5), (26.2, 47.9)],
 "TRA": [(24.0, 46.5), (25.0, 46.0), (23.0, 46.8), (24.5, 47.2), (22.9, 46.0)], "BAN": [(21.3, 45.6), (21.8, 45.3), (21.0, 45.2)], "BAC": [(19.5, 45.65), (20.1, 45.6)],
 "HUN": [(19.5, 47.0), (20.8, 47.5), (18.2, 46.5), (17.2, 47.4), (21.6, 46.4), (22.0, 48.0), (20.5, 48.3), (18.5, 48.0), (19.3, 46.2)],
 "CRO": [(16.0, 45.7), (17.5, 45.55), (15.5, 45.1), (18.6, 45.4), (16.9, 45.25)], "DAL": [(16.0, 43.75), (15.4, 44.15), (16.6, 43.5), (15.6, 44.55)],
 "IST": [(14.2, 45.3), (14.5, 45.9), (13.8, 45.6)], "AUS": [(15.5, 47.0), (14.0, 47.5), (16.3, 48.2), (14.8, 46.4), (13.2, 46.8)],
 "ITA": [(15.0, 41.0), (16.5, 40.5), (13.8, 42.5), (16.2, 39.0), (14.5, 37.5), (17.5, 40.6), (13.0, 43.5), (12.8, 45.6), (12.0, 41.8)],
}
# ---- raster: najbliže seme uz izobličenje (glatki šum) -> organske granice ----
RES = 0.012; W = int((BB[2] - BB[0]) / RES); Hh = int((BB[3] - BB[1]) / RES)
TR = Affine(RES, 0, BB[0], 0, -RES, BB[3])
lon = BB[0] + (np.arange(W) + 0.5) * RES; lat = BB[3] - (np.arange(Hh) + 0.5) * RES; LO, LA = np.meshgrid(lon, lat)
rng = np.random.default_rng(7)
def noise(scale, amp):
    out = np.zeros_like(LO)
    for k in range(6):
        a, b, f, ph = rng.normal(), rng.normal(), (1.7 ** k) / scale, rng.uniform(0, 6.28)
        out += amp / (1.6 ** k) * np.sin((a * LO + b * LA) * f * 6.28 / math.hypot(a, b) + ph)
    return out
WX, WY = LO + noise(1.2, 0.09), LA + noise(1.2, 0.09)
keys = list(S); best = np.full(LO.shape, 1e9); lab = np.zeros(LO.shape, np.int32)
for i, k in enumerate(keys):
    for (x, y) in S[k]:
        d = ((WX - x) * math.cos(math.radians(y))) ** 2 + (WY - y) ** 2
        m = d < best; best[m] = d[m]; lab[m] = i
REG = {}
for i, k in enumerate(keys):
    polys = [shape(g) for g, v in RF.shapes((lab == i).astype(np.uint8), mask=(lab == i), transform=TR) if v == 1]
    REG[k] = unary_union(polys).buffer(0.004).buffer(-0.004).simplify(0.016).intersection(LAND).buffer(0)
print("oblasti", len(REG))
# ---- ko drži šta: (datum, vlasnik, oblasti) ; vlasnik = kod; natpisi po vremenu ----
T = [
("1160-01-01", "rs", "RAS LIM"), ("1160-01-01", "duk", "ZET PRI"), ("1160-01-01", "hum", "HUM TRV"), ("1160-01-01", "bs", "BOS USO"),
("1160-01-01", "vz", "DUB MAC BGD SRE BRA SUM MOR NIS VID KOS PRZ SKO OVC DEB OHR PRL STR VEL SOF SER SOL DUR ELB VAL EPI AIT TES BEO EUB PEL CRI THR ADR CON ANA BGN VAR DOB DAL"),
("1160-01-01", "hu", "TRA BAN BAC HUN CRO"), ("1160-01-01", "xx", "WAL MOL AUS ITA"), ("1160-01-01", "ve", "IST"),
("1180-10-01", "hu", "DAL"), ("1181-06-01", "hu", "SRE"), ("1183-06-01", "hu", "BGD MAC BRA"), ("1183-06-01", "rs", "KOS SUM MOR NIS VEL SOF"),
("1185-03-01", "rs", "ZET PRI HUM TRV"), ("1186-01-01", "bg", "BGN VAR DOB"), ("1187-06-01", "vz", "SOF"),
("1190-09-01", "vz", "NIS VEL MOR"), ("1196-01-01", "bg", "VID"),
("1203-06-01", "bg", "SOF VEL NIS SKO OVC STR PRL OHR DEB PRZ"),
("1204-04-13", "lat", "CON ADR"), ("1204-10-01", "sol", "SOL TES SER"), ("1205-01-01", "ep", "EPI AIT DUR ELB VAL"), ("1205-01-01", "nic", "ANA"),
("1205-06-01", "ach", "PEL"), ("1205-06-01", "ath", "BEO"), ("1205-06-01", "ve", "DUB EUB"), ("1205-07-01", "bg", "THR"), ("1211-01-01", "ve", "CRI"),
("1208-01-01", "rs", "MOR"), ("1216-01-01", "rs", "PRZ"),
("1224-12-01", "ep", "SOL TES SER"), ("1230-03-09", "bg", "SER DUR ELB"), ("1235-01-01", "nic", "ADR"),
("1246-12-01", "nic", "SKO OVC STR PRL OHR THR SER SOL DEB DUR ELB"), ("1259-09-01", "nic", "VAL"),
("1261-07-25", "vz", "CON ADR ANA SKO OVC STR PRL OHR THR SER SOL DEB DUR ELB VAL"),
("1282-06-01", "rs", "SKO OVC DEB"), ("1284-06-01", "dr", "MAC BGD USO"), ("1291-06-01", "dr", "BRA"),
("1316-03-12", "rs", "MAC BGD USO BRA"), ("1319-06-01", "hu", "BGD MAC"), ("1324-01-01", "bs", "USO"), ("1326-01-01", "bs", "HUM"), ("1300-01-01", "xx", "ANA"), ("1390-01-01", "tr", "ANA"), ("1402-07-28", "xx", "ANA"), ("1425-01-01", "tr", "ANA"),
("1330-07-28", "rs", "VEL NIS"), ("1333-01-01", "vz", "TES"), ("1334-08-01", "rs", "OHR PRL STR"), ("1340-01-01", "vz", "EPI AIT"),
("1343-06-01", "rs", "ELB DUR"), ("1345-06-01", "rs", "VAL"), ("1345-09-25", "rs", "SER"),
("1348-06-01", "rs", "EPI AIT TES"), ("1349-01-01", "vz", "PEL"), ("1354-03-02", "tr", "ADR"),
("1356-01-01", "sim", "EPI AIT TES"), ("1358-05-27", "du", "DUB"), ("1358-06-01", "alb", "DUR ELB VAL"), ("1360-01-01", "bal", "ZET PRI"),
("1364-01-01", "tr", "THR"), ("1365-06-01", "mrn", "SKO PRL OHR DEB SER"), ("1365-06-01", "dej", "OVC STR VEL"), ("1365-06-01", "laz", "SUM MOR NIS BRA"),
("1367-01-01", "ep", "EPI AIT"),
("1371-09-26", "tr", "SER"), ("1371-12-04", "vuk", "KOS PRZ SKO"), ("1371-12-04", "laz", "RAS LIM"), ("1371-12-04", "mar", "PRL OHR DEB"),
("1377-10-26", "bs", "TRV"), ("1385-09-01", "tr", "SOF"), ("1386-06-01", "tr", "NIS"), ("1387-04-01", "tr", "SOL"), ("1388-01-01", "tr", "DOB VAR"),
("1389-06-28", "laz", "SUM"), ("1392-01-01", "tr", "SKO"), ("1393-07-17", "tr", "BGN TES"), ("1395-05-17", "tr", "PRL OHR DEB OVC STR VEL"), ("1396-09-25", "tr", "VID"),
("1396-12-01", "ve", "PRI"),
("1402-07-28", "rs", "SUM MOR BRA RAS LIM"), ("1403-06-01", "rs", "BGD MAC"), ("1403-06-02", "vz", "SOL"), ("1409-07-09", "ve", "DAL"),
("1417-01-01", "tr", "DUR ELB VAL"), ("1421-04-28", "rs", "ZET"), ("1423-09-01", "ve", "SOL"),
("1427-07-19", "hu", "BGD"), ("1427-07-19", "rs", "KOS PRZ"), ("1430-03-29", "tr", "SOL EPI AIT"), ("1430-06-01", "vz", "PEL"),
("1439-08-18", "tr", "SUM MOR BRA RAS LIM MAC KOS PRZ"), ("1439-08-18", "zet", "ZET"),
("1444-08-15", "rs", "SUM MOR BRA KOS PRZ RAS MAC"), ("1453-05-29", "tr", "CON"), ("1455-06-01", "tr", "KOS PRZ RAS"), ("1456-06-01", "tr", "BEO"),
("1459-06-20", "tr", "SUM MOR BRA MAC"),
]
END = "1470-01-01"
NAME = {"rs": [("1160", "RAŠKA"), ("1217-01-01", "KRALJEVINA SRBIJA"), ("1346-04-16", "SRPSKO CARSTVO"), ("1371-12-04", "SRBIJA"), ("1402-07-28", "SRPSKA DESPOTOVINA")],
        "duk": [("1160", "DUKLJA")], "hum": [("1160", "HUM")], "bs": [("1160", "BOSNA"), ("1377-10-26", "KRALJEVINA BOSNA")], "vz": [("1160", "VIZANTIJA")],
        "hu": [("1160", "UGARSKA")], "ve": [("1160", "VENECIJA")], "bg": [("1160", "BUGARSKA")], "lat": [("1160", "LATINSKO CARSTVO")], "sol": [("1160", "SOLUNSKO KRALJEVSTVO")],
        "ep": [("1160", "EPIR")], "nic": [("1160", "NIKEJA")], "ach": [("1160", "AHAJA")], "ath": [("1160", "ATINA")], "dr": [("1160", "ZEMLJA KRALJA DRAGUTINA")],
        "tr": [("1160", "OSMANLIJE")], "sim": [("1160", "SIMEON UROŠ")], "du": [("1160", "DUBROVNIK")], "alb": [("1160", "ALBANSKI GOSPODARI")], "bal": [("1160", "BALŠIĆI")],
        "mrn": [("1160", "MRNJAVČEVIĆI")], "dej": [("1160", "DEJANOVIĆI")], "laz": [("1160", "KNEZ LAZAR"), ("1389-06-28", "MORAVSKA SRBIJA")], "vuk": [("1160", "VUK BRANKOVIĆ"), ("1397-10-06", "BRANKOVIĆI")],
        "mar": [("1160", "KRALJ MARKO")], "zet": [("1160", "ZETA")], "wal": [("1160", "VLAŠKA")], "mol": [("1160", "MOLDAVIJA")], "xx": [("1160", "")]}
FK = {"rs": "rs", "dr": "rs", "sim": "rs", "mrn": "rs", "dej": "rs", "laz": "rs", "vuk": "rs", "mar": "rs", "bal": "rs", "duk": "duk", "hum": "hum", "bs": "bs", "vz": "vz", "nic": "vz",
      "hu": "hu", "ve": "ve", "bg": "bg", "lat": "lat", "sol": "lat", "ach": "lat", "ath": "lat", "ep": "ep", "tr": "tr", "du": "du", "alb": "alb", "zet": "zet", "wal": "wal", "mol": "mol", "xx": None}
# Vlaška od 1330, Moldavija od 1359
T += [("1330-11-12", "wal", "WAL"), ("1359-01-01", "mol", "MOL")]
T.sort(key=lambda r: r[0])
OWN = {}; HIST = {k: [] for k in S}
for d, o, rs_ in T:
    for r in rs_.split():
        assert r in S, r
        if HIST[r] and HIST[r][-1][1] == o: continue
        HIST[r].append((d, o))
for r in S: assert HIST[r] and HIST[r][0][0] == "1160-01-01", r
# zapisi: za svakog vlasnika, svaki period u kom je skup oblasti isti (i natpis isti)
DTS = sorted({d for d, _, _ in T} | {d for v in NAME.values() for d, _ in v if len(d) == 10})
def owner(r, d): o = None; [o := oo for dd, oo in HIST[r] if dd <= d]; return o
def nm(o, d): n = ""; [n := nn for dd, nn in NAME[o] if (dd if len(dd) == 10 else dd + "-01-01") <= d]; return n
REC = []; prev = {}
for a, b in zip(DTS, DTS[1:] + [END]):
    cur = {}
    for r in S: cur.setdefault(owner(r, a), []).append(r)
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
    g = unary_union([REG[k] for k in r["rr"]]).buffer(0.02).buffer(-0.02).intersection(LAND).buffer(0)
    polys = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    rings = []
    for q in polys:
        if q.area < 0.0004: continue
        rings.append(ring(q.exterior.coords)); rings += [ring(h.coords) for h in q.interiors if Polygon(h).area > 0.02]
    if not rings: continue
    vis = g.intersection(box(13.5, 36.0, 30.0, 47.6))
    big = max([vis] if vis.geom_type == "Polygon" else [q for q in getattr(vis, "geoms", []) if q.geom_type == "Polygon"], key=lambda q: q.area, default=None)
    if big is None: big = max(polys, key=lambda q: q.area)
    pl = polylabel(big, tolerance=0.03); an = [round(v, 1) for v in px(pl.x, pl.y)]
    bx = g.bounds; p0, p1 = px(bx[0], bx[3]), px(bx[2], bx[1])
    OUT.append({"id": f"{r['o']}{n}", "lvl": 2, "L": r["o"], "lab": r["lab"], "s": r["s"], "e": r["e"], "R": rings, "an": an, "ar": round(big.area, 3), "p": 0,
                "fk": FK[r["o"]], "fb": [round(p0[0], 1), round(p0[1], 1), round(p1[0], 1), round(p1[1], 1)], "gl": r["lab"], "rr": r["rr"]})
BALK = [(13.0, 46.4), (12.9, 47.6), (13.6, 48.6), (16.0, 49.4), (18.8, 49.7), (22.9, 49.8), (26.6, 49.9), (29.0, 50.2), (32.6, 50.2), (34.3, 48.6), (34.3, 46.0),
  (33.2, 45.3), (31.0, 45.0), (30.6, 41.6), (30.9, 39.0), (29.8, 35.6), (29.0, 33.0), (19.4, 33.0), (18.9, 39.3), (19.0, 40.6), (17.9, 41.9), (16.2, 42.9), (14.6, 43.9), (12.9, 45.3), (13.35, 45.75)]
os.makedirs("data", exist_ok=True)
json.dump({"BALK": [list(p) for p in BALK], "F": OUT, "REP": [], "Z8": Z8, "Z9": Z9}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
json.dump({k: mapping(v) for k, v in REG.items()}, open("data/oblasti.json", "w"))
print(len(OUT), os.path.getsize("data/granice.json") // 1024, "KB")
