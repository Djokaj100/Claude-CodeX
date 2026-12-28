# 5 uzoraka glasa na Fish Audio S3 Pro (isti tekst), za izbor
import json, ssl, sys, urllib.request
sys.path.insert(0, "/root/Animacije-videi/jugoslavija"); from glas import cir
CA = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
T = "Dvadesetog decembra hiljadu trista pedeset pete godine car Dušan umire. Ima četrdeset šest godina, najjaču vojsku na Balkanu, i plan da uzme Carigrad. A šta da Dušan nije umro?"
V = {"1_dubok_hrvatski": "3c73eedb1e6845cbb3646eafec5bd701", "2_narativni": "10344f42d6f342b683f9806c4594cedd", "3_mirni": "af29d14bf4114c258e335370877ef67b",
     "4_bosanski_autoritet": "7f141a660d4e4ee3aeaa2b562d9384bc", "5_profesionalni": "91526c9cbb5841858a34cb87ae739e89"}
for k, rid in V.items():
    b = json.dumps({"text": " ".join(cir(w) for w in T.split()), "reference_id": rid, "format": "mp3", "normalize": True}).encode()
    r = urllib.request.urlopen(urllib.request.Request("https://api.fish.audio/v1/tts", data=b, headers={"Authorization": "Bearer dummy", "Content-Type": "application/json", "model": "s3-pro"}), context=CA, timeout=300).read()
    open(f"uzorak_{k}.mp3", "wb").write(r); print(k, "ok")
