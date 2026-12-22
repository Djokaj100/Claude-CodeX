# Bira najvedriju Sentinel-2 scenu (leto 2023/2024) za svaku MGRS pločicu iznad Srbije
import json, re, urllib.request, concurrent.futures as cf, ssl
B = "https://sentinel-cogs.s3.us-west-2.amazonaws.com"
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
get = lambda u: urllib.request.urlopen(u, context=ctx, timeout=60).read().decode()
T = ['34TBK', '34TBL', '34TBM', '34TBN', '34TBP', '34TBQ', '34TBR', '34TBS', '34TBT', '34TCK', '34TCL', '34TCM', '34TCN', '34TCP', '34TCQ', '34TCR', '34TCS', '34TCT', '34TDK', '34TDL', '34TDM', '34TDN', '34TDP', '34TDQ', '34TDR', '34TDS', '34TDT', '34TEK', '34TEL', '34TEM', '34TEN', '34TEP', '34TEQ', '34TER', '34TES', '34TET', '34TFK', '34TFL', '34TFM', '34TFN', '34TFP', '34TFQ', '34TFR', '34TFS', '34TFT', '34TGK', '34TGL', '34TGM', '34TGN', '34TGP', '34TGQ', '34TGR', '34TGS', '34TGT']
def scenes(t):
    out = []
    for y in (2024, 2023):
        for mth in (6, 7, 8):
            x = get(f"{B}/?list-type=2&prefix=sentinel-s2-l2a-cogs/{t[:2]}/{t[2]}/{t[3:]}/{y}/{mth}/&delimiter=/")
            out += re.findall(r"<Prefix>(sentinel-s2-l2a-cogs/[^<]+_L2A/)</Prefix>", x)
    return out
def best(t):
    c = []
    for p in scenes(t):
        nm = p.rstrip("/").split("/")[-1]
        try: j = json.loads(get(f"{B}/{p}{nm}.json"))
        except Exception: continue
        pr = j["properties"]; c.append((pr.get("eo:cloud_cover", 100) + 0.5 * pr.get("s2:nodata_pixel_percentage", 0), pr.get("eo:cloud_cover"), pr.get("s2:nodata_pixel_percentage"), j["assets"]["visual"]["href"]))
    c.sort(); return t, c[:3]
with cf.ThreadPoolExecutor(12) as ex: R = dict(ex.map(best, T))
json.dump(R, open("izbor.json", "w"), indent=1)
for t, c in R.items(): print(t, [(round(a[1], 1), round(a[2], 1)) for a in c[:1]])
