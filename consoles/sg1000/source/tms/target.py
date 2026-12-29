"""target.py : what the console should show, a picture for every STEP steps of each scene, as colour numbers -> pictures.npz"""
from conv import *; import re,pickle
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
B=lambda *a:sum(1<<i for i in a); G_=1<<16; W,H=256,192
STEP=int(os.environ.get('STEP','6'))
@lru_cache(None)
def raw(*a,**k): return shot(a[0],a[1],W,H,a[2],shadow=0,NOBITS=1,**k)
def over(b,*fs):
    o=b[...,:3].copy()
    for f in fs: m=f[...,3]>127; o[m]=f[...,:3][m]
    return o
def lines(sc,t,cut=None,need=2,**k):
    """thin strings that the drawing tool would break into dots: whole lines of one point"""
    a=shot(sc,t,W*4,H*4,B(4),shadow=0,NOBITS=1,INK=99,**k)[...,3]>127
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
def SKYL(): m=lines(0,0,(80,132,170,230),LOOPK=2,CT=1,ST=120,SHAKE=.3,GT=2,ET=2); m[126:]=0; return m
def flight(t):
    k=dict(LOOPK=2,CT=1,ST=120,SHAKE=.3); b=raw(0,t%180//LAND*LAND,B(1,2,3,4)|G_,GT=2,NOTUBE=1,**k).copy(); e=eye(0,t,(150,420),NOTUBE=1,**k); b[80:132,170:230]=e[80:132,170:230]
    b[...,:3][SKYL()]=(249,109,109); return over(b,raw(0,t,B(1,5),HOLD=1,LOOPK=2,CT=1))
LAND=int(os.environ.get('LAND','10'))
def race(t):
    k=dict(LOOPK=3,CT=1,ST=120,SHAKE=.3,CAR=99,GATE=0); b=raw(1,t%21//3*3,B(1,2,3)|G_,GT=2,**k).copy(); e=eye(1,t,(559,),**k); b[36:72,86:140]=e[36:72,86:140]
    return over(b,raw(1,t//24*24,B(4),EYES=0),raw(1,t,B(3),EYES=0,CT=1))
def crowd(t):
    q=(60 if t<192 else 192+3+6*((t-192)//5%3) if t<234 else 60 if t<474 else (480,540)[(t//40)%2] if t<552 else (556,560,565,570)[(t-552)//5%4]); b=raw(2,q,B(1,2,4)|G_,CT=1,MICOFF=1)
    T=open('../render/build/jokes.h').read(); w=[int(x) for x in re.findall(r'\d+',T[T.index('WIDE_OPEN'):].split('{')[1].split('}')[0])]
    t5=t//5*5; k=(min(3,w[min(299,t//2)]*4//256),t//30); u=next(u for u in range(t//30*30,t+1) if min(3,w[min(299,u//2)]*4//256)==k[0]); return over(b,raw(2,u,B(2),MICONLY=1,CT=1),raw(2,t,B(3),CT=1))
def battle(t):
    b=raw(3,300+t%30//BEAT*BEAT,B(1,2,3,6,7)|G_,CT=1); m=lines(3,t,need=1,CT=1); b=b.copy(); b[...,:3][m]=(205,205,205); return over(b,raw(3,t,B(5),CT=1))
BEAT=int(os.environ.get('BEAT','10'))
# the shadows of today's Dreamcast version: where its picture gets darker when they are on
@lru_cache(None)
def dark(sc,t,L,**k):
    a,b=(shot(sc,t,W,H,L,shadow=n,NOBITS=1,**k)[...,:3].astype(int) for n in (1,0)); return (b-a).sum(2)>24
DARKER=np.array([0,1,12,12,1,4,1,4,6,6,6,10,1,1,6,14])
def shades(sc,t,T):
    if sc==0: m=dark(0,t,B(1,2,3,5),LOOPK=2,CT=1)
    elif sc==1: m=dark(1,t,B(1,3),CT=1,EYES=0)
    elif sc==2: m=dark(2,60 if t<480 else 480,B(1,2),CT=1)
    else: m=dark(3,300+t%30//BEAT*BEAT,B(1,6),CT=1)
    return np.where(m,(np.where((T==R2)|(T==R3),R1,T) if sc==2 else DARKER[T]),T)
def near(im,c,d=9): return (np.abs(im[...,:3].astype(int)-c)<=d).all(2)
def clean(sc,im,T):
    """the drawing tool's hard light steps on the road and the ground are not in the Dreamcast's picture; and the eyes in the sky: white, green, black"""
    T=T.copy()
    if sc==1: m=near(im,(179,74,82)); m[:80]=0; T[m]=R3
    if sc==1: q=T[46:67,132:192]; q[q==MA]=K
    if sc==0: m=near(im,(179,76,82)); m[:126]=0; T[m]=R3
    if sc<2:
        y0,y1,x0,x1=((80,132,170,230),(36,72,86,140))[sc]; q=im[y0:y1,x0:x1,:3].astype(int); r,g,b=q[...,0],q[...,1],q[...,2]; t=T[y0:y1,x0:x1]
        t[(r>235)&(g>165)&(b>90)]=WH; t[(g>r+8)|((g>=r-14)&(g>b+20)&(r<215))]=G; t[(r<150)&(g<75)&(t!=K)&(r>g+20)&(b<50)]=K
    return T
F=[flight,race,crowd,battle]
def specks(t,n=3):
    """lonely black points (what is left of a line that the tool broke) go"""
    t=t.copy(); k=t==1; seen=~k; ys,xs=np.where(k)
    P=np.pad(k,1).astype(int); nb=sum(np.roll(np.roll(P,a,0),b,1) for a in (-1,0,1) for b in (-1,0,1) if a or b)[1:-1,1:-1]
    for y,x in zip(*np.where(k&(nb<n))):
        if seen[y,x]: continue
        st=[(y,x)]; seen[y,x]=1; L=[]
        while st and len(L)<=n:
            a,b=st.pop(); L.append((a,b))
            for c in range(max(0,a-1),min(H,a+2)):
                for d in range(max(0,b-1),min(W,b+2)):
                    if k[c,d] and not seen[c,d]: seen[c,d]=1; st.append((c,d))
        if len(L)<=n and not st:
            for a,b in L:
                v=[t[c,d] for c,d in ((a,b-1),(a,b+1),(a-1,b),(a+1,b)) if 0<=c<H and 0<=d<W and t[c,d]!=1]
                if v: t[a,b]=max(set(v),key=v.count)
    return t
def job(q):
    im=F[q[0]](q[1]); t=shades(q[0],q[1],clean(q[0],im,idx(im,q[0]))).astype(np.uint8)
    if q[0]==2: # the audience opens its eyes: they are too small to survive the two colours of 8 points, so each gets 2 by 2
        g=im[...,1].astype(int); r=im[...,0].astype(int); eye=(g>170)&(r<g+40); eye[:128]=0
        for y,x in zip(*np.where(eye)): t[y:y+2,x:x+2]=WH if r[y,x]>170 else G
    t=specks(t) if q[0]<2 else t; t[10:12,196:244]=1; t[10:12,196:196+min(48,(q[1]+STEP)*48//600)]=11; t[8:16,192:248]=np.where(t[8:16,192:248]==11,11,t[8:16,192:248]) ; return t
if __name__=='__main__':
    J=[(s,t) for s in range(4) for t in range(0,600,STEP)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,J,chunksize=5))
    n=600//STEP; np.savez_compressed('pictures.npz',*[np.stack(R[s*n:s*n+n]) for s in range(4)])
