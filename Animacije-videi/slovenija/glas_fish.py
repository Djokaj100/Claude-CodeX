# Fish Audio (model s2.1-pro-free, glas "Srpski muški glas"): sve rečenice + imena -> glas_st/fish/*.wav. Ključ dodaje proksi okruženja.
import json, os, ssl, subprocess, urllib.request, time
H = os.path.dirname(os.path.abspath(__file__)); OUT = f"{H}/glas_st/fish"; os.makedirs(OUT, exist_ok=True)
VOICE = "19468ccce84c4969b21ba097e849f228"; CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
B = json.load(open(f"{H}/brendovi.json"))
T = [("h1", "U ovoj zemlji živi samo dva miliona ljudi."), ("h2", "Ali napravili su prvi sertifikovani električni avion na svetu."),
     ("nije", "I to nije sve!"), ("naslov", "Napravljeno u Sloveniji!"), ("kraj", "Koji brend smo zaboravili? Napiši u komentarima!")]
T += [(f"g{i:02d}", b["name"] + "!") for i, b in enumerate(B)]
for k, t in T:
    if os.path.exists(f"{OUT}/{k}.wav"): continue
    rq = urllib.request.Request("https://api.fish.audio/v1/tts", data=json.dumps({"text": t, "reference_id": VOICE, "format": "mp3"}).encode(),
                                headers={"Authorization": "Bearer dummy", "Content-Type": "application/json", "model": "s2.1-pro-free"})
    for i in range(4):
        try: a = urllib.request.urlopen(rq, context=CA, timeout=180).read(); break
        except Exception as e: print(k, e); time.sleep(5)
    open(f"{OUT}/{k}.mp3", "wb").write(a)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-ar", "24000", "-ac", "1", f"{OUT}/{k}.wav"], check=True); print(k, flush=True)
print("ok", len(T))
