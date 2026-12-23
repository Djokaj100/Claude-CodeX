# Srpski glas za Slovenija short: Edge sr-RS-NicholasNeural (ćirilica), vremena reči, blaga obrada (toplina, kompresija)
import asyncio, json, os, ssl, subprocess, sys, edge_tts, edge_tts.communicate as _c
_c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas_sr"); PX = os.environ.get("HTTPS_PROXY")
sys.path.insert(0, os.path.join(H, "..", "balkan")); from glas import cir
B = json.load(open(os.path.join(H, "brendovi.json")))
T = [("h1", "U ovoj zemlji živi samo dva miliona ljudi.", "+4%"), ("h2", "Ali napravili su prvi sertifikovani električni avion na svetu.", "+6%"),
     ("nije", "I to nije sve!", "+6%"), ("naslov", "Napravljeno u Sloveniji!", "+6%"), ("kraj", "Koji brend smo zaboravili? Napiši u komentarima!", "+4%")]
T += [(f"g{i:02d}", b["name"] + "!", "+10%") for i, b in enumerate(B)]
FX = "highpass=f=75,equalizer=f=160:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2"
async def one(k, t, r):
    c = edge_tts.Communicate(cir(t), "sr-RS-NicholasNeural", rate=r, pitch="-3Hz", proxy=PX, boundary="WordBoundary"); a = bytearray(); w = []
    async for x in c.stream():
        if x["type"] == "audio": a += x["data"]
        elif x["type"] == "WordBoundary": w.append([x["offset"] / 1e7, (x["offset"] + x["duration"]) / 1e7, x["text"]])
    open(f"{OUT}/{k}.mp3", "wb").write(a)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-af", FX, "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
    json.dump(w, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False)
async def main():
    for k, t, r in T:
        if os.path.exists(f"{OUT}/{k}.json"): continue
        for i in range(4):
            try: await one(k, t, r); break
            except Exception as e: print(k, e); await asyncio.sleep(4)
asyncio.run(main()); print("ok", len(T))
