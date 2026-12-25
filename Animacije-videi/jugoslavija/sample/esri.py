# Oštriji satelitski snimci (Esri World Imagery) za nivoe "reg" i "fab", isečeni tačno na iste granice kao ranije
import math, io, os, urllib.request, ssl, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); R0 = 20037508.342789244
P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def tile(z, x, y):
    f = f"esri/{z}_{x}_{y}.jpg"
    if not os.path.exists(f):
        rq = urllib.request.Request(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", headers={"User-Agent": "Mozilla/5.0"})
        open(f, "wb").write(urllib.request.urlopen(rq, context=CA, timeout=60).read())
    return Image.open(f).convert("RGB")
def grab(name, lon, lat, half, z, out_px, fe):
    cx, cy = P.transform(lon, lat); W, E, S, N = cx - half, cx + half, cy - half, cy + half; ts = 2 * R0 / 2 ** z
    x0, x1 = int((W + R0) // ts), int((E + R0) // ts); y0, y1 = int((R0 - N) // ts), int((R0 - S) // ts)
    jobs = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(8) as ex: T = list(ex.map(lambda q: tile(z, *q), jobs))
    big = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for (x, y), im in zip(jobs, T): big.paste(im, ((x - x0) * 256, (y - y0) * 256))
    px = lambda X, Y: ((X + R0) / ts * 256 - x0 * 256, (R0 - Y) / ts * 256 - y0 * 256)
    a, b = px(W, N), px(E, S); im = big.crop((round(a[0]), round(a[1]), round(b[0]), round(b[1]))).resize((out_px, out_px), Image.LANCZOS)
    w, h = im.size; yy, xx = np.mgrid[0:h, 0:w]; d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32); al = np.clip(d / fe, 0, 1); al = al * al * (3 - 2 * al)
    im.putalpha(Image.fromarray((al * 255).astype(np.uint8))); im.save(f"video/assets/{name}.webp", quality=90); print(name, len(jobs), im.size)
grab("reg", 20.92, 44.02, 30000, 13, 3200, 300)
grab("fab", 20.903, 43.999, 6000, 16, 4800, 500)
