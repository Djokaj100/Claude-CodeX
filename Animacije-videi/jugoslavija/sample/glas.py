import json, os, ssl, subprocess, sys, base64, re, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas"); os.makedirs(OUT, exist_ok=True)
CA = "/root/.ccr/ca-bundle.crt"; VOICE = "pNInz6obpgDQGcFmaJgB"
sys.path.insert(0, os.path.dirname(H))
def wav(src, k):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
FIX = {"IMT": "И-Ем-Те", "TAS": "Тас", "FAP": "Фап", "FAP-om": "Фапом", "OHIS": "Охис", "KAP": "Кап", "Ei": "Еи", "539": "петсто тридесет девет", "Volkswagen": "Фолксваген", "A-Pe-En": "А-Пе-Ен", "Vajthed": "Вајтхед", "Unisa": "Униса", "Electro": "Електро", "Hisense": "Хајсенс", "BMW": "Бе-ем-ве", "SCX": "Ес-це-икс", "Eleven": "Илевен", "Nordeus": "Нордеус", "Štada": "Штада", "Bartl": "Бартл", "Hercegovina": "Хе́рцеговина", "Hercegovini": "Хе́рцеговини", "Požarevca": "По́жаревца", "mineralna": "ми́нерална", "Zastava": "За́става", "Kragujevcu": "Кра́гујевцу"}
def srcir(t):
    from glas import cir
    out = []
    for w in t.split():
        core = re.sub(r"[^\w]", "", w)
        out.append(w.replace(core, FIX[core]) if core in FIX else cir(w))
    return " ".join(out)
def eleven(k, t):
    V3 = k in ("k1",); t = t if V3 else srcir(t)
    # ključ dodaje proksi okruženja (network secret); ovde se šalje samo zamena
    body = json.dumps({"text": t, "model_id": "eleven_v3" if V3 else "eleven_v4", "language_code": "sr",
                       "voice_settings": {"stability": 0.6, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, "speed": 1.06}}).encode()
    body = json.dumps({k2: v for k2, v in json.loads(body).items() if v is not None}).encode()
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128", data=body,
                                headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(rq, context=ssl.create_default_context(cafile=CA), timeout=180).read())
    open(f"{OUT}/{k}.mp3", "wb").write(base64.b64decode(r["audio_base64"])); wav(f"{OUT}/{k}.mp3", k)
    al = r.get("normalized_alignment") or r["alignment"]; ch, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    words = []; cur = None
    for c, a, b in zip(ch, st, en):
        if c.isspace():
            if cur: words.append(cur); cur = None
        elif re.match(r"[\w\d]", c):
            cur = [cur[0], b, cur[2] + c] if cur else [a, b, c]
        elif cur: cur[1] = b
    if cur: words.append(cur)
    return words
P = json.load(open(os.path.join(H, "tekst.json")))
for k, t in P:
    if os.path.exists(f"{OUT}/{k}.json") and json.load(open(f"{OUT}/{k}.json"))["text"] == t: continue
    w = eleven(k, t)
    json.dump({"text": t, "tokens": t.split(), "words": w}, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False); print(k, len(w), len(t.split()), flush=True)
print("ok")
