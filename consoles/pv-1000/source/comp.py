"""comp.py : every scene as one drawing and its moving parts, from the Dreamcast version, 224 x 192 points -> comp.npz"""
import os,sys,re; os.environ['PLAIN']='1'; H_=os.environ.get('RENDER') or os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_]
from master import shot; import numpy as np
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
B=lambda *a:sum(1<<i for i in a); G_=1<<16; W,H=224,230; CUT=(14,34,20,18)
@lru_cache(None)
def raw(sc,t,L,**k): return shot(sc,t,W,H,L,shadow=0,NOBITS=1,**k)
def over(b,*fs):
    o=b[...,:3].copy()
    for f in fs: m=f[...,3]>127; o[m]=f[...,:3][m]
    return o
ET=(2,4.4,6.8,8.2) # where the eyes look; 4: half shut, 5: shut
def look(e): return dict(GT=ET[e],ET=ET[e]) if e<4 else dict(GT=2,ET=2,LID=.5 if e==4 else 1)
def flight(t,e): k=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3); return over(raw(0,120,B(1,2,3,4)|G_,STR=9,NOTUBE=1,**look(e),**k),raw(0,t,B(1,5),HOLD=1,LOOPK=2,CT=1))
def race(r,t,e): k=dict(LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,GATE=0); return over(raw(1,r,B(1,2,3,4)|G_,**look(e),**k),raw(1,24,B(4),EYES=0,CT=1),raw(1,t,B(3),EYES=0,CT=1))
def crowd(t,m,h): return over(raw(2,t,B(1,2,4)|G_,CT=1,MICOFF=1),raw(2,m,B(2),MICONLY=1,CT=1),raw(2,h,B(3),CT=1))
def battle(t,e,k=None): b=raw(3,t,B(1,2,3,6,7)|G_,CT=1,**(look(e) if e is not None else {})); return over(b,raw(3,k,B(5),CT=1)) if k is not None else b[...,:3].copy()
@lru_cache(None)
def dark(sc,t,L,**k): a,b=(shot(sc,t,W,H,L,shadow=n,NOBITS=1,**k)[...,:3].astype(int) for n in (1,0)); return (b-a).sum(2)>24
def sh(o,m): o=o.copy(); o[m]=(o[m]*(.7,.62,.68)).astype(np.uint8); return o
KF=dict(LOOPK=2,CT=1); FT=[120+22*i for i in range(4)]; RT=[60+12*i for i in range(4)]; RR=[0,5,10,16]; BT=[300,308,316,324]
def F(i,e): return sh(flight(FT[i],e),dark(0,FT[i],B(1,2,3,5),**KF))
def R(r,i,e): return sh(race(RR[r],RT[i],e),dark(1,RT[i],B(1,3),CT=1,EYES=0))
def C(m,h): return sh(crowd(60,(60,196,192,206)[m],(60,540,556,565,570)[h]),dark(2,60,B(1,2),CT=1))
def D(b,e): return sh(battle(BT[b],e),dark(3,BT[b],B(1,6),CT=1))
# scene: the first drawing, then for each moving part its drawings (0 is the first one), and which follow each other
SC=[dict(pic=lambda q:F(*q),parts=[[(i,0) for i in range(4)],[(0,e) for e in range(6)]],go=['tofro',[(0,1),(1,2),(2,3),(3,0),(0,4),(4,5),(5,4),(4,0)]]),
 dict(pic=lambda q:R(*q),parts=[[(r,0,0) for r in range(4)],[(0,i,0) for i in range(4)],[(0,0,e) for e in (0,1,4,5)]],go=['round','tofro',[(0,1),(1,0),(0,2),(2,3),(3,2),(2,0)]]),
 dict(pic=lambda q:C(*q),parts=[[(m,0) for m in range(4)],[(0,h) for h in range(5)]],go=[[(0,1),(1,0),(1,2),(2,1),(2,3),(3,2),(0,2),(2,0),(3,0),(0,3)],[(0,1),(1,2),(2,3),(3,4),(4,2)]]),
 dict(pic=lambda q:D(*q),parts=[[(b,0) for b in range(4)],[(0,e) for e in range(4)]],go=['round',[(0,1),(1,2),(2,3),(3,0)]])]
def edges(g,n): return [(i,i+1) for i in range(n-1)]+[(i+1,i) for i in range(n-1)] if g=='tofro' else [(i,(i+1)%n) for i in range(n)] if g=='round' else g
def job(a): return SC[a[0]]['pic'](a[1]).astype(np.uint8)[CUT[a[0]]:CUT[a[0]]+192]
if __name__=='__main__':
    J=[(k,q) for k in range(4) for p in SC[k]['parts'] for q in p]
    with ProcessPoolExecutor(4) as X: R_=list(X.map(job,J))
    out={}; i=0
    for k in range(4):
        for j,p in enumerate(SC[k]['parts']): out[f's{k}p{j}']=np.stack(R_[i:i+len(p)]); i+=len(p)
    np.savez('comp.npz',**out)
