# Rupe u OHM podacima posle 1886. popunjava CShapes 2.0 (samo na kopnu koje OHM igde pokriva) -> zakrpe.json
import json, sys
from shapely.geometry import shape, Polygon, mapping
from shapely.ops import unary_union
sys.path.insert(0, "."); from topo import load
G = json.load(open("geo.json")); BBX = (7.5, 33.0, 35.0, 50.5)
from shapely.geometry import box
land = unary_union([shape(r["geom"]) for r in G]).buffer(0).intersection(box(12.5, 34.5, 30.5, 48.8))
OK = {"Yugoslavia", "Rumania", "Hungary", "Greece", "Serbia", "Bulgaria", "Albania", "Montenegro", "Turkey (Ottoman Empire)", "Austria-Hungary", "Italy/Sardinia", "Austria"}
CS = []
for f in load("izvori/cs/cshapes/inst/extdata/cshapes_2_gw.topojson"):
    p = f["p"]; g = unary_union([Polygon(pp[0], pp[1:]) for pp in f["polys"] if len(pp[0]) > 3]).buffer(0)
    b = g.bounds
    if p["country_name"] not in OK: continue
    if b[2] < BBX[0] or b[0] > BBX[2] or b[3] < BBX[1] or b[1] > BBX[3]: continue
    CS.append({"g": g, "name": p["country_name"], "gw": p["gwcode"], "start": p["start"], "end": p["end"]})
EXC = {345: ("1941-04-06", "1944-10-20"), 350: ("1941-04-06", "1944-10-12")}
alive = lambda r, d: r["start"] <= d and (r["end"] == "9999" or r["end"] > d)
dates = sorted({d for r in G for d in (r["start"], r["end"]) if "1886" <= d < "2026"} | {d for c in CS for d in (c["start"], c["end"]) if "1886" <= d < "2026"})
dates = [d + "-01-01" if len(d) == 4 else d + "-01" if len(d) == 7 else d for d in dates]; dates = sorted(set(dates)) + ["2026-01-01"]
Z = []
for a, b in zip(dates, dates[1:]):
    U = unary_union([shape(r["geom"]) for r in G if alive(r, a) and r["lvl"] in (2, 3)])
    hole = land.difference(U)
    if hole.area < 0.05: continue
    for c in CS:
        if not alive(c, a): continue
        e = EXC.get(c["gw"])
        if e and e[0] <= a < e[1]: continue
        pt = c["g"].intersection(hole)
        pt = unary_union([q for q in getattr(pt, "geoms", [pt]) if q.geom_type == "Polygon" and q.area > 0.02])
        if pt.is_empty: continue
        Z.append({"id": f"z{len(Z)}", "lvl": 2, "name": c["name"], "sr": None, "start": a, "end": b, "patch": True, "geom": mapping(pt.simplify(0.004))})
# spoji uzastopne zakrpe iste države i istog oblika
M = []
for z in Z:
    q = next((m for m in M if m["name"] == z["name"] and m["end"] == z["start"] and shape(m["geom"]).symmetric_difference(shape(z["geom"])).area < 0.01), None)
    if q: q["end"] = z["end"]
    else: M.append(z)
json.dump(M, open("zakrpe.json", "w"))
for m in M: print(m["start"], m["end"], m["name"], round(shape(m["geom"]).area, 2))
