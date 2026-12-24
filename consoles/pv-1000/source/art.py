# art.py : everything the benchmark shows, drawn here by the lines below. No pictures from elsewhere
import math,random,re,sys,subprocess,os
from PIL import Image,ImageDraw
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def sc(p): return [(x*8,y*8) for x,y in p]
def canvas(): im=Image.new("RGBA",(512,512)); return im,ImageDraw.Draw(im)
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
def foe():
    im,d=canvas(); f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("802060",(2,20),(26,28),(26,40),(12,46)); f("802060",(62,20),(38,28),(38,40),(52,46)); f("c04090",(2,20),(26,28),(26,33),(8,30)); f("ff80c0",(32,10),(42,30),(38,54),(26,54),(22,30)); f("ffe0f0",(32,10),(32,54),(26,54),(22,30)); d.ellipse((27*8,24*8,37*8,38*8),fill=rgb("402050")); d.ellipse((27*8,48*8,37*8,60*8),fill=rgb("ffb030")); return im
def ufo():
    im,d=canvas(); e=lambda a,b,c,f,k:d.ellipse((a*8,b*8,c*8,f*8),fill=rgb(k)); e(16,12,48,42,"60c0ff"); e(20,15,36,30,"d0f0ff"); e(2,26,62,50,"405070"); e(4,24,60,44,"a0b8d8"); e(12,26,52,36,"d0e0f0")
    for x in (10,22,34,46): e(x,38,x+8,45,"ffd040")
    return im
def critter(k):
    im,d=canvas(); s=math.sin(k*math.pi/2); c=math.cos(k*math.pi/2); y=abs(s)*3; e=lambda a,b,x,f,h:d.ellipse((a*8,(b-y)*8,x*8,(f-y)*8),fill=rgb(h))
    for sgn,h in ((1,"903010"),(-1,"c05018")):
        x=30+sgn*s*12; d.line(sc([(32,46-y),(x,56-y),(x+2,60-max(0,sgn*c)*6)]),fill=rgb(h),width=52); d.ellipse(((x-3)*8,(56-max(0,sgn*c)*6)*8,(x+11)*8,(63-max(0,sgn*c)*6)*8),fill=rgb("402818"))
    e(12,8,52,54,"e07020"); e(15,10,46,42,"ff9830"); e(20,28,50,53,"ffd890"); e(30,14,44,32,"ffffff"); e(42,15,54,31,"ffffff"); e(37,19,44,30,"181828"); e(48,20,54,29,"181828"); e(44,32,56,40,"c03030"); d.polygon(sc([(18,14-y),(14,2-y),(28,9-y)]),fill=rgb("e07020")); d.polygon(sc([(38,9-y),(48,1-y),(48,14-y)]),fill=rgb("e07020")); d.line(sc([(16,34-y),(8-s*5,42-y+s*4)]),fill=rgb("c05018"),width=44); return im
def robot():
    im,d=canvas(); q=lambda a,b,c,f,k,r=2:d.rounded_rectangle((a*8,b*8,c*8,f*8),r*8,fill=rgb(k)); q(18,46,28,62,"404858"); q(36,46,46,62,"404858"); q(14,57,29,63,"282c38"); q(35,57,50,63,"282c38"); q(4,24,14,48,"586478"); q(50,24,60,48,"586478"); q(12,20,52,50,"788498",5); q(16,22,34,46,"a8b4c4",4); q(20,28,44,42,"303848"); q(24,31,40,39,"ff4030"); q(20,4,44,20,"8894a8",4); q(23,8,41,14,"101018"); q(25,9,31,13,"ffd040"); q(33,9,39,13,"ffd040"); d.line(sc([(32,4),(32,0)]),fill=rgb("c0c8d8"),width=16); return im
def crystal(k):
    im,d=canvas(); w=(26,17,5,17)[k]; f=lambda c,*p:d.polygon(sc(p),fill=rgb(c)); f("20a0c0",(32,2),(32+w,22),(32,62),(32-w,22)); f("80f0ff",(32,2),(32-w,22),(32,62)); f("ffffff",(32,2),(32-w*.4,22),(32+w*.4,22)); return im
def flake(): im,d=canvas(); d.ellipse((8*8,8*8,56*8,56*8),fill=rgb("80c0f0")); d.ellipse((14*8,12*8,44*8,42*8),fill=rgb("ffffff")); return im
def spark(): im,d=canvas(); d.ellipse((4*8,4*8,60*8,60*8),fill=rgb("ff8020")); d.ellipse((14*8,14*8,50*8,50*8),fill=rgb("ffd040")); d.ellipse((24*8,24*8,40*8,40*8),fill=rgb("ffffff")); return im
def small(im,n,w=None,h=None): # n large, standing on the middle of the lower edge of its box
    a=im.resize((n,n),Image.BOX if n<64 else Image.LANCZOS); w=w or n; h=h or n; o=Image.new("RGBA",(w,h)); o.paste(a,((w-n)//2,h-n)); return o
SIZES=(32,24,16,12,8,5)
box=lambda n:(n+7)//8*8
def objects():
    """scene: list of (name, pictures). Sizes in a row where one drawing is needed near and far"""
    s=lambda f:[small(f,n,box(n),box(n)) for n in SIZES]
    return [[("SHIP",[small(ship(b),32) for b in (24,12,0,-12,-24)]),("FOE",[small(foe(),n) for n in (8,16,24)]),("UFO",[small(ufo(),n) for n in (8,16,24)]),("FLAKE",[small(flake(),5,8,8)])],
        [("CAR",s(car())),("TREE",s(tree()))],[("CRIT",[small(critter(k),16) for k in range(4)]),("CRYS",[small(crystal(k),11,16,16).crop((4,4,12,16)) for k in range(4)])],[("ROBOT",s(robot())),("SPARK",[small(spark(),7,8,8)])]]
F=[list(map(int,x.split(","))) for x in re.findall(r"^\{([\d,]+)\}",subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),"letters.py")],capture_output=True,text=True).stdout.replace("font[64][12]={{","\n{"),re.M)]
F=[r for r in F if len(r)==12]; assert len(F)==64
def glyph(c): return [F[ord(c)-32][2+y]>>x&1 for y in range(8) for x in range(8)]
SCENES=("FLIGHT","RACE","CROWD","BATTLE")
# ---- pictures behind, 256 points wide (or w, if more) and the same at both sides. Numbers are places in the list of colours: 1 to 4 are the land (they change with the stripes), 14 black, 15 white
COL=[ # sky,..: place: colour, and the land's other four
 ({0:"3058c0",1:"50a040",2:"388030",3:"307028",4:"70b858",5:"80b070",6:"5080e0",7:"80b0f0",8:"b8d8ff",9:"607098",10:"8898b8",11:"4a5880",12:"ffffff",14:"000000",15:"ffffff"},("40882f","2c6c28","265c22","5ca048")),
 ({0:"f09060",1:"60a840",2:"e03030",3:"f0f0f0",4:"606068",5:"98a070",6:"f8b070",7:"ffd890",8:"fff0c0",9:"904868",10:"b06070",11:"703858",12:"585860",14:"000000",15:"ffffff"},("4c9034","f0f0f0","585860","585860")),
 ({0:"203070",1:"3050a0",2:"4070c0",3:"60a0e0",4:"a0d8ff",5:"304890",6:"5068b0",7:"206040",8:"308050",9:"50a860",10:"704828",11:"986438",12:"c08850",14:"000000",15:"ffffff"},None),
 ({0:"202840",1:"30281c",2:"44382a",3:"584a38",4:"6c5c46",5:"a04030",6:"782c22",7:"d06048",8:"3a7048",9:"285034",10:"60a070",11:"4060a0",12:"6888c8",13:"2c4474",14:"000000",15:"ffffff"},None)]
def lines_of(LAND,LH,H):
    ZN=40; return [ZN*(LH+2)/(l+2) for l in range(LH)]
def backs(W,H,LAND,LH,B,floors,wide,w=256,rich=0,few=0):
    """rich: how much detail is drawn on top, 0 to 1 (as many different squares as the console has room for); few: the land has colours 1 to 5 only"""
    R=random.Random(5); out=[]; N=max(256,w)
    def whole(im):
        o=Image.new('P',(N,H))
        for x in range(0,N,w): o.paste(im,(x,0))
        return o
    def img(): im=Image.new("P",(w,H)); return im,ImageDraw.Draw(im)
    def ring(d,x,y,rx,ry,c):
        for o in (-w,0,w): d.ellipse((x+o-rx,y-ry,x+o+rx,y+ry),fill=c)
    def hills(d,base,amp,c,seed,k=(1,2,3,5)):
        r=random.Random(seed); ph=[r.random()*6.28 for _ in k]
        for x in range(w): h=sum(math.sin(x*f*math.tau/w+p)/f**.7 for f,p in zip(k,ph)); d.line((x,base-amp*(1+h*.5),x,H),fill=c)
    Z=lines_of(LAND,LH,H); haze=[l for l in range(LH) if l<2 or Z[l-1]-Z[l]>20]; far=len(haze)
    # FLIGHT
    im,d=img()
    for y,c in ((0,0),(LAND//2,6),(LAND*4//5,7)): d.rectangle((0,y,w,H),fill=c)
    for i in range(9*w//256): x=R.randrange(w); y=R.randrange(6,LAND*3//5); s=4+y//10; [ring(d,x+k*s,y+abs(k)*s//3,s,s*2//3,12 if k<1 else 8) for k in (-2,2,-1,1,0)]
    hills(d,LAND,H//14,9,3); hills(d,LAND,H//24,11,4,(2,3,7)); d.rectangle((0,LAND,w,H),fill=1); d.rectangle((0,LAND,w,LAND+far-1),fill=5)
    for i in range(150*w//256): l=int(far+(LH-far)*(i/(150*w//256))**1.3); s=1+l*W/LH/22; ring(d,R.randrange(w),LAND+l+s*.3,s*R.uniform(.7,2),s*.45,R.choice((2,2,3,4)))
    Q=random.Random(11)
    for i in range(int(420*rich*w/256)): # tufts and stones, small far away
        l=int(far+(LH-far-1)*Q.random()**.8); s=1+l*W/LH/50; x=Q.randrange(w); d.polygon([(x-s,LAND+l+s*.6),(x,LAND+l-s),(x+s,LAND+l+s*.6)],fill=Q.choice((3,4,2,4)))
    out.append(whole(im))
    # RACE
    im,d=img()
    for y,c in ((0,0),(LAND//2,6),(LAND*3//4,7)): d.rectangle((0,y,w,H),fill=c)
    ring(d,w*3//4-2,LAND*2//3,H//12,H//12,8); hills(d,LAND,H//11,10,8); hills(d,LAND,H//20,9,9,(3,4,7)); hills(d,LAND,H//40,11,2,(5,8,11)); d.rectangle((0,LAND,w,H),fill=1); d.rectangle((0,LAND,w,LAND+far-1),fill=5)
    Q=random.Random(12)
    for i in range(int(7*rich*w/256)): x=Q.randrange(w); y=Q.randrange(6,LAND//2); s=3+y//9; [ring(d,x+k*s,y+abs(k)*s//4,s,s//2,8 if k<1 else 7) for k in (-2,2,-1,1,0)]
    for i in range(int(160*rich*w/256)): # bushes and flowers beside the road
        l=int(far+(LH-far-1)*Q.random()**.8); s=1+l*W/LH/36; x=Q.randrange(w); ring(d,x,LAND+l,s*Q.uniform(.8,1.8),s*.5,5); i%4==0 and im.putpixel((x,LAND+l),1 if few else 7)
    im=whole(im)
    for l in range(LH):
        h=wide(l); m=W/2; y=LAND+l; k=h/7
        for x in range(N):
            u=abs((x+.5-m+N/2)%N-N/2)
            if u<h: im.putpixel((x,y),3 if l>=far and u<h/28 else 12 if rich and not few and l>=far and ((h*.42<u<h*.5) or (x*7+y*13+x*y)%int(31/rich)==0) else 4)
            elif u<h+k and l>=far: im.putpixel((x,y),2)
    out.append(im)
    # CROWD
    im,d=img(); d.rectangle((0,0,w,H),fill=0)
    for i in range(40*w//256): im.putpixel((R.randrange(w),R.randrange(B[0])),15)
    ring(d,60,B[0]//2,9,9,4); [ring(d,x+k*9,B[0]*2//3+abs(k)*3,9,5,6) for x in (130*w//256,215*w//256) for k in (-1,1,0)]
    hills(d,B[1]-8,H//9,5,11); d.rectangle((0,B[1],w,H),fill=7)
    for i in range(26*w//256): x=i*10+R.randrange(5); h=R.randrange(14,30); d.polygon([(x-7,B[1]+2),(x,B[1]-h//2),(x+7,B[1]+2)],fill=7) if 8<x<w-8 else 0
    for x in range(0,w,16):
        for y in range(B[1],B[2],16): d.ellipse((x+(y//16%2)*8-3,y+3,x+(y//16%2)*8+5,y+9),fill=8)
    Q=random.Random(13)
    for i in range(int(130*rich*w/256)): # leaves and berries between the floors
        x=Q.randrange(w); y=Q.randrange(B[1]+3,B[2]-4); s=Q.choice((1,2,2,3)); d.polygon([(x-s,y),(x,y-s*2),(x+s,y),(x,y+s)],fill=Q.choice((8,9,8))); i%5==0 and im.putpixel((x,y),12)
    for i in range(int(24*rich*w/256)): x=Q.randrange(6,w-6); y=B[0]+Q.randrange(4,max(5,B[1]-B[0]-10)); d.line((x-2,y+2,x,y,x+2,y+2),fill=6)
    for f in floors:
        d.rectangle((0,f+1,w,f+8),fill=10); d.rectangle((0,f+1,w,f+3),fill=9)
        for x in range(0,w,8): im.putpixel((x+f%5,f+4),9); d.rectangle((x+2+x//8%3,f+6,x+4+x//8%3,f+7),fill=11)
    d.rectangle((0,B[2],w,H),fill=2)
    for y in range(B[2],H-8):
        for x in range(w): v=math.sin(x*math.tau/32+y*.9)+math.sin(x*math.tau/64-y*.5); im.putpixel((x,y),4 if y==B[2] or v>1.6 else 3 if v>.7 else 1 if v<-1 else 2)
    out.append(whole(im)); return out,far
def walltiles():
    """sky, 4 floors, then 6 walls of 16 squares: whole (2), upper edge 1 to 7 points, lower edge 1 to 7 points"""
    T=[[0]*64]
    for k in range(4): T.append([1+k if (x*3+y*5+x*y)%11 else 1+max(0,k-1) for y in range(8) for x in range(8)])
    for kind in range(3):
        for side in range(2):
            hi,mid,lo=((7,5,6),(10,8,9),(12,11,13))[kind]; a,b=(hi,mid) if side==0 else (mid,lo)
            full=[[lo if side==0 and (y==7 or x==(0 if q else 4)) else (14 if y==7 or x==(0 if q else 4) else a if y==0 or (x*5+y*11+x*y+q*3)%13==0 else lo if (x*3+y*7+x*y+q)%17==0 else b) for y in range(8) for x in range(8)] for q in range(2)]
            T+=full
            T+=[[(full[0][y*8+x] if y>=8-n else 0) for y in range(8) for x in range(8)] for n in range(1,8)]
            T+=[[(full[0][y*8+x] if y<n else 1) for y in range(8) for x in range(8)] for n in range(1,8)]
    return T
def dots(im): return list(getattr(im,"get_flattened_data",None)() if hasattr(im,"get_flattened_data") else im.getdata())
