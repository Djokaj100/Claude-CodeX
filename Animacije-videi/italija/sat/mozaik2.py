# Mozaik bez šavova: svaka pločica u svoj prozor, izjednačavanje boja na preklopima, meko stapanje ivica
import json, numpy as np, rasterio, os
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_origin
from scipy.ndimage import distance_transform_edt, zoom
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", AWS_NO_SIGN_REQUEST="YES",
                  CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
R = json.load(open("izbor.json")); M = json.load(open("mozaik.json"))
W, N, res, w, h = M["W"], M["N"], M["res"], M["w"], M["h"]
def one(t):
    href = R[t][0][3]
    with rasterio.open(href, OVERVIEW_LEVEL=2) as src:
        b = transform_bounds(src.crs, "EPSG:3857", *src.bounds)
        c0, c1 = max(0, int((b[0] - W) / res)), min(w, int((b[2] - W) / res) + 1); r0, r1 = max(0, int((N - b[3]) / res)), min(h, int((N - b[1]) / res) + 1)
        if r1 - r0 < 50 or c1 - c0 < 50: return t, None
        tr = from_origin(W + c0 * res, N - r0 * res, res, res); d = np.zeros((3, r1 - r0, c1 - c0), np.uint8)
        for k in range(3): reproject(rasterio.band(src, k + 1), d[k], dst_transform=tr, dst_crs="EPSG:3857", resampling=Resampling.bilinear, src_nodata=0, dst_nodata=0)
    print("ok", t, flush=True); return t, (r0, c0, d)
with ThreadPoolExecutor(8) as ex: T = {k: v for k, v in ex.map(one, list(R)) if v is not None}
names = list(T); n = len(names)
# log-gain po kanalu: minimizuj razliku na preklopima
rows, rhs = [], []
for i in range(n):
    for j in range(i + 1, n):
        ri, ci, di = T[names[i]]; rj, cj, dj = T[names[j]]
        r0, r1 = max(ri, rj), min(ri + di.shape[1], rj + dj.shape[1]); c0, c1 = max(ci, cj), min(ci + di.shape[2], cj + dj.shape[2])
        if r1 - r0 < 20 or c1 - c0 < 20: continue
        a = di[:, r0 - ri:r1 - ri:4, c0 - ci:c1 - ci:4].astype(float); b = dj[:, r0 - rj:r1 - rj:4, c0 - cj:c1 - cj:4].astype(float)
        m = (a.sum(0) > 30) & (b.sum(0) > 30)
        if m.sum() < 500: continue
        row = np.zeros(n); row[i], row[j] = 1, -1; wgt = np.sqrt(m.sum())
        rows.append(row * wgt); rhs.append(np.array([np.log(b[k][m].mean() / a[k][m].mean()) for k in range(3)]) * wgt)
rows.append(np.ones(n) * 10); rhs.append(np.zeros(3))
G = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]; print("gains", np.exp(G).round(3).tolist())
G = np.clip(G, np.log(0.55), np.log(1.8))
WT = {}
for t in names:
    r0, c0, d = T[t]; v = d.sum(0) > 0
    small = v[::8, ::8]; ds = distance_transform_edt(small).astype(np.float32); wt = zoom(np.minimum(ds / 60.0, 1.0), 8, order=1)[:v.shape[0], :v.shape[1]]
    WT[t] = (np.pad(wt, ((0, max(0, v.shape[0] - wt.shape[0])), (0, max(0, v.shape[1] - wt.shape[1]))), mode="edge") * v + 1e-6 * v).astype(np.float32)
mos = np.lib.format.open_memmap("mozaik.npy", mode="w+", dtype=np.uint8, shape=(3, h, w))
BH = 1024
for a in range(0, h, BH):
    b = min(h, a + BH); acc = np.zeros((3, b - a, w), np.float32); ws = np.zeros((b - a, w), np.float32)
    for k, t in enumerate(names):
        r0, c0, d = T[t]; rr0, rr1 = max(a, r0), min(b, r0 + d.shape[1])
        if rr1 <= rr0: continue
        wt = WT[t][rr0 - r0:rr1 - r0]
        for q in range(3): acc[q, rr0 - a:rr1 - a, c0:c0 + d.shape[2]] += d[q, rr0 - r0:rr1 - r0] * np.float32(np.exp(G[k, q])) * wt
        ws[rr0 - a:rr1 - a, c0:c0 + d.shape[2]] += wt
    mos[:, a:b] = np.clip(acc / np.maximum(ws, 1e-6), 0, 255).astype(np.uint8); print("band", a, flush=True)
mos.flush()
from PIL import Image; Image.fromarray(np.moveaxis(np.asarray(mos[:, ::12, ::12]), 0, -1)).save("prev.jpg")
