"""music.py: the tune for one voice: 600 notes, 12 a second. -> NOTES (numbers of sounds), SND [(pitch register, sound register loud, soft)]"""
import os,numpy as np; H_=os.environ.get('RENDER') or os.path.dirname(os.path.abspath(__file__))
A=np.load(H_+'/intv/arr2.npz'); vf=A['vf']; va=A['va']; HALF=7860
RIFF=[4,4,4,15,16,9,9,8,8,7,7,7,11,8,13,13,7,13,13,11,8,8,7,7,6,6,13,11,7,7,15,11] # a third of a second each, half tones over 110 Hz
NOTES=[]; SND=[]
def snd(p,v,w,noise=0):
    m=0x10 if noise else 8; k=(p,m|v if v else 0,m|w if w else 0)
    if k not in SND: SND.append(k)
    NOTES.append(SND.index(k))
for n in range(600):
    q=n*5; fart=1500<=q<2130 and va[q:q+5].max()>.05*va.max(); hz=110*2**(RIFF[n//4%32]/12); s=n%4; p=lambda h:round(HALF/h)-1
    if fart: snd(max(8,min(127,round(HALF/max(62,vf[q:q+5].max()))-1)),3,2)
    elif 1500<=q<2130: snd(p(hz),4,3) if s<2 else snd(0,0,0) # the stage: the tune steps back
    elif s==3 and n%8==3: snd(6,3,0,1)
    elif s==3: snd(p(hz),4,3)
    elif s==2: snd(p(hz*2),5,4)
    else: snd(p(hz),6,5)
NOTES+=[len(SND)]; SND.append((0,0,0))
if __name__=='__main__': print(len(SND),NOTES[:40])
