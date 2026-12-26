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
    if n in ("Revolutionary Serbia", "Serbian Uprising", "Principality of Serbia", "Kingdom of Serbia", "Serbia", "Territory of the Military Commander in Serbia", "Serbia and Montenegro") or (n == "Yugoslavia" and s >= "1992-04-27"): return "rs"
    if n == "Voivodeship of Serbia and Banat of Temes": return "vo"
    if "Montenegro" in n: return "me"
    if "Yugoslavia" in n or "Serbs, Croats" in n or "Slovenes, Croats" in n: return "yu"
    if n in ("Kingdom of Greece", "Greece", "Greek Revolution"): return "gr"
    if n == "Cretan State": return "kr"
    if "Bulgaria" in n: return "bg"
    if n == "Eastern Rumelia": return "er"
    if any(k in n for k in ("Wallachia", "Moldavia", "Romania", "Rumania", "Romanian")): return "ro"
    if "Albania" in n: return "al"
    if "Czech" in n: return "cz"
    if "Poland" in n or "Polish" in n: return "pl"
    if "Slovak" in n: return "sk"
    if n == "Italian Islands of the Aegean": return "it"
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
LAB = {"Revolutionary Serbia": "USTANIČKA SRBIJA", "Serbian Uprising": "USTANAK", "Greek Revolution": "GRČKA · USTANAK", "Ottoman Empire": "OSMANSKO CARSTVO", "State of Turkey": "TURSKA", "Turkey": "TURSKA", "Türkiye": "TURSKA", "Austrian Empire": "AUSTRIJSKO CARSTVO",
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
    if "Czechoslovak" in n: return "ČEHOSLOVAČKA"
    if "Czech" in n: return "ČEŠKA"
    if L == "pl": return "POLJSKA"
    if L == "sk": return "SLOVAČKA"
    if n == "Italian Islands of the Aegean": return "DODEKANEZ · ITALIJA"
    if n == "Moldavian Democratic Republic": return "MOLDAVSKA REPUBLIKA"
    if n == "German occupation of Montenegro": return "CRNA GORA · NEMAČKA"
    if n == "Russian Republic": return "RUSIJA"
    if n == "Russian Soviet Federative Socialist Republic": return "SOVJETSKA RUSIJA"
    if L == "de" and not LAB.get(n): return "NEMAČKA · OKUPACIJA" if r["start"] >= "1941" else "NEMAČKA"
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
from shapely.geometry import Polygon as _P, Point
_byid = {str(r["id"]): r for r in ALL}
P33 = shape(_byid["2952970"]["geom"]).buffer(0)
PASA = P33.intersection(_P([(19.2, 45.3), (22.4, 45.3), (22.3, 44.55), (21.95, 44.15), (21.55, 43.95), (21.25, 43.8), (20.75, 43.68), (20.3, 43.7), (19.95, 43.72), (19.7, 43.85), (19.55, 44.1), (19.4, 44.4), (19.3, 44.75), (19.2, 45.0)])).buffer(0)
TAK = PASA.intersection(Point(20.42, 43.97).buffer(0.32)).buffer(0)
GR32 = shape(_byid["2923268"]["geom"]).buffer(0)
def _add(i, name, geom, s, e, lvl=3, anp=None): ALL.append({"id": i, "name": name, "geom": mapping(geom), "start": s, "end": e, "lvl": lvl, **({"anp": anp} if anp else {})})
ORA = PASA.intersection(Point(20.58, 44.3).buffer(0.3)).buffer(0); SUM = PASA.intersection(Point(20.65, 44.2).buffer(0.78)).buffer(0)
TAKM = PASA.intersection(Point(20.42, 43.97).buffer(0.75)).buffer(0)
_add("rv0", "Serbian Uprising", ORA, "1804-02-15", "1804-08-01", anp=(20.45, 44.5)); _add("rv0b", "Revolutionary Serbia", SUM, "1804-08-01", "1805-08-01")
_add("rv1", "Revolutionary Serbia", PASA, "1805-08-01", "1807-01-01"); _add("rv2", "Revolutionary Serbia", P33, "1807-01-01", "1813-10-01")
_add("rv3t", "Serbian Uprising", TAK, "1815-04-23", "1815-05-08", anp=(20.3, 44.17)); _add("rv3m", "Serbian Uprising", TAKM, "1815-05-08", "1815-05-25")
_add("rv3u", "Revolutionary Serbia", PASA, "1815-05-25", "1817-11-06"); _add("rv3", "Principality of Serbia", PASA, "1817-11-06", "1833-01-01")
# grčki ustanak: kreće sa juga Peloponeza, širi se, Ibrahim-paša ga potiskuje, posle Navarina se vraća
PEL = GR32.intersection(_P([(20.9, 38.0), (21.6, 38.36), (22.9, 38.12), (23.25, 37.95), (23.7, 37.3), (23.7, 36.2), (20.9, 36.2)])).buffer(0)
GS1 = GR32.intersection(Point(22.25, 37.0).buffer(0.5)).buffer(0)
GSM = GR32.intersection(unary_union([Point(22.8, 37.6).buffer(0.42), Point(23.45, 37.3).buffer(0.3)])).buffer(0)
_add("gr01", "Greek Revolution", GS1, "1821-03-25", "1821-04-20", anp=(22.2, 37.15)); _add("gr02", "Greek Revolution", PEL, "1821-04-20", "1821-12-01")
_add("gr03", "Greek Revolution", GR32, "1821-12-01", "1826-04-20"); _add("gr04", "Greek Revolution", GSM, "1826-04-20", "1828-10-01", anp=(22.85, 37.7))
_add("gr05", "Greek Revolution", PEL, "1828-10-01", "1829-09-01"); _add("gr06", "Greek Revolution", GR32, "1829-09-01", "1830-02-03")
_add("gr1", "Kingdom of Greece", GR32, "1830-02-03", "1832-05-07")
_k = _byid["2692863"]; _s = _byid["2692860"]; _s["geom"] = mapping(unary_union([shape(_s["geom"]).buffer(0), shape(_k["geom"]).buffer(0)]).buffer(0.002).buffer(-0.002)); ALL.remove(_k)
_byid["2692989"]["start"] = "2006-06-03"
for _i, _k, _v in (("2746681", "start", "1913-05-30"), ("2692716", "end", "1913-05-30"), ("2692585", "start", "1913-05-30"), ("2692556", "end", "1913-05-30"),
                   ("2747831", "end", "1941-04-18"), ("2692357", "start", "1941-04-18")): _byid[_i][_k] = _v
BALK = _P([(13.0, 46.4), (12.9, 47.6), (13.6, 48.6), (16.0, 49.4), (18.8, 49.7), (22.9, 49.8), (26.6, 49.9), (29.0, 50.2), (32.6, 50.2), (34.3, 48.6), (34.3, 46.0),
  (33.2, 45.3), (31.0, 45.0), (30.6, 41.6), (30.9, 39.0), (29.8, 35.6), (29.0, 33.0), (19.4, 33.0), (18.9, 39.3), (19.0, 40.6), (17.9, 41.9), (16.2, 42.9), (14.6, 43.9), (12.9, 45.3), (13.35, 45.75)])
# 1913: okupacione zone izmedju mira u Londonu (30. 5.) i Bukurešta (10. 8.)
_G = lambda i: shape(_byid[i]["geom"]).buffer(0)
SDK = _P([(23.0, 41.45), (23.3, 41.55), (24.2, 41.55), (24.9, 41.4), (24.75, 40.85), (24.0, 40.7), (23.4, 40.6), (22.9, 40.8)])
ENM = _P([(19.0, 46.0), (28.1, 46.0), (28.1, 41.62), (26.04, 40.72), (19.0, 38.0)])
_bgz = (_G("2746682").union(_G("2849728")).intersection(ENM)).difference(unary_union([_G(i) for i in ("2746681", "2739656", "2807008", "2692585", "2742283")])).union(_G("2692585").intersection(SDK)).buffer(0.003).buffer(-0.003)
_add("bz13", "Tsardom of Bulgaria", _bgz.union(_G("2742283")), "1913-05-30", "1913-08-10", 2)
_add("gz13", "Kingdom of Greece", _G("2692585").difference(SDK), "1913-05-30", "1913-08-10", 2)
_byid["2692585"]["start"] = "1913-08-10"; _byid["2742283"]["end"] = "1913-05-30"
_add("oz13", "Ottoman Empire", _G("2849728").difference(ENM), "1913-05-30", "1913-08-10", 2); _byid["2849728"]["start"] = "1913-08-10"
# Besarabija uz Rumuniju od 9. 4. 1918
_bes = _G("2693464").intersection(box(26.6, 45.2, 30.6, 48.6)).difference(_G("2693260")).buffer(0)
_add("bs18", "Kingdom of Romania", _G("2693260").union(_bes), "1918-04-09", _byid["2693464"]["start"] if len(_byid["2693464"]["start"]) == 10 else "1919-01-01", 2)
_add("da00", "Austrian Empire", _G("2832296").intersection(box(13.0, 41.9, 19.6, 46.6)), "1800-01-01", "1805-12-26", 2)
_add("md18", "Moldavian Democratic Republic", _bes, "1918-01-24", "1918-04-09", 2)
def fk(L, lb, s):
    if L == "os": return "tr"
    if L == "hb": return "at" if lb == "AUSTRIJA" and s >= "1918-11" else "hbk"
    if L == "rs": return "srj" if lb in ("SR JUGOSLAVIJA", "SRBIJA I CRNA GORA") else ("rs" if s >= "2006" else "rs0")
    if L == "vo": return "rs0"
    if L == "me": return "me" if s >= "2006" else ("me0" if s < "1878" else "me1")
    if L == "yu": return "yu2" if s >= "1944-10" else "yu1"
    if L == "ro": return "wal" if lb == "VLAŠKA" else ("mol" if lb == "MOLDAVIJA" else "ro")
    if L == "ru": return "su" if lb in ("SSSR", "SOVJETSKA RUSIJA") else ("ua" if lb == "UKRAJINA" else "ru")
    if L == "ft": return "fiu" if lb == "RIJEKA" else "tst"
    if L in ("xx", "it"): return "it" if "ITALIJA" in lb or L == "it" else None
    if L == "de": return None
    return {"gr": "gr", "kr": "kr", "bg": "bg", "er": "er", "al": "al", "ndh": "ndh", "hr": "hr", "si": "si", "ba": "ba", "mk": "mk", "md": "md", "du": "du", "jo": "jo", "fr": "fr", "hu": "hu", "cz": "cz", "pl": "pl", "sk": "sk"}.get(L)
for r in ALL:
    r["geom"] = mapping(shape(r["geom"]).buffer(0).intersection(LAND).simplify(0.004, preserve_topology=True))
# preklapanja: kad dve razne države u isto vreme drže istu zemlju, noviji zapis ima prednost (stariji se seče na vremenske delove)
def _d(x): x = str(x); return "2100-01-01" if x == "9999" else (x + "-01-01" if len(x) == 4 else x + "-01" if len(x) == 7 else x)
for r in ALL: r["_s"], r["_e"] = _d(r["start"]), _d(r["end"]); r["_L"] = (lin(r), fk(lin(r), label(r, lin(r)), r["_s"])); r["_g"] = shape(r["geom"]); r["_b"] = r["_g"].bounds
NOVI, nrep = [], 0
ch = True
while ch:
    ch = False; ALL.sort(key=lambda r: r["_s"])
    for i, A in enumerate(ALL):
        if A["_e"] < "1800" or A["_g"].is_empty: continue
        for B in ALL[i + 1:]:
            if B["_s"] >= A["_e"]: break
            if B["_L"] == A["_L"] or B["_e"] <= A["_s"] or B["_g"].is_empty: continue
            a, b = A["_b"], B["_b"]
            if a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1]: continue
            x = A["_g"].intersection(B["_g"])
            if x.area < 0.01: continue
            if B["_s"] == A["_s"] and A["_g"].area < B["_g"].area: A, B = B, A   # isti početak: manja (nova) država pobeđuje
            s0, e0 = B["_s"], min(A["_e"], B["_e"]); g2 = A["_g"].difference(B["_g"]).buffer(0)
            parts = [(A["_s"], s0, A["_g"]), (s0, e0, g2)] + ([(e0, A["_e"], A["_g"])] if e0 < A["_e"] else [])
            ALL.remove(A); nrep += 1
            for k, (ps, pe, pg) in enumerate(parts):
                if pe <= ps or pg.is_empty: continue
                NOVI.append(1); n = dict(A); n.update(id=f"{A['id']}" if k == 0 else f"{A['id']}~{len(NOVI)}", start=ps, end=pe, _s=ps, _e=pe, _g=pg, _b=pg.bounds, geom=mapping(pg)); ALL.append(n)
            ch = True; break
        if ch: break
print("preklapanja rešena:", nrep)
for r in ALL: [r.pop(k) for k in ("_s", "_e", "_L", "_g", "_b")]
# rupe: kopno bez ijedne države -> prethodna država ostaje dok je sledeća ne preuzme (ako prethodne nema, sledeća)
from shapely.prepared import prep as _prep
CORE = LAND.intersection(BALK.buffer(-0.25)).buffer(0)
def _drawn(r): L = lin(r); return fk(L, label(r, L), _d(r["start"])) is not None or L == "de"
RA = [r for r in ALL if _d(r["end"]) >= "1800-01-01"]; RR = [r for r in RA if _drawn(r)]
for r in RA: r["_s"], r["_e"] = _d(r["start"]), _d(r["end"]); r["_g"] = shape(r["geom"]).buffer(0); r["_p"] = _prep(r["_g"]); r["_b"] = r["_g"].bounds
DTS = sorted({"1800-01-01"} | {x for r in RR for x in (r["_s"], r["_e"]) if "1800-01-01" <= x < "2026-01-01"})
FILL = 0
for a, b in zip(DTS, DTS[1:] + ["2100-01-01"]):
    act = unary_union([r["_g"] for r in RA if r["_s"] <= a < r["_e"]])
    hole = CORE.difference(act.buffer(0.01))
    for h in getattr(hole, "geoms", [hole]):
        if h.geom_type != "Polygon" or h.area < 0.004: continue
        pt = h.representative_point(); hb = h.bounds
        cov = lambda r: r["_b"][0] <= pt.x <= r["_b"][2] and r["_b"][1] <= pt.y <= r["_b"][3] and r["_p"].contains(pt)
        src = max((r for r in RR if r["_e"] <= a and cov(r)), key=lambda r: r["_e"], default=None) or min((r for r in RR if r["_s"] > a and cov(r)), key=lambda r: r["_s"], default=None)
        if src is None: continue
        g = h.buffer(0.011).difference(act).intersection(LAND).buffer(0)
        if g.is_empty: continue
        nm = "German occupation of Montenegro" if src["name"] == "Governorate of Montenegro" and a >= "1943-09-08" else src["name"]
        FILL += 1; ALL.append({"id": f"{src['id']}+{FILL}", "name": nm, "geom": mapping(g), "start": a, "end": b, "lvl": src.get("lvl", 3), **({"patch": 1} if src.get("patch") else {})})
print("rupe popunjene:", FILL)
for r in RA: [r.pop(k) for k in ("_s", "_e", "_g", "_p", "_b")]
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
            pl = polylabel(big, tolerance=0.05); an = [round(v, 1) for v in px(*(r["anp"] if r.get("anp") else (pl.x, pl.y)))]; ar = big.area
            gq = [q for q in ([gm] if gm.geom_type == "Polygon" else getattr(gm, "geoms", [])) if q.geom_type == "Polygon" and q.area >= 0.0004]
            bx = unary_union(gq).bounds if gq else big.bounds; p0, p1 = px(bx[0], bx[3]), px(bx[2], bx[1]); fb = [round(p0[0], 1), round(p0[1], 1), round(p1[0], 1), round(p1[1], 1)]
    s = r["start"]; e = r["end"]
    s = s + "-01-01" if len(s) == 4 else s + "-01" if len(s) == 7 else s
    e = "2100-01-01" if e == "9999" else (e + "-01-01" if len(e) == 4 else e + "-01" if len(e) == 7 else e)
    if L == "fr" and "1809-10-14" <= s < "1814-05-01": lb = "ILIRSKE PROVINCIJE · FRANCUSKA"
    if lb.startswith("ILIRSKE") and an: an = [round(v, 1) for v in px(15.7, 45.0)]
    OUT.append({"id": str(r["id"]), "lvl": r["lvl"], "L": L, "lab": lb, "s": s, "e": e, "R": rings, "an": an, "ar": round(ar, 3), "p": 1 if r.get("patch") else 0, "fk": fk(L, lb, s), "fb": fb,
                "gl": "HABZBURŠKA MONARHIJA" if L == "hb" and s < "1804-08-11" else lb})
# republike SFRJ (današnje granice) za tanke unutrašnje linije 1945-1991
REP = [o for o in OUT if o["L"] in ("si", "hr", "ba", "rs", "me", "mk", "xk") and o["e"] == "2100-01-01"]
os.makedirs("data", exist_ok=True)
json.dump({"BALK": [list(p) for p in BALK.exterior.coords], "F": OUT, "REP": [o["id"] for o in REP], "Z8": Z8, "Z9": Z9}, open("data/granice.json", "w"), separators=(",", ":"), ensure_ascii=False)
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
