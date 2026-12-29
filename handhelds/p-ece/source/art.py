# art.py : every picture of the show, drawn for the P/ECE's 128 by 88 points in four shades.
# Places, sizes, movements and timing come from the Dreamcast version (tools/show/show.npz); the pictures are drawn here.
# A picture is a list: ('s',figure,x,y) sets a figure, ('l',shade,x0,y0,x1,y1) draws a line, ('g',ops) is a group that many pictures share.
# 0 light, 3 dark, -1 lets what is behind show.
import os,math,numpy as np
from draw import *
H=os.path.dirname(os.path.abspath(__file__))
def near(n):
    for p in (H+"/../../../tools/show/"+n,H+"/../../../../tools/show/"+n,H+"/../tools/show/"+n):
        if os.path.exists(p): return p
    return os.environ[n.split(".")[0].upper()]
Z=np.load(near("show.npz")); Z={k:Z[k] for k in Z.files}
NOTES=np.load(near("notes.npz")); VA=NOTES["va"]
W,HT=128,88
RATE=60; TITLE=240; SLOT=630; SHOWN=TITLE+4*SLOT; STEPS=600
def R(v): return int(math.floor(v+.5))
def odd(v): return int(v)|1
def at(name,s): v=Z[name][min(s,len(Z[name])-1)]; return float(v[0]),float(v[1]),float(v[2])
def P(name,s): x,y,sz=at(name,s); return R(x*W/640),R(y*HT/480),sz
CACHE={}
def cached(f):
    def g(*a):
        k=(f.__name__,)+a
        if k not in CACHE:
            CACHE[k]=f(*a)
            if isinstance(CACHE[k],np.ndarray): CACHE[k].setflags(write=False)
        return CACHE[k]
    return g
class Pic:
    def __init__(s,bg=None): s.ops=[] if bg is None else [('s',bg,0,0)]
    def spr(s,g,x,y):
        h,w=g.shape
        if x<W and y<HT and x+w>0 and y+h>0: s.ops.append(('s',g,x,y))
    def mid(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]//2)
    def stand(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]+1)
    def line(s,x0,y0,x1,y1,v): s.ops.append(('l',v,x0,y0,x1,y1))
    def group(s,ops): s.ops.append(('g',ops))

# ------------------------------------------------------------------ letters: 3 by 5 (M and W 5 wide), own
FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|J 1 1 1 5 2|K 5 5 6 5 5|L 4 4 4 4 7|N 6 5 5 5 5|O 2 5 5 5 2|P 6 5 6 4 4|Q 2 5 5 6 3|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|X 5 5 2 5 5|Y 5 5 2 2 2|Z 7 1 2 4 7|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|. 0 0 0 0 2|/ 1 1 2 4 4|= 0 7 0 7 0|% 5 1 2 4 5|  0 0 0 0 0""".split("|")}
FONT["M"]=[17,27,21,17,17]; FONT["W"]=[17,17,21,21,10]
def wide(c): return 5 if c in "MW" else 3
def width(s): return sum(wide(c)+1 for c in s)-1
def text(g,x,y,s,v):
    for c in s:
        w=wide(c)
        for j in range(5):
            for i in range(w):
                if FONT[c][j]>>(w-1-i)&1: dot(g,x+i,y+j,v)
        x+=w+1
def centre(g,y,s,v): text(g,(g.shape[1]-width(s))//2,y,s,v)

# ------------------------------------------------------------------ how far the scene is: the small bar at the top right
@cached
def bar(n):
    g=grid(26,4,3); rect(g,1,1,24,2,2); rect(g,1,1,n,2,0) if n else None; return g
def progress(p,i): p.spr(bar(min(24,i*25//SLOT)),99,3)

# ------------------------------------------------------------------ cats
MX,MY=-.23,.17 # where the open mouth is, from the middle of the head, in head widths
@cached
def maw(w):
    """a great open mouth: lips, teeth, the dark inside"""
    W0=R(w*.56)+3; H0=R(w*.52)+3; cx,cy=W0/2,H0/2; rx,ry=W0/2-.5,H0/2-.5
    t=max(1.0,w*.06)
    q=Paint(W0,H0); q.ell(cx,cy,rx,ry,3); q.ell(cx,cy,rx-.9,ry-.9,0 if w<16 else 1); q.ell(cx,cy,rx-.9-t,ry-.9-t,3)
    if w>=22: q.ell(cx,cy+ry*.42,rx*.45,ry*.2,2)
    g=q.done().copy()
    if w>=18:
        n=3 if w<32 else 5
        for k in range(-(n//2),n//2+1):
            u=k/(n/2+.3); d=(ry-1-t)*math.sqrt(max(0,1-u*u))
            tx=R(cx+u*(rx-1-t))
            dot(g,tx-1,R(cy-d),0); dot(g,tx,R(cy-d),0); dot(g,tx-1,R(cy+d)-1,0); dot(g,tx,R(cy+d)-1,0)
    return g
# coat: body shade, second shade (stripes, shadow), light (muzzle, shine), outline
COATS={"orange":(1,2,0,3),"grey":(2,3,1,3),"white":(0,1,0,3),"dark":(3,2,2,1),"silver":(1,2,0,3)}
NAMES=("orange","grey","white","dark")
def whiskers(g,cx,cy,w,v):
    """seven strings: four on the right, three on the left, the low one of the right side heavier (the gold one)"""
    for sx,rows in ((-1,((-.02,-.10),(.07,.07),(.15,.25))),(1,((-.04,-.14),(.03,-.01),(.10,.13),(.17,.30)))):
        if w<24: rows=rows[::2] if sx<0 else (rows[0],rows[3])
        for k,(a,b) in enumerate(rows):
            x0=cx+sx*w*.24; y0=cy+w*(a+.10); x1=cx+sx*w*.72; y1=cy+w*(b+.10)
            line(g,R(x0),R(y0),R(x1),R(y1),v)
            if sx>0 and k==len(rows)-1 and w>=28: line(g,R(x0),R(y0)+1,R(x1),R(y1)+1,3)
TINY={ 5:"3...3/3BBB3/BeBeB/BLLLB/.333.",
       7:"3.....3/33...33/3BBBBB3/BeeBeeB/BBLLLBB/BL3LLBB/.33333.",
       9:"3.......3/33.....33/3B3333B3./3BBBBBBB3/3eeBBBee3/3e3BBBe33/3BLL2LLB3/.3LLLLL3./..33333.."}
@cached
def head(w,coat,shut,mouth):
    """a cat's head w points wide. mouth: wide open, the next cat comes out of it"""
    base,dark,light,edge=COATS[coat]; ink=1 if coat=="dark" else 3
    if w<=9:
        rows=TINY[9 if w>=9 else 7 if w>=7 else 5].split("/"); n=max(map(len,rows)); g=grid(n,len(rows))
        key={"3":edge,"B":base,"L":light,"e":0 if coat in("grey","dark") else 3,"2":2}
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c in key: g[j,i]=key[c]
        return g
    hh=R(w*.92); W0=R(w*1.5)|1; H0=hh+R(w*.14)+1
    ox=(W0-w)//2; cx=ox+w/2; top=R(w*.2); cy=top+(hh-top)/2+1; ry=(hh-top)/2+1
    p=Paint(W0,H0)
    for s in (-1,1):
        p.poly([(cx+s*w*.47,cy-ry*.25),(cx+s*w*.44,0),(cx+s*w*.06,cy-ry*.85)],base)
        if w>=16: p.poly([(cx+s*w*.39,cy-ry*.55),(cx+s*w*.38,top*.55),(cx+s*w*.19,cy-ry*.8)],dark if coat!="dark" else 1)
    p.ell(cx,cy,w/2,ry,base)
    for s in (-1,1): p.ell(cx+s*w*.3,cy+ry*.3,w*.22,ry*.45,base)
    if w>=20:
        for dx in (-.12,0,.12): p.line([(cx+dx*w,cy-ry+1),(cx+dx*w,cy-ry*.55)],dark,max(1,w*.045))
        for s in (-1,1):
            for k in (0,1): p.line([(cx+s*w*.49,cy+ry*(.02+.22*k)),(cx+s*w*.37,cy+ry*(.08+.2*k))],dark,max(1,w*.04))
    # muzzle
    for s in (-1,1): p.ell(cx+s*w*.11,cy+ry*.42,w*.15,w*.11,light)
    if w>=26: p.ell(cx,cy+ry*.68,w*.11,w*.07,light)
    g=p.done(); g=outline(g,edge)[1:-1,1:-1].copy()
    ew=max(1.5,w*.13); eh=max(1.2,w*.085); ey=cy-ry*(.34 if mouth else .10); cx=cx+(w*.09 if mouth else 0)
    for s in (-1,1):
        ex=cx+s*w*.21
        if shut:
            line(g,R(ex-ew),R(ey),R(ex),R(ey+1),ink); line(g,R(ex),R(ey+1),R(ex+ew),R(ey),ink); continue
        if w>=24:
            q=Paint(W0,H0)
            q.ell(ex,ey,ew+1,eh+1.1,3); q.ell(ex,ey,ew,eh+.3,0)
            q.ell(ex+.3,ey+eh*.15,max(1.1,eh*.9),eh+.3,2); q.ell(ex+.3,ey+eh*.15,max(.8,eh*.5),eh*.85,3)
            q.rect(ex-ew-2,ey-eh-4,ex+ew+2,ey-eh*.25,-1)
            stamp(g,q.done(),0,0)
            line(g,R(ex-ew),R(ey-eh*.25)-1,R(ex+ew),R(ey-eh*.25)-1,3)
            dot(g,R(ex-1),R(ey+eh*.2),0)
        else:
            x=int(ex-1); y=R(ey)
            rect(g,x-1,y-1,x+2,y-1,ink); rect(g,x,y,x+1,y+1,0); dot(g,x+1,y,3); dot(g,x+1,y+1,3)
            if w>=16: dot(g,x-1,y,0); dot(g,x-1,y+1,0)
    # nose and mouth
    ny=cy+ry*(-.02 if mouth else .24); nx=int(cx); nyy=R(ny)
    if w>=20: rect(g,nx-1,nyy,nx+1,nyy,3); dot(g,nx,nyy+1,3)
    else: rect(g,nx-1,nyy,nx,nyy,3)
    if mouth:
        m=maw(w); stamp(g,m,ox+R(w*MX)-m.shape[1]//2+w//2,R(cy+w*MY)-m.shape[0]//2)
    elif w>=14:
        line(g,nx,nyy+2,nx-R(w*.1),nyy+2+1,ink); line(g,nx,nyy+2,nx+R(w*.1),nyy+2+1,ink)
    if w>=14: whiskers(g,int(cx),R(cy),w,1 if coat=="dark" else (3 if coat=="white" else 0))
    return g
@cached
def lip(w):
    """the front of the lower lip, drawn over what comes out of the mouth"""
    g=maw(w).copy(); h=g.shape[0]; g[:h*2//3]=-1
    r=g.shape[1]/2; yy,xx=np.mgrid[0:h,0:g.shape[1]]
    g[((xx-r+.5)/(r*.6))**2+((yy-h/2+.5)/(h*.29))**2<1]=-1
    return g
@cached
def paw(w,coat):
    base,dark,light,edge=COATS[coat]
    p=Paint(w,w+1); p.ell(w/2,w/2,w/2,w*.45,base); p.ell(w/2,w*.7,w*.45,w*.32,light if coat!="dark" else base)
    g=outline(p.done(),edge)
    if w>=6:
        for x in range(1,3): line(g,x*(w+2)//3,w*2//3+1,x*(w+2)//3,w,3 if coat!="dark" else 1)
    return g
NECKH=6
@cached
def neck(w,coat,ph):
    """a piece of a cat's long body, set one under the other"""
    base,dark,light,edge=COATS[coat]
    g=grid(w+2,NECKH,base)
    hi=light if coat!="dark" else 2
    for y in range(NECKH):
        g[y,0]=g[y,w+1]=edge
        for x in range(1,w+1):
            u=(x-.5)/w
            if u>.7: g[y,x]=dark
            if u>.88 and coat=="grey": g[y,x]=3
            if .14<u<.36 and coat in("orange","white") and (x+y)%2==0: g[y,x]=hi
            if coat=="orange" and (y+ph*3)%6<2 and u>.3: g[y,x]=2
            if coat=="grey" and (x*3+(y+ph*3)*5)%13==0: g[y,x]=1
            if coat=="dark" and (x*5+(y+ph*3)*3)%13==0: g[y,x]=2
            if coat=="white" and u>.86: g[y,x]=2
    return g

# ------------------------------------------------------------------ a screen with a tired eye
@cached
def screen(w,look,shut,face=1):
    h=R(w*1.04); p=Paint(w+3,h+2)
    p.poly([(.5,2),(w+1,0),(w+2.5,h),(2,h+2)],3); p.poly([(1.5,3),(w,1),(w+1.5,h-1),(3,h+1)],face)
    g=p.done().copy()
    cx=(w+3)/2; cy=(h+2)/2+.3; rx=w*.40; ry=w*.22
    q=Paint(w+3,h+2)
    top=[(cx-rx+2*rx*k/12,cy-ry*math.sin(math.pi*k/12)) for k in range(13)]
    bot=[(cx+rx-2*rx*k/12,cy+ry*.85*math.sin(math.pi*k/12)) for k in range(13)]
    if shut:
        q.line(bot[::-1],3,1.1)
        for k in (3,6,9): q.line([bot[::-1][k],(bot[::-1][k][0],bot[::-1][k][1]+w*.1)],3,.9)
    else:
        q.poly(top+bot,3)
        q.poly([(cx+(x-cx)*.86,cy+(y-cy)*.72) for x,y in top+bot],0)
        lx=cx+look*w*.05
        q.ell(lx,cy,ry*.9,ry*.9,3); q.ell(lx,cy,ry*.66,ry*.66,2); q.ell(lx,cy,ry*.34,ry*.34,3)
    stamp(g,q.done(),0,0)
    if not shut and w>=14: lx=cx+look*w*.05; dot(g,int(lx-ry*.35),int(cy-ry*.35),0)
    return g
@cached
def stagescreen(look,shut):
    """one of the four screens behind the band: the same tired eye, made for 13 points"""
    g=grid(14,13,3); rect(g,1,1,12,11,1); rect(g,2,1,12,1,0)
    if shut:
        for y,row in enumerate(("333.......333","..3333333333.","...3..3..3...")):
            for x,c in enumerate(row):
                if c=="3": dot(g,x,5+y,3)
        return g
    for y,row in enumerate(("....33333....","..330000033..",".30000000003.","3000000000003",".30000000003.","..330000033..","....33333....")):
        for x,c in enumerate(row):
            if c!=".": dot(g,x+(1 if x<7 else 0),3+y,int(c))
    lx=7+look*2
    rect(g,lx-2,4,lx+1,8,2); rect(g,lx-1,5,lx,7,3); dot(g,lx-2,4,0); dot(g,lx+1,4,0); dot(g,lx-2,8,0); dot(g,lx+1,8,0); dot(g,lx-1,5,0)
    line(g,3,3,11,3,3)
    return g
@cached
def mote(v,big):
    g=grid(3,3); dot(g,1,1,v)
    if big: dot(g,0,1,v); dot(g,2,1,v); dot(g,1,0,v); dot(g,1,2,v)
    return g
@cached
def haze(w,h,v,seed):
    """a wisp of smoke: points far apart, more in its middle"""
    r=np.random.default_rng(seed); g=grid(w,h); y,x=np.mgrid[0:h,0:w]
    d=((x-w/2)/(w/2))**2+((y-h/2-np.sin(x/6)*h*.18)/(h*.36))**2
    g[(d<1)&((x+2*y)%4==0)&((y%2)==0)&(r.random((h,w))<1.0-d)]=v; return g

# ------------------------------------------------------------------ title
LOGO={"P":"XXXXX./XX..XX/XX..XX/XXXXX./XX..../XX..../XX....",
      "u":"....../....../XX..XX/XX..XX/XX..XX/XX..XX/.XXXXX",
      "r":"...../...../XX.XX/XXXX./XX.../XX.../XX...",
      "M":"XX...XX/XXX.XXX/XXXXXXX/XX.X.XX/XX...XX/XX...XX/XX...XX",
      "a":"....../....../.XXXX./....XX/.XXXXX/XX..XX/.XXXXX",
      "k":"XX..../XX..../XX..XX/XX.XX./XXXX../XX.XX./XX..XX"}
def logo(g,y):
    gap=1; lw=sum(len(LOGO[c].split("/")[0])+gap for c in "PurMark")-gap
    q=grid(lw,7); x=0; mx=0
    for c in "PurMark":
        rows=LOGO[c].split("/")
        if c=="M": mx=x
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch=="X": q[j,x+i]=0 if j<4 else 1
        x+=len(rows[0])+gap
    rowmap=[0,0,1,2,2,3,4,4,5,6,6]                  # half as tall again
    big=q[rowmap]; x0=(W-lw)//2
    stamp(g,outline(outline(big,2),3),x0-2,y-2)
    # the cat's ears on the M
    for x,d in ((x0+mx,0),(x0+mx+4,1)):
        for k in range(3): line(g,x+(0 if d==0 else 2-k),y-3+k,x+(k if d==0 else 2),y-3+k,0)
        dot(g,x+1,y-1,1)
@cached
def title_bg():
    g=grid(W,HT,3)
    blend(g,30,88,3,2)
    logo(g,3)
    centre(g,16,"EMULATION BENCHMARKS",0)
    console=grid(width("P/ECE"),5); text(console,0,0,"P/ECE",0)
    big=np.repeat(console[[0,0,1,2,3,3,4]],2,1); stamp(g,big,(W-big.shape[1])//2,66)
    centre(g,75,"YOU ARE BEING MEASURED",0)
    text(g,2,82,"VERSION 3",0)
    g[65:88][g[65:88]==2]=3            # quiet ground behind the words
    return g
@cached
def mascot(blink,beat):
    """the orange cat of the title, the measuring tape round its head, its eyes heavy"""
    w,h=50,43; p=Paint(w,h); c=25   # the top two lines are cut off at the end
    for s in (-1,1):
        p.poly([(c+s*21.5,20),(c+s*20,2),(c+s*5,11)],1); p.poly([(c+s*17.5,15),(c+s*17,6),(c+s*9,11)],2)
    p.ell(c,25.5,21,16.5,1)
    for s in (-1,1):
        p.ell(c+s*14,31,9.5,9,1)
        for k in (0,1): p.line([(c+s*23,28+k*4),(c+s*18,28.5+k*3.5)],2,1.1)
    for dx in (-4,0,4): p.line([(c+dx,10),(c+dx,15)],2,1.2)
    for s in (-1,1): p.ell(c+s*5,33,6,4.6,0)
    p.ell(c,38,4.5,2.8,0)
    g=outline(p.done(),3)[1:-1,1:-1].copy()
    ey=23
    for s in (-1,1):
        x=c+s*10-(1 if s<0 else 0); x=c-11 if s<0 else c+10
        # a heavy eye: white, a green-grey iris, the lid low over it
        rect(g,x-4,ey-2,x+4,ey+3,2)
        if blink:
            rect(g,x-4,ey-2,x+4,ey+2,1); line(g,x-4,ey+2,x+4,ey+2,3); line(g,x-3,ey+3,x+3,ey+3,2)
        else:
            rect(g,x-3,ey,x+3,ey+3,0); rect(g,x-1,ey,x+2,ey+3,2); rect(g,x,ey+1,x+1,ey+2,3)
            rect(g,x-4,ey-2,x+4,ey-1,1); line(g,x-4,ey,x+4,ey,3)
            line(g,x-2,ey+4,x+2,ey+4,3); dot(g,x-1,ey+1,0)
        line(g,x-4,ey-3,x+4,ey-3,3)
    rect(g,c-2,29,c+1,29,3); rect(g,c-1,30,c,30,3)
    for x,y in ((c-1,31),(c-1,32),(c-2,33),(c-3,34),(c-4,34),(c-5,34),(c-6,33),(c,31),(c,32),(c+1,33),(c+2,34),(c+3,34),(c+4,34),(c+5,33)): dot(g,x,y,3)
    for s in (-1,1):
        for dx,dy in ((5,31),(7,33),(9,31)): dot(g,c+s*dx-(1 if s<0 else 0),dy,2)
    # the measuring tape: light, black marks, its end standing out
    q=Paint(w,h); q.poly([(0,14.5),(c,13),(w,11),(w,17),(c,19),(0,20.5)],0); o=outline(q.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    for x in range(2+beat,w-1,3):
        t=R(15-3.6*x/w)
        line(g,x,t,x,t+(3 if (x-beat)%9==2 else 1),3)
    return g[2:]
def title(n):
    s=n*60//RATE
    p=Pic(title_bg())
    w=(n//30)&1
    x0,y0=39,23
    # seven whiskers: four on the right, the low one gold; three on the left
    for a,b in ((51,45+w),(54,54),(57,62-w)): p.line(45,a,14,b,0)
    for a,b in ((50,43+w),(52,50),(55,57)): p.line(83,a,111,b,0)
    for d,v in ((0,0),(1,1),(2,3)): p.line(83,57+d,113,62+d-w,v)
    p.spr(mascot(120<=s<132,(n//16)%3),x0,y0)
    return p

# ------------------------------------------------------------------ FLIGHT: a chain of cats, each falling upward out of the one below
def ground_y(x): return 65+R(1.8*math.sin(x*.07)+1.2*math.sin(x*.17+2))
@cached
def flight_bg():
    g=grid(W,HT,3)
    blend(g,11,34,3,2)
    g[34:]=2
    blend(g,46,57,2,1)
    g[57:]=1
    r=np.random.default_rng(3)
    for k in range(20):                                    # long thin clouds
        x=int(r.integers(0,W)); y=int(r.integers(16,52)); n=int(r.integers(8,24))
        v=int(g[y,min(W-1,x)]); v=max(0,v-1) if k&1 else min(3,v+1)
        for j in range(2):
            for i in range(n-j*6):
                if (x+i+y+j)&1==0 or j==0: dot(g,x+i+j*3,y+j,v)
    # the far hills: round sleeping heads along the horizon
    for x,y,rr in ((4,57,7),(18,58,6),(30,57,8),(77,58,6),(89,56,8),(104,57,6),(119,55,8)):
        p=Paint(W,HT); p.ell(x,y,rr,rr*1.05,1)
        for s in (-1,1): p.poly([(x+s*rr*.95,y-rr*.3),(x+s*rr*.8,y-rr*1.3),(x+s*rr*.2,y-rr*.9)],1)
        stamp(g,outline(p.done(),2)[1:-1,1:-1],0,0)
        for s in (-1,1):
            for i in (-1,0,1): dot(g,x+s*rr//2+i,y-rr//3+(1 if i==0 else 0),2)
    for x in range(W):
        y=ground_y(x); g[y:,x]=1; g[y,x]=2
    for k in range(110):                                   # the tongue-pink land
        x=int(r.integers(0,W-2)); y=int(r.integers(69,87)); v=2 if k%3 else 0
        dot(g,x,y,v); dot(g,x+1,y,v)
    return g
@cached
def speaker(w,h,beat,side):
    """a loudspeaker box, seen a little from the side"""
    d=max(2,w//5); p=Paint(w+d,h+d//2+1)
    if side<0: face=(d,d//2,w+d,h+d//2); p.poly([(0,0),(d,d//2),(d,h+d//2),(0,h)],3); p.poly([(0,0),(w,0),(w+d,d//2),(d,d//2)],1)
    else: face=(0,d//2,w,h+d//2); p.poly([(w,d//2),(w+d,0),(w+d,h),(w,h+d//2)],3); p.poly([(d,0),(w+d,0),(w,d//2),(0,d//2)],1)
    x0,y0,x1,y1=face
    p.rect(x0,y0,x1,y1,3); p.rect(x0+1,y0+1,x1-1,y1-1,2)
    g=outline(p.done(),3)
    cx=(x0+x1)/2+1
    n=2 if h>w*1.25 else 1
    for k in range(n):
        cy=y0+(y1-y0)*(k+.5)/n+1; rr=min(w-1,(h-1)/n)*.42
        q=Paint(g.shape[1],g.shape[0])
        rb=rr*(1.1 if beat else 1)
        q.ell(cx,cy,rb,rb,3); q.ell(cx,cy,rb*.7,rb*.7,1 if beat else 2); q.ell(cx,cy,rb*.34,rb*.34,3)
        stamp(g,q.done(),0,0)
    return g
# x of the middle, y of the foot, width, height, side seen: the land of loudspeakers, the far ones first
SPEAKERS=((5,64,8,9,1),(16,63,6,7,1),(26,65,8,10,1),(35,63,6,7,1),(44,65,7,8,1),(84,65,7,8,-1),(93,63,6,7,-1),(102,65,8,11,-1),(114,63,7,8,-1),(124,65,8,9,-1),
          (2,72,11,13,1),(15,69,9,10,1),(31,73,11,9,1),(41,70,7,7,1),(87,70,9,8,-1),(98,74,12,11,-1),(113,70,8,10,-1),(127,75,12,13,-1),
          (8,83,13,11,1),(26,79,10,9,1),(102,83,12,9,-1),(120,86,14,12,-1))
@cached
def mound():
    p=Paint(96,13); p.ell(48,14,47,12.5,1); g=outline(p.done(),2)
    r=np.random.default_rng(5)
    for k in range(40):
        x=int(r.integers(10,86)); y=int(r.integers(5,13))
        if g[y,x]==1: dot(g,x,y,2 if k%3 else 0)
    return g
@cached
def speakers(sway,beat,front):
    p=Pic()
    for k,(x,y,w,h,side) in enumerate(SPEAKERS):
        if (y>=78)==front: p.stand(speaker(w,h,(beat+k)&1,side),x+sway*(2 if y>68 else 1),y)
    return p.ops
def flight(i,s):
    cam=at("0/eye0",s)[0]; sway=max(-2,min(2,R((cam-490)*.19)))
    T=s/60
    p=Pic(flight_bg())
    for k in range(6):
        x=(k*43+9-i*(1+k%3)//22)%132-2; y=(k*23+5-i*(1+k%2)//16)%50+2
        p.spr(mote(1 if k%3 else 0,k%4==0),x,y)
    ex,ey,sz=P("0/eye0",s); ew=odd(R(sz*.225))
    for x0 in (ex-ew//2+2,ex+ew//2-2): p.line(x0,0,x0,max(0,ey-ew//2),1)
    for x0,x1 in ((49,45),(66,67),(80,85),(118,126)): p.line(x0+sway,0,x1+sway,ground_y((x1+sway)%W)-3,1)
    beat=(i//16)&1
    p.group(speakers(sway,beat,False))
    p.mid(screen(ew,R(math.sin(T*.6)*1.6),(i%140)>=132),ex,ey)
    cats=[]
    for k in range(6):
        x,y,sz=at("0/cat%d"%k,s)
        w=max(5,min(47,odd(R(sz*.50))))
        cats.append((R(x*W/640),R(y*HT/480),w,NAMES[(0,1,2,3,0,2)[k]]))
    for k,(cx,cy,w,coat) in enumerate(cats):
        if cy+w<-8: break
        if k:
            px,py,pw,_=cats[k-1]
            bw=max(3,odd(R(w*.34))); x0=px+R(pw*MX); y0=py+R(pw*(MY+.07)); y1=cy+R(w*.2)
            if y0>y1:
                step=NECKH-1
                n=(y0-y1)//step+1
                for j in range(n+1):
                    u=j/n; y=R(y0+(y1-y0)*u); x=R(x0+(cx-x0)*u+math.sin(u*math.pi)*pw*(.10 if k&1 else -.16))
                    if -NECKH<y<HT: p.spr(neck(bw,coat,j&1),x-(bw+2)//2,y-NECKH//2)
            if pw>=10: m=lip(pw); p.spr(m,px+R(pw*MX)-m.shape[1]//2,py+R(pw*MY)-m.shape[0]//2+1)
        g=head(w,coat,(i+k*74)%166>=158,True)
        p.mid(g,cx,cy)
        if w>=16:
            q=paw(max(4,w//4),coat)
            for sx in (.05,.36): p.mid(q,cx+R(w*sx),cy+R(w*.45))
        if k==0 and cy<74: p.stand(mound(),64+sway,87)
    p.group(speakers(sway,beat,True))
    for k in range(2):
        x=(k*70+i*(k+1)//6)%168-40; y=52+k*15
        p.spr(haze(40,9,0 if k==0 else 1,k),x,y)
    progress(p,i)
    return p

# ------------------------------------------------------------------ RACE: cars driven by smaller cars, on a tongue between teeth
HOR=38
def road_edge(d,y,fx):
    u=(y-HOR)/(87-HOR)
    return fx+(-6 if d<0 else 6)+((9 if d<0 else 120)-(fx+(-6 if d<0 else 6)))*u
def tooth(g,d,u,fx):
    """one tooth standing in its gum at the side of the road; u: 0 far away to 1.25 past us"""
    y=HOR+1+u*(87-HOR+15)
    yy=min(87.,y); x=road_edge(d,yy,fx)+d*(max(0,y-87)*.9)
    h=2+(y-HOR)*.30; w=1.5+(y-HOR)*.17
    p=Paint(W,HT)
    gx=x; s=d
    p.poly([(gx,y),(gx+s*w*1.45,y+h*.12),(gx+s*w*1.45,y+h*.75),(gx,y+h*.45)],2)                  # the gum
    p.poly([(gx+s*w*.08,y-h),(gx+s*w*.95,y-h*.93),(gx+s*w,y+h*.1),(gx+s*w*.08,y+h*.02)],0)       # front
    p.poly([(gx+s*w*.95,y-h*.93),(gx+s*w*1.45,y-h*.72),(gx+s*w*1.45,y+h*.2),(gx+s*w,y+h*.1)],1)  # side
    p.poly([(gx+s*w*.08,y-h),(gx+s*w*.55,y-h*1.12),(gx+s*w*1.45,y-h*.72),(gx+s*w*.95,y-h*.93)],1) # top
    o=outline(p.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    if h>8: line(g,R(gx+s*w*.3),R(y-h*.8),R(gx+s*w*.3),R(y-h*.45),1)
RPH=10; TEETH=9
@cached
def race_bg(fx,ph):
    g=grid(W,HT,3)
    blend(g,14,34,3,2)
    g[34:]=2
    blend(g,46,82,2,3)
    for y in range(HOR,88):
        a=R(road_edge(-1,y,fx)); b=R(road_edge(1,y,fx))
        rect(g,a,y,b,y,1)
        z=230/(y-HOR+5)
        for x in range(max(0,a),min(W,b+1)):
            u=(x-fx)*z/34; v=z*1.9+ph*1.0/RPH*3
            n=math.sin(v*2.1+u*1.3)+math.sin(v*3.7-u*.9+2)+math.sin(u*2.9+v*.4)
            if n>2.1: g[y,x]=0
            elif n<-2.0: g[y,x]=2
        for x in range(max(0,a),min(W,a+1+(y-HOR)//12)): g[y,x]=2
        for x in range(max(0,b-(y-HOR)//12),min(W,b+1)): g[y,x]=2
        dot(g,a,y,3); dot(g,b,y,3)
    for t in range(TEETH+3):
        u=(t+ph/RPH-1)/TEETH
        if u<0 or u>1.3: continue
        u=u**1.55
        for d in (-1,1): tooth(g,d,u,fx)
    return g
@cached
def finish(lift):
    """two thin curved legs that walk, and the chequered cloth they hold up"""
    g=grid(30,20)
    p=Paint(30,20)
    for s,f in ((-1,lift==1),(1,lift==0)):
        x=15+s*11
        foot=18-(1 if f else 0)
        p.line([(15+s*12,5),(x+s*1,8),(x+s*1.3,12),(x,foot)],0,1.6)
        p.ell(x+s*1,foot+.6,2,1.1,0)
    stamp(g,outline(p.done(),3)[1:-1,1:-1],0,0)
    rect(g,2,0,27,7,3)
    for y in range(6):
        for x in range(24): g[y+1,x+3]=0 if (x//3+y//3)%2==0 else 3
    return g
# a car seen from behind. colour: body shade, shadow, light
CARS=((0,1,0),(1,2,0),(2,3,1))
@cached
def car(w,colour):
    b,d,l=CARS[colour]; h=R(w*.82)
    if w<9:
        T={5:"3ddd3/3d3d3/blllb/bbbbb/33.33",7:".ddddd./.d333d./bbdddbb/blllllb/0bbbbb0/ddddddd/33...33"}[7 if w>=7 else 5].split("/")
        g=grid(len(T[0]),len(T))
        for j,r in enumerate(T):
            for i,c in enumerate(r):
                v={"3":3,"d":d,"b":b,"l":l,"0":0}.get(c)
                if v is not None: g[j,i]=v
        return outline(g,3)
    p=Paint(w,h+1)
    def q(x0,y0,x1,y1,v): p.rect(x0*w,y0*h,x1*w,y1*h,v)
    for x in (0,.78): p.ell((x+.11)*w,h*.84,w*.11,h*.17,3)
    p.poly([(w*.2,h*.44),(w*.26,h*.04),(w*.74,h*.04),(w*.8,h*.44)],d)     # cabin frame
    p.poly([(w*.3,h*.4),(w*.33,h*.16),(w*.67,h*.16),(w*.7,h*.4)],3)       # its opening
    p.ell(w*.5,h*.31,w*.11,h*.12,d if colour else 1)                       # the driver
    for s in (-1,1): p.poly([(w*(.5+s*.12),h*.26),(w*(.5+s*.11),h*.11),(w*(.5+s*.01),h*.22)],d if colour else 1)
    p.poly([(w*.08,h*.5),(w*.14,h*.38),(w*.86,h*.38),(w*.92,h*.5),(w*.92,h*.78),(w*.08,h*.78)],b)
    q(.08,.64,.92,.78,d)
    q(.16,.43,.84,.53,l if colour!=2 else 1)
    q(.04,.77,.96,.85,1)
    g=outline(p.done(),3)
    lw=max(1,R(w*.11)); ly=R(h*.6)
    for x in (R(w*.13)+1,w-R(w*.13)-lw+1): rect(g,x,ly,x+lw-1,ly+(1 if w>=16 else 0),0); rect(g,x,ly+(2 if w>=16 else 1),x+lw-1,ly+(2 if w>=16 else 1),3)
    if w>=14: rect(g,R(w*.4)+1,R(h*.68),R(w*.6),R(h*.68)+1,0 if colour!=2 else 2)
    return g
def carw(sz): return max(5,min(27,odd(R(sz*.36))))
def race(i,s):
    fx=79
    ph=(i//4)%RPH
    p=Pic(race_bg(fx,ph))
    for k in range(4):
        x=(k*47+19+i*(1+k%3)//24)%132-2; y=(k*13+4-i//27)%30+2
        p.spr(mote(1,k%3==0),x,y)
    x0,y0,_=P("1/finish0",s)
    p.stand(finish((i//14)&1),x0,y0+4)
    ex,ey,sz=P("1/eye0",s); T=s/60; ew=odd(R(sz*.225))
    p.mid(screen(ew,R(math.sin(T*.57)*1.6),(i%194)>=186),ex,ey-1)
    order=sorted(range(6),key=lambda c:at("1/car%d.0"%c,s)[1])
    for c in order:
        lvl=0; top=None
        while "1/car%d.%d"%(c,lvl) in Z:
            x,y,sz=at("1/car%d.%d"%(c,lvl),s)
            colour=(1,0,2)[int(Z["1/car%d.%d"%(c,lvl)][s][3])%3]
            w=carw(sz)
            if lvl and w<=5 and carw(at("1/car%d.0"%c,s)[2])<9: break
            g=car(w,colour)
            gx=R(x*W/640)-g.shape[1]//2
            bottom=min(HT+3,R(y*HT/480)+R(g.shape[0]*.45))
            p.spr(g,gx,bottom-g.shape[0]); lvl+=1
    progress(p,i)
    return p

# ------------------------------------------------------------------ CROWD: a microphone tells the jokes, its stand is the comedian
def curtain(g,side,wave):
    for y in range(0,70):
        for n in range(36):
            x=n if side==0 else W-1-n
            edge=30+R(1.6*math.sin(y*.09+side*2+wave*math.pi/2)+y*.015)
            if n>edge: continue
            f=(n+1.5*math.sin(y*.08+n*.14+wave*math.pi/2+side*3)*(1 if 3<n<edge-3 else 0))%9
            v=3 if f<3 else 2 if f<4.5 else 1 if f<6 else 2 if f<7.5 else 3
            if n>=edge: v=3
            g[y,x]=v
    top=grid(37,5)
    for k in range(5):
        cx=k*8+2
        for y in range(5):
            for x in range(max(0,cx-4),min(37,cx+5)):
                if y<=4-((x-cx)/2.2)**2: top[y,x]=3
    stamp(g,top,0 if side==0 else W-37,0)
@cached
def crowd_bg(wave):
    g=grid(W,HT,3)
    y,x=np.mgrid[0:HT,0:W]; d=((x-64)/33)**2+((y-29)/31)**2; bz=bayer(HT,W)
    mortar=(y%4==0)|(((x+(y//4)%2*4)%8)==0)
    lit=d+(bz-.5)*.22
    wall=np.where(lit<.30,np.where(mortar,2,1),np.where(lit<.95,np.where(mortar,3,2),np.where(mortar&(bz<.5),2,3)))
    g[4:62,28:100]=wall[4:62,28:100]
    g[62:]=3
    for yy in range(0,31):                                  # the beam from above
        hw=4+yy*.28
        for xx in range(int(64-hw),int(64+hw)+1):
            if (xx+2*yy)%4==0 and yy%2==0 and abs(xx-64)<hw: g[yy,xx]=1 if yy>4 else 2
    for x0,x1 in ((33,5),(96,125)):
        for k in range(30):
            xx=R(x0+(x1-x0)*k/30); yy=R(22-k*.8)
            if k%2==0: dot(g,xx,yy,2); dot(g,xx+1,yy,2)
    p=Paint(W,HT)                                           # the stage: a round wooden floor
    p.ell(64,63,34,8.5,3); p.ell(64,61,34,8,2); p.ell(64,60.5,32,7,1); p.ell(64,60.5,22,4.5,2); p.ell(64,60.5,20,3.8,1); p.ell(64,60.5,11,2.2,2); p.ell(64,60.5,9,1.6,1)
    stamp(g,p.done(),0,0)
    for k in range(-3,4): line(g,64+k*5,61,64+k*11,67 if abs(k)<3 else 64,2) if k else None
    curtain(g,0,wave); curtain(g,1,(wave+2)%4)
    return g
@cached
def comedian(beat):
    """the grey cat that is the microphone's stand, both paws up, on its hind legs"""
    p=Paint(23,28)
    p.line([(14,21),(19,21.5),(21,18+beat),(19.5,15+beat)],1,2.2)
    for s in (-1,1):
        p.line([(11.5+s*3,14),(11.5+s*4.2,7),(11.5+s*2.4,2)],1,2.4)        # arms up
        p.ell(11.5+s*2.4,1.8,1.9,1.7,0)
        p.line([(11.5+s*2.2,20),(11.5+s*2.8,26)],1,2.6)                     # legs
        p.ell(11.5+s*3.4,26.3,2.2,1.4,0)
    p.ell(11.5,17,4,5.5,1); p.ell(11.5,18,2.2,3.4,0)
    g=outline(p.done(),3)
    h=head(13,"silver",False,False)
    stamp(g,h,12-h.shape[1]//2,4)
    for a,b,c,d in ((14,13,21,11),(14,14,21,15),(9,13,2,11),(9,14,3,15)): line(g,a,b,c,d,0)    # its whiskers
    return g
@cached
def mic(mouth,blink):
    """a microphone: a ball of wire with a face, a measuring tape round it, on its handle"""
    p=Paint(19,26)
    p.poly([(7,15),(12,15),(11,25),(8,25)],2); p.rect(8,16,9,24,1); p.rect(6,14,13,17,1)
    p.ell(9.5,8,8.8,8,1); p.ell(8,6.5,5.5,4.8,0)
    g=outline(p.done(),3)[1:-1,1:-1].copy()
    for y in range(0,17):
        for x in range(19):
            u=(x-9)/9; v=(y-8)/8
            if g[y,x] in(0,1) and u*u+v*v<.9:
                lu=math.asin(max(-1,min(1,u/math.sqrt(max(.05,1-v*v))))); lv=math.asin(max(-1,min(1,v)))
                if (lu*2.8+.6)%1<.2 or (lv*2.4+.7)%1<.18: g[y,x]=2
    rect(g,1,10,17,10,0); line(g,1,9,17,9,3); line(g,1,11,17,11,3)      # the tape
    for x in range(3,17,3): dot(g,x,10,3)
    for x in (6,12):
        if blink: line(g,x-1,6,x+1,6,3)
        else: rect(g,x-1,4,x+1,4,3); rect(g,x-1,5,x+1,7,0); rect(g,x,5,x,6,3)
    if mouth:
        rect(g,7,13,11,13+mouth,3); rect(g,8,13+mouth,10,13+mouth,2); dot(g,8,13,0); dot(g,10,13,0)
    else: line(g,7,13,11,13,3); dot(g,6,12,3); dot(g,12,12,3)
    return g
@cached
def laugher(step,open_):
    """the laughter: a great mouth with a brow, on two thin legs, pointing"""
    p=Paint(20,27)
    for d,x in ((step,7),(1-step,12)):
        kx=x+(-3 if d else 1)
        p.line([(x,14),(kx,19),(x+(0 if d else 1),25)],1,1.8)
        p.line([(x+(0 if d else 1),25),(x-3+(0 if d else 1),25.6)],1,1.6)
    p.line([(5,12),(1.5,14-step),(1,12-step*2)],1,1.6); p.ell(1.4,11.5-step*2,1.4,1.4,0)
    p.ell(10,8.5,7.5,8.3,1); p.ell(9.5,8,5.8,6.6,2)
    g=outline(p.done(),3)
    q=Paint(g.shape[1],g.shape[0]); ry=3.2+open_*1.4
    q.ell(10,10,5,ry+1,0); q.ell(10,10,4,ry,3); q.ell(10,10+ry*.6,2.5,ry*.35,2); stamp(g,q.done(),0,0)
    for x in (8,11): dot(g,x,R(10-ry)+1,0); dot(g,x,R(10+ry)-2,0)
    return g
@cached
def floating(big):
    """one of the small eyes that drift off the laughter"""
    g=grid(5,3)
    if big: rect(g,1,0,3,0,0); rect(g,0,1,4,1,0); rect(g,1,2,3,2,0); dot(g,2,1,3)
    else: rect(g,1,1,3,1,0); dot(g,2,1,3)
    return g
@cached
def fan(w,coat,eyes):
    """one of the audience, seen from behind; eyes: it has turned and looks at you"""
    h=R(w*1.0); p=Paint(w+2,h+2)
    cx=(w+2)/2; c=2 if coat==0 else coat
    for s in (-1,1): p.poly([(cx+s*w*.52,h*.6),(cx+s*w*.45,0),(cx+s*w*.08,h*.32)],c)
    p.ell(cx,h*.62,w*.5,h*.4,c)
    p.ell(cx,h*1.14,w*.36,h*.3,c)
    g=outline(p.done(),3)
    m=g.shape[1]//2
    if not eyes:
        for y in range(1,g.shape[0]):                 # light on the upper left edge
            for x in range(m):
                if g[y,x]==c and g[y-1,x]==3 and x%2==0: g[y,x]=max(0,c-1)
        if coat==0 and w>=9:                          # a ginger one: striped
            for x in (-2,0,2): line(g,m+x,R(h*.34),m+x,R(h*.5),1)
    else:
        ey=R(h*.56)
        if w>=11:
            for x in (m-3,m+2): rect(g,x,ey,x+1,ey+1,0); dot(g,x+(1 if x<m else 0),ey+1,3); line(g,x,ey-1,x+1,ey-1,3)
        elif w>=7:
            for x in (m-2,m+1): dot(g,x,ey,0); dot(g,x,ey+1,0)
        else: dot(g,m-2,ey,0); dot(g,m+1,ey,0)
    return g
def audience():
    a=[]
    for i in range(154):
        x,y,sz=at("2/audience%d"%i,0)
        a.append((R(y*HT/480),R(x*W/640),sz,i))
    return sorted(a)
AUD=audience()
def looking(i,k):
    """does this one of the audience look at you? None do, then more and more, then all"""
    s=i
    if s<440: return False
    return (k*41)%97<(s-440)*97//80+8
def fanrow(p,y,x,sz,k,look,hop):
    w=max(5,min(15,odd(R(sz*.16))))
    if x<-w or x>W+w: return
    coat=(0,2,2,0,3,2,0,1,2,3,2)[(k*5+k//7)%11]
    g=fan(w,coat,look)
    p.spr(g,x-g.shape[1]//2,y-g.shape[0]*2//3-hop)
def crowd(i,s):
    p=Pic(crowd_bg((i//16)%4))
    va=float(VA[min(2999,1500+i)])
    bx,by,_=P("2/comedian0.0",s); mx,my,_=P("2/comedian1.0",s)
    for k in range(6):
        x=(k*37+7+i*(1+k%3)//18)%70+29; y=(k*17+3+i*(k%2)//12-i//21)%50+6
        p.spr(mote(1 if k%3 else 0,False),x,y)
    m=0 if va<.02 else 1 if va<.1 else 2
    cat=comedian((i//18)&1)
    cy=by+11-cat.shape[0]
    p.spr(cat,bx-cat.shape[1]//2,cy)
    mc=mic(m,(i%200)>=192)
    gx=(mx+bx)//2 if abs(mx-bx)>2 else mx
    p.spr(mc,gx-mc.shape[1]//2,cy+5-mc.shape[0])
    lx,ly,_=P("2/laughter0",s)
    laugh=lx<138
    for k in range(2):
        x=(k*70+i*(1 if k==0 else -1)//4)%190-45; p.spr(haze(44,10,2 if k else 1,7+k),x,31+k*14)
    T=s/60
    if 3.3<T<5 or T>9.2:                                  # little eyes drift up and away from the laughter
        for k in range(14):
            t=(T*.5+k/14)%1
            if t<.8: p.mid(floating(t<.5),R(104-t*66+math.sin(k*.37)*14),R(36-t*31+math.sin(k*.7+T*.2)*8))
    for c in range(0,len(AUD),11):                        # the audience: eleven at a time make one group
        q=Pic()
        for y,x,sz,k in AUD[c:c+11]:
            if laugh and y>=65: p.group(q.ops); q=Pic(); p.stand(laugher((i//10)&1,(i//6)&1),lx,ly+6-((i//10)&1)); laugh=False
            fanrow(q,y,x,sz,k,looking(i,k),1 if (i//12+k*5)%11==0 else 0)
        p.group(q.ops)
    progress(p,i)
    return p

# ------------------------------------------------------------------ BATTLE: a band plays its own funeral
@cached
def battle_bg():
    g=grid(W,HT,3)
    for x0,x1 in ((6,38),(22,77),(38,13),(54,102),(74,26),(90,115),(106,51),(122,90)):
        for y in range(16,55):
            x=R(x0+(x1-x0)*(y-16)/39)
            if (x+y)%3==0: dot(g,x,y,2)
            if y%5==0: dot(g,x+1,y,2)
    return g
@cached
def truss():
    """the lattice with its lamps, a little lower on the left"""
    g=grid(148,12)
    def yy(x): return R(6-x*4/148)
    for x in range(148):
        dot(g,x,yy(x),1); dot(g,x,yy(x)+4,1); dot(g,x,yy(x)-1,3); dot(g,x,yy(x)+5,3)
    for x in range(0,148,8):
        line(g,x,yy(x)+1,x+4,yy(x+4)+3,1); line(g,x+4,yy(x+4)+3,x+8,yy(x+8)+1,1)
    return g
@cached
def lamp(on):
    g=grid(5,5)
    rect(g,1,0,3,1,3); dot(g,2,1,2)
    if on: rect(g,1,2,3,2,0); dot(g,0,3,1); dot(g,2,3,0); dot(g,4,3,1); dot(g,1,4,1); dot(g,3,4,1)
    else: rect(g,1,2,3,2,2)
    return g
@cached
def cab(beat):
    """one box of the wall of loudspeakers"""
    g=grid(13,15,3); rect(g,1,1,11,13,2); rect(g,2,2,10,12,3)
    p=Paint(13,15)
    rb=4.4+(.5 if beat else 0)
    p.ell(6.5,7.5,rb+.3,rb+.3,2); p.ell(6.5,7.5,rb-.9,rb-.9,3); p.ell(6.5,7.5,rb*.4,rb*.4,1 if beat else 2)
    stamp(g,p.done(),0,0)
    return g
@cached
def walls(sway,beat):
    p=Pic()
    for side in (0,1):
        x0=(-5 if side==0 else 96)+sway
        for cx in range(3):
            for cy in range(4): p.spr(cab((beat+cx+cy+side)&1),x0+cx*12,20+cy*13)
    return p.ops
@cached
def rig(sway,lamps):
    p=Pic()
    p.spr(truss(),-10+sway,10)
    for k in range(17): p.spr(lamp((k+lamps)%3!=0),-4+k*8+sway,16-R((k*8+6)*4/148))
    return p.ops
@cached
def fire(ph):
    g=grid(62,21)
    for x in range(62):
        u=1-abs(x-31)/32
        t=int(7+11*u**.6+3*math.sin(x*.85+ph*2.1)+2*math.sin(x*2.0-ph*4.2))
        t=max(2,min(21,t))
        for y in range(21-t,21):
            d=y-(21-t)
            v=2 if d<5 else 1
            if d<1 and (x+y+ph)&1: continue
            g[y,x]=v
    return g
@cached
def guitar():
    """the giant guitar that stands behind the band"""
    p=Paint(38,56)
    p.poly([(19,0),(23,2),(24,7),(22,10),(16,10),(14,5),(16,1.5)],2)
    for y in (3,6,9): p.ell(13.5,y,1.2,1,0); p.ell(25,y,1.2,1,0)
    p.rect(17,10,21,40,3); p.rect(18,10,20,40,2)
    p.poly([(9,31),(15,38),(19,36),(23,38),(29,31),(31,35),(27,44),(37,55),(28,54),(19,46),(10,54),(1,55),(11,44),(7,35)],2)
    p.poly([(11,35),(16,40),(19,39),(22,40),(27,35),(27,37),(25,43),(29,50),(19,43),(9,50),(13,43),(11,36)],1)
    g=outline(p.done(),3)
    for y in range(12,40,3): line(g,19,y,21,y,0)
    line(g,20,4,20,46,1)
    rect(g,16,42,24,43,0); rect(g,16,46,24,47,3)
    return g
@cached
def pyre():
    """what the guitar stands on"""
    g=grid(33,11)
    rect(g,5,0,27,3,3); rect(g,6,1,26,2,2); line(g,6,1,26,1,1)
    rect(g,1,3,31,7,3); rect(g,2,4,30,6,2); line(g,2,4,30,4,1)
    rect(g,0,7,32,10,3); rect(g,1,8,31,9,1); line(g,1,8,31,8,0)
    return g
@cached
def boards():
    g=grid(148,21,3)
    line(g,0,0,147,0,3); line(g,0,1,147,1,1)
    for y in (6,11,17): line(g,0,y,147,y,2)
    for x in range(3,148,15):
        for a,b in ((2,5),(7,10),(12,16),(18,20)): line(g,(x+a*7)%148,a,(x+a*7)%148,b,2)
    return g
@cached
def candle(ph,tall):
    h=6 if tall else 4
    g=grid(5,h+5)
    rect(g,1,3,3,h+4,3); rect(g,2,4,2,h+3,0)
    fx=2+(0 if ph==0 else 1 if ph==1 else -1)
    dot(g,fx,0,0); rect(g,2,1,2,2,0); dot(g,2,3,1)
    return g
@cached
def kitten(pose,fur,mouth):
    """a kitten hung on a string, its legs out"""
    base,dark,light,edge=COATS[NAMES[fur]]
    edge=3 if fur!=3 else 1
    if fur==3: base=2
    p=Paint(11,12)
    a=1 if pose else -1
    p.line([(5.5,8.5),(7.5+a,11),(9.8,9.5-a)],base,1.2)
    for s in (-1,1):
        p.line([(5.5+s,7),(5.5+s*4.4,6+s*a*1.7)],base,1.6)
        p.line([(5.5+s,9),(5.5+s*2.8,11-s*a)],base,1.6)
    p.ell(5.5,7.6,2.4,2.7,base)
    for s in (-1,1): p.poly([(5.5+s*3.6,3.6),(5.5+s*3.6,0),(5.5+s*.6,1.2)],base)
    p.ell(5.5,3.8,3.7,3,base); p.ell(5.5,5.3,1.8,1.2,light)
    g=outline(p.done(),edge)
    for x in (4,8): dot(g,x,4,3 if base!=3 else 0); dot(g,x,3,0 if base!=0 else 3)
    if mouth: rect(g,5,6,7,6,3); dot(g,6,5,3)
    else: dot(g,6,5,3)
    return g
BODY=("..hhRRfRRhh..",".RRRRRfRRRRR.",".RR.RRRRR.RR.",".RR.RRRRR.RR.",".ff.RRRRR.ff.","....RRRRR....","....RR.RR....","....RR.RR....","....RR.RR....","....RR.RR....","...333.333...")
HEAD=("....hhhhh....","...hhhhhhh...","..hhfffffhh..","..hhf3f3fhh..","..hhfffffhh..","..hhff33fhh..","..hhhfffhhh..")
BANG=("....hhhhh....","..hhhhhhhhh..",".hhhhhhhhhhh.",".hhhfffffhhh.","..hhf3f3fhh..","..hhhfffhhh..",)
@cached
def player(bang,kind):
    """one of the band: long hair, a pale face, black or coloured clothes, a pointed guitar. bang: the head goes down"""
    robe=(3,3,3,3)[kind]; hair=(0,1,2,2)[kind]
    g=grid(17,20)
    key={"h":hair,"f":0,"3":3,"R":robe}
    def paint(rows,y):
        for j,r in enumerate(rows):
            for i,c in enumerate(r):
                if c in key: dot(g,i+2,y+j,key[c])
    paint(BODY,8)
    paint(BANG if bang else HEAD,3 if bang else 1)
    g=outline(g,1 if robe==3 else 3)
    d=1 if kind<2 else -1
    q=Paint(g.shape[1],g.shape[0])
    def m(x): return x if d==1 else g.shape[1]-x
    q.line([(m(9),14),(m(2),10)],0,1.3)                                    # the neck of the guitar
    q.poly([(m(7),12.5),(m(11),14),(m(18),12),(m(14),15),(m(17),19),(m(10),16),(m(7),17),(m(8),14.5)],1)
    o=outline(q.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    for x,y in ((5,12),(12,15)):
        x=int(m(x+(bang if x>8 else 0)))-1; rect(g,x,y,x+1,y+1,0)
    return g
@cached
def cathead_back(w,coat):
    h=R(w*.9); p=Paint(w+2,h+1); cx=(w+2)/2
    for s in (-1,1): p.poly([(cx+s*w*.5,h*.7),(cx+s*w*.44,0),(cx+s*w*.08,h*.35)],coat)
    p.ell(cx,h*.72,w*.5,h*.46,coat)
    g=outline(p.done(),3)
    for s in (-1,1): line(g,R(cx+s*w*.34),R(h*.26),R(cx+s*w*.36),R(h*.45),max(0,coat-1))
    for x in range(3,w-2,3): dot(g,x,h//2+2+(x%2),max(0,coat-1))
    return g
CAND=((4,79,1),(8,81,0),(33,80,0),(38,78,1),(47,81,0),(78,81,0),(88,79,1),(93,80,0),(120,78,1),(124,80,0))
@cached
def candles(sway,ph):
    p=Pic()
    for k,(x,y,tall) in enumerate(CAND): p.stand(candle((ph+k)%3,tall),x+sway,y+2)
    return p.ops
def battle(i,s):
    T=s/60
    cam=at("3/eye0",s)[0]-at("3/eye0",0)[0]
    sway=max(-6,min(6,R(cam*W/640)))
    beat=(i//16)&1
    p=Pic(battle_bg())
    p.group(walls(sway,beat))
    p.spr(fire((i//8)%3),33+sway,49)
    p.group(rig(sway,(i//10)%3))
    p.spr(boards(),-10+sway,67)
    p.spr(pyre(),47+sway,66)
    gu=guitar(); p.spr(gu,64+sway-gu.shape[1]//2,15)
    # the strings, and the kittens that hang on them
    for k in range(7):
        a=P("3/string%d.0"%k,s); b=P("3/string%d.1"%k,s); c=P("3/string%d.2"%k,s)
        kx,ky,_=P("3/kitten%d"%k,s)
        v=(1,1,0,1,1,1,0)[k]
        p.line(a[0],a[1],b[0],b[1],v); p.line(b[0],b[1],c[0],c[1],v); p.line(c[0],c[1],kx,ky,v)
    # the four screens
    for k in range(4):
        x,y,sz=P("3/eye%d"%k,0); w=odd(R(sz*.21))
        v=math.sin(T*.6+k*.4)
        p.mid(stagescreen(1 if v>.3 else -1 if v<-.3 else 0,(i+k*62)%178>=170),x+sway,y)
    for k in range(7):
        kx,ky,_=P("3/kitten%d"%k,s)
        p.mid(kitten(((i//16)+k)&1,(0,1,2,3,2,0,3)[k],(i//22+k*3)%4==0),kx,ky)
    for k in (0,3,1,2):
        x,y,_=P("3/player%d"%k,s)
        pl=player(((i//16)+k)&1,k); p.mid(pl,x+(-2,1,-1,2)[k],y-1)
    p.group(candles(sway,(i//8)%3))
    for k in range(2):
        x=(k*80+i*(1 if k==0 else -1)//4)%190-45; p.spr(haze(50,9,1,11+k),x,69+k*4)
    for k in range(17):
        x=k*8-5+sway+(k*7)%3; w=9+(k*5)%5; y=78+(k*11)%3-(1 if (i//16+k)%5==0 else 0)
        p.spr(cathead_back(w,(1,2,1,1,2,1)[k%6]),x,y)
    progress(p,i)
    return p

# ------------------------------------------------------------------ the result: inside the mouth
@cached
def result_bg():
    g=grid(W,HT,2)
    for x in range(-4,W,14):
        for top in (True,False):
            def y(v): return v if top else 87-v
            p=Paint(W,HT); p.ell(x+6,y(0),8,5,1); stamp(g,p.done(),0,0)
            q=Paint(W,HT); q.poly([(x+1,y(0)),(x+12,y(0)),(x+10,y(6)),(x+6.5,y(8)),(x+3,y(6))],0); stamp(g,outline(q.done(),3)[1:-1,1:-1],0,0)
    for side in (0,1):
        for k in range(3):
            y=16+k*20
            q=Paint(W,HT)
            def x(v): return v if side==0 else 128-v
            q.poly([(x(0),y),(x(6),y+2),(x(7),y+8),(x(6),y+14),(x(0),y+16)],0); stamp(g,outline(q.done(),3)[1:-1,1:-1],0,0)
    rect(g,9,9,118,78,0); rect(g,10,10,117,77,3)
    centre(g,12,"YOU HAVE BEEN MEASURED",0)
    text(g,15,20,"SCENE",1); text(g,73,20,"LOWEST FPS",1); line(g,13,26,114,26,2)
    for k,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE")): text(g,15,29+k*7,n,0)
    text(g,15,57,"CHECK",0)
    centre(g,65,"SPEED % = 4200/SECONDS",1)
    centre(g,72,"THAT IS ALL OF YOU.",1)
    return g
LOWX,LOWY=104,29; CHECKX,CHECKY=39,57; SAYX,SAYY=76,57
@cached
def word(s,v): g=grid(width(s),5); text(g,0,0,s,v); return g

# ------------------------------------------------------------------ the whole show
def picture(n):
    if n<TITLE: return title(n)
    k,i=divmod(n-TITLE,SLOT); s=min(STEPS-1,i*60//RATE)
    if k==0: return flight(i,s)
    if k==1: return race(i,s)
    if k==2: return crowd(i,s)
    return battle(i,s)
def run(g,v,x0,y0,x1,y1):
    """a line as the console draws it: one step along the longer side for every point"""
    dx,dy=abs(x1-x0),abs(y1-y0); sx=1 if x1>=x0 else -1; sy=1 if y1>=y0 else -1; major=max(dx,dy); minor=min(dx,dy); e=major//2
    for i in range(major+1):
        g[y0,x0]=v
        e-=minor; side=e<0
        if side: e+=major
        if dx>=dy: x0+=sx; y0+=sy if side else 0
        else: y0+=sy; x0+=sx if side else 0
def clip(x0,y0,x1,y1):
    def code(x,y): return (x<0)|(x>=W)<<1|(y<0)<<2|(y>=HT)<<3
    for _ in range(8):
        a,b=code(x0,y0),code(x1,y1)
        if not a|b: return (x0,y0,x1,y1)
        if a&b: return None
        c=a or b
        if c&12: y=0 if c&4 else HT-1; x=R(x0+(x1-x0)*(y-y0)/(y1-y0))
        else: x=0 if c&1 else W-1; y=R(y0+(y1-y0)*(x-x0)/(x1-x0))
        if c==a: x0,y0=x,y
        else: x1,y1=x,y
    return None
def compose(ops,g=None):
    if g is None: g=grid(W,HT,0)
    for o in ops:
        if o[0]=="s": stamp(g,o[1],o[2],o[3])
        elif o[0]=="g": compose(o[1],g)
        else:
            c=clip(*o[2:])
            if c: run(g,o[1],*c)
    return g
SHADES=np.array([(255,255,255),(172,170,172),(82,85,82),(0,0,0)],np.uint8)   # as the emulator shows them
def image(g,big=1):
    from PIL import Image
    return Image.fromarray(SHADES[g]).resize((g.shape[1]*big,g.shape[0]*big),Image.NEAREST)
