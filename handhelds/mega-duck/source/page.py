# page.py : title and result page with their words, the small bar into every picture. Writes b0..b3 (scenes), b4 (title), b6 (results)
import numpy as np,sys,re
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
out=sys.argv[1]
F=[list(map(int,m.split(','))) for m in re.findall(r'\{([\d,]+)\}',open('font.h').read())]; F=[f for f in F if len(f)==12]; assert len(F)==96
def text(a,x,y,s,c,adv=7,shade=None,k=1):
    for ch in s:
        g=F[ord(ch)-32]
        for j in range(12):
            for i in range(8):
                if g[j]>>i&1:
                    for q in range(k):
                        for p in range(k):
                            X,Y=x+i*k+p,y+j*k+q
                            if 0<=X<160 and 0<=Y<144:
                                if shade is not None: a[min(143,Y+1),min(159,X+1)]=shade
        for j in range(12):
            for i in range(8):
                if g[j]>>i&1:
                    for q in range(k):
                        for p in range(k):
                            X,Y=x+i*k+p,y+j*k+q
                            if 0<=X<160 and 0<=Y<144: a[Y,X]=c(j*k+q) if callable(c) else c
        x+=(adv if adv else (4 if ch==' ' else max([i for j in range(12) for i in range(8) if g[j]>>i&1])+2))*k
    return x
mid=lambda s,adv=7: 80-(len(s)*adv-1)//2
def L(c): return [int(255*min(1,(c[0]*.4+c[1]*.5+c[2]*.1)/255*1.2))]*3
BONE,ROSE=(240,228,200),(224,112,140)
name='MEGA DUCK'; ver='VERSION 2'
# ---- title
a=np.fromfile('f4.raw',np.uint8).reshape(-1,144,160,3).copy()
# the flat colours one by one: dark evening, cat light grey, golden string and band white, ears and nose dark grey
M=np.zeros(a.shape[:3],np.uint8); R,G,B=[a[...,k].astype(int) for k in range(3)]
M[(R>90)]=85; M[(R>200)&(B<80)]=170; M[(R>150)&(G>150)]=255; M[(R>240)&(G>190)]=255; M[(R>200)&(B>120)&(G<130)]=85; M[(G>150)&(R<60)]=170; a=np.repeat(M[...,None],3,3)
def logo(p):
    w='PurMark'; x0=80-49; y0=2; dark=(0,0,0)
    gold=lambda r:(255,)*3
    for i,ch in enumerate(w): text(p,x0+i*14,y0,ch,gold,7,dark,2)
    im=Image.fromarray(p); d=ImageDraw.Draw(im); m=x0+42; f=(255,)*3; n=(120,)*3
    y=y0+5; d.polygon([(m-1,y),(m+4,y),(m,y-5)],fill=f); d.polygon([(m+6,y),(m+11,y),(m+10,y-5)],fill=f); d.point([(m+1,y-1),(m+1,y-2),(m+2,y-1),(m+8,y-1),(m+9,y-1),(m+9,y-2)],fill=n); return np.array(im)
for i in range(len(a)):
    p=logo(np.concatenate([a[i][6:],np.repeat(a[i][-1:],6,0)]).copy()); D=(0,0,0)
    text(p,mid('EMULATION BENCHMARKS'),24,'EMULATION BENCHMARKS',L(BONE),7,D); text(p,mid(name),113,name,L(BONE),7,D); text(p,mid('YOU ARE BEING MEASURED'),124,'YOU ARE BEING MEASURED',[170]*3,7,D); text(p,3,134,ver,[170]*3,7,D); a[i]=p
a.tofile(out+'4.raw')
# ---- results: the mouth, a panel, places for numbers (8 points wide) filled with an 8 for now
a=np.fromfile('f6.raw',np.uint8).reshape(144,160,3).copy(); a[(a.sum(2)==0)]=(170,84,96)
l=np.clip((a@np.array([.35,.55,.1])/255)**.8*1.05,0,1); a=np.repeat((l*255)[...,None],3,2).astype(np.uint8)
im=Image.fromarray(a); d=ImageDraw.Draw(im); d.rectangle([4,5,155,138],fill=tuple(L(ROSE))); d.rectangle([4,6,155,137],fill=(0,)*3); a=np.array(im)
H=(255,)*3; W=(255,)*3; G=(170,)*3
text(a,9,8,'YOU HAVE BEEN MEASURED',H,0)
text(a,8,22,'SCENE',G); text(a,72,22,'FPS',G); text(a,108,22,'LOWEST',G,0)
for i,n in enumerate(['FLIGHT','RACE','CROWD','BATTLE']): text(a,8,33+i*12,n,W)
text(a,8,82,'42.2 SECONDS',W); text(a,96,82,'= 100 %',H)
text(a,8,95,'SAME RUN',G); text(a,8,95,'SAME RUN',G)
text(a,8,107,'SHOULD BE',G)
w=text(a,8,122,name+', '+ver,G,0); print('last line ends at',w)
FIELD=[]
for i in range(4): FIELD+=[(72+8*k,33+i*12,1) for k in range(4)]+[(120+8*k,33+i*12,2) for k in range(2)]
for r in (0,1): FIELD+=[(80+8*k,95+r*12,2) for k in range(8)]
for x,y,c in FIELD: text(a,x,y,'8',H if c==1 else W)
a.tofile(out+'6.raw')
# ---- the bar
for p in range(4):
    a=np.fromfile(f'h{p}.raw',np.uint8).reshape(-1,144,160,3).copy()
    for i in range(len(a)):
        a[i,9:13,124:154]=0; n=min(28,i*28//600); a[i,10:12,125:125+n]=255
    a.tofile(f'{out}{p}.raw')
