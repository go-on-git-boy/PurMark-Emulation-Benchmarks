# gen.py : draws everything the game shows and calculates its tables: assets.h. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw
R=random.Random(16); OUT_=["/* made by gen.py */"]
def arr(n,t,v): v=list(v); OUT_.append(f"static const {t} {n}[{len(v)}] __attribute__((aligned(4)))={{{','.join(map(str,v))}}};")
def blob(n,b): b=bytes(b); b+=bytes(-len(b)%4); arr(n,"u32",[int.from_bytes(b[i:i+4],"little") for i in range(0,len(b),4)])
def words(l): return b"".join((int(v)&65535).to_bytes(2,"little") for v in l)
def col(c): return bytes([(c[0]>>3|(c[1]>>3)<<5)&255,(c[1]>>3)>>3|(c[2]>>3)<<2])
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    im=im.convert("RGBA"); r=[]
    for p in im.get_flattened_data():
        r.append(0 if p[3]<128 else 1+min(range(len(pal)-1),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k+1],p[:3]))))
    return r
def tile(px,w,x,y): return bytes(px[(y+j)*w+x+i]|px[(y+j)*w+x+i+1]<<4 for j in range(8) for i in range(0,8,2)) # 4 bits a point
def alltiles(px,w,h): return b"".join(tile(px,w,x,y) for y in range(0,h,8) for x in range(0,w,8))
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
def pals(d):
    r=bytearray(512)
    for k,p in d.items():
        for i,c in enumerate(p[:16]): r[(k*16+i)*2:(k*16+i)*2+2]=col(c)
    return r
HUD=[rgb(x) for x in "000000 ffffff 101828 ffd040 50d0ff 90a0b0 405068 ff6050 60e080 203048 c0c8d0 000000 000000 000000 000000 000000".split()]
# ---- letters: 8 by 8 for the pages, the names of the scenes
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
small_=b"".join(bytes(int(f"{r&255:08b}"[::-1],2) for r in f[2:10]) for f in F)
def big(c):
    f=F[ord(c)-32][2:10]; r=[]
    for dy in (0,4):
        for dx in (0,4): r.append(bytes(sum((3 if f[dy+j//2]>>(dx+i)&1 else 0)<<(6-2*i) for i in range(4)) for j in range(8)))
    return b"".join(r)
def one(b): return bytes((v>>7-i&1)|(v>>6-i&1)<<4 for v in b for i in range(0,8,2)) # 1 colour
def big(c):
    f=F[ord(c)-32][2:10]
    return alltiles([f[y//2]>>x//2&1 for y in range(16) for x in range(16)],16,16)
blob("letters",one(small_)); blob("large",b"".join(map(big,"GBA BENCHMARKRESULTS")))
def name(t):
    px=[0]*(64*16)
    for i in range(len(t)*8+4):
        for y in range(1,13): px[y*64+i]=2
    for i,c in enumerate(t):
        for y in range(9):
            for x in range(8):
                if F[ord(c)-32][2+y]>>x&1 and y+3<16: px[(y+3)*64+2+i*8+x]=1
    return b"".join(alltiles([px[y*64+x+k] for y in range(16) for x in range(32)],32,16) for k in (0,32)) # two of 32 by 16
blob("names",b"".join(map(name,("FLIGHT","RACE","CROWD","BATTLE"))))
blob("pal_page",pals({k:[rgb("101828"),rgb(c)] for k,c in enumerate("ffffff ffd040 50d0ff 90a0b0 60e080 ff6050".split())}))
def tiles(px,w,h,pal=0):
    """picture to tiles, each only once, and the words of the map, row by row"""
    T=[bytes(32)]; M={T[0]:0}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            t=[px[(y+j)*w+x:(y+j)*w+x+8] for j in range(8)]; a=tile(sum(t,[]),8,0,0); b=tile(sum((r[::-1] for r in t),[]),8,0,0)
            if a in M: m.append(M[a]|pal<<12)
            elif b in M: m.append(M[b]|0x400|pal<<12)
            else: M[a]=len(T); m.append(len(T)|pal<<12); T.append(a)
    print(len(T),"tiles",file=sys.stderr); assert len(T)<=512; return b"".join(T),m
def screens(m,w=64):
    """64 by 32 map: two squares of 32 one after the other"""
    m=m+[0]*(w*32-len(m)); return words([m[y*w+x+s] for s in range(0,w,32) for y in range(32) for x in range(32)])
# ---- the sky with hills: a map of 64 by 32
SKY=[rgb(x) for x in "000000 2040a0 3058b8 4070c8 5888d8 78a0e8 98b8f0 b8d0f8 d8e8ff ffffff 8098c0 607898 486080 385068 2c4050 e0c8a0".split()]
W,H=256,168; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=58+w(x,3,1)*9+w(x,7,2)*5+w(x,17,0)*2; b=72+w(x,2,4)*7+w(x,5,1)*4+w(x,13,3)*2
    for y in range(H):
        v=y/11; k=int(v)+(1 if (v%1)*4>((x&1)*2+(y&1)*3)%4+.5 else 0); c=1+min(k,7)
        if y>a: c=10 if y<a+3 else 11 if (x*3+y*5)%11 else 12
        if y>b: c=12 if y<b+2 else 13 if (x*5+y*3)%13 else 14
        t=min(abs((x+k*8)%k2-k2//2)*3+a2 for k,k2,a2 in ((0,16,96),(1,16,92))); u=min(abs((x+k*16)%k2-k2//2)*2.5+a2 for k,k2,a2 in ((0,32,116),(1,32,116)))
        if y>t: c=13 if (x*3+y)%8 else 14 # two rows of trees, seen in CROWD only
        if y>u: c=14 if (x*5+y*3)%8 else 13
        s[y*W+x]=c
for i in range(7):
    cx=(i*61)%W; cy=14+(i*29)%36; n=R.Random(i) if 0 else random.Random(i)
    for k in range(6):
        ox=n.randrange(-16,17); r=n.randrange(4,9)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r: s[(cy+y)*W+(cx+ox+x)%W]=9 if y<0 else 8
T,m=tiles(s,W,H,1); blob("sky_t",T); blob("sky_m",screens(sum((m[y*32:y*32+32]*2 for y in range(21)),[])))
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
blob("land_t",bytes(g[(y*8+j)*128+x*8+i] for y in range(16) for x in range(16) for j in range(8) for i in range(8)))
def ufo():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); e(18,8,46,44,"204080"); e(20,10,44,40,"60c0ff"); e(23,13,33,24,"ffffff"); e(2,26,62,52,"405070"); e(2,24,62,46,"a0b8d8"); e(6,25,58,40,"d0e0f0"); e(18,22,46,36,"7090c0")
    for x in (6,18,30,42,52): e(x,38,x+6,44,"ffb030"); e(x+2,39,x+4,42,"ffffc0")
    return im
c=[0]*16384 # clouds, new in version 2, colours 48 to 63
for y in range(128):
    for x in range(128):
        v=sum(math.sin((x*a+y*b)*2*math.pi/128+f)*g_ for a,b,f,g_ in ((1,2,0,1),(2,-1,1,.8),(-2,3,2,.6),(4,3,3,.5),(5,-4,4,.4),(9,7,5,.25),(-11,8,1,.2))); c[y*128+x]=49+max(0,min(14,int(v*4+5+((x&1)*2+(y&1)*3)%4*.25)))
blob("cloud_t",bytes(c[(y*8+j)*128+x*8+i] for y in range(16) for x in range(16) for j in range(8) for i in range(8)))
def sizes(n,im,pal,l=(64,32,16,8)): blob(n,b"".join(alltiles(quant(small(im,k,k),pal),k,k) for k in l))
# two planets, new in version 3: which place of the map each point of the ball shows (6 bits down, 7 bits around), and how light it is (3 bits)
T_=[]; on=0
for k in range(64):
    t=[]
    for j in range(8):
        for i in range(8):
            x=(k%8*8+i-31.5)/31.6; y=(k//8*8+j-31.5)/31.6; z2=1-x*x-y*y
            if z2<0: t.append(0xFFFF); continue
            z=z2**.5; a,b=x*.94+y*.34,y*.94-x*.34; lat=int((math.asin(max(-1,min(1,b)))/math.pi+.5)*63.99); lon=int((math.atan2(a,z)/math.pi+1)*64)%128
            l=max(0,-x*.55-y*.55+z*.63); s_=max(0,min(7,int(l*7.2+.6+((i&1)*2+(j&1)*3)%4*.2-.3))); v=s_<<13|lon<<6|lat; t.append(0xFFFE if v==0xFFFF else v)
    if any(v!=0xFFFF for v in t): on|=1<<k; T_+=t
assert len(T_)==60*64; arr("ball_","u16",T_); arr("ball_on","u32",[on&0xFFFFFFFF,on>>32])
def around(lon,lat,l): # noise on a ball, so that it closes
    a=lon*2*math.pi/128; b=(lat/63-.5)*math.pi; x,y,z=math.cos(b)*math.cos(a),math.sin(b),math.cos(b)*math.sin(a); return sum(math.sin(x*p+y*q+z*r+f)*g_ for p,q,r,f,g_ in l),y
PN=random.Random(8); L1=[(PN.uniform(-1,1)*k,PN.uniform(-1,1)*k,PN.uniform(-1,1)*k,PN.uniform(0,6),1/k**.7) for k in (3,4,5,6,8,9,11,14,17,21)]
v=[]
for lon in range(128):
    for lat in range(64):
        h,y=around(lon,lat,L1); a=7 if abs(y)>.88+h*.05 else 0 if h<-.35 else 1 if h<.05 else 2 if h<.15 else 3 if h<.5 else 4 if h<.8 else 5 if h<1.1 else 6
        h,y=around(lon,lat,L1[3:]); b=int((math.sin(y*11+h*.8)+1)*3.4+h*.6); b=max(0,min(6,b)); b=7 if (y-.35)**2*9+((lon-40)/14)**2<.45 else b
        v.append(a|(b+8)<<4)
arr("lands_","u8",v)
PLAN=[rgb(x) for x in "1c3c90 2c60c0 d8c890 40a040 288038 806838 a09080 ffffff e8b070 d89050 f0d0a0 c07040 f8e8c8 a85838 e0a060 d03820".split()]
sizes("ship_s",ship(0),SHIP,(64,32)); sizes("ufo_s",ufo(),SHIP,(32,))
blob("pal_flight",pals({0:HUD,1:SKY,2:LAND,3:[(0,0,0)]+[tuple(int(a+(b-a)*i/14) for a,b in zip((64,104,192),(250,252,255))) for i in range(15)]})); blob("obj_flight",pals({0:HUD,1:SHIP,2:hue(SHIP,swap(1,0,2)),3:hue(SHIP,swap(2,1,0)),4:hue(SHIP,swap(2,0,1)),5:[(8,16,8)]*16,6:[(0,0,0)]+[(200,224,255)]*15,**{8+k:[tuple(int(c*(.1+k*.9/7)) for c in p_) for p_ in PLAN] for k in range(8)}}))
# ---- the road: 512 by 96, twice, the second time in other colours
ROAD=[rgb(x) for x in "000000 58585f 606068 f0f0f0 f0f0f0 30903a 38a044 287c30 58585f 000000 000000 000000 000000 000000 000000 000000".split()]
def road():
    p=[0]*(512*96)
    for y in range(96):
        h=(y+3)*1.7; n=(y+3)*.16
        for x in range(512):
            d=abs(x-255.5); c=5
            if y>40 and (x*7+y*13+(x*y>>3))%23==0: c=7
            if d<h+n: c=4
            if d<h: c=1
            if d<max(.6,h*.03): c=8
            if y>4 and abs(d-h*.93)<max(.5,h*.015): c=3
            p[y*512+x]=c
    return p
T,m=tiles(road(),512,96,2); blob("road_t",T); blob("road_m",screens(m+[v^0x1000 for v in m])) # twice, the second time in the colours of palette 3
sizes("car_s",car(),CAR); sizes("tree_s",tree(),TREE)
nz=random.Random(4); NO=[]
for k in range(2):
    l=[(nz.randrange(-m,m+1),nz.randrange(-m,m+1),nz.uniform(0,6),1/m**.8) for m in (1,1,2,2,3,3,4,5,6,8,10,13)]; f=[[sum(math.sin((x*a+y*b)*2*math.pi/64+c)*g_ for a,b,c,g_ in l) for x in range(64)] for y in range(64)]; lo_=min(map(min,f)); hi_=max(map(max,f))
    for r_ in f: t=[int((c-lo_)/(hi_-lo_)*57.99) for c in r_]; NO+=t
blob("noise_t",bytes(NO))
blob("pal_race",pals({4:[(0,0,0)]+[tuple(int(a+(b-a)*(i/14)**.7) for a,b in zip((150,180,235),(255,255,255))) for i in range(15)],0:HUD,1:SKY,2:ROAD,3:[ROAD[0],ROAD[2],ROAD[2],ROAD[3],rgb('d02828'),ROAD[6],ROAD[6],ROAD[5],ROAD[3]]+ROAD[9:]}))
blob("obj_race",pals({0:HUD,1:CAR,2:hue(CAR,swap(2,1,0)),3:hue(CAR,swap(1,0,2)),4:hue(CAR,swap(0,0,2)),5:TREE,6:hue(TREE,lambda c:(min(255,c[0]+c[1]*3//4),c[1]*3//4,c[2]//2))}))
# ---- the crowd: ground and three rows of islands in front, light clouds behind
GROUND=[rgb(x) for x in "000000 207028 30a038 60d050 704828 8c6038 583818 a8784c 105020 189040 ffd040 ff6080 ffffff 40b848 402810 c09060".split()]
p=[0]*(256*256)
def earth(x,y,top): return 3 if y<top+2 else 2 if y<top+5+(x*7%4) else 4 if y>top+14 and (x*5+y*3)%13 else 6 if y>top+14 else 5 if (x*3+y*7)%17 else 7
for x in range(256):
    for y in range(140,256): p[y*256+x]=earth(x,y,142+int(2*w(x,4,0)+w(x,9,1)))
    for lv,(k,ph) in enumerate(((2,0),(3,1),(2,2.6))):
        v=w(x,k,ph)
        if v>-.35:
            for y in range(36+36*lv,36+36*lv+3+int(9*(v+.35)**.5)): p[y*256+x]=earth(x,y,36+36*lv)
for i in range(14):
    x=(i*37+9)%256; y=139+int(2*w(x,4,0)+w(x,9,1)); k=(10,11,12)[i%3]
    for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): p[(y+b)*256+(x+a)%256]=k if (a or b) else 10
T,m=tiles(p,256,256,2); blob("ground_t",T); blob("ground_m",screens(sum((m[y*32:y*32+32]*2 for y in range(32)),[])))
c=[0]*16384
for y in range(128):
    for x in range(128):
        v=sum(math.sin((x*a+y*b)*2*math.pi/128+f)*g_ for a,b,f,g_ in ((1,2,0,1),(2,-1,1,.8),(-2,3,2,.6),(4,3,3,.4),(5,-4,4,.3))); v=v+((x&1)*2+(y&1)*3)%4*.12
        c[y*128+x]=1 if v<.1 else 2 if v<.9 else 3
T,m=tiles(c,128,128); assert len(T)<=8192; blob("light_t",T); arr("light_m","u16",[m[(y&15)*16+(x&15)] for y in range(32) for x in range(32)])
blob("crowd_s",b"".join(alltiles(quant(small(critter(k),32,32),CRIT),32,32) for k in range(4))+b"".join(alltiles(quant(small(critter(k),16,16),CRIT),16,16) for k in range(4))+b"".join(alltiles(quant(small(crystal(k),16,16),CRYS),16,16) for k in range(4)))
DARK=[tuple((v*2+w_*3)//5 for v,w_ in zip(c,(48,72,96))) for c in GROUND]
blob("pal_crowd",pals({0:[(0,0,0),(40,30,0),(80,62,10),(130,100,30)],1:SKY,2:GROUND,3:DARK})); blob("obj_crowd",pals({0:HUD,1:CRIT,2:hue(CRIT,swap(2,1,0)),3:hue(CRIT,swap(1,0,2)),4:hue(CRIT,swap(0,2,1)),5:CRYS,6:[(0,0,0)]+[(min(255,i*30),max(0,min(255,(i-4)*24)),max(0,(i-9)*30)) for i in range(1,16)]}))
# ---- the maze: 4 walls of 32 by 32, column after column, 8 bits a point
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
WP[3]=[(10+i*4,30+i*14,60+i*12) if i<11 else (50+(i-10)*40,180+(i-10)*14,192+(i-10)*12) for i in range(16)]; WP[1][14]=(255,230,150)
arr("walls","u8",[v+16+16*k for k in range(4) for v in tex(k)])
wn=random.Random(3) # and for version 2 at 64 by 64, with more in it
arr("walls2","u8",[(c if c<4 or c in (13,15) or k==1 and c==14 else max(4,min(14 if k!=1 else 13,c+wn.choice((-1,0,0,1)))))+16+16*k for k in range(4) for t in (tex(k),) for x in range(64) for y in range(64) for c in (t[x//2*32+y//2],)])
fl=random.Random(9); arr("flat","u8",[(2 if x%16==0 or y%16==0 else 6+(x//16+y//16)%2*4+fl.randrange(3)) for y in range(32) for x in range(32)]+[(12 if (x%16-8)**2+(y%16-8)**2<9 else 3 if x%16==0 or y%16==0 else 5+fl.randrange(3)) for y in range(32) for x in range(32)])
B={0:HUD}
for k in range(4): B[1+k]=WP[k]; B[5+k]=[tuple(int(v*.6) for v in c) for c in WP[k]]; B[9+k]=[tuple(int(b*(.1+i*.06)*(1-.24*k)) for b in (200,170,140)) for i in range(16)]
for k in range(3): B[13+k]=[tuple(int(b*(.1+i*.06)*(1-.3*k)) for b in (110,130,210)) for i in range(16)]
blob("pal_battle",pals(B)); blob("obj_battle",pals({0:HUD,1:ROBO,2:[tuple((v+255*2)//3 for v in c) for c in ROBO],3:CRYS})); sizes("robot_s",robot(0),ROBO)
spark=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(spark)
for r,c in ((250,"ff8020"),(180,"ffc040"),(110,"fff0a0"),(60,"ffffff")): d.polygon([(256+r*(1 if i&1 else .55)*math.cos(i*math.pi/8),256+r*(1 if i&1 else .55)*math.sin(i*math.pi/8)) for i in range(16)],fill=rgb(c))
sizes("spark_s",spark,CRYS)
MZ=["1114411411441141","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1140114410141041","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1140114410141041","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
arr("maze","u8",[int(c) for r in MZ for c in r])
# ---- numbers
sn=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
arr("sine","s8",[sn(a,256,127) for a in range(256)]); arr("fine","s16",[sn(a,1024,16384) for a in range(1280)])
arr("inverse","u32",[min(1<<20,round((1<<20)/(i+.5))) for i in range(4096)]) # of a ray: one field further, distance in 1/2048 of a field for a slope of 1/8192
arr("high","u16",[min(1000,max(4,round(120*64/(i+.5)))) for i in range(2048)]) # of a wall, at a distance in quarters of 1/256 field
arr("texstep","u32",[0]+[min(0xFFFFFFFF,(1<<32)//h) for h in range(1,1001)])
arr("ray","s16",[round((x-59.5)/70*4096) for x in range(120)]); arr("ray2","s16",[round((x-119.5)/140*4096) for x in range(240)])
OUT_.append("extern const u8 ripple[]; const u8 ripple[256]={%s};"%",".join(str(round(3.5+3.5*math.sin(i*2*math.pi/64))) for i in range(256)))
arr("smaller","u16",[0]+[round(256*(64 if h>32 else 32 if h>16 else 16 if h>8 else 8)/h) for h in range(1,129)])
# ---- sound: 13379 values a second, 8 bits
S2=lambda f,n: [int(max(-1,min(1,f(i/n)))*120) for i in range(n)]
si=lambda x: math.sin(2*math.pi*x); ns=random.Random(5); no=[ns.uniform(-1,1) for _ in range(6000)]
WAVES=[S2(lambda t:.5*si(t)+.3*si(2*t)+.25*si(3*t)+.15*si(5*t),32),S2(lambda t:.6 if t<.3 else -.3,32),S2(lambda t:.7*si(t)+.35*si(4*t)+.1*si(9*t),32),S2(lambda t:.8*si(t)+.35*si(2*t)+.1*si(3*t),32),
 S2(lambda t:si(16*t**.45)*(1-t)**1.5,3200),[int(100*(no[i]*.7+.5*si(i*180/13379))*(1-i/2400)**2) for i in range(2400)],[int(70*(no[i]-no[i+1])*(1-i/700)**2) for i in range(700)]]
at=[0]
for v in WAVES: at.append(at[-1]+len(v))
arr("wave","s8",[v for w_ in WAVES for v in w_]); arr("wave_at","u16",at)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
for n,l in (("tune",TUNE),("bass",BASS)): arr(n,"u16",[round(261.6*2**(v/12)*32/13379*1024) for v in l])
open("assets.h","w").write("\n".join(OUT_)+"\n")
