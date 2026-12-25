# Upotreba: prep.py <folder zemlje> (čita config.json i brendovi.json)
# Priprema mape: kolor korekcija, zatamnjen okolni prostor, pločice, okruzi i granica u pikselima mozaika
import json, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFilter
from pyproj import Transformer
from shapely.geometry import shape, mapping
from shapely.ops import unary_union, transform as stx
H = os.path.abspath(sys.argv[1]); os.chdir(H); CFG = json.load(open("config.json"))
M = json.load(open("sat/mozaik.json")); W, N, res, w, h = M["W"], M["N"], M["res"], M["w"], M["h"]
P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def px(lon, lat): x, y = P.transform(lon, lat); return ((x - W) / res, (N - y) / res)
d1 = json.load(open("geo/adm1.geojson"))["features"]

proj = lambda g: stx(lambda x, y, z=None: px(x, y), g)
groups = {}; CC = {"KOS": "SRB"}
for f in d1:
    c = CC.get(f["properties"]["adm0_a3"], f["properties"]["adm0_a3"])
    if c in CFG["codes"]:
        nm = "Kosovo i Metohija" if f["properties"]["adm0_a3"] == "KOS" else f["properties"]["name"]
        groups.setdefault(c + "|" + nm, []).append(shape(f["geometry"]))
dist = {k: proj(unary_union(v).buffer(0)) for k, v in groups.items()}
CP = {c: unary_union([g for k, g in dist.items() if k.startswith(c + "|")]).buffer(0) for c in CFG["codes"]}
country = unary_union(list(CP.values())).buffer(0)
B = json.load(open("sadrzaj.json"))
from shapely.geometry import Point
for z in B["zemlje"]:
    for b in z["brendovi"]: b["px"] = [round(v, 1) for v in px(b["lon"], b["lat"])]; b["district"] = next((k for k, g in dist.items() if g.buffer(30).contains(Point(*b["px"]))), None); print(b["name"], b["px"], b["district"])
json.dump(B, open("video/assets/sadrzaj.json", "w"), ensure_ascii=False, indent=1)
