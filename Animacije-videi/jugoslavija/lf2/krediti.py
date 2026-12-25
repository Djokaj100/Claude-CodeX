# Autori i licence fotografija sa Commons stranica (sačuvan HTML) -> krediti.json + krediti.txt
import json, re, html as H
F = json.load(open("foto.json")); out = []
def txt(s): return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
for k, L in F.items():
    for q in L:
        try: h = open(q["f"] + ".html").read()
        except FileNotFoundError: h = ""
        h = h.replace("&#95;", "_")
        lic = re.findall(r'class="licensetpl_short"[^>]*>(.*?)</span>', h)
        m = re.search(r'id="fileinfotpl_aut"[^>]*>.*?</td>\s*<td[^>]*>(.*?)</td>', h, re.S)
        aut = txt(m.group(1)) if m else ""
        aut = "" if ("mw-parser-output" in aut or "Unknown author" in aut) else aut
        aut = re.sub(r"\s*\(?talk\)?|\s*Talk\b.*", "", aut).strip()[:70] or "nepoznat autor"
        l = txt(lic[0]) if lic else ("javno vlasništvo" if "Public domain" in h else "?")
        out.append({"fab": k, "fn": q["fn"], "aut": aut, "lic": l})
json.dump(out, open("krediti.json", "w"), ensure_ascii=False, indent=1)
open("krediti.txt", "w").write("\n".join(f'{o["fab"]}: "{o["fn"]}" – {o["aut"]}, {o["lic"]}, Wikimedia Commons' for o in out) + "\n")
print(open("krediti.txt").read())
