# Imena gradova za mapu: [ime, x, y, nivo] u pikselima glavnog mozaika (nivo 1 = prestonice, 2 = veći gradovi, 3 = gradovi brendova)
import json
from pyproj import Transformer
M = json.load(open("sat/mozaik.json")); P = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)
def px(lon, lat): x, y = P.transform(lon, lat); return [round((x - M["W"]) / M["res"], 1), round((M["N"] - y) / M["res"], 1)]
T1 = [("Ljubljana", 14.506, 46.056), ("Zagreb", 15.982, 45.815), ("Sarajevo", 18.413, 43.856), ("Beograd", 20.457, 44.787), ("Podgorica", 19.262, 42.441), ("Skoplje", 21.431, 41.998)]
T2 = [("Maribor", 15.646, 46.554), ("Rijeka", 14.442, 45.327), ("Split", 16.440, 43.508), ("Osijek", 18.694, 45.554), ("Dubrovnik", 18.094, 42.650), ("Banja Luka", 17.191, 44.772),
      ("Mostar", 17.808, 43.343), ("Tuzla", 18.676, 44.538), ("Novi Sad", 19.833, 45.267), ("Niš", 21.896, 43.320), ("Kragujevac", 20.911, 44.012), ("Subotica", 19.667, 46.100),
      ("Nikšić", 18.944, 42.773), ("Bitola", 21.334, 41.031), ("Ohrid", 20.802, 41.117), ("Zadar", 15.231, 44.119), ("Kotor", 18.771, 42.424)]
D = json.load(open("sadrzaj.json")); seen = {n for n, _, _ in T1 + T2}; out = [[n, *px(lo, la), 1] for n, lo, la in T1] + [[n, *px(lo, la), 2] for n, lo, la in T2]
for z in D["zemlje"]:
    for b in z["brendovi"]:
        if b["city"] not in seen: seen.add(b["city"]); out.append([b["city"], *px(b["lon"], b["lat"]), 3])
json.dump(out, open("video/assets/gradovi.json", "w"), ensure_ascii=False); print(len(out))
