# Spaja izabrane Sentinel-2 TCI scene u jedan mozaik (EPSG:3857, 50 m)
import json, numpy as np, rasterio, os
from rasterio.warp import reproject, Resampling, transform_bounds
from rasterio.transform import from_origin
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_HTTP_MERGE_CONSECUTIVE_RANGES="YES", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif", AWS_NO_SIGN_REQUEST="YES",
                  CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt", GDAL_HTTP_MAX_RETRY="5", GDAL_HTTP_RETRY_DELAY="2")
R = json.load(open("izbor.json"))
W, S, E, N = transform_bounds("EPSG:4326", "EPSG:3857", 18.05, 40.75, 23.95, 47.45)
res = 50.0; w, h = int((E - W) / res), int((N - S) / res); tr = from_origin(W, N, res, res)
print(w, h)
def one(t):
    href = R[t][0][3]; dst = np.zeros((3, h, w), np.uint8)
    with rasterio.open(href, OVERVIEW_LEVEL=1) as src:
        for b in range(3):
            reproject(rasterio.band(src, b + 1), dst[b], dst_transform=tr, dst_crs="EPSG:3857", resampling=Resampling.bilinear, src_nodata=0, dst_nodata=0)
    print("ok", t, flush=True); return dst
mos = np.zeros((3, h, w), np.uint8)
with ThreadPoolExecutor(6) as ex:
    for d in ex.map(one, list(R)):
        m = (d.sum(0) > 0) & (mos.sum(0) == 0); mos[:, m] = d[:, m]
np.save("mozaik.npy", mos)
json.dump({"W": W, "S": S, "E": E, "N": N, "res": res, "w": w, "h": h}, open("mozaik.json", "w"))
from PIL import Image; Image.fromarray(np.moveaxis(mos, 0, -1)).resize((w // 10, h // 10)).save("prev.jpg")
