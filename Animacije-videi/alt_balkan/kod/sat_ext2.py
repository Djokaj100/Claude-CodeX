import math, os, json, ssl, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); R0 = 20037508.342789244
def tile(z, x, y):
    f = f"sat/esri/{z}_{x}_{y}.jpg"
    if not os.path.exists(f):
        rq = urllib.request.Request(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", headers={"User-Agent": "Mozilla/5.0"})
        for i in range(5):
            try: open(f, "wb").write(urllib.request.urlopen(rq, context=CA, timeout=60).read()); break
            except Exception as e: print("err", z, x, y, e)
    return Image.open(f).convert("RGB")
def mosaic(z, x0, x1, y0, y1, out):
    ts = 2 * R0 / 2 ** z; jobs = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(12) as ex: T = list(ex.map(lambda q: tile(z, *q), jobs))
    big = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for (x, y), im in zip(jobs, T): big.paste(im, ((x - x0) * 256, (y - y0) * 256))
    meta = {"z": z, "W": x0 * ts - R0, "N": R0 - y0 * ts, "res": ts / 256, "w": big.size[0], "h": big.size[1]}; return big, meta
# detalji za svetsku mapu: z6 Bliski istok, z7 Karibi, z8 Barbados
D = []
for z, x0, x1, y0, y1, nm in ((6, 36, 46, 21, 28, "d_z6"), (7, 33, 43, 54, 60, "d_z7"), (8, 83, 87, 116, 120, "d_z8")):
    im, mm = mosaic(z, x0, x1, y0, y1, None); im.save(f"data/sat/{nm}.jpg", quality=86); D.append({"f": nm + ".jpg", **mm}); print(nm, mm)
json.dump(D, open("data/sat/svet_d.json", "w"))
