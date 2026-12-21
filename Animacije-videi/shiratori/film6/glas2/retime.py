import json, subprocess, soundfile as sf, numpy as np
P=json.load(open('pasusi.json'))['pasusi']; W=json.load(open('reci.json'))
R=1.08
outs=[];ns=[];t=0.4
for i,p in enumerate(P):
    src=f'p{i:02d}.wav'; dst=f'../glas2/p{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-filter:a',f'atempo={R}','-ar','24000','-ac','1',dst],check=True)
    if i>0:
        g=P[i]['start']-P[i-1]['end']; t+=0.7+(g-1.2)*0.6
    d,sr=sf.read(dst); ns.append(t); outs.append((t,d,sr)); t+=len(d)/sr
sr=outs[0][2]; total=t+3.0
buf=np.zeros(int(total*sr)+10)
for (st,d,_) in outs: i0=int(st*sr); buf[i0:i0+len(d)]+=d
sf.write('../glas2/naracija.wav',buf,sr)
def para(tm):
    k=0
    for i,p in enumerate(P):
        if tm>=p['start']-0.05: k=i
    return k
W2=[]
for w in W:
    k=para(w['start']); f=lambda x: round(ns[k]+(x-P[k]['start'])/R,3)
    W2.append({**w,'start':f(w['start']),'end':f(w['end'])})
json.dump(W2,open('../glas2/reci.json','w'))
json.dump({'pasusi':[{'p':i,'start':round(ns[i],3),'end':round(ns[i]+len(outs[i][1])/sr,3)} for i in range(len(P))]},open('../glas2/pasusi.json','w'))
print('trajanje',total, 'nar',t)
