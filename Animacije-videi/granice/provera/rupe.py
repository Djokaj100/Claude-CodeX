# Automatska provera mape: rupe (kopno bez države), preklapanja, zapisi bez zastave, pokrivenost zastavom
import json, math, sys
from shapely.geometry import Polygon, shape, box, Point
from shapely.ops import unary_union, transform
sys.path.insert(0, ".")
Z8 = json.load(open("sat/z8.json")); R0 = 20037508.342789244
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
def ll(x, y):
    X = x * Z8["res"] + Z8["W"]; Y = Z8["N"] - y * Z8["res"]
    return (X * 180 / R0, math.degrees(2 * math.atan(math.exp(Y * math.pi / R0)) - math.pi / 2))
src = open("prep.py").read(); i = src.index("BALK = _P("); j = src.index("])", i) + 2
from shapely.geometry import Polygon as _P
BALK = eval(src[i + 7:j])
NE = json.load(open("izvori/ne/land.geojson"))
LAND = unary_union([shape(f["geometry"]).buffer(0) for f in NE["features"] if shape(f["geometry"]).intersects(box(7, 32.5, 35.5, 51))])
# unutrašnji deo Balkana (bez meke ivice maske), samo kopno
CORE = LAND.intersection(BALK.buffer(-0.35)).buffer(0)
CP = transform(lambda x, y, z=None: px(x, y), CORE)
F = json.load(open("data/granice.json"))["F"]
G = {}
for o in F:
    acc = Polygon()
    for r in o["R"]:
        if len(r) > 2: acc = acc.symmetric_difference(Polygon(r).buffer(0))
    G[o["id"]] = acc.buffer(0)
drawn = lambda o: o["fk"] is not None or o["L"] == "de"
dates = sorted(set([f"{y}-01-15" for y in range(1800, 2026)] + [f"{y}-07-15" for y in range(1800, 2026)] + [o["s"] for o in F if "1800" <= o["s"] < "2026"]))
rep = []; last = None; RH = {}
for d in dates:
    al = [o for o in F if o["s"] <= d < o["e"]]
    U = unary_union([G[o["id"]] for o in al if drawn(o)])
    gap = CP.difference(U.buffer(1.5))
    gs = [g for g in (getattr(gap, "geoms", [gap])) if g.area > 250]   # > ~120 px² z8 (~ 500 km²)
    nd = [o for o in al if not drawn(o) and o["L"] not in ("xx",) and G[o["id"]].intersection(CP).area > 50]
    key = (tuple(sorted(round(g.centroid.x / 40) for g in gs)), tuple(o["id"] for o in nd))
    for g in gs:
        c = ll(g.centroid.x, g.centroid.y); RH.setdefault((round(c[0], 1), round(c[1], 1)), []).append((d, int(g.area)))
    for o in nd: RH.setdefault(("BEZ ZASTAVE", o["id"], o["lab"]), []).append((d, 0))
for k, v in sorted(RH.items(), key=lambda kv: -max(a for _, a in kv[1])):
    rep.append(f"{k}: {v[0][0]} .. {v[-1][0]}  ({len(v)} trenutaka, max {max(a for _, a in v)} px²)")
# preklapanja različitih država
ov = []
for i_, a in enumerate(F):
    for b in F[i_ + 1:]:
        if (a["L"], a["fk"]) == (b["L"], b["fk"]) or not (a["s"] < b["e"] and b["s"] < a["e"]) or not drawn(a) or not drawn(b): continue
        x = G[a["id"]].intersection(G[b["id"]]).area
        if x > 60: ov.append(f"{max(a['s'], b['s'])}..{min(a['e'], b['e'])} {a['id']} {a['lab']} × {b['id']} {b['lab']} ({int(x)} px²)")
nl = sorted({(o["id"], o["L"], o["s"][:4]) for o in F if drawn(o) and not o["gl"] and G[o["id"]].intersection(CP).area > 3000})
rep.append("BEZ IMENA: " + str(nl))
open("provera/izvestaj.txt", "w").write("RUPE / BEZ ZASTAVE\n" + "\n".join(rep) + "\n\nPREKLAPANJA\n" + "\n".join(ov) + "\n")
print(len(rep), "promena sa rupama;", len(ov), "preklapanja")
