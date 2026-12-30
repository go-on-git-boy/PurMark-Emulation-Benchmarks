"""film.py: the scenes of the Dreamcast version, 128 by 208 points, a picture for every STEP steps -> rgb.npz"""
import os,sys,re; os.environ['PLAIN']='1'; HERE=os.path.dirname(os.path.abspath(__file__)); H_=os.environ.get('RENDER') or HERE; sys.path[:0]=[H_]
from master import shot; import numpy as np
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
B=lambda *a:sum(1<<i for i in a); G_=1<<16; W,H=128,208; VIEW=dict(VX=30,VW=580)
STEP=int(os.environ.get('STEP','6'))
@lru_cache(None)
def raw(*a,**k): return shot(a[0],a[1],W,H,a[2],shadow=0,NOBITS=1,**VIEW,**k)
def over(b,*fs):
    o=b[...,:3].copy()
    for f in fs: m=f[...,3]>127; o[m]=f[...,:3][m]
    return o
def lines(sc,t,cut=None,need=2,**k):
    """thin strings that the drawing tool would break into dots: whole lines of one point"""
    a=shot(sc,t,W*4,H*4,B(4),shadow=0,NOBITS=1,INK=99,**VIEW,**k)[...,3]>127
    if cut: y0,y1,x0,x1=cut; a[y0*4:y1*4,x0*4:x1*4]=0
    n=a.reshape(H,4,W,4).sum((1,3)); m=n>=need
    # where a line is two points wide only the fuller one stays
    l=np.roll(n,1,1); r=np.roll(n,-1,1); u=np.roll(n,1,0); d=np.roll(n,-1,0); steep=(np.maximum(u,d)>=need); return m&~(steep&((l>n)|(r>=n)&(r>n)))
def look(t,times): return times[[0,1,2,3,3,2,1,0][t//75]]
ET=(2,4.4,6.8,8.2)
def lid(t,L): # how far the eye is shut
    for a in L:
        if a-4<=t<a+10: return 1 if a<=t<a+6 else .5
def eye(sc,t,L,**k):
    q=lid(t,L); return raw(sc,0,B(1,2,3,4)|G_,GT=2,ET=2,LID=q,**k) if q else raw(sc,0,B(1,2,3,4)|G_,GT=look(t,ET),ET=look(t,ET),**k)
@lru_cache(None)
def SKYL(): m=lines(0,0,(85,144,86,121),LOOPK=2,CT=1,ST=120,SHAKE=.3,GT=2,ET=2); m[135:]=0; return m
def flight(t):
    k=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3); b=raw(0,t%180//LAND*LAND,B(1,2,3,4)|G_,GT=2,NOTUBE=1,**k).copy(); e=eye(0,t,(150,420),NOTUBE=1,**k); b[85:144,86:121]=e[85:144,86:121]
    b[...,:3][SKYL()]=(249,109,109); return over(b,raw(0,t,B(1,5),HOLD=1,LOOPK=2,CT=1))
LAND=int(os.environ.get('LAND','10'))
def race(t):
    k=dict(LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,GATE=0); b=raw(1,t%21//3*3,B(1,2,3)|G_,GT=2,**k).copy(); e=eye(1,t,(559,),**k); b[37:80,40:72]=e[37:80,40:72]
    return over(b,raw(1,t//24*24,B(4),EYES=0),raw(1,t,B(3),EYES=0,CT=1))
def crowd(t):
    q=(60 if t<192 else 192+3+6*((t-192)//5%3) if t<234 else 60 if t<474 else (480,540)[(t//40)%2] if t<552 else (556,560,565,570)[(t-552)//5%4]); b=raw(2,q,B(1,2,4)|G_,CT=1,MICOFF=1)
    T=open(H_+'/render/build/jokes.h').read(); w=[int(x) for x in re.findall(r'\d+',T[T.index('WIDE_OPEN'):].split('{')[1].split('}')[0])]
    t5=t//5*5; k=(min(3,w[min(299,t//2)]*4//256),t//30); u=next(u for u in range(t//30*30,t+1) if min(3,w[min(299,u//2)]*4//256)==k[0]); return over(b,raw(2,u,B(2),MICONLY=1,CT=1),raw(2,t,B(3),CT=1))
def battle(t):
    b=raw(3,300+t%30//BEAT*BEAT,B(1,2,3,6,7)|G_,CT=1); m=lines(3,t,need=1,CT=1); b=b.copy(); b[...,:3][m]=(205,205,205); return over(b,raw(3,t,B(5),CT=1))
BEAT=int(os.environ.get('BEAT','10'))
# the shadows of today's Dreamcast version: where its picture gets darker when they are on
@lru_cache(None)
def dark(sc,t,L,**k):
    a,b=(shot(sc,t,W,H,L,shadow=n,NOBITS=1,**VIEW,**k)[...,:3].astype(int) for n in (1,0)); return (b-a).sum(2)>24
def shades(sc,t):
    if sc==0: return dark(0,t,B(1,2,3,5),LOOPK=2,CT=1)
    if sc==1: return dark(1,t,B(1,3),CT=1,EYES=0)
    if sc==2: return dark(2,60 if t<480 else 480,B(1,2),CT=1)
    return dark(3,300+t%30//BEAT*BEAT,B(1,6),CT=1)
F=[flight,race,crowd,battle]
def job(q):
    o=F[q[0]](q[1])[...,:3].astype(np.uint8).copy(); m=shades(*q); o[m]=(o[m]*(.7,.62,.68)).astype(np.uint8); return o
if __name__=='__main__':
    J=[(s,t) for s in range(4) for t in range(0,600,STEP)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,J,chunksize=5))
    n=600//STEP; np.savez_compressed(HERE+'/rgb.npz',*[np.stack(R[s*n:s*n+n]) for s in range(4)])
