# gen.py : draws everything the game shows and calculates its tables: assets.h, data.bin (pictures, from bank 2 of the cartridge on), tables.s. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw
OUT_=["/* made by gen.py */"]; DATA=bytearray()
def arr(n,t,v): v=list(v); OUT_.append(f"static const {t} {n}[{len(v)}]={{{','.join(map(str,v))}}};")
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def tile(px,w,x,y): return b"".join(bytes(sum((px[(y+j)*w+x+i]>>k&1)<<(7-i) for i in range(8)) for k in (0,1)) for j in range(8)) # 2 bits a point
def data(name,b):
    """a picture in the cartridge, never over the edge of a bank; the game gets bank, address and length"""
    b=bytes(b); room=16384-len(DATA)%16384
    if len(b)>room: DATA.extend(bytes(room))
    OUT_.append(f"#define {name} {2+len(DATA)//16384},{0x4000+len(DATA)%16384},{len(b)}"); DATA.extend(b)
def quant(im,pal):
    im=im.convert("RGBA"); return [0 if p[3]<128 else 1+min(range(len(pal)),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k],p[:3]))) for p in im.get_flattened_data()]
def edge(px,w,h): # a dark line around everything that is not very small
    if w<12: return px
    f=lambda x,y:0<=x<w and 0<=y<h and px[y*w+x]
    return [1 if v and not(f(i%w-1,i//w) and f(i%w+1,i//w) and f(i%w,i//w-1) and f(i%w,i//w+1)) else v for i,v in enumerate(px)]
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
data("LETTERS",b"".join(tile([v*3 for v in f],8,0,0) for f in FONT)+b"".join(tile([0]*32+[v*3 for v in f[:32]],8,0,0) for f in FONT)+b"".join(tile([v*3 for v in f[32:]]+[0]*32,8,0,0) for f in FONT)) # whole, and the upper and lower half for lines of text that stand between two rows
def big(c): f=glyph(c); p=[f[y//2*8+x//2]*(3 if (x+y)%4 else 2) for y in range(16) for x in range(16)]; return b"".join(tile(p,16,x,y) for y in (0,8) for x in (0,8))
BIG="GAMEBOYNCHRKL"; arr("large_c","u8",[BIG.index(c) for c in "COLOR"]); data("LARGE",b"".join(map(big,BIG))); arr("large_gb","u8",[BIG.index(c) for c in "GAMEBOY"]); arr("large_b","u8",[BIG.index(c) for c in "BENCHMARK"])
# the line below the scenes: the letters of the name, then the bar, 0 to 8 points full
for k,nm in enumerate(("FLIGHT","RACE","CROWD","BATTLE")): data(f"NAME{k}",b"".join(tile([3-v*3 for v in glyph(c)],8,0,0) for c in nm.ljust(6)))
data("BLACK",b"\xff"*16)
data("BAR",b"".join(tile([3 if y in (0,7) else 0 if x<n else (0 if y in (1,6) else 3) for y in range(8) for x in range(8)],8,0,0) for n in range(9)))
def tiles(name,px,w,h,most,first=None):
    T=first or [bytes(16)]; M={t:i for i,t in enumerate(T)}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            a=tile(px,w,x,y)
            if a not in M: M[a]=len(T); T.append(a)
            m.append(M[a])
    print(name,len(T),"tiles",file=sys.stderr); assert len(T)<=most,name; return T,m
# ---- the sky with hills: 32 by 9 tiles
def sky(H,seed,n_=5):
    W=256; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
    for x in range(W):
        a=H-22+w(x,2,1)*6+w(x,4,2)*4; b=H-11+w(x,2,4)*4+w(x,4,1)*2
        for y in range(H):
            c=0
            if y>a: c=2 if y<a+1.5 else 1
            if y>b: c=3 if y<b+1 else 2 if (x+y*2)%4 else 1
            s[y*W+x]=c
    for i in range(n_):
        cx=(i*51+seed)%W; cy=8+(i*17)%(H-42); n=random.Random(i+seed)
        for k in range(4):
            ox=n.randrange(-12,13); r=n.randrange(3,6)
            for y in range(-r,r//2):
                for x in range(-r*2,r*2):
                    if x*x/4+y*y<r*r and 0<=cy+y: s[(cy+y)*W+(cx+ox+x)%W]=1 if y<0 else 2
    return s
SKY=[sky(72,5),sky(56,5,1)]
# ---- FLIGHT: the land. One picture, 256 wide; the shades of its squares change places from line to line, that moves it forward
for lv,n,b,P in ((1,64,12,128),(2,80,7,64)):
    p=[0]*(256*n)
    for i in range(n):
        size=P*(i+b)/(n-1+b)
        for x in range(256):
            u=((x-127.5)/size)%1; c=1 if u<.5 or (lv==2 and i<8) else 2
            if min(u%.5,.5-u%.5)*size<.7 and i>9+lv*3 and lv<2: c=3
            p[i*256+x]=c
    T,m=tiles("land",p,256,n,240); base=T
    s=SKY[lv-1]; T,m2=tiles("sky",s,256,len(s)//256,240,base)
    data(f"FLIGHT{lv}_T",b"".join(T)); data(f"FLIGHT{lv}_M",m2+m); OUT_.append(f"#define LAND_B{lv} {b}\n#define LAND_DIV{lv} {n-1+b}")
# ---- RACE: the road, 256 by 72 or 80 lines
for lv,n in ((1,64),(2,80)):
    p=[0]*(256*n)
    for y in range(n):
        h=(y+2)*78/(n+1); e=(y+2)*.12
        for x in range(256):
            d=abs(x-127.5); c=1
            if (x*5+y*3)%32==0 and y>8: c=3
            if d<h+e: c=2
            if d<h: c=3
            if d<max(.6,h*.035): c=2
            p[y*256+x]=c
    T,m=tiles("road",p,256,n,240); s=SKY[lv-1]; T,m2=tiles("sky",s,256,len(s)//256,240,T)
    data(f"RACE{lv}_T",b"".join(T)); data(f"RACE{lv}_M",m2+m)
# ---- CROWD: clouds, floors, water: 32 by 17
p=[0]*(256*136); w2=lambda x,k,ph:math.sin(x*2*math.pi*k/256+ph); c=sky(72,60)
for y in range(32):
    for x in range(256): p[y*256+x]=c[(y+3)*256+x]
for x in range(256):
    for lv,(k,ph) in enumerate(((2,0),(3,1),(2,2.6))):
        v=w2(x,k,ph)
        if v>-.35:
            t=48+24*lv
            for y in range(t,t+3+int(7*(v+.35)**.5)): p[y*256+x]=3 if y==t else 1 if y<t+3 else 2 if (x*5+y*3)%7 else 3
for y in range(112,136):
    for x in range(256): p[y*256+x]=1 if math.sin(x*math.pi/16)+math.sin(y*.9+x*math.pi/8)*.7>.9 else 3 if (x*3+y*5)%8<(y-104)//8 else 2
T,m=tiles("crowd",p,256,136,240); data("CROWD_T",b"".join(T)); data("CROWD_M",m)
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
up,low=wall_tiles(0),wall_tiles(1); data("BATTLE_T",up+low[36*16:]) # 0 to 35 in both halves, 36 on for the upper one, 136 on for the lower one
lvl=[]
for h in range(65): lvl+=[max(0,min(8,h-(7-i)*8))//2 for i in range(8)]
arr("level_of","u8",lvl); arr("level5","u8",[5*v for v in lvl]); OUT_[-2:]=[v.replace("static ","") for v in OUT_[-2:]]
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
    for n,im,pal in l: AT[n]=len(d)//16; d+=tall(edge(quant(im,pal),im.width,im.height),im.width,im.height)
    print(name,len(d)//16,file=sys.stderr); assert len(d)<=4096; assert len(d)<=2048; data(name.upper(),d)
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
MAZE=[int(c) for r in MZ for c in r]
s_=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
arr("sine","s8",[s_(a,256,127) for a in range(320)])
# rays: 512 directions in a full turn
D_=[min(0x7FFF,round(256/max(1e-6,abs(math.cos(a*2*math.pi/512))))) for a in range(129)] # from one line to the next across, 8 bits behind the point
arr("delta_l","u8",[v&255 for v in D_]); arr("delta_h","u8",[v>>8 for v in D_])
arr("sin9","s8",[s_(a,512,127) for a in range(640)])
for n,k in ((1,20),(2,40)): arr(f"fan{n}","s8",[round(math.atan((i-(k-1)/2)/(k/2)*.75)*512/2/math.pi) for i in range(k)])
for n,k in (("side_",13.6*128),("high_",736),("up_",11*256)): arr(n,"u8",[min(255,int(k/max(z,1))) for z in range(256)]) # divided by the distance, for the robots
LOG=lambda v:round(math.log2(v)*24)
arr("log_","u8",[0]+[LOG(v) for v in range(1,256)]) # 24 steps for each doubling
for n,k in ((1,20),(2,40)): arr(f"flat{n}","u8",[max(0,round(-24*math.log2(math.cos(math.atan((i-(k-1)/2)/(k/2)*.75))))) for i in range(k)])
arr("high","u8",[min(64,max(1,round(46*256/2**((i+128)/24)))) for i in range(0,256)]) # half the height of a wall at a distance given by its logarithm
FAR=5000; WIDE_=[]
for lv,n,b in ((1,64,12),(2,80,6)):
    k=352/n; R=[max(0,min(n-1,(FAR/max(z*4,1)-b)/k)) for z in range(256)]
    arr(f"deep{lv}","u8",[min(255,round(FAR/(i*k+b)/2)) for i in range(n)]); WIDE_.append(("row%d"%lv,[round(v) for v in R])); WIDE_.append(("wide%d"%lv,[min(255,round((v+2)*78/(n+1)*1.28)) for v in R]))
# ---- tables at the start of a page, for the assembler part
o=[]
def z(n,v): v=list(v); o.append(f"_{n}::\n"+"\n".join("\t.db "+",".join(map(str,v[i:i+32])) for i in range(0,len(v),32)))
SQ=[i*i//4 for i in range(512)]; z("square",[v&255 for v in SQ]+[v>>8 for v in SQ]); z("maze",MAZE); [z(n,v) for n,v in WIDE_]; z("sizes",[v for c,r,f in ((4,2,0),(3,2,16),(2,1,28),(2,1,32),(1,1,36),(1,1,38)) for v in (c,c*4,r,r*16,f,0,0,0)]+[0]*208); z("hill",[round(3+3*math.sin(i*math.pi/64)) for i in range(256)]); z("hill2",[round(1.5+1.5*math.sin(i*math.pi/64)) for i in range(256)])
# ---- the colours of the lines at noon, 136 each: red, green, blue of colour 1, then of colour 2. Lines 0 to 135
mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*max(0,min(1,t)) for i in range(3))
def lines_(n,f): v=[f(y) for y in range(136)]; arr(n,"u8",[max(0,min(255,round(v[y][c][k]))) for c in (0,1) for k in range(3) for y in range(136)])
W=(255,255,255)
def heaven(y,H,c1,c2,at=26): # white clouds above, hills below
    t=(y-at)/10; return mix(W,c1,t),mix((208,224,248),c2,t)
def fly(y): 
    if y<54: return heaven(y,54,(144,200,168),(88,152,136))
    t=((y-54)/80)**.6; return mix((168,208,176),(136,224,64),t),mix((136,184,168),(40,144,40),t)
def drive(y): # colour 2 of the land: the grass where it is darker
    if y<54: return heaven(y,54,(208,176,136),(152,120,112))
    t=((y-54)/80)**.6; return mix((224,208,152),(120,208,56),t),mix((208,184,136),(72,160,40),t)
def floors(y):
    if y<36: return W,(200,216,248)
    if y>=110: t=(y-110)/25; return mix((200,240,255),(120,200,255),t),mix((72,152,232),(16,56,160),t)
    k=((y-48)%24)/10; return mix((160,240,72),(72,176,48),k),mix((208,144,80),(128,72,40),k)
for i,f in enumerate((fly,drive,floors)): lines_(f"hue{i}",f)
# the light from morning to noon to evening, for 80 steps
L_=[(0,(255,200,176)),(18,W),(42,W),(60,(255,168,112)),(79,(136,112,176))]
def light(i):
    for (a,x),(b,y) in zip(L_,L_[1:]):
        if i<=b: return mix(x,y,(i-a)/(b-a))
for k,n in enumerate("rgb"): arr("light_"+n,"u8",[round(light(i)[k]) for i in range(80)])
c15=lambda h:(lambda q:q[0]>>3|q[1]>>3<<5|q[2]>>3<<10)(rgb(h))
def sets(n,l): arr(n,"u16",[c15(c) for x in l for c in x.split()])
WHITE="000000 ffffff ffffff ffffff"
sets("front0",["000000 182850 a0b8e8 f83040","000000 501818 e08868 ffd040","000000 104038 58c0a0 f0f0f0","000000 402058 b080e0 ffd040","000000 383838 c0c0c8 40a0f8",WHITE,WHITE,WHITE])
sets("front1",["000000 301018 e02830 f8e8d0","000000 101838 3068e0 e0f0f8","000000 103018 28a048 f0f8d0","000000 382808 e0b020 fff8e0","000000 583018 188038 60d058","000000 583018 a07818 e8c040",WHITE,WHITE])
sets("front2",["000000 402010 e87020 ffe0b0","000000 102048 4080e8 d8e8ff","000000 103818 38a850 e8ffc0","000000 401040 c050c0 ffd8f8",WHITE,WHITE,"000000 1880b0 80f0ff ffffff",WHITE])
sets("front3",["000000 282c38 8890b0 ffd040","000000 381818 c06048 ffe060","000000 183020 60a070 ff5040","000000 202048 6070c8 40f0ff",WHITE,WHITE,"000000 20a0c0 80f0ff ffffff",WHITE])
# the maze: near walls of two kinds, far ones; above with the ceiling, below with the floor
sets("maze_c",[f"{e} {w} {p}" for e,p in (("303058","101028"),("806040","402818")) for w in ("d07850 904830","68a8a8 407078","685870 483c54")])
hz=lambda v:261.6*2**(v/12); per=lambda v:round(2048-131072/hz(v))
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
for n,v in (("tune",[per(v) for v in TUNE]),("second",[per(v+7) for v in TUNE]),("bass",[round(2048-65536/hz(v+12)) for v in BASS for _ in range(4)])): z(n+"_l",[x&255 for x in v]); z(n+"_h",[x>>8|0x80 for x in v])
open("tables.s","w").write("\t.area _TABLES (ABS)\n\t.org 0x0200\n"+"\n".join(o)+"\n")
print(len(DATA)//1024,"KB",file=sys.stderr); DATA+=bytes(-len(DATA)%16384); open("data.bin","wb").write(DATA); open("assets.h","w").write("\n".join(OUT_)+"\n")

