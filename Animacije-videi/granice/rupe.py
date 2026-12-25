import json
from shapely.geometry import shape, box
from shapely.ops import unary_union
G = json.load(open("geo.json"))
core_names = {"Slovenia","Croatia","Bosnia and Herzegovina","Serbia","Kosovo","Montenegro","FYR Macedonia","Albania","Greece","Bulgaria","Romania","Moldova","Hungary"}
core = unary_union([shape(r["geom"]) for r in G if r["name"] in core_names and r["start"] <= "2010-06-01" and r["end"] > "2010-06-01"]).buffer(-0.02)
print("core area", round(core.area, 1))
def alive(r, d): return r["start"] <= d and (r["end"] == "9999" or r["end"] > d)
dates = sorted({r["start"][:10] for r in G if "1795" < r["start"] < "2026"} | {f"{y}-07-01" for y in range(1800, 2026, 5)})
prev = None
for d in dates:
    if len(d) == 4: d += "-01-01"
    if len(d) == 7: d += "-01"
    U = unary_union([shape(r["geom"]) for r in G if alive(r, d) and r["lvl"] in (2, 3)])
    miss = core.difference(U).area
    if miss > 0.3:
        m = core.difference(U); c = m.representative_point() if not m.is_empty else None
        print(d, round(miss, 2), c and (round(c.x, 1), round(c.y, 1)))
