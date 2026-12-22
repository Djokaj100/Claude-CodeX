# Naracija (sr-RS Nicholas) za svaki deo + vreme svake reči (za titlove). Tekst je latinica, glasu ide ćirilica.
import asyncio, json, os, ssl, subprocess, re, edge_tts, edge_tts.communicate as _c
_c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas"); os.makedirs(OUT, exist_ok=True)
PX = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
DG = [("Lj", "Љ"), ("LJ", "Љ"), ("lj", "љ"), ("Nj", "Њ"), ("NJ", "Њ"), ("nj", "њ"), ("Dž", "Џ"), ("DŽ", "Џ"), ("dž", "џ")]
L = dict(zip("ABVGDĐEŽZIJKLMNOPRSTĆUFHCČŠabvgdđežzijklmnoprstćufhcčš", "АБВГДЂЕЖЗИЈКЛМНОПРСТЋУФХЦЧШабвгдђежзијклмнопрстћуфхцчш"))
L.update({"W": "В", "w": "в", "Q": "К", "q": "к", "X": "Кс", "x": "кс", "Y": "Ј", "y": "ј"})
def cir(s):
    for a, b in DG: s = s.replace(a, b)
    return "".join(L.get(ch, ch) for ch in s)
d = json.load(open(os.path.join(H, "sadrzaj.json")))
P = [("intro", d["intro"])]
for z in d["zemlje"]:
    P.append((f"z_{z['id']}", z["intro"]))
    for i, b in enumerate(z["brendovi"]): P.append((f"b_{z['id']}_{i}", b["tekst"]))
P.append(("outro", d["outro"]))
async def one(k, t):
    if os.path.exists(f"{OUT}/{k}.json"): return
    c = edge_tts.Communicate(cir(t), "sr-RS-NicholasNeural", rate="+6%", proxy=PX, boundary="WordBoundary")
    audio = bytearray(); words = []
    async for ch in c.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": words.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
    open(f"{OUT}/{k}.mp3", "wb").write(audio)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
    toks = t.split()
    json.dump({"text": t, "tokens": toks, "words": words}, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False)
async def main():
    for k, t in P: await one(k, t)
asyncio.run(main()); print("ok", len(P))
