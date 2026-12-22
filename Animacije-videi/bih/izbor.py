# Bira najvedriju Sentinel-2 scenu (leto 2023/2024) za svaku MGRS pločicu iznad Srbije
import json, re, urllib.request, concurrent.futures as cf, ssl
B = "https://sentinel-cogs.s3.us-west-2.amazonaws.com"
ctx = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
get = lambda u: urllib.request.urlopen(u, context=ctx, timeout=60).read().decode()
T = ['33TWF', '33TWG', '33TWH', '33TWJ', '33TWK', '33TWL', '33TWM', '33TXF', '33TXG', '33TXH', '33TXJ', '33TXK', '33TXL', '33TXM', '33TYF', '33TYG', '33TYH', '33TYJ', '33TYK', '33TYL', '33TYM', '34TBL', '34TBM', '34TBN', '34TBP', '34TBQ', '34TBR', '34TBS', '34TCL', '34TCM', '34TCN', '34TCP', '34TCQ', '34TCR', '34TCS', '34TDL', '34TDM', '34TDN', '34TDP', '34TDQ', '34TDR', '34TDS']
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
R = {k: v for k, v in R.items() if v}; json.dump(R, open('izbor.json', 'w'), indent=1); print(len(R))
