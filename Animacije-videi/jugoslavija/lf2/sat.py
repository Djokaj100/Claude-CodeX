# Esri satelitski snimci za svaku fabriku: "reg" (okolina, ~21 m/px) i "fab" (fabrika, ~1-2.5 m/px) + pregled sa obrisom
import math, os, json, ssl, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from pyproj import Transformer
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); R0 = 20037508.342789244
P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def tile(z, x, y):
    f = f"esri/{z}_{x}_{y}.jpg"
    if not os.path.exists(f):
        rq = urllib.request.Request(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", headers={"User-Agent": "Mozilla/5.0"})
        for i in range(4):
            try: open(f, "wb").write(urllib.request.urlopen(rq, context=CA, timeout=60).read()); break
            except Exception: pass
    return Image.open(f).convert("RGB")
def grab(name, cx, cy, half, out_px, fe):
    res = 2 * half / out_px; z = min(18, max(8, math.ceil(math.log2(2 * R0 / 256 / res))))
    W, E, S, N = cx - half, cx + half, cy - half, cy + half; ts = 2 * R0 / 2 ** z
    x0, x1 = int((W + R0) // ts), int((E + R0) // ts); y0, y1 = int((R0 - N) // ts), int((R0 - S) // ts)
    jobs = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(12) as ex: T = list(ex.map(lambda q: tile(z, *q), jobs))
    big = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for (x, y), im in zip(jobs, T): big.paste(im, ((x - x0) * 256, (y - y0) * 256))
    px = lambda X, Y: ((X + R0) / ts * 256 - x0 * 256, (R0 - Y) / ts * 256 - y0 * 256)
    a, b = px(W, N), px(E, S); im = big.crop((round(a[0]), round(a[1]), round(b[0]), round(b[1]))).resize((out_px, out_px), Image.LANCZOS)
    w, h = im.size; yy, xx = np.mgrid[0:h, 0:w]; d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32); al = np.clip(d / fe, 0, 1); al = al * al * (3 - 2 * al)
    rgb = im.copy(); im.putalpha(Image.fromarray((al * 255).astype(np.uint8))); im.save(f"sat/{name}.webp", quality=88)
    return {"W": W, "N": N, "res": res, "z": z, "n": len(jobs)}, rgb
G = json.load(open("fabrike_geo.json")); META = {}
for k, g in G.items():
    key = k.replace(" ", "").replace("š", "s")
    cx, cy = P.transform(g["lon"], g["lat"]); poly = [P.transform(x, y) for x, y in g["poly"]] if g["poly"] else None
    if poly:
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        ext = max(max(xs) - min(xs), max(ys) - min(ys)); half = min(3500, max(900, ext * 1.9))
    else: half = 2500 if g["tip"] == "grad" else 900
    mr, _ = grab(key + "_reg", cx, cy, 25000, 2400, 260)
    mf, rgb = grab(key + "_fab", cx, cy, half, 3000, 380)
    META[k] = {"key": key, "cx": cx, "cy": cy, "half": half, "reg": mr, "fab": mf, "poly": poly, "tip": g["tip"]}
    pv = rgb.resize((600, 600)); d = ImageDraw.Draw(pv)
    if poly: d.line([((x - mf["W"]) / mf["res"] / 5, (mf["N"] - y) / mf["res"] / 5) for x, y in poly + [poly[0]]], fill=(255, 210, 31), width=3)
    d.text((10, 10), k, fill=(255, 255, 0)); pv.save(f"sat/pv_{key}.jpg", quality=85)
    print(k, "fab", round(half), "m z", mf["z"], "pločica", mr["n"] + mf["n"], flush=True)
json.dump(META, open("sat_meta.json", "w"), ensure_ascii=False)
