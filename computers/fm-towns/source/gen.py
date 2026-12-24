# gen.py OUTDIR : draws everything the game shows and makes its tables, drums and the disc's tune; writes assets.bin, assets.h and tune.pcm. Own drawings and sounds, made by the lines below
import math,random,re,subprocess,sys,os
import numpy as np
from PIL import Image,ImageDraw
OUT=sys.argv[1]; R=random.Random(16); DATA=bytearray(); HEAD=[]
def blob(name,b,t="u8"):
    while len(DATA)&3: DATA.append(0)
    HEAD.append(f"#define {name} ((const {t}*)(assets+{len(DATA)}))\n#define {name}_n {len(b)}"); DATA.extend(b)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def col(c):
    """a colour as the machine wants it: 5 bits each of green, red and blue"""
    r,g,b=(min(31,max(0,int(v)*31//255)) for v in c[:3]); return g<<10|r<<5|b
def words(l): return np.array(list(l),dtype="<u2").tobytes()
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    a=np.array(im.convert("RGBA")).astype(int); p=np.array(pal[1:]); d=((a[:,:,None,:3]-p[None,None])**2).sum(3).argmin(2)+1; return np.where(a[:,:,3]<128,0,d).astype(np.uint8)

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
CAR=[rgb(x) for x in "000000 181818 202028 a01020 80c0f0 d0f0ff d02030 ff6060 801020 ffe060 f0f0f0 606068 e04848 b01828 ff9090 501018".split()]
TREE=[rgb(x) for x in "000000 704020 a06030 105020 107030 209040 30b050 60d060 18682c 28a048 48c058 0c4018 583018 184828 80e878 206038".split()]
SHIP=[rgb(x) for x in "000000 405070 7090c0 c03040 a0b8d8 d0e0f0 204080 60c0ff ffb030 ffffc0 586888 8098c0 902030 ffffff b8cce4 303c58".split()]
CRIT=[rgb(x) for x in "000000 903010 c05018 402818 e07020 ff9830 ffd890 ffffff 181828 c03030 f0b060 ffc070 803018 b0a0a0 ffb850 e08848".split()]
ROBO=[rgb(x) for x in "000000 404858 282c38 586478 788498 a8b4c4 303848 ff4030 8894a8 101018 ffd040 c0c8d8 ffffff d0d8e0 e8ecf4 b0b8c8".split()]
CRYS=[rgb(x) for x in "000000 20a0c0 80f0ff ffffff 50c8e0 c0f8ff 108098 40b8d0 a0f4ff 60d8f0 fff0a0 ffc040 ff8020 e0ffff 0c6078 ff4020".split()]
def small(im,n,box): # n large, standing on the middle of the lower edge of a square of box
    a=im.resize((n,n),Image.BOX if n<64 else Image.LANCZOS); o=Image.new("RGBA",(box,box)); o.paste(a,((box-n)//2,box-n)); return o
def hue(pal,f): return [f(c) for c in pal]
def swap(a,b,c): return lambda p:(p[a],p[b],p[c])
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
GROUND=[rgb(x) for x in "000000 207028 30a038 60d050 704828 8c6038 583818 a8784c 105020 189040 ffd040 ff6080 ffffff 40b848 402810 c09060".split()]
p=[0]*(256*64)
for x in range(256):
    top=30+int(3*w(x,4,0)+2*w(x,9,1)); bush=30-int(max(0,18*abs(w(x,3,.6))-7+3*w(x,29,0)))
    for y in range(64):
        c=0
        if bush<=y<top+2: c=8 if (x+y)%5 and y>bush+1 else 9 if y>bush else 13
        if y>=top: c=3 if y<top+2 else 2 if y<top+5+(x*7%4) else 5 if (x*3+y*7)%17 else 7
        if y>top+14: c=4 if (x*5+y*3)%13 else 6
        if y>top+26: c=6 if (x*3+y*5)%19 else 14
        p[y*256+x]=c
for i in range(14):
    x=(i*37+9)%256; y=30+int(3*w(x,4,0)+2*w(x,9,1))-3; k=(10,11,12)[i%3]
    for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): p[(y+b)*256+(x+a)%256]=k if (a or b) else 10
g2=np.array(p,np.uint8).reshape(64,256)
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
SP={0:SHIP,1:hue(SHIP,swap(1,0,2)),2:hue(SHIP,swap(2,1,0)),3:hue(SHIP,swap(2,0,1)),4:CAR,5:hue(CAR,swap(2,1,0)),6:hue(CAR,swap(1,0,2)),7:hue(CAR,swap(0,0,2)),8:TREE,9:hue(TREE,lambda c:(min(255,c[0]+c[1]*3//4),c[1]*3//4,c[2]//2)),10:CRIT,11:hue(CRIT,swap(2,1,0)),12:hue(CRIT,swap(1,0,2)),13:hue(CRIT,swap(0,2,1)),14:CRYS,15:ROBO}
# ---- things for the sprite chip: squares of 16 points, 16 colours, 128 bytes each. Number 128 is the first the chip can reach
PAT=bytearray(); PLACE=[]; MASK=[]
def cell(a): PAT.extend((a[:,::2]|a[:,1::2]<<4).astype(np.uint8).tobytes())
def cells(a):
    h,w=a.shape
    for y in range(0,h,16):
        for x in range(0,w,16): cell(a[y:y+16,x:x+16])
def pattern(): return 128+len(PAT)//128
def things(name,ims,pal):
    """each picture in 8 sizes; squares without a point are left out by a mask"""
    HEAD.append(f"#define {name} {pattern()}\n#define {name}_SET {len(MASK)}")
    for im in ims:
        at=0; pl=[]; mk=[]
        for n in (64,48,36,27,20,15,11,8):
            b=(n+15)//16*16; a=quant(small(im,n,b),pal); cells(a); pl.append(at); at+=(b//16)**2; mk.append(sum(1<<(y//16*(b//16)+x//16) for y in range(0,b,16) for x in range(0,b,16) if a[y:y+16,x:x+16].any()))
        MASK.append(mk); PLACE[:]=pl; HEAD.append(f"#define {name}_ALL {at}") if im is ims[0] else None
things("SHIP",[ship(b) for b in (18,0,-18)],SHIP); things("CAR",[car()],CAR); things("TREE",[tree()],TREE); things("ROBOT",[robot(0),robot(1)],ROBO)
HEAD.append(f"#define FIGURE {pattern()}")
for k in range(4): cells(quant(small(critter(k),32,32),CRIT))
HEAD.append(f"#define CRYSTAL {pattern()}")
for k in range(4): cells(quant(small(crystal(k),16,16),CRYS))
gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy); HEAD.append(f"#define SPARK {pattern()}"); cells(np.where(rr<2.5,3,np.where(rr<4.5,10,np.where(rr<6,11,np.where(rr<7.5,12,0)))).astype(np.uint8))
HEAD.append(f"#define NAMES {pattern()}")
for t in ("FLIGHT","RACE","CROWD","BATTLE"): cells(name(t))
bar=np.zeros((16,16),np.uint8); bar[4:12,0:7]=2; bar[5:11,1:6]=6; HEAD.append(f"#define BAR {pattern()}"); cells(bar); bar[5:11,1:6]=3; cells(bar); print("patterns",pattern()-128,"of 896")
SP[14]=CRYS; SP[13]=HUD[:16]; blob("PATTERNS",bytes(PAT)); blob("COLOURS",words(sum(([0x8000]+[col(c) for c in SP[k][1:]] for k in range(16)),[])),"u16"); blob("PLACE",bytes(PLACE)); blob("MASK",words(sum(MASK,[])),"u16")
# ---- the sky, 512 points round, column after column; the hills stand in its lower part
S=np.array(s,np.uint8).reshape(128,512); blob("SKY_P",S.tobytes()); blob("SKY_C",words(map(col,SKY)),"u16")
# ---- the land: heights and colours, 256 by 256, both wrap round
N=256; yy,xx=np.mgrid[0:N,0:N]; rg=np.random.default_rng(11); H=np.zeros((N,N))
for o in range(2,8):
    g=1<<o; v=rg.normal(0,1,(g,g)); st=N//g; a=xx//st; b=yy//st; f=lambda t:t*t*(3-2*t); u=f(xx%st/st); q=f(yy%st/st); H+=.5**(o*.95)*((v[b,a]*(1-u)+v[b,(a+1)%g]*u)*(1-q)+(v[(b+1)%g,a]*(1-u)+v[(b+1)%g,(a+1)%g]*u)*q)
H=(H-H.min())/(H.max()-H.min()); H=np.clip((H-.36)/.64,0,1)**1.35*200; water=H<1; lt=(np.roll(H,1,1)-np.roll(H,-1,1))*.09+(np.roll(H,1,0)-np.roll(H,-1,0))*.05; nz=rg.random((N,N))
band=np.where(water,0,np.where(H<7,1,np.where(H<32,2,np.where(H<62,3,np.where(H<96,4,np.where(H<130,5,np.where(H<152,6,7)))))))
band=np.where(~water&(nz<.25)&(band<7),np.minimum(band+1,7),band); L=np.clip(4+np.rint(-lt*2.2+(nz-.5)*1.2),0,7).astype(int); L=np.where(water,3+(nz<.2)+((yy//3+xx//7)%5==0),L); C=band*8+L
base=[(30,84,170),(208,190,120),(70,150,50),(44,116,40),(96,116,56),(128,104,76),(150,142,136),(240,244,250)]; pal=[tuple(v*(.5+.125*l) for v in b) for b in base for l in range(8)]; haze=(176,204,244)
blob("LAND",words((C|H.astype(int)<<8).ravel()),"u16"); blob("LAND_C",words(col(tuple(p*(1-f)+h*f for p,h in zip(c,haze))) for k in range(8) for f in ((k/7)**1.5*.86,) for c in pal),"u16")
# ---- the road, 112 lines of 512
q=np.zeros((112,512),np.uint8)
for y in range(112):
    h=(y+3)*1.45; n=(y+3)*.14
    for x in range(512):
        d=abs(x-255.5); k=5
        if y>40 and (x*7+y*13+(x*y>>3))%23==0: k=7
        if d<h+n: k=4
        if d<h: k=1 if y<20 or (x*5+y*11)%13 else 9
        if d<max(.6,h*.03): k=8
        if y>4 and abs(d-h*.93)<max(.5,h*.015): k=3
        q[y,x]=k
blob("ROAD_P",q.tobytes()); r1="000000 58585f 606068 f0f0f0 f0f0f0 30903a 38a044 287c30 58585f 626268".split(); r2="000000 606068 606068 f0f0f0 d02828 38a044 38a044 30903a f0f0f0 6a6a72".split(); blob("ROAD_C",words(col(rgb(x)) for x in r1+["000000"]*6+r2+["000000"]*6),"u16")
# ---- the ground of the crowd's scene, 512 by 256, wraps round both ways: a garden from above with paths and ponds
yy,xx=np.mgrid[0:256,0:512]; r=np.random.default_rng(5); a=np.sin(xx*2*np.pi/256+np.sin(yy*2*np.pi/128)*1.2)+np.sin(yy*2*np.pi/128+np.sin(xx*2*np.pi/512)*2); nz=r.random((256,512)); g=np.where(nz<.12,3,np.where((xx//16+yy//16)%2==0,1,2)); g=np.where(a<-1.05,np.where((yy+(np.sin(xx*2*np.pi/32)*2).astype(int))%8<1,9,8),np.where(a<-.9,7,g)); p=np.abs(a-.55); g=np.where(p<.2,np.where((xx//2*3+yy//2*7)%11<2,6,5),np.where(p<.25,4,g))
for i in range(150):
    x,y=int(r.integers(0,512)),int(r.integers(0,256))
    if g[y,x]>3: continue
    k=10+i%4
    for u,v in ((0,-2),(2,0),(0,2),(-2,0),(1,-1),(1,1),(-1,1),(-1,-1),(0,-1),(1,0),(0,1),(-1,0)): g[(y+v)%256,(x+u)%512]=k
    g[y,x]=14
blob("GARDEN_P",(g[:,::2]|g[:,1::2]<<4).astype(np.uint8).tobytes()); blob("GARDEN_C",words(col(rgb(x)) for x in "000000 2f7a34 347f38 429048 8a6a3c b89a62 a6884f 88a050 2860a8 5088d0 e05878 f0c040 b070e0 f0f0f0 fff0a0 000000".split()),"u16")
# ---- the maze's walls: 4 of 64 by 64, column after column
W4=[]
for k in range(4):
    a=np.array(tex(k),np.uint8).reshape(32,32); a=np.kron(a,np.ones((2,2),np.uint8)); n=np.random.default_rng(k).integers(0,9,(64,64)); W4.append(np.where((n==0)&(a>6)&(a<13),a-1,a)+k*16)
blob("WALLS",np.array(W4,np.uint8).tobytes()); blob("WALL_C",words(col(tuple(v*(1-d*.115) for v in c)) for d in range(8) for w4 in WP for c in w4),"u16"); blob("ROOM_C",words(col(CEIL[min(15,y*16//96)]) if y<96 else col(FLOOR[min(15,(y-96)*16//96)]) for y in range(192)),"u16")
blob("LETTERS",bytes(v&255 for i in range(64) for v in F[i][2:10])); blob("SIGNS_C",words(map(col,HUD)),"u16")
# ---- numbers
blob("SINE",np.array([round(256*math.sin(i*math.pi/512)) for i in range(1024)],"<i2").tobytes(),"s16")
# ---- sound: notes for the FM chip (block and number), pads and drums for the sample chip (sign and size, 20833 bytes a second)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]; CHORD=[(0,3,7),(-4,0,3),(-2,2,5),(-5,-1,2)]
def fm(n):
    f=261.6*2**(n/12); b=0
    while f*2**21/55556/2**b>1300: b+=1
    return b<<11|round(f*2**21/55556/2**b)
blob("TUNE",words(map(fm,TUNE)),"u16"); blob("BASS",words(map(fm,BASS)),"u16"); blob("PADS",words(round(2048*2**(n/12)) for c in CHORD for n in c),"u16")
rng=np.random.default_rng(5); FS=20833.; t=np.arange(16384)/FS; WAVE=bytearray()
def sample(name,x,loop=None):
    v=np.clip(np.rint(x*126),-126,126).astype(int); b=bytes((128+a if a>=0 else -a) if a else 128 for a in v); b+=b"\xff"; at=len(WAVE)
    if loop is None: b=b[:-1]+b"\x80"*16; loop=len(b)-8; b+=b"\xff"
    HEAD.append(f"#define {name} {at>>8}\n#define {name}_L {at+loop}"); WAVE.extend(b); WAVE.extend(b"\x80"*(-len(WAVE)&255))
sample("W_KICK",(np.sin(2*np.pi*(45*t+60*.03*(1-np.exp(-t/.03))))*np.exp(-t/.09)*.95)[:7000]); sample("W_SNARE",(rng.normal(0,.3,16384)*np.exp(-t/.05)+np.sin(2*np.pi*185*t)*np.exp(-t/.04)*.4)[:5000]); hn=np.diff(rng.normal(0,.25,16385)); sample("W_HAT",(hn*np.exp(-t/.018))[:1800])
lo=np.convolve(rng.normal(0,1,16384+63),np.hanning(64)/14,"valid"); sample("W_BOOM",(lo*np.exp(-t/.16)*.8+np.sin(2*np.pi*60*t)*np.exp(-t/.1)*.3)[:9000])
P=np.arange(4096)/4096; pad=sum(np.sin(2*np.pi*(P*round(261.6*4096/FS*h*(1+d))+ph))/h**1.3 for h in range(1,9) for d,ph in ((-.012,.1*h),(0,.37*h),(.012,.71*h))); sample("W_PAD",pad/np.abs(pad).max()*.8,0)
blob("WAVE",bytes(WAVE)); print("samples",len(WAVE),"of 65536")
# ---- the disc's own tune for the race: 11 seconds, stereo, 44100 numbers a second
FS=44100; n=FS*11; out=np.zeros((n+FS,2)); beat=4*4/60.; T=np.arange(FS)/FS
def add(at,x,l,r): i=int(at*FS); x=x[:max(0,n+FS-i)]; out[i:i+len(x),0]+=x*l; out[i:i+len(x),1]+=x*r
def note(f,d,kind):
    t=T[:int(d*FS)]
    if kind==0: x=sum(np.sign(np.sin(2*np.pi*f*(1+e)*t))*.33 for e in (-.004,0,.004)); x=np.convolve(x,np.ones(9)/9,"same"); e=np.exp(-t/.16)
    elif kind==1: x=np.sin(2*np.pi*f*t+2.2*np.exp(-t/.08)*np.sin(2*np.pi*f*t)); e=np.exp(-t/.22)
    else: x=sum(np.sin(2*np.pi*f*h*(1+d2)*t)/h for h in range(1,7) for d2 in (-.003,.003)); e=np.minimum(1,t/.08)*np.minimum(1,(d-t)/.1)*.4
    return x*e*np.minimum(1,(d-t)/.005)
hz=lambda n:261.6*2**(n/12); step=8/60.
for i in range(int(11/step)):
    s4=i&31; f=hz(TUNE[s4]); at=i*step; add(at,note(f,.4,0),.20,.12); add(at+step*1.5,note(f*2,.3,0),.03,.08); add(at,note(hz(BASS[s4>>2])*(2 if i&1 else 1),.25,1),.30,.30)
    if s4%8==0:
        for k,c in enumerate(CHORD[s4>>3]): add(at,note(hz(c),min(.99,step*8),2),.07+.03*k,.13-.03*k)
    tt=T[:12000]
    if s4%4==0: add(at,np.sin(2*np.pi*(45*tt+60*.03*(1-np.exp(-tt/.03))))*np.exp(-tt/.1),.5,.5)
    if s4%4==2: add(at,rng.normal(0,1,12000)*np.exp(-tt/.06)*.3+np.sin(2*np.pi*185*tt)*np.exp(-tt/.05)*.4,.33,.33)
    add(at,np.diff(rng.normal(0,1,12001))*np.exp(-tt/.015),.05,.08)
out=out[:n]; out[-4410:]*=np.linspace(1,0,4410)[:,None]; out*=.8/np.abs(out).max(); print("tune peak",np.abs(out).max()); pcm=np.rint(out*32767).astype("<i2").tobytes(); pcm+=b"\0"*(-len(pcm)%2352)
os.makedirs(OUT,exist_ok=True); open(OUT+"/tune.pcm","wb").write(pcm); open(OUT+"/assets.bin","wb").write(DATA); open(OUT+"/assets.h","w").write("/* made by gen.py */\nextern const unsigned char assets[];\n"+"\n".join(HEAD)+"\n"); print("assets",len(DATA))
