# gen.py OUTDIR : draws everything for the game: the lands as squares of 32 by 32 points that the CD unit's picture chip turns and scales, sheets with the things, the skies, letters, the track, sounds for the CD unit's sound chip
import sys,re,math,random,subprocess
import numpy as np
from PIL import Image,ImageDraw
from art import *
OUT=sys.argv[1]; HERE=sys.path[0]; H=["/* made by gen.py */"]; B=bytearray(); HS=["/* made by gen.py */"]
def put(n,b):
    while len(B)&1: B.append(0)
    H.append(f"#define {n} (DATA+0x{len(B):x})\n#define {n}_n {len(b)}"); B.extend(b)
def w16(l): return np.array([int(v)&0xffff for v in np.ravel(l)],">u2").tobytes()
def arr(n,v): HS.append(f"static const s16 {n}[{len(v)}]={{{','.join(str(((int(x)+32768)&65535)-32768) for x in v)}}};")
def C(h): return np.array(rgb(h),float)
def noise(w,h,cx,cy,seed):
    q=np.random.default_rng(seed).random((cy,cx)); y,x=np.mgrid[0:h,0:w].astype(float); x=x*cx/w; y=y*cy/h; xi,yi=x.astype(int),y.astype(int); f=lambda t:t*t*(3-2*t); u,v=f(x-xi),f(y-yi); X=(xi+1)%cx; Y=(yi+1)%cy
    return (q[yi,xi]*(1-u)+q[yi,X]*u)*(1-v)+(q[Y,xi]*(1-u)+q[Y,X]*u)*v
def fbm(w,h,cx,cy,seed,n=5): return sum(noise(w,h,min(w,cx<<i),min(h,cy<<i),seed+i)*.5**(i+1) for i in range(n))/(1-.5**n)
def round7(p): return np.round(np.asarray(p)/255*7)*255/7
def col9(p): v=np.round(np.asarray(p)/255*7).astype(int); return int(v[0])<<1|int(v[1])<<5|int(v[2])<<9
def palette(px,n=15):
    """n colours of the 512 that the console has"""
    q=round7(px); u,c=np.unique(q,axis=0,return_counts=True); k=np.argsort(-c)[:400]; u,c=u[k],c[k].astype(float); w=c**.6; P=[u[0]]
    while len(P)<n:
        d=((u[:,None]-np.array(P)[None])**2).sum(2).min(1); P.append(u[(d*w).argmax()])
    P=np.array(P)
    for _ in range(12):
        k=((u[:,None]-P[None])**2).sum(2).argmin(1)
        for i in range(n):
            if (k==i).any(): P[i]=(u[k==i]*w[k==i][:,None]).sum(0)/w[k==i].sum()
    return round7(P)
BY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47)
def near(a,P,dith=0):
    h,w=a.shape[:2]; a=a+np.tile(BY,(-(-h//4),-(-w//4)))[:h,:w,None]*dith; o=np.zeros((h,w),np.uint8)
    for y in range(0,h,64): o[y:y+64]=((a[y:y+64,:,None]-P[None,None])**2).sum(3).argmin(2)+1
    return o
def pack(a): a=np.asarray(a,np.uint8).reshape(-1); return (a[0::2]<<4|a[1::2]).tobytes()
def stamp(a): # a square of 16 or 32: its cells column after column
    n=a.shape[0]//8; return b"".join(pack(a[y*8:y*8+8,x*8:x*8+8]) for x in range(n) for y in range(n))
def cells(a): h,w=a.shape; return b"".join(pack(a[y:y+8,x:x+8]) for y in range(0,h,8) for x in range(0,w,8))
# ---- how the chip can turn a square: 8 ways
yy,xx=np.mgrid[0:32,0:32]
def way(o):
    c,r=xx.copy(),yy.copy()
    if o&4: c=31-c
    if o&2: c,r=31-c,31-r
    if o&1: c,r=31-r,c
    return r,c
WAYS=[way(o) for o in range(8)]
def squares(m,name,most):
    """a picture of 4096 by 4096 as a map of squares, each kept once in one of its 8 positions"""
    D={bytes(1024):(0,0)}; S=[np.zeros((32,32),np.uint8)]; M=np.zeros((128,128),int); t=m.reshape(128,32,128,32).swapaxes(1,2)
    for j in range(128):
        for i in range(128):
            b=t[j,i].tobytes()
            if b not in D:
                for o in range(7,-1,-1): D[t[j,i][WAYS[o]].tobytes()]=(len(S),o)
                S.append(t[j,i].copy()); assert (t[j,i][WAYS[0]]==t[j,i]).all()
            n,o=D[b]; M[j,i]=n*4|o<<13
    print(name,len(S),"squares"); assert len(S)<=most,len(S); put(name+"_S",b"".join(stamp(s) for s in S)); put(name+"_M",w16(M))
G=lambda s,n=8:fbm(32,32,n,n,s,3); W=np.random.default_rng(5).random((32,32)); yf,xf=yy.astype(float),xx.astype(float); tau=2*np.pi/32
def mix(a,b,t): t=np.clip(np.asarray(t),0,1)[...,None]; return C(a)*(1-t)+C(b)*t
# ---- things on a sheet of 256 by 256
def sheet(l):
    s=np.zeros((256,256,4))
    for im,x,y,w,h in l:
        a=np.asarray(im.resize((w-2,h-2),Image.LANCZOS)).astype(float); s[y+1:y+h-1,x+1:x+w-1]=a
    return s
def scene(k,land,things,most,dith=26):
    """one palette of 15 colours for the land and the things on it"""
    sh=sheet(things); op=sh[...,3]>127; smp=land[::7,::7].reshape(-1,3); r=np.random.default_rng(3); smp=smp[r.integers(0,len(smp),30000)]; t=sh[op][...,:3]; t=t[r.integers(0,len(t),26000)]
    P=palette(np.concatenate([smp,t])); a=near(land,P,dith); squares(a,f"LAND{k}",most); q=np.where(op,near(sh[...,:3],P,8),0).astype(np.uint8)
    put(f"SHEET{k}",b"".join(stamp(q[y:y+16,x:x+16]) for y in range(0,256,16) for x in range(0,256,16))); PALS.append(P); Image.fromarray(np.vstack([[0,0,0],P]).astype(np.uint8)[np.hstack([q,a[2048-128:2048+128,2048-128:2048+128]])]).save(f"{OUT}/see{k}.png")
PALS=[]
def art(f): im,d=canvas(); e=lambda a,b,c,g,k:d.ellipse((a*8,b*8,c*8,g*8),fill=rgb(k)); p=lambda k,*q:d.polygon(sc(q),fill=rgb(k)); r=lambda a,b,c,g,k,z=0:d.rounded_rectangle((a*8,b*8,c*8,g*8),z*8,fill=rgb(k)); f(e,p,r,d); return im
def hued(im,s): a=np.asarray(im); return Image.fromarray(a[...,list(s)+[3]])
def inset(im,k): o=Image.new("RGBA",(512,512)); n=int(512*k); o.paste(im.resize((n,n),Image.LANCZOS),((512-n)//2,)*2); return o
def f(e,p,r,d):
    e(20,8,44,40,"70c8f0"); e(23,10,35,26,"d0f4ff"); e(2,22,62,46,"586888"); e(4,20,60,40,"a0b4d0"); e(10,21,54,33,"d8e4f4")
    for x in (10,22,36,48): e(x,32,x+7,39,"ffd040")
    e(24,40,40,50,"ff6030"); e(28,42,36,48,"ffe060")
UFO=art(f)
def f(e,p,r,d):
    e(8,2,56,50,"d83030"); p("f0f0e8",(24,3),(40,3),(38,50),(26,50)); e(14,7,28,24,"ff8060"); p("b02028",(44,6),(54,18),(55,30),(44,48)); p("903018",(20,46),(44,46),(38,54),(26,54)); d.line(sc([(26,52),(28,58)]),fill=rgb("202020"),width=6); d.line(sc([(38,52),(36,58)]),fill=rgb("202020"),width=6); r(26,56,38,64,"a86830",1)
BALLOON=art(f)
def f(e,p,r,d):
    for x,y,q,k in ((16,38,14,"a8bcd8"),(34,40,18,"a8bcd8"),(50,40,12,"a8bcd8"),(20,32,13,"d8e4f0"),(34,28,17,"d8e4f0"),(48,35,12,"d8e4f0"),(28,24,11,"ffffff"),(38,25,11,"ffffff")): e(x-q,y-q*.8,x+q,y+q*.8,k)
CLOUD=art(f)
def f(e,p,r,d):
    q=[(32+30*math.sin(i*math.pi/5)*(1 if i%2==0 else .45),32-30*math.cos(i*math.pi/5)*(1 if i%2==0 else .45)) for i in range(10)]; p("e09018",*q); p("ffe050",*[(32+(x-32)*.75,32+(y-32)*.75) for x,y in q]); p("ffffff",*[(32+(x-32)*.35,30+(y-32)*.35) for x,y in q])
STAR=art(f)
def f(e,p,r,d): r(26,8,54,18,"40e0f0",1); r(24,8,30,46,"40e0f0"); r(48,8,54,42,"40e0f0"); e(8,38,30,56,"40e0f0"); e(32,34,54,52,"40e0f0"); e(12,41,22,48,"e0ffff"); e(36,37,46,44,"e0ffff")
NOTE=art(f)
def f(e,p,r,d):
    r(4,2,60,34,"f0f0f0",2); r(7,5,57,31,"1848b8",1); p("ffe050",(14,18),(32,8),(32,14),(50,14),(50,22),(32,22),(32,28)); r(12,34,17,64,"606068"); r(47,34,52,64,"606068")
SIGN=art(f)
def f(e,p,r,d):
    for i in range(8): r(i*8,0,i*8+8,8,"f0f0f0" if i%2 else "181818"); r(i*8,8,i*8+8,16,"181818" if i%2 else "f0f0f0")
    r(0,16,64,22,"d02030"); r(0,16,3,64,"a8a8b0"); r(61,16,64,64,"606068")
ARCH=art(f)
def f(e,p,r,d):
    for q in range(4):
        r(2+q*2,30+q*8-8,62-q*2,38+q*8,("686870","808088","9898a0","b0b0b8")[q]); g=np.random.default_rng(q)
        for i in range(11-q//2): e(5+q*2+i*5,23+q*8,9.5+q*2+i*5,28+q*8,("ffd8a0","e0a070")[i%2]); r(5+q*2+i*5,27.5+q*8,9.5+q*2+i*5,31+q*8,("d02030","ffe050","2858c8","f0f0f0","30a040")[int(g.integers(0,5))])
    r(0,8,64,14,"c02028"); r(0,8,64,10,"ff6060"); r(2,14,5,62,"606068"); r(59,14,62,62,"606068"); r(8,54,56,64,"505058")
STAND=art(f)
def f(e,p,r,d):
    r(6,0,58,4,"d0c8e0"); r(10,4,54,8,"9088a8"); r(4,58,60,64,"9088a8"); r(8,54,56,58,"d0c8e0")
    for i in range(8): r(14+i*4.5,8,18.6+i*4.5,54,("605878","9088a8","d0c8e0","f0ecff","d0c8e0","9088a8","605878","403858")[i])
    r(12,28,52,32,"c04040"); r(12,29,52,30,"ffb040")
PILLAR=art(f)
def boom(k):
    y,x=np.mgrid[0:512,0:512]-255.5; a=np.arctan2(y,x); r=np.hypot(x,y)/256; e=(.42+.17*k)*(1+.1*np.sin(a*7+k)+.07*np.sin(a*13+2*k)); hole=max(0,k-1)*.27*(1+.2*np.sin(a*5+k)); v=np.clip((e-r)/e+.25-k*.1,0,.999); F=np.array([C(c) for c in "602820 a03018 e05818 ff9828 ffd850 fffff0".split()]); im=np.zeros((512,512,4)); im[...,:3]=F[(v*6).astype(int)]; im[...,3]=((r<e)&(r>hole))*255; return Image.fromarray(im.astype(np.uint8))
def f(e,p,r,d): e(8,8,56,56,"1050c0"); e(14,14,50,50,"40a8ff"); e(22,22,42,42,"ffffff")
SHOT=art(f)
g64=lambda l:[(im,i%4*64,i//4*64,64,64) for i,im in enumerate(l) if im is not None]
# ---- 1 FLIGHT: heights at the corners of every square make coasts, woods and rocks that fit together
def terrain(v,s=0):
    n=(G(1)-.5)*.5+(G(2,16)-.5)*.35; u=v+n; wave=np.sin(xf*tau*2+np.sin(yf*tau)*1.6)+np.sin(yf*tau*3+np.sin(xf*tau*2)); q=mix("1848a0","4888d8",.3+wave*.28); q=np.where((u>.36)[...,None],mix("70b8e0","a0d8f0",W),q); q=np.where((u>.44)[...,None],mix("d8c080","f0e0a8",W),q); q=np.where((u>.62)[...,None],mix("388830","70b848",G(3)*.8+W*.35-.05),q)
    tr=np.zeros((32,32)); lg=np.zeros((32,32))
    for x,y,r in ((6,7,6),(20,4,5),(27,15,6),(12,19,7),(24,27,6),(3,28,5),(15,10,4)): d=np.hypot((xf-x+16)%32-16,(yf-y+16)%32-16)/r; k=d<1; tr=np.where(k,1,tr); lg=np.where(k,1-d*.6-((xf-x+16)%32-16+(yf-y+16)%32-16)/r*.22,lg)
    q=np.where((u>1.55)[...,None],np.where((tr>0)[...,None],mix("104820","48a040",lg),C("0c3818")),q); q=np.where((u>2.4)[...,None],mix("584c48","a89c90",G(6)*1.3-.15+(W-.5)*.3),q); return np.where((u>2.86)[...,None],mix("b8c8e0","ffffff",G(7)*1.5-.2),q)
hh=fbm(128,128,5,5,31,4); hh=(hh-hh.min())/(hh.max()-hh.min()); L=np.digitize(hh,[.36,.6,.76])
for _ in range(9): # neighbours differ by one step at most
    for a,b in ((0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)): L=np.minimum(L,np.roll(np.roll(L,a,0),b,1)+1)
T={}; land=np.zeros((4096,4096,3),np.float32); u,v=xf/32,yf/32; rr=random.Random(8)
def field(k):
    s=[mix("b89838","f0d868",(np.sin(xf*tau*8)*.5+.5)*.8+W*.2),mix("6c4420","a87440",(np.sin(yf*tau*8)*.5+.5)*.8+W*.2),mix("509030","a0d050",(np.sin((xf+yf)*tau*4)*.5+.5)*.8)][k%3]; e=(xf<2)|(yf<2); s=np.where(e[...,None],C("306828"),s)
    if k>=3:
        s=terrain(np.full((32,32),1.0))
        for x,y,c in (((4,5,"c84030"),(18,3,"e8e0d0"),(6,19,"d08030"),(20,18,"c84030")) if k<5 else ((3,3,"d8d8e8"),(17,2,"7888a8"),(3,18,"7888a8"),(18,18,"d8d8e8"))):
            b=(xf>=x)&(xf<x+10)&(yf>=y)&(yf<y+9); s=np.where(((xf>=x+2)&(xf<x+13)&(yf>=y+3)&(yf<y+12))[...,None],C("184018"),s); s=np.where(b[...,None],C(c)*np.where(yf<y+4,1.12,.75)[...,None],s)
        if k>=5: s=np.where(((xf>=14)&(xf<17)|(yf>=13)&(yf<16))[...,None],C("505058"),s)
    return np.clip(s,0,255)
FI=[field(k) for k in range(6)]; tw=noise(128,128,16,16,77)
for j in range(128):
    for i in range(128):
        c=(L[j,i],L[j,(i+1)&127],L[(j+1)&127,i],L[(j+1)&127,(i+1)&127])
        if c==(1,1,1,1) and rr.random()<.45: t=FI[(5 if tw[j,i]>.72 else 3 if tw[j,i]>.6 else rr.randrange(3))]
        else:
            if c not in T: T[c]=np.clip(terrain((c[0]*(1-u)+c[1]*u)*(1-v)+(c[2]*(1-u)+c[3]*u)*v),0,255)
            t=T[c]
        land[j*32:j*32+32,i*32:i*32+32]=t
FS=hued(ship(0),(1,0,2)); scene(0,land,g64([inset(UFO,.72),inset(FS,.72),CLOUD,BALLOON,inset(ship(0),.8),hued(BALLOON,(2,1,0)),inset(hued(UFO,(2,1,0)),.72),None,boom(0),boom(1),boom(2),boom(3)]),192)
# ---- 2 RACE: a track of straight pieces and bends of 512 by 512
gr=mix("2c7c2c","5cb044",G(3)*.8+W*.4-.1); gr2=mix("388c30","74c050",G(9)*.8+W*.4-.1)
def road(d,s): # d: how far from the middle, s: along it
    n=d.shape[0]; t=lambda a:np.tile(a,(n//32,n//32,1)); w=np.tile(W,(n//32,n//32)); a=t(gr); a=np.where((np.abs(d)<76)[...,None],t(mix("a08850","c8b070",W)),a); k=(s//16).astype(int)%2; a=np.where((np.abs(d)<66)[...,None],np.where((k>0)[...,None],C("d82828"),C("f4f4f0")),a); a=np.where((np.abs(d)<58)[...,None],C("5c5c66")*(.88+w*.24)[...,None],a); a=np.where((np.abs(np.abs(d)-53)<2)[...,None],C("f4f4f0"),a); return np.where(((np.abs(d)<2.5)&(s%64<32))[...,None],C("ffe050"),a)
Y,X=np.mgrid[0:512,0:512]+.5; ST=road(X-256,Y); R_=np.hypot(X-512,Y-512); CU=road(R_-256,np.arctan2(512-Y,512-X)/(np.pi/2)*384)
grass=np.tile(gr,(16,16,1)); land=np.tile(grass,(8,8,1)).astype(np.float32); rr=random.Random(4)
fl=[gr.copy(),gr.copy(),gr2]; 
for q,c in ((0,"ffe050"),(1,"f4f4f0")):
    for _ in range(9): x,y=rr.randrange(1,30),rr.randrange(1,30); fl[q][y:y+2,x:x+2]=C(c)
wt=mix("2060b8","58a0e0",.4+.3*np.sin(xf*tau*2+np.sin(yf*tau)*1.6)); nn=noise(128,128,12,12,5)
for j in range(128):
    for i in range(128):
        k=rr.random(); t=fl[0] if k<.06 else fl[1] if k<.12 else fl[2] if nn[j,i]>.6 else None
        if t is not None: land[j*32:j*32+32,i*32:i*32+32]=t
PATH="1,6 1,5 1,4 1,3 2,3 2,2 2,1 3,1 4,1 4,2 5,2 5,1 6,1 6,2 6,3 6,4 5,4 4,4 4,5 5,5 6,5 6,6 5,6 4,6 3,6 2,6"; PATH=[tuple(map(int,p.split(","))) for p in PATH.split()]; pts=[]
for i,(cx,cy) in enumerate(PATH):
    a=PATH[i-1]; b=PATH[(i+1)%len(PATH)]; e=(a[0]-cx,a[1]-cy); o=(b[0]-cx,b[1]-cy); im=None
    if e[0]==-o[0] and e[1]==-o[1]: im=ST if e[0]==0 else np.rot90(ST); m=64; q=[(256+e[0]*256*(1-t)+o[0]*256*t,256+e[1]*256*(1-t)+o[1]*256*t) for t in np.arange(m)/m]
    else:
        s={(0,1),(1,0)}; k=0; 
        while s!={e,o}: s={(y,-x) for x,y in s}; k+=1 # the same turn as np.rot90
        im=np.rot90(CU,k); c=(256+(e[0]+o[0])*256,256+(e[1]+o[1])*256); a0=math.atan2(256+e[1]*256-c[1],256+e[0]*256-c[0]); a1=math.atan2(256+o[1]*256-c[1],256+o[0]*256-c[0]); d=(a1-a0+math.pi)%(2*math.pi)-math.pi; m=50; q=[(c[0]+256*math.cos(a0+d*t),c[1]+256*math.sin(a0+d*t)) for t in np.arange(m)/m]
    
    for y in range(0,512,32): # only squares with road on them, the others keep their flowers
        for x in range(0,512,32):
            g_=im[y:y+32,x:x+32]
            if ((g_[...,1]-g_[...,0])<30).any(): land[cy*512+y:cy*512+y+32,cx*512+x:cx*512+x+32]=im[y:y+32,x:x+32]
    pts+=[(cx*512+x,cy*512+y) for x,y in q]
q=np.array(pts); dq=np.roll(q,-1,0)-np.roll(q,1,0); an=np.unwrap(np.arctan2(dq[:,1],dq[:,0])); n=len(q); ex=np.concatenate([an-(an[-1]-an[0]+0)+0 if 0 else an-round((an[-1]-an[0])/(2*np.pi))*2*np.pi,an,an+round((an[-1]-an[0])/(2*np.pi))*2*np.pi]); ker=np.exp(-(np.arange(-24,25)/11.)**2); sm=np.convolve(ex,ker/ker.sum(),"same")[n:2*n]
arr("PATH",[v for i in range(n) for v in (round(q[i,0]),round(q[i,1]),round(sm[i]*512/np.pi)&1023,round(an[i]*512/np.pi)&1023)]); HS.append(f"#define PATH_n {n}"); print("track",n,"places")
tr=[]; rr=random.Random(6)
while len(tr)<150:
    i=rr.randrange(n); sd=rr.choice((-1,1)); o=rr.choice((92,100,120,150,190)); x=q[i,0]-math.sin(an[i])*o*sd; y=q[i,1]+math.cos(an[i])*o*sd
    if np.hypot(q[:,0]-x,q[:,1]-y).min()<86 or any(np.hypot(x-a,y-b)<30 for a,b,_ in tr): continue
    tr.append((x,y,rr.choice((0,0,0,1,1,2,3))))
arr("TREES",[v for x,y,k in tr for v in (round(x),round(y),k)])
def fir():
    im,d=canvas(); d.rectangle((29*8,54*8,35*8,64*8),fill=rgb("704020"))
    for k in range(6): w=25-k*3.4; y0=2+(5-k)*8.6; d.polygon(sc([(32,y0),(32+w,y0+17),(32-w,y0+17)]),fill=rgb(("0c4020","105028","146030","187038","208040","30a050")[k])); d.polygon(sc([(32,y0),(32-w*.3,y0+17),(32-w,y0+17)]),fill=rgb(("186030","207038","288040","309048","38a050","50c060")[k]))
    return im
scene(1,land,g64([car(),hued(car(),(2,1,0)),hued(car(),(0,0,2)),hued(car(),(1,0,1)),tree(),fir(),SIGN,STAND,None,None,None,None,inset(car(),.8)])+[(ARCH,0,128,128,64)],192,0)
# ---- 3 CROWD: a dance floor
def tile32(k):
    d=np.hypot(xf-15.5,yf-15.5); a=np.arctan2(yf-15.5,xf-15.5); c=[("6c30a0","9858d0"),("a83078","e060a8"),("2858b0","5898e8"),("208878","50c8b0")][k%4]; s=mix(c[0],c[1],.35+W*.3+(d<13)*.2); m=[d<9,np.abs(d-10)<2.2,d<13*(.62+.35*np.cos(a*5)),np.maximum(abs(xf-15.5),abs(yf-15.5))<8,abs(xf-15.5)+abs(yf-15.5)<11][k%5]
    s=np.where(m[...,None],mix("f0c840","fff0a0",1-d/14),s); e=(xf<1)|(yf<1)|(xf>30)|(yf>30); return np.where(e[...,None],C("281848"),s)
TI=[tile32(k) for k in range(20)]; land=np.zeros((4096,4096,3),np.float32)
for j in range(128):
    for i in range(128):
        x,y=i%32-15.5,j%32-15.5; r=max(abs(x),abs(y)); k=int(r*3+(i%32//2^j%32//2)%2*5)%20 if int(r)%3 else int(np.hypot(x,y))%20; land[j*32:j*32+32,i*32:i*32+32]=TI[k]
scene(2,land,g64([critter(k) for k in range(4)]+[hued(critter(k),(2,1,0)) for k in range(4)]+[inset(STAR,.72),inset(NOTE,.8),inset(crystal(0),.72),inset(crystal(1),.72)]+[hued(critter(k),(1,0,1)) for k in range(4)]),192,14)
# ---- 4 BATTLE: a hall
def plate(k):
    b=C("586480")*(.8+G(4)*.35)[...,None]; e=np.ones((32,32)); e[:2]=1.4; e[:,:2]=1.3; e[-2:]=.5; e[:,-2:]=.55; b=b*e[...,None]
    for y,x in ((5,5),(5,25),(25,5),(25,25)): b[y:y+2,x:x+2]*=1.6
    if k==1: b[8:24:4,6:26]=C("202838"); b[9:24:4,6:26]=C("303c54")
    if k==2: s=((xx+yy)//8)%2; m=(yy>7)&(yy<24); b=np.where(m[...,None],np.where((s>0)[...,None],C("e0b020"),C("202028")),b)
    if k==3: d=np.hypot(xf-15.5,yf-15.5); b=np.where((d<11)[...,None],mix("e0ffff","1880c8",d/11),b)
    if k==4: b=C("282c40")*(.8+G(6)*.5)[...,None]*e[...,None]
    if k==5: d=np.maximum(abs(xf-15.5),abs(yf-15.5)); b=np.where((d<11)[...,None],mix("ffe0a0","c03818",d/12),b)
    return np.clip(b,0,255)
PL=[plate(k) for k in range(6)]; rr=random.Random(2); base=[[0]*16 for _ in range(16)]
for j in range(16):
    for i in range(16): base[j][i]=2 if j in (0,15) and 0<i<15 else 5 if (i,j) in ((4,4),(11,11)) else 3 if (i,j) in ((4,11),(11,4)) else 1 if i in (7,8) and j%2 else 4 if (i//2+j//2)%2 else 0
land=np.zeros((4096,4096,3),np.float32)
for j in range(128):
    for i in range(128): k=base[j%16][i%16]; k=rr.choice((0,4,1)) if k in (0,4) and rr.random()<.12 else k; land[j*32:j*32+32,i*32:i*32+32]=PL[k]
scene(3,land,g64([robot(0),robot(1),hued(robot(0),(0,2,1)),SHOT,boom(0),boom(1),boom(2),boom(3),inset(crystal(0),.72)])+[(PILLAR,128,128,64,128)],192)
# ---- behind: 256 by 48 points in at most 128 cells, one palette
def hills(c0,c1,ls,seed,stars=0):
    y,x=np.mgrid[0:48,0:256].astype(float); im=mix(c0,c1,y/44)
    if stars: g=np.random.default_rng(seed); 
    for k in range(stars): im[int(g.integers(0,30)),int(g.integers(0,256))]=C("ffffff")
    for base,amp,cx,cc,sn in ls:
        r=fbm(256,1,cx,1,seed+base,5)[0]; top=base-(r-.35)*amp; f=np.clip(.75+(np.roll(r,-2)-np.roll(r,2))[None]*7+(fbm(256,48,32,8,seed+2,3)-.5)*.6,.5,1.3); m=C(cc)*f[...,None]; m=np.where(((y-top<5+4*np.sin(x/3))&(sn>0))[...,None],C("f0f4ff")*np.clip(f*.4+.6,0,1)[...,None],m); im=np.where((y>top)[...,None],m,im)
    return np.clip(im,0,255)
def town():
    y,x=np.mgrid[0:48,0:256].astype(float); im=mix("281050","f07038",y/40); g=np.random.default_rng(4)
    for c,lo,hi in (("5c2c58",8,26),("281838",18,36)):
        X=0
        while X<256: w=int(g.integers(2,5))*8; t=int(g.integers(lo,hi)); b=(x>=X)&(x<X+w-1)&(y>=t); im=np.where(b[...,None],C(c),im); win=b&(x%4<2)&(y%5<2)&(y>t+2); im=np.where((win&(noise(256,48,64,10,int(c[:1])+t)>.55))[...,None],C("ffd070"),im); X+=w
    return im
def lamps():
    y,x=np.mgrid[0:48,0:256].astype(float); im=mix("10081c","3c1858",y/30)
    for i in range(8): cx=16+i*32; d=np.abs(x-cx)-(y*.35); im=np.where(((d<0)&(y>8))[...,None],im+C(("602060","206060","605020","204080")[i%4])*(.9-y/70)[...,None],im); im=np.where((np.hypot(x-cx,y-6)<6)[...,None],C(("ff80ff","80ffff","ffe080","80b0ff")[i%4]),im)
    return np.clip(im,0,255)
def pipes():
    y,x=np.mgrid[0:48,0:256].astype(float); return np.where((x%64<8)[...,None],mix("202838","8898b8",1-np.abs(x%64-3)/5),mix("141824","485470",np.abs((y%16)-6)/-10+1))
def back(k,im):
    P=palette(im.reshape(-1,3)); a=near(im,P,20); T={}; o=[]; m=[]
    c=a.reshape(6,8,32,8).swapaxes(1,2).reshape(192,64)
    for t in c:
        b=t.tobytes()
        if b not in T: T[b]=len(o); o.append(pack(t))
        m.append(T[b])
    print("back",k,len(o),"cells"); assert len(o)<=128; put(f"BACK{k}_T",b"".join(o)); put(f"BACK{k}_M",w16([v for v in m])); PB.append(P)
PB=[]
back(0,hills("3868c8","d0e4f8",((26,26,4,"8098c8",1),(38,22,7,"4c7090",0)),40)); back(1,town()); back(2,lamps()); back(3,pipes())
# ---- palettes: the turned picture, the back, small lights, names and letters
SP=[C(c) for c in "ffffff ffe050 ff9030 e04020 50d0ff 2070e0 80ff90 ff80d0".split()]+[C("101828"),C("ffd040"),C("405068")]+[C("000000")]*4; PG=[[C("101828"),C(c)] for c in "ffffff ffd040 50d0ff 60e080".split()]
pal4=lambda l:w16([col9(p[i]) if i<len(p) else 0 for p in l for i in range(16)])
for k in range(4): put(f"PAL{k}",pal4([[C("000000"),*PALS[k]],[C("000000"),*PB[k]],[C("000000"),*SP],[C("000000"),*SP]]))
put("PALPAGE",pal4(PG))
# ---- letters
F=[list(map(int,x.split(","))) for x in re.findall(r"\{((?:\d+,){11}\d+)\}",subprocess.run([sys.executable,HERE+"/letters.py"],capture_output=True,text=True).stdout)]; assert len(F)==64
bit=lambda c:np.array([[F[ord(c)-32][2+y]>>x&1 for x in range(8)] for y in range(8)],np.uint8); al=[bit(chr(32+i)) for i in range(64)]
put("LETTERS",b"".join(map(pack,al))); z=np.zeros((4,8),np.uint8); put("HALVES",b"".join(pack(np.vstack([z,a[:4]])) for a in al)+b"".join(pack(np.vstack([a[4:],z])) for a in al)); put("LARGE",b"".join(cells(np.kron(bit(c),np.ones((2,2),np.uint8))) for c in "SEGA CDBENCHMARK"))
nm=b""
for t in ("FLIGHT","RACE","CROWD","BATTLE"):
    a=np.zeros((16,64),np.uint8); a[1:13,:len(t)*8+4]=9
    for i,c in enumerate(t): b=bit(c); a[3:11,2+i*8:10+i*8][b>0]=1
    nm+=b"".join(pack(a[y:y+8,k+x:k+x+8]) for k in (0,32) for x in range(0,32,8) for y in (0,8))
put("NAMES",nm)
# small lights: 8 sizes and colours of one cell
q=[]
for k in range(8):
    d=np.hypot(*(np.mgrid[0:8,0:8]-3.5)); r=(1.2,2.2,3.2,3.9)[k&3]; c=(1,2) if k<4 else (5,6); q.append(np.where(d<r*.5,1,np.where(d<r*.8,c[0]+(k>=4)*0,np.where(d<r,c[1],0))).astype(np.uint8))
put("LIGHTS",b"".join(map(pack,q)))
# ---- tables for the CD unit's processor
arr("SINE",[round(16383*math.sin(i*2*math.pi/1024)) for i in range(1280)])
arr("PITCH",[round(1024*261.6*64/16276*2**(v/12)) for v in range(-36,25)])
# ---- sounds: 16,276 a second, 8 bits, sign and size, 255 ends a sound
RT=16276; S=bytearray(b"\0"*32+b"\xff"*32); rg=np.random.default_rng(3); t=lambda s:np.arange(int(s*RT))/RT
def snd(n,x,loop=None):
    while len(S)&255: S.append(0)
    a=len(S); v=np.clip(np.round(np.asarray(x)*126),-126,126).astype(int); S.extend(int(k)|128 if k>=0 else -int(k) for k in v); lp=0 if loop is None else a+loop; S.extend(b"\xff"*32); HS.append(f"#define S_{n} 0x{a:x}\n#define L_{n} 0x{lp:x}")
a=t(.26); snd("KICK",np.sin(2*np.pi*(46*a+9*(1-np.exp(-a/.03))))*np.exp(-a/.11)); a=t(.2); snd("SNARE",(rg.uniform(-1,1,len(a))*.8+np.sin(2*np.pi*190*a)*.5)*np.exp(-a/.05)); a=t(.05); r=rg.uniform(-1,1,len(a)+1); snd("HAT",(r[1:]-r[:-1])*.5*np.exp(-a/.014)); a=t(.7); snd("BANG",np.convolve(rg.normal(0,1,len(a)),np.ones(8)/3.2,"same")*np.exp(-a/.18))
cy=64; a=np.arange(cy*40); e=np.concatenate([np.linspace(1,.5,cy*24),np.full(cy*16,.5)]); snd("BASS",sum(np.sin(2*np.pi*a*k/cy)*.6/k for k in (1,2,3,4,5))*e,cy*24) # 64 numbers a wave
a=np.arange(64*96); snd("PAD",sum(np.sin(2*np.pi*a*(k*96+d)/len(a)+k)*g/2.4 for k,g in ((1,1),(2,.6),(3,.35),(5,.2)) for d in (-1,1))*np.minimum(1,.999),0)
a=t(.5); snd("CLAP",rg.uniform(-1,1,len(a))*(np.exp(-a/.012)+np.exp(-np.abs(a-.02)/.01)+.35*np.exp(-a/.09))*.5)
print("sounds",len(S)); assert len(S)<=65536; S+=b"\xff"*(-len(S)%4096); put("SOUNDS",S); HS.append(f"#define SOUND_BLOCKS {len(S)//4096}")
open(OUT+"/data.bin","wb").write(B); print("pictures and tables",len(B))
open(OUT+"/gen.h","w").write("\n".join(H)+"\n"); open(OUT+"/gensub.h","w").write("\n".join(HS)+"\n")
