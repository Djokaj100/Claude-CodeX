# Naracija: ElevenLabs Adam (ključ dodaje proksi okruženja). Izlaz glas/<deo>.wav + .json (reči sa vremenima)
import json, os, ssl, subprocess, sys, base64, re, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas"); GJ = "/root/Animacije-videi/jugoslavija"; os.makedirs(OUT, exist_ok=True)
CA = "/root/.ccr/ca-bundle.crt"; VOICE = "pNInz6obpgDQGcFmaJgB"; ONLY = sys.argv[1:]
sys.path.insert(0, GJ); from glas import cir
def clean(src): return " ".join(re.sub(r"\[\[.*?\]\]", " ", src).split())
d = json.load(open(os.path.join(H, "sadrzaj.json")))
FIX = {}
def srcir(t): return " ".join(w.replace(re.sub(r"[^\w]", "", w), FIX[re.sub(r"[^\w]", "", w)]) if re.sub(r"[^\w]", "", w) in FIX else cir(w) for w in t.split())
def eleven(k, t):
    body = json.dumps({"text": srcir(t), "model_id": "eleven_v4", "language_code": "sr",
                       "voice_settings": {"stability": 0.55, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True, "speed": 1.06}}).encode()
    rq = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128", data=body,
                                headers={"xi-api-key": "dummy", "Content-Type": "application/json"})
    try: r = json.loads(urllib.request.urlopen(rq, context=ssl.create_default_context(cafile=CA), timeout=240).read())
    except urllib.error.HTTPError as e: print("GREŠKA", k, e.code, e.read()[:300], flush=True); raise
    open(f"{OUT}/{k}.mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/{k}.mp3", "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
    al = r.get("normalized_alignment") or r["alignment"]; words = []; cur = None
    for c, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if c.isspace():
            if cur: words.append(cur); cur = None
        elif re.match(r"[\w\d]", c): cur = [cur[0], b, cur[2] + c] if cur else [a, b, c]
        elif cur: cur[1] = b
    if cur: words.append(cur)
    return words
for x in d["delovi"]:
    k, t = x["id"], clean(x["src"])
    if ONLY and k not in ONLY: continue
    if os.path.exists(f"{OUT}/{k}.json") and json.load(open(f"{OUT}/{k}.json"))["text"] == t: continue
    w = eleven(k, t)
    json.dump({"text": t, "tokens": t.split(), "words": w}, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False)
    print(k, len(w), len(t.split()), round(w[-1][1], 1), flush=True)
print("ok")
