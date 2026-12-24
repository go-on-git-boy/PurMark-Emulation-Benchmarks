# gen.py > data.s : the tables, the pictures and the tune. Own drawings, made by the lines below
import math,random
from PIL import Image,ImageDraw
R=random.Random(16); low=[]; main=[]
def blob(name,b,where=None): (main if where is None else where).append(f"\t.export _{name}\n_{name}:"+"".join("\n\t.byte "+",".join(str(v&255) for v in b[i:i+32]) for i in range(0,len(b),32)))
# ---- numbers, in the memory below the program
sq=[i*i//4 for i in range(512)]
blob("sq_l",[v&255 for v in sq],low); blob("sq_h",[v>>8 for v in sq],low)
blob("sine",[round(127*math.sin(i*math.pi/128)) for i in range(256)],low)
blob("mask",[(0 if b&0xAA else 0xAA)|(0 if b&0x55 else 0x55) for b in range(256)],low)
H=lambda d:min(80,max(2,round(80*140/max(d,1))))
blob("near",[H(i*4+2) for i in range(256)],low); blob("far",[H(i*16+8) for i in range(256)],low)
ray=[min(65535 if i==0 else round(256/abs(math.sin(i*math.pi/512))),0x7000) for i in range(256)]
blob("ray_lo",[v&255 for v in ray],low); blob("ray_hi",[v>>8 for v in ray])
assert sum(x.count(",")+x.count(".byte") for x in low)<=0x900,hex(sum(x.count(",")+x.count(".byte") for x in low))
blob("fish",[min(255,round(256*math.cos((x-16)*4*math.pi/512))) for x in range(32)])
# ---- RACE: for each of 112 lines: how many bytes of grass, where the road begins, which stripe
g=[];c=[];b=[]
for y in range(112):
    z=112/(y+4); h=(y+4)*.30; k=max(.8,(y+4)*.045)
    g.append(max(0,min(31,round((64-h-k)/2)))); c.append(max(g[-1]+(1 if y>5 else 0),min(31,round((64-h)/2)))); b.append(int(z*5.2+.5)&3)
blob("r_g",g); blob("r_c",c); blob("r_b",b)
def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
PAL={13:(255,0,0),14:(0,0,255),2:(0,0,0),1:(255,255,255),3:(255,255,0),15:(0,180,0)}
def sprite(im,w,h):
    """bytes of two points, 0 where nothing is"""
    a=im.resize((w*2,h),Image.BOX).convert("RGBA"); o=[]
    for y in range(h):
        for x in range(w):
            v=0
            for i in (0,1):
                p=a.getpixel((x*2+i,y))
                if p[3]<110: continue
                k=min(PAL,key=lambda k:sum((m-n)**2 for m,n in zip(PAL[k],p[:3])))
                for j in range(4): v|=(k>>j&1)<<(j*2+1-i)
            o.append(v)
    return o
def canvas(): im=Image.new("RGBA",(384,320)); return im,ImageDraw.Draw(im)
def car():
    im,d=canvas(); q=lambda a,b,c,f,k:d.rectangle((a,b,c,f),fill=k); K=(0,0,0); q(20,240,90,318,K); q(294,240,364,318,K)
    d.polygon([(70,130),(110,20),(274,20),(314,130)],fill=(255,0,0)); d.polygon([(100,120),(128,46),(256,46),(284,120)],fill=(0,0,255)); q(10,130,374,280,(255,0,0)); q(40,160,110,205,(255,255,0)); q(274,160,344,205,(255,255,0)); q(140,170,244,215,(255,255,255)); q(10,250,374,280,K); return im
def tree():
    im,d=canvas(); d.rectangle((166,210,218,319),fill=(0,0,0))
    for x,y,r,k in ((192,100,98,(0,180,0)),(110,160,72,(0,180,0)),(274,160,72,(0,180,0)),(230,200,50,(0,0,0)),(150,190,40,(0,0,0)),(170,70,34,(255,255,0)),(100,140,24,(255,255,0)),(260,120,22,(255,255,0))): d.ellipse((x-r,y-r,x+r,y+r),fill=k)
    return im
SZ=((11,20),(8,15),(6,11),(4,8),(3,6),(2,4)); TZ=((9,30),(7,23),(5,17),(4,12),(3,8),(2,5))
blob("cars",sum((sprite(car(),w,h) for w,h in SZ),[])); blob("trees",sum((sprite(tree(),w,h) for w,h in TZ),[]))
# ---- CROWD: figures of 8 by 9 squares, 4 steps, each also half a sign to the right: 5 by 3 signs
MAN=[["..XXX...","..X.XX..","..XXX...",".XXXXX..","X.XXX.X.","..XXX...",".XX.XX..","XX...XX.","X.....X."],["..XXX...","..X.XX..","..XXX...","..XXXX..",".XXXX.X.","..XXX...","..XXX...",".XX.X...",".X..XX.."],
["..XXX...","..X.XX..","..XXX...","..XXX...","..XXXX..","..XXX...","...XX...","...XX...","..XXX..."],["..XXX...","..X.XX..","..XXX...",".XXXXX..","X.XXXX..","..XXX...",".XXXX...","XX..X...","....XX.."]]
o=[]
for m in MAN:
    for s in (0,1):
        for r in range(3):
            for x in range(5):
                v=0x20
                for i,w in enumerate((1,2,4,8,16,64)):
                    X=x*2+(i&1)-s; Y=r*3+i//2
                    if 0<=X<8 and m[Y][X]=="X": v|=w
                o.append(v)
blob("shapes",o)
# ---- BATTLE: a maze of 16 by 16; a robot of 8 strips of 16 signs, one shot
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000200000001","1000000000000001","1000000200000001","1111111111111111"]
blob("maze",[int(c) for r in MZ for c in r])
RB=["......####......","....########....","....#rr##rr#....","....########....","......yyyy......","..############..",".##############.","##.####yy####.##","##.###yyyy###.##","##.####yy####.##","rr..########..rr","....##yyyy##....","....###..###....","....###..###....","...####..####...","...rrrr..rrrr..."]
def strips(art,w): # w strips of 4 points out of 16 by 16; nothing at all: 0, just black: 1
    out=[]
    for s in range(w):
        for y in range(16):
            q=[art[y][(s*4+k)*4//w+(1 if w<4 else 0)] for k in range(4)]; v=[".yr#".index(c) for c in q]
            b=sum((c&1)<<3-k|(c>>1)<<7-k for k,c in enumerate(v)); out.append(b)
    return out
blob("robot",sum((strips(RB,w) for w in (1,2,4)),[]))
SH=["".join("#" if d<20 else "y" if d<44 else "r" if d<68 else "." for x in range(16) for d in [(x-7.5)**2+(y-7.5)**2]) for y in range(16)]
blob("shot",sum((strips(SH,w) for w in (1,2)),[]))
# ---- letters for the names of the scenes, 7 lines of 5
L={'F':"1F 10 10 1E 10 10 10",'L':"10 10 10 10 10 10 1F",'I':"E 4 4 4 4 4 E",'G':"F 10 10 13 11 11 F",'H':"11 11 11 1F 11 11 11",'T':"1F 4 4 4 4 4 4",'R':"1E 11 11 1E 14 12 11",'A':"4 A 11 11 1F 11 11",'C':"F 10 10 10 10 10 F",'E':"1F 10 10 1E 10 10 1F",'B':"1E 11 11 1E 11 11 1E"}
def word(t): return sum(([0]+[int(v,16)*4|int(v,16)*2 for v in L[c].split()] for c in t),[])+[0]*(8*(6-len(t)))
blob("names",word("FLIGHT")+word("RACE")+word("")+word("BATTLE"))
# ---- the tune, for the sound chip: 4 bits and 6 bits
TUNE=[0,7,12,7,15,12,7,3, -4,3,8,3,12,8,3,0, -2,5,10,5,14,10,5,2, -5,2,7,2,11,7,2,-1]; BASS=[-12,-12,-16,-16,-14,-14,-17,-17]
def note(n): d=min(1023,round(125000/(261.6*2**(n/12)))); return [d&15,d>>4]
blob("tune",sum(map(note,TUNE),[])); blob("bass",sum((note(n) for n in BASS),[]))
print("; made by gen.py\n\t.segment \"TABLES\"\n"+"\n".join(low)+"\n\t.segment \"RODATA\"\n"+"\n".join(main))
