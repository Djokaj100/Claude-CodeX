# Preuzimanje izabranih slika (veće) + autor i licenca sa Commons stranice fajla
import os
import json, re, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
IZ = {"Iskra": [29, 33, 17], "Rog": [10, 4, 27], "Tomos": [19, 37, 42], "Torpedo": [32, 15], "Uljanik": [0, 10, 44], "Jugoplastika": [2, 1],
      "Borovo": [9, 0, 8], "TAS": [36, 47, 37], "Energoinvest": [5, 2], "Soko": [12, 13, 28], "Aluminij": [1, 0], "IMT": [8, 0, 11], "FAP": [1, 2, 6], "Ei Niš": [3, 4]}
K = json.load(open("kand2.json")); OUT = json.load(open("foto.json")) if os.path.exists("foto.json") else {}
import os
def get(u):
    for i in range(8):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(30 * (i + 1))
    raise SystemExit("429 stalno: " + u)
def txt(h): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
for k, idx in IZ.items():
    items = list(K[k].items())[:48]; OUT[k] = []
    for n, i in enumerate(idx):
        fn, th = items[i]; key = k.replace(" ", "")
        big = re.sub(r"/(\d+)px-", "/1280px-", th.split("?")[0])
        if os.path.exists(f"foto/{k.replace(' ', '')}_{n}.jpg") or os.path.exists(f"foto/{k.replace(' ', '')}_{n}.png"): data = None
        else:
          try: data = get(big)
          except Exception: data = get(th.split("?")[0])
          time.sleep(3)
        ext = ".png" if fn.lower().endswith(".png") else ".jpg"; path = f"foto/{key}_{n}{ext}"
        if data: open(path, "wb").write(data)
        if os.environ.get("META") and not os.path.exists(path + ".html"):
            h = get("https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(fn)).decode("utf-8", "replace"); open(path + ".html", "w").write(h); time.sleep(12)
        h = open(path + ".html").read() if os.path.exists(path + ".html") else ""
        lic = re.findall(r'class="licensetpl(?:_|&#95;)short"[^>]*>(.*?)</span>', h); m = re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        aut = txt(m.group(1))[:80] if m else ""
        OUT[k].append({"f": path, "fn": fn, "lic": txt(lic[0]) if lic else "?", "aut": aut}); print(k, n, fn[:40], "|", OUT[k][-1]["lic"], "|", aut[:40], flush=True)
    json.dump(OUT, open("foto.json", "w"), ensure_ascii=False, indent=1)
json.dump(OUT, open("foto.json", "w"), ensure_ascii=False, indent=1)
