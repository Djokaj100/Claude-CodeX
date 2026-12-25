# TopoJSON (CShapes 2.0) -> lista poligona u lon/lat
import json
def load(p):
    t = json.load(open(p)); tr = t.get("transform")
    arcs = []
    for a in t["arcs"]:
        if tr:
            x = y = 0; pts = []
            for dx, dy in a: x += dx; y += dy; pts.append((x * tr["scale"][0] + tr["translate"][0], y * tr["scale"][1] + tr["translate"][1]))
        else: pts = [tuple(p[:2]) for p in a]
        arcs.append(pts)
    def ring(ix):
        out = []
        for i in ix:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            out += seg if not out else seg[1:]
        return out
    obj = list(t["objects"].values())[0]; F = []
    for g in obj["geometries"]:
        if g["type"] == "Polygon": polys = [[ring(r) for r in g["arcs"]]]
        elif g["type"] == "MultiPolygon": polys = [[ring(r) for r in p] for p in g["arcs"]]
        else: polys = []
        F.append({"p": g["properties"], "polys": polys})
    return F
