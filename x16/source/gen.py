# gen.py : draws everything the game shows and writes it to assets.s, packed. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw,ImageFilter
R=random.Random(16)
out=[]; flat=[]; sizes={}
def pack(b):
    """n<64: n+1 bytes follow; <128: (n&63)+2 bytes again from up to 255 back; else (n&127)+3 from further back. The shortest way through"""
    b=bytes(b); N=len(b); at={}; M=[None]*N
    for i in range(N):
        near=far=(0,0)
        for j in reversed(at.get(b[i:i+2],[])[-300:]):
            d=i-j; m=130 if d>255 else 65
            if d<2: continue # the video chip reads one byte ahead
            if (far if d>255 else near)[0]>=m: continue
            n=2
            while n<m and i+n<N and b[j+n]==b[i+n]: n+=1
            if d<256: near=max(near,(n,d),key=lambda v:v[0])
            if n>max(far[0],2): far=(n,d)
        M[i]=(near,far); at.setdefault(b[i:i+2],[]).append(i)
    C=[0]*(N+1); W=[None]*N
    for i in range(N-1,-1,-1):
        best=(1e9,)
        for n in range(1,min(64,N-i)+1):
            c=1+n+C[i+n]
            if c<best[0]: best=(c,n,0)
        near,far=M[i]
        for n in range(2,near[0]+1):
            if 2+C[i+n]<best[0]: best=(2+C[i+n],n,near[1])
        for n in range(3,far[0]+1):
            if 3+C[i+n]<best[0]: best=(3+C[i+n],n,far[1])
        C[i]=best[0]; W[i]=best[1:]
    r=bytearray(); i=0
    while i<N:
        n,d=W[i]
        if not d: r.append(n-1); r+=b[i:i+n]
        elif d<256 and n<66: r+=bytes([64|n-2,d])
        else: r+=bytes([128|n-3,d&255,d>>8])
        i+=n
    return bytes(r)
def blob(name,b,packed=True):
    p=pack(b) if packed else bytes(b); sizes[name]=(len(b),len(p))
    (out if packed else flat).append(f"\t.export _{name}\n_{name}:"+"".join("\n\t.byte "+",".join(map(str,p[i:i+32])) for i in range(0,len(p),32)))
def col(c): return bytes([(c[1]>>4)<<4|c[2]>>4,c[0]>>4])
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    im=im.convert("RGBA"); r=[]
    for p in im.get_flattened_data():
        r.append(0 if p[3]<128 else 1+min(range(len(pal)-1),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k+1],p[:3]))))
    return r
def nib(px): return bytes(px[i]<<4|px[i+1] for i in range(0,len(px),2))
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
def sizesof(im,pal,l=SZ): return b"".join(nib(quant(small(im,n,b),pal)) for n,b in l)
def hue(pal,f): return [f(c) for c in pal]
def swap(a,b,c): return lambda p:(p[a],p[b],p[c])
def pals(d):
    r=bytearray(512)
    for k,p in d.items():
        for i,c in enumerate(p[:16]): r[(k*16+i)*2:(k*16+i)*2+2]=col(c)
    return r
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
# ---- letters: 8 by 8 for the pages, the names of the scenes as pictures
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
blob("letters",b"".join(bytes(int(f"{r&255:08b}"[::-1],2) for r in f[2:10]) for f in F)+bytes([255]*8),False)
def name(t):
    px=[0]*(64*16)
    for i in range(len(t)*8+4):
        for y in range(1,13): px[y*64+i]=2
    for i,c in enumerate(t):
        for y in range(9):
            for x in range(8):
                if F[ord(c)-32][2+y]>>x&1 and y+3<16: px[(y+3)*64+2+i*8+x]=1
    return nib(px)
blob("names",b"".join(map(name,("FLIGHT","RACE","CROWD","BATTLE"))))
# ---- the sky with hills: 4 bits, tiles of 8 by 8, a map of 64 by 32
def tiles(px,w,h,flip=True):
    """picture to tiles, each only once"""
    T=[bytes(32)]; M={T[0]:0}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            t=[px[(y+j)*w+x:(y+j)*w+x+8] for j in range(8)]; a=nib(sum(t,[])); b=nib(sum((r[::-1] for r in t),[]))
            if a in M: m.append(M[a])
            elif flip and b in M: m.append(M[b]|0x400)
            else: M[a]=len(T); m.append(len(T)); T.append(a)
    return b"".join(T),m
SKY=[rgb(x) for x in "000000 2040a0 3058b8 4070c8 5888d8 78a0e8 98b8f0 b8d0f8 d8e8ff ffffff 8098c0 607898 486080 385068 2c4050 e0c8a0".split()]
W,H=256,128; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=96+w(x,3,1)*9+w(x,7,2)*5+w(x,17,0)*2; b=110+w(x,2,4)*7+w(x,5,1)*4+w(x,13,3)*2
    for y in range(H):
        v=y/18; k=int(v)+(1 if (v%1)*4>((x&1)*2+(y&1)*3)%4+.5 else 0); c=1+min(k,7)
        if y>a: c=10 if y<a+3 else 11 if (x*3+y*5)%11 else 12
        if y>b: c=12 if y<b+2 else 13 if (x*5+y*3)%13 else 14
        s[y*W+x]=c
for i in range(9):
    cx=(i*61)%W; cy=22+(i*29)%50; n=R.Random(i) if 0 else random.Random(i)
    for k in range(6):
        ox=n.randrange(-16,17); r=n.randrange(4,9)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r: s[(cy+y)*W+(cx+ox+x)%W]=9 if y<0 else 8
T,m=tiles(s,W,H); blob("sky_t",T); blob("sky_m",b"".join(bytes([v&255,v>>8|0x10]) for y in range(16) for v in m[y*32:y*32+32]*2)); print("sky tiles",len(T)//32,file=sys.stderr)
# ---- the land under the ships: 128 by 128, 8 bits, colours 32 to 47
LAND=[rgb(x) for x in "204818 2c6020 38782c 509838 70b048 90c858 b8b050 988038 705828 2858a0 3878c0 68a8e0 c8c0a8 a09888 183c14 e0d8c0".split()]
g=[0]*16384; P=[(R.randrange(128),R.randrange(128),R.choice([1,2,3,4,5,6,7,2,3])) for _ in range(26)]
for y in range(128):
    for x in range(128):
        q=sorted((min(abs(x-a),128-abs(x-a))+min(abs(y-b),128-abs(y-b))*1.0,c) for a,b,c in P); c=q[0][1]
        if c>=5 and (x+y//2 if c&1 else y)%4==0: c-=1
        if q[1][0]-q[0][0]<2: c=14
        rv=(40+18*math.sin(y*2*math.pi/128)+6*math.sin(y*6*math.pi/128)); dd=min(abs(x-rv),128-abs(x-rv))
        if dd<8: c=9 if dd<4 else 10
        elif dd<9.5: c=12
        rd=(90+14*math.sin(x*2*math.pi/128)); 
        if abs(y-rd)<3: c=13 if abs(y-rd)<2 or x%8<4 else 15
        g[y*128+x]=32+c
blob("land_t",b"".join(bytes(g[(y*8+j)*128+x*8+i] for j in range(8) for i in range(8)) for y in range(16) for x in range(16)))
ships=[ship(b) for b in (18,0,-18)]
blob("ships",b"".join(nib(quant(small(i,64,64),SHIP)) for i in ships)+b"".join(nib(quant(small(i,32,32),SHIP)) for i in ships)+nib(quant(small(ships[1],16,16),SHIP)))
blob("pal_flight",pals({0:HUD,1:SKY,2:LAND,3:SHIP,4:hue(SHIP,swap(1,0,2)),5:hue(SHIP,swap(2,1,0)),6:hue(SHIP,swap(2,0,1))}))
# ---- the road: 512 by 112, twice, 4 bits
ROAD=[rgb(x) for x in "000000 58585f 606068 f0f0f0 f0f0f0 30903a 38a044 287c30 58585f 000000 000000 000000 000000 000000 000000 000000".split()]
def road():
    p=[0]*(512*112)
    for y in range(112):
        z=112/(y+3); h=(y+3)*1.45; n=(y+3)*.14
        for x in range(512):
            d=abs(x-255.5); c=5
            if y>40 and (x*7+y*13+(x*y>>3))%23==0: c=7
            if d<h+n: c=4
            if d<h: c=1
            if d<max(.6,h*.03): c=8
            if y>4 and abs(d-h*.93)<max(.5,h*.015): c=3
            p[y*512+x]=c
    return p
T,m=tiles(road(),512,112); print("road tiles",len(T)//32,file=sys.stderr); blob("road_t",T); blob("road_m",b"".join(bytes([v&255,v>>8|0x20]) for v in m))
blob("car",nib(quant(small(car(),64,64),CAR))); blob("tree",nib(quant(small(tree(),64,64),TREE)))
blob("pal_race",pals({0:HUD,1:SKY,2:ROAD,7:[ROAD[0],ROAD[2],ROAD[2],ROAD[3],rgb('d02828'),ROAD[6],ROAD[6],ROAD[5],ROAD[3]]+ROAD[9:],3:CAR,4:hue(CAR,swap(2,1,0)),5:hue(CAR,swap(1,0,2)),6:hue(CAR,swap(0,0,2)),8:TREE,9:hue(TREE,lambda c:(min(255,c[0]+c[1]*3//4),c[1]*3//4,c[2]//2))}))
# ---- the crowd's ground: tiles in front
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
T,m=tiles(p,256,64); print("ground tiles",len(T)//32,file=sys.stderr); blob("ground_t",T); blob("ground_m",b"".join(bytes([v&255,v>>8|0x20]) for y in range(8) for v in m[y*32:y*32+32]*2))
blob("crowd_s",b"".join(nib(quant(small(critter(k),32,32),CRIT)) for k in range(4))+b"".join(nib(quant(small(crystal(k),16,16),CRYS)) for k in range(4)))
blob("pal_crowd",pals({0:HUD,1:SKY,2:GROUND,3:CRIT,4:hue(CRIT,swap(2,1,0)),5:hue(CRIT,swap(1,0,2)),6:hue(CRIT,swap(0,2,1)),7:CRYS}))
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
W4=[tex(k) for k in range(4)]; blob("walls",[W4[k][(tx*8+x)*32+ty*8+y] for k in range(4) for ty in range(4) for tx in range(4) for y in range(8) for x in range(8)])
WP=[[tuple(int(b*(.15+i*.06)) for b in base) for i in range(16)] for base in ((255,110,70),(150,180,220),(200,140,70),(110,190,150))]
WP[3][15]=(120,255,240); WP[3][13]=(10,60,60); WP[1][14]=(255,230,150)
CEIL=[(int(20+i*2.5),int(24+i*3),int(44+i*5)) for i in range(16)][::-1]; FLOOR=[(30+i*6,26+i*5,24+i*4) for i in range(16)]
B={0:HUD,1:CEIL,2:FLOOR,3:ROBO,4:CRYS,5:[tuple((v+255*2)//3 for v in c) for c in ROBO]}
for k in range(4): B[8+k]=WP[k]; B[12+k]=[tuple(int(v*.62) for v in c) for c in WP[k]]
blob("pal_battle",pals(B))
blob("robot",nib(quant(small(robot(0),64,64),ROBO)))
blob("spark",nib([0,0,0,12,12,0,0,0, 0,0,12,11,11,12,0,0, 0,12,11,10,10,11,12,0, 12,11,10,3,3,10,11,12, 12,11,10,3,3,10,11,12, 0,12,11,10,10,11,12,0, 0,0,12,11,11,12,0,0, 0,0,0,12,12,0,0,0]))
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
blob("maze",bytes(int(c) for r in MZ for c in r),False)
# ---- numbers
blob("sine",bytes(round(127*math.sin(i*math.pi/128))&255 for i in range(256)),False)
blob("sinq",bytes(min(255,round(256*math.sin(i*math.pi/512))) for i in range(257)),False)
d=[min(65535 if i==0 else round(256/abs(math.sin(i*math.pi/512))),0x7000) for i in range(257)]; blob("ray_lo",bytes(v&255 for v in d),False); blob("ray_hi",bytes(v>>8 for v in d),False)
blob("fish",bytes(min(255,round(256*math.cos((x-79.5)*math.pi/512))) for x in range(160)),False)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
hz=lambda n:round(261.6*2**(n/12)/(25e6/512/131072))
for n,l in (("tune",TUNE),("bass",BASS)): blob(n,b"".join(hz(v).to_bytes(2,"little") for v in l),False)
print("; made by gen.py\n\t.segment \"RODATA\"\n"+"\n".join(flat)+"\n\t.segment \"ASSET\"\n"+"\n".join(out)); print({k:v for k,v in sizes.items()},"packed",sum(v[1] for v in sizes.values()),file=sys.stderr)
