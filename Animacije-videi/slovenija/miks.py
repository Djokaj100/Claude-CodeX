# Slovenija short: muzika (petlja, duck ispod hooka) + glas + udarci/whoosh/pop
import json, numpy as np, soundfile as sf, subprocess, os
from scipy.signal import resample_poly
H = os.path.dirname(os.path.abspath(__file__)); os.chdir(H)
V = json.load(open("video/vreme.json")); GLD = os.path.basename(V["GL"]); DUR = V["DUR"]; R = 44100; n = int(DUR * R)
def rd(p):
    if not p.endswith(".wav"):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", p, "-ar", str(R), "-ac", "2", "/tmp/_s.wav"], check=True); p = "/tmp/_s.wav"
    d, r = sf.read(p, always_2d=True)
    if d.shape[1] == 1: d = np.repeat(d, 2, 1)
    if r != R: d = resample_poly(d, R, r, axis=0)
    return d.astype(np.float32)
norm = lambda x: x / (np.abs(x).max() + 1e-6)
def trim(x):
    a = np.abs(x).max(1); k = np.nonzero(a > 0.02 * a.max())[0]; return x[max(0, k[0] - int(0.02 * R)): k[-1] + int(0.08 * R)]
m = rd("muz30.wav"); xf = int(1.5 * R); body = m
while len(body) < n + R:
    fade = np.linspace(0, 1, xf)[:, None]; seg = m[int(4 * R):]; body = np.concatenate([body[:-xf], body[-xf:] * (1 - fade) + seg[:xf] * fade, seg[xf:]])
mus = norm(body[:n]) * 0.4
env = np.ones(n, np.float32); fo = int(2.0 * R); env[-fo:] = np.linspace(1, 0, fo)
# muzika u hooku tiše, pa "drop" na "I to nije sve"
a, b = int(V["V_NIJE"] * R), int((V["V_NIJE"] + 0.25) * R); env[:a] *= 0.55; env[a:b] *= np.linspace(0.55, 1, b - a)
mus *= env[:, None]; out = mus.copy()
def put(sig, t, g):
    a = int(t * R); b = min(n, a + len(sig))
    if a < n: out[a:b] += sig[:b - a] * g
SFX = "/root/Animacije-videi/shiratori/film6/assets/zvuk/"
pop, wh = norm(rd(SFX + "pop.mp3")), norm(rd(SFX + "whoosh-short.mp3"))
# udarac (bas + šum) za hook
t = np.arange(int(0.6 * R)) / R; boom = (np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 18)) * t) * np.exp(-t * 6)).astype(np.float32)
boom = np.repeat(boom[:, None], 2, 1)
# rastući ton motora 0 -> 412 km/h
tt = np.arange(int(2.4 * R)) / R; f = 70 + 260 * (tt / 2.4) ** 2; ph = 2 * np.pi * np.cumsum(f) / R
eng = (np.sign(np.sin(ph)) * 0.3 + np.sin(ph * 2) * 0.5) * np.minimum(1, tt * 3) * (0.4 + 0.6 * tt / 2.4)
eng = np.repeat(eng.astype(np.float32)[:, None], 2, 1)
# brojač: brzi "tikovi" koji ubrzavaju
tk = np.zeros((int(0.02 * R), 2), np.float32); tk[:, :] = (np.random.RandomState(3).randn(len(tk)) * np.exp(-np.arange(len(tk)) / 90))[:, None]
tt = 0.3
TC = V.get("T_CNT", 1.5)
while tt < TC - 0.05: put(tk, tt, 0.25); tt += max(0.035, 0.11 - (tt - 0.3) * 0.07 * 1.45 / (TC - 0.35))
put(boom, 0.0, 0.8); put(boom, TC, 0.45)
put(wh, V["T_ZOOM"] - 0.3, 0.45); put(boom, V["T_ZOOM"] + 0.1, 0.5); put(boom, V["T_OVDJE"], 0.75)
put(norm(trim(rd(GLD + "/h1.wav"))), V["V_HOOK"] + 0.09, 1.0); put(norm(trim(rd(GLD + "/h2.wav"))), V["V_H2"] + 0.09, 1.0)
put(wh, V["V_NIJE"] - 0.25, 0.4); put(boom, V["V_NIJE"], 0.6)
put(norm(trim(rd(GLD + "/nije.wav"))), V["V_NIJE"] + 0.09, 1.0)
put(wh, V["V_NASLOV"] - 0.2, 0.25); put(norm(trim(rd(GLD + "/naslov.wav"))), V["V_NASLOV"] + 0.09, 0.95)
for i, b in enumerate(V["B"][1:]):
    put(norm(trim(rd(f"{GLD}/g{i + 1:02d}.wav"))), b["t"] + 0.04, 0.9); put(pop, b["t"], 0.3); put(wh, max(0, b["t"] - 0.3), 0.12)
put(pop, V["T_OVDJE"], 0.35)
put(wh, V["T_END"] + 0.2, 0.35); put(norm(trim(rd(GLD + "/kraj.wav"))), V["V_KRAJ"] + 0.09, 1.0)
pk = np.abs(out).max(); out = np.tanh(out / max(pk, 1e-6) * 1.4) * 0.92
sf.write("video/assets/zvuk/final.wav", out, R); print("ok", len(out) / R)
