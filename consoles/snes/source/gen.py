# gen.py : draws everything the game shows and calculates its tables: assets.bin (the ROM from bank 1 on) and assets.h. Own drawings, made by the lines below
import math,random,re,sys,subprocess
from PIL import Image,ImageDraw
from gsu import assemble
R=random.Random(16)
bank={}; place={}
def blob(name,b):
    """into the first bank from 3 on that has room: DMA stays inside a bank"""
    b=bytes(b); k=3
    while len(bank.setdefault(k,bytearray()))+len(b)>32768: k+=1
    place[name]=(k,0x8000+len(bank[k]),len(b)); bank[k]+=b
def words(l): return b"".join((int(v)&65535).to_bytes(2,"little") for v in l)
def col(c): return bytes([(c[0]>>3|(c[1]>>3)<<5)&255,(c[1]>>3)>>3|(c[2]>>3)<<2])
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def quant(im,pal):
    """picture to colour numbers; 0 where nothing is"""
    im=im.convert("RGBA"); r=[]
    for p in im.get_flattened_data():
        r.append(0 if p[3]<128 else 1+min(range(len(pal)-1),key=lambda k:sum((a-b)**2 for a,b in zip(pal[k+1],p[:3]))))
    return r
def tile(px,w,x,y,bpp=4):
    r=bytearray()
    for p in range(0,bpp,2):
        for j in range(8):
            l=px[(y+j)*w+x:(y+j)*w+x+8]; r+=bytes([sum((v>>p&1)<<7-i for i,v in enumerate(l)),sum((v>>p+1&1)<<7-i for i,v in enumerate(l))])
    return bytes(r)
def alltiles(px,w,h,bpp=4): return b"".join(tile(px,w,x,y,bpp) for y in range(0,h,8) for x in range(0,w,8))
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
# ---- letters: 8 by 8 for the pages, the names of the scenes and the bar as pictures of 16 by 16
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,"letters.py"],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
small_=b"".join(bytes(int(f"{r&255:08b}"[::-1],2) for r in f[2:10]) for f in F)
def big(c):
    f=F[ord(c)-32][2:10]; r=[]
    for dy in (0,4):
        for dx in (0,4): r.append(bytes(sum((3 if f[dy+j//2]>>(dx+i)&1 else 0)<<(6-2*i) for i in range(4)) for j in range(8)))
    return b"".join(r)
def one(b): return b"".join(b"".join(bytes([v,0]) for v in b[i:i+8])+bytes(16) for i in range(0,len(b),8)) # 1 colour, 4 bits a point
blob("letters",one(small_)); blob("large",one(b"".join(map(big,"SNES BENCHMARKRESULTS"))))
def hud(t):
    px=[0]*(128*32)
    for i in range(len(t)*8+4):
        for y in range(1,13): px[y*128+i]=2
    for i,c in enumerate(t):
        for y in range(9):
            for x in range(8):
                if F[ord(c)-32][2+y]>>x&1 and y+3<16: px[(y+3)*128+2+i*8+x]=1
    for k in range(5): # the bar, filled up to 4k points
        for y in range(8):
            for x in range(16): px[(16+y)*128+k*16+x]=2 if y in (0,7) else 6 if y in (1,6) or x>=k*4 else 3
    return alltiles(px,128,32)
for t in ("FLIGHT","RACE","CROWD","BATTLE"): blob("hud_"+t.lower(),hud(t))
blob("pal_page",pals({k:[rgb("101828"),rgb(c)] for k,c in enumerate("ffffff ffd040 50d0ff 90a0b0 60e080 ff6050".split())}))
def tiles(px,w,h,pal=0,bpp=4):
    """picture to tiles, each only once, and the words of the map, row by row"""
    T=[bytes(bpp*8)]; M={T[0]:0}; m=[]
    for y in range(0,h,8):
        for x in range(0,w,8):
            t=[px[(y+j)*w+x:(y+j)*w+x+8] for j in range(8)]; a=tile(sum(t,[]),8,0,0,bpp); b=tile(sum((r[::-1] for r in t),[]),8,0,0,bpp)
            if a in M: m.append(M[a]|pal<<10)
            elif b in M: m.append(M[b]|0x4000|pal<<10)
            else: M[a]=len(T); m.append(len(T)|pal<<10); T.append(a)
    assert len(T)<=1024; return b"".join(T),m
def screens(m,w=64):
    """64 by 32 map: two squares of 32 one after the other"""
    m=m+[0]*(w*32-len(m)); return words([m[y*w+x+s] for s in range(0,w,32) for y in range(32) for x in range(32)])
# ---- the sky with hills: a map of 64 by 32
SKY=[rgb(x) for x in "000000 2040a0 3058b8 4070c8 5888d8 78a0e8 98b8f0 b8d0f8 d8e8ff ffffff 8098c0 607898 486080 385068 2c4050 e0c8a0".split()]
W,H=256,224; s=[0]*(W*H); w=lambda x,k,p:math.sin(x*2*math.pi*k/W+p)
for x in range(W):
    a=96+w(x,3,1)*9+w(x,7,2)*5+w(x,17,0)*2; b=110+w(x,2,4)*7+w(x,5,1)*4+w(x,13,3)*2
    for y in range(H):
        v=y/18; k=int(v)+(1 if (v%1)*4>((x&1)*2+(y&1)*3)%4+.5 else 0); c=1+min(k,7)
        if y>a: c=10 if y<a+3 else 11 if (x*3+y*5)%11 else 12
        if y>b: c=12 if y<b+2 else 13 if (x*5+y*3)%13 else 14
        t=min(abs((x+k*8)%k2-k2//2)*3+a2 for k,k2,a2 in ((0,16,136),(1,16,132))); u=min(abs((x+k*16)%k2-k2//2)*2.5+a2 for k,k2,a2 in ((0,32,160),(1,32,160)))
        if y>t: c=13 if (x*3+y)%8 else 14 # two rows of trees, seen in CROWD only
        if y>u: c=14 if (x*5+y*3)%8 else 13
        s[y*W+x]=c
for i in range(7):
    cx=(i*61)%W; cy=22+(i*29)%50; n=R.Random(i) if 0 else random.Random(i)
    for k in range(6):
        ox=n.randrange(-16,17); r=n.randrange(4,9)
        for y in range(-r,r//2):
            for x in range(-r*2,r*2):
                if x*x/4+y*y<r*r: s[(cy+y)*W+(cx+ox+x)%W]=9 if y<0 else 8
T,m=tiles(s,W,H,1); assert len(T)<=8192; blob("sky_t",T); blob("sky_m",screens(sum((m[y*32:y*32+32]*2 for y in range(28)),[]))); print("sky tiles",len(T)//32,file=sys.stderr)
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
# mode 7: the map in the even bytes, the points in the odd ones
pt=[g[(y*8+j)*128+x*8+i] for y in range(16) for x in range(16) for j in range(8) for i in range(8)]
blob("land",b"".join(bytes([(i>>7&15)<<4|(i&15),pt[i]]) for i in range(16384)))
def ufo():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); e(18,8,46,44,"204080"); e(20,10,44,40,"60c0ff"); e(23,13,33,24,"ffffff"); e(2,26,62,52,"405070"); e(2,24,62,46,"a0b8d8"); e(6,25,58,40,"d0e0f0"); e(18,22,46,36,"7090c0")
    for x in (6,18,30,42,52): e(x,38,x+6,44,"ffb030"); e(x+2,39,x+4,42,"ffffc0")
    return im
# pictures that the Super FX chip turns: 64 by 64 in the middle of 128 by 128 each, a byte a point, two in a bank, two banks for a scene: two things and what goes on top of them
def turned(name,ims,pal):
    k=max(place.get("folk_bank",(0,0))[1],place.get("cars_bank",(0,0))[1],place.get("ships_bank",(0,0))[1],0)+2 if name!="ships" else 9
    for j in range(2):
        tb=bytearray(32768)
        for i in range(2):
            q=quant(small(ims[j*2+i],64,64),pal[i])
            for y in range(64):
                for x in range(64): tb[(y+32)*256+i*128+32+x]=q[y*64+x]
        bank[k+j]=tb
    place[name+"_bank"]=(0,k,0)
def flames():
    im,d=canvas()
    for a in (0,120,240):
        for l,w,c in ((30,9,"ffb030"),(24,6,"ffffc0"),(15,3,"ffffff")):
            t=math.radians(a); p=lambda r,u:(32+r*math.cos(t)-u*math.sin(t),32+r*math.sin(t)+u*math.cos(t)); d.polygon(sc([p(14,-w/2),p(l,0),p(14,w/2),p(10,0)]),fill=rgb(c))
    return im
def ring():
    im,d=canvas()
    for i in range(12):
        d.arc((16,16,496,496),i*30,i*30+17,fill=rgb("60c0ff"),width=30); d.arc((56,56,456,456),i*30+8,i*30+19,fill=rgb("ffffff"),width=14)
    return im
def lamps():
    im,d=canvas(); q=lambda a,b,c,f,k,r=1:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k)); q(24,12,31,16,"80c0f0"); q(33,12,40,16,"ff6060"); q(26,12,29,14,"f0f0f0"); q(35,12,38,14,"f0f0f0")
    for x in (14,50):
        for i in range(8): t=i*math.pi/4; d.line((x*8,41*8,x*8+60*math.cos(t),41*8+60*math.sin(t)),fill=rgb("ffe060"),width=14)
        d.ellipse((x*8-24,41*8-24,x*8+24,41*8+24),fill=rgb("f0f0f0"))
    q(4,50,14,53,"f0f0f0"); q(50,50,60,53,"f0f0f0"); return im
def leaves():
    im,d=canvas()
    for i in range(14):
        t=i*2.4; q_=60+i*12; x,y=256+q_*math.cos(t),220+q_*math.sin(t); d.ellipse((x-26,y-16,x+26,y+16),fill=rgb(("80e878","60d060","206038")[i%3]))
    return im
def hat():
    im,d=canvas(); f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("c03030",(20,14),(32,0),(44,14)); f("ffffff",(17,13),(47,13),(47,17),(17,17)); d.ellipse((29*8,0,35*8,6*8),fill=rgb("ffffff")); f("c03030",(22,44),(42,44),(38,49),(26,49)); return im
def stars():
    im,d=canvas()
    for i in range(6):
        t=i*math.pi/3; x,y=256+210*math.cos(t),256+210*math.sin(t); d.polygon([(x+(44 if k&1 else 18)*math.cos(t+k*math.pi/5),y+(44 if k&1 else 18)*math.sin(t+k*math.pi/5)) for k in range(10)],fill=rgb("ffd890" if i&1 else "ffffff"))
    return im
turned("ships",(ship(0),ufo(),flames(),ring()),(SHIP,SHIP)); turned("cars",(car(),tree(),lamps(),leaves()),(CAR,TREE)); turned("folk",(critter(0),critter(1),hat(),stars()),(CRIT,CRIT))
blob("pal_flight",pals({0:HUD,1:SKY,2:LAND,8:HUD,9:SHIP,10:hue(SHIP,swap(1,0,2)),11:hue(SHIP,swap(2,1,0)),12:hue(SHIP,swap(2,0,1))}))
# ---- sheets with a thing in seven sizes, two of them side by side: 64 48 32 24 16 12 8, standing on the middle of the lower edge of their box
AT=((64,64,0,0,64),(48,48,0,64,64),(32,32,0,128,32),(24,32,64,128,32),(16,16,0,160,16),(12,16,32,160,16),(8,16,64,160,16))
def sheet(ims):
    px=[0]*(128*224)
    for j,(im,pal) in enumerate(ims):
        for n,b,x0,y0,dx in AT:
            q=quant(small(im,n,b),pal)
            for y in range(b):
                for x in range(b): px[(y0+y)*128+x0+dx*j+x]=q[y*b+x]
    return alltiles(px,128,224)
# ---- the road: 512 by 112, twice, the second time in other colours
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
T,m=tiles(road(),512,112,2); print("road tiles",len(T)//32,file=sys.stderr); blob("road_t",T); blob("road_m",screens(m+[v^0x400 for v in m]))
px=[0]*(128*224) # what is far away: 16, 12 and 8 large, below the 160 lines of the Super FX chip
for j,(im,pal) in enumerate(((car(),CAR),(tree(),TREE))):
    for i,n in enumerate((16,12,8)):
        q=quant(small(im,n,16),pal)
        for y in range(16):
            for x in range(16): px[(160+y)*128+(j*3+i)*16+x]=q[y*16+x]
blob("race_s",alltiles(px,128,224))
blob("pal_race",pals({0:HUD,1:SKY,2:ROAD,3:[ROAD[0],ROAD[2],ROAD[2],ROAD[3],rgb('d02828'),ROAD[6],ROAD[6],ROAD[5],ROAD[3]]+ROAD[9:],8:HUD,9:CAR,10:hue(CAR,swap(2,1,0)),11:hue(CAR,swap(1,0,2)),12:hue(CAR,swap(0,0,2)),13:TREE,14:hue(TREE,lambda c:(min(255,c[0]+c[1]*3//4),c[1]*3//4,c[2]//2))}))
# ---- the crowd: ground and three rows of islands in front, light clouds behind
GROUND=[rgb(x) for x in "000000 207028 30a038 60d050 704828 8c6038 583818 a8784c 105020 189040 ffd040 ff6080 ffffff 40b848 402810 c09060".split()]
p=[0]*(256*256)
def earth(x,y,top): return 3 if y<top+2 else 2 if y<top+5+(x*7%4) else 4 if y>top+14 and (x*5+y*3)%13 else 6 if y>top+14 else 5 if (x*3+y*7)%17 else 7
for x in range(256):
    for y in range(200,256): p[y*256+x]=earth(x,y,200+int(2*w(x,4,0)+w(x,9,1)))
    for lv,(k,ph) in enumerate(((2,0),(3,1),(2,2.6))):
        v=w(x,k,ph)
        if v>-.35:
            for y in range(80+40*lv,80+40*lv+3+int(9*(v+.35)**.5)): p[y*256+x]=earth(x,y,80+40*lv)
for i in range(14):
    x=(i*37+9)%256; y=197+int(2*w(x,4,0)+w(x,9,1)); k=(10,11,12)[i%3]
    for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)): p[(y+b)*256+(x+a)%256]=k if (a or b) else 10
T,m=tiles(p,256,256,2); print("ground tiles",len(T)//32,file=sys.stderr); blob("ground_t",T); blob("ground_m",screens(sum((m[y*32:y*32+32]*2 for y in range(32)),[])))
c=[0]*65536
for y in range(256):
    for x in range(256):
        v=sum(math.sin((x*a+y*b)*2*math.pi/256+f)*g_ for a,b,f,g_ in ((1,2,0,1),(3,-1,1,.8),(-2,3,2,.7),(5,4,3,.4),(7,-6,4,.3))); v=v+((x&1)*2+(y&1)*3)%4*.12
        c[y*256+x]=0 if v<-.4 else 1 if v<.5 else 2 if v<1.3 else 3
T,m=tiles(c,256,256,0,2); print("light tiles",len(T)//16,file=sys.stderr); blob("light_t",T); blob("light_m",screens(sum((m[y*32:y*32+32]*2 for y in range(32)),[])))
px=[0]*(128*224)
for k in range(4):
    for n,x0,y0,q in ((16,k*16,160,quant(small(critter(k),16,16),CRIT)),(16,64+k*16,160,quant(small(crystal(k),16,16),CRYS))):
        for y in range(n):
            for x in range(n): px[(y0+y)*128+x0+x]=q[y*n+x]
blob("crowd_s",alltiles(px,128,224))
blob("pal_crowd",pals({0:[(0,0,0),(40,30,0),(80,62,10),(130,100,30)],1:SKY,2:GROUND,8:HUD,9:CRIT,10:hue(CRIT,swap(2,1,0)),11:hue(CRIT,swap(1,0,2)),12:hue(CRIT,swap(0,2,1)),13:CRYS}))
# ---- the maze: 4 walls of 64 by 64, column after column, each a second time darker
def tex(k):
    t=[]; n=random.Random(k)
    for x in range(64):
        for y in range(64):
            if k==0: r=y//8; m=(x+(r&1)*8)%16; c=1 if y%8==7 or m==15 else 6+(r*5+(x+(r&1)*8)//16*3)%4+(2 if y%8==0 or m==0 else 0)+(1 if n.random()<.15 else 0)
            elif k==1: c=2 if x%16==0 or y%16==0 else 12 if x%16==1 or y%16==1 else 8+(x//16+y//16)%2; c=14 if (x%16-3)**2+(y%16-3)**2<3 or (x%16-13)**2+(y%16-13)**2<3 else c
            elif k==2: c=3 if x%8==0 else 7+(x//8*3)%4+(1 if n.random()<.2 else 0); c=1 if y in (6,7,56,57) and x%8 else c
            else: c=5 if y<5 or y>58 else 15 if 17<y<46 and 11<x<52 and ((x+y)%8<4 if (x//10+y//8)&1 else (x-y)%8<4) else 13 if 15<y<48 and 9<x<54 else 7+(x//2+y//2)%2
            t.append(c)
    return t
WP=[[tuple(int(b*(.15+i*.06)) for b in base) for i in range(16)] for base in ((255,110,70),(150,180,220),(200,140,70),(110,190,150))]
WP[3][15]=(120,255,240); WP[3][13]=(10,60,60); WP[1][14]=(255,230,150)
im=Image.new("RGB",(4096,8))
for k in range(8):
    for i,c in enumerate(tex(k&3)): im.putpixel((i,k),tuple(int(v*(.6 if k>3 else 1)) for v in WP[k&3][c]))
WALL=[(0,0,0)]; q=[0]*32768
for k in range(4): # four colours for each wall, light and dark side together, three for the last
    pr=Image.new("RGB",(4096,2)); pr.paste(im.crop((0,k,4096,k+1)),(0,0)); pr.paste(im.crop((0,k+4,4096,k+5)),(0,1)); n=4 if k<3 else 3; z=pr.quantize(n,Image.Quantize.MAXCOVERAGE if k==3 else Image.Quantize.MEDIANCUT,kmeans=9,dither=Image.Dither.NONE); p=z.getpalette(); z=list(z.get_flattened_data())
    q[k*4096:k*4096+4096]=[v+len(WALL) for v in z[:4096]]; q[k*4096+16384:k*4096+20480]=[v+len(WALL) for v in z[4096:]]; WALL+=[tuple(p[i*3:i*3+3]) for i in range(n)]
c=[0]*4096 # mist that is added to the picture
for y in range(64):
    for x in range(64):
        v=sum(math.sin((x*a+y*b)*2*math.pi/64+f)*g_ for a,b,f,g_ in ((1,1,0,1),(2,-1,1,.7),(-1,3,2,.6),(4,3,3,.4),(5,-4,4,.3)))+((x&1)*2+(y&1)*3)%4*.15; c[y*64+x]=0 if v<-.7 else 1 if v<.3 else 2 if v<1.2 else 3
blob("mist",alltiles(c,64,64,2))
B={1:[(0,0,0)]*8+[(0,0,0),(8,8,16),(16,20,28),(28,34,44)],0:WALL,8:HUD,9:ROBO,10:[tuple((v+255*2)//3 for v in c) for c in ROBO],11:CRYS}
blob("pal_battle",pals(B))
spark=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(spark)
for r,c in ((250,"ff8020"),(180,"ffc040"),(110,"fff0a0"),(60,"ffffff")): d.polygon([(256+r*(1 if i&1 else .55)*math.cos(i*math.pi/8),256+r*(1 if i&1 else .55)*math.sin(i*math.pi/8)) for i in range(16)],fill=rgb(c))
blob("battle_s",sheet(((robot(0),ROBO),(spark,CRYS))))
# floor and ceiling of the maze, 4 by 2 fields of 64 by 64. Colour 0 lets the background shine through, which gets darker with the distance
def ground(f):
    n=random.Random(77); t=bytearray(32768)
    for y in range(128):
        for x in range(256): t[y*256+x]=f(x,y,n)
    return t
D=sorted(range(1,16),key=lambda i:sum(WALL[i])); near=lambda c:min(range(1,16),key=lambda i:sum((a-b)**2 for a,b in zip(WALL[i],c)))
def slabs(x,y,n):
    a,b=x%32,y%32; k=(x//32*7+y//32*5)%8
    if x%64<2 or y%64<2: return D[0]
    if a==0 or b==0: return D[1]
    if a==1 or b==1: return near((120,100,80))
    if k==3: return near((90,60,40)) if (a+b)%6<3 else 0
    if (x%128-64)**2+(y-64)**2<400: return near((70,90,80)) if (x%128-64)**2+(y-64)**2>300 or (x+y)%8<4 else D[2]
    return D[2] if n.random()<.07 else 0
def panels(x,y,n):
    a,b=x%64,y%64
    if 24<=a<40 and 24<=b<40: return 15 if 26<=a<38 and 26<=b<38 else D[0]
    if a<2 or b<2: return D[0]
    if a in(2,3) or b in(2,3): return near((60,70,90))
    if a%16==8 and b%16==8: return near((130,140,160))
    if (x//64+y//64)&1 and b%8==0: return D[1]
    return 0
bank[16]=ground(slabs); bank[17]=ground(panels)
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000400000001","1000400000040001","1000000400000001","1111111111111111"]
# four of these rooms, the second ones mirrored, with doors between them and long views
MZ=[[int(c) for c in r+r[::-1]] for r in MZ]; MZ=MZ+[r[::-1] for r in MZ[::-1]]
for a in (3,8,13,18,23,28):
    for w in (15,16): MZ[a][w]=0; MZ[w][a]=0
for a in (8,23):
    for w in range(1,31): MZ[a][w]=0; MZ[w][a]=0
MAZE=bytes(c for r in MZ for c in r)
# ---- numbers for the Super FX chip, in the bank of its program
sn=lambda a,n,k: round(k*math.sin(a*2*math.pi/n))
tab={}; tb=bytearray(); bank[15]=bytearray(q); assert len(q)==32768
def put(n,b): tab[n]=0x8000+len(tb); tb.extend(b)
put("t_maze",MAZE)
put("t_flat",words(v for i in range(127) for t in (i+10,) for v in (min(32767,512*44/t),min(32767,512*44*150/t/t))))
put("t_sine",words(sn(a,256,32767) for a in range(320)))
put("t_sin4",words(sn(a,1024,32767) for a in range(1280)))
dl=lambda v: min(0x7000,round(256/abs(v)) if abs(v)>1e-9 else 0x7000)
put("t_dx",words(dl(math.cos(a*math.pi/512)) for a in range(1024))); put("t_dz",words(dl(math.sin(a*math.pi/512)) for a in range(1024)))
ac=[round(math.atan((x-119.5)/180)*512/math.pi) for x in range(240)]; put("t_across",words(ac)); put("t_fish",words(32767*math.cos(a*math.pi/512) for a in ac))
hi=[120*128/max(d*2,20) for d in range(2048)] # d: half of the distance, 256 is one field
lin=[111 if z<8 else 111 if 1792//(z*2)>114 else 0 if 1792//(z*2)<4 else 1792//(z*2)-3 for z in range(256)]; lin[250:]=[0]*6; put("t_line",bytes(lin)); put("t_big",bytes(64 if y>79 else y*13>>4 for y in range(112))); put("t_scale",words([0]+[16384//k for k in range(1,65)]))
qt=lambda x,y: ((x+128 if y>127 else x)|(y&127)<<8,y*2+x//8); put("t_place",words(v for x,y in ((0,0),(64,0),(0,64),(64,64),(96,64),(64,96),(96,96),(0,128),(32,128),(64,128),(96,128))+((0,0),(64,0),(96,0),(64,32),(96,32))+tuple((x*32,y*32) for y in (2,3,4) for x in range(4)) for v in qt(x,y)))
put("t_zl",bytes(min(255,int(1792/(i+2.5))) for i in range(112)))
put("t_high",bytes(max(2,min(160,int(h/2)*2)) for h in hi)); put("t_step",words(64*256/h for h in hi)); put("t_from",words((64*256/h*(h-min(160,h))/2) for h in hi))
put("t_level",words(5461.3*32/max(n+.5,6) for n in range(80)))
put("t_over",words(min(32767,131072/max(z,1)) for z in range(256)))
code=0x8000+len(tb); b,_=assemble(open("gfx.gsu").read(),code,dict(tab,T_BANK=1,t_walls_bank=15,t_floor_bank=16,t_ceiling_bank=17)); tb+=b; bank[1]=tb; print("bank of the Super FX chip:",len(tb),file=sys.stderr); assert len(tb)<=32768
place["gsu_flight"]=(1,_["flight"],0); place["gsu_battle"]=(1,_["battle"],0); place["gsu_crowd"]=(1,_["beam"],0); place["gsu_race"]=(1,_["road"],0)
# ---- sound: short waves for the sound chip (BRR: 16 values in 9 bytes) and notes
def brr(v,loop):
    o=bytearray(); v=list(v)+[0]*(-len(v)%16)
    for i in range(0,len(v),16):
        b=v[i:i+16]; best=None
        for sh in range(13):
            q=[max(-8,min(7,round(x/(1<<sh)*2))) for x in b]; e=sum((x-(y*(1<<sh)>>1))**2 for x,y in zip(b,q))
            if best is None or e<best[0]: best=(e,sh,q)
        o.append(best[1]<<4|(3 if loop else 1)*(i+16>=len(v))|(2 if loop else 0)&2); o+=bytes((best[2][k]&15)<<4|best[2][k+1]&15 for k in range(0,16,2))
    return bytes(o)
S2=lambda f,n: [int(max(-1,min(1,f(i/n)))*12000) for i in range(n)]
si=lambda x: math.sin(2*math.pi*x); ns=random.Random(5); no=[ns.uniform(-1,1) for _ in range(4000)]
WAVES=[(brr(S2(lambda t:.5*si(t)+.3*si(2*t)+.25*si(3*t)+.15*si(5*t),32),1),1),(brr(S2(lambda t:.6 if t<.3 else -.3,32),1),1),(brr(S2(lambda t:.7*si(t)+.35*si(4*t)+.1*si(9*t),32),1),1),(brr(S2(lambda t:.8*si(t)+.35*si(2*t)+.1*si(3*t),32),1),1),
 (brr(S2(lambda t:si(14*t**.45)*(1-t)**1.5,2400),0),0),(brr([int(9000*(no[i]*.7+.5*si(i*180/8000))*(1-i/1800)**2) for i in range(1800)],0),0),(brr([int(7000*(no[i]-no[i+1])*(1-i/500)**2) for i in range(500)],0),0),(brr([int(11000*no[i//3]*(1-i/3600)**1.3) for i in range(3600)],0),0)]
sp=0x1000; di=b""; da=b""
for b,l in WAVES: a=sp+len(da); di+=words((a,a)); da+=b
blob("sounds",di.ljust(256,b"\0")[:256]+da); assert 0x1000+len(da)<0x4000
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
hz=lambda n:round(261.6*2**(n/12)*32/32000*4096)
open("notes.h","w").write("/* made by gen.py */\n"+"".join(f"static const unsigned {n}[{len(l)}]={{{','.join(str(hz(v)) for v in l)}}};\n" for n,l in (("tune",TUNE),("bass",BASS))))
# ---- numbers for the main processor
h=["/* made by gen.py */"]+[f"#define {n.upper()} {a}" if n.endswith("_bank") else f"#define {n.upper()} {k},0x{a:04X},{l}" for n,(k,a,l) in place.items()]
arr=lambda n,t,v: h.append(f"static const {t} {n}[{len(v)}]={{{','.join(map(str,v))}}};")
arr("maze","u8",list(MAZE)); arr("sine","s8",[sn(a,256,127) for a in range(256)])
CEIL=[(int(20+i*2.5),int(24+i*3),int(44+i*5)) for i in range(16)][::-1]; FLOOR=[(30+i*6,26+i*5,24+i*4) for i in range(16)]
arr("high","u8",[255]+[min(255,960//z) for z in range(1,256)])
arr("shade","u16",[int.from_bytes(col(c),"little") for c in [CEIL[i//5] for i in range(80)]+[FLOOR[i//5] for i in range(80)]])
open("assets.h","w").write("\n".join(h)+"\n")
n=max(bank)+1; print("banks",n,"of 32, bytes",sum(map(len,bank.values())),file=sys.stderr); assert n<=32
open("assets.bin","wb").write(b"".join(bytes(bank.get(k,b"")).ljust(32768,b"\0") for k in range(1,32)))
