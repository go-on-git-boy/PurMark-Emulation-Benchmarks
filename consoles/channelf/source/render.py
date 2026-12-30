# render.py: PurMark's scenes on the Channel F's 102 by 58 points, placed and moved as in the Dreamcast version (art.py holds
# the places and movements). Colours: 0 light grey (all rows use the grey background), 1 blue (stands for every dark), 2 red, 3 green.
import re
from PIL import Image,ImageDraw
import art
from art import S,T
LT,DK,RD,GR=0,1,2,3
art.JOKEOPEN=[int(v) for v in re.search(r"WIDE_OPEN\[300\]=\{([^}]*)\}",open("jokes.h").read()).group(1).split(",")]
def px(X): return 4+X*102/640
def py(Y): return 3+Y*58/480
class Pic:
    def __init__(s,bg):
        s.im=Image.new("P",(128,64),bg); s.d=ImageDraw.Draw(s.im)
    def poly(s,pts,c,outline=None):
        s.d.polygon([(px(x)-.5,py(y)-.5) for x,y in pts],fill=c,outline=outline)
    def line(s,pts,c,w=1): s.d.line([(int(px(x)),int(py(y))) for x,y in pts],fill=c,width=w)
    def ell(s,X,Y,rx,ry,c,outline=None):
        x0,y0,x1,y1=px(X-rx),py(Y-ry),px(X+rx),py(Y+ry)
        x0,y0=int(x0+.5),int(y0+.5); x1=max(x0,int(x1-.5)); y1=max(y0,int(y1-.5))
        s.d.ellipse([x0,y0,x1,y1],fill=c,outline=outline)
    def rect(s,X0,Y0,X1,Y1,c,outline=None):
        x0,y0=int(px(X0)+.5),int(py(Y0)+.5); s.d.rectangle([x0,y0,max(x0,int(px(X1)-.5)),max(y0,int(py(Y1)-.5))],fill=c,outline=outline)
    def dot(s,x,y,c): s.d.point((x,y),fill=c)

FONT={"A":"010101111101101","B":"110101110101110","C":"011100100100011","D":"110101101101110","E":"111100110100111","F":"111100110100100",
"G":"011100101101011","H":"101101111101101","I":"111010010010111","J":"001001001101010","K":"101101110101101","L":"100100100100111",
"M":"101111111101101","N":"110101101101101","O":"010101101101010","P":"110101110100100","R":"110101110101101","S":"011100010001110",
"T":"111010010010010","U":"101101101101111","V":"101101101101010","W":"101101111111101","X":"101101010101101","Y":"101101010010010",
"0":"111101101101111","1":"010110010010111","2":"110001010100111","3":"110001010001110","4":"101101111001001","5":"111100110001110",
"6":"011100111101111","7":"111001010010010","8":"111101111101111","9":"111101111001110",
"/":"001001010100100","=":"000111000111000","-":"000000111000000"," ":"000000000000000"}
def text(p,s,x,y,c,adv=4):
    for ch in s:
        for i,b in enumerate(FONT[ch]):
            if b=="1": p.dot(x+i%3,y+i//3,c)
        x+=adv
def centred(p,s,y,c): text(p,s,55-(len(s)*4-1)//2,y,c)
def bar(p,f):
    p.d.line([(86,4),(101,4)],fill=DK); n=int(f*16)
    if n: p.d.line([(86,4),(86+n-1,4)],fill=GR)

# ---------------------------------------------------------------- FLIGHT
F=art.flight()
def flight(n):
    st,act=F; p=Pic(RD)
    # the ground, a tongue
    p.poly([(0,455),(90,440),(200,452),(330,470),(420,466),(520,448),(640,462),(640,480),(0,480)],LT)
    # the people who are mountains
    for x,y,r in ((70,346,34),(262,336,26),(388,338,30),(560,334,40)):
        p.d.pieslice([int(px(x-r)),int(py(y-r)),int(px(x+r)),int(py(y+r))],180,360,fill=DK)
    p.rect(0,350,640,438,DK)
    for i in range(0,13): p.ell(24+i*50,372+(i%3)*14,13,13,RD,outline=LT)
    # the threads from the sky
    for a in (((255,0),(214,300)),((430,0),(490,330)),((520,0),(600,360))): p.line(a,DK)
    heads=[]
    for inten,name,f,step,per in act:
        r=f(n)
        if r is None: continue
        X,Y=r[0],r[1]; k=r[2]
        if name=="eye":
            p.rect(X-48,Y-44,X+46,Y+44,LT,outline=DK); p.ell(X,Y,34,20,LT,outline=RD); p.ell(X+3,Y,14,17,GR); p.ell(X+3,Y,4,6,DK)
        elif name.startswith("speaker"):
            p.rect(X-k*.75,Y-k,X+k*.75,Y+k*1.3,DK,outline=LT); p.ell(X,Y+k*.2,k*.45,k*.45,LT); p.ell(X,Y+k*.2,k*.18,k*.18,DK)
        elif name.startswith("neck") or name=="headopen": heads.append((name,X,Y,k))
        elif name=="spark": p.dot(int(px(X)),int(py(Y)),LT)
    # the chain: necks first, then heads from the small far one to the big near one
    for name,X,Y,k in heads:
        if name.startswith("neck"):
            l=int(name[4:])/3.0
            p.poly([(X+(-.6+l*1.3)*k,Y-1.25*k),(X+(.6+l*1.3)*k,Y-1.25*k),(X+(.6-l*1.3)*k,Y+1.25*k),(X+(-.6-l*1.3)*k,Y+1.25*k)],LT,outline=DK)
    hs=sorted([h for h in heads if h[0]=="headopen"],key=lambda h:h[3])
    for j,(name,X,Y,k) in enumerate(hs):
        main=j==len(hs)-1; body=RD if main else LT
        P=lambda pts:[(X+a*k,Y+b*k) for a,b in pts]
        p.poly(P(((-.95,.05),(-.75,-1.0),(-.35,-.65),(.35,-.65),(.75,-1.0),(.95,.05),(.6,.85),(-.6,.85))),body,outline=DK)
        p.ell(X,Y+.42*k,.42*k,.32*k,DK if main else RD,outline=DK)
        for sx in (-.4,.4): p.ell(X+sx*k,Y-.25*k,.17*k,.1*k,GR if main else DK)
    bar(p,n/351); return p

# ---------------------------------------------------------------- RACE
R=art.race(); cam=art.Cam(384,art.cx_(-12),5.4,-13.5,0.0,.017)
def race(n):
    st,act=R; p=Pic(DK)
    zs=[-8,-4,1,6,12,28,52,104]
    L=[cam(art.cx_(z)-7.5,art.cy_(z),z)[:2] for z in zs]; Rr=[cam(art.cx_(z)+7.5,art.cy_(z),z)[:2] for z in zs]
    p.poly(L+Rr[::-1],RD)
    cars=[]; legs={}
    for inten,name,f,step,per in act:
        r=f(n if name!="tooth" else (n//6*6)%11)
        if r is None: continue
        X,Y,k=r
        if name=="tooth": p.poly([(X-k*1.1,Y+k*.9),(X-k*.9,Y-k*.9),(X+k*.9,Y-k*.9),(X+k*1.1,Y+k*.9)],LT)
        elif name=="eye": pass
        elif name.startswith("car"): cars.append((name,X,Y,k))
        elif name=="finbar": legs["bar"]=(X,Y,k)
        else: legs[name]=(X,Y,k)
    ex,ey,ek=cam(art.cx_(60)-15,art.cy_(60)+19,60); ex+=S(T(n)*.19)*2
    p.rect(ex-36,ey-32,ex+36,ey+32,RD); p.ell(ex,ey,30,17,LT); p.ell(ex,ey,11,15,GR); p.ell(ex,ey,4,6,DK)
    for k_ in ("legl","legr"):
        if k_ in legs:
            X,Y,k=legs[k_]; p.line([(X,Y-k),(X-.15*k,Y-.3*k),(X,Y+.5*k),(X+.05*k,Y+k)],LT)
    if "bar" in legs:
        X,Y,k=legs["bar"]; p.rect(X-k,Y-.17*k,X+k,Y+.17*k,LT)
        x0,x1=int(px(X-k)+.5),int(px(X+k)-.5); y0,y1=int(py(Y-.17*k)+.5),int(py(Y+.17*k)-.5)
        for x in range(x0,x1+1):
            for y in range(y0,max(y0,y1)+1):
                if (x//2+y)&1: p.dot(x,y,RD)
    # six cars, the far ones first, each with the smaller car on top
    order=[]; i=0
    while i<len(cars):
        g=[cars[i]]; i+=1
        while i<len(cars) and cars[i][0]=="cartop": g.append(cars[i]); i+=1
        order.append(g)
    for g in sorted(order,key=lambda g:g[0][2]):
        for j,(name,X,Y,k) in enumerate(g):
            p.rect(X-k,Y-.1*k,X+k,Y+.5*k,RD,outline=DK)
            p.line([(X-.7*k,Y+.2*k),(X+.7*k,Y+.2*k)],LT)
            p.poly([(X-.6*k,Y-.1*k),(X-.45*k,Y-.7*k),(X+.45*k,Y-.7*k),(X+.6*k,Y-.1*k)],GR,outline=DK)
            for sx in (-.75,.75): p.ell(X+sx*k,Y+.55*k,.22*k,.2*k,DK)
    bar(p,n/351); return p

# ---------------------------------------------------------------- CROWD
C=art.crowd()
def crowd(n):
    st,act=C; p=Pic(DK)
    # the brick wall in the light
    p.rect(164,20,478,330,RD)
    for row,y in enumerate(range(44,322,34)):
        for x in range(180+(row%2)*30,465,62): p.line([(x,y),(x+22,y)],DK)
    # the light from above
    p.line([(290,0),(262,120)],LT)
    # curtains
    for side in (0,1):
        for i,(x0,x1) in enumerate(((0,34),(34,62),(62,96),(96,128),(128,160))):
            a,b=(640-x1,640-x0) if side else (x0,x1)
            p.rect(a,34,b,342,RD if i%2==0 else DK)
        p.line([((640-0) if side else 0,40),((640-160) if side else 160,40)],LT)
    # the round stage
    p.ell(322,358,160,46,GR); p.ell(322,346,155,44,RD,outline=GR)
    # the comedian, a gray cat holding the microphone
    p.poly([(298,262),(295,236),(310,247),(334,247),(349,236),(346,262),(336,281),(308,281)],LT,outline=DK)
    p.line([(309,263),(317,263)],DK); p.line([(327,263),(335,263)],DK)
    p.poly([(308,281),(336,281),(340,332),(304,332)],LT,outline=DK)
    p.line([(312,276),(286,262),(300,230)],LT); p.line([(332,276),(358,262),(344,230)],LT)
    p.line([(342,310),(366,296),(368,270)],LT)
    # the microphone is the one who talks
    p.poly([(303,246),(316,184),(328,184),(341,246)],DK,outline=LT)
    p.ell(322,152,38,42,LT)
    for dy in (-24,0): p.line([(292,152+dy),(352,152+dy)],GR)
    p.line([(309,116),(306,150)],DK); p.line([(335,116),(338,150)],DK)
    laugh=None; cats=[]
    for inten,name,f,step,per in act:
        r=f(n)
        if r is None: continue
        if name.startswith("mouth"):
            h=(.12,.34,.6,.9)[int(name[5:])]; X,Y=r[0],r[1]+8
            p.rect(X-20,Y-22*h,X+20,Y+22*h,DK)
        elif name=="laugh": laugh=r
        else: cats.append((name,r))
    if laugh:
        X,Y,k=laugh
        p.ell(X,Y-.45*k,.6*k,.6*k,LT,outline=DK); p.ell(X+.06*k,Y-.45*k,.28*k,.3*k,GR); p.ell(X+.06*k,Y-.45*k,.1*k,.1*k,DK)
        p.line([(X-.2*k,Y+.1*k),(X-.3*k,Y+1.0*k)],LT); p.line([(X+.2*k,Y+.1*k),(X+.15*k,Y+1.0*k)],LT)
    # the audience from behind: rows of cats that hop when they laugh and look back at the end
    groups={}
    for name,(cx,y,Rg) in cats: groups[int(name.split("_")[1].lstrip("e"))]=(name,cx,y,Rg)
    for gi in sorted(groups):
        name,cx,y,Rg=groups[gi]; looks=name.startswith("cats_e")
        for j,pl in enumerate(art.SHAPES["cats_%d"%gi]):
            pts=[(cx+a*Rg,y+b*Rg) for a,b in pl]
            mx=sum(a for a,b in pts)/len(pts); wd=(max(a for a,b in pts)-min(a for a,b in pts))/2
            base=max(b for a,b in pts)
            col=(RD,GR,RD)[(gi+j)%3]
            p.poly([(mx-wd*1.2,base+wd*.2),(mx-wd*.95,base-wd*1.9),(mx-wd*.35,base-wd*1.2),(mx+wd*.35,base-wd*1.2),(mx+wd*.95,base-wd*1.9),(mx+wd*1.2,base+wd*.2)],col,outline=DK)
            if looks:
                for sx in (-.45,.45): p.dot(int(px(mx+sx*wd)),int(py(base-wd*.5)),LT)
    bar(p,n/351); return p

# ---------------------------------------------------------------- BATTLE
B=art.battle()
def battle(n):
    st,act=B; p=Pic(DK); m=n//6*6                 # fires, eyes and the pit move at a slower step
    p.line([(20,92),(620,74)],LT)
    for i in range(12): p.dot(int(px(44+i*50)),int(py(100-i*1.5)),(RD,GR,LT)[i%3])
    for side in (0,1):
        for x,y in ((40,160),(40,262),(40,364),(108,200),(108,304)):
            X=640-x if side else x
            p.ell(X,y,34,46,LT); p.ell(X,y,20,28,DK); p.ell(X,y,7,9,LT)
    for i,x in enumerate((239,293,347,401)):
        p.rect(x-28,166,x+28,222,RD,outline=LT); p.ell(x,194,22,15,LT); p.ell(x+S(T(m)*.2+i*.2)*6,194,8,12,GR); p.dot(int(px(x+S(T(m)*.2+i*.2)*6)),int(py(194)),DK)
    # the stage and the fires behind the band
    for x in (190,452):
        h=S(T(m)*2.3+x*.01)*10
        p.poly([(x-40,412),(x-30,340),(x-12,370),(x,300+h),(x+14,362),(x+30,320-h),(x+40,412)],RD)
    p.rect(20,412,620,452,RD); p.line([(20,412),(620,412)],LT)
    # the guitar as tall as a church
    p.poly([(303,148),(308,103),(337,104),(335,148)],RD,outline=LT)
    p.rect(310,148,332,322,RD)
    p.poly([(311,318),(270,312),(284,394),(320,372),(366,394),(372,312),(330,318)],RD,outline=LT)
    p.line([(320,120),(320,360)],LT)
    p.rect(268,394,374,414,LT,outline=DK)
    strings=[]; kits=[]
    for inten,name,f,step,per in act:
        r=f(n)
        if r is None: continue
        if name.startswith("body"):
            i=int(name[4:]); X,Y,k=r; c=(GR,LT,GR,LT)[i]
            p.ell(X,Y-.98*k,.24*k,.32*k,LT); p.poly([(X-.28*k,Y-.6*k),(X+.28*k,Y-.6*k),(X+.34*k,Y+.35*k),(X-.34*k,Y+.35*k)],c)
            p.line([(X-.2*k,Y+.35*k),(X-.34*k,Y+1.3*k)],c); p.line([(X+.2*k,Y+.35*k),(X+.34*k,Y+1.3*k)],c)
            if i!=2:
                s=1 if i>1 else -1
                p.line([(X-s*.6*k,Y+.1*k),(X+s*1.0*k,Y-.45*k)],RD)
        elif name=="kitten": kits.append(r)
    home=[(46,212),(150,166),(232,250),(268,140),(372,200),(466,184),(556,232)]
    for i,(X,Y,k) in enumerate(kits):
        sx,sy=308+i*4,210+i*9; x,y=X,Y-22; c=((sx+x)/2,min(sy,y)-52)
        if T(n)-1.2*i-1<=0:
            p.line([((1-f)**2*sx+2*f*(1-f)*c[0]+f*f*x,(1-f)**2*sy+2*f*(1-f)*c[1]+f*f*y) for f in (0,.25,.5,.75,1)],LT)
        p.poly([(X-.8*k,Y+.55*k),(X-.75*k,Y-1.0*k),(X-.1*k,Y-.45*k),(X+.1*k,Y-.45*k),(X+.75*k,Y-1.0*k),(X+.8*k,Y+.55*k),(X,Y+.9*k)],(RD,GR,LT)[i%3],outline=DK)
        for e in (-.35,.35): p.dot(int(px(X+e*k)),int(py(Y)),DK)
    # the pit: cats from behind
    for i in range(14):
        x=16+i*47; hop=abs(S(T(m)*2+i*.13))*10
        p.poly([(x-24,484),(x-20,446-hop),(x-8,458-hop),(x+8,458-hop),(x+20,446-hop),(x+24,484)],(RD,GR)[i%2],outline=DK)
    bar(p,n/351); return p

# ---------------------------------------------------------------- the title and the results
LOGO=[("P",["#####.","##..##","##..##","#####.","##....","##....","##....",]),
("u",["......","......","##..##","##..##","##..##","##..##",".#####"]),
("r",[".....",".....","##.##","###..","##...","##...","##..."]),
("M",["#......#","##....##","###..###","########","##.##.##","##....##","##....##"]),
("a",["......","......",".####.","....##",".#####","##..##",".#####"]),
("r",[".....",".....","##.##","###..","##...","##...","##..."]),
("k",["##....","##....","##..##","##.##.","####..","##.##.","##..##"])]
CAT=["..rr..................rr..",
     "..rrrr..............rrrr..",
     "..rrrrrr..........rrrrrr..",
     "..rrrrrrrrrrrrrrrrrrrrrr..",
     "..tttttttttttttttttttttt..",
     "..tbttbttbttbttbttbttbtt..",
     ".rrrrrrrrrrrrrrrrrrrrrrrr.",
     ".rrrbbbbbrrrrrrrrbbbbbrrr.",
     "rrrrwwggwrrrrrrrrwwggwrrrr",
     "rrrrwwgbwrrrrrrrrwwgbwrrrr",
     "rrrrrrrrrrrrrrrrrrrrrrrrrr",
     "rrrrrrrrrrrbbbbrrrrrrrrrrr",
     "rrrrrrrrrrrrbbrrrrrrrrrrrr",
     "rrrrrrrrbrrrbbrrrbrrrrrrrr",
     ".rrrrrrrrbbbrrbbbrrrrrrrr.",
     ".rrrrrrrrrrrrrrrrrrrrrrrr.",
     "..rrrrrrrrrrrrrrrrrrrrrr..",
     "....rrrrrrrrrrrrrrrrrr....",
     "......rrrrrrrrrrrrrr......"]
def title():
    p=Pic(DK)
    # the name in larger letters of its own, with the cat's ears on the M
    x=55-22
    for ch,rows in LOGO:
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c=="#": p.dot(x+i,3+j,GR)
        x+=len(rows[0])+1
    centred(p,"EMULATION BENCHMARKS",16,LT)
    # the cat with the tape measure, drawn point by point
    col={"r":RD,"w":LT,"g":GR,"b":DK,"t":LT}
    for j,r in enumerate(CAT):
        for i,c in enumerate(r):
            if c!=".": p.dot(42+i,22+j,col[c])
    for y,a,b in ((35,28,43),(38,27,43),(41,29,43)):
        p.d.line([(a,y-1),(a+7,y-1),(b,y)],fill=LT); p.d.line([(110-a,y-1),(103-a,y-1),(110-b,y)],fill=LT)
    p.d.line([(68,39),(84,42)],fill=GR)
    centred(p,"CHANNEL F",44,LT)
    centred(p,"YOU ARE BEING MEASURED",50,RD)
    text(p,"VERSION 2",6,57,LT)
    return p
CHKX,CHKY=52,36
def results():
    p=Pic(DK)
    for i in range(4):
        x=10+i*24
        p.d.polygon([(x,0),(x+2,4),(x+18,4),(x+20,0)],fill=RD); p.d.polygon([(x,63),(x+2,59),(x+18,59),(x+20,63)],fill=RD)
    centred(p,"YOU HAVE BEEN MEASURED",8,GR)
    centred(p,"FULL SPEED IS",17,LT); centred(p,"42 SECONDS FROM",23,LT)
    centred(p,"FLIGHT TO RESULTS",29,LT)
    text(p,"CHECK",CHKX-24,CHKY,LT)
    centred(p,"VERSION 2",51,LT)
    return p
SCENES=[flight,race,crowd,battle]

# a thing is only drawn anew when it has moved by more than about a point: the cartridge has no room for the shiver between
def _hold(sc,thr):
    st,act=sc; new=[]
    for inten,name,f,step,per in act:
        def g(n,f=f,last=[None]):
            r=f(n)
            if r is None: last[0]=None; return None
            p=last[0]
            if p is None or n==0 or abs(r[0]-p[0])>thr*6.3 or abs(r[1]-p[1])>thr*8.3 or abs(r[2]-p[2])>thr*5: last[0]=r
            return last[0]
        g.__defaults__=(f,[None])
        new.append((inten,name,g,step,per))
    act[:]=new
for _sc,_t in ((F,1.3),(R,1.6),(C,1.6),(B,1.6)): _hold(_sc,_t)
