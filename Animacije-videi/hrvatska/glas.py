# Glas za hrvatski short: hook + imena + kraj (Edge, hr-HR-SreckoNeural), sa vremenima reči
import asyncio, json, os, ssl, subprocess, edge_tts, edge_tts.communicate as _c
_c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas"); os.makedirs(OUT, exist_ok=True)
B = json.load(open(os.path.join(H, "brendovi.json"))); PX = os.environ.get("HTTPS_PROXY")
T = [("hook", "Najbrži električni auto na svijetu napravljen je ovdje.", "+8%"), ("nije", "I to nije sve!", "+10%"),
     ("naslov", "Napravljeno u Hrvatskoj!", "+8%"), ("kraj", "Koji brend smo zaboravili? Napiši u komentarima!", "+8%")]
T += [(f"g{i:02d}", b.get("say", b["name"]) + "!", "+14%") for i, b in enumerate(B)]
async def one(k, t, r):
    c = edge_tts.Communicate(t, "hr-HR-SreckoNeural", rate=r, proxy=PX, boundary="WordBoundary"); a = bytearray(); w = []
    async for x in c.stream():
        if x["type"] == "audio": a += x["data"]
        elif x["type"] == "WordBoundary": w.append([x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7, x["text"]])
    open(f"{OUT}/{k}.mp3", "wb").write(a)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
    json.dump(w, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False)
async def main():
    for k, t, r in T:
        if not os.path.exists(f"{OUT}/{k}.json"): await one(k, t, r)
asyncio.run(main()); print("ok", len(T))
