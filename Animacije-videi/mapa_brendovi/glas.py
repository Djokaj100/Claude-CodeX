# Upotreba: glas.py <folder zemlje>. Prirodni glas (Microsoft neural, sr-RS) preko edge-tts: uvod + imena brendova + kraj
import asyncio, json, os, sys, subprocess, ssl, edge_tts, edge_tts.communicate as _c
_c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")  # sertifikat proksija ovog servera
H = os.path.abspath(sys.argv[1]); OUT = os.path.join(H, "glas"); os.makedirs(OUT, exist_ok=True)
CFG = json.load(open(os.path.join(H, "config.json"))); VOICE = CFG["voice"]
B = json.load(open(os.path.join(H, "brendovi.json")))
T = [("g00", CFG["intro_say"])] + [(f"g{i + 1:02d}", b.get("say", b["name"]) + "!") for i, b in enumerate(B)]
async def one(k, t):
    mp3 = f"{OUT}/{k}.mp3"
    await edge_tts.Communicate(t, VOICE, rate="+12%", pitch="+2Hz", proxy=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")).save(mp3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
async def main():
    for k, t in T: await one(k, t)
asyncio.run(main()); print("ok", len(T))
