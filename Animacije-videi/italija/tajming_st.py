# StyleTTS2 glas -> glas_st_<glas>/: wav 44.1k (blaga obrada) + vremena reči (whisper, poravnato po slovima na tekst)
import json, os, sys, re, subprocess, glob
from faster_whisper import WhisperModel
V = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); SRC = f"{H}/glas_st/{V}"; OUT = f"{H}/glas_st_{V}"; os.makedirs(OUT, exist_ok=True)
TX = {"h1": "Najpoznatiji automobili na svetu prave se na samo trideset pet kilometara.", "h2": "Ferrari, Lamborghini, Maserati, Pagani, pa čak i Dukati. Svi su ovde!",
      "nije": "I to nije sve!", "naslov": "Napravljeno u Italiji!", "kraj": "Koji brend smo zaboravili? Napiši u komentarima!"}
FX = ("atempo=1.0," if V in ("fish", "adam", "adam2", "adam3", "adam4") else "atempo=1.12,") + "highpass=f=70,acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150:makeup=1.5"
for f in sorted(glob.glob(f"{SRC}/*.wav")):
    k = os.path.basename(f)[:-4]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f, "-af", FX, "-ar", "44100", "-ac", "1", f"{OUT}/{k}.wav"], check=True)
m = WhisperModel('small', device='cpu', compute_type='int8', download_root=os.path.expanduser('~/.animacije/models/whisper'))
let = lambda s: re.sub(r"[^\w]", "", s.lower())
for k, t in TX.items():
    seg, _ = m.transcribe(f"{OUT}/{k}.wav", language='sr', word_timestamps=True)
    ww = [x for s in seg for x in s.words]; ch = []
    for x in ww:
        l = let(x.word); n = max(1, len(l))
        for i in range(n): ch.append(x.start + (x.end - x.start) * i / n)
    end_t = ww[-1].end if ww else 1.0; toks = t.split(); L = sum(len(let(a)) for a in toks); pos = 0; res = []
    for a in toks:
        n = len(let(a)); i0 = int(pos / L * len(ch)); i1 = min(len(ch) - 1, int((pos + n) / L * len(ch)) - 1)
        res.append([round(ch[min(i0, len(ch) - 1)], 3), round(ch[i1] + 0.06 if i1 + 1 < len(ch) else end_t, 3), a]); pos += n
    json.dump(res, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False); print(k, [(r[0], r[2]) for r in res])
