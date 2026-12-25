import re, json, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read().decode("utf-8", "replace")
    except Exception as e: return ""
C = {"Beko": ["Beko (Belgrade)", "Beko building", "Beko Palace", "Beko factory (Belgrade)", "Buildings in Kosančićev venac", "Kosančićev venac"],
     "FAP": ["FAP", "FAP vehicles", "FAP trucks", "Fabrika automobila Priboj", "Trucks of Serbia", "FAP 1314", "FAP 2026", "Priboj"],
     "Obod": ["Obod", "Obod (Cetinje)", "Obod company", "Cetinje"],
     "KAP": ["KAP Podgorica", "Aluminium plant in Podgorica", "Kombinat aluminijuma Podgorica", "Aluminium smelters in Montenegro", "Industry in Montenegro"],
     "OHIS": ["OHIS", "OHIS Skopje", "Chemical plants in North Macedonia", "Industry in North Macedonia"]}
K = json.load(open("kand2.json"))
for k, cats in C.items():
    files = {}
    for c in cats:
        h = get("https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(c.replace(" ", "_"))); time.sleep(3)
        n0 = len(files)
        for m in re.finditer(r'href="/wiki/File:([^"#]+)"[^>]*>\s*<img[^>]*src="([^"]+)"', h):
            fn = urllib.parse.unquote(html.unescape(m.group(1))); th = html.unescape(m.group(2))
            if fn.lower().endswith((".jpg", ".jpeg", ".png")) and fn not in files: files[fn] = th
        sub = re.findall(r'href="/wiki/Category:([^"]+)"', h)
        print(k, c, len(h), len(files) - n0, [urllib.parse.unquote(s) for s in sub if any(w in urllib.parse.unquote(s) for w in ("FAP", "Beko", "Obod", "KAP", "OHIS", "lumin"))][:8], flush=True)
    K[k] = files
json.dump(K, open("kand2.json", "w"), ensure_ascii=False, indent=1)
