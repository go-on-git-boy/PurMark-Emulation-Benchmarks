# gen.py > data.s : the tables and the pictures. Own drawings, made by the lines below
import math,random,re
from PIL import Image,ImageDraw
out={"LOW":[],"RODATA":[]}
def blob(name,b,where="RODATA",al=0): out[where].append((f"\t.align {al}\n" if al else "")+f"\t.export _{name}\n_{name}:"+"".join("\n\t.byte "+",".join(str(v&255) for v in b[i:i+32]) for i in range(0,len(b),32)))
# ---- numbers
blob("sine",[round(127*math.sin(i*math.pi/128)) for i in range(256)],"LOW",256)
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000200000001","1000000000000001","1000000200000001","1111111111111111"]
blob("maze",[int(c) for r in MZ for c in r],"LOW",256)
H=lambda d:min(80,max(2,round(80*140/max(d,1))))
blob("near",[H(i*4+2) for i in range(256)],"LOW",256); blob("far",[H(i*16+8) for i in range(256)],"LOW",256)
ray=[min(65535 if i==0 else round(256/abs(math.sin(i*math.pi/512))),0x7000) for i in range(256)]
blob("ray_lo",[v&255 for v in ray],"LOW",256); blob("ray_hi",[v>>8 for v in ray],"LOW",256)
sq=[i*i//4 for i in range(512)]; blob("sq_l",[v&255 for v in sq],"LOW",256); blob("sq_h",[v>>8 for v in sq],"LOW",256)
blob("fish",[min(255,round(256*math.cos((x-16)*4*math.pi/512))) for x in range(32)])
adr=[0x2000+(y&7)*0x400+((y>>3)&7)*0x80+(y>>6)*0x28 for y in range(192)]
blob("adr_l",[a&255 for a in adr],al=256); blob("adr_h",[a>>8 for a in adr],al=256)
# places 0 to 255 begin 12 points from the left
blob("col7",[(x+12)//7 for x in range(256)],al=256); blob("bit7",[1<<(x+12)%7 for x in range(256)],al=256)
# ---- FLIGHT: the 7 corners of a ship in 64 directions
SX=[-20,20,0,0,-8,8,0]; SY=[2,2,-12,5,-3,-3,-3]
blob("ship",[v for a in range(64) for x,y in zip(SX,SY) for c,d in ((math.cos(a*math.pi/32),math.sin(a*math.pi/32)),) for v in (round(x*c-y*d),round(x*d+y*c))])
# ---- RACE: how wide the road is, how many bytes of edge, which stripe
blob("race_w",[round((y+5)*.62) for y in range(96)]); blob("race_k",[0 if y<34 else 1 if y<76 else 2 for y in range(96)]); blob("race_z",[int(2600/(y+6))&255 for y in range(96)])
# ---- pictures: 7 points a byte, lowest bit on the left. Two values for each: what stays of the ground, what comes
def pic(im,w,h,sh=0,m7=True):
    a=im.resize((im.width*h//im.height if False else (w*7-(7 if sh or m7 is None else 0)),h),Image.BOX).convert("RGBA"); o=[]
    for y in range(h):
        k=[1]*(w*7); c=[0]*(w*7)
        for x in range(a.width):
            p=a.getpixel((x,y))
            if p[3]>=110: k[x+sh]=0; c[x+sh]=1 if sum(p[:3])>380 or (sum(p[:3])>150 and (x+y)&1) else 0
        for b in range(w): o+=[sum(k[b*7+i]<<i for i in range(7)),sum(c[b*7+i]<<i for i in range(7))]
    return o
K=(0,0,0); W=(255,255,255); G=(90,90,90)
def cv(w,h): im=Image.new("RGBA",(w,h)); return im,ImageDraw.Draw(im)
def car():
    im,d=cv(384,320); q=lambda a,b,c,f,k:d.rectangle((a,b,c,f),fill=k); q(20,220,100,318,K); q(284,220,364,318,K); d.polygon([(60,140),(110,20),(274,20),(324,140)],fill=W); d.polygon([(110,124),(140,50),(244,50),(274,124)],fill=K); q(10,130,374,270,W); q(40,165,110,210,K); q(274,165,344,210,K); q(140,175,244,225,G); return im
def tree():
    im,d=cv(384,384); d.rectangle((166,250,218,383),fill=W)
    for x,y,r in ((192,120,118),(100,200,90),(284,200,90)): d.ellipse((x-r,y-r,x+r,y+r),fill=G)
    for x,y,r in ((150,90,30),(250,160,34),(110,210,24)): d.ellipse((x-r,y-r,x+r,y+r),fill=K)
    return im
CZ=((8,34),(5,22),(3,13),(2,8),(1,4)); TZ=((6,44),(4,30),(3,20),(2,12),(1,6))
for n,f,z in (("cars",car,CZ),("trees",tree,TZ)): blob(n,sum((pic(f(),w,h) for w,h in z),[]))
def man(step):
    im,d=cv(224,256); d.ellipse((30,6,194,150),fill=W); a=(0,40,0,-40)[step]
    for x in (74,122): d.rectangle((x+16,50,x+36,90),fill=K)
    d.rectangle((60,140,164,196),fill=W); d.polygon([(70,190),(106,190),(92+a,252),(56+a,252)],fill=W); d.polygon([(118,190),(154,190),(168-a,252),(132-a,252)],fill=W); d.rectangle((8,136-a//2,50,164-a//2),fill=W); d.rectangle((174,136+a//2,216,164+a//2),fill=W); return im
def shifted(im,h,sh):
    a=im.resize((14,h),Image.BOX).convert("RGBA"); o=[]
    for y in range(h):
        v=0
        for x in range(14):
            p=a.getpixel((x,y))
            if p[3]>=110 and sum(p[:3])>380: v|=1<<(x+sh)
        o+=[v>>(7*b)&127 for b in range(3)]
    return o
blob("men",sum((shifted(man(s),16,sh) for s in range(4) for sh in range(7)),[]),al=256)
# ---- BATTLE: strips of 7 points by 16; nothing: 0, black: 128
RB=["......####......","....########....","....#..##..#....","....########....","......oooo......","..############..",".##############.","##.####oo####.##","##.###oooo###.##","##.####oo####.##","##..########..##","....##oooo##....","....###oo###....","....###..###....","...####..####...","...####..####..."]
SH=["".join("#" if d<26 else "o" if d<60 and (x+y)&1 else "." for x in range(16) for d in [(x-7.5)**2+(y-7.5)**2]) for y in range(16)]
def strips(art,w):
    o=[]
    for s in range(w):
        for y in range(16):
            q=[art[y][(s*7+k)*16//(w*7)] for k in range(7)]; v=sum((c=="#")<<k for k,c in enumerate(q)); o.append(0 if q==["."]*7 else v|128 if v==0 else v)
    return o
blob("robot",sum((strips(RB,w) for w in (1,2,4)),[])); blob("shot",sum((strips(SH,w) for w in (1,2)),[]))
blob("colx",[max(0,min(255,(v*2)//7)) for v in range(210)]) # pair of points + 35 -> column + 10
# ---- how long the loudspeaker rests between two clicks, for the notes
n=lambda k:round((1020484/(2*220*2**(k/12))-14)/5)
blob("tune",[n(k) for k in (12,15,19,24,17,21,24,29,16,19,24,28,14,19,23,26,12,19,24,27,17,24,29,33,20,23,28,32,12,15,19,24)])
# ---- letters
L={}; exec(open("letters.py").read().split("\nout")[0].split("import")[0] if "import" in open("letters.py").read() else open("letters.py").read()) if False else None
src=open("letters.py").read(); L={m.group(1) or m.group(2):m.group(3) for m in re.finditer(r"(?:'(.)'|\"(.)\"):\"([0-9A-F ]+)\"",src)}
f=[]
for c in range(32,96):
    v=[int(x,16) for x in L[chr(c)].split()] if chr(c) in L else [0]*7
    f+=[sum(((x>>(4-i))&1)<<(i+1) for i in range(5)) for x in v]+[0]
blob("font",f)
print("; made by gen.py")
for s in out: print(f'\t.segment "{s}"\n'+"\n".join(out[s]))
