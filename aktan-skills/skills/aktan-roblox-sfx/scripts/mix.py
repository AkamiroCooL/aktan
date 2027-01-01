"""Usage: python mix.py input.mp4 cues.json new.mp4. Requires numpy, ffmpeg, ffprobe."""
import numpy as np
import json, sys, subprocess as sp
from pathlib import Path
R=48000
def decode(p):
    raw=sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ar',str(R),'-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)
def mix(video,manifest,out):
    if out.exists(): raise FileExistsError(out)
    length=float(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','csv=p=0',str(video)]))
    n=round(length*R)
    bed=decode(video)[:n]
    if len(bed)<n:bed=np.pad(bed,((0,n-len(bed)),(0,0)))
    fx=np.zeros_like(bed)
    gain=np.ones(n)
    for c in json.loads(manifest.read_text(encoding='utf-8-sig')):
        p=(manifest.parent/c['file']).resolve()
        if not p.is_relative_to(manifest.parent.resolve()):raise ValueError('Keep effects next to cue sheet')
        a=decode(p)
        peak=np.abs(a).max()
        start=round(c['time']*R)
        if not (peak>0 and 0<=start<n and 0<c['length']<=length and -48<=c['peak_db']<=0 and 0<=c['duck_db']<=24):raise ValueError(c)
        trim=max(0,np.flatnonzero(np.abs(a).max(1)>.08*peak)[0]-round(.002*R))
        a=a[trim:trim+min(round(c['length']*R),n-start)]
        u=np.arange(len(a))/R
        env=np.clip(np.minimum(u/.002,(len(a)/R-u)/min(.13,len(a)/R*.24)),0,1)
        fx[start:start+len(a)]+=a*(env*10**(c['peak_db']/20)/peak)[:,None]
        curve=np.interp(np.arange(n)-start,[-.045*R,0,len(a)*.55,len(a)+.14*R],[1,0,0,1])
        gain=np.minimum(gain,1-(1-curve)*(1-10**(-c['duck_db']/20)))
        print(c['time'],c['event'],round(trim/R,3),round(len(a)/R,3))
    full=(bed*gain[:,None]+fx).astype('<f4')
    sp.run(['ffmpeg','-v','error','-n','-i',str(video),'-f','f32le','-ar',str(R),'-ac','2','-i','pipe:0','-map','0:v:0','-map','1:a:0','-c:v','copy','-af','alimiter=limit=0.84:attack=4:release=85:level=false:latency=true','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],input=full.tobytes(),check=True)
if __name__=='__main__':mix(*map(Path,sys.argv[1:]))
