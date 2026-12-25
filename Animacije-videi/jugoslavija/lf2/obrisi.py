# Obris svake fabrike iz OpenStreetMap-a (Nominatim, polygon_geojson) + centar; "grad" = bez obrisa, samo grad
import json, ssl, time, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "FabrikeVideoBot/1.0 (personal video project)"}
F = {"Iskra": ("Iskra Kranj", 46.2361), "Rog": ("Rog, Trubarjeva, Ljubljana", 46.0514), "Tomos": ("Tomos Koper", 45.5325), "Torpedo": ("Torpedo Rijeka", 45.3350),
     "Uljanik": ("Uljanik brodogradilište Pula", 44.8735), "Jugoplastika": ("grad", 43.5081, 16.4402), "Borovo": ("Borovo d.d. Vukovar", 45.3749),
     "TAS": ("Volkswagen Sarajevo Vogošća", 43.9000), "Energoinvest": ("Energoinvest Sarajevo", 43.8567), "Soko": ("Soko Mostar", 43.3661),
     "Aluminij": ("Aluminij Mostar", 43.2779), "IMT": ("IMT Novi Beograd", 44.8090), "Beko": ("tacka", 44.82255, 20.45045), "FAP": ("FAP Priboj", 43.5701),
     "Ei Niš": ("Elektronska industrija Niš", 43.3057), "Obod": ("grad", 42.3906, 18.9216), "KAP": ("Kombinat aluminijuma Podgorica", 42.3923), "OHIS": ("OHIS Skopje", 41.9614)}
out = {}
for k, v in F.items():
    if v[0] in ("grad", "tacka"): out[k] = {"lat": v[1], "lon": v[2], "poly": None, "tip": v[0]}; continue
    u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": v[0], "format": "json", "limit": 6, "polygon_geojson": 1, "polygon_threshold": 0.00003})
    for i in range(6):
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read()); break
        except Exception as e: print("čekam", e, flush=True); time.sleep(30 + 30 * i)
    time.sleep(6)
    x = min(r, key=lambda x: abs(float(x["lat"]) - v[1]))
    g = x["geojson"]; ring = None
    if g["type"] == "Polygon": ring = g["coordinates"][0]
    elif g["type"] == "MultiPolygon": ring = max((p[0] for p in g["coordinates"]), key=len)
    out[k] = {"lat": float(x["lat"]), "lon": float(x["lon"]), "poly": ring, "tip": x["class"] + "/" + x["type"], "bb": x["boundingbox"]}
    print(k, out[k]["tip"], len(ring) if ring else 0, x["boundingbox"], flush=True)
json.dump(out, open("fabrike_geo.json", "w"), ensure_ascii=False)
