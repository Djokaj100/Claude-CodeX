# Lokacije fabrika preko OpenStreetMap Nominatim (polako, 1 zahtev u 1.5 s)
import json, ssl, time, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "FabrikeVideoBot/1.0 (personal video project)"}
Q = {"Iskra": ["Iskra Kranj", "Iskra, Savska loka, Kranj"], "Rog": ["Rog, Trubarjeva, Ljubljana", "Tovarna Rog Ljubljana"], "Tomos": ["Tomos Koper", "Tomos, Ankaranska cesta, Koper"],
     "Torpedo": ["Torpedo lansirna stanica Rijeka", "Torpedo Rijeka", "Lansirna stanica torpeda Rijeka"], "Uljanik": ["Uljanik brodogradilište Pula", "Uljanik shipyard"],
     "Jugoplastika": ["Jugoplastika Split"], "Borovo": ["Borovo Vukovar tvornica", "Borovo d.d. Vukovar", "Borovo Naselje"], "TAS": ["TAS Vogošća", "Volkswagen Sarajevo Vogošća"],
     "Energoinvest": ["Energoinvest Sarajevo"], "Soko": ["Soko Mostar", "Soko aerodrom Mostar", "Mostar International Airport"], "Aluminij": ["Aluminij Mostar", "Aluminij d.d. Mostar"],
     "IMT": ["IMT Novi Beograd", "Industrija mašina i traktora Novi Beograd"], "Beko": ["Beko Beograd fabrika"], "FAP": ["FAP Priboj"], "Ei Niš": ["Elektronska industrija Niš", "Ei Niš"],
     "Obod": ["Obod Cetinje"], "KAP": ["Kombinat aluminijuma Podgorica", "KAP Podgorica"], "OHIS": ["OHIS Skopje", "ОХИС Скопје"]}
out = {}
for k, qs in Q.items():
    out[k] = []
    for q in qs:
        u = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({"q": q, "format": "json", "limit": 4, "extratags": 1})
        try: r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read())
        except Exception as e: r = []; print(k, q, "greška", e)
        for x in r: out[k].append([q, x["display_name"][:110], x["class"], x["type"], float(x["lat"]), float(x["lon"]), x.get("boundingbox")])
        time.sleep(1.5)
    print(k, len(out[k]), out[k][:2], flush=True)
json.dump(out, open("lokacije.json", "w"), ensure_ascii=False, indent=1)
