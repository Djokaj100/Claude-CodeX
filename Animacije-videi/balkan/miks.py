# Zvuk za "Brendovi Balkana": muzika (3 dela u petlji sa preklapanjem, utišana ispod glasa) + naracija + whoosh/pop
import json, os, glob, numpy as np, soundfile as sf, subprocess
from scipy.signal import resample_poly
from scipy.ndimage import uniform_filter1d
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
V = json.load(open("video/vreme.json")); DUR = V["DUR"]; R = 44100; n = int(DUR * R)
def rd(p):
    if not p.endswith(".wav"):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(R), "-ac", "2", "/tmp/_b.wav"], check=True); p = "/tmp/_b.wav"
    d, r = sf.read(p, always_2d=True)
    if d.shape[1] == 1: d = np.repeat(d, 2, 1)
    if r != R: d = resample_poly(d, R, r, axis=0)
    return d.astype(np.float32)
M = [rd(f) for f in sorted(glob.glob("muz*.wav"))]; M = [m / (np.sqrt((m ** 2).mean()) + 1e-6) * 0.08 for m in M]
xf = int(2.5 * R); body = M[0][: -int(0.5 * R)]; i = 1
while len(body) < n + R:
    seg = M[i % len(M)][int(1.0 * R): -int(0.5 * R)]; f = np.linspace(0, 1, xf)[:, None]
    body = np.concatenate([body[:-xf], body[-xf:] * (1 - f) + seg[:xf] * f, seg[xf:]]); i += 1
mus = body[:n]
vo = np.zeros((n, 2), np.float32)
def put(buf, sig, t, g):
    a = int(t * R); b = min(n, a + len(sig))
    if a < n: buf[a:b] += sig[:b - a] * g
for s in V["segs"]:
    v = rd(f"glas4/{s['key']}.wav"); v = v / (np.abs(v).max() + 1e-6); put(vo, v, s["vo"], 0.85)
# muzika se utiša ispod glasa (glatko)
env = (np.abs(vo).max(1) > 0.01).astype(np.float32); env = uniform_filter1d(uniform_filter1d(env, int(0.25 * R)), int(0.6 * R))
duck = 1.0 - 0.55 * np.clip(env * 1.6, 0, 1)
out = mus * duck[:, None] + vo
fx = "/root/Animacije-videi/shiratori/film6/assets/zvuk/"
wh, pop = rd(fx + "whoosh-short.mp3"), rd(fx + "pop.mp3"); wh /= np.abs(wh).max(); pop /= np.abs(pop).max()
for s in V["segs"]:
    if s["kind"] in ("zemlja", "brend", "outro"): put(out, wh, s["start"] + 0.1, 0.16 if s["kind"] == "brend" else 0.3)
    if s["kind"] == "brend": put(out, pop, s["start"] + 1.05, 0.22)
for tp in V.get("pops", []): put(out, pop, tp, 0.12)
fo = int(3 * R); out[-fo:] *= np.linspace(1, 0, fo)[:, None]; fi = int(1.5 * R); out[:fi] *= np.linspace(0, 1, fi)[:, None]
pk = np.abs(out).max(); out = np.tanh(out / pk * 1.2) * 0.9 if pk > 0.95 else out
sf.write("video/assets/zvuk/final.wav", out, R); print("ok", round(len(out) / R, 1), "peak", round(float(pk), 2))
