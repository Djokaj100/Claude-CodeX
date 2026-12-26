# Kandidati slika sa Wikimedia Commons preko članaka Vikipedije (HTML, samo commons fajlovi)
import re, os, json, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read().decode("utf-8", "replace")
        except Exception as e:
            if getattr(e, "code", 0) == 404: return ""
            time.sleep(10 + 10 * i)
    return ""
C = json.load(open("dogadjaji.json")); out = json.load(open("kand.json")) if os.path.exists("kand.json") else {}
for k, srcs in C.items():
    if k in out: continue
    files = {}
    for s in srcs:
        lang, t = s.split(":", 1); u = f"https://{lang}.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
        h = get(u); time.sleep(2)
        for m in re.finditer(r'href="(?:https://[a-z]+\.wikipedia\.org)?/wiki/(?:File|Datoteka|Датотека|Slika|Податотека):([^"#]+)"[^>]*>\s*<img[^>]*src="([^"]+)"', h):
            fn = urllib.parse.unquote(html.unescape(m.group(1))); th = html.unescape(m.group(2))
            if th.startswith("//"): th = "https:" + th
            if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) and "wikimedia.org/wikipedia/commons" in th and fn not in files and not re.search(r"(?i)flag|coat|map|karta|locator|svg|icon|logo|seal|grb|zastava", fn): files[fn] = th
    out[k] = files; print(k, len(files), flush=True); json.dump(out, open("kand.json", "w"), ensure_ascii=False, indent=1)
