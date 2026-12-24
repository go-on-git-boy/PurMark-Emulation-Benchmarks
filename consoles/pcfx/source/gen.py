# gen.py OUTDIR : draws everything the game shows, makes the film and the tables and writes them to assets.bin and assets.h. Own drawings, made by the lines below
import math,random,re,subprocess,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
OUT=sys.argv[1]; R=random.Random(16); DATA=bytearray(); HEAD=[]
def blob(name,b):
    while len(DATA)&15: DATA.append(0)
    HEAD.append(f"#define {name} ((const void*)(assets+{len(DATA)}))\n#define {name}_n {len(b)}"); DATA.extend(b)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def yuv(c):
    """a colour for the picture chip: 8 bits of light, 4 and 4 of colour"""
    r,g,b=c[:3]; y=.299*r+.587*g+.114*b; u=(b-y)/2.032+128; v=(r-y)/1.14+128
    u4=min(15,max(0,round(u/16))); v4=min(15,max(0,round(v/16))); return min(255,max(0,round(y)))<<8|u4<<4|v4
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
SZ=((64,64),(48,64),(36,64),(27,32),(20,32),(15,16),(11,16),(8,8))
SIZES=((64,64),(48,64),(36,64),(27,32),(20,32),(15,16),(11,16),(8,16))
def cell(a):
    """16 by 16 points, 4 planes"""
    return [sum(int(a[y,x]>>p&1)<<(15-x) for x in range(16)) for p in range(4) for y in range(16)]
def sprite(a):
    """a square of 64, 32 or 16: columns of 32 wide, in each the cells from left to right and down"""
    h,w=a.shape; r=[]
    if w==16: return cell(a)
    for X in range(0,w,32):
        for y in range(0,h,16):
            for x in (0,16): r+=cell(a[y:y+16,X+x:X+x+16])
    return r
def allsizes(im,pal): return sum((sprite(quant(small(im,n,b),pal)) for n,b in SIZES),[])
def tile_vdc(a): return [sum(int(a[y,x]>>p&1)<<(7-x) for x in range(8))|sum(int(a[y,x]>>(p+1)&1)<<(15-x) for x in range(8)) for p in (0,2) for y in range(8)]
def tile_king(a): return [int(a[y,x])<<12|int(a[y,x+1])<<8|int(a[y,x+2])<<4|int(a[y,x+3]) for y in range(8) for x in (0,4)]
def tiles(a,conv):
    T=[conv(np.zeros((8,8),np.uint8))]; M={bytes(64):0}; m=[]
    for y in range(0,a.shape[0],8):
        for x in range(0,a.shape[1],8):
            t=a[y:y+8,x:x+8]; k=t.tobytes()
            if k not in M: M[k]=len(T); T.append(conv(t))
            m.append(M[k])
    return sum(T,[]),m
def hue(pal,f): return [f(c) for c in pal]
def swap(a,b,c): return lambda p:(p[a],p[b],p[c])
def pals(d,n=256):
    r=[0x0088]*n
    for k,p in d.items():
        for i,c in enumerate(p): r[k*16+i]=yuv(c)
    return words(r)
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
def letter(c,k=1):
    a=np.zeros((8,8),np.uint8)
    for y in range(8):
        for x in range(8):
            if F[ord(c)-32][2+y]>>x&1: a[y,x]=k
    return a
blob("LETTERS",words(sum((tile_vdc(letter(chr(32+i))) for i in range(64)),[])+sum((tile_vdc(np.where(letter(chr(32+i))>0,1,2).astype(np.uint8)) for i in range(64)),[])+tile_vdc(np.full((8,8),2,np.uint8))+tile_vdc(np.full((8,8),3,np.uint8))+tile_vdc(np.full((8,8),6,np.uint8))+
    sum((tile_vdc(np.kron(letter(chr(32+i)),np.ones((2,2),np.uint8))[y:y+8,x:x+8]) for i in range(64) for y in (0,8) for x in (0,8)),[])))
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
# ---- sky (behind) and hills with bushes of their own (in front of it), tiles for the KING chip
S=np.array(s,np.uint8).reshape(128,512); C=S.copy(); HI=np.isin(S,(10,11,12,13,14))
for x in range(512):
    k=np.argmax(HI[:,x]) if HI[:,x].any() else 128; C[k:,x]=np.where(np.arange(k,128)%2==x%2,8,7)
hills=np.where(HI,S,0).astype(np.uint8)
T1,m1=tiles(C,tile_king); T2,m2=tiles(hills,tile_king); n1=len(T1)//16; print("sky",n1,"hills",len(T2)//16)
blob("SKY_T",words(T1+T2)); blob("SKY_M",words(1<<12|v for v in m1)); blob("HILL_M",words(1<<12|(v+n1) for v in m2))
# ---- the land: 512 by 512, 8 bits, colours 64 to 127: four kinds of light on 16 colours
LAND=[rgb(x) for x in "204818 2c6020 38782c 509838 70b048 90c858 b8b050 988038 705828 2858a0 3878c0 68a8e0 c8c0a8 a09888 183c14 e0d8c0".split()]
N=512; yy,xx=np.mgrid[0:N,0:N].astype(float); wrap=lambda d:np.minimum(np.abs(d),N-np.abs(d))
pts=[(R.randrange(N),R.randrange(N),R.choice([1,2,3,4,5,6,7,2,3])) for _ in range(90)]
D=np.stack([wrap(xx-a)+wrap(yy-b) for a,b,_ in pts]); o=np.argsort(D,0)[:2]; near=np.take_along_axis(D,o,0); c=np.array([q[2] for q in pts])[o[0]]
row=np.where(c%2==1,xx+yy/2,yy).astype(int); c=np.where((c>=5)&(row%6<2),c-1,c); lum=np.array([(i*7)%3 for i in range(90)])[o[0]]
c=np.where(near[1]-near[0]<4,14,c); rv=160+60*np.sin(yy*2*np.pi/N)+20*np.sin(yy*6*np.pi/N); dd=wrap(xx-rv)
c=np.where(dd<26,np.where(dd<16+3*np.sin(yy/9),9,10),np.where(dd<30,12,c)); rd=360+50*np.sin(xx*2*np.pi/N)+14*np.sin(xx*8*np.pi/N); e=np.abs(yy-rd)
c=np.where(e<9,np.where(e<6,13,15),c); c=np.where((e<1)&(xx%16<8),15,c)
nz=np.random.default_rng(3).integers(0,3,(N,N)); lum=np.clip(lum+(nz==0),0,3)
for i in range(420):
    x,y=R.randrange(N),R.randrange(N)
    if c[y,x] in (9,10,12,13,15): continue
    r=R.randrange(3,8); q=wrap(xx-x)**2+wrap(yy-y)**2<r*r; c=np.where(q,0,c); lum=np.where(q,np.where((xx-x)+(yy-y)<0,3,1),lum)
blob("LAND_B",(64+lum*16+c).astype(np.uint8).reshape(-1,2)[:,::-1].tobytes())
LP=[[tuple(min(255,int(v*f)) for v in q) for q in LAND] for f in (.72,.88,1.02,1.18)]
# ---- the things
blob("SHIP_S",words(sum((allsizes(ship(b),SHIP) for b in (18,0,-18)),[])))
blob("CAR_S",words(allsizes(car(),CAR))); blob("TREE_S",words(allsizes(tree(),TREE)))
blob("CROWD_S",words(sum((sprite(quant(small(critter(k),32,32),CRIT)) for k in range(4)),[])+sum((sprite(quant(small(crystal(k),16,16),CRYS)) for k in range(4)),[])))
sp=quant(small(crystal(0),16,16),CRYS)
gy,gx=np.mgrid[0:16,0:16]-7.5; rr=np.hypot(gx,gy); spark=np.where(rr<2.5,3,np.where(rr<4.5,10,np.where(rr<6,11,np.where(rr<7.5,12,0)))).astype(np.uint8)
blob("ROBO_S",words(allsizes(robot(0),ROBO)+cell(spark)))
def name(t):
    q=np.zeros((16,64),np.uint8); q[1:13,:len(t)*8+4]=2
    for i,ch in enumerate(t):
        l=letter(ch); q[4:12,2+i*8:10+i*8]=np.where(l>0,1,q[4:12,2+i*8:10+i*8])
    return q
# ---- the road
ROAD=[rgb(x) for x in "000000 58585f 606068 f0f0f0 f0f0f0 30903a 38a044 287c30 58585f 000000 000000 000000 000000 000000 000000 000000".split()]
def road():
    q=np.zeros((112,512),np.uint8)
    for y in range(112):
        h=(y+3)*1.45; n=(y+3)*.14
        for x in range(512):
            d=abs(x-255.5); k=5
            if y>40 and (x*7+y*13+(x*y>>3))%23==0: k=7
            if d<h+n: k=4
            if d<h: k=1
            if d<max(.6,h*.03): k=8
            if y>4 and abs(d-h*.93)<max(.5,h*.015): k=3
            q[y,x]=k
    return q
T,m=tiles(road(),tile_vdc); print("road",len(T)//16); blob("ROAD_T",words(T)); blob("ROAD_M",words([v+0x100|1<<12 for v in m]+[1<<12|0x100]*128+[v+0x100|2<<12 for v in m]+[1<<12|0x100]*128))
ROAD2=[ROAD[0],ROAD[2],ROAD[2],ROAD[3],rgb('d02828'),ROAD[6],ROAD[6],ROAD[5],ROAD[3]]+ROAD[9:]
T,m=tiles(np.hstack([g2,g2]),tile_king); print("ground",len(T)//16); blob("GROUND_T",words(T)); blob("GROUND_M",words(2<<12|v for v in m))
fy,fx=np.mgrid[0:64,0:512]; fog=np.clip(6+4*np.sin(fx*2*np.pi/128+np.sin(fy/7))+3*np.sin(fx*2*np.pi/256*3+fy/5)-abs(fy-32)/4,0,9).astype(int); fog=np.where(fog>1,fog+1,0).astype(np.uint8)
T,m=tiles(fog,tile_king); print("fog",len(T)//16); blob("FOG_T",words(T)); blob("FOG_M",words(3<<12|v for v in m)); FOG=[(0,0,0)]+[(60+i*18,90+i*15,140+i*10) for i in range(1,16)]; FOG=[tuple(min(255,v) for v in q) for q in FOG]
# ---- the maze: 4 walls of 64 by 64, column after column, colours 128 to 191, darker 64 more
# ---- the maze: 4 walls of 32 by 32 (column after column), 8 bits, colour 16 to 31 and so on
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
W4=[]
for k in range(4):
    a=np.array(tex(k),np.uint8).reshape(32,32); a=np.kron(a,np.ones((2,2),np.uint8)); n=np.random.default_rng(k).integers(0,9,(64,64)); a=np.where((n==0)&(a>6)&(a<13),a-1,a); W4.append(a+128+k*16)
blob("WALLS",b"".join(a.astype(np.uint8).tobytes() for a in W4))
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
blob("MAZE",bytes(int(ch) for r in MZ for ch in r))
SP={0:SHIP,1:hue(SHIP,swap(1,0,2)),2:hue(SHIP,swap(2,1,0)),3:hue(SHIP,swap(2,0,1)),4:CAR,5:hue(CAR,swap(2,1,0)),6:hue(CAR,swap(1,0,2)),7:hue(CAR,swap(0,0,2)),8:TREE,9:hue(TREE,lambda c:(min(255,c[0]+c[1]*3//4),c[1]*3//4,c[2]//2)),10:CRIT,11:hue(CRIT,swap(2,1,0)),12:hue(CRIT,swap(1,0,2)),13:hue(CRIT,swap(0,2,1)),14:CRYS,15:ROBO}
WL={8+k:WP[k] for k in range(4)}|{12+k:[tuple(int(v*.62) for v in q) for q in WP[k]] for k in range(4)}
blob("PAL_A",pals({0:HUD,1:SKY,2:GROUND,3:FOG,4:LP[0],5:LP[1],6:LP[2],7:LP[3]})); blob("PAL_R",pals({0:HUD,1:SKY}|{})); blob("PAL_ROAD",words([yuv(q) for q in ROAD+ROAD2])); blob("PAL_B",pals({0:HUD,1:SKY,2:CEIL,3:FLOOR}|WL)); blob("PAL_S",pals(SP))
# ---- numbers
blob("SINE",np.array([round(256*math.sin(i*math.pi/512)) for i in range(1024)],"<i2").tobytes())
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
hz=lambda n:min(4095,round(3579545/32/(261.6*2**(n/12))))
blob("TUNE",words(map(hz,TUNE))); blob("BASS",words(map(hz,BASS)))
W=lambda f:bytes(min(31,max(0,round(15.5+15.5*f(i/32)))) for i in range(32))
blob("WAVES",W(lambda t:math.sin(t*2*math.pi)*.7+math.sin(t*4*math.pi)*.3)+W(lambda t:1 if t<.25 else -1)+W(lambda t:1-2*t)+W(lambda t:4*abs(t-.5)-1))
# ---- drums for the two ADPCM voices, 4 bits a sample at 31.5 kHz / 2
STEP=[16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552]
def adpcm(x):
    p=i=0; o=[]
    for v in x:
        d=v-p; s=8 if d<0 else 0; q=min(7,int(abs(d)*8/STEP[i]-1)//2 if abs(d)*8/STEP[i]>1 else 0); p+=(-1 if s else 1)*(STEP[i]*(2*q+1)>>3); p=max(-0x4000,min(0x3fff,p)); i=max(0,min(48,i+[-1,-1,-1,-1,2,4,6,8][q])); o.append(s|q)
    while len(o)&1023: o.append(8 if len(o)&1 else 0)
    return words(o[i]|o[i+1]<<4|o[i+2]<<8|o[i+3]<<12 for i in range(0,len(o),4))
rng=np.random.default_rng(5); t=np.arange(4096)/15750.; kick=np.sin(2*np.pi*(45*t+60*.03*(1-np.exp(-t/.03))))*np.exp(-t/.09)*7000; sn=(rng.normal(0,1,4096)*np.exp(-t/.05)*2600+np.sin(2*np.pi*185*t)*np.exp(-t/.04)*3000)
blob("KICK",adpcm(kick)); blob("SNARE",adpcm(np.clip(sn,-8000,8000)))
# ---- the film: a planet that turns, 16 pictures of 256 by 240, packed as the RAINBOW chip wants them (like JPEG, 15 strips)
def huff(rows,codes):
    d={}; k=0
    for bits,first,n in rows:
        for i in range(n): d[codes[k]]=(first+i,bits); k+=1
    return d
hx=lambda s:list(bytes.fromhex(s)); runs=lambda skip:[r<<4|q for r in range(16) for q in range(1,9) if (r<<4|q) not in skip]
nine=[r<<4|9 for r in range(16)]
DCY=huff([(3,0,7),(4,14,1),(6,0x3c,1),(7,0x7a,2)],[0,2,3,4,5,6,7,1,8,9,15]); DCC=huff([(2,0,3),(3,6,1),(4,14,1),(5,30,1),(6,62,1),(7,126,1),(8,254,2)],list(range(10)))
def table(mins,maxs,codes): return {codes[b+i]:(mi+i,n) for n,(mi,ma,b) in enumerate(zip(mins,maxs[0],maxs[1])) if ma!=0xffff for i in range(ma-mi+1)}
F_=0xffff; amin=[0,0,0,4,10,24,0x36,0x74,0,0x1dc,0,0x778,0xf10]; cmin=[0,0,0,4,10,24,0x38,0x72,0,0x1dc,0,0x778,0xf10]
yl=hx("010203041105122100063141511322610771"); cl=hx("0102110321041231410051051322617132 81".replace(" ",""))
ACY=table(amin,([F_,F_,1,4,0xb,0x1a,0x39,0x76,F_,0x1dd,F_,0x787,0xf7f],[0,0,0,2,3,5,9,13,0,16,0,18,34]),yl+nine+runs(yl)+[0x10])
ACC=table(cmin,([F_,F_,1,4,0xb,0x1b,0x38,0x76,F_,0x1dd,F_,0x787,0xf7f],[0,0,0,2,3,5,10,11,0,16,0,18,34]),cl+nine+runs(cl)+[0x10])
ZZ=[0,1,8,16,9,2,3,10,17,24,32,25,18,11,4,5,12,19,26,33,40,48,41,34,27,20,13,6,7,14,21,28,35,42,49,56,57,50,43,36,29,22,15,23,30,37,44,51,58,59,52,45,38,31,39,46,53,60,61,54,47,55,62,63]
CM=np.array([[math.sqrt((1 if u==0 else 2)/8)*math.cos((2*x+1)*u*math.pi/16) for x in range(8)] for u in range(8)])
QY=np.array([[min(254,int(2+.55*(u+v)+(u*u+v*v)*.05)) for u in range(8)] for v in range(8)]); QC=np.array([[min(254,int(3+1.1*(u+v))) for u in range(8)] for v in range(8)])
class Bits:
    def __init__(s): s.v=0; s.n=0; s.o=bytearray()
    def put(s,v,n):
        s.v=s.v<<n|v; s.n+=n
        while s.n>=8: s.o.append(s.v>>(s.n-8)&255); s.n-=8; s.v&=(1<<s.n)-1
def mag(b,v,n): b.put(v if v>0 else v+(1<<n)-1,n) if n else None
def block(b,px,Q,dc,DC,AC):
    q=np.rint(CM@px@CM.T/4/Q).astype(int).ravel(); d=int(q[0])-dc; n=abs(d).bit_length(); b.put(*DC[n]); mag(b,d,n); run=0; z=[int(q[k]) for k in ZZ]
    last=max([k for k in range(1,64) if z[k]],default=0)
    for k in range(1,last+1):
        if not z[k]: run+=1; continue
        while run>15: b.put(*AC[0x10]); run-=16
        v=max(-511,min(511,z[k])); n=abs(v).bit_length(); b.put(*AC[run<<4|n]); mag(b,v,n); run=0
    if last<63: b.put(31,5)
    return int(q[0])
def film(im):
    a=np.array(im).astype(float); r,g,bl=a[...,0],a[...,1],a[...,2]; y=.299*r+.587*g+.114*bl; u=(bl-y)/2.032; v=(r-y)/1.14; y-=128; half=lambda c:(c[::2,::2]+c[1::2,::2]+c[::2,1::2]+c[1::2,1::2])/4; u=half(u); v=half(v); o=bytearray()
    for s in range(15):
        b=Bits(); dy=du=dv=0
        for c in range(16):
            for ox,oy in ((0,0),(0,8),(8,0),(8,8)): dy=block(b,y[s*16+oy:s*16+oy+8,c*16+ox:c*16+ox+8],QY,dy,DCY,ACY)
            du=block(b,u[s*8:s*8+8,c*8:c*8+8],QC,du,DCC,ACC); dv=block(b,v[s*8:s*8+8,c*8:c*8+8],QC,dv,DCC,ACC)
        b.put(0,7); d=bytes(b.o); n=len(d)+2+128; h=bytes([0xff,0xff,n>>8,n&255])+bytes(QY.astype(np.uint8).ravel())+bytes(QC.astype(np.uint8).ravel()); o+=h+d.replace(b"\xff",b"\xff\0")
    while len(o)&2047: o.append(0)
    return bytes(o)
def picture(f):
    y,x=np.mgrid[0:240,0:256].astype(float); st=np.random.default_rng(7); im=np.zeros((240,256,3)); neb=np.sin(x/37+np.sin(y/29)*1.5)+np.sin(y/41-x/53+1); neb2=np.sin(x/23-y/31+2)+np.sin(y/19+np.sin(x/47)*2)
    im[...,0]=26+24*np.clip(neb,0,2); im[...,1]=18+14*np.clip(neb2,0,2); im[...,2]=52+34*np.clip(neb+neb2*.4,0,2)
    for i in range(70): sx,sy,sb=st.integers(0,256),st.integers(0,240),st.integers(90,255); im[sy,(sx+f*(1+i%2)*8)%256]=sb*(.7+.3*math.sin(f*math.pi/8*(1+i%3)+i))
    cx,cy,r=138,104,78; dx=(x-cx)/r; dy=(y-cy)/r; d2=dx*dx+dy*dy; ins=d2<1; z=np.sqrt(np.clip(1-d2,0,1)); tl=.4; Y=dy*math.cos(tl)-z*math.sin(tl); Z=dy*math.sin(tl)+z*math.cos(tl); lo=np.arctan2(dx,Z)+f*2*math.pi/16/4; la=np.arcsin(np.clip(Y,-1,1))
    h=np.sin(lo*4+np.sin(la*5)*1.3)+np.sin(la*7+np.sin(lo*8)*.8)+.6*np.sin(lo*12+la*9)+.35*np.sin(lo*20-la*17); land=h>.35; cl=np.sin(lo*8+la*3+np.sin(la*11))+np.sin(la*13+np.sin(lo*4)*2)>1.05
    L=np.clip(-.5*dx-.45*dy+.74*z,0.04,1)[...,None]; col=np.where(land[...,None],np.stack([70+50*h,130+20*h,60+0*h],-1),np.stack([30+0*h,80+20*h,170+20*h],-1)); col=np.where(cl[...,None],[235,240,245],col); im=np.where(ins[...,None],col*L*1.15,im)
    rim=np.exp(-((np.sqrt(d2)-1)*12)**2)[...,None]*np.clip(-.5*dx-.45*dy+.5,0,1)[...,None]; im=im+rim*np.array([60,120,200])
    q=np.hypot((x-cx)*.96+(y-cy)*.28,((y-cy)*.96-(x-cx)*.28)*4.6)/r; ring=(q>1.3)&(q<1.75)&~(ins&(((y-cy)*.96-(x-cx)*.28)<0)); band=(170+50*np.sin(q*60))[...,None]*np.array([1,.85,.62]); im=np.where(ring[...,None],im*.35+band*.65,im)
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8))
FL=[film(picture(f)) for f in range(16)]; print("film",[len(f) for f in FL]); big=max(map(len,FL)); blob("FILM",b"".join(f.ljust(big,b"\0") for f in FL)); HEAD.append(f"#define FILM_1 {big}")
os.makedirs(OUT,exist_ok=True); open(OUT+"/assets.bin","wb").write(DATA); open(OUT+"/assets.h","w").write("/* made by gen.py */\nextern const unsigned char assets[];\n"+"\n".join(HEAD)+"\n"); print("assets",len(DATA))
