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
a, b = int(V["V_NIJE"] * R), int((V["V_NIJE"] + 0.25) * R); env[:a] *= 0.7; env[a:b] *= np.linspace(0.7, 1, b - a)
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
tt = V.get("C0", 0) + 0.08
TC = V.get("T_CNT", 1.5)
while tt < TC - 0.05: put(tk, tt, 0.25); tt += max(0.035, 0.11 - (tt - V.get("C0", 0) - 0.3) * 0.07 * 1.45 / max(0.3, TC - V.get("C0", 0) - 0.35))
put(boom, 0.0, 0.8); put(boom, TC, 0.45)
put(wh, V["T_ZOOM"] - 0.3, 0.45); put(boom, V["T_ZOOM"] + 0.1, 0.5); put(boom, V["T_OVDJE"], 0.75)
put(norm(trim(rd(GLD + "/h1.wav"))), V["V_HOOK"] + 0.09, 1.0); put(norm(trim(rd(GLD + "/h2.wav"))), V["V_H2"] + 0.09, 1.0)
put(wh, V["V_NIJE"] - 0.25, 0.4); put(boom, V["V_NIJE"], 0.6)
put(norm(trim(rd(GLD + "/nije.wav"))), V["V_NIJE"] + 0.09, 1.0)
put(wh, V["V_NASLOV"] - 0.2, 0.25); put(norm(trim(rd(GLD + "/naslov.wav"))), V["V_NASLOV"] + 0.09, 0.95)
NH = V.get("NH", 1)
for i, b in enumerate(V["B"][NH:]):
    put(norm(trim(rd(f"{GLD}/g{i + NH:02d}.wav"))), b["t"] + 0.04, 0.9); pass
put(pop, V["T_OVDJE"], 0.35)
put(wh, V["T_END"] + 0.2, 0.35); put(norm(trim(rd(GLD + "/kraj.wav"))), V["V_KRAJ"] + 0.09, 1.0)
# ---- dodatni efekti (brži tempo, više zvuka) ----
L = lambda f: norm(trim(rd(SFX + f)))
wc, whl, rise, imp, clk, clks = L("whoosh-cinematic.mp3"), L("whoosh.mp3"), L("riser.mp3"), L("impact-bass-1.mp3"), L("click.mp3"), L("click-soft.mp3")
pan = lambda x, p: x * np.array([[1 - max(0, p), 1 + min(0, p)]], np.float32)
for k, t0 in (("h1", V["V_HOOK"]), ("h2", V["V_H2"])):            # klik na svaku reč u hooku
    for a_, b_, w_ in json.load(open(f"{GLD}/{k}.json")): put(clks, t0 + a_ + 0.06, 0.22)
put(wc, V["T_ZOOM"] - 0.45, 0.4); put(imp, V["T_OVDJE"], 0.55)
r0 = rise[-int(min(len(rise) / R, 1.6) * R):]; put(r0 * np.linspace(0.2, 1, len(r0))[:, None], V["V_NIJE"] - len(r0) / R, 0.35)
put(imp, V["V_NIJE"], 0.6); put(whl, V["V_NIJE"] + 0.15, 0.35)
put(imp, V["V_NASLOV"] + 0.05, 0.45); put(wc, V["V_NASLOV"] - 0.35, 0.3)
for hb in V["B"][1:NH]: put(imp, hb["t"], 0.4); put(pop, hb["t"], 0.35); put(clk, hb["t"] - 0.02, 0.3)
for i, b in enumerate(V["B"][NH:]):
    w_ = whl if i % 2 else wh; put(pan(w_, 0.5 if i % 2 else -0.5), max(0, b["t"] - 0.33), 0.38)
    put(clk, b["t"] - 0.02, 0.3); put(pop, b["t"] + 0.02, 0.25)
    if i % 4 == 3: put(boom, b["t"], 0.35)
r1 = rise[-int(min(len(rise) / R, 1.2) * R):]; put(r1 * np.linspace(0.2, 1, len(r1))[:, None], V["T_END"] - len(r1) / R + 0.2, 0.3)
put(imp, V["T_END"] + 0.2, 0.6); put(wc, V["T_END"], 0.3)
pk = np.abs(out).max(); out = np.tanh(out / max(pk, 1e-6) * 1.4) * 0.92
sf.write("video/assets/zvuk/final.wav", out, R); print("ok", len(out) / R)
