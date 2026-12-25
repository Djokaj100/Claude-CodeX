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
    if n in ("Revolutionary Serbia", "Principality of Serbia", "Kingdom of Serbia", "Serbia", "Territory of the Military Commander in Serbia", "Serbia and Montenegro") or (n == "Yugoslavia" and s >= "1992-04-27"): return "rs"
    if n == "Voivodeship of Serbia and Banat of Temes": return "vo"
    if "Montenegro" in n: return "me"
    if "Yugoslavia" in n or "Serbs, Croats" in n or "Slovenes, Croats" in n: return "yu"
    if n in ("Kingdom of Greece", "Greece", "Greek Revolution"): return "gr"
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
LAB = {"Revolutionary Serbia": "USTANIČKA SRBIJA", "Greek Revolution": "GRČKA · USTANAK", "Ottoman Empire": "OSMANSKO CARSTVO", "State of Turkey": "TURSKA", "Turkey": "TURSKA", "Türkiye": "TURSKA", "Austrian Empire": "AUSTRIJSKO CARSTVO",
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
# --- dodati zapisi: ustanička Srbija, Kneževina pre 1833, grčki ustanak; Kosovo u sastavu Srbije ---
from shapely.geometry import Polygon as _P
_byid = {str(r["id"]): r for r in ALL}
P33 = shape(_byid["2952970"]["geom"]).buffer(0)
PASA = P33.intersection(_P([(18.8, 45.3), (21.75, 45.3), (21.75, 43.95), (21.25, 43.55), (20.0, 43.55), (19.35, 44.0), (18.8, 44.4)])).buffer(0)
GR32 = shape(_byid["2923268"]["geom"]).buffer(0)
def _add(i, name, geom, s, e, lvl=3): ALL.append({"id": i, "name": name, "geom": mapping(geom), "start": s, "end": e, "lvl": lvl})
_add("rv1", "Revolutionary Serbia", PASA, "1804-02-15", "1807-01-01"); _add("rv2", "Revolutionary Serbia", P33, "1807-01-01", "1813-10-01")
_add("rv3", "Principality of Serbia", PASA, "1815-04-23", "1833-01-01")
_add("gr0", "Greek Revolution", GR32, "1821-03-25", "1830-02-03"); _add("gr1", "Kingdom of Greece", GR32, "1830-02-03", "1832-05-07")
_k = _byid["2692863"]; _s = _byid["2692860"]; _s["geom"] = mapping(unary_union([shape(_s["geom"]).buffer(0), shape(_k["geom"]).buffer(0)]).buffer(0.002).buffer(-0.002)); ALL.remove(_k)
_byid["2692989"]["start"] = "2006-06-03"
for _i, _k, _v in (("2746681", "start", "1913-05-30"), ("2692716", "end", "1913-05-30"), ("2692585", "start", "1913-05-30"), ("2692556", "end", "1913-05-30"),
                   ("2747831", "end", "1941-04-18"), ("2692357", "start", "1941-04-18")): _byid[_i][_k] = _v
BALK = _P([(13.25, 46.6), (14.6, 46.42), (16.1, 46.86), (16.6, 47.5), (17.1, 48.05), (18.8, 48.1), (20.5, 48.55), (22.9, 48.65), (24.9, 48.2), (26.6, 48.5), (27.7, 48.45),
  (29.2, 47.5), (29.9, 46.6), (30.4, 45.9), (30.1, 45.0), (30.6, 41.6), (30.9, 39.0), (29.8, 35.6), (29.0, 33.0), (19.4, 33.0), (18.9, 39.3), (19.0, 40.6), (17.9, 41.9), (16.2, 42.9), (14.6, 43.9), (12.9, 45.3), (13.35, 45.75)])
def fk(L, lb, s):
    if L == "os": return "tr"
    if L == "hb": return "at" if lb == "AUSTRIJA" and s >= "1918-11" else "hbk"
    if L == "rs": return "srj" if lb in ("SR JUGOSLAVIJA", "SRBIJA I CRNA GORA") else ("rs" if s >= "2006" else "rs0")
    if L == "vo": return "rs0"
    if L == "me": return "me" if s >= "2006" else ("me0" if s < "1878" else "me1")
    if L == "yu": return "yu2" if s >= "1944-10" else "yu1"
    if L == "ro": return "wal" if lb == "VLAŠKA" else ("mol" if lb == "MOLDAVIJA" else "ro")
    if L == "ru": return "su" if lb == "SSSR" else ("ua" if lb == "UKRAJINA" else "ru")
    if L == "ft": return "fiu" if lb == "RIJEKA" else "tst"
    if L in ("xx", "it"): return "it" if "ITALIJA" in lb or L == "it" else None
    if L == "de": return None
    return {"gr": "gr", "kr": "kr", "bg": "bg", "er": "er", "al": "al", "ndh": "ndh", "hr": "hr", "si": "si", "ba": "ba", "mk": "mk", "md": "md", "du": "du", "jo": "jo", "fr": "fr"}.get(L)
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
    gm = g.intersection(BALK)
    f = gm.intersection(FOC2)
    if f.is_empty or f.area < 0.25 * gm.intersection(FOC).area: f = gm.intersection(FOC)
    an = None; ar = 0; fb = None
    if not f.is_empty:
        big = max([f] if f.geom_type == "Polygon" else [q for q in getattr(f, "geoms", []) if q.geom_type == "Polygon"], key=lambda q: q.area, default=None)
        if big is not None:
            # tačka natpisa: najdublja tačka (najdalje od ivice) na grubom uzorku
            from shapely.ops import polylabel
            pl = polylabel(big, tolerance=0.05); an = [round(v, 1) for v in px(pl.x, pl.y)]; ar = big.area
            bx = big.bounds; p0, p1 = px(bx[0], bx[3]), px(bx[2], bx[1]); fb = [round(p0[0], 1), round(p0[1], 1), round(p1[0], 1), round(p1[1], 1)]
    s = r["start"]; e = r["end"]
    s = s + "-01-01" if len(s) == 4 else s + "-01" if len(s) == 7 else s
    e = "2100-01-01" if e == "9999" else (e + "-01-01" if len(e) == 4 else e + "-01" if len(e) == 7 else e)
    OUT.append({"id": str(r["id"]), "lvl": r["lvl"], "L": L, "lab": lb, "s": s, "e": e, "R": rings, "an": an, "ar": round(ar, 3), "p": 1 if r.get("patch") else 0, "fk": fk(L, lb, s), "fb": fb,
                "gl": "HABZBURŠKA MONARHIJA" if L == "hb" and s < "1804-08-11" else lb})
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
# maska Balkana (meka ivica), z8 piksela / 4
from PIL import ImageDraw, ImageFilter
mk = Image.new("L", (Z8["w"] // 4, Z8["h"] // 4), 0); dm = ImageDraw.Draw(mk)
dm.polygon([tuple(v / 4 for v in px(*p)) for p in BALK.exterior.coords], fill=255)
mk = mk.filter(ImageFilter.GaussianBlur(9)); rgba = Image.new("RGBA", mk.size, (255, 255, 255, 0)); rgba.putalpha(mk); rgba.save("data/sat/maska.png")
print("maska ok")
