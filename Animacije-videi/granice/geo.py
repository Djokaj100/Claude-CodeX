# OHM relacije -> poligoni (lon/lat), isečeni na okvir Balkana i pojednostavljeni -> geo.json
import json, glob, math
from shapely.geometry import LineString, Polygon, MultiPolygon, box, mapping
from shapely.ops import linemerge, polygonize, unary_union
BB = box(7.5, 33.0, 35.0, 50.5)
FULL = {}
for f in glob.glob("izvori/ohm/w_*.json"):
    for e in json.load(open(f))["elements"]: FULL[e["id"]] = [(p["lon"], p["lat"]) for p in e["geometry"]]
def build(r):
    out, inn = [], []
    for m in r["members"]:
        if m["type"] != "way": continue
        if m["ref"] in FULL: c = FULL[m["ref"]]
        else:
            g = m.get("geometry")
            if not g or any(p is None for p in g): continue
            c = [(p["lon"], p["lat"]) for p in g]
        if len(c) < 2: continue
        (inn if m.get("role") == "inner" else out).append(LineString(c))
    if not out: return None
    po = list(polygonize(unary_union(out)))
    if not po: return None
    # polygonize daje i "rupe" između spoljnih prstenova: zadrži lica koja nisu unutar drugog lica parnim brojem puta
    po.sort(key=lambda p: -p.area); keep = []
    for p in po:
        depth = sum(1 for q in keep if q.contains(p.representative_point()))
        keep.append(p) if depth % 2 == 0 else None
    G = unary_union(keep)
    if inn:
        hi = list(polygonize(unary_union(inn)))
        if hi: G = G.difference(unary_union(hi))
    return G
R = []
for src, lvl in (("izvori/ohm/l2.json", 2), ("izvori/ohm/vaz.json", 3), ("izvori/ohm/bih.json", 3)):
    for r in json.load(open(src))["elements"]:
        t = r["tags"]; sd = t.get("start_date", ""); ed = t.get("end_date", "9999")
        if sd.startswith("-") or ed[:4] < "1795" or sd[:4] > "2026": continue
        try: G = build(r)
        except Exception as ex: print("greška", r["id"], t.get("name:en"), ex); continue
        if G is None or G.is_empty: print("prazno", r["id"], t.get("name:en")); continue
        G = G.buffer(0).intersection(BB).simplify(0.004, preserve_topology=True)
        if G.is_empty or G.area < 1e-4: continue
        R.append({"id": r["id"], "lvl": lvl, "name": t.get("name:en") or t.get("name"), "sr": t.get("name:sr-Latn") or t.get("name:sh") or t.get("name:sr"),
                  "start": sd, "end": ed, "wd": t.get("wikidata"), "geom": mapping(G)})
# Bugarska 1885–1908 (u OHM nema): CShapes 2.0
import sys; sys.path.insert(0, "."); from topo import load
for f in load("izvori/cs/cshapes/inst/extdata/cshapes_2_gw.topojson"):
    p = f["p"]
    if p["gwcode"] == 355 and p["start"] == "1886-01-01":
        G = unary_union([Polygon(pp[0], pp[1:]) for pp in f["polys"]]).buffer(0).intersection(BB).simplify(0.004)
        R.append({"id": 900355, "lvl": 3, "name": "Principality of Bulgaria", "sr": "Kneževina Bugarska", "start": "1885-09-18", "end": "1908-10-05", "wd": None, "geom": mapping(G), "src": "CShapes 2.0"})
# Kraljevstvo SHS 1918-12-01 .. 1920-11-12 (u OHM nema): CShapes 2.0, Jugoslavija (345)
for f in load("izvori/cs/cshapes/inst/extdata/cshapes_2_gw.topojson"):
    p = f["p"]
    if p["gwcode"] == 345 and p["start"] < "1920-11-12":
        G = unary_union([Polygon(pp[0], pp[1:]) for pp in f["polys"]]).buffer(0).intersection(BB).simplify(0.004)
        R.append({"id": 900345 + len(R), "lvl": 2, "name": "Kingdom of Serbs, Croats and Slovenes", "sr": None, "start": max(p["start"], "1918-12-01"), "end": min(p["end"], "1920-11-12"), "wd": None, "geom": mapping(G), "src": "CShapes 2.0"})
OVR = {2923084: {"start": "1945-05-15"}}
# BiH: austrougarska okupacija 1878-1908 (isti obris kao kasniji kondominijum)
b = next((r for r in R if r["id"] == 2692703), None)
if b: R.append(dict(b, id=2692704, name="Austro-Hungarian occupation of Bosnia", start="1878-07-13", end="1908-10-06"))
# Austrijsko carstvo 1804-1805 u OHM nema oblik: uzmi oblik sledećeg zapisa (posle Požunskog mira)
nxt = next((r for r in R if r["id"] == 2831267), None)
if nxt and not any(r["id"] == 2810212 for r in R): R.append(dict(nxt, id=2810212, start="1804-08-11", end="1805-12-26"))
for r in R: r.update(OVR.get(r["id"], {}))
json.dump(R, open("geo.json", "w"))
print(len(R))
