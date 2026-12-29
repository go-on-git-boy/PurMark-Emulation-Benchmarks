"""sound.py: the tune, the rests and the farts of the Dreamcast as 8 numbers for the sound part, 30 times a second -> RECS"""
import os,sys,numpy as np; H_=os.environ.get('RENDER') or os.path.dirname(os.path.abspath(__file__))
A=np.load(H_+'/intv/arr2.npz'); f=A['f']; a=A['a']; no=A['noise']; vf=A['vf']; va=A['va']
E=lambda n,d:float(os.environ.get(n,d))
SC=np.array([4]*240+sum([[i]*630 for i in range(4)],[])+[3]*3000)[:3000]
G=np.array([float(x) for x in os.environ.get('GAIN','1.3 1.25 1 1.3 .8').split()])[SC]*E('LOUD','1'); NOISE,FART=E('NOISE','.5'),E('FART','.4')
V=(a/a.max())**E('POW','.7')*G*15; N=no/no.max()*G*NOISE*15; VA=(va/va.max())**.5*FART*15*G; CLK=1789772.5
def tune(hz,w):
    """the clock that all three voices share, and a number for each: the least error"""
    best=None; on=[(h,x) for h,x in zip(hz,w) if h>0 and x>0]
    if not on: return 63,[0,0,0]
    M=np.arange(3,256); e=np.zeros(len(M)); T=[]
    for h,x in zip(hz,w):
        if h<=0: T.append(np.zeros(len(M),int)); continue
        t=np.clip(np.round(CLK/2/(M+1)/h)-1,0,255); c=1200*np.abs(np.log2(CLK/2/(M+1)/(t+1)/h)); e+=c**2*max(x,.2); T.append(t.astype(int))
    k=int((e+M*.001).argmin()); return int(M[k]),[int(t[k]) for t in T]
R=bytearray(); err=[]; memo={}
for i in range(1488):
    q=min(2*i+1,2999); n=min(q//5,599); h=[float(f[k,n]) for k in range(3)]; v=[V[k,q] for k in range(3)]
    if 1500<=q<2130: h[2]=max(50.,float(vf[q])) if va[q]>.004*va.max() else 0; v[2]=VA[q] if h[2] else 0
    v=[0 if h[k]<=0 else int(round(min(15,v[k]))) for k in range(3)]; key=(tuple(round(x,2) for x in h),tuple(x>0 for x in v))
    if key not in memo: memo[key]=tune(h,[1.,1.,.7])
    m,t=memo[key]; z=int(round(min(15,N[q]))); R+=bytes([z<<4,v[1]<<4|v[0],(0x20 if z else 0)|v[2],0,t[2],t[1],t[0],m])
    err+=[abs(1200*np.log2(CLK/2/(m+1)/(t[k]+1)/h[k])) for k in range(3) if v[k]]
RECS=bytes(R)
if __name__=='__main__': print(len(RECS),'cents off: mean %.1f max %.1f'%(np.mean(err),max(err)),'loudest',V.max(1),N.max(),VA.max())
