# Naracija: Fish Audio (model s2.1-pro-free, glas "vincent spark croata"), ćirilica za izgovor; vremena reči: Whisper small + poravnanje po slovima
import json, os, ssl, subprocess, sys, re, difflib, urllib.request, unicodedata, numpy as np
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "glas"); os.makedirs(OUT, exist_ok=True)
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"); VOICE = "3c73eedb1e6845cbb3646eafec5bd701"; MODEL = "s2.1-pro-free"; ONLY = sys.argv[1:]
sys.path.insert(0, "/root/Animacije-videi/jugoslavija"); from glas import cir
def clean(src): return " ".join(re.sub(r"\[\[.*?\]\]", " ", src).split())
LAT = dict(zip("абвгдђежзијклљмнњопрстћуфхцчџш", ["a","b","v","g","d","dj","e","z","z","i","j","k","l","lj","m","n","nj","o","p","r","s","t","c","u","f","h","c","c","dz","s"]))
def norm(w):
    w = "".join(LAT.get(c, c) for c in w.lower()); w = unicodedata.normalize("NFKD", w); w = "".join(c for c in w if "a" <= c <= "z"); return w.replace("dj", "d")
def tts(t, out):
    body = json.dumps({"text": t, "reference_id": VOICE, "format": "wav", "normalize": True, "latency": "normal"}).encode()
    for i in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request("https://api.fish.audio/v1/tts", data=body, headers={"Authorization": "Bearer dummy", "Content-Type": "application/json", "model": MODEL}), context=CA, timeout=600).read()
            open(out + ".raw.wav", "wb").write(r); break
        except urllib.error.HTTPError as e:
            print("GREŠKA", e.code, e.read()[:300], flush=True)
            if i == 3: raise
            import time; time.sleep(30 * (i + 1))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + ".raw.wav", "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse", "-ar", "44100", "-ac", "1", out], check=True)
    os.remove(out + ".raw.wav")
WM = WhisperModel("small", device="cpu", compute_type="int8", download_root=os.path.expanduser("~/.animacije/models/whisper"))
def align(wav, toks):
    segs, _ = WM.transcribe(wav, language="sr", word_timestamps=True, beam_size=5)
    ww = [(w.start, w.end, w.word) for s in segs for w in (s.words or [])]
    S, sidx = "", []
    for t in toks: sidx.append(len(S)); S += norm(t)
    Wst, wt = "", []
    for a, b, w in ww:
        n = norm(w)
        for j, _c in enumerate(n): wt.append(a + (b - a) * (j + 0.5) / max(1, len(n)))
        Wst += n
    tm = [None] * len(S)
    for bl in difflib.SequenceMatcher(None, S, Wst, autojunk=False).get_matching_blocks():
        for j in range(bl.size): tm[bl.a + j] = wt[bl.b + j]
    known = [i for i, v in enumerate(tm) if v is not None]; tot = ww[-1][1] if ww else len(S) * 0.06
    if not known: tm = [tot * i / max(1, len(S)) for i in range(len(S))]
    else:
        xs = np.array(known); ys = np.array([tm[i] for i in known])
        ys = np.maximum.accumulate(ys); tm = list(np.interp(np.arange(len(S)), xs, ys, left=max(0, ys[0] - (xs[0]) * 0.06), right=None))
    mk = [False] * len(S)
    for i in known: mk[i] = True
    W = []
    for k, t in enumerate(toks):
        a_ = sidx[k]; b_ = (sidx[k + 1] if k + 1 < len(toks) else len(S)) - 1
        if b_ < a_: st = tm[min(a_, len(S) - 1)]; W.append([st, st + 0.15, t]); continue
        st, en = tm[a_] - 0.04, tm[b_] + 0.06; W.append([round(max(0, st), 3), round(max(st + 0.08, en), 3), t])
    # reči koje Whisper nije čuo slovima (npr. brojevi kao cifre): raspodeli vreme između suseda
    fr = []
    for k in range(len(toks)):
        a_ = sidx[k]; b_ = sidx[k + 1] if k + 1 < len(toks) else len(S); n_ = max(1, b_ - a_); fr.append(sum(mk[a_:b_]) / n_ if b_ > a_ else 1.0)
    k = 0
    while k < len(toks):
        if fr[k] >= 0.5: k += 1; continue
        j = k
        while j < len(toks) and fr[j] < 0.5: j += 1
        t0 = W[k - 1][1] + 0.03 if k > 0 else 0.0; t1 = W[j][0] - 0.03 if j < len(toks) else max(t0 + 0.3 * (j - k), tot)
        if t1 < t0 + 0.12 * (j - k): t1 = t0 + 0.12 * (j - k)
        L_ = [max(1, len(norm(toks[q]))) for q in range(k, j)]; c_ = t0
        for q, l_ in zip(range(k, j), L_): d_ = (t1 - t0) * l_ / sum(L_); W[q][0], W[q][1] = round(c_, 3), round(c_ + d_ - 0.02, 3); c_ += d_
        k = j
    for k in range(1, len(W)): W[k][0] = max(W[k][0], W[k - 1][0] + 0.05)
    for k in range(len(W)): W[k][1] = max(W[k][1], W[k][0] + 0.08)
    hits = sum(1 for v in known) / max(1, len(S))
    return W, hits, " ".join(w for _, _, w in ww)
d = json.load(open(os.path.join(H, "sadrzaj.json")))
for x in d["delovi"]:
    k, t = x["id"], clean(x["src"])
    if ONLY and k not in ONLY: continue
    if os.path.exists(f"{OUT}/{k}.json") and json.load(open(f"{OUT}/{k}.json"))["text"] == t and not os.environ.get("REALIGN"): continue
    if not (os.environ.get("REALIGN") and os.path.exists(f"{OUT}/{k}.wav")): tts(" ".join(cir(w) for w in t.split()), f"{OUT}/{k}.wav")
    toks = t.split(); W, hits, heard = align(f"{OUT}/{k}.wav", toks)
    json.dump({"text": t, "tokens": toks, "words": W, "pogodak": round(hits, 3), "cuo": heard}, open(f"{OUT}/{k}.json", "w"), ensure_ascii=False)
    print(k, len(toks), round(W[-1][1], 1), "pogodak", round(hits, 2), flush=True)
print("ok")
