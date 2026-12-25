# Sentinel-2 (10 m) isečak oko Kragujevca: najvedrija letnja scena za pločicu 34TDP
import json, re, ssl, urllib.request, os, numpy as np, rasterio
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
os.environ.update(AWS_NO_SIGN_REQUEST="YES", CURL_CA_BUNDLE="/root/.ccr/ca-bundle.crt", GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", CPL_VSIL_CURL_ALLOWED_EXTENSIONS=".tif")
B = "https://sentinel-cogs.s3.us-west-2.amazonaws.com"; ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
get = lambda u: urllib.request.urlopen(u, context=ctx, timeout=60).read().decode()
c = []
for y in (2024, 2023):
    for m in (6, 7, 8):
        x = get(f"{B}/?list-type=2&prefix=sentinel-s2-l2a-cogs/34/T/DP/{y}/{m}/&delimiter=/")
        for p in re.findall(r"<Prefix>(sentinel-s2-l2a-cogs/[^<]+_L2A/)</Prefix>", x):
            nm = p.rstrip("/").split("/")[-1]
            try: j = json.loads(get(f"{B}/{p}{nm}.json"))
            except Exception: continue
            pr = j["properties"]; c.append((pr.get("eo:cloud_cover", 100) + pr.get("s2:nodata_pixel_percentage", 0), j["assets"]["visual"]["href"]))
c.sort(); href = c[0][1]; print(c[0])
P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
for name, lat, lon, half, res in (("reg", 44.02, 20.92, 30000, 25.0), ("fab", 43.999, 20.903, 6000, 5.0)):
    x, y = P.transform(lon, lat); W, N = x - half, y + half; n = int(2 * half / res)
    d = np.zeros((3, n, n), np.uint8)
    with rasterio.open(href) as src:
        for k in range(3): reproject(rasterio.band(src, k + 1), d[k], dst_transform=from_origin(W, N, res, res), dst_crs="EPSG:3857", resampling=Resampling.cubic, src_nodata=0, dst_nodata=0)
    from PIL import Image
    im = np.moveaxis(d, 0, -1).astype(np.float32) / 255; im = np.power(np.clip(im * 1.1, 0, 1), 0.8); g = im.mean(2, keepdims=True); im = np.clip(g + (im - g) * 1.3, 0, 1)
    Image.fromarray((im * 255).astype(np.uint8)).save(f"{name}.jpg", quality=92); print(name, n)
