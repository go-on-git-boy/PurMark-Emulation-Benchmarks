# gen.py : draws everything the game shows and calculates its tables: assets.h, chr.bin (the pictures of the cartridge), drums.bin. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw
OUT_=["/* made by gen.py */"]; CHR=[]; BANK={}
def arr(n,t,v): v=list(v); OUT_.append(f"static const {t} {n}[{len(v)}]={{{','.join(map(str,v))}}};")
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def tile(px,w,x,y): return bytes(sum((px[(y+j)*w+x+i]>>k&1)<<(7-i) for i in range(8)) for k in (0,1) for j in range(8)) # 2 bits a point
def bank(name,b,size=1024):
    """a piece of the picture memory, in steps of 1 KB"""
    b=bytes(b); b+=bytes(-len(b)%size); BANK[name]=len(CHR); CHR.extend(b[i:i+1024] for i in range(0,len(b),1024)); OUT_.append(f"#define B_{name} {BANK[name]}")
def quant(im,pal):
    im=im.convert("RGBA"); return [0 if p[3]<128 else 1+min(range(len(pal)),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k],p[:3]))) for p in im.get_flattened_data()]
def tall(px,w,h): return b"".join(tile(px,w,x,y+k) for y in range(0,h,16) for x in range(0,w,8) for k in (0,8)) # things in front: 8 by 16 each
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
def small(im,n,w,h): # n large, standing on the middle of the lower edge of a box
    a=im.resize((n,n),Image.BOX if n<64 else Image.LANCZOS); o=Image.new("RGBA",(w,h)); o.paste(a,((w-n)//2,h-n)); return o
# ---- letters: 8 by 8 for the pages, the names of the scenes
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
glyph=lambda c:[F[ord(c)-32][2+y]>>x&1 for y in range(8) for x in range(8)]
FONT=[glyph(chr(32+i)) for i in range(64)]
bank("font",b"".join(tile(f,8,0,0) for f in FONT)+b"".join(tile([0]*32+f[:32],8,0,0) for f in FONT)+b"".join(tile(f[32:]+[0]*32,8,0,0) for f in FONT)) # whole, and the upper and lower half for lines of text that stand between two rows
def big(c): f=glyph(c); p=[f[y//2*8+x//2] for y in range(16) for x in range(16)]; return b"".join(tile(p,16,x,y) for y in (0,8) for x in (0,8))
bank("large",bytes(16)+b"".join(map(big,"NESBENCHMARK")))
# the line below the scenes: letters white on black; nine signs nobody needs are the pieces of the bar
st=[tile([2 if v else 1 for v in glyph(chr(32+i))],8,0,0) for i in range(64)]; BAR=[3,4,6,32,59,60,61,62,63]
for n,k in enumerate(BAR): st[k]=tile([1 if y in (0,7) else 3 if x<n else (2 if y in (1,6) else 1) for y in range(8) for x in range(8)],8,0,0)
bank("status",b"".join(st)); arr("bar_tiles","u8",BAR)
# ---- the sky with hills: 64 by 14 tiles
W,H=512,112; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=70+w(x,5,1)*8+w(x,7,2)*5+w(x,17,0)*2; b=88+w(x,2,4)*7+w(x,6,1)*4+w(x,13,3)*2
    for y in range(H):
        c=0
        if y>a and y>=64: c=2 if y<a+2 else 1 if (x*3+y*5)%8 else 2
        if y>b: c=2 if y<b+1 else 3 if (x+y*2)%4 else 1
        s[y*W+x]=c
for i in range(12):
    cx=(i*61)%W; cy=10+(i*29)%40; n=random.Random(i)
    for k in range(5):
        ox=n.randrange(-16,17); r=n.randrange(3,8)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r and 0<=cy+y<62: s[(cy+y)*W+(cx+ox+x)%W]=1 if y<0 else 2
def tiles(px,w,h):
    T=[bytes(16)]; M={T[0]:0}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            a=tile(px,w,x,y)
            if a not in M: M[a]=len(T); T.append(a)
            m.append(M[a])
    print(len(T),"tiles",file=sys.stderr); assert len(T)<=256; return b"".join(T),m
T,m=tiles(s,W,H); bank("sky",T,4096); arr("sky_m","u8",m)
# ---- FLIGHT: the land. For every line of tiles one KB of pictures, 512 points wide; 8 steps forward until it repeats
def world(u,w,N,fine_):
    """land: u from 0 to 1, w in squares of land, both repeating (w after 2)"""
    v=w/2; q=random.Random(int(u*N)*31+int(w)*7+N); fx=u*N%1; fy=w%1; c=q.choice((1,1,2,2,3)); river=(.3+.03*math.sin(v*2*math.pi)); road=.72+.015*math.sin(v*2*math.pi+1)
    if fine_ and c==2 and int(fx*8)&1: c=1
    if fine_ and c==3 and int(fy*6)&1: c=2
    if fx<.06 or fy<.09: c=3 if c!=3 else 1
    if abs(u-river)<.045: c=0
    if abs(u-road)<.012*(1 if fine_ else 1.6): c=3
    return c
for lv,rows,b,N in ((1,8,14,5),(2,11,8,9)):
    d=b""; n=rows*8
    for ph in range(8):
        p=[0]*(512*n)
        for i in range(n):
            size=256*(i+b)/(n-1+b); w=6.5*N/(i+b)*(1 if lv==1 else 1.3)+ph/4
            for x in range(512): p[i*512+x]=world(((x-256)/size)%1,w%2,N,lv==2)
        d+=b"".join(tile(p,512,x,y) for y in range(0,n,8) for x in range(0,512,8))
    bank(f"land{lv}",d); OUT_.append(f"#define LAND_DIV{lv} {n-1+b}\n#define LAND_B{lv} {b}")
# ---- RACE: the road, 512 by 88, twice: the second time with other colours
def road(alt):
    p=[0]*(512*88)
    for y in range(88):
        h=(y+3)*1.35; n=(y+3)*.14
        for x in range(512):
            d=abs(x-255.5); c=2 if alt else 1
            if (x*5+y*3)%16==0: c=1
            if d<h+n: c=0 if alt else 3
            if d<h: c=3
            if d<max(.6,h*.03) and not alt: c=0
            if y>4 and abs(d-h*.93)<max(.5,h*.015): c=0
            p[y*512+x]=c
    return p
bank("road",b"".join(tile(p,512,x,y) for p in (road(0),road(1)) for y in range(0,88,8) for x in range(0,512,8)))
# ---- CROWD: platforms, 32 by 16 tiles, and water in four steps
p=[0]*(256*128); w2=lambda x,k,ph:math.sin(x*2*math.pi*k/256+ph)
for x in range(256):
    for lv,(k,ph) in enumerate(((2,0),(3,1),(2,2.6),(0,1.6))):
        v=w2(x,k,ph) if lv<3 else 1
        if v>-.35:
            t=32+32*lv
            for y in range(t,min(128,t+3+int(9*(v+.35)**.5))): p[y*256+x]=1 if y<t+2 else 2 if y<t+4+(x*7%3) or (x*5+y*3)%7==0 else 3
T,m=tiles(p,256,128); assert len(T)<=192*16; bank("floors",T,3072); arr("floors_m","u8",m)
bank("water",b"".join((b"".join(tile([(1 if math.sin((x+k*8)*math.pi/16)+math.sin((r*8+y)*.9+x*math.pi/8)*.7>.9 else 2 if (x*3+(r*8+y)*5)%8<2+r else 3) for y in range(8) for x in range(32)],32,x,0) for r in range(4) for x in (0,8,16,24))+bytes(1024))[:1024] for k in range(4)))
# ---- BATTLE: 4 points wide halves of a wall. Upper and lower half of the picture have their own set with the same numbers
def half(t,parity,x,y): # t: bit 1 dark, bit 0 the joint between two stones
    c=2 if t&2 else 1
    return 0 if y==(0 if parity else 4) or (t&1 and x==0 and (y<4)==bool(parity)) else c
def wall_tiles(low):
    o=[bytes(16)]; o.append(tile([3 if (x+y*2)%4==0 else 0 for y in range(8) for x in range(8)],8,0,0)); o.append(tile([3 if (x+y)%2 else 0 for y in range(8) for x in range(8)],8,0,0)); o.append(tile([3]*64,8,0,0)) # 0 to 3: ceiling or floor, from far to near
    for parity in (0,1):
        for a in range(4):
            for b in range(4): o.append(tile([half(a if x<4 else b,parity,x&3,y) for y in range(8) for x in range(8)],8,0,0))
    # 36 on: the edge of a wall, 0 2 4 6 8 points high on each side, light or dark on each side; behind it the ceiling
    for sh in range(4):
        for a in range(5):
            for b in range(5):
                q=[]
                for y in range(8):
                    for x in range(8): h=(a if x<4 else b)*2; dk=sh>>(0 if x<4 else 1)&1; yy=y if low else 7-y; q.append((2 if dk else 1) if yy<h else (3 if (x+y)%2 else 0))
                o.append(tile(q,8,0,0))
    assert len(o)<=256; return b"".join(o)
bank("wall_up",wall_tiles(0),4096); bank("wall_low",wall_tiles(1),4096)
lvl=[]
for h in range(65): lvl+=[max(0,min(8,h-(7-i)*8))//2 for i in range(8)]
arr("level_of","u8",lvl)
# ---- things in front, 4 KB for each scene; three colours each
SHIP3=[rgb(x) for x in ("304880","a0b8d8","f03040")]; CAR3=[rgb(x) for x in ("301018","d02030","f0e0d0")]; TREE3=[rgb(x) for x in ("704020","107030","50c050")]; CRIT3=[rgb(x) for x in ("402010","e07020","ffe0b0")]; ROBO3=[rgb(x) for x in ("282c38","788498","ffd040")]; CRYS3=[rgb(x) for x in ("20a0c0","80f0ff","ffffff")]
def ufo():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); e(18,8,46,44,"204080"); e(20,10,44,40,"60c0ff"); e(23,13,33,24,"ffffff"); e(2,26,62,52,"405070"); e(2,24,62,46,"a0b8d8"); e(6,25,58,40,"d0e0f0"); e(18,22,46,36,"7090c0")
    for x in (6,18,30,42,52): e(x,38,x+6,44,"ffb030"); e(x+2,39,x+4,42,"ffffc0")
    return im

def rot(im,a,n,w,h):
    o=Image.new("RGBA",(w,h)); o.paste(im.resize((n*4,n*4),Image.LANCZOS).rotate(-a,Image.BICUBIC).resize((n,n),Image.BOX),((w-n)//2,(h-n)//2)); return o
AT={}
def things(name,l):
    d=b""
    for n,im,pal in l: AT[n]=len(d)//16; d+=tall(quant(im,pal),im.width,im.height)
    print(name,len(d)//16,file=sys.stderr); assert len(d)<=4096; bank(name,d,4096)
flake=Image.new("RGBA",(8,16)); ImageDraw.Draw(flake).rectangle((3,3,4,4),fill=(255,0,0,255))
things("t_flight",[(f"SHIP{k}",rot(ship(0),(k-2)*11,30,32,32),SHIP3) for k in range(5)]+[(f"FOE{k}",rot(ship(0),k*22.5,18,16,16),SHIP3) for k in range(5)]+[("UFO",small(ufo(),16,16,16),SHIP3),("FLAKE",flake,SHIP3)])
def sized(n,f,pal): return [(n+"32",small(f,32,32,32),pal),(n+"24",small(f,24,24,32),pal),(n+"16",small(f,16,16,16),pal),(n+"12",small(f,12,16,16),pal),(n+"8",small(f,8,8,16),pal),(n+"5",small(f,5,8,16),pal)]
things("t_race",sized("CAR",car(),CAR3)+sized("TREE",tree(),TREE3))
things("t_crowd",[(f"CRIT{k}",small(critter(k),16,16,16),CRIT3) for k in range(4)]+[(f"CRYS{k}",small(crystal(k),8,8,16),CRYS3) for k in range(4)])
spark=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(spark)
for r,c in ((250,"20a0c0"),(180,"80f0ff"),(80,"ffffff")): d.polygon([(256+r*(1 if i&1 else .5)*math.cos(i*math.pi/6),256+r*(1 if i&1 else .5)*math.sin(i*math.pi/6)) for i in range(12)],fill=rgb(c))
things("t_battle",sized("ROBOT",robot(0),ROBO3)+[("SPARK16",small(spark,14,16,16),CRYS3),("SPARK8",small(spark,8,8,16),CRYS3)])
for n,v in AT.items(): OUT_.append(f"#define {n} {v}")
MZ=["1111111111111111","1000000100000001","1000000100000001","1000100000010001","1000000100000001","1110111110111011","1000000100000001","1000000100000001","1001000000010001","1000000100000001","1000000100000001","1110111110111011","1000000100000001","1000100000010001","1000000100000001","1111111111111111"]
arr("maze","u8",[int(c) for r in MZ for c in r]); OUT_[-1]=OUT_[-1].replace("static ","")
s_=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
arr("sine","s8",[s_(a,256,127) for a in range(320)])
# rays: 512 directions in a full turn
D_=[min(0x7FFF,round(256/max(1e-6,abs(math.cos(a*2*math.pi/512))))) for a in range(129)] # from one line to the next across, 8 bits behind the point
arr("delta_l","u8",[v&255 for v in D_]); arr("delta_h","u8",[v>>8 for v in D_])
arr("sin9","s8",[s_(a,512,127) for a in range(640)])
for n,k in ((1,28),(2,56)): arr(f"fan{n}","s8",[round(math.atan((i-(k-1)/2)/(k/2)*.75)*512/2/math.pi) for i in range(k)])
for n,k in (("side_",19*128),("high_",928),("up_",14*256)): arr(n,"u8",[min(255,k//max(z,1)) for z in range(256)]) # divided by the distance, for the robots
LOG=lambda v:round(math.log2(v)*24)
arr("log_","u8",[0]+[LOG(v) for v in range(1,256)]) # 24 steps for each doubling
for n,k in ((1,28),(2,56)): arr(f"flat{n}","u8",[max(0,round(-24*math.log2(math.cos(math.atan((i-(k-1)/2)/(k/2)*.75))))) for i in range(k)])
arr("high","u8",[min(64,max(1,round(58*256/2**((i+128)/24)))) for i in range(0,256)]) # half the height of a wall at a distance given by its logarithm
FAR=5000
for lv,b in ((1,12),(2,6)): arr(f"deep{lv}","u8",[min(255,round(FAR/(i*4+b)/2)) for i in range(88)]) # in steps of 2
for lv,b in ((1,12),(2,6)): arr(f"row{lv}","u8",[max(0,min(87,round((FAR/max(z*4,1)-b)/4))) for z in range(256)]); arr(f"wide{lv}","u8",[min(255,round(1.35*(max(0,min(87,(FAR/max(z*4,1)-b)/4))+3))) for z in range(256)])
# ---- sound
hz=lambda v:261.6*2**(v/12); per=lambda v,n:round(1789773/(n*hz(v))-1)
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
o=[]
def z(n,v,k): o.append(f"{n}: .byte "+",".join(str(x>>k&255) for x in v))
P=[per(v,16) for v in TUNE]; Q=[per(v+7,16) for v in TUNE]; B=[per(v+12,32) for v in BASS]
for n,v in (("tune",P),("second",Q),("bass",B)): z(n+"_l",v,0); z(n+"_h",v,8)
SQ=[i*i//4 for i in range(512)]; z("square_l",SQ,0); z("square_h",SQ,8) # a product of two bytes is the difference of two squares
z("idy",[(y&0xF8)<<2&255 for y in range(256)],0); z("page",[y>>6 for y in range(256)],0)
open("notes.s","w").write("\n".join([".p2align 8"]+o[-4:]+o[:-4])+"\n")
def dpcm(f,n):
    l=64; r=[]
    for i in range(n*8): b=f(i/(n*8))*60+64>l; l+=2 if b else -2; l=max(0,min(127,l)); r.append(b)
    return bytes(sum(r[i+k]<<k for k in range(8)) for i in range(0,n*8,8))
no=random.Random(5); N_=[no.uniform(-1,1) for _ in range(4000)]
drums=dpcm(lambda t:math.sin(2*math.pi*16*t**.5)*(1-t),241)+bytes(15)+dpcm(lambda t:(N_[int(t*1500)]*.8+.4*math.sin(t*150))*(1-t)**2,257)
open("drums.bin","wb").write(drums)
assert len(CHR)<=256; print(len(CHR),"KB",file=sys.stderr); CHR+= [bytes(1024)]*(256-len(CHR)); open("chr.bin","wb").write(b"".join(CHR)); open("assets.h","w").write("\n".join(OUT_)+"\n")
