# Kandidati slika: Commons kategorije i članci Vikipedije (HTML stranice, bez API-ja), polako
import re, os, json, ssl, time, html, urllib.request, urllib.parse
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), context=CA, timeout=40).read().decode("utf-8", "replace")
        except Exception as e:
            if getattr(e, "code", 0) == 404: return ""
            time.sleep(10 + 10 * i)
    return ""
C = {"Iskra": ["c:Iskra (company)", "c:Iskra telephones", "w:sl:Iskra (podjetje)", "w:en:Iskra (company)"],
     "Rog": ["c:Rog (company)", "c:Rog bicycles", "c:Tovarna Rog", "c:Rog Pony", "w:sl:Rog (podjetje)"],
     "Tomos": ["c:Tomos mopeds", "c:Tomos Automatic", "w:en:Tomos"],
     "Torpedo": ["c:Torpedo factory in Rijeka", "c:Torpedo launching station (Rijeka)", "c:Whitehead torpedoes", "w:en:Torpedo (Rijeka)", "w:hr:Torpedo (tvornica)"],
     "Uljanik": ["c:Uljanik", "c:Uljanik shipyard", "w:en:Uljanik"],
     "Jugoplastika": ["c:Jugoplastika", "c:KK Split", "w:en:Jugoplastika", "w:hr:Jugoplastika"],
     "Borovo": ["c:Borovo (company)", "c:Borovo", "w:en:Borovo (company)", "w:hr:Borovo (tvrtka)"],
     "TAS": ["c:TAS (company)", "c:Volkswagen Golf I", "w:en:Tvornica Automobila Sarajevo"],
     "Energoinvest": ["c:Energoinvest", "w:en:Energoinvest", "w:bs:Energoinvest"],
     "Soko": ["c:Soko G-2 Galeb", "c:Soko J-22 Orao", "c:Soko G-4 Super Galeb", "w:en:SOKO"],
     "Aluminij": ["c:Aluminij Mostar", "w:en:Aluminij", "w:hr:Aluminij (tvrtka)"],
     "IMT": ["c:IMT tractors", "c:IMT 539", "c:Industrija Mašina i Traktora", "w:en:Industrija Mašina i Traktora", "w:sr:Индустрија машина и трактора"],
     "Beko": ["c:Beko building", "c:Beko (Belgrade)", "w:sr:Беко (предузеће)", "w:sh:Beko"],
     "FAP": ["c:FAP trucks", "c:FAP (company)", "w:en:FAP (company)", "w:sr:Фабрика аутомобила Прибој"],
     "Ei Niš": ["c:Elektronska Industrija Niš", "c:Ei Niš", "w:en:Elektronska Industrija Niš", "w:sr:Електронска индустрија Ниш"],
     "Obod": ["c:Obod (company)", "c:Obod Cetinje", "w:sh:Obod (Cetinje)", "w:sr:Обод (предузеће)"],
     "KAP": ["c:Kombinat Aluminijuma Podgorica", "c:Podgorica Aluminium Plant", "w:en:Podgorica Aluminium Plant", "w:sr:Комбинат алуминијума Подгорица"],
     "OHIS": ["c:OHIS", "w:en:OHIS", "w:mk:ОХИС"]}
out = json.load(open("kand2.json")) if os.path.exists("kand2.json") else {}
for k, srcs in C.items():
    if k in out: continue
    files = {}
    for s in srcs:
        if s.startswith("c:"): u = "https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(s[2:].replace(" ", "_"))
        else: _, lang, t = s.split(":", 2); u = f"https://{lang}.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_"))
        h = get(u); time.sleep(3)
        for m in re.finditer(r'href="(?:https://[a-z]+\.wikipedia\.org)?/wiki/(?:File|Datoteka|Датотека|Slika|Податотека):([^"#]+)"[^>]*>\s*<img[^>]*src="([^"]+)"', h):
            fn = urllib.parse.unquote(html.unescape(m.group(1))); th = html.unescape(m.group(2))
            if th.startswith("//"): th = "https:" + th
            if fn.lower().endswith((".jpg", ".jpeg", ".png", ".webp")) and "wikimedia.org/wikipedia/commons" in th and fn not in files: files[fn] = th
    out[k] = files; print(k, len(files), flush=True); json.dump(out, open("kand2.json", "w"), ensure_ascii=False, indent=1)
