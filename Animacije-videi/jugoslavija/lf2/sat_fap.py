# Esri satelitski snimci za svaku fabriku: "reg" (okolina, ~21 m/px) i "fab" (fabrika, ~1-2.5 m/px) + pregled sa obrisom
import math, os, json, ssl, urllib.request, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from pyproj import Transformer
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); R0 = 20037508.342789244
P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def tile(z, x, y):
    f = f"esri_wb/{z}_{x}_{y}.jpg"
    if not os.path.exists(f):
        rq = urllib.request.Request(f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/6036/{z}/{y}/{x}", headers={"User-Agent": "Mozilla/5.0"})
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
os.makedirs("esri_wb", exist_ok=True); M = json.load(open("sat_meta.json")); m = M["FAP"]
mf, rgb = grab("FAP_fab", m["cx"], m["cy"], m["half"], 3000, 380); m["fab"] = mf
rgb.resize((800, 800)).save("sat/pv_FAP.jpg", quality=85); json.dump(M, open("sat_meta.json", "w"), ensure_ascii=False); print(mf)
