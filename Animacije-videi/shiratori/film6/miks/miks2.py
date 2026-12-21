import json, subprocess
DUR=313.9
M='muzika/'; N='muzika2/'
seg=[(0,M+'c1',22),(20,N+'n4_japan',26),(44,M+'c2',18),(60,N+'n1_bekstvo',30),(88,N+'n2_mrak',28),(114,N+'n1_bekstvo',16),
     (128,N+'n3_toplo',24),(150,M+'c4',30),(178,N+'n1_bekstvo',20),(196,N+'n4_japan',20.9),(219,N+'n2_mrak',12),(229,N+'n1_bekstvo',16),
     (243,N+'n3_toplo',30),(271,M+'c6',12),(281,M+'c7',30)]
inp=[];fl=[];lab=[]
for i,(st,f,d) in enumerate(seg):
    inp+=['-i',f+'.wav']
    fi=0.4 if st==0 else 2.0
    fl.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-3:LRA=9,aresample=48000,atrim=0:{d},asetpts=PTS-STARTPTS,afade=t=in:d={fi},afade=t=out:st={d-2.2}:d=2.2,adelay={int(st*1000)}|{int(st*1000)}[m{i}]')
    lab.append(f'[m{i}]')
fl.append(''.join(lab)+f'amix=inputs={len(lab)}:normalize=0,atrim=0:{DUR},apad=whole_dur={DUR}[bed]')
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*inp,'-filter_complex',';'.join(fl),'-map','[bed]','miks/bed2.wav'],check=True)
s=json.load(open('sfx.json'))
inp=['-i','glas2/naracija.wav','-i','miks/bed2.wav'];fl=['[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur=%s,asplit=2[nar][sc]'%DUR,
 '[1:a]volume=0.6[bedv]','[bedv][sc]sidechaincompress=threshold=0.05:ratio=3:attack=40:release=600[duck]']
mixs=['[nar]','[duck]']
for k,(id_,f,st,d,v,ms) in enumerate(s['sfx']):
    inp+=['-i','assets/zvuk/'+f]; j=k+2
    fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={ms}:{ms+d},asetpts=PTS-STARTPTS,volume={v},adelay={int(st*1000)}|{int(st*1000)}[s{k}]')
    mixs.append(f'[s{k}]')
fl.append(''.join(mixs)+f'amix=inputs={len(mixs)}:normalize=0:duration=first,atrim=0:{DUR}[mx]')
fl.append('[mx]loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*inp,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','-c:a','pcm_s16le','miks/final2.wav'],check=True)
