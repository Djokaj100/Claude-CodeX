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
def rings(g, tol):
    g = g.simplify(tol); out = []
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        if p.area > 400: out.append([[round(x, 1), round(y, 1)] for x, y in p.exterior.coords])
    return out
TOL = CFG.get("tol", 6)
D = {k: rings(g, TOL) for k, g in dist.items()}
C = rings(country, TOL * 0.6); CR = {c: rings(g, TOL * 0.6) for c, g in CP.items()}
# slika: kolor korekcija + zatamnjenje van Srbije
raw = np.load("sat/mozaik.npy", mmap_mode="r")  # (3,h,w) uint8
# rupe bez podataka: procena iz umanjene slike (piramida), pa popuna po trakama
sm = np.moveaxis(np.asarray(raw[:, ::8, ::8]), 0, -1).astype(np.float32) / 255.0
def fill(img):
    valid = (img.sum(2) > 0.02).astype(np.float32); lv = [(img * valid[..., None], valid)]
    while min(lv[-1][1].shape) > 8:
        a_, v = lv[-1]; hh, ww = (v.shape[0] // 2) * 2, (v.shape[1] // 2) * 2
        a_ = a_[:hh, :ww].reshape(hh // 2, 2, ww // 2, 2, 3).sum((1, 3)); v = v[:hh, :ww].reshape(hh // 2, 2, ww // 2, 2).sum((1, 3)); lv.append((a_, v))
    est = lv[-1][0] / np.maximum(lv[-1][1], 1e-6)[..., None]
    vv = lv[-1][1] > 0; est[~vv] = lv[-1][0][vv].sum(0) / lv[-1][1][vv].sum()  # prazne krupne ćelije: prosek
    for a_, v in reversed(lv[:-1]):
        up = np.repeat(np.repeat(est, 2, 0), 2, 1); up = np.pad(up, ((0, max(0, a_.shape[0] - up.shape[0])), (0, max(0, a_.shape[1] - up.shape[1])), (0, 0)), mode="edge")[:a_.shape[0], :a_.shape[1]]
        m = np.minimum(v, 1)[..., None]; est = (a_ / np.maximum(v, 1e-6)[..., None]) * m + up * (1 - m)
    return est
est = Image.fromarray((np.clip(fill(sm), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
estF = est.resize((w, h), Image.BILINEAR)
mask = Image.new("L", (w, h), 0); dr = ImageDraw.Draw(mask)
for r in C: dr.polygon([tuple(p) for p in r], fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(6))
out = np.zeros((h, w, 3), np.uint8); estA = np.asarray(estF); maskA = np.asarray(mask)
OVJ = json.load(open("sat_siri/mozaik.json")); onx, ony = -OVJ["ox"] // 4, -OVJ["oy"] // 4; BIG = np.load("sat_siri/mozaik.npy", mmap_mode="r")
def bigrows(r0, r1):
    a = np.asarray(BIG[:, ony + r0 // 4: ony + (r1 + 3) // 4, onx: onx + (w + 3) // 4]).astype(np.float32) / 255.0
    a = np.moveaxis(a, 0, -1); a = np.repeat(np.repeat(a, 4, 0), 4, 1)[: r1 - r0, : w]
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32) / 255.0
for r0 in range(0, h, 1024):
    r1 = min(h, r0 + 1024); img = np.moveaxis(np.asarray(raw[:, r0:r1]), 0, -1).astype(np.float32) / 255.0
    e = estA[r0:r1].astype(np.float32) / 255.0; v = (img.sum(2, keepdims=True) > 0.02); bg = bigrows(r0, r1); vb = bg.sum(2, keepdims=True) > 0.02; img = np.where(v, img, np.where(vb, bg, np.array([0.07, 0.11, 0.17], np.float32)))
    img = np.power(np.clip(img * 1.08, 0, 1), 0.82); g = img.mean(2, keepdims=True); img = np.clip(g + (img - g) * 1.32, 0, 1)
    mk = maskA[r0:r1, :, None].astype(np.float32) / 255.0; g = img.mean(2, keepdims=True)
    o = img * mk + (g * 0.4 + img * 0.6) * 0.55 * (1 - mk); out[r0:r1] = (np.clip(o, 0, 1) * 255).astype(np.uint8)
del estA, estF
T = CFG.get("tile", 2048); F = CFG.get("F", 1.0); os.makedirs("video/assets/tiles", exist_ok=True); tl = []
for r in range(0, h, T):
    for c in range(0, w, T):
        im = Image.fromarray(out[r:r + T, c:c + T]); (im.resize((max(1, round(im.width * F)), max(1, round(im.height * F))), Image.LANCZOS) if F != 1 else im).save(f"video/assets/tiles/t_{r // T}_{c // T}.jpg", quality=88); tl.append([r // T, c // T])
Image.fromarray(out).resize((w // 4, h // 4), Image.LANCZOS).save("video/assets/tiles/over.jpg", quality=90)
json.dump({"F": F, "w": w, "h": h, "T": T, "tiles": tl, "districts": D, "country": C, "countries": CR}, open("video/assets/geo.json", "w"))
B = json.load(open("sadrzaj.json"))
from shapely.geometry import Point
for z in B["zemlje"]:
    for b in z["brendovi"]: b["px"] = [round(v, 1) for v in px(b["lon"], b["lat"])]; b["district"] = next((k for k, g in dist.items() if g.buffer(30).contains(Point(*b["px"]))), None); print(b["name"], b["px"], b["district"])
json.dump(B, open("video/assets/sadrzaj.json", "w"), ensure_ascii=False, indent=1)
