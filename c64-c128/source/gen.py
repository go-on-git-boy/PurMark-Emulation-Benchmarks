# gen.py > data.s : the tables, the pictures and the tune. Own drawings, made by the lines below
import math,random
from PIL import Image,ImageDraw
R=random.Random(64); out={"HIGH":[],"SPRITES":[]}
def blob(name,b,where="HIGH",al=0): out[where].append((f"\t.align {al}\n" if al else "")+f"\t.export _{name}\n_{name}:"+"".join("\n\t.byte "+",".join(str(v&255) for v in b[i:i+32]) for i in range(0,len(b),32)))
# ---- numbers
blob("sine",[round(127*math.sin(i*math.pi/128)) for i in range(256)],al=256)
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000200000001","1000000000000001","1000000200000001","1111111111111111"]
blob("maze",[int(c) for r in MZ for c in r],al=256)
H=lambda d:min(80,max(2,round(80*140/max(d,1))))
blob("near",[H(i*4+2) for i in range(256)],al=256); blob("far",[H(i*16+8) for i in range(256)],al=256)
ray=[min(65535 if i==0 else round(256/abs(math.sin(i*math.pi/512))),0x7000) for i in range(256)]
blob("ray_lo",[v&255 for v in ray],al=256); blob("ray_hi",[v>>8 for v in ray],al=256)
blob("fish",[min(255,round(256*math.cos((x-16)*4*math.pi/512))) for x in range(32)])
# ---- FLIGHT: the 7 corners of a ship in 64 directions, across and down
SX=[-20,20,0,0,-8,8,0]; SY=[2,2,-12,5,-3,-3,-3]
blob("ship",[v for a in range(64) for x,y in zip(SX,SY) for c,d in ((math.cos(a*math.pi/32),math.sin(a*math.pi/32)),) for v in (round(x*c-y*d),round(x*d+y*c))])
# ---- the tune: SID frequencies for PAL
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-24,-24,-28,-28,-26,-26,-29,-29]
def note(n): return round(261.6*2**(n/12)*16777216/985248)
for k,l in (("tune",TUNE),("bass",BASS)): f=[note(n) for n in l]; blob(k+"_l",[v&255 for v in f]); blob(k+"_h",[v>>8 for v in f])
# ---- letters, 8 by 8, 5 wide
L={'F':"1F 10 10 1E 10 10 10",'L':"10 10 10 10 10 10 1F",'I':"E 4 4 4 4 4 E",'G':"F 10 10 13 11 11 F",'H':"11 11 11 1F 11 11 11",'T':"1F 4 4 4 4 4 4",'R':"1E 11 11 1E 14 12 11",'A':"4 A 11 11 1F 11 11",'C':"F 10 10 10 10 10 F",'E':"1F 10 10 1E 10 10 1F",'B':"1E 11 11 1E 11 11 1E",'O':"E 11 11 11 11 11 E",'W':"11 11 11 15 15 1B 11",'D':"1E 11 11 11 11 11 1E"}
# ---- sprites: 64 bytes each
SP={}
def spr(name,b): SP[name]=len(SP); b=list(b)+[0]*(64-len(b)); assert len(b)==64; blob("s_"+name,b,"SPRITES")
def hires(im): im=im.convert("1"); return [sum((1 if im.getpixel((x*8+i,y)) else 0)<<(7-i) for i in range(8)) for y in range(21) for x in range(3)]
def multi(im,own):
    """12 by 21 points out of a picture drawn at 16 times that: black, white and the sprite's own colour"""
    a=im.resize((12,21),Image.BOX).convert("RGBA"); o=[]
    for y in range(21):
        for x in range(3):
            v=0
            for i in range(4):
                p=a.getpixel((x*4+i,y)); c=0
                if p[3]>=120: c=min(((1,(0,0,0)),(3,(255,255,255)),(2,own)),key=lambda t:sum((m-n)**2 for m,n in zip(t[1],p[:3])))[0]
                v|=c<<(6-2*i)
            o.append(v)
    return o
def cv(): im=Image.new("RGBA",(384,336)); return im,ImageDraw.Draw(im)   # 32 by 16 for each point, on the screen 2 by 1
def scaled(im,f):
    w,h=round(384*f),round(336*f); o=Image.new("RGBA",(384,336)); s=im.resize((w,h),Image.LANCZOS); o.paste(s,((384-w)//2,336-h)); return o
for n in ("FLIGHT","RACE","CROWD","BATTLE"):
    for part in (0,1):
        b=[0]*63
        for i,c in enumerate(n[part*3:part*3+3]):
            for y,v in enumerate(L[c].split()): b[y*3+i]=int(v,16)<<2
        spr(f"{n.lower()}{part}",b)
for i in range(3): spr(f"bar{i}",[255]*3+([1 if False else 0]*3)*0+[(128 if i==0 and x==0 else 1 if i==2 and x==2 else 0) for y in range(4) for x in range(3)]+[255]*3)
BL=(60,90,255); K=(0,0,0); W=(255,255,255)
def man(step,face):
    im,d=cv(); c=(200,40,40); d.ellipse((70,10,314,190),fill=c); d.ellipse((110,60,190,120),fill=W); d.ellipse((210,60,290,120),fill=W); dx=28 if face else -8
    d.rectangle((130+dx,75,160+dx,110),fill=K); d.rectangle((225+dx,75,255+dx,110),fill=K); d.rectangle((130,145,260,160),fill=K); a=(0,60,0,-60)[step]
    d.rectangle((100,180,284,250),fill=c); d.polygon([(130,240),(190,240),(170+a,320),(110+a,320)],fill=K); d.polygon([(200,240),(260,240),(270-a,320),(210-a,320)],fill=K); d.rectangle((20,180-a//2,90,215-a//2),fill=c); d.rectangle((294,180+a//2,364,215+a//2),fill=c); return multi(im,c)
for f in (0,1):
    for s in range(4): spr(f"man{f}{s}",man(s,f))
G=(0,160,0)
def car():
    im,d=cv(); q=lambda a,b,c,f,k:d.rectangle((a,b,c,f),fill=k); c=(200,40,40); q(10,230,90,334,K); q(294,230,374,334,K); d.polygon([(70,150),(120,40),(264,40),(314,150)],fill=c); d.polygon([(110,140),(140,64),(244,64),(274,140)],fill=K); q(10,140,374,280,c); q(30,170,100,215,W); q(284,170,354,215,W); q(140,180,244,220,K); q(10,262,374,290,K); return im,c
def tree():
    im,d=cv(); d.rectangle((160,220,224,335),fill=K)
    for x,y,r in ((192,90,90),(100,160,80),(284,160,80),(192,190,80)): d.ellipse((x-r,y-r,x+r,y+r),fill=G)
    for x,y,r in ((230,210,40),(140,200,36),(270,150,26),(120,120,20)): d.ellipse((x-r,y-r,x+r,y+r),fill=K)
    return im,G
for n,f in (("car",car),("tree",tree)):
    im,c=f()
    for i,s in enumerate((1,.62,.38)): spr(f"{n}{i}",multi(scaled(im,s),c))
def robot():
    im,d=cv(); c=(120,120,160); q=lambda a,b,e,f,k:d.rectangle((a,b,e,f),fill=k); q(110,0,274,96,c); q(130,30,180,64,W); q(204,30,254,64,W); q(170,96,214,112,K); q(60,112,324,224,c); q(140,130,244,190,K); q(170,140,214,176,W); q(0,112,50,230,c); q(334,112,384,230,c); q(90,224,160,320,c); q(224,224,294,320,c); q(60,310,170,335,K); q(214,310,324,335,K); return im,c
im,c=robot()
for i,s in enumerate((1,.6)): spr(f"robot{i}",multi(scaled(im,s),c))
def ball(r,r2):
    im,d=cv(); c=(230,140,0); d.ellipse((192-r*1.0,168-r*.5*1.75,192+r,168+r*.5*1.75),fill=c); d.ellipse((192-r2,168-r2*.875,192+r2,168+r2*.875),fill=W); return multi(im,c)
spr("shot0",ball(150,80)); spr("shot1",ball(80,40)); spr("blast",[R.choice((0,0x28,0xAA,0xBE,0x82,0xEB))&(0xFF if 4<i//3<17 else 0x3C) for i in range(63)])
im=Image.new("1",(24,21)); d=ImageDraw.Draw(im); [d.ellipse(e,fill=1) for e in ((0,8,11,17),(6,3,17,16),(13,7,23,17))]; spr("cloud",hires(im))
im=Image.new("1",(24,21)); d=ImageDraw.Draw(im); d.ellipse((2,0,21,19),fill=1); spr("sun",hires(im))
def gem(w):
    im,d=cv(); c=(60,200,255); d.polygon([(192,20),(192+w,168),(192,316),(192-w,168)],fill=c); d.polygon([(192,20),(192-w,168),(192-w//3,150)],fill=W); return multi(im,c)
spr("gem0",gem(150)); spr("gem1",gem(70)); assert len(SP)<=48,len(SP)
out["SPRITES"].append("\n".join(f"\t.export _N_{n} : absolute\n_N_{n} = {i}" for n,i in SP.items()))
# ---- signs of 4 by 8 double points, made from big pictures: values 0 to 3
class Set:
    def __init__(s): s.k={}; s.l=[]
    def add(s,b):
        b=tuple(b)
        if b not in s.k: s.k[b]=len(s.l); s.l.append(b)
        return s.k[b]
def cut(pic,w,h,cs): return [[cs.add(sum(pic[r*8+y][c*4+i]<<(6-2*i) for i in range(4)) for y in range(8)) for c in range(w)] for r in range(h)]
def flat(s): return [v for b in s.l for v in b]
# RACE: the sky with hills (7 rows, 72 wide, comes round after 32), the road (12 rows, 72 wide, its middle at 36). 0: grass or sky, 1: road, 2: lines and edge, 3: the hills
cs=Set(); cs.add([0]*8)
def ridge(period,base,amps,seed): r=random.Random(seed); ph=[r.random()*7 for _ in amps]; return lambda x:base+sum(a*math.sin(2*math.pi*(i+1)*x/period+ph[i]) for i,a in enumerate(amps))
h1=ridge(128,20,(9,5,4,2,2),3); h2=ridge(128,40,(4,5,3,2),5)
hill=[[3 if y>=h2(x) else 2 if y>=h1(x) and not(y<h1(x)+5) else 1 if y>=h1(x) else 0 for x in range(288)] for y in range(56)]
hm=cut(hill,72,7,cs)
road=[]
for y in range(96):
    w=(y+3)*.62; e=max(.7,(y+3)*.07); m=max(.4,(y+3)*.02); row=[]
    for x in range(288):
        a=abs(x+.5-144); row.append(2 if a<m else 1 if a<w-e else 2 if a<w else 0)
    road.append(row)
rm=cut(road,72,12,cs); assert len(cs.l)<=256,len(cs.l)
blob("race_n",[len(cs.l)&255]); blob("race_set",flat(cs)); blob("race_hill",sum(hm,[])); blob("race_road",sum(rm,[]))
print_n=len(cs.l)
# far lines go by quicker: which stripe
blob("race_z",[int(2600/(y+6))&255 for y in range(96)])
# CROWD: hills (6 rows) and ground with blocks (13 rows), 104 wide, comes round after 64
cs=Set(); cs.add([0]*8); h=ridge(256,16,(8,6,4,3,2,1),8)
hl=[[1 if y>=h(x)+7 else 2 if y>=h(x) else 0 for x in range(416)] for y in range(48)]
hm=cut(hl,104,6,cs); g=[[0]*416 for _ in range(104)]
def block(x,y,w):
    for j in range(8):
        for i in range(w*4):
            for o in (0,256):
                if x*4+i+o<416: g[y*8+j][x*4+i+o]=2 if j==0 else 1 if (j==7 or (i+(j//4)*4)%8==7 or j==3) else 3
for x,y,w in ((2,3,9),(18,4,8),(33,3,10),(50,4,9),(8,8,7),(24,7,9),(40,8,8),(55,7,7)): block(x,y,w)
for x in range(64): block(x,11,1)
for x in range(416):
    for y in range(96,104): g[y][x]=(1 if (x*7+y*5)%11<3 else 3)
gm=cut(g,104,13,cs); assert len(cs.l)<=128,len(cs.l)
blob("crowd_set",flat(cs)); blob("crowd_hill",sum(hm,[])); blob("crowd_map",sum(gm,[])); blob("crowd_n",[len(cs.l)])
import sys; print("; made by gen.py")
for s in out: print(f'\t.segment "{s}"\n'+"\n".join(out[s]))
print("signs",print_n,len(cs.l),"sprites",len(SP),"high",sum(x.count(",")+x.count(".byte") for x in out["HIGH"]),file=sys.stderr)
