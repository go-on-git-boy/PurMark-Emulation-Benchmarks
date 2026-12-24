# gen.py OUTDIR : draws everything the game shows and makes its tables, drums and the disc's tune; writes assets.bin, assets.h and tune.pcm. Own drawings and sounds, made by the lines below
import math,random,re,subprocess,sys,os
import numpy as np
from PIL import Image,ImageDraw
OUT=sys.argv[1]; R=random.Random(16); DATA=bytearray(); HEAD=[]
def blob(name,b,t="u8"):
    while len(DATA)&3: DATA.append(0)
    HEAD.append(f"#define {name} ((const {t}*)(assets+{len(DATA)}))\n#define {name}_n {len(b)}"); DATA.extend(b)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def words(l): return np.array(list(l),dtype=">u2").tobytes()
# ---- things, drawn 8 times too large in a square of 64
def canvas(): im=Image.new("RGBA",(512,512)); return im,ImageDraw.Draw(im)
def sc(p): return [(x*8,y*8) for x,y in p]
def car():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); q=lambda a,b,c,f,k,r=3:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k))
    e(6,55,58,63,"202028"); q(7,44,18,62,"181818"); q(46,44,57,62,"181818"); d.polygon(sc([(15,30),(20,16),(44,16),(49,30)]),fill=rgb("a01020")); d.polygon(sc([(19,29),(22,19),(42,19),(45,29)]),fill=rgb("80c0f0")); d.polygon(sc([(19,29),(22,19),(30,19),(25,29)]),fill=rgb("d0f0ff"))
    q(5,28,59,53,"d02030",6); q(8,30,56,37,"ff6060",3); q(5,46,59,56,"801020",3); q(9,38,20,44,"ffe060",2); q(44,38,55,44,"ffe060",2); q(24,40,40,47,"f0f0f0",1); q(14,24,50,28,"801020",1); q(22,53,28,57,"606068",1); q(36,53,42,57,"606068",1); return im
def tree():
    im,d=canvas(); d.rectangle((28*8,40*8,36*8,63*8),fill=rgb("704020")); d.rectangle((28*8,40*8,31*8,63*8),fill=rgb("a06030"))
    for x,y,r,c in ((32,28,20,"105020"),(20,34,14,"105020"),(44,34,14,"105020"),(32,18,15,"107030"),(22,28,13,"209040"),(40,24,13,"107030"),(28,16,10,"30b050"),(20,26,7,"60d060"),(30,12,6,"60d060"),(40,20,5,"30b050")): d.ellipse(((x-r)*8,(y-r)*8,(x+r)*8,(y+r)*8),fill=rgb(c))
    return im
def ship(b):
    im,d=canvas(); f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("405070",(2,36),(32,24),(62,36),(56,42),(32,36),(8,42)); f("7090c0",(2,36),(32,24),(32,31),(8,40)); f("c03040",(2,36),(9,33),(11,39),(7,42)); f("c03040",(62,36),(55,33),(53,39),(57,42)); f("a0b8d8",(24,18),(32,10),(40,18),(41,44),(23,44)); f("d0e0f0",(24,18),(32,10),(32,44),(25,44)); f("204080",(27,18),(32,13),(37,18),(36,26),(28,26)); f("60c0ff",(28,18),(32,14),(32,25),(29,25)); f("c03040",(30,4),(34,4),(35,22),(29,22))
    for x in (22,36): d.ellipse((x*8,40*8,(x+7)*8,48*8),fill=rgb("ffb030")); d.ellipse(((x+2)*8,42*8,(x+5)*8,46*8),fill=rgb("ffffc0"))
    return im.rotate(b,Image.BICUBIC)
def critter(k):
    im,d=canvas(); s=math.sin(k*math.pi/2); c=math.cos(k*math.pi/2); y=abs(s)*3; e=lambda a,b,x,f,h:d.ellipse((a*8,(b-y)*8,x*8,(f-y)*8),fill=rgb(h))
    for sgn,h in ((1,"903010"),(-1,"c05018")):
        x=30+sgn*s*12; d.line(sc([(32,46-y),(x,56-y),(x+2,60-max(0,sgn*c)*6)]),fill=rgb(h),width=52); d.ellipse(((x-3)*8,(56-max(0,sgn*c)*6)*8,(x+11)*8,(63-max(0,sgn*c)*6)*8),fill=rgb("402818"))
    e(12,8,52,54,"e07020"); e(15,10,46,42,"ff9830"); e(20,28,50,53,"ffd890"); e(30,14,44,32,"ffffff"); e(42,15,54,31,"ffffff"); e(37,19,44,30,"181828"); e(48,20,54,29,"181828"); e(44,32,56,40,"c03030"); d.polygon(sc([(18,14-y),(14,2-y),(28,9-y)]),fill=rgb("e07020")); d.polygon(sc([(38,9-y),(48,1-y),(48,14-y)]),fill=rgb("e07020")); d.line(sc([(16,34-y),(8-s*5,42-y+s*4)]),fill=rgb("c05018"),width=44); return im
def robot(hit):
    im,d=canvas(); q=lambda a,b,c,f,k,r=2:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k)); q(18,46,28,62,"404858"); q(36,46,46,62,"404858"); q(14,57,29,63,"282c38"); q(35,57,50,63,"282c38"); q(4,24,14,48,"586478"); q(50,24,60,48,"586478"); q(12,20,52,50,"788498",5); q(16,22,34,46,"a8b4c4",4); q(20,28,44,42,"303848"); q(24,31,40,39,"ff4030" if not hit else "ffffff"); q(20,4,44,20,"8894a8",4); q(23,8,41,14,"101018"); q(25,9,31,13,"ffd040"); q(33,9,39,13,"ffd040"); d.line(sc([(32,4),(32,0)]),fill=rgb("c0c8d8"),width=16)
    return Image.blend(im,Image.composite(Image.new("RGBA",im.size,(255,255,255,255)),Image.new("RGBA",im.size),im.split()[3]),.55) if hit else im
def crystal(k):
    im,d=canvas(); w=(26,17,5,17)[k]; f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("20a0c0",(32,2),(32+w,22),(32,62),(32-w,22)); f("80f0ff",(32,2),(32-w,22),(32,62)); f("ffffff",(32,2),(32-w*.4,22),(32+w*.4,22)); return im
def swap(a,b,c): return lambda im:Image.merge("RGBA",[im.split()[k] for k in (a,b,c,3)])
def autumn(im): r,g,b,a=(np.array(v).astype(int) for v in im.split()); return Image.fromarray(np.dstack([np.minimum(255,r+g*3//4),g*3//4,b//2,a]).astype(np.uint8),"RGBA")
same=lambda im:im
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
def letter(c,k=1):
    a=np.zeros((8,8),np.uint8)
    for y in range(8):
        for x in range(8):
            if F[ord(c)-32][2+y]>>x&1: a[y,x]=k
    return a
SKY=[rgb(x) for x in "000000 2040a0 3058b8 4070c8 5888d8 78a0e8 98b8f0 b8d0f8 d8e8ff ffffff 8098c0 607898 486080 385068 2c4050 e0c8a0".split()]
W,H=512,128; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=96+w(x,3,1)*9+w(x,7,2)*5+w(x,17,0)*2; b=110+w(x,2,4)*7+w(x,5,1)*4+w(x,13,3)*2
    for y in range(H):
        v=y/18; k=int(v)+(1 if (v%1)*4>((x&1)*2+(y&1)*3)%4+.5 else 0); c=1+min(k,7)
        if y>a: c=10 if y<a+3 else 11 if (x*3+y*5)%11 else 12
        if y>b: c=12 if y<b+2 else 13 if (x*5+y*3)%13 else 14
        s[y*W+x]=c
for i in range(16):
    cx=(i*61)%W; cy=22+(i*29)%50; n=R.Random(i) if 0 else random.Random(i)
    for k in range(6):
        ox=n.randrange(-16,17); r=n.randrange(4,9)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r: s[(cy+y)*W+(cx+ox+x)%W]=9 if y<0 else 8
def name(t):
    q=np.zeros((16,64),np.uint8); q[1:13,:len(t)*8+4]=2
    for i,ch in enumerate(t):
        l=letter(ch); q[4:12,2+i*8:10+i*8]=np.where(l>0,1,q[4:12,2+i*8:10+i*8])
    return q
def tex(k):
    t=[]; n=random.Random(k)
    for x in range(32):
        for y in range(32):
            if k==0: r=y//8; m=(x+(r&1)*8)%16; c=1 if y%8==7 or m==15 else 6+(r*5+(x+(r&1)*8)//16*3)%4+(2 if y%8==0 or m==0 else 0)
            elif k==1: c=2 if x%16==0 or y%16==0 else 12 if x%16==1 or y%16==1 else 8+(x//16+y//16)%2; c=14 if (x%16-3)**2+(y%16-3)**2<3 or (x%16-13)**2+(y%16-13)**2<3 else c
            elif k==2: c=3 if x%8==0 else 7+(x//8*3)%4+(1 if n.random()<.2 else 0); c=1 if y in (4,27) and x%8 else c
            else: c=5 if y<3 or y>28 else 15 if 9<y<22 and 6<x<25 and (x+y)%6<3 else 13 if 8<y<23 and 5<x<26 else 7+(x+y)%2
            t.append(c)
    return t
WP=[[tuple(int(b*(.15+i*.06)) for b in base) for i in range(16)] for base in ((255,110,70),(150,180,220),(200,140,70),(110,190,150))]
WP[3][15]=(120,255,240); WP[3][13]=(10,60,60); WP[1][14]=(255,230,150)
CEIL=[(int(20+i*2.5),int(24+i*3),int(44+i*5)) for i in range(16)][::-1]; FLOOR=[(30+i*6,26+i*5,24+i*4) for i in range(16)]
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
blob("MAZE",bytes(int(ch) for r in MZ for ch in r))
# ---- colours: each scene has 239 of its own out of 16 million; 240 to 255 belong to the sprites
def choose(rows,n=239):
    """the n colours that fit a scene's colours best (a list of arrays of colours, with how often each counts)"""
    c=np.concatenate([np.asarray(r[0]).reshape(-1,3).astype(float) for r in rows]); w=np.concatenate([np.full(np.asarray(r[0]).size//3,r[1],float) for r in rows])
    u,i=np.unique(np.rint(c).astype(int),axis=0,return_inverse=True); w=np.bincount(i.ravel(),w)**.6; c=u.astype(float)
    if len(c)<=n: return np.vstack([c,np.zeros((n-len(c),3))])
    p=[c[w.argmax()]]; d=((c-p[0])**2).sum(1)
    for _ in range(n-1): k=(d*w).argmax(); p.append(c[k]); d=np.minimum(d,((c-c[k])**2).sum(1))
    p=np.array(p)
    for _ in range(12):
        a=((c[:,None]-p[None])**2).sum(2).argmin(1); s=np.bincount(a,w,n)
        for k in range(3): p[:,k]=np.where(s>0,np.bincount(a,w*c[:,k],n)/np.maximum(s,1e-9),p[:,k])
    return np.rint(p)
def near(a,p,at=1):
    """colours to their numbers"""
    a=np.asarray(a).astype(float); f=np.rint(a.reshape(-1,3)); u,i=np.unique(f,axis=0,return_inverse=True); return (((u[:,None]-p[None])**2).sum(2).argmin(1)+at)[i.ravel()].reshape(a.shape[:-1]).astype(np.uint8)
def planes(a,n=8):
    """picture of colour numbers to n planes, line by line, as the chips want it"""
    return np.packbits(np.stack([(a>>p)&1 for p in range(n)],1),axis=2).tobytes()
SPR=[rgb(x) for x in "000000 ffffff 101828 ffd040 106878 108098 20a0c0 40b8d0 50c8e0 60d8f0 80f0ff a0f4ff c0f8ff e0ffff ffffff b0e0f0".split()]
def palette(name,p,at=1): 
    q=np.zeros((256,3),int); q[at:at+len(p)]=p; q[240:]=SPR; blob(name,q.astype(np.uint8).tobytes())
LARGE=(80,60,45,34,25,19,14,10)
def shade(im):
    a=np.array(im).astype(float); y,x=np.mgrid[0:512,0:512]/512; a[:,:,:3]=np.clip(a[:,:,:3]*(1.16-.42*y-.1*x)[:,:,None]+(12*(1-y))[:,:,None],0,255); return Image.fromarray(a.astype(np.uint8),"RGBA")
def sizes(im):
    """the picture in its 8 sizes, each standing in the middle of a box of whole words"""
    o=[]
    for n in LARGE:
        a=np.array(im.convert("RGBa").resize((n,n),Image.LANCZOS if n>40 else Image.BOX).convert("RGBA")); b=(n+15)//16*16; q=np.zeros((n,b,4),np.uint8); q[:,(b-n)//2:(b-n)//2+n]=a; o.append(q)
    return o
PLACE=[]; at=0
for n in LARGE: PLACE.append(at); at+=(n+15)//16*2*n*8
HEAD.append(f"#define ALL {at}"); blob("PLACE",words(v//2 for v in PLACE),"u16"); white=lambda im:Image.blend(im,Image.composite(Image.new("RGBA",im.size,(255,255,255,255)),Image.new("RGBA",im.size),im.split()[3]),.55)
def variants(ims,fs): return [[sizes(f(shade(im))) for f in fs] for im in ims]
def seen(v): return [(s[...,:3][s[...,3]>127],.6 if s.shape[0]>30 else 2) for p in v for t in p for s in t]
def things(name,v,pal):
    """for each picture the shape once and each of its colourings"""
    d=bytearray(); m=bytearray()
    for p in v:
        for q in p[0]: m+=planes(np.where(q[...,3]>127,255,0))
        for t in p:
            for q in t: d+=planes(np.where(q[...,3]>127,near(q[...,:3],pal),0))
    blob(name,bytes(d)); blob(name+"_M",bytes(m))
SKYN=np.array(SKY); S=SKYN[np.array(s,np.uint8).reshape(128,512)].astype(float)
gy=np.arange(128)[:,None,None]; blue=np.array(s).reshape(128,512); sky=(blue<=7)&(blue>=1); top=np.array([24,52,150.]); low=np.array([200,226,255.]); t=np.clip(gy/108,0,1)**1.1; dither=((np.mgrid[0:128,0:512].sum(0)%2)-.5)[:,:,None]*.012; g=np.rint((top*(1-t-dither)+low*(t+dither))/3)*3; S=np.where(sky[:,:,None],g,S)
# ---- the land: heights and colours, 256 by 256, both wrap round
N=256; yy,xx=np.mgrid[0:N,0:N]; rg=np.random.default_rng(11); H=np.zeros((N,N))
for o in range(2,8):
    g=1<<o; v=rg.normal(0,1,(g,g)); st=N//g; a=xx//st; b=yy//st; f=lambda t:t*t*(3-2*t); u=f(xx%st/st); q=f(yy%st/st); H+=.5**(o*.95)*((v[b,a]*(1-u)+v[b,(a+1)%g]*u)*(1-q)+(v[(b+1)%g,a]*(1-u)+v[(b+1)%g,(a+1)%g]*u)*q)
H=(H-H.min())/(H.max()-H.min()); H=np.clip((H-.36)/.64,0,1)**1.35*200; water=H<1; lt=(np.roll(H,1,1)-np.roll(H,-1,1))*.09+(np.roll(H,1,0)-np.roll(H,-1,0))*.05; nz=rg.random((N,N))
band=np.where(water,0,np.where(H<7,1,np.where(H<32,2,np.where(H<62,3,np.where(H<96,4,np.where(H<130,5,np.where(H<152,6,7)))))))
band=np.where(~water&(nz<.25)&(band<7),np.minimum(band+1,7),band); L=np.clip(4+np.rint(-lt*2.2+(nz-.5)*1.2),0,7).astype(int); L=np.where(water,3+(nz<.2)+((yy//3+xx//7)%5==0),L); C=band*8+L
base=[(30,84,170),(208,190,120),(70,150,50),(44,116,40),(96,116,56),(128,104,76),(150,142,136),(240,244,250)]; pal=[tuple(v*(.5+.125*l) for v in b) for b in base for l in range(8)]; haze=(186,212,246)
LAND=np.array([tuple(min(255,p*(1-f)+h*f) for p,h in zip(c,haze)) for k in range(8) for f in ((k/7)**1.5*.86,) for c in pal])
V=variants([ship(b) for b in (18,0,-18)],[same,swap(1,0,2),swap(2,1,0),swap(2,0,1)]); P=choose([(LAND,60),(S[:112],.4)]+seen(V)); palette("FLIGHT_P",P); things("SHIP",V,P); blob("SKY_F",near(S[:112],P).tobytes())
blob("LAND",words(np.roll((C|H.astype(int)<<8).ravel(),32768)),"u16"); blob("LAND_C",words(int(v)*257 for v in near(LAND,P)),"u16")
FAR=50; z=16; st=[]
for i in range(FAR): st+=[round(160*256/z),i*8//FAR*64]; z+=8 if i<10 else 16 if i<26 else 32 if i<42 else 64
blob("land_steps",words(st),"u16")
# ---- the road, two times 112 lines of 640, in two states that change places as one drives
def road(cs):
    c=[rgb(x) for x in cs.split()]; o=np.zeros((112,640,3)); y,x=np.mgrid[0:112,0:640]; h=(y+3)*1.81; n=(y+3)*.17; d=abs(x-319.5); nz=np.random.default_rng(3).random((112,640))
    o[:]=c[5]; o[(y>20)&(nz<.16)]=c[7]; o[(y>40)&(nz>.95)]=c[6]; o[d<h+n]=c[4]; r=d<h; o[r]=c[1]; o[r&(nz<.12)&(y>12)]=c[9]; o[r&(nz>.9)&(y>12)]=[v*.92 for v in c[1]]; o[d<np.maximum(.6,h*.03)]=c[8]; o[(y>4)&(abs(d-h*.93)<np.maximum(.5,h*.015))]=c[3]
    f=np.clip((y+6)/26,0,1)[:,:,None]; return np.rint((o*f+np.array([150,170,190])*(1-f))/2)*2
R1=road("000000 58585f 606068 f0f0f0 f0f0f0 30903a 38a044 287c30 58585f 626268"); R2=road("000000 606068 606068 f0f0f0 d02828 38a044 48b054 30903a f0f0f0 6a6a72")
VC=variants([car()],[same,swap(2,1,0),swap(1,0,2),swap(0,0,2)]); VT=variants([tree()],[same,autumn]); P=choose([(R1,.05),(R2,.05),(S,.1)]+seen(VC)+seen(VT)); palette("RACE_P",P); things("CAR",VC,P); things("TREE",VT,P); blob("SKY_R",planes(near(S,P))); blob("ROAD",planes(near(R1,P))+planes(near(R2,P)))
# ---- the maze: 4 walls of 64 by 64, column after column, in 8 lights
W4=[]
for k in range(4):
    a=np.array(tex(k),np.uint8).reshape(32,32); a=np.kron(a,np.ones((2,2),np.uint8)); n=np.random.default_rng(k).integers(0,9,(64,64)); W4.append(np.where((n==0)&(a>6)&(a<13),a-1,a)+k*16)
blob("WALLS",np.array(W4,np.uint8).tobytes()); WL=np.array([tuple(v*(1-d*.115) for v in c) for d in range(8) for w4 in WP for c in w4]); mix=lambda c,y,a:np.array([[a0+(b0-a0)*(y%1) for a0,b0 in zip(c[int(y)],c[min(15,int(y)+1)])]])
ROOM=np.concatenate([mix(CEIL,y/6.4,0) if y<96 else mix(FLOOR,(y-96)/6.4,0) for y in range(192)])
gy2,gx2=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx2,gy2); sp=np.zeros((16,16,4)); 
for r,c in ((7.5,"ff4020"),(6,"ff8020"),(4.5,"ffc040"),(2.5,"ffffff")): sp[rr<r]=(*rgb(c),255)
VR=variants([robot(0)],[same,white]); P=choose([(WL,20),(ROOM,10),(sp[sp[...,3]>0][:,:3],2)]+seen(VR)); palette("BATTLE_P",P); things("ROBOT",VR,P); blob("WALL_C",words(int(v)*257 for v in near(WL,P)),"u16"); blob("ROOM_C",near(ROOM,P).tobytes()); blob("SPARK",planes(np.where(sp[...,3]>0,near(sp[...,:3],P),0))); blob("SPARK_M",planes(np.where(sp[...,3]>0,255,0)))
# ---- the crowd: two layers of 16 colours. The garden from above, 512 by 256, wraps round both ways
yy,xx=np.mgrid[0:256,0:512]; r=np.random.default_rng(5); a=np.sin(xx*2*np.pi/256+np.sin(yy*2*np.pi/128)*1.2)+np.sin(yy*2*np.pi/128+np.sin(xx*2*np.pi/512)*2); nz=r.random((256,512)); g=np.where(nz<.12,3,np.where((xx//16+yy//16)%2==0,1,2)); g=np.where(a<-1.05,np.where((yy+(np.sin(xx*2*np.pi/32)*2).astype(int))%8<1,9,8),np.where(a<-.9,7,g)); p=np.abs(a-.55); g=np.where(p<.2,np.where((xx//2*3+yy//2*7)%11<2,6,5),np.where(p<.25,4,g))
for i in range(150):
    x,y=int(r.integers(0,512)),int(r.integers(0,256))
    if g[y,x]>3: continue
    k=10+i%4
    for u,v in ((0,-2),(2,0),(0,2),(-2,0),(1,-1),(1,1),(-1,1),(-1,-1),(0,-1),(1,0),(0,1),(-1,0)): g[(y+v)%256,(x+u)%512]=k
    g[y,x]=14
blob("GARDEN",planes(g,4)); garden=[rgb(x) for x in "000000 2f7a34 347f38 429048 8a6a3c b89a62 a6884f 88a050 2860a8 5088d0 e05878 f0c040 b070e0 f0f0f0 fff0a0 000000".split()]
VF=[]
for f in (same,swap(2,1,0),swap(1,0,2)): VF.append([np.array(shade(f(critter(k))).convert("RGBa").resize((32,32),Image.BOX).convert("RGBA")) for k in range(4)])
P=choose([(q[...,:3][q[...,3]>127],1) for t in VF for q in t],15); palette("CROWD_P",np.vstack([P,garden])); d=bytearray(); m=bytearray()
for flip in (0,1):
    for k in range(4):
        q=VF[0][k][:,::-1] if flip else VF[0][k]; m+=planes(np.where(q[...,3]>127,255,0),4)
        for t in VF: q=t[k][:,::-1] if flip else t[k]; d+=planes(np.where(q[...,3]>127,near(q[...,:3],P),0),4)
blob("FIGURES",bytes(d)); blob("FIGURES_M",bytes(m))
# ---- for the sprites: the scenes' names in 3 colours, crystals in 15
def two(a): return b"".join(np.packbits(r&1).tobytes()+np.packbits(r>>1&1).tobytes() for r in a)
blob("NAMES",b"".join(two(name(t)) for t in ("FLIGHT","RACE","CROWD","BATTLE"))); d=bytearray()
for k in range(4):
    a=np.zeros((24,64),np.uint8)
    for x,j in ((0,k),(40,k+2&3)): q=np.array(shade(crystal(j)).convert("RGBa").resize((24,24),Image.BOX).convert("RGBA")); a[:,x:x+24]=np.where(q[...,3]>127,near(q[...,:3],np.array(SPR[4:]),4),0)
    d+=two(a&3)+two(a>>2)
blob("CRYSTAL",bytes(d)); blob("LETTERS",bytes(int(f"{F[i][2+j]&255:08b}"[::-1],2) for i in range(64) for j in range(8)))
q=np.zeros((256,3),int); q[:16]=HUD; q[0]=HUD[2]; q[2]=HUD[1]; blob("PAGE_P",q.astype(np.uint8).tobytes())
# ---- numbers
blob("SINE",np.array([round(256*math.sin(i*math.pi/512)) for i in range(1024)],">i2").tobytes(),"s16")
# ---- sound for the four channels: 8 bits with a sign, numbers for the speed (PAL, 3546895 a second divided by them)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]; CHORD=[(0,3,7),(-4,0,3),(-2,2,5),(-5,-1,2)]; CLOCK=3546895
rng=np.random.default_rng(5); per=lambda n,p:round(p/2**(n/12)); blob("TUNE",words(per(n,268) for n in TUNE),"u16"); blob("BASS",words(per(n+24,428) for n in BASS),"u16")
def sample(name,x): v=np.clip(np.rint(x*120),-127,127).astype(np.int8); v=v[:len(v)//2*2]; v[:2]=0; blob(name,v.tobytes(),"s8")
FS=CLOCK/268; t=np.arange(int(FS*.55))/FS; f=261.6; e=np.minimum(1,(.55-t)/.02); sample("S_LEAD",sum(np.sin(2*np.pi*f*h*t+h)*np.exp(-t*(4+h*2.4))/h**.8 for h in range(1,8))*e*.42)
FS=CLOCK/428; t=np.arange(int(FS*.27))/FS; f=65.4; x=sum(np.sin(2*np.pi*f*h*t)/h*np.exp(-t*h*1.5) for h in range(1,12)); sample("S_BASS",x*np.minimum(1,(.27-t)/.03)*np.exp(-t*2)*.6)
FS=CLOCK/428; n=8192; t=np.arange(n)/FS
for nm,c in (("S_MINOR",(0,3,7)),("S_MAJOR",(0,4,7))): x=sum(np.sin(2*np.pi*round(130.8*2**(k/12)*h*(1+d)*n/FS)*np.arange(n)/n+h*k+d*900)/h**1.5 for k in c for h in range(1,7) for d in (-.004,.004)); sample(nm,x/np.abs(x).max()*.95)
blob("PADS",words(per(n,428) for n in (0,-4,-2,-5)),"u16"); FS=CLOCK/214; t=np.arange(16384)/FS
sample("S_KICK",(np.sin(2*np.pi*(45*t+60*.03*(1-np.exp(-t/.03))))*np.exp(-t/.09)*.95)[:5000]); sample("S_SNARE",(rng.normal(0,.3,16384)*np.exp(-t/.05)+np.sin(2*np.pi*185*t)*np.exp(-t/.04)*.4)[:4000]); hn=np.diff(rng.normal(0,.25,16385)); sample("S_HAT",(hn*np.exp(-t/.018))[:1400])
lo=np.convolve(rng.normal(0,1,16384+63),np.hanning(64)/14,"valid"); sample("S_BOOM",(lo*np.exp(-t/.16)*.8+np.sin(2*np.pi*60*t)*np.exp(-t/.1)*.3)[:8000])
# ---- the disc's own tune for the race: 10 seconds, stereo, 44100 numbers a second
FS=44100; n=FS*10; out=np.zeros((n+FS,2)); beat=4*4/60.; T=np.arange(FS)/FS
def add(at,x,l,r): i=int(at*FS); x=x[:max(0,n+FS-i)]; out[i:i+len(x),0]+=x*l; out[i:i+len(x),1]+=x*r
def note(f,d,kind):
    t=T[:int(d*FS)]
    if kind==0: x=sum(np.sign(np.sin(2*np.pi*f*(1+e)*t))*.33 for e in (-.004,0,.004)); x=np.convolve(x,np.ones(9)/9,"same"); e=np.exp(-t/.16)
    elif kind==1: x=np.sin(2*np.pi*f*t+2.2*np.exp(-t/.08)*np.sin(2*np.pi*f*t)); e=np.exp(-t/.22)
    else: x=sum(np.sin(2*np.pi*f*h*(1+d2)*t)/h for h in range(1,7) for d2 in (-.003,.003)); e=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.1)*.4
    return x*e*np.minimum(1,(d-t)/.005)
hz=lambda n:261.6*2**(n/12); step=8/60.
for i in range(int(10/step)):
    s4=i&31; f=hz(TUNE[s4]); at=i*step; add(at,note(f,.4,0),.20,.12); add(at+step*1.5,note(f*2,.3,0),.03,.08); add(at,note(hz(BASS[s4>>2])*(2 if i&1 else 1),.25,1),.30,.30)
    if s4%8==0:
        for k,c in enumerate(CHORD[s4>>3]): add(at,note(hz(c),min(.99,step*8),2),.07+.03*k,.13-.03*k)
    tt=T[:12000]
    if s4%4==0: add(at,np.sin(2*np.pi*(45*tt+60*.03*(1-np.exp(-tt/.03))))*np.exp(-tt/.1),.5,.5)
    if s4%4==2: add(at,rng.normal(0,1,12000)*np.exp(-tt/.06)*.3+np.sin(2*np.pi*185*tt)*np.exp(-tt/.05)*.4,.33,.33)
    add(at,np.diff(rng.normal(0,1,12001))*np.exp(-tt/.015),.05,.08)
out=out[:n]; out[-4410:]*=np.linspace(1,0,4410)[:,None]; out*=.8/np.abs(out).max(); print("tune peak",np.abs(out).max()); pcm=np.rint(out*32767).astype("<i2").tobytes(); pcm+=b"\0"*(-len(pcm)%2352)
os.makedirs(OUT,exist_ok=True); open(OUT+"/tune.pcm","wb").write(pcm); open(OUT+"/assets.bin","wb").write(DATA); open(OUT+"/assets.h","w").write("/* made by gen.py */\nextern const unsigned char assets[];\n"+"\n".join(HEAD)+"\n"); print("assets",len(DATA))
