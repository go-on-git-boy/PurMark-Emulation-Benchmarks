# music.py : RIFFAGE on the Gamate's sound chip (AY-compatible: three square waves and noise), made while the game is
# built from the notes that tools/show/notes.npz holds of the recording: three voices and the drums, 60 times a second.
# In CROWD the farts are a low stutter on the quietest of the three voices. FARTVOL is how loud they are (0 to 15, each
# step 3 dB).
import os,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def near(n):
    for p in (H+"/../../../tools/show/"+n,H+"/../../../../tools/show/"+n):
        if os.path.exists(p): return p
    return os.environ[n.split(".")[0].upper()]
NOTES=np.load(near("notes.npz")); NOTES={k:NOTES[k] for k in NOTES.files}
CLOCK=4433000/4
TICKS=2760
FULL=(.040,.032,.038,.040,.032)  # title and scenes: the loudness of a note in notes.npz that gets the chip's loudest step
FARTVOL=10
# what the microphone says (shared-look/music/jokes.h): step of 1/30 s after CROWD begins, which sound, speed
JOKE=((10,0,4301),(24,1,4506),(34,2,3891),(43,3,4096),(54,1,3686),(70,4,3195),(116,1,4710),(125,3,4915),(134,2,4506),(142,0,4096),(158,5,3482),(190,2,3277),(268,2,5530))
LENGTH=(.46,.38,.28,.30,.60,.70)        # of the six sounds, seconds
CROWD=25*60
def farts():
    """tick -> period of the stutter"""
    o={}
    for step,v,speed in JOKE:
        a=CROWD+step*2; n=int(round(LENGTH[v]*4096/speed*60))
        for i in range(n):
            f=(78,92,104,97,70,62)[v]*speed/4096*(1-.25*i/n)*(1,1.22,.84,1.1,.9)[i%5]
            o[a+i]=int(round(CLOCK/16/f))
    return o
def vol(a,full):
    if a<=0: return 0
    d=20*np.log10(a/full)
    return int(np.clip(round(15+d/3),0,15)) if d>-30 else 0
def stream(nofarts=False):
    """pieces of 16 KB: for every sixtieth of a second how many writes, then register and value; 255: the next bank, 254: the end"""
    f,a,noise=NOTES["f"],NOTES["a"],NOTES["noise"]; F={} if nofarts else farts()
    only=bool(os.environ.get("ONLYFARTS"))        # for measuring how loud the farts are
    last={}; out=[]
    for t in range(TICKS):
        r={}; per=[]; v=[]; full=FULL[sum(t>=b for b in (240,870,1500,2130))]
        for k in range(3):
            q=max(20.,f[k,min(f.shape[1]-1,t//5)]); n=CLOCK/16/q
            while n>4095: n/=2
            per.append(int(round(n))); v.append(0 if only else vol(a[k,t],full))
        mix=0x38                                  # tones on, noise off
        drum=0 if only else vol(noise[t]*1.3,full)
        if drum>=10 and drum>v[1]: mix=(0x38|0x02)&~0x10; v[1]=drum
        if t in F: per[2]=F[t]; v[2]=FARTVOL
        for k in range(3): r[2*k]=per[k]&255; r[2*k+1]=per[k]>>8; r[8+k]=v[k]
        r[6]=7; r[7]=mix
        if t==TICKS-1: r[8]=r[9]=r[10]=0
        b=[]
        for k in sorted(r):
            if last.get(k)!=r[k]: last[k]=r[k]; b+=[k,r[k]]
        out.append(bytes([len(b)//2]+b))
    pieces=[bytearray()]
    for p in out+[b"\xfe"]:
        if len(pieces[-1])+len(p)+1>0x4000: pieces[-1]+=b"\xff"; pieces.append(bytearray())
        pieces[-1]+=p
    return [bytes(p) for p in pieces]
