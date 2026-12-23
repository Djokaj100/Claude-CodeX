# ElevenLabs (eleven_v4, srpski, glas Adam): rečenice + imena brendova -> glas_st/adam/*.wav. Ključ dodaje proksi okruženja.
import json, os, ssl, subprocess, urllib.request, time
H = os.path.dirname(os.path.abspath(__file__)); OUT = f"{H}/glas_st/adam2"; os.makedirs(OUT, exist_ok=True)
VID = "pNInz6obpgDQGcFmaJgB"; CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
B = json.load(open(f"{H}/brendovi.json"))
# ćirilica: srpski model je tada izgovara prirodnije (bez engleskog naglaska na imenima)
IM = ["Пипистрел", "Фрук-тал", "Аргета", "Колектор", "Алпина", "Елан", "Лек", "Кокта", "Унион", "Токинг Том", "Акрапович", "Крка", "Адрија Мобил", "Лашко", "Горење", "Радéнска"]
IM[15] = "Раденска"
T = [("h1", "Само два милиона људи."), ("h2", "И направили су први одобрени електрични авион на свету!"),
     ("nije", "И то није све!"), ("naslov", "Направљено у Словенији!"), ("kraj", "Који бренд смо заборавили? Напиши у коментарима!")]
T += [(f"g{i:02d}", IM[i] + "!") for i in range(len(B))]
for k, t in T:
    if os.path.exists(f"{OUT}/{k}.wav"): continue
    body = {"text": t, "model_id": "eleven_v4", "language_code": "sr", "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "speed": 1.12}}
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VID}?output_format=mp3_44100_128", data=json.dumps(body).encode(),
                                headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    for i in range(4):
        try: a = urllib.request.urlopen(rq, context=CA, timeout=180).read(); break
        except Exception as e: print(k, e); time.sleep(5)
    open(f"{OUT}/{k}.mp3", "wb").write(a)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True); print(k, flush=True)
print("ok", len(T))
