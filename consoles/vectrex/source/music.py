# music.py arr2.npz music.bin 15 : the notes of the tune and farts (arr2.npz) as the sound chip's registers, one row for every 4 pictures. Needs numpy.
import sys,numpy as np
z=np.load(sys.argv[1]); F,A,noise,va,vf=z['f'],z['a'],z['noise'],z['va'],z['vf']
STEP=.12; TOP=float(sys.argv[3]) if len(sys.argv)>3 else 11.0
ref=np.percentile(A[0],90); nref=np.percentile(noise,99)
def vol(a,top):                                   # the chip's volume steps are 3 dB apart
    if a<=ref*.04: return 0
    return int(max(0,min(15,round(top+2*np.log2(a/ref)*.6))))
SCENES=[(4,14.5),(14.5,25),(25,35.5),(35.5,46)]
out=bytearray()
for k in range(int(46.5/STEP)):
    t=k*STEP; s=slice(int(t*60),int((t+STEP)*60)); slot=min(F.shape[1]-1,int((t+STEP/2)*12))
    fade=0
    for a,b in SCENES:
        if a<=t<b: fade=max(0,3-int(min(t-a,b-t)/STEP))*2
    regs=[]; vols=[]
    for v,mul in enumerate((2,4,4)):
        f=F[v,slot]*mul; p=max(1,min(4095,round(1500000/16/f))) if f>0 else 0; regs+=[p&255,p>>8]
        vols.append(max(0,vol(A[v,s].mean(),TOP-(1 if v else 0))-fade) if p else 0)
    mixer=0b111000; nper=4
    n=noise[s].max()/nref
    if n>.3: mixer=0b011000 if True else mixer; vols[2]=max(vols[2],max(0,int(TOP-2+2*np.log2(min(1,n)))-fade))
    if va[s].mean()>.02 and not __import__("os").environ.get("NOFART"):                        # what the microphone says: farts, quieter than the music
        p=max(1,min(4095,round(1500000/16/max(40,np.median(vf[s][vf[s]>0]) if (vf[s]>0).any() else 80))))
        regs[4:6]=[p&255,p>>8]; mixer=0b111000; vols[2]=max(1,int(TOP-8))
    out+=bytes(regs+[nper,mixer]+vols)
open(sys.argv[2],'wb').write(out)
