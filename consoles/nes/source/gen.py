# gen.py : draws everything the game shows and calculates its tables: assets.h, chr.bin (the pictures of the cartridge), notes.s. Own drawings, made by the lines below
import math,random,re,sys,subprocess,numpy as np
from cat import *
from PIL import Image
OUT_=["/* made by gen.py */"]; CHR=[]; BANK={}; LOOK={} # LOOK: only for looking at the drawings: see look.py
def arr(n,t,v,at=""): v=list(v); OUT_.append(f"static const {t} {at} {n}[{len(v)}]={{{','.join(str(int(x)) for x in v)}}};")
def bank(name,b):
    """a piece of the picture memory, in steps of 1 KB"""
    b=bytes(b); b+=bytes(-len(b)%1024)
    if name.startswith("t_") and len(CHR)&1: CHR.append(bytes(1024)) # the chip takes these in pieces of 2 KB
    BANK[name]=len(CHR); CHR.extend(b[i:i+1024] for i in range(0,len(b),1024)); OUT_.append(f"#define B_{name} {BANK[name]}"); print(f"{name:10s} at {BANK[name]:3d}, {len(b)//1024} KB",file=sys.stderr)
W8=np.array([128,64,32,16,8,4,2,1])
def code(t): return bytes(((t&1)*W8).sum(1).astype("u1"))+bytes(((t>>1)*W8).sum(1).astype("u1")) # 8 by 8 numbers from 0 to 3 -> 16 bytes
def cells(a): h,w=a.shape; return a.reshape(h//8,8,w//8,8).transpose(0,2,1,3).reshape(-1,8,8)
def allc(a): return b"".join(code(t) for t in cells(a))
def tall(a): h,w=a.shape; return b"".join(code(a[y+k:y+k+8,x:x+8]) for y in range(0,h,16) for x in range(0,w,8) for k in (0,8)) # things in front: 8 by 16 each
def few(C,n,fix=0):
    """cells C to at most n different ones: the most alike are made the same. The first is always empty"""
    U=[np.zeros((8,8),np.uint8)]; idx=[]; cnt=[9999]; key={U[0].tobytes():0}
    for c in C:
        k=c.tobytes()
        if k not in key: key[k]=len(U); U.append(c); cnt.append(0)
        idx.append(key[k]); cnt[key[k]]+=1
    U=np.array(U); m=len(U); cnt=np.array(cnt,float); idx=np.array(idx); full=m
    if m>n:
        lum=np.array([0,1,2,3.2]); F=lum[U].reshape(m,64); B=np.stack([F.reshape(m,8,8)[:,y:y+4,x:x+4].mean((1,2)) for y in (0,4) for x in (0,4)],1)
        D=((F[:,None]-F[None])**2).sum(2)+16*((B[:,None]-B[None])**2).sum(2)*2; np.fill_diagonal(D,1e9); to=np.arange(m); live=np.ones(m,bool)
        while live.sum()>n:
            K=D*np.minimum(cnt[:,None],cnt[None]); K[~live]=1e12; K[:,~live]=1e12; i,j=divmod(int(K.argmin()),m); 
            if cnt[i]<cnt[j]: i,j=j,i
            to[to==j]=i; cnt[i]+=cnt[j]; live[j]=False
        new=np.cumsum(live)-1; idx=new[to[idx]]; U=U[live]
    print("   cells",len(C),"different",full,"kept",len(U),file=sys.stderr); return b"".join(code(u) for u in U),idx,U
BAY=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32
def bayer(h,w): return np.tile(BAY,(h//4+1,w//4+1))[:h,:w]
def ramp(a,y0,y1,c,x0=0,x1=None): # from nothing at y0 to colour c at y1
    h,w=a.shape; x1=x1 or w; y=np.arange(h)[:,None]; t=np.clip((y-y0)/(y1-y0),0,1); m=(t>bayer(h,w)); m[:,:x0]=False; m[:,x1:]=False; a[m]=c
# ---- letters: 8 by 8 for the pages
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
FONT=[np.array([[F[i][2+y]>>x&1 for x in range(8)] for y in range(8)],np.uint8) for i in range(64)]; Z=np.zeros((8,8),np.uint8)
bank("font",b"".join(code(f) for f in FONT)+b"".join(code(np.vstack([Z[:4],f[:4]])) for f in FONT)+b"".join(code(np.vstack([f[4:],Z[:4]])) for f in FONT)) # whole, and the upper and lower half for lines of text that stand between two rows
bank("dark",code(np.ones((8,8),np.uint8))*64)
UP=144 # height of the upper part of a scene; below it 88 lines that move by themselves
# ---- FLIGHT: every head comes out of the mouth of the one before, for ever
Q=.60; PH=16
def tower(t):
    P=Pic(128,96); H=[]
    for k in range(-1,7): z=Q**(k+1-t); H.append((66+math.sin(k*2.2-t*2.2+1)*7*min(1,z),8+120*z-6*z,58*z))
    for k in range(len(H)-1,-1,-1):
        x,y,s=H[k]
        if s<1.2: continue
        head(P,x,y,s,mouth=.75,roll=.10*math.sin((k-t)*2.2),lid=.5,simple=s<30,whisk=1 if s>9 else 0,stripes=s>9)
        if k+1<len(H): # its neck: out of the mouth, round the side, up to the next head
            u,v,r=H[k+1]; L=bez([(x,y+s*.72),(x+s*1.5,y+s*.95),(x+s*1.45,y-s*.75),(u,v+r*.55)],18)
            for w,c in ((r*.62+1.3,INK),(r*.62-.7,FUR)):
                for i in range(len(L)-1): f=1-.25*i/len(L); P.line(L[i:i+2],max(.8,w*f*1.25),c)
            for i in range(2,len(L)-2,2): a,b=L[i],L[i+1]; l=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; n=r*.26; P.line([(a[0]-(b[1]-a[1])/l*n,a[1]+(b[0]-a[0])/l*n),(a[0]+(b[1]-a[1])/l*n,a[1]-(b[0]-a[0])/l*n)],max(.5,r*.06),DARK)
            head(P,u,v,r,mouth=.75,roll=.10*math.sin((k+1-t)*2.2),lid=.5,simple=r<30,whisk=1 if r>9 else 0,stripes=r>9)
    return pick(P.small(),(0x0F,0x27,0x37))
C_F=(0x04,0x0F,0x27,0x37); C_S=(0x04,0x15,0x27,0x25)
TW=[]
for p in range(PH): a=tower(p/PH); b=np.zeros((UP,128),np.uint8); ramp(b,100,162,2); b=b[48:]; a=np.where(a==0,b,a); TW.append(a)
bank("tower",b"".join(allc(a) for a in TW))
S_=np.zeros((UP,512),np.uint8); ramp(S_,100,162,2)
P=Pic(512,UP)
for i,x in enumerate((30,226,286,482)): # the people who are the mountains; strings go up from them
    h=(66,54,60,50)[i]; s=(29,25,27,23)[i]; P.poly([(x-s*1.5,UP),(x-s*1.2,UP-h*.5),(x-s*.75,UP-h*.9),(x,UP-h),(x+s*.75,UP-h*.9),(x+s*1.2,UP-h*.5),(x+s*1.5,UP)],0x15)
    for e in (-1,1): P.oval(x+e*s*.36,UP-h*.62,s*.2,s*.13,0x04); P.oval(x+e*s*.36,UP-h*.58,s*.1,s*.07,0x25)
    P.poly([(x-2,UP-h*.5),(x+3,UP-h*.5),(x+4,UP-h*.26),(x-4,UP-h*.26)],0x25); P.oval(x,UP-h*.13,s*.34,s*.1,0x04)
    P.line([(x,UP-h),(x+(10 if i&1 else -10),0)],.9,0x25)
a=pick(P.small(),C_S[1:],0x04,edge=.4); m=P.small().min(2)<255; S_=np.where(a>0,a,S_); k=(P.small()==0x04).sum(2)>SS*SS*.5; S_[k]=0
r=random.Random(4)
for i in range(34): x,y=r.randrange(512),r.randrange(10,98); S_[y,x]=3 if i%3 else 1
for x0,y0,l in ((54,48,30),(200,62,24),(300,40,34),(440,58,30)):
    for i in range(l): 
        for j in range(5):
            q=x0+i-l//2; d=((i-l/2)/(l/2))**2+((j-2.5)/2.6)**2
            if d<1 and (j<3 or (i+j)&1): S_[y0+j,q%512]=3 if j<2 else 1
S_[:, 64:192]=0; b=np.zeros((UP,128),np.uint8); S_[:48,64:192]=0
u=cells(S_); T,ix,U=few([c for i,c in enumerate(u) if not (8<=i%64<24 and i//64>=6)],64); bank("fsky",T)
m=[]; it=iter(ix)
for i in range(18*64): m.append(64+(i//64-6)*16+(i%64-8) if 8<=i%64<24 and i//64>=6 else int(next(it)))
arr("fsky_m","u8",m,"O0"); LOOK["fsky"]=(U,m,TW,C_S,C_F)
# the land: loudspeakers in a desert. For every line of cells one KB of pictures, 512 points wide; 6 steps forward for one square, the next square is the same one place further
LN=8; LB=7; LPH=6
def world(u,w):
    a=u*LN; f=a%1; g=w%1; box=(int(math.floor(a))+int(math.floor(w)))&1
    if not box: return 2 if (f*5+g*3)%1>.16 else 1
    if min(f,1-f)<.07 or min(g,1-g)<.10: return 0
    r=math.hypot(f-.5,g-.5)*2
    return 3 if r<.26 else 1 if r<.52 else 3 if r<.64 else 1 if r<.80 else 2 if r<.88 else 1
LAND=[]
for ph in range(LPH):
    p=np.zeros((88,512),np.uint8)
    for i in range(88):
        size=256*(i+LB)/(87+LB); w=6.2*LN/(i+LB)*1.15+ph/LPH; h=6.2*LN/(i+LB+.99)*1.15+ph/LPH
        for x in range(512):
            v=[world((x+q-256)/size%1,w+(h-w)*e) for q in (.25,.75) for e in (.2,.7)]; p[i,x]=max(set(v),key=lambda k:(v.count(k),k))
    LAND.append(p)
bank("land",b"".join(allc(p) for p in LAND)); OUT_.append(f"#define LAND_DIV {87+LB}\n#define LAND_B {LB}\n#define LAND_N {LN}\n#define LAND_PH {LPH}"); LOOK["land"]=(LAND[0],(0x04,0x0F,0x17,0x37))
# ---- RACE: the road is a tongue between two rows of teeth, 512 by 88, twice: the second time the gaps between the teeth
def road(alt):
    p=np.zeros((88,512),np.uint8); r=random.Random(3)
    for y in range(88):
        h=(y+3)*1.30; t=(y+3)*.30; s=(y+3)*.09
        for x in range(512):
            d=abs(x-255.5); c=1 if (x*3+y*5+alt*2)%7<2 else 0
            if d<h+t+s: c=1
            if d<h+t: c=(3 if h+s<d<h+t-s*.6 else 1) if not alt else (1 if (x+y)&1 else 0)
            if d<h: c=2
            if d<h and (x*7+y*(5+alt*2))%23==0: c=1
            if h*.80<d<h and (x+y)%3==0: c=1
            if d<max(.7,h*.035): c=1
            if max(.7,h*.035)<=d<h*.07 and (x+y)&1: c=1
            p[y,x]=c
    return p
RD=[road(0),road(1)]; bank("road",b"".join(allc(p) for p in RD)); LOOK["road"]=(RD,(0x04,0x15,0x25,0x37))
def filmeye(w,h,look,lid,frame=1): # an eye on a screen
    P=Pic(w,h,0x0F); P.box(3,3,w-3,h-3,0x25); cx,cy=w/2,h/2; P.oval(cx,cy,w*.42,h*.34,0x30); P.oval(cx+look*w*.16,cy,h*.24,h*.27,0x1B); P.oval(cx+look*w*.16,cy,h*.12,h*.14,0x0F); P.oval(cx+look*w*.16+2.5,cy-3,1.8,1.8,0x30)
    if lid>0: P.poly([(3,3),(w-3,3)]+[(cx+w*.47*math.cos(i*math.pi/16),cy-h*.44+h*.88*lid+(-h*.05*math.sin(i*math.pi/16))) for i in range(17)],0x25); P.line([(cx+w*.42*math.cos(i*math.pi/16),cy-h*.44+h*.88*lid+(-h*.05*math.sin(i*math.pi/16))) for i in range(17)],1.4,0x0F)
    return P
C_R=(0x04,0x15,0x27,0x25); C_E=(0x04,0x0F,0x30,0x1B)
def eyecells(look,lid):
    P=filmeye(96,48,look,lid); im=np.asarray(P.im).copy(); im[im==0x25]=0x30 if 0 else 0x04; P.im=Image.fromarray(im); a=pick(P.small(),(0x0F,0x30,0x1B),0x04); return a # the skin is the sky
EY=[eyecells(l,k) for l,k in ((-1,.4),(-.5,.42),(0,.45),(.5,.42),(1,.4),(.3,.75),(0,1.0),(-.3,.75))]
bank("eye",b"".join(allc(a)+bytes(1024*2-72*16) for a in EY))
S_=np.zeros((UP,512),np.uint8); ramp(S_,70,150,2)
for n in range(7): # clouds like meat
    r=random.Random(n+40); cx,cy=n*73+20,20+n*31%90
    for k in range(6):
        ox=r.randrange(-24,25); q=r.randrange(3,8)
        for y in range(-q,q//2+1):
            for x in range(-q*3,q*3+1):
                if x*x/9+y*y<q*q and 0<=cy+y<UP: S_[cy+y,(cx+ox+x)%512]=3 if y<0 else 1
for x in range(512): # hills at the end of the throat
    a=130+math.sin(x*2*math.pi*3/512)*6+math.sin(x*2*math.pi*7/512+1)*3
    for y in range(int(a),UP): S_[y,x]=1 if y>a+1 else 3
u=cells(S_); EX,EYR=10,5+1; hole=lambda i:EX<=i%64<EX+12 and EYR+0<=i//64<EYR+6
T,ix,U=few([c for i,c in enumerate(u) if not hole(i)],128); bank("rsky",T); m=[]; it=iter(ix)
for i in range(18*64): m.append(128+(i//64-EYR)*12+(i%64-EX) if hole(i) else int(next(it)))
arr("rsky_m","u8",m,"O1"); OUT_.append(f"#define EX {EX}"); LOOK["rsky"]=(U,m,EY,C_R,C_E)
# ---- CROWD: a microphone tells jokes; what holds it is the comedian
C_W=(0x0F,0x07,0x16,0x27); C_V=C_W; C_G=(0x0F,0x00,0x10,0x30); C_M=(0x0F,0x15,0x25,0x30)
wall=np.zeros((UP,256),np.uint8)
for y in range(UP):
    for x in range(256):
        r=y//8; b=(x+(r&1)*8)//16; c=0 if y%8==7 or (x+(r&1)*8)%16==15 else 1; lit=abs(x-128)<(22+y*.36)
        if c and lit: c=2 if (x+y)&1 or (b*7+r*3)%5<3 else 1
        if c and lit and abs(x-128)<(12+y*.26) and (x*3+y)%4==0: c=3
        if c and not lit and (b*5+r*11)%7==0 and (x+y)&1: c=0
        if y>=128: c=2 if y<130 else (1 if (x//16+(y>136))&1 else 2) if y%8<7 else 0
        wall[y,x]=c
def curtain(x,y): k=(x+3*math.sin(y/17))%13; return 0 if k<1.6 else 1 if k<5 else 2 if k<9.5 else 3 if k<11 else 1
def mic(o): # 64 by 64: the head of the microphone and its mouth
    P=Pic(64,64); P.oval(32,27,20,22,0x00)
    for i in range(-5,6):
        for e in (-1,1): P.line([(32+i*6-14,27+e*22),(32+i*6+14,27-e*22)],1.1,0x30)
    m=P.small(); yy,xx=np.mgrid[0:64,0:64]; ball=((xx-31.5)/20)**2+((yy-27)/22)**2<1
    a=pick(m,(0x00,0x10,0x30)); a[~ball]=0; a[(((xx-31.5)/20)**2+((yy-27)/22)**2>.84)&ball]=1; a[47:52,20:44]=2; a[49,20:44]=3; a[52:64,26:38]=1; a[52:64,28:30]=3
    # the mouth has other colours, so it stands in whole squares of 16: 16..48 by 16..48
    M=Pic(64,64); q=2+10*o; M.oval(32,31,15.5,6+q*.72,0x15); M.oval(32,29.6,13.5,4+q*.72,0x25); M.oval(32,31,11.5,max(.8,q*.86),0x0F)
    if o>.25: M.poly([(22+i*20/8,31-q*.62*math.sin(math.pi*(i+.8)/9.6)) for i in range(9)]+[(41,31-q*.12),(23,31-q*.12)],0x30); M.oval(32,31+q*.55,7,q*.32,0x15)
    b=pick(M.small(),(0x15,0x25,0x30),0x0F); hit=(M.small()!=255).sum(2)>30; s=a[16:48,16:48]; t=b[16:48,16:48]; h=hit[16:48,16:48]; g=np.where(s>=2,3,0); a[16:48,16:48]=np.where(h,t,g); return a
MI=[mic(k/7) for k in range(8)]; bank("mic",b"".join(allc(a) for a in MI))
St=wall.copy(); At=np.zeros((9,16),int) # which colours each square of 16 has: 0 wall, 1 curtain, 2 grey, 3 mouth
for x in list(range(0,48))+list(range(208,256)):
    for y in range(0,UP): St[y,x]=curtain(x,y) if y<134 or (x+y)&1 else 0

for x in range(48,208): # the short curtain above
    for y in range(16): St[y,x]=curtain(x,y) if y<9+4*abs(math.sin(x*math.pi/32)) else 0
G=Pic(256,UP); cx=128; GR=0x10; V=34
G.poly([(cx-13,V+104),(cx-11,V+88),(cx-7,V+80),(cx+7,V+80),(cx+11,V+88),(cx+13,V+104)],GR); G.line([(cx+10,V+98),(cx+19,V+94),(cx+20,V+84)],3,GR)
for e in (-1,1): G.line([(cx+e*9,V+86),(cx+e*8,V+74),(cx+e*2.5,V+62)],4.6,INK); G.line([(cx+e*9,V+86),(cx+e*8,V+74),(cx+e*2.5,V+62)],3.4,GR)
head(G,cx,V+80,11.5,fur=GR,dark=0x00,eye=0x30,iris=0x00,simple=1,whisk=0,stripes=1)
for e in (-1,1): G.oval(cx+e*6,V+103,4.5,2.6,0x30)
g=pick(G.small(),(0x00,0x10,0x30),None,edge=.4); hit=(G.small()!=255).sum(2)>26; St[16:138,94:162]=0; St[16:138,92:94]=3; St[16:138,162:164]=3; box=(slice(96,144),slice(96,160)); St[box]=np.where(hit[box],g[box],0); St[139:142,96:160]=np.where(g[139:142,96:160]>0,g[139:142,96:160],1); At[6:9,6:10]=2
u=cells(St); MX,MYR=12,4; hole=lambda i:MX<=i%32<MX+8 and 4<=i//32<12; At[1:6,6:10]=2; At[3:5,7:9]=3
T,ix,U=few([c for i,c in enumerate(u) if not hole(i)],192); bank("club",T); m=[]; it=iter(ix)
for i in range(18*32): m.append(192+(i//32-4)*8+(i%32-MX) if hole(i) else int(next(it)))
arr("club_m","u8",m,"O2")
def attr(A): A=np.vstack([A,np.full((16-len(A),16),3)]); return [int(A[y,x]|A[y,x+1]<<2|A[y+1,x]<<4|A[y+1,x+1]<<6) for y in range(0,16,2) for x in range(0,16,2)]
LOOK["club"]=(U,m,MI,At,(C_W,C_V,C_G,C_M))
# the audience: one cat, many times. Three rows: 16, 24 and 40 points high. Every line of cells has its own KB: 32, 21 and 16 different pieces
A_P=(0x13,0x03,0x28); C_A=(0x0F,0x03,0x13,0x28)
def seat(w,h,s,yaw,up,lid,back=0):
    P=Pic(w,h); cx=w/2; cy=h-s*.55-up if h<=24 else 17-up
    P.poly([(cx-s*1.05,h),(cx-s*.95,cy+s*.75),(cx,cy+s*.4),(cx+s*.95,cy+s*.75),(cx+s*1.05,h)],0x03)
    head(P,cx,cy,s,yaw=yaw,lid=lid,fur=0x13,dark=0x03,eye=0x28,iris=0x0F,simple=1,whisk=0,stripes=s>9,out=0x0F,look=yaw)
    im=np.asarray(P.im).copy(); im[im==0x25]=0x03; P.im=Image.fromarray(im); a=pick(P.small(),(0x03,0x13,0x28)); k=(P.small()==0x0F).sum(2)>30; a[k]=0; return a
AW=[]; r1=[seat(16,16,6.6,(y-1.5)/1.5,u,l) for l in (.45,1.0) for u in (0,1.5,3,4.5) for y in range(4)]                       # 32: yaw + 4 up + 16 shut
r2=[seat(24,24,9.6,(y-1.5)/1.5,u*2.2,.45) for u in range(4) for y in range(4)]+[seat(24,24,9.6,(y-1.5)/1.5,0,1) for y in range(4)]+[seat(24,24,9.6,0,8,.1)] # 21: yaw + 4 up, 16 on shut
r3=[seat(32,48,14.5,(y-1.5)/1.5,u*3,.45) for u in range(3) for y in range(4)]+[seat(32,48,14.5,(y-1.5)/1.5,0,1) for y in range(4)]                        # 16: yaw + 4 up, 12 on shut
def kb(R,w,row): b=b"".join(code(a[row*8:row*8+8,x:x+8]) for a in R for x in range(0,w,8)); return b+bytes(1024-len(b))
bank("seats",b"".join(kb(r1,16,k) for k in range(2))+b"".join(kb(r2,24,k) for k in range(3))+b"".join(kb(r3,32,k) for k in range(6))); LOOK["seats"]=((r1,r2,r3),C_A)
# ---- BATTLE: the band plays at its own funeral
C_1=(0x0F,0x00,0x10,0x30); C_2=(0x0F,0x15,0x30,0x1B); C_3=(0x0F,0x07,0x27,0x30); 
def band(f):
    a=np.zeros((UP,256),np.uint8); A=np.zeros((9,16),int); kick=(1.0,.5,.2,.0)[f]; nod=(5,2,0,2)[f]
    def put(P,x,y,pal,k): q=pick(P.small(),pal[1:],None,edge=.42); ink=(P.small()==0x0F).sum(2)>30; q[ink]=0; a[y:y+P.h,x:x+P.w]=q; A[y//16:(y+P.h+15)//16,x//16:(x+P.w)//16]=k
    for e in range(4): # four screens
        P=filmeye(48,32,(-.8,-.2,.4,.9)[f]*(1 if e&1 else -1),(.35,.35,.45,.6)[(f+e)%4]); im=np.asarray(P.im).copy(); im[im==0x25]=0x15; P.im=Image.fromarray(im); put(P,(32,80,128,176)[e],32,C_2,1)
    for x in (0,224): # loudspeakers that push
        P=Pic(32,112,0x0F); P.box(1,1,31,111,0x00); P.box(3,3,29,109,0x0F)
        for y,r in ((15,7),(42,12.5),(82,13)): r+=kick*1.6; P.oval(16,y,r,r,0x10); P.oval(16,y,r-1.8,r-1.8,0x00); P.oval(16,y,r*.62,r*.62,0x0F); P.oval(16,y,r*.40+kick*2,r*.40+kick*2,0x30 if kick>.4 else 0x10)
        put(P,x,16,C_1,0)
    def guitar(P,x,y,e): 
        P.line([(x-e*6,y+3),(x+e*13,y-9)],1.6,0x30); P.poly([(x-e*12,y+1),(x-e*3,y-1),(x-e*1,y+4),(x-e*6,y+10),(x-e*8,y+5)],0x16 if 0 else 0x10); P.oval(x+e*13,y-9,2.2,1.6,0x10)
    B=[]
    P=Pic(32,48); y=20+nod; P.oval(16,y-6,8,8,0x30); P.box(12,y,20,y+5,0x30); [P.oval(16+e*3.2,y-6,2.2,2.6,0x0F) for e in (-1,1)]; [P.line([(13+i*2,y+1),(13+i*2,y+4)],.6,0x0F) for i in range(4)]; P.line([(16,y+5),(16,42)],2,0x30); [P.line([(9,28+i*4),(23,28+i*4)],1.4,0x10) for i in range(3)]; [P.line([(16,41),(16+e*5,48)],2,0x30) for e in (-1,1)]; guitar(P,16,34,1); B.append((P,64,C_1,0)) # a skeleton
    P=Pic(32,48); y=18+nod; P.poly([(4,48),(6,24),(16,20),(26,24),(28,48)],0x00); P.oval(16,y-4,7,8,0x30); P.poly([(8,y-6),(9,y-13),(23,y-13),(24,y-6),(16,y-8)],0x00); [P.oval(16+e*3,y-4,1.6,1.2,0x0F) for e in (-1,1)]; [P.poly([(16+e*3.4,y),(16+e*1.4,y),(16+e*2.4,y+4)],0x0F) for e in (-1,1)]; guitar(P,16,33,1); B.append((P,96,C_1,0)) # a vampire: its coat is grey
    P=Pic(32,48); y=(8,6,4,6)[f]; P.poly([(6,y+36),(7,y+12),(10,y+4),(16,y+1),(22,y+4),(25,y+12),(26,y+36),(22,y+31),(18,y+36),(14,y+31),(10,y+36)],0x30); [P.oval(16+e*4,y+12,1.8,2.6,0x0F) for e in (-1,1)]; P.oval(16,y+20,2.6,3.6 if f<2 else 1.8,0x0F); P.line([(25,y+18),(30,y+12+f)],2.4,0x30); P.line([(7,y+18),(2,y+12+f)],2.4,0x30); B.append((P,128,C_1,0)) # a ghost sings
    P=Pic(32,48); y=19+nod; P.box(9,24,23,42,0x00); [P.box(16+e*4-2,41,16+e*4+2,48,0x10) for e in (-1,1)]; P.box(9,y-13,23,y+3,0x1B); P.box(9,y-13,23,y-9,0x0F); [P.oval(16+e*3.4,y-5,2.2,2,0x30) for e in (-1,1)]; P.line([(12,y),(20,y)],1,0x0F); im=np.asarray(P.im).copy(); im[im==0x00]=0x15; im[im==0x10]=0x1B; P.im=Image.fromarray(im); P.d=ImageDraw.Draw(P.im); guitar(P,16,34,-1); im=np.asarray(P.im).copy(); im[im==0x10]=0x30; P.im=Image.fromarray(im); B.append((P,160,C_2,1)) # a zombie
    for P,x,pal,k in B: put(P,x,80,pal,k)
    for i,x in enumerate((48,192)): # torches
        P=Pic(16,48); P.poly([(5,48),(6,26),(10,26),(11,48)],0x07); w=(0,1,-1,.5)[f]*(1 if i else -1); P.poly([(3,27),(4+w,17),(8+w*2,8+f%2*3),(12+w,17),(13,27)],0x27); P.poly([(6,27),(7+w,19),(8+w,16),(10,27)],0x30); put(P,x,80,C_3,2)
    P=Pic(256,16,0x07); 
    for x in range(0,256,16): P.box(x,2,x+15,15,0x27 if (x>>4)&1 else 0x07)
    P.box(0,0,256,1.6,0x30); P.box(0,14.4,256,16,0x0F); put(P,0,128,C_3,2); 
    for x in range(0,256,8): # what holds the lights
        for y in range(16): a[y,x:x+8]=[1 if (q+y)%8==0 or (q-y)%8==0 or y in(1,14) else 0 for q in range(8)]
    P=Pic(64,16) 
    return a,A
BN=[band(f) for f in range(4)]; At=BN[0][1]; ref=None; TT=[]; MM=[]
# one map for all four steps: a cell is the same place in all of them, so its number may only be shared by cells that are alike in all four
C4=np.stack([cells(b[0]) for b in BN],1); L4=[c.reshape(8*4,8) for c in C4]
key={bytes(256//8*8):0}; idx=[]; U4=[np.zeros((32,8),np.uint8)]
for c in L4:
    k=c.tobytes()
    if k not in key: key[k]=len(U4); U4.append(c)
    idx.append(key[k])
print("   band",len(U4),file=sys.stderr); assert len(U4)<=256,len(U4)
bank("band",b"".join(b"".join(code(u[f*8:f*8+8]) for u in U4)+bytes((256-len(U4))*16) for f in range(4))); arr("band_m","u8",idx,"O3"); arr("band_a","u8",attr(At),"O3"); arr("club_a","u8",attr(LOOK["club"][3]),"O2"); LOOK["band"]=(BN,(C_1,C_2,C_3))
def neck(alt): # seven strings from the coffin to us
    p=np.zeros((88,512),np.uint8)
    for y in range(88):
        h=(y+5)*1.32
        for x in range(512):
            d=(x-255.5)/h; c=0
            if abs(d)<1.0: c=1 if ((x*5+y*3)%7<3)^bool(alt) else 0
            if 1.0<=abs(d)<1.05: c=1
            if 1.05<abs(d) and (x*3+y*7)%31==0: c=1
            p[y,x]=c
        if alt: # the fret
            for x in range(512):
                if abs((x-255.5)/h)<1.0: p[y,x]=1 if (x+y)&1 else 2
        for i in range(7):
            q=255.5+(i-3)*h*.285; w=max(.55,h*(.012+.004*i)); a=int(round(q-w)); b=max(a+1,int(round(q+w)))
            for x in range(a,b): p[y,x]=2 if i==6 else 3
            if i>2 and b-a>2 and y%2: p[y,b-1]=2 if i<6 else 3
    return p
NK=[neck(0),neck(1)]; bank("neck",b"".join(allc(p) for p in NK)); LOOK["neck"]=(NK,(0x0F,0x07,0x28,0x30))
exec(open("gen2.py").read())
