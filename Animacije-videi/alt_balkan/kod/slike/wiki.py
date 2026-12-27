# glavne slike iz članaka en.wikipedia (og:image) -> foto/<k>_0.jpg + Commons stranica fajla (autor, licenca) -> foto.json
import os, re, json, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "GeoBalkanMapVideo/1.0 (hobby map video; python-urllib)"}
A = {"dusan": "Stefan_Dušan", "ajasofija": "Hagia_Sophia", "galipolje": "Gallipoli", "timur": "Timur", "bajazit": "Bayezid_I", "novobrdo": "Novo_Brdo_Fortress", "leonardo": "Leonardo_da_Vinci", "korvin": "Matthias_Corvinus", "mohac": "Battle_of_Mohács", "kolumbo": "Christopher_Columbus", "dubrovnik": "Republic_of_Ragusa", "karta1500": "Juan_de_la_Cosa_map", "petar": "Peter_the_Great", "napoleon": "Napoleon", "povlacenje": "French_invasion_of_Russia", "sarajevo": "Assassination_of_Archduke_Franz_Ferdinand", "istanbul": "Istanbul", "becka": "Battle_of_Vienna", "kosovo": "Battle_of_Kosovo", "pad": "Fall_of_Constantinople", "lepant": "Battle_of_Lepanto", "kroasan": "Croissant", "orijent": "Orient_Express", "gagarin": "Yuri_Gagarin"}
def get(u, tries=6):
    for i in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            print("  http", e.code, flush=True); time.sleep(30 * (i + 1))
        except Exception as e: print("  err", e, flush=True); time.sleep(5)
    return None
def txt(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
os.makedirs("foto", exist_ok=True); OUT = json.load(open("foto.json")) if os.path.exists("foto.json") else {}
for k, art in A.items():
    if k in OUT: continue
    h = get("https://en.wikipedia.org/wiki/" + urllib.parse.quote(art)); time.sleep(5)
    if not h: print(k, "nema članka"); continue
    h = h.decode("utf-8", "replace"); m = re.search(r'<meta property="og:image" content="([^"]+)"', h)
    if not m: print(k, "nema slike"); continue
    url = html.unescape(m.group(1)).split("?")[0]; fn = urllib.parse.unquote(url.split("/")[-1]); fn = re.sub(r"^\d+px-", "", fn)
    if "/thumb/" in url: fn = urllib.parse.unquote(url.split("/thumb/")[1].split("/")[2])
    ext = ".png" if fn.lower().endswith(".png") else ".jpg"; path = f"foto/{k}_0{ext}"
    if not os.path.exists(path):
        d = get(url); time.sleep(5)
        if not d: print(k, "slika nije preuzeta", url); continue
        open(path, "wb").write(d)
    if "upload.wikimedia.org/wikipedia/en/" in url: lic, aut = "en.wikipedia (nije Commons)", ""
    else:
        fh = get("https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(fn)); time.sleep(5); fh = (fh or b"").decode("utf-8", "replace").replace("&#95;", "_")
        open(path + ".html", "w").write(fh)
        l_ = re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', fh); a_ = re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', fh, re.S)
        lic = txt(l_[0]) if l_ else ("Public domain" if "Public domain" in fh else "?"); aut = txt(a_.group(1))[:70] if a_ else ""
        if "mw-parser-output" in aut or "Unknown" in aut or "nknown" in aut: aut = ""
    OUT[k] = [{"f": path, "fn": fn, "lic": lic, "aut": aut or "nepoznat autor", "src": url}]
    print(k, fn[:50], "|", lic, "|", aut[:40], flush=True); json.dump(OUT, open("foto.json", "w"), ensure_ascii=False, indent=1)
print("gotovo")
