# gen.py : writes the tables (*.inc) of all parts
import math,os
from art import *
W=lambda f,s: open(f,'w').write(s)
W("fixed.inc","")
sine=lambda n,a,m=0:[round(m+a*math.sin(i*2*math.pi/n)) for i in range(n)]
# ---- FLIGHT: rows 91 to 34 are the sky, 33 to 0 the land
def rows(*p): return up(sum(([c]*n for c,n in p),[]))
mix=lambda a,b,n:[(a if i%2 else b,1) for i in range(n)]
SKY=rows((0x60,11),(0x50,19),(0x40,12),(0x42,9),(0x44,7)); assert len(SKY)==58
B0,B1=91-39,91-53          # the board with the eye
brd=[0x4C if B1<=y<=B0 else SKY[y-34] for y in range(34,92)]
def lens(shut): # the ball is the white of the eye. Where nothing is to be seen it has the colour around it
    m=(B0+B1)//2; h=1 if shut else 2
    return [0x0E if abs(y-m)<=h-(not shut)*0 and B1<=y<=B0 else brd[y-34] for y in range(34,92)],[(0 if shut else 0xC4) if abs(y-m)<=(0 if shut else 1) else brd[y-34] for y in range(34,92)]
W("flight_a.inc",tab("skyt",SKY)); W("flight_b.inc",tab("brd",brd))
import conv
FL=conv.flight()
# the loudspeakers stand where they stand in the Dreamcast version (its rule for places and sizes), drawn as clean boxes with two cones
def hsh(x,y): h=(x*374761393+y*668265263)&0xffffffff; h=((h^(h>>13))*1274126177)&0xffffffff; return ((h^(h>>16))&0xffff)/65536
def hill(x,w): return 2.6*math.sin(x*.0143+.159)*math.cos(w*.0127)+1.2*math.sin(x*.0334)*math.cos(w*.0207)+1.2*math.cos(x*.0334)*math.sin(w*.0207)
def amps(T):
    g=[[0]*20 for y in range(34)]; tr=T*4; cx=3+3*math.sin(T*.05); yaw=-.03-math.sin(T*.05)*.014; L=[]
    for j in range(17):
        for i in range(13):
            k=j+int(tr/6); x=(i-6)*8.5+(hsh(i,k)-.5)*7; wz=k*6+hsh(i+30,k)*4-10; z=wz-tr
            if abs(x)<6 and z<22: continue
            s=3+hsh(i+60,k)*2.6; d=z+17; bow=(14-z)*.42 if z<14 and abs(x)<14 else 0
            if d<7: continue
            X=320+370*((x-cx)/d-yaw); Y=240-370*((hill(x,wz)-.3-bow-7)/d+.032); L.append((d,X,Y,370*s/d,s*(.85+hsh(i+7,k)*.5)*370/d))
    for d,X,Y,w,h in sorted(L,reverse=True):
        w=3 if w<62 else 5; h=int(round(h/5)); h=min(max(h,w*2+2),w*3); x0=int(round(X/16-w/2)); y1=int(round(Y/5))-62       # the left half; the chip shows it again on the right, turned round
        if x0>=20 or y1<8: continue
        for y in range(y1-h,y1+2):
            for x in range(x0-1,x0+w+1):
                if 0<=y<34 and 0<=x<20:
                    u,v=x-x0,y-(y1-h); on=0<=u<w and v<h
                    if on and w>2:
                        t=(v+.5)/h; e=min(u,w-1-u)                    # how far from the edge
                        if .12<t<.32 and u in ((w-1)//2,w//2): on=0
                        if .44<t<.9 and e>=1 and not (w>4 and e==1 and not .54<t<.8): on=0
                        if w>4 and .6<t<.74 and u in ((w-1)//2,w//2): on=1
                    g[y][x]=int(on)
    return g
LP=[]
for k in range(79):
    LP.append([pfbits(r) for r in amps((8*k+4)/60)])
def flight_bank(k):
    f=FL[min(k,78)]; l,i=lens(k%11==4); o=""
    p=LP[min(k,78)]
    o+='\t.segment "G"\n'+tab("pfo",up([v[0] for v in p]))+tab("pfa",up([v[1] for v in p]))+tab("pfb",up([v[2] for v in p]))
    o+='\t.segment "P3"\n'+tab("c1",f["c1"])+tab("h1",[conv.hmn(v) for v in f["h1"]])+tab("gre",i)
    o+='\t.segment "P4"\n'+tab("c0",f["c0"])+tab("h0",[conv.hmn(v) for v in f["h0"]])+tab("len",l)
    o+='\t.code\nhere:\n'+tab("shape",sum((list(f[n]) for n in ("g0a","g1a","g0b","g1b")),[]))+f"FX0={f['x0']}\nFX1={f['x1']}\n"
    return o
W("flight_x.inc",tab("fx0",[f["x0"]+40 for f in FL])+tab("fx1",[f["x1"]+40 for f in FL]))

# ---- RACE: rows 92 to 61 sky with eye and finish line, 57 to 0 the road
SH=-10                      # the road goes to the middle: the playfield is the same left and right
EX,AX=77+SH-6,86+SH+4
import numpy as np
C0,C1=conv.load("car0"),conv.load("car1")
def box(a):
    m=a[...,3]>90; xs=np.where(m.any(0))[0]; ys=np.where(m.any(1))[0]; return xs[0],xs[-1]+1,95-ys[-1],95-ys[0]
def big(a): # the row where the lowest car of the left stack begins: there the rows get wide
    m=(a[...,3]>90).sum(1)[::-1]; x0,x1,lo,hi=box(a); lim=.72*(x1-x0)
    y=lo+3
    while m[y]>lim or y<lo+8: y+=1
    return y-1
def lowx(a):
    m=a[...,3]>90; b=big(a); x0,x1,lo,hi=box(a); xs=np.where(m[95-b:95-lo+1].any(0))[0]; return (xs[0]+xs[-1]+1)/2
PAINT=[(0x3A,0x38,0x34),(0x2E,0x2C,0x28),(0xB8,0xB6,0xB4),(0x3A,0x38,0x34)]    # light, body, shade: orange, yellow, green, orange
def draw_car(n,w,h,p,g,c,lo): # a car from behind, w of 8 points wide, h rows high, its lowest row is lo: wheels, bumper, body, open back, window
    bar=lambda w: ((1<<w)-1)<<((8-w)//2)
    wh=max(1,round(h*.14)); bu=max(1,round(h*.13)); bo=max(1,round(h*.33)); ba=max(1,round(h*.2)); wi=h-wh-bu-bo-ba
    rowsl=[(bar(w)&~bar(max(2,w-4)),0x02)]*wh+[(bar(w),0x0C)]*bu+[(bar(w),p[1])]*bo+[(bar(w),p[2])]*(ba-1)+[(bar(w),p[0])]+[(bar(max(2,w-2)),p[1] if i==wi-1 else 0x02 if n else p[2]) for i in range(wi)]
    for i,(v,q) in enumerate(rowsl):
        if 0<=lo+i<58: g[lo+i]=v; c[lo+i]=q
def stack(lo,hi,parts): # one car on the back of the other: (share of the height, width, paint)
    g=[0]*58; c=[0]*58; y=lo; H=hi-lo+1
    for n,(f,w,p) in enumerate(parts): h=round(H*f); draw_car(n,w,h,PAINT[p],g,c,y); y+=h
    return g,c
sm9=lambda v:np.convolve(np.pad(np.array(v,float),12,"edge"),np.ones(25)/25,"valid")
BL=[box(a) for a in C0]; BR=[box(a) for a in C1]
LO,HI=sm9([b[2] for b in BL]),sm9([b[3] for b in BL]); LO1,HI1=sm9([b[2] for b in BR]),sm9([b[3] for b in BR])
def race_k(j):
    i=min(j*8+4,len(C0)-1); lo,hi=int(round(LO[i])),int(round(HI[i])); H=hi-lo+1; wd=box(C0[i]); w=8 if (wd[1]-wd[0])>25 else 6
    lo1,hi1=max(28,int(round(LO1[i]))),int(round(HI1[i])); b=min(32,lo+round(H*.42)-1); f=(b-lo+1)/H; S=[]     # the rows get wide at row 32 at the latest
    for h in (0,1): # they hop
        g,c=stack(lo,hi,[(f,w,0),((1-f)*.45,8 if H>38 or w==8 else 6,1),((1-f)*.33,6,2),((1-f)*.22,4,3)])
        g1,c1=stack(lo1,hi1,[(.46,8,1),(.3,6,2),(.24,4,3)]); S.append((g,c,g1,c1))
    for q in S: q[0][b+1]=0     # the line where the points change their width
    c0,c1=S[0][1],S[0][3]; o=""
    nz=[0x07]*34; nz[b+1]=0x47
    for y in range(b+2,34): nz[y]=0x05
    o+='\t.segment "H0"\n'+tab("g0a",S[0][0])+'\t.segment "H1"\n'+tab("g0b",S[1][0])+'\t.segment "H2"\n'+tab("c0",c0)+'\t.segment "H3"\n'+tab("g1a",S[0][2][28:])+tab("g1b",S[1][2][28:])
    o+="\t.code\n"+RC+tab("c1",c1[28:])+tab("nz",nz)
    return o
def at(p,y): return float(np.interp(y,[q[0] for q in p],[q[1] for q in p]))
IN=[(0,2),(7,10),(15,19),(27,35),(31,40),(35,46),(43,53),(47,59),(52,67),(54,80)]; TOP=[(34,0),(35,4),(36,8),(38,16),(40,22),(42,28),(44,36),(46,42),(48,50),(50,56),(52,64),(53,72),(56,80)]
pbo=[pfbits([1 if c*4+2<at(IN,y) else 0 for c in range(20)]) for y in range(34)]
pao=[pfbits([1 if c*4+2>at(TOP,y) else 0 for c in range(20)]) for y in range(34,58)]
eb={61+i:v for i,v in enumerate([0xFF]*5+[0xE7,0xC3,0xC3,0xE7]+[0xFF]*5)}
chk=lambda i:[0xFF,0xAA,0xAA,0x55,0x55,0xFF][i]
ar={y:(chk(y-65) if y>64 else 0x81) for y in range(61,71)}
R17=range(61,78)
RC=tab("pb0",[p[0] for p in pbo])+tab("pb1",[p[1] for p in pbo])+"\t.res PADN,0\n"+tab("pa1",[p[1] for p in pao])+tab("pa2",[p[2] for p in pao])
RT=tab("race_sky",[0x50 if y<75 else 0x60 if y<85 else 0 for y in range(61,93)])+tab("eyb",[eb.get(y,0) for y in R17])+tab("arc",[ar.get(y,0) for y in R17])+tab("arcc",[0x3A if y<65 else 0x2C for y in R17])+tab("een",[2 if 66<=y<=69 else 0 for y in R17])+tab("eeb",[0x0E if 65<=y<=70 else 0 for y in R17])
W("race_t.inc",RT)
def teeth():
    o=[]
    for y in range(53):
        z=150/(57.5-y)      # how far away
        for p in range(7):
            s=(z*1.1-p/7)%1; o.append(0x42 if s<.2 else 0xF6 if s<.34 else 0xFA)
    return o
xl=[lowx(a)+SH-8+0 for a in C0]; xr=[(box(a)[0]+box(a)[1])/2+SH-8 for a in C1]
sm=lambda v:[int(round(q))+XF for q in np.convolve(np.pad(v,3,"edge"),np.ones(7)/7,"valid")]
XF=18
xl=[max(9,x) for x in sm(xl)]; xr=sm(xr)
W("race_x.inc",f"EYEX={EX}\nARCX={AX}\n"+tab("teeth",teeth())+tab("xlt",xl+[xl[-1]]*(318-len(xl)))+tab("xrt",xr+[xr[-1]]*(318-len(xr))))

# ---- CROWD: rows 91 to 58 wall, curtains and microphone, 57 to 30 the comedian and the laughter, 27 to 0 the hall
MIC="..####.. .#.##.#. ######## ##.##.## ######## ##.##.## ######## ######## ##....## ######## .##..##. .######. ..####.. ...##... ...##...".split()   # rows 72 to 58
CATS="""...##... ...##... #..##..# ##.##.## ######## ######## ######## ##.##.## ######## ###..### ######## .######. ..####.. .######.
..####.. ..####.. .######. .######. .######. .######. .######. .######. ..####.. ..#..#.. ..#..#.. ..#..#.. ..#..#.. .##..##.""".split()   # rows 57 to 30
assert len(CATS)==28
W4=[["########","##....##","##....##","##....##"],["##....##"]*4,["########","########","##....##","##....##"],[".##..##.",".##..##.",".##..##.","##....##"],[".######.",".######.",".######.",".##..##."]]   # rows 65 to 61, mouth 0 to 3
WB=[[0,2,2,2],[2,3,3,3],[0,0,3,3],[0,0,0,3],[0,0,0,2]]
LG=conv.load("laugh")
def lwin(k):
    m=LG[min(k,len(LG)-1)][...,3]>90
    if m.sum()<5: return 139
    xs=np.where(m.any(0))[0]; return min(139,int(xs[0])-1)
LAUGH=["""..####.. .######. ##....## ##....## #......# #......# ##....## ##....## .######. ..####.. ...##... ...##..# ..####.# ..###### ..####.. ..####.. ...##... ...##...
...###.. ..##.#.. ..##.##. ..#...#. .##...#. .##...#. .#....#. .#....## .#....## ###.....""",
"""........ ..####.. .######. ##....## ##....## #......# #......# ##....## .######. ..####.. ...##... ...##... ..####.. ..####.# ..###### ..####.. ...##... ...##...
...##... ...###.. ..####.. ..#..#.. ..#..#.. ..#..#.. ..##.#.. ...#.#.. ...#.#.. ..##.##."""]     # a mouth on two legs, rows 57 to 30
def crowd_k(j):
    G=[]
    for h,v in enumerate(LAUGH): # before it comes there is nothing, then it comes in from the edge
        m=LG[min(j*8+h*4+2,len(LG)-1)][...,3]>90; n=99 if m.sum()<5 else max(0,int(np.where(m.any(0))[0][0])-140)//2
        G.append(up([b>>n for b in spr(v.split())]))
    C=up([0x4A]*10+[0x3C]*18); assert len(G[0])==len(G[1])==28
    wall=[(0x20 if (y+1)%3 else 0x22) if y>35 else [0x22,0x24,0x22,0x24,0x24,0x22][y-30] for y in range(30,93)]
    for y in (91,92): wall[y-30]=0
    c0=[(0x1C if y==66 else 0x0C if y>59 and y%2 else 0x0A if y>59 else 0x06 if y>55 else 0x0A if y>46 else 0x08) for y in range(30,93)]
    o='\t.segment "H0"\n'+tab("wall",wall)+'\t.segment "H1"\n'+tab("c0",c0)
    o+='\t.segment "H2"\nshp:\n'+tab("ga",G[0])+tab("gb",G[1])+'\t.segment "H3"\n'+tab("c1",C)+tab("g0",up(spr(CATS)))
    return o+"\t.code\n"+HALL
# heads in the hall: how many squares from the middle, which of two ways they stand
def head(i,odd,ear):
    k=(i-(2 if odd else 0))%4     # 0,1,2 head, 3 gap
    return k<3 and not (ear and k==1)
HB=[(24,17,1),(16,9,0),(8,1,1),(0,-7,0)]      # rows of the table, 3 lower than on the picture; the hall bounces up to 2
def hall(y):
    for a,b,o in HB:
        if b<=y<=a: return a-y,o,a
    return 9,0,99
P=[];AC=[];eyes=[]
for y in range(-3,30):
    n,o,a=hall(y); b=[1 if n<9 and (head(i,o,n<2) if n<6 else (i-(2 if o else 0))%4==1) else 0 for i in range(20)]
    P.append(pfbits(b)); AC.append([0x26,0x26,0x24,0x24,0x24,0x22,0x20,0x20,0,0][n]); eyes.append([0,0,0,0xE7,0xA5,0xE7,0,0,0,0][n])
hmv=[0]*28
for a,b,o in HB: 
    if 0<=b+2<28: hmv[b+2]=0xC0 if not o else 0x40        # half a head to the side, in two lines
HALL="\t.res PADN,0\n"+tab("hp0",[p[0] for p in P])+tab("hp1",[p[1] for p in P])+tab("hp2",[p[2] for p in P])+tab("hac",AC)+tab("eyn",[0]*31)+tab("eyo",eyes)+tab("hmt",hmv)
mu=[int(v) for v in open(here2+"/jokes.h").read().split("MOUTH[300]={")[1].split("}")[0].split(",")] if (here2:=os.path.dirname(os.path.abspath(__file__))) else 0
MC=conv.load("mic")
def mx(a): m=a[...,3]>90; m=m[95-72:95-60]; xs=np.where(m.any(0))[0]; return (xs[0]+xs[-1]+1)/2
swy=np.convolve(np.pad([mx(a) for a in MC],8,"edge"),np.ones(17)/17,"valid")
W("crowd_x.inc",tab("micro",up(spr(MIC)))+tab("mg",sum([spr(r) for r in W4[::-1]],[]))+tab("mb",sum(WB[::-1],[]))+tab("mouth",[0 if v<20 else 1 if v<90 else 2 if v<150 else 3 for v in mu])
  +tab("bounce",[0,0,1,1,2,2,2,1,1,0,0,1,1,1,0,0,0])+tab("sway",[int(round(v))-8+40 for v in swy]+[int(swy[-1])-8+40]*2)+tab("walk",[lwin(k)+40 for k in range(len(LG))]+[lwin(len(LG)-1)+40]*2))

# ---- BATTLE: rows 82 to 77 the frame, 76 to 62 kittens, 58 to 46 screens and kittens, 43 to 23 guitar, fire and band, then candles and crowd
KIT=np.load(here2+"/kit.npy")         # where the seven kittens are in the master, every 4 steps
def smooth(v,n=5): return np.convolve(np.pad(v,n//2,"edge"),np.ones(n)/n,"valid")
KX,KY=[smooth(KIT[i][:,0]) for i in range(7)],[smooth(KIT[i][:,1]) for i in range(7)]
def every2(v): return np.interp(np.arange(0,318)*2,np.arange(len(v))*4,v)
xu0,xu1=every2((KX[1]+KX[5]-64)/2-4),every2(KX[3]-4)
xm0,xm1=every2((KX[0]+KX[2]-32)/2-4),every2((KX[4]+KX[6]-32)/2-4)
yu0,yu1,ym0,ym1=(every2(v) for v in ((KY[1]+KY[5])/2,KY[3],(KY[0]+KY[2])/2,(KY[4]+KY[6])/2))
KITT=[["#.....#.","###.###.","#######.","#.###.#.","#######.","##...##.",".#####..",".######.","########","##.##.##","#..#...#"],
      [".#.....#",".###.###",".#######",".#.###.#",".#######",".##...##","..#####.",".######.","########",".##.##.#","..#..#.."]]
MUS0=[[".####...","######..","######..","##..##..","######..",".####...","..##....","######..","########","#.####.#","#.####..",".######.",".####.##",".####...",".##.##..",".##.##..",".##.##..","##...##."],
      ["........",".####...","######..","######..","######..","##..##..","..##....",".#####..","########","######.#","#.####.#",".######.",".####.##",".####...",".##.##..",".##.##..","##..##..","##...##."]]
MUS1=[["..####..",".######.",".######.",".##..##.",".######.",".######.","#..##..#","########",".######.","#.####..","########","..######","..####.#","..####..","..#..#..","..#..#..","..#..#..",".##..##."],
      ["........","..####..",".######.",".######.",".######.",".##..##.","#######.","########",".#####.#","#.####..","########","..######","..####.#","..####..","..#..#..","..#..#..",".##..#..",".##..##."]]
def put(g,rows,top):
    for i,v in enumerate(spr(rows)): g[top-i-23]=v
def battle_k(j):
    G=[]
    for h in (0,1):
        k=min(j*8+h*4,317); g0,g1=[0]*54,[0]*54
        c=lambda v,a,b:int(np.clip(round(v),a,b))
        put(g0,KITT[h],c(yu0[k]+12,73,76)); put(g1,KITT[1-h],c(yu1[k]+6,73,76)); put(g0,KITT[1-h][:10],c(ym0[k]+6,56,58)); put(g1,KITT[h][:10],c(ym1[k]+6,56,58))     # rows 62 and 46 stay empty: there the figures change places
        put(g0,MUS0[h],40); put(g1,MUS1[1-h],40); G+=[(g0,g1)]
    o="".join(f'\t.segment "H{n}"\n'+tab(f"sh{n}",v) for n,v in enumerate((G[0][0],G[1][0],G[0][1],G[1][1])))
    return o+"\t.code\n"+BT
R54=range(23,77)
def ring(y): # two loudspeakers beside each other: the upper ones rows 72 to 63, the lower ones 43 to 30
    for hi,lo in ((72,63),(43,30)):
        if lo<=y<=hi:
            t=(hi-y+.5)/(hi-lo+1); r="01110" if t<.16 or t>.84 else "10101" if .38<t<.62 else "10001"; return [int(v) for v in r+"0"+r+"0"]
    return [0]*12
def mid(y): # columns 12 to 19
    if 74<=y<=76: return {19}
    if 50<=y<=53: return {14,18}
    if 30<=y<=43: return {19} if y>40 else {18,19} if y>33 else {17,18}
    if 23<=y<=28: return {16,17,18,19}
    return set()
pp=[pfbits((ring(y) if y>28 else [0]*12)+[1 if c in mid(y) else 0 for c in range(12,20)]) for y in R54]
cpf=[0x44 if y>73 else 0xB4 if 50<=y<=53 else 0x42 if 29<y<44 else 0x44 if y in(27,28) else 0x24 if y<27 else 0x04 for y in R54]
c0=[0 for y in R54]; c1=c0[:]
for y in R54:
    c0[y-23]=(0x08 if y>69 else 0x06) if y>58 else 0x2A if y>45 else 0x04 if y>38 else 0x0C if y>34 else 0x42 if y>28 else 0x00
    c1[y-23]=(0x04 if y>69 else 0x02) if y>58 else 0x08 if y>45 else 0x1C if y>38 else 0x3A if y>34 else 0x44 if y>28 else 0x60
BT="".join(tab(n,v) for n,v in (("c1",c1),("c0",c0),("pf0",[p[0] for p in pp]),("pf1",[p[1] for p in pp]),("pf2",[p[2] for p in pp]),("cpf",cpf)))
wls=[0]*54
for y in R54: wls[y-23]=(0x0E if 49<y<54 else 0x4C if 47<y<58 else 0x00) if y>45 else 0x40 if y>42 else 0x34 if y in(35,42) else [0x1C,0x1C,0x1A,0x2A,0x38,0,0x36,0x34,0x42,0x42,0x40,0x40][y-30] if y>29 else 0x22 if y%3 else 0x20
heat=[0x1C,0x1C,0x1A,0x2A,0x38,0x36,0x36,0x34,0x42,0x42,0x40,0x40,0x40]
import random
rr=random.Random(7); fire=[heat[max(0,min(12,int(i/3+rr.choice((-1,0,0,1,2)))))] for i in range(12*3+8)]
W("battle_x.inc",tab("wls",wls)+tab("fire",fire)+"".join(tab(n,[int(round(v))+o for v in t]) for n,t,o in (("xu0",xu0,40),("xu1",xu1,40),("xm0",xm0,27),("xm1",xm1,27))))
TR=[[1]*20,[1 if i%4==0 else 0 for i in range(20)],[1 if i%2 else 0 for i in range(20)],[1 if i%4==2 else 0 for i in range(20)],[1]*20,[0]*19+[1]]
tp=[pfbits(v) for v in TR[::-1]]
hp=[]
for y in range(-3,12):
    n=9-y; hp.append(pfbits([1 if n>=0 and head(i,n>=6,n in(0,1,6,7)) else 0 for i in range(20)]))
W("battle_t.inc",tab("bt_p0",[p[0] for p in tp])+tab("bt_p1",[p[1] for p in tp])+tab("bt_p2",[p[2] for p in tp])+tab("bt_ct",[0x42,0x06,0x06,0x0E,0x06,0x08])+f"bt_u0=c0top\nbt_u1=c1top\nc0top:\t.byte {c0[-1]}\nc1top:\t.byte {c1[-1]}\n"
  +tab("bt_cb",[0xF0,0x20,0x20,0xF0,0x20,0x20,0xF0,0x22,0x20,0x22,0x22,0x22])+tab("bt_cg",[0]*6+[0xDB]*4+[0xDB,0xDB])+tab("bt_cc",[0]*6+[0x0C]*4+[0x2E,0x1E])
  +tab("bt_h0",[p[0] for p in hp])+tab("bt_h1",[p[1] for p in hp])+tab("bt_h2",[p[2] for p in hp])+tab("bt_hc",[0x26]*3+[0x24,0x24,0x24,0x26,0x24,0x26,0x28,0x28,0x28,0x28,0x28,0x28])+tab("bt_bo",[12,12,13,13,14,14,14,14,14,13,13,12,12,11,11,11]*2))

# ---- text: 3 to 5 points wide, 5 rows
FO={}
for l in """A 010 101 111 101 101|B 110 101 110 101 110|C 011 100 100 100 011|D 110 101 101 101 110|E 111 100 110 100 111|F 111 100 110 100 100|G 011 100 101 101 011|H 101 101 111 101 101|I 1 1 1 1 1
K 101 101 110 101 101|L 100 100 100 100 111|M 1001 1111 1111 1001 1001|N 110 101 101 101 101|O 010 101 101 101 010|P 110 101 110 100 100|R 110 101 110 101 101|S 011 100 010 001 110|T 111 010 010 010 010|U 101 101 101 101 011
V 101 101 101 101 010|W 10001 10001 10101 11011 10001|Y 101 101 010 010 010|0 111 101 101 101 111|1 01 11 01 01 01|2 110 001 010 100 111|3 110 001 010 001 110|4 101 101 111 001 001|5 111 100 110 001 110|6 011 100 111 101 111|7 111 001 010 010 010|8 111 101 111 101 111|9 111 101 111 001 110|% 101 001 010 100 101|= 000 111 000 111 000|  00 00 00 00 00|~ 0 0 0 0 0""".replace("\n","|").split("|"): FO[l[0]]=l[2:].split()
def line5(s,left=False): # five bytes for each of 5 rows, from the top
    if isinstance(s,tuple): a,b=line5(s[0],1),line5(s[1],2); return [[x|y for x,y in zip(p,q)] for p,q in zip(a,b)]
    g=[""]*5
    for c in s:
        for r in range(5): g[r]+=FO[c][r]+"0"
    w=len(g[0])-1; assert w<=40,(s,w); o=0 if left==1 else 40-w if left==2 else (40-w)//2
    return [[int(("0"*o+v[:w]).ljust(40,"0")[i*8:i*8+8],2) for i in range(5)] for v in g]
def page(lines,gap=1): # rows of text under each other, the gap between them; five tables, the lowest row first
    R=[]
    for i,s in enumerate(lines): R+=([[0]*5]*gap if i else [])+line5(s)
    return [[r[c] for r in R[::-1]] for c in range(5)]
NAME=['.................#...#..................',
      '...####..........##.##..................',
      '...#..#..........#####..........#.......',
      '...#..#..........#####..........#.......',
      '...#..#.#..#.#.#.#.#.#..##..#.#.#..#....',
      '...####.#..#.##..#.#.#....#.##..#..#....',
      '...#....#..#.#...#.#.#..###.#...#.#.....',
      '...#....#..#.#...#...#.#..#.#...##......',
      '...#....#..#.#...#...#.#..#.#...#.#.....',
      '...#.....###.#...#...#..###.#...#..#....']
def pf40(r): b=[c=="#" for c in r]; return pfbits(b[:20])+pfbits(b[20:])
nm=[pf40(r) for r in NAME[::-1]]
CAT_F=["#.......","##......","###.....","####..##","########","########"]+["########"]*6+["########"]*24   # PF2, from x=48 to the middle, mirrored
def catrow(i): # i from the top, 0 to 35: squares 12 to 19
    s="#......." if i<2 else "##......" if i<4 else "###....." if i<6 else "###..###" if i<7 else "########" if i<29 else ".#######" if i<32 else "..######" if i<34 else "....####"
    if i==7: s=".#######"
    if i in (22,23): s=s[:7]+"."          # nose
    if i==24: s=s[:7]+"."
    if i==28: s=s[:4]+"...#" 
    if i==27: s=s[:3]+".####"
    return s
cr=[catrow(i) for i in range(36)][::-1]
fa=[sum((c=="#")<<k for k,c in enumerate(r)) for r in cr]
fc=[]; wlr=[0]*36; wrr=[0]*36; wc=[0x08]*36; e0=[0]*36; e1=[0]*36
for q in range(36):
    i=35-q; fc.append(0x48 if 1<i<6 else (0x1C if i%2 else 0x1A) if 8<=i<=11 else 0x28 if i<20 else 0x26 if i<28 else 0x24)
for n,i in enumerate((22,25,28)):
    wlr[35-i]=0x3F if n<2 else 0x1F; wrr[35-i]=0x3F if n<2 else 0x1F
wrr[35-31]=0x3F; wc[35]=0x24; wc[35-31]=0x1C              # the seventh one, low at the right, is gold
for i,v in zip(range(14,19),(0x7E,0xFF,0xFF,0xFF,0x7E)): e1[35-i]=v if i>14 else 0
for i in (16,17): e0[35-i]=0x3C
for i in (18,): e0[35-i]=0x18
TA=page(["EMULATION","BENCHMARKS"]); TB=page(["ATARI 2600","YOU ARE","BEING","MEASURED","VERSION 3"])
def title_k(): # the five tables of text have a hole of 42 bytes in the middle: there are the tables of the cat
    mid=[("fa",fa),("wl",wlr),("wr",wrr),("e0",e0),("e1",e1)]; o="\t.code\n"
    for i in range(5): assert len(TB[i])==29 and len(TA[i])==11; o+=tab(f"tb{i}",TB[i]+[0]*3)+tab(*mid[i])+by([0]*2+TA[i]+[0])
    return '\t.segment "H0"\n'+tab("fc",fc)+'\t.segment "H1"\n'+tab("wc",wc)+by([0x24,0x26,0x26,0x28,0x28,0x2A,0x2A,0x2C,0x2C,0x1C])+'\t.segment "H3"\n'+"".join(tab(f"n{i}_",[r[i] for r in nm]) for i in range(6))+'\t.segment "H2"\n'+tab("tc",[0x06 if y<8 else 0x48 for y in range(31)])+o
W("title_k.inc",title_k())
W("title_t.inc","".join(f"n{i}=$F3C0+{i*10}\n" for i in range(6))+"nc=$F1C0+36\n")   # they are in the holes of the bank
W("title_x.inc",tab("look",[round(60+27+2.4*math.sin(i*2*math.pi/32)) for i in range(32)]))

# ---- the last page
RS=["YOU HAVE","BEEN","MEASURED",("FLIGHT","60"),("RACE","60"),("CROWD","60"),("BATTLE","60"),"42 S = 100%","SAME RUN","","","VERSION 3"]
TR2=page(RS)
def rowm(y):
    n=95-y if y>50 else y      # from the edge
    b=lambda f: [1 if f(i) else 0 for i in range(20)]
    if n<3: return b(lambda i:1),0x42
    if n<4: return b(lambda i:i%5!=4),0x44
    if n<9: return b(lambda i:i%5!=4),0xFA if n<8 else 0xF8
    return b(lambda i:i%5 in(1,2)),0xF8
MR={y:rowm(y) for y in list(range(86,96))+list(range(0,12))}
def msk(k): return [(pfbits(MR[y][0])[k] if k<3 else MR[y][1]) if y in MR else 0 for y in range(96)]
low=lambda k: msk(k)[:12]; high=lambda k: msk(k)[86:]
def results_k():
    o='\t.segment "H0"\n'+"".join(tab("ml%d"%k,low(k)) for k in range(4))+'\t.segment "H1"\n'+"".join(tab("mh%d"%k,high(k)) for k in range(4))
    o+='\t.segment "H2"\n'+tab("ct",[0,0x06,0,0x1C,0x0E,0x48,0x0E,0x0E,0x0E,0x0E,0x1C,0x1C])+tab("cp",[0xFA if i%4 else 0x42 for i in range(12)])
    return o+"\t.code\n"+"".join(tab(f"tb{i}",TR2[i]) for i in range(5))
W("results_k.inc",results_k())
hexd=[int(FO[c][r].ljust(3,"0"),2)<<1 for c in "0123456789ABCDEF" for r in range(4,-1,-1)]
hexd[5:10]=[4,4,4,12,4]
vd=[]
for w in ("RIGHT","WRONG"):
    q=line5(w)
    for c in range(5): vd+=[q[r][c] for r in range(4,-1,-1)]
W("results_x.inc",tab("hexd",hexd)+tab("verdict",vd))
