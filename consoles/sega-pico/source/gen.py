# gen.py : draws everything the game shows and calculates its tables: assets.h. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw
R=random.Random(16); OUT_=["/* made by gen.py */"]
def arr(n,t,v): v=list(v); OUT_.append(f"const {t} {n}[{len(v)}] __attribute__((aligned(2)))={{{','.join(map(str,v))}}};")
def blob(n,b): b=bytes(b); b+=bytes(-len(b)%2); arr(n,"u16",[b[i]<<8|b[i+1] for i in range(0,len(b),2)])
def col(c): v=sum(min(7,round(x*7/255))<<k for x,k in zip(c,(1,5,9))); return bytes([v>>8,v&255]) # 3 bits a colour
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    im=im.convert("RGBA"); r=[]
    for p in im.get_flattened_data():
        r.append(0 if p[3]<128 else 1+min(range(len(pal)-1),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k+1],p[:3]))))
    return r
def tile(px,w,x,y): return bytes(px[(y+j)*w+x+i]<<4|px[(y+j)*w+x+i+1] for j in range(8) for i in range(0,8,2)) # 4 bits a point
def alltiles(px,w,h): return b"".join(tile(px,w,x,y) for y in range(0,h,8) for x in range(0,w,8))
def down(px,w,h,x0=0,y0=0,n=None): n=n or w; return b"".join(tile(px,w,x,y) for x in range(x0,x0+n,8) for y in range(y0,y0+min(n,h),8)) # the order of the things in front: column after column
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
def ship(b,box=0):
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
def pals(l): return b"".join(b"".join(col(c) for c in (p+[(0,0,0)]*16)[:16]) for p in l)
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
# ---- letters: 8 by 8 for the pages, the names of the scenes
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
small_=b"".join(bytes(int(f"{r&255:08b}"[::-1],2) for r in f[2:10]) for f in F)
def one(b): return bytes((v>>7-i&1)<<4|(v>>6-i&1) for v in b for i in range(0,8,2)) # 1 colour
def big(c):
    f=F[ord(c)-32][2:10]
    return alltiles([f[y//2]>>x//2&1 for y in range(16) for x in range(16)],16,16)
blob("letters",one(small_)); blob("halves",b"".join(one(bytes(4)+small_[i:i+4]) for i in range(0,512,8))+b"".join(one(small_[i+4:i+8]+bytes(4)) for i in range(0,512,8))); blob("large",b"".join(map(big,"SEGA PICOBENCHMARKRESULTS")))
BAR=[]
def names(pal):
    """the names of the scenes in the colours of a scene: each two things of 32 by 16; and which colours the bar takes"""
    near=lambda h:1+min(range(13),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k+1],rgb(h)))); W_,D_,Y_,G_=map(near,("ffffff","101828","ffd040","405068")); o=b""; t=("FLIGHT","RACE","CROWD","BATTLE")[len(BAR)//3]; BAR.extend((D_,Y_,G_)); px=[0]*(64*16)
    for i in range(len(t)*8+4):
        for y in range(1,13): px[y*64+i]=D_
    for i,c in enumerate(t):
        for y in range(9):
            for x in range(8):
                if F[ord(c)-32][2+y]>>x&1 and y+3<16: px[(y+3)*64+2+i*8+x]=W_
    return b"".join(tile(px,64,k+x,y) for k in (0,32) for x in range(0,32,8) for y in (0,8))
def pieces(n):
    """a thing of n by n tiles as the console wants it: pieces of at most 4 by 4"""
    return [(x,y,min(4,n-x),min(4,n-y)) for x in range(0,n,4) for y in range(0,n,4)]
def cut(px,n): return b"".join(tile(px,n*8,(x+i)*8,(y+j)*8) for x,y,w,h in pieces(n) for i in range(w) for j in range(h))
def sheet(n,f,pal,l):
    """a drawing in many sizes, one after the other; the thing stands on the middle of the lower edge"""
    blob(n,b"".join(cut(quant(small(f,k,(k+7)//8*8),pal),(k+7)//8) for k in l))
blob("pal_page",pals([[rgb("101828"),rgb(c)] for c in "ffffff ffd040 50d0ff 60e080".split()]))
SKY_AT=992
def tiles(px,w,h,pal):
    """picture to tiles, each only once, and the words of the map, row by row"""
    T=[bytes(32)]; M={T[0]:0}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            t=[px[(y+j)*w+x:(y+j)*w+x+8] for j in range(8)]; a=tile(sum(t,[]),8,0,0); b=tile(sum((r[::-1] for r in t),[]),8,0,0)
            if a in M: m.append(M[a]+pal)
            elif b in M: m.append(M[b]+pal|0x800)
            else: M[a]=len(T); m.append(len(T)+pal); T.append(a)
    print(len(T),"tiles",file=sys.stderr); assert len(T)<=512; return b"".join(T),m
def screens(m,w=64):
    """64 by 32 map: two squares of 32 one after the other"""
    m=m+[0]*(w*32-len(m)); return b"".join((v&65535).to_bytes(2,"big") for v in m)
# ---- the sky with hills: a map of 64 by 32
SKY=[rgb(x) for x in "000000 2040a0 3058b8 4070c8 5888d8 78a0e8 98b8f0 b8d0f8 d8e8ff ffffff 8098c0 607898 486080 385068 2c4050 e0c8a0".split()]
W,H=512,224; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=78+w(x,5,1)*9+w(x,7,2)*5+w(x,17,0)*2; b=94+w(x,2,4)*7+w(x,5,1)*4+w(x,13,3)*2
    for y in range(H):
        v=y/15; k=int(v)+(1 if (v%1)*4>((x&1)*2+(y&1)*3)%4+.5 else 0); c=1+min(k,7)
        if y>a: c=10 if y<a+3 else 11 if (x*3+y*5)%8 else 12
        if y>b: c=12 if y<b+2 else 13 if (x*5+y*3)%16 else 14
        t=min(abs((x+k*8)%k2-k2//2)*3+a2 for k,k2,a2 in ((0,16,128),(1,16,122))); u=min(abs((x+k*16)%k2-k2//2)*2.5+a2 for k,k2,a2 in ((0,32,154),(1,32,154)))
        if y>t: c=13 if (x*3+y)%8 else 14 # two rows of trees, seen in CROWD only
        if y>u: c=14 if (x*5+y*3)%8 else 13
        s[y*W+x]=c
for i in range(12):
    cx=(i*61)%W; cy=14+(i*29)%36; n=random.Random(i)
    for k in range(6):
        ox=n.randrange(-16,17); r=n.randrange(4,9)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r: s[(cy+y)*W+(cx+ox+x)%W]=9 if y<0 else 8
T,m=tiles([(13 if (i%512*5+i//512*3)%16 else 14) if i>=512*120 else c for i,c in enumerate(s[:512*160])],W,160,0xA000|SKY_AT); assert len(T)<=304*32; blob("high_t",T); blob("high_m",b"".join((v&65535).to_bytes(2,"big") for y in range(20) for v in m[y*64:y*64+64]*2)) # the upper part, for FLIGHT
T,m=tiles(s,W,H,0xA000|SKY_AT); assert len(T)<=366*32; blob("sky_t",T); blob("sky_m",screens(m))

s_=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
SIZES=[4,6,8,10,12,16,20,24,28,32,40,48,56,64]
t=[];k=0
for n in SIZES: q=(n+7)//8; t+=[n,q,k]; k+=q*q
arr("size_at","u16",t); arr("size_of","u8",[max([0]+[i for i,n in enumerate(SIZES) if n<=h+1]) for h in range(129)])
# the pieces of 1 to 8 tiles: how many, then for each x, y in points, the console's word for the size, its first tile
t=[]
for n in range(1,9):
    p=pieces(n); r=[len(p)]; k=0
    for x,y,w_,h in p: r+=[x*8,y*8,((w_-1)<<2|(h-1))<<8,k]; k+=w_*h
    t+=(r+[0]*17)[:17]
arr("pieces","u16",t)
# ---- FLIGHT: the land, 256 by 256, each point a byte with its colour twice; twice in a row, so that every place has 32 kB on both sides
LAND=[rgb(x) for x in "000000 204818 2c6020 38782c 509838 70b048 90c858 b8b050 988038 705828 2858a0 3878c0 68a8e0 c8c0a8 a09888 e0d8c0".split()]
def land(N,cells,seed):
    r=random.Random(seed); P=[(r.randrange(N),r.randrange(N),r.choice([2,3,4,5,6,7,8,3,4])) for _ in range(cells)]; g=bytearray(N*N); k=N/128; tau=2*math.pi
    for y in range(N):
        for x in range(N):
            q=sorted((min(abs(x-a),N-abs(x-a))+min(abs(y-b),N-abs(y-b)),c) for a,b,c in P)[:2]; c=q[0][1]
            if c>=6 and (x+y//2 if c&1 else y)%4==0: c-=1
            if q[1][0]-q[0][0]<2: c=1
            rv=N*.31+18*k*math.sin(y*tau/N)+6*k*math.sin(y*3*tau/N); dd=min(abs(x-rv),N-abs(x-rv))
            if dd<8: c=10 if dd<4 else 11
            elif dd<9.5: c=13
            rd=N*.7+14*k*math.sin(x*tau/N)
            if abs(y-rd)<3: c=14 if abs(y-rd)<2 or x%8<4 else 15
            if N==256 and c<9 and (x%32-9)**2+(y%32-20)**2<14 and (x//32*3+y//32)%3: c=1 if (x%32-9)+(y%32-20)>0 else 4 # trees
            if N==256 and c in (7,8) and 12<x%32<20 and 6<y%32<13: c=9 if y%32<9 else 15 # houses
            g[y*N+x]=c*17
    return bytes(g)
L=land(128,26,1); L=b"".join(L[y*128:y*128+128]*2 for y in range(128))*2; BIN={"land1":L*2,"land2":land(256,70,2)*2}
# the code that draws a line of land: every point of the line has a fixed place in the table of steps along the line, a2
STEP=[1.6*2*12/(i+12) for i in range(96)] # points of the land, in halves, for two points of the screen; line 0 is the farthest
asm=[]
for lv in (1,2):
    asm.append(f"\t.globl land_code{lv}\nland_code{lv}:"+"".join(f"\n\t.long l{lv}_{i}" for i in range(96)))
    for i in range(96):
        asm.append(f"l{lv}_{i}:")
        for k in range(160 if lv==2 else 80):
            t=round((k-79.5)*STEP[i]) if lv==2 else round((k*2-79)*STEP[i]); assert abs(t)<256
            asm.append(f"\tmove.w {t*2}(%a2),%d2"); asm.append("\tmove.b (%a0,%d2.w),(%a1)+" if lv==2 else "\tmove.b (%a0,%d2.w),%d3\n\tmove.b %d3,(%a1)+\n\tmove.b %d3,(%a1)+")
            if k%(4 if lv==2 else 2)==(3 if lv==2 else 1): asm.append("\tlea 28(%a1),%a1")
        asm.append("\trts")
arr("land_z","u16",[round(STEP[i]/2*96*256) for i in range(96)]) # how far a line is, 8 bits behind the point
FL2=[tuple(c) for c in hue(SHIP,swap(1,0,2))]; FL2[14]=FL2[15]=(0,0,0)
def turned(im,a,n): return quant(im.resize((n*4,n*4),Image.LANCZOS).rotate(-a,Image.BICUBIC).resize((n,n),Image.BOX),SHIP[:14])
blob("ship_s",b"".join(cut(turned(ship(0),a*22.5/8*1.0,48),6) for a in range(-8,8))); blob("foe_s",b"".join(cut(turned(ship(0),a*11.25,32),4) for a in range(9)))
def ufo():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); e(18,8,46,44,"204080"); e(20,10,44,40,"60c0ff"); e(23,13,33,24,"ffffff"); e(2,26,62,52,"405070"); e(2,24,62,46,"a0b8d8"); e(6,25,58,40,"d0e0f0"); e(18,22,46,36,"7090c0")
    for x in (6,18,30,42,52): e(x,38,x+6,44,"ffb030"); e(x+2,39,x+4,42,"ffffc0")
    return im
blob("ufo_s",cut(quant(small(ufo(),32,32),SHIP[:14]),4)+cut([15 if v else 0 for v in quant(small(ship(0),32,32).resize((32,14)).transform((32,32),Image.AFFINE,(1,0,0,0,1,-9)),SHIP)],4)+bytes([0x0D,0xD0,0,0,0xDD,0xDD,0,0,0xDD,0xDD,0,0,0x0D,0xD0,0,0]+[0]*16)) # the ufo, a shadow, a flake
blob("names0",names(SHIP)); blob("pal_flight",pals([SHIP,SKY,LAND,FL2]))
# ---- RACE: the road, 512 by 112, twice: the second time in other colours
ROAD=[rgb(x) for x in "000000 58585f f0f0f0 30903a 287c30 606870 d02828 38a044 309038 f8f8f8 ffe040 000000 000000 000000 000000 000000".split()]
def road(alt):
    p=[0]*(512*128)
    for y in range(112):
        h=(y+3)*1.5; n=(y+3)*.15
        for x in range(512):
            d=abs(x-255.5); c=3
            if y>40 and (x*5+(y&15)*3)%16==0: c=4
            if d<h+n: c=2
            if d<h: c=1
            if d<max(.6,h*.03): c=2
            if y>4 and abs(d-h*.93)<max(.5,h*.015): c=2
            p[y*512+x]=c if not alt else {1:5,2:6 if d>h-1 else 5,3:7,4:8}[c]
    return p
T,m=tiles(road(0)+road(1),512,256,0x4000|32); blob("road_t",T); blob("road_m",screens(m)); ROAD_N=len(T)//32
sheet("car_s",car(),CAR,SIZES); sheet("tree_s",tree(),TREE,SIZES); blob("names1",names(CAR)); blob("pal_race",pals([CAR,SKY,ROAD,TREE]))
# ---- CROWD: ground and three rows of islands in front
GROUND=[rgb(x) for x in "000000 207028 30a038 60d050 704828 8c6038 583818 a8784c 105020 189040 ffd040 ff6080 ffffff 40b848 402810 c09060".split()]
p=[0]*(512*256); w2=lambda x,k,ph:math.sin(x*2*math.pi*k/256+ph)
def earth(x,y,top): return 3 if y<top+2 else 2 if y<top+5+(x*7%4) else 4 if y>top+14 and (x*5+y*3)%8 else 6 if y>top+14 else 5 if (x*3+y*7)%16 else 7
for x in range(512):
    for y in range(202,224): p[y*512+x]=earth(x,y,202)
    for lv,(k,ph) in enumerate(((2,0),(3,1),(2,2.6))):
        v=w2(x,k,ph)
        if v>-.35:
            for y in range(48+51*lv,48+51*lv+3+int(12*(v+.35)**.5)): p[y*512+x]=earth(x,y,48+51*lv)
for i in range(28):
    x=(i*37+9)%512; y=199
    for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): p[(y+b)*512+(x+a)%512]=(10,11,12)[i%3] if (a or b) else 10
T,m=tiles(p,512,256,0xC000|32); blob("ground_t",T); blob("ground_m",screens(m)); GROUND_N=len(T)//32
C2=[tuple(c) for c in hue(CRIT,swap(1,0,2))]; C2[14]=C2[15]=(0,0,0); CR=CRIT[:14]
light=[14 if 6+y/4<=x<20+y/4 else 0 for y in range(32) for x in range(32)]
blob("crowd_s",b"".join(cut(quant(small(critter(k),32,32),CR),4) for k in range(4))+b"".join(cut(quant(small(critter(k),16,16),CR),2) for k in range(4))+b"".join(cut(quant(small(crystal(k),16,16),CR),2) for k in range(4))+cut(light,4))
blob("names2",names(CRIT)); blob("pal_crowd",pals([CRIT,SKY,GROUND,C2]))
# ---- BATTLE: walls as columns of bytes, each with its colour twice; 4 walls, each light and dark
WALL=[rgb(x) for x in "000000 180c08 502818 803820 b04c2c d87048 303840 505c68 78889a a0b4c4 482c10 785020 a87838 206050 38a080 78ffe0".split()]
def tex(k,N):
    t=[]; n=random.Random(k); q=N//32
    for X in range(N):
        for Y in range(N):
            x=X//q; y=Y//q; fine_=q==2; e=n.randrange(-10,11) if fine_ else 0
            if k==0: r=y//8; m=(x+(r&1)*8)%16; b=.25 if Y%(8*q)>=8*q-1 or (X+(r&1)*8*q)%(16*q)==16*q-1 else .62+(r*5+(x+(r&1)*8)//16*3)%4*.1+(.15 if Y%(8*q)==0 else 0); c=(225,105,65)
            elif k==1: b=.3 if X%(16*q)==0 or Y%(16*q)==0 else .95 if X%(16*q)==1 or Y%(16*q)==1 else .68+(x//16+y//16)%2*.1; b=.98 if min((X%(16*q)-a*q)**2+(Y%(16*q)-d*q)**2 for a in (3,13) for d in (3,13))<3*q*q else b; c=(165,185,205)
            elif k==2: b=.2 if X%(8*q)==0 else .5+(x//8*3)%4*.12+(.12 if n.random()<.2 else 0); b=.25 if y in (4,27) and x%8 else b; c=(200,140,65)
            else: b=1; c=(40,45,60) if y<3 or y>28 else (120,255,225) if 9<y<22 and 6<x<25 and (X+Y)%6<3 else (30,95,80) if 8<y<23 and 5<x<26 else (95,110,125) if (x+y)%2 else (80,92,105)
            t.append(tuple(max(0,min(255,v*b+e)) for v in c))
    return t
near=lambda c:1+min(range(15),key=lambda k:sum((a-b)**2 for a,b in zip(WALL[k+1],c)))
for lv,N in ((1,32),(2,64)): BIN[f"walls{lv}"]=bytes(near([v*f for v in c])*17 for k in range(4) for t in (tex(k,N),) for f in (1,.6) for c in t)
HEIGHTS=[2*i for i in range(1,65)]+[128+8*i for i in range(1,35)] # of a wall
for lv,N in ((1,32),(2,64)): # the code that draws a column of a wall: a0 the column of the drawing, a1 the column of the picture, 4 bytes a line
    asm.append(f"\t.globl wall_code{lv}\nwall_code{lv}:"+"".join(f"\n\t.long w{lv}_{h}" for h in HEIGHTS))
    for h in HEIGHTS:
        asm.append(f"w{lv}_{h}:"); rows={}
        for y in range(128):
            v=y-64+h/2
            if 0<=v<h: rows.setdefault(int((v+.5)*N/h),[]).append(y)
        for t,l in rows.items():
            if len(l)<2: asm.append(f"\tmove.b {t}(%a0),{l[0]*4}(%a1)")
            else: asm.append(f"\tmove.b {t}(%a0),%d0"); asm+=[f"\tmove.b %d0,{y*4}(%a1)" for y in l]
        asm.append("\trts")
FOCUS=193; TALL=165
hi=[min(range(len(HEIGHTS)),key=lambda k:abs(HEIGHTS[k]-TALL*1024/(i*8+4)))*4 for i in range(2048)]
arr("high","u16",hi); arr("inverse","u16",[min(32767,round(1024*16384/(i*8+4))) for i in range(2800)]); arr("near_","u16",[min(4096,round(FOCUS*256/max(i,1)*1)) for i in range(2048)]) # points for a field at a distance in 1/256
for n,W_ in ((1,128),(2,152)): arr(f"ray{n}","s16",[round((x*2+1-W_)/FOCUS*16384) for x in range(W_)])
FLOOR=[(0,0,0)]+[tuple(int(b*(.08+i*.11)) for b in (150,125,100)) for i in range(7)]+[tuple(int(b*(.08+i*.11)) for b in (90,110,190)) for i in range(7)]+[(8,8,14)]
def floor_(x,y): d=abs(y-63.5)/64; v=.4+d*6.4; k=int(v); k+=(v-k)*4>((x&1)*2+(y&1)*3)%4+.5; k=max(1,min(7,k)); return k+(7 if y<64 else 0)
T,m=tiles([floor_(x,y) for y in range(128) for x in range(16)],16,128,0x2000|1312); blob("floor_t",T); arr("floor_m","u16",m); assert len(T)<=32*32
sheet("robot_s",robot(0),ROBO[:15],[8,16,24,32,48,64])
spark=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(spark)
for r,c in ((250,"ff8020"),(180,"ffc040"),(110,"fff0a0"),(60,"ffffff")): d.polygon([(256+r*(1 if i&1 else .55)*math.cos(i*math.pi/8),256+r*(1 if i&1 else .55)*math.sin(i*math.pi/8)) for i in range(16)],fill=rgb(c))
sheet("spark_s",spark,CRYS,[8,16,32]); blob("names3",names(ROBO)); blob("pal_battle",pals([ROBO,FLOOR,WALL,CRYS]))
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
arr("maze","u8",[int(c) for r in MZ for c in r]); arr("bar_colours","u8",BAR)
arr("sine","s8",[s_(a,256,127) for a in range(320)]); arr("fine","s16",[s_(a,1024,16384) for a in range(1280)])
OUT_.append(f"#define SKY_AT {SKY_AT}")
open("assets.h","w").write("\n".join(OUT_)+"\n"); open("code.s","w").write("\t.text\n"+"\n".join(asm)+"\n")
for n,b in BIN.items(): open(n+".bin","wb").write(b)
# ---- sound: notes for the PSG, and a stream for the speech chip (uPD7759): drums, a low voice and chords, 32 beats of 8 pictures
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
psg=lambda v:min(1023,round(3579545/(32*261.6*2**(v/12))))
o=[f"static const u16 {n}[]={{{','.join(map(str,v))}}};" for n,v in (("tune",[psg(v) for v in TUNE]),("bass",[psg(v+12) for v in BASS]),("arp",[psg(v+12) for v in TUNE]))]
open("notes.h","w").write("/* made by gen.py */\n"+"\n".join(o)+"\n")
RATE=48; HZ=320000/RATE; N=int(256/59.92*HZ)//256*256-256; no=random.Random(5); beat=8/59.92*HZ; wave=[]
for i in range(N):
    s=int(i/beat); a=(i-s*beat)/HZ; k=s%4; t0=(i-(s//4*4)*beat)/HZ; v=0
    v+=95*math.sin(2*math.pi*(50*t0+3.2*(1-math.exp(-t0*28))))*math.exp(-t0*9)
    t2=t0-2*beat/HZ
    if t2>=0: v+=(no.uniform(-1,1)*70+35*math.sin(2*math.pi*185*t2))*math.exp(-t2*16)
    for c in (0,3 if s//8 in (0,3) else 4,7): v+=9*((i/HZ*261.6*2**((TUNE[s//8*8]+c-12)/12))%1-.5)
    wave.append(max(-125,min(125,v)))
# how the chip adds up its steps: the numbers are built into it
ST=[[0,0,1,2,3,5,7,10],[0,1,2,3,4,6,8,13],[0,1,2,4,5,7,10,15],[0,1,3,4,6,9,13,19],[0,2,3,5,8,11,15,23],[0,2,4,7,10,14,19,29],[0,3,5,8,12,16,22,33],[1,4,7,10,15,20,29,43],[1,4,8,13,18,25,35,53],[1,6,10,16,22,31,43,64],[2,7,12,19,27,37,51,76],[2,9,16,24,34,46,64,96],[3,11,19,29,41,57,79,117],[4,13,24,36,50,69,96,143],[4,16,29,44,62,85,118,175],[6,20,36,54,76,104,144,214]]; MV=[-1,-1,0,0,1,2,2,3]
S=[(0,0,0)]; at={0:(0,0,None)}; best=[(0.,0,0,None)] # the best of 48 ways at each step
for v in wave:
    new={}
    for e,st,val,p in best:
        for q in range(16):
            x=val+(ST[st][q&7] if q<8 else -ST[st][q&7])
            if -128<=x<=127:
                k=(max(0,min(15,st+MV[q&7])),x); f=e+(x-v)**2
                if k not in new or f<new[k][0]: new[k]=(f,k[0],x,(q,p))
    best=sorted(new.values(),key=lambda t:(t[0],t[1],t[2]))[:48]
q=[]; p=best[0][3]
while p: q.append(p[0]); p=p[1]
q=q[::-1]; b=bytearray([255])
for i in range(0,N,256): b.append(0x40|RATE-1); b+=bytes(q[j]<<4|q[j+1] for j in range(i,i+256,2))
b+=bytes(2+(len(b)&1)); open("speech.bin","wb").write(b)
