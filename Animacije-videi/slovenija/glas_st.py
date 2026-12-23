import sys, os; sys.path.insert(0, "/root/.animacije/models/sr_styletts2")
import torch, soundfile as sf
torch.set_num_threads(4)
from serbian_tts import SerbianTTS
import json
H = "/root/Animacije-videi/slovenija"
B = json.load(open(f"{H}/brendovi.json"))
T = [("h1", "U ovoj zemlji živi samo dva miliona ljudi."), ("h2", "Ali napravili su prvi sertifikovani električni avion na svetu."),
     ("nije", "I to nije sve!"), ("naslov", "Napravljeno u Sloveniji!"), ("kraj", "Koji brend smo zaboravili? Napiši u komentarima!")]
T += [(f"g{i:02d}", b["name"] + "!") for i, b in enumerate(B)]
tts = SerbianTTS(device="cpu")
for v in ["presenter", "businessman", "instructor", "fisherman", "student", "dragana"]:
    d = f"{H}/glas_st/{v}"; os.makedirs(d, exist_ok=True)
    for k, t in T:
        a = tts.synthesize(t, v); sf.write(f"{d}/{k}.wav", a.numpy(), tts.sample_rate)
    print(v, len(T))
