# Esri satelitska podloga za ceo Balkan (z8 i z9), Web Mercator mozaik
import math, os, json, ssl, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); R0 = 20037508.342789244
def tile(z, x, y):
    f = f"sat/esri/{z}_{x}_{y}.jpg"
    if not os.path.exists(f):
        rq = urllib.request.Request(f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", headers={"User-Agent": "Mozilla/5.0"})
        for i in range(5):
            try: open(f, "wb").write(urllib.request.urlopen(rq, context=CA, timeout=60).read()); break
            except Exception: pass
    return Image.open(f).convert("RGB")
def mx(lon): return lon * R0 / 180
def my(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
LON0, LON1, LAT0, LAT1 = 8.0, 34.5, 33.3, 50.2
for z in (8, 9):
    ts = 2 * R0 / 2 ** z
    x0, x1 = int((mx(LON0) + R0) // ts), int((mx(LON1) + R0) // ts); y0, y1 = int((R0 - my(LAT1)) // ts), int((R0 - my(LAT0)) // ts)
    jobs = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(12) as ex: T = list(ex.map(lambda q: tile(z, *q), jobs))
    big = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for (x, y), im in zip(jobs, T): big.paste(im, ((x - x0) * 256, (y - y0) * 256))
    big.save(f"sat/z{z}.jpg", quality=90)
    json.dump({"z": z, "W": x0 * ts - R0, "N": R0 - y0 * ts, "res": ts / 256, "w": big.size[0], "h": big.size[1]}, open(f"sat/z{z}.json", "w"))
    print(z, len(jobs), big.size)
