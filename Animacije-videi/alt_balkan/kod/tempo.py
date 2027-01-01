# brži glas: glas/ -> glas_b/ (atempo), vremena reči podeljena istim faktorom
import json, os, subprocess, sys
F = 1.1; os.makedirs("glas_b", exist_ok=True)
for f in sorted(os.listdir("glas")):
    if not f.endswith(".json"): continue
    k = f[:-5]; J = json.load(open(f"glas/{k}.json")); dst = f"glas_b/{k}.json"
    if os.path.exists(dst) and json.load(open(dst)).get("src") == J["text"] and json.load(open(dst)).get("F") == F: continue
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"glas/{k}.wav", "-af", f"atempo={F}", "-ar", "44100", f"glas_b/{k}.wav"], check=True)
    J["words"] = [[round(a / F, 4), round(b / F, 4), w] for a, b, w in J["words"]]; J["src"] = J["text"]; J["F"] = F
    json.dump(J, open(dst, "w"), ensure_ascii=False); print(k)
