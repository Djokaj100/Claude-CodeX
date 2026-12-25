# Granice -> piksel koordinate satelitske podloge (z8) + boje (loze država) + srpski nazivi; satelit iseckan na pločice
import json, math, os
from shapely.geometry import shape, box, mapping
from shapely.ops import unary_union
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R0 = 20037508.342789244; Z8 = json.load(open("sat/z8.json")); Z9 = json.load(open("sat/z9.json"))
def px(lon, lat):
    x = lon * R0 / 180; y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R0 / math.pi
    return ((x - Z8["W"]) / Z8["res"], (Z8["N"] - y) / Z8["res"])
FOC = box(12.8, 34.6, 30.5, 48.6)
def lin(r):
    n, s = r["name"], r["start"]
    if r.get("patch"):
        return {"Rumania": "ro", "Hungary": "hu", "Yugoslavia": "yu", "Greece": "gr", "Bulgaria": "bg", "Serbia": "rs", "Montenegro": "me", "Albania": "al",
                "Austria-Hungary": "hb", "Austria": "hb", "Italy/Sardinia": "it", "Turkey (Ottoman Empire)": "os"}[n]
    if n in ("Ottoman Empire", "State of Turkey", "Turkey", "Türkiye"): return "os"
    if n in ("Austrian Empire", "Austria-Hungary", "Holy Roman Empire", "Kingdom of Slavonia", "Military Frontier", "Transylvania", "Galicia and Lodomeria", "Austria"): return "hb"
    if n == "Croatia": return "hb" if s < "1900" else "hr"
    if n == "Condominium of Bosnia and Herzegovina" or n == "Austro-Hungarian occupation of Bosnia": return "hb"
    if n == "Kingdom of Hungary": return "hb" if s < "1900" else "hu"
    if "Hungar" in n: return "hu"
    if n in ("Principality of Serbia", "Kingdom of Serbia", "Serbia", "Territory of the Military Commander in Serbia", "Serbia and Montenegro") or (n == "Yugoslavia" and s >= "1992-04-27"): return "rs"
    if n == "Voivodeship of Serbia and Banat of Temes": return "vo"
    if "Montenegro" in n: return "me"
    if "Yugoslavia" in n or "Serbs, Croats" in n or "Slovenes, Croats" in n: return "yu"
    if n in ("Kingdom of Greece", "Greece"): return "gr"
    if n == "Cretan State": return "kr"
    if "Bulgaria" in n: return "bg"
    if n == "Eastern Rumelia": return "er"
    if any(k in n for k in ("Wallachia", "Moldavia", "Romania", "Rumania", "Romanian")): return "ro"
    if "Albania" in n: return "al"
    if n == "Independent State of Croatia": return "ndh"
    if n == "Slovenia": return "si"
    if n == "Bosnia and Herzegovina": return "ba"
    if "Macedonia" in n: return "mk"
    if n == "Kosovo": return "xk"
    if n == "Moldova": return "md"
    if n == "Republic of Ragusa": return "du"
    if "Ionian" in n or n == "Septinsular Republic": return "jo"
    if "French" in n: return "fr"
    if any(k in n for k in ("Russia", "Soviet", "Ukrain")): return "ru"
    if any(k in n for k in ("German", "Bavaria", "Germany")): return "de"
    if any(k in n for k in ("Fiume", "Trieste", "Allied Military")): return "ft"
    return "xx"   # Italija, Češka, Poljska, Malta... (sivo, bez natpisa)
LAB = {"Ottoman Empire": "OSMANSKO CARSTVO", "State of Turkey": "TURSKA", "Turkey": "TURSKA", "Türkiye": "TURSKA", "Austrian Empire": "AUSTRIJSKO CARSTVO",
 "Holy Roman Empire": "SVETO RIMSKO CARSTVO", "Kingdom of Slavonia": "SLAVONIJA", "Military Frontier": "VOJNA KRAJINA", "Transylvania": "TRANSILVANIJA",
 "Austria-Hungary": "AUSTROUGARSKA", "Austria": "AUSTRIJA", "Principality of Serbia": "KNEŽEVINA SRBIJA", "Kingdom of Serbia": "KRALJEVINA SRBIJA", "Serbia": "SRBIJA",
 "Territory of the Military Commander in Serbia": "SRBIJA · NEMAČKA UPRAVA", "Serbia and Montenegro": "SRBIJA I CRNA GORA", "Voivodeship of Serbia and Banat of Temes": "VOJVODSTVO SRBIJA",
 "Prince-Bishopric of Montenegro": "CRNA GORA", "Principality of Montenegro": "KNEŽEVINA CRNA GORA", "Kingdom of Montenegro": "KRALJEVINA CRNA GORA", "Montenegro": "CRNA GORA",
 "Governorate of Montenegro": "CRNA GORA · ITALIJA", "Kingdom of Greece": "GRČKA", "Greece": "GRČKA", "Cretan State": "KRIT", "Tsardom of Bulgaria": "CARSTVO BUGARSKA",
 "Bulgaria": "BUGARSKA", "People's Republic of Bulgaria": "BUGARSKA", "Principality of Bulgaria": "KNEŽEVINA BUGARSKA", "Eastern Rumelia": "ISTOČNA RUMELIJA",
 "Principality of Wallachia": "VLAŠKA", "Principality of Moldavia": "MOLDAVIJA", "United Romanian Principalities": "RUMUNIJA", "Kingdom of Romania": "KRALJEVINA RUMUNIJA",
 "Romania": "RUMUNIJA", "Romanian People's Republic": "RUMUNIJA", "Socialist Republic of Romania": "RUMUNIJA", "Albania": "ALBANIJA", "Principality of Albania": "ALBANIJA",
 "Albanian Republic": "ALBANIJA", "Albanian Kingdom": "ALBANIJA", "Democratic Government of Albania": "ALBANIJA", "People's Republic of Albania": "ALBANIJA",
 "People's Socialist Republic of Albania": "ALBANIJA", "Italian protectorate of Albania": "ALBANIJA · ITALIJA", "German occupation of Albania": "ALBANIJA · NEMAČKA",
 "State of Slovenes, Croats and Serbs": "DRŽAVA SHS", "Kingdom of Serbs, Croats and Slovenes": "KRALJEVSTVO SHS", "Kingdom of Yugoslavia": "KRALJEVINA JUGOSLAVIJA",
 "Democratic Federal Yugoslavia": "JUGOSLAVIJA", "FPR of Yugoslavia": "FNR JUGOSLAVIJA", "SFR of Yugoslavia": "SFR JUGOSLAVIJA", "Independent State of Croatia": "NDH",
 "Slovenia": "SLOVENIJA", "Bosnia and Herzegovina": "BOSNA I HERCEGOVINA", "FYR Macedonia": "MAKEDONIJA", "North Macedonia": "SEVERNA MAKEDONIJA", "Kosovo": "KOSOVO*",
 "Moldova": "MOLDAVIJA", "Republic of Ragusa": "DUBROVNIK", "Septinsular Republic": "JONSKA REPUBLIKA", "United States of the Ionian Islands": "JONSKA OSTRVA",
 "British occupation of the Ionian Islands": "JONSKA OSTRVA", "French Empire": "FRANCUSKO CARSTVO", "French Republic (Empire)": "FRANCUSKO CARSTVO", "Russian Empire": "RUSKO CARSTVO",
 "Soviet Union": "SSSR", "Ukrainian SSR": "SSSR", "Ukraine": "UKRAJINA", "Free State of Fiume": "RIJEKA", "Free Territory of Trieste": "TRST", "Kingdom of Italy": "KRALJEVINA ITALIJA",
 "Italy": "ITALIJA", "German Reich": "NEMAČKA", "Germany": "NEMAČKA", "Kingdom of Bavaria": "BAVARSKA", "Hungary": "MAĐARSKA", "Hungarian Republic": "MAĐARSKA",
 "Hungarian People's Republic": "MAĐARSKA", "Galicia and Lodomeria": "GALICIJA"}
PLAB = {"ro": "RUMUNIJA", "hu": "MAĐARSKA", "yu": "JUGOSLAVIJA", "gr": "GRČKA", "bg": "BUGARSKA", "rs": "SRBIJA", "me": "CRNA GORA", "al": "ALBANIJA", "hb": "AUSTRIJA", "os": "TURSKA", "it": "ITALIJA"}
def label(r, L):
    n = r["name"]
    if r.get("patch"): return PLAB.get(L, "")
    if n == "Croatia": return "HRVATSKA"
    if n == "Austro-Hungarian occupation of Bosnia": return "BIH · AUSTROUGARSKA OKUPACIJA"
    if n == "Condominium of Bosnia and Herzegovina": return "BOSNA I HERCEGOVINA"
    if n == "Kingdom of Hungary": return "UGARSKA" if r["start"] < "1900" else "MAĐARSKA"
    if n == "Yugoslavia": return "SR JUGOSLAVIJA" if r["start"] >= "1992-04-27" else "JUGOSLAVIJA"
    return LAB.get(n, "")
def ring(c): return [[round(a, 1), round(b, 1)] for a, b in (px(*p) for p in c)]
OUT = []
ALL = json.load(open("geo.json")) + json.load(open("zakrpe.json"))
# kopno: stari zapisi prate obalu; noviji (posle 1940) često uključuju i more, pa se seku kopnom
NE = json.load(open("izvori/ne/land.geojson"))
LAND = unary_union([shape(f["geometry"]).buffer(0) for f in NE["features"] if shape(f["geometry"]).intersects(box(7, 32.5, 35.5, 51))]).intersection(box(7, 32.5, 35.5, 51)).buffer(0.003)
FOC2 = box(11.5, 39.2, 31.5, 46.4)
for r in ALL:
    r["geom"] = mapping(shape(r["geom"]).buffer(0).intersection(LAND).simplify(0.004, preserve_topology=True))
for r in ALL:
    if r["end"] != "9999" and r["end"] < "1800": continue
    g = shape(r["geom"]); L = lin(r); lb = label(r, L)
    polys = [g] if g.geom_type == "Polygon" else [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon"]
    rings = []
    for q in polys:
        if q.area < 0.0004: continue
        rings.append(ring(q.exterior.coords)); rings += [ring(h.coords) for h in q.interiors if len(h.coords) > 3]
    if not rings: continue
    f = g.intersection(FOC2)
    if f.is_empty or f.area < 0.25 * g.intersection(FOC).area: f = g.intersection(FOC)
    an = None; ar = 0
    if not f.is_empty:
        big = max([f] if f.geom_type == "Polygon" else [q for q in getattr(f, "geoms", []) if q.geom_type == "Polygon"], key=lambda q: q.area, default=None)
        if big is not None:
            # tačka natpisa: najdublja tačka (najdalje od ivice) na grubom uzorku
            from shapely.ops import polylabel
            pl = polylabel(big, tolerance=0.05); an = [round(v, 1) for v in px(pl.x, pl.y)]; ar = big.area
    s = r["start"]; e = r["end"]
    s = s + "-01-01" if len(s) == 4 else s + "-01" if len(s) == 7 else s
    e = "2100-01-01" if e == "9999" else (e + "-01-01" if len(e) == 4 else e + "-01" if len(e) == 7 else e)
    OUT.append({"id": str(r["id"]), "lvl": r["lvl"], "L": L, "lab": lb, "s": s, "e": e, "R": rings, "an": an, "ar": round(ar, 3), "p": 1 if r.get("patch") else 0})
# republike SFRJ (današnje granice) za tanke unutrašnje linije 1945-1991
REP = [o for o in OUT if o["L"] in ("si", "hr", "ba", "rs", "me", "mk", "xk") and o["e"] == "2100-01-01"]
os.makedirs("data", exist_ok=True)
json.dump({"F": OUT, "REP": [o["id"] for o in REP], "Z8": Z8, "Z9": Z9}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
print(len(OUT), os.path.getsize("data/granice.json") // 1024, "KB")
# pločice satelita
os.makedirs("data/sat", exist_ok=True)
for z, n in ((8, 2), (9, 4)):
    im = Image.open(f"sat/z{z}.jpg"); W, H = im.size; tw, th = math.ceil(W / n), math.ceil(H / n); T = []
    for j in range(n):
        for i in range(n):
            f = f"data/sat/z{z}_{i}_{j}.jpg"
            if not os.path.exists(f): im.crop((i * tw, j * th, min(W, (i + 1) * tw), min(H, (j + 1) * th))).save(f, quality=86)
            T.append({"f": f"z{z}_{i}_{j}.jpg", "x": i * tw, "y": j * th})
    json.dump(T, open(f"data/sat/z{z}.json", "w"))
print("pločice ok")
# osvojena/nova teritorija: deo zapisa koji ista loza nije imala dan ranije (za žuti blesak)
import datetime
SH = {o["id"]: None for o in OUT}
SRC = {str(r["id"]): r for r in ALL}
def dminus(d): return (datetime.date.fromisoformat(d) - datetime.timedelta(days=1)).isoformat()
alive = lambda o, d: o["s"] <= d < o["e"]
GEOM = {o["id"]: shape(SRC[o["id"]]["geom"]).buffer(0) for o in OUT}
for o in OUT:
    if o["L"] in ("xx", "de", "ru", "it") or o["s"] < "1800-06-02": continue
    d = dminus(o["s"]); before = unary_union([GEOM[q["id"]] for q in OUT if q["L"] == o["L"] and q["id"] != o["id"] and alive(q, d)] or [box(0, 0, 0, 0)])
    gain = GEOM[o["id"]].difference(before.buffer(0.02)).intersection(FOC)
    ps = [q for q in getattr(gain, "geoms", [gain]) if q.geom_type == "Polygon" and q.area > 0.03]
    if ps: o["G"] = [ring(q.exterior.coords) for q in ps]
json.dump({"F": OUT, "REP": [o["id"] for o in REP], "Z8": Z8, "Z9": Z9}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
print("bleskovi", sum(1 for o in OUT if "G" in o))
