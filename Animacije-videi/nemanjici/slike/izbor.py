# Preuzimanje izabranih slika (1280 px) + Commons stranica fajla (autor, licenca)
import os, json, re, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
IZ = {"nemanja": [0, 9], "ras": [0], "hilandar": [5, 2, 1], "prvovencani": [0, 18], "uros1": [6], "milutin": [0, 12], "dragutin": [0], "velbuzd": [0, 5],
      "dusan": [19, 14], "uros5": [0], "marica": [1], "kosovo": [0, 1, 2], "despot": [0, 11, 18], "smederevo": [10, 17]}
K = json.load(open("kand.json")); OUT = {}; os.makedirs("foto", exist_ok=True)
def get(u):
    for i in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(20 * (i + 1))
        except Exception: time.sleep(10)
    return None
def txt(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
for k, idx in IZ.items():
    items = list(K[k].items()); OUT[k] = []
    for n, i in enumerate(idx):
        fn, th = items[i]; ext = ".png" if fn.lower().endswith(".png") else ".jpg"; path = f"foto/{k}_{n}{ext}"
        if not os.path.exists(path):
            data = get(re.sub(r"/(\d+)px-", "/1280px-", th.split("?")[0])) or get(th.split("?")[0]); time.sleep(3)
            if data: open(path, "wb").write(data)
        if not os.path.exists(path + ".html"):
            h = get("https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(fn)); open(path + ".html", "wb").write(h or b""); time.sleep(10)
        h = open(path + ".html", encoding="utf-8", errors="replace").read().replace("&#95;", "_")
        lic = re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h); m = re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        aut = txt(m.group(1)) if m else ""; aut = "" if ("mw-parser-output" in aut or "Unknown" in aut) else re.sub(r"\s*\(?talk\)?", "", aut)[:70]
        OUT[k].append({"f": path, "fn": fn, "lic": txt(lic[0]) if lic else ("javno vlasništvo" if "Public domain" in h else "?"), "aut": aut or "nepoznat autor"})
        print(k, n, fn[:45], "|", OUT[k][-1]["lic"], "|", OUT[k][-1]["aut"][:40], flush=True)
        json.dump(OUT, open("foto.json", "w"), ensure_ascii=False, indent=1)
