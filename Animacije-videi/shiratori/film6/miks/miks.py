import json, subprocess
M='muzika/'; O='../muzika/'
seq=[M+'c1',M+'c2',O+'cue1_napetost',M+'c3',O+'cue2_bekstvo',M+'c5',M+'c4',M+'c3',M+'c4',O+'cue1_napetost',M+'c6',O+'cue3_dobrota',M+'c7']
mean={'c1':-21.1,'c2':-16.6,'c3':-19.6,'c4':-26.7,'c5':-31.3,'c6':-20.9,'c7':-30.7,'cue1_napetost':-23.8,'cue2_bekstvo':-22.1,'cue3_dobrota':-19.1}
inp=[];fl=[]
for i,s in enumerate(seq):
    inp+=['-i',s+'.wav']
    g=-21-mean[s.split('/')[-1]]; g=max(min(g,9),-6)
    fl.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g:.1f}dB[m{i}]')
prev='m0'
for i in range(1,len(seq)):
    fl.append(f'[{prev}][m{i}]acrossfade=d=3:c1=tri:c2=tri[x{i}]'); prev=f'x{i}'
fl.append(f'[{prev}]atrim=0:346.5,afade=t=in:d=1.5,afade=t=out:st=340:d=6.5[bed]')
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*inp,'-filter_complex',';'.join(fl),'-map','[bed]','miks/bed.wav'],check=True)
# final mix
s=json.load(open('sfx.json'))
inp=['-i','glas/naracija.wav','-i','miks/bed.wav'];fl=['[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[nar][sc]',
 '[1:a]volume=0.55[bedv]','[bedv][sc]sidechaincompress=threshold=0.05:ratio=4:attack=40:release=500[duck]']
mixs=['[nar]','[duck]']
for k,(id_,f,st,d,v,ms) in enumerate(s['sfx']):
    inp+=['-i','assets/zvuk/'+f]; j=k+2
    fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={ms}:{ms+d},asetpts=PTS-STARTPTS,volume={v},adelay={int(st*1000)}|{int(st*1000)}[s{k}]')
    mixs.append(f'[s{k}]')
fl.append(''.join(mixs)+f'amix=inputs={len(mixs)}:normalize=0:duration=first,atrim=0:346.5[mx]')
fl.append('[mx]loudnorm=I=-14:TP=-1.5:LRA=11[out]')
subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error',*inp,'-filter_complex',';'.join(fl),'-map','[out]','-ar','48000','-c:a','pcm_s16le','miks/final.wav'],check=True)
