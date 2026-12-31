# film.py OUTDIR : the Dreamcast show as a film of 248 x 216 points, 15 pictures a second: title page, four scenes, result page -> pictures.raw, sound.raw (37800 a second, one voice)
import sys,os,subprocess,wave,numpy as np
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get('TOOLS') or HERE+'/../../../tools'; sys.path.insert(0,T); import make as M
W,H,TITLE,SCENE,RESULT=248,216,60,157.5,30; out=sys.argv[1]; hx=M.hexrgb; WHITE,GOLD,ROSE,GREY=[hx(c) for c in ('f0e4c8','ffd040','e0708c','b8a8b0')]
L=dict(screen=dict(size=[W,H]),show=dict(camera='moves'))
def word(a,row,s,c,x=None,edge=False):
    x=(W-8*len(s))//2 if x is None else x; y=int(row*8)
    for i,ch in enumerate(s):
        g=M.FONT[ord(ch)-32]
        if edge: a[y+1:y+9,x+i*8+1:x+i*8+9][g]=(12,4,14)
        a[y:y+8,x+i*8:x+i*8+8][g]=c
    
def scene(k): # sixtieths of a second since the scene began, for each picture of the film that falls into it
    t=[i*4-630*k for i in range(630) if 630*k<=i*4<630*(k+1)]; s=[x-30 for x in t if x>=30]; a=M.render(L,k,s); M.bar(a,s,W,H); return np.concatenate([np.zeros((len(t)-len(s),H,W,3),np.uint8),a])
with ThreadPoolExecutor(4) as X: film=np.concatenate(list(X.map(scene,range(4))))
assert len(film)==630
t=M.render(dict(screen=dict(size=[W,H-16]),show={}),4,[120])[0]; a=np.zeros((H,W,3),np.uint8); a[:H-16]=t; a[H-16:]=t[-1:]
word(a,4.4,'EMULATION BENCHMARKS',WHITE,edge=True); word(a,22.6,'BANDAI PLAYDIA',WHITE,edge=True); word(a,24,'YOU ARE BEING MEASURED',ROSE,edge=True); word(a,25.4,'VERSION 2',GREY,edge=True); title=a
a=M.render(L,5,[190])[0].copy(); a[16:200,12:236]=hx('1a0a12'); a[16:18,12:236]=ROSE; a[198:200,12:236]=ROSE
for r,s,c in ((3,'YOU HAVE BEEN MEASURED',WHITE),(5.5,'FULL SPEED: 42 SECONDS',GOLD),(7.5,'TAKE THE TIME WITH A WATCH',WHITE),(8.8,'FROM FLIGHT TO THIS PAGE.',WHITE),(11.2,'SPEED IN PER CENT =',WHITE),(12.5,'4200 / YOUR SECONDS',GOLD),(15,'630 PICTURES, 15 A SECOND',WHITE),(17.4,'THIS IS A VIDEO DISC. IT',GREY),(18.7,'CANNOT COUNT BY ITSELF.',GREY),(21.6,'VERSION 2',GREY)): word(a,r,s,c)
result=a
with open(out+'/pictures.raw','wb') as f: f.write(title.tobytes()*TITLE); f.write(film.tobytes()); f.write(result.tobytes()*RESULT)
m=os.environ.get('MUSIC') or T+'/show/out/music.wav'; g=os.environ.get('GAIN','0'); n=int(46*37800)
s=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',m,'-t','46','-ac','1','-ar','37800','-af',f"volume={g}dB,volume='if(between(t,25,35.5),0.87,1)':eval=frame,alimiter=limit=0.7:level=false,afade=t=out:st=45.6:d=0.4",'-f','s16le','-'],capture_output=True,check=True).stdout,'<i2')[:n]
np.concatenate([s,np.zeros(n-len(s)+2*37800+8000,np.int16)]).astype('<i2').tofile(out+'/sound.raw'); print(TITLE,630,RESULT)
