#!/bin/bash
cd "$(dirname "$0")"
~/.animacije/venv/bin/python - <<'P'
import json,subprocess
P=json.load(open("vreme.json"))["PAGES"]; L=[]
for i,(a,b) in enumerate(P):
    n=round(b*30)-round(a*30)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"raw_p{i}.mp4","-frames:v",str(n),"-an","-c:v","libx264","-crf","14","-preset","veryfast",f"tr_p{i}.mp4"],check=True); L.append(f"file 'tr_p{i}.mp4'")
open("lista.txt","w").write("\n".join(L)+"\n")
P
ffmpeg -loglevel error -y -f concat -safe 0 -i lista.txt -c copy spojeno.mp4
ffmpeg -loglevel error -y -i spojeno.mp4 -i final_ln.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart crna_gora_500_godina_v3.mp4
echo GOTOVO > spoji.log
