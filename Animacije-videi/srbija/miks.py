# Mix: muzika (petlja sa preklapanjem) + glas po brendu u tačno vreme + pop/whoosh
import json, numpy as np, soundfile as sf, subprocess, os
from scipy.signal import resample_poly
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
GL = "glas_sr" if "sr" in __import__("sys").argv[1:] else "glas"
V = json.load(open("video/vreme.json")); DUR = V["DUR"]; R = 44100; n = int(DUR * R)
def rd(p):
    if not p.endswith(".wav"):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(R), "-ac", "2", "/tmp/_s.wav"], check=True); p = "/tmp/_s.wav"
    d, r = sf.read(p, always_2d=True)
    if d.shape[1] == 1: d = np.repeat(d, 2, 1)
    if r != R: d = resample_poly(d, R, r, axis=0)
    return d.astype(np.float32)
m = rd("muz30.wav"); xf = int(1.5 * R); body = m
while len(body) < n + R:
    fade = np.linspace(0, 1, xf)[:, None]; seg = m[int(4 * R):]
    body = np.concatenate([body[:-xf], body[-xf:] * (1 - fade) + seg[:xf] * fade, seg[xf:]])
mus = body[:n] / (np.abs(body).max() + 1e-6) * 0.42
env = np.ones(n, np.float32); fo = int(2.0 * R); env[-fo:] = np.linspace(1, 0, fo); mus *= env[:, None]
out = mus.copy()
def put(sig, t, g):
    a = int(t * R); b = min(n, a + len(sig))
    if a < n: out[a:b] += sig[:b - a] * g
vo = []
SFX = "/root/Animacije-videi/shiratori/film6/assets/zvuk/"
pop, wh = rd(SFX + "pop.mp3"), rd(SFX + "whoosh-short.mp3")
def norm(x): return x / (np.abs(x).max() + 1e-6)
def trim(x):  # odseci tišinu na početku i kraju glasa
    a = np.abs(x).max(1); k = np.nonzero(a > 0.02 * a.max())[0]
    return x[max(0, k[0] - int(0.02 * R)): k[-1] + int(0.08 * R)]
put(norm(trim(rd(GL + "/g00.wav"))), 0.25, 0.95)
for i, b in enumerate(V["B"]):
    put(norm(trim(rd(f"{GL}/g{i + 1:02d}.wav"))), b["t"] + 0.04, 0.9)
    put(norm(pop), b["t"], 0.32); put(norm(wh), max(0, b["t"] - 0.3), 0.13)
put(norm(wh), V["T_END"] + 0.2, 0.35); put(norm(trim(rd(GL + "/g00.wav"))), V["T_END"] + 0.55, 0.95)
# blago "ducking" muzike ispod glasa nije potrebno: imena su kratka; samo limiter
pk = np.abs(out).max(); out = np.tanh(out / max(pk, 1e-6) * 1.4) * 0.92
sf.write("video/assets/zvuk/final.wav", out, R); print("ok", len(out) / R)
