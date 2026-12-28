# art.py : every picture of the show, drawn for the Game.com's 200 by 160 points in four shades.
# Places, sizes, movements and timing come from the Dreamcast version (tools/show/show.npz); the pictures are drawn here.
# A picture is a list: ('s',figure,x,y) sets a figure (the first one is the whole background), ('l',shade,x0,y0,x1,y1) draws a line.
import os,math,numpy as np
from draw import *
H=os.path.dirname(os.path.abspath(__file__))
def near(n):
    for p in (H+"/../../../tools/show/"+n,H+"/../../../../tools/show/"+n,H+"/../tools/show/"+n):
        if os.path.exists(p): return p
    return os.environ[n.split(".")[0].upper()]
Z=np.load(near("show.npz")); Z={k:Z[k] for k in Z.files}
W,HT=200,160
RATE=30; TITLE=120; SLOT=315; SHOWN=TITLE+4*SLOT; STEPS=600
def R(v): return int(math.floor(v+.5))
def at(name,s): v=Z[name][min(s,len(Z[name])-1)]; return float(v[0]),float(v[1]),float(v[2])
def P(name,s): x,y,sz=at(name,s); return R(x*W/640),R(y*HT/480),sz
CACHE={}
def cached(f):
    def g(*a):
        k=(f.__name__,)+a
        if k not in CACHE:
            CACHE[k]=f(*a); CACHE[k].setflags(write=False)
        return CACHE[k]
    return g
class Pic:
    def __init__(s,bg): s.ops=[('s',bg,0,0)]
    def spr(s,g,x,y): s.ops.append(('s',g,x,y))
    def mid(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]//2)
    def stand(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]+1)
    def line(s,x0,y0,x1,y1,v): s.ops.append(('l',v,x0,y0,x1,y1))

# ------------------------------------------------------------------ how far the scene is: the small bar at the top right
@cached
def bar(n):
    g=grid(40,7,3); rect(g,1,1,38,5,2); rect(g,2,2,1+n,4,0); return g
def progress(p,i): p.spr(bar(min(36,i*37//SLOT)),156,6)

# ------------------------------------------------------------------ cats
MX,MY=-.23,.17 # where the open mouth is, from the middle of the head, in head widths
@cached
def maw(w):
    """a great open mouth: lips, teeth, the dark inside"""
    W0=R(w*.56)+3; H0=R(w*.52)+3; cx,cy=W0/2,H0/2; rx,ry=W0/2-1,H0/2-1
    t=max(1.2,w*.06)
    q=Paint(W0,H0); q.ell(cx,cy,rx,ry,3); q.ell(cx,cy,rx-1,ry-1,1); q.ell(cx,cy,rx-1-t,ry-1-t,3)
    if w>=20: q.ell(cx,cy+ry*.42,rx*.5,ry*.22,2)
    g=q.done().copy()
    if w>=16:
        n=3 if w<30 else 5
        for k in range(-(n//2),n//2+1):
            u=k/(n/2+.3); d=(ry-1-t)*math.sqrt(max(0,1-u*u))
            tx=R(cx+u*(rx-1-t))
            rect(g,tx-1,R(cy-d),tx,R(cy-d)+(1 if w>=36 else 0),0); rect(g,tx-1,R(cy+d)-(2 if w>=36 else 1),tx,R(cy+d)-1,0)
    return g
# coat: body shade, second shade (stripes, shadow), light (muzzle, shine), outline
COATS={"orange":(1,2,0,3),"grey":(2,3,1,3),"white":(0,1,0,3),"dark":(3,2,2,1),"silver":(1,2,0,3)}
NAMES=("orange","grey","white","dark")
def whiskers(g,cx,cy,w,v,gold):
    """seven strings: four on the right, three on the left, the low one of the right side gold and heavier"""
    for sx,rows in ((-1,((-.02,-.10),(.07,.07),(.15,.25))),(1,((-.04,-.14),(.03,-.01),(.10,.13),(.17,.30)))):
        for k,(a,b) in enumerate(rows):
            x0=cx+sx*w*.20; y0=cy+w*(a+.10); x1=cx+sx*w*.72; y1=cy+w*(b+.10)
            c=gold if sx>0 and k==3 else v
            line(g,R(x0),R(y0),R(x1),R(y1),c)
            if c==gold and w>=30: line(g,R(x0),R(y0)+1,R(x1),R(y1)+1,3)
@cached
def head(w,coat,shut,mouth):
    """a cat's head w points wide. mouth: wide open, the next cat comes out of it"""
    base,dark,light,edge=COATS[coat]; ink=1 if coat=="dark" else 3
    hh=R(w*.92); W0=R(w*1.5)|1; H0=hh+R(w*.14)
    ox=(W0-w)//2; cx=ox+w/2; top=R(w*.2); cy=top+(hh-top)/2+1; ry=(hh-top)/2+1
    p=Paint(W0,H0)
    for s in (-1,1):
        p.poly([(cx+s*w*.47,cy-ry*.25),(cx+s*w*.43,0),(cx+s*w*.08,cy-ry*.85)],base)
        if w>=14: p.poly([(cx+s*w*.39,cy-ry*.55),(cx+s*w*.38,top*.5),(cx+s*w*.19,cy-ry*.8)],dark if coat!="dark" else 1)
    p.ell(cx,cy,w/2,ry,base)
    for s in (-1,1): p.ell(cx+s*w*.3,cy+ry*.3,w*.22,ry*.45,base)
    if w>=18:
        for dx in (-.11,0,.11): p.poly([(cx+dx*w-w*.028,cy-ry+1),(cx+dx*w+w*.028,cy-ry+1),(cx+dx*w,cy-ry*.55)],dark)
        for s in (-1,1):
            for k in (0,1): p.line([(cx+s*w*.49,cy+ry*(.02+.22*k)),(cx+s*w*.37,cy+ry*(.08+.2*k))],dark,max(1,w*.035))
        p.ell(cx,cy-ry*.62,w*.13,ry*.1,light if coat!="dark" else base)
    # muzzle
    for s in (-1,1): p.ell(cx+s*w*.11,cy+ry*.42,w*.15,w*.11,light)
    if w>=26: p.ell(cx,cy+ry*.68,w*.11,w*.07,light)
    g=p.done(); g=outline(g,edge)[1:-1,1:-1].copy()
    # heavy eyes, a lid low over each; with its mouth open the head is tipped back: eyes and nose move up and right
    ew=max(1.5,w*.13); eh=max(1.2,w*.085); ey=cy-ry*(.34 if mouth else .10); face=cx; cx=cx+(w*.09 if mouth else 0)
    for s in (-1,1):
        ex=cx+s*w*.21
        if shut:
            line(g,R(ex-ew),R(ey),R(ex),R(ey+1),ink); line(g,R(ex),R(ey+1),R(ex+ew),R(ey),ink); continue
        if w>=16:
            q=Paint(W0,H0)
            q.ell(ex,ey,ew+1,eh+1.2,3); q.ell(ex,ey,ew,eh+.3,0)
            q.ell(ex+.3,ey+eh*.15,max(1.2,eh*.95),eh+.3,2); q.ell(ex+.3,ey+eh*.15,max(.8,eh*.5),eh*.85,3)
            q.rect(ex-ew-2,ey-eh-4,ex+ew+2,ey-eh*.25,-1)
            stamp(g,q.done(),0,0)
            line(g,R(ex-ew-1),R(ey-eh*.25)-1,R(ex+ew),R(ey-eh*.25)-1,3)
            if w>=30:
                line(g,R(ex-ew),R(ey-eh*.25)-2,R(ex+ew-1),R(ey-eh*.25)-2,dark if coat!="dark" else 1)
                line(g,R(ex-ew),R(ey+eh+3),R(ex+ew),R(ey+eh+3),dark if coat!="dark" else 1)
                dot(g,R(ex-1),R(ey+eh*.2),0)
        else:
            rect(g,R(ex-1.5),R(ey),R(ex+.5),R(ey)+1,0); line(g,R(ex-1.5),R(ey)-1,R(ex+1.5),R(ey)-1,ink); dot(g,R(ex),R(ey),3); dot(g,R(ex),R(ey)+1,3)
    # nose and mouth
    ny=cy+ry*(-.02 if mouth else .24); nw=max(1,w*.07)
    q=Paint(W0,H0); q.poly([(cx-nw,ny),(cx+nw,ny),(cx,ny+nw*1.2)],2 if coat!="grey" else 0); n=q.done(); stamp(g,outline(n,3)[1:-1,1:-1],0,0)
    if mouth and w>=10:
        stamp(g,maw(w),ox+R(w*MX)-maw(w).shape[1]//2+w//2,R(cy+w*MY)-maw(w).shape[0]//2)
    elif w>=14:
        my=ny+nw*1.2
        line(g,R(cx),R(my),R(cx),R(my+w*.04),ink)
        for s in (-1,1):
            line(g,R(cx),R(my+w*.04),R(cx+s*w*.08),R(my+w*.09),ink); line(g,R(cx+s*w*.08),R(my+w*.09),R(cx+s*w*.17),R(my+w*.03),ink)
    if w>=16:
        for s in (-1,1):
            for k in (-1,0,1):
                if not mouth: dot(g,R(cx+s*(w*.11+k*2)),R(cy+ry*.42+(k&1)),dark if coat!="dark" else 3)
    if w>=12: whiskers(g,R(cx),R(cy),w,1 if coat=="dark" else (3 if coat=="white" else 0),0)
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
    for x in range(1,3): line(g,x*(w+2)//3,w*2//3,x*(w+2)//3,w,3 if coat!="dark" else 1)
    return g
NECKH=8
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
            if u>.74: g[y,x]=dark
            if u>.9 and coat=="grey": g[y,x]=3
            if .14<u<.34 and coat in("orange","white") and (x+y*3)%5<2: g[y,x]=hi
            if coat=="orange" and (y+ph*3+int(3*math.sin(u*3)))%8<2 and u>.3: g[y,x]=2
            if coat=="grey" and (x*3+(y+ph*3)*5)%11==0: g[y,x]=1
            if coat=="dark" and (x*5+(y+ph*3)*3)%13==0: g[y,x]=2
            if coat=="white" and u>.86: g[y,x]=2
    return g

# ------------------------------------------------------------------ a screen with a tired eye
@cached
def screen(w,look,shut,face=1):
    h=R(w*1.04); p=Paint(w+4,h+3)
    p.poly([(1,3),(w+1,0),(w+3,h),(3,h+2)],3); p.poly([(2,4),(w,1.5),(w+2,h-1),(4,h+.5)],face)
    g=p.done().copy()
    cx=(w+4)/2; cy=(h+3)/2+.5; rx=w*.40; ry=w*.22
    q=Paint(w+4,h+3)
    top=[(cx-rx+2*rx*k/12,cy-ry*math.sin(math.pi*k/12)) for k in range(13)]
    bot=[(cx+rx-2*rx*k/12,cy+ry*.85*math.sin(math.pi*k/12)) for k in range(13)]
    if shut:
        q.line(bot[::-1],3,1.2)
        for k in (2,4,6,8,10): q.line([bot[::-1][k],(bot[::-1][k][0],bot[::-1][k][1]+w*.08)],3,.9)
    else:
        q.poly(top+bot,3)
        inner=[(cx+(x-cx)*.9,cy+(y-cy)*.82) for x,y in top+bot]
        q.poly(inner,0)
        lx=cx+look*w*.05
        q.ell(lx,cy,ry*.92,ry*.92,3); q.ell(lx,cy,ry*.74,ry*.74,2); q.ell(lx,cy,ry*.36,ry*.36,3)
        q.line([(x,y-ry*.42) for x,y in top[1:-1]],2,1.0)
    stamp(g,q.done(),0,0)
    if not shut:
        lx=cx+look*w*.05; dot(g,R(lx-ry*.35),R(cy-ry*.35),0)
        if w>=20: dot(g,R(lx-ry*.35)+1,R(cy-ry*.35),0); dot(g,R(cx-rx*.7),R(cy),2); dot(g,R(cx+rx*.75),R(cy),2)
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
    d=((x-w/2)/(w/2))**2+((y-h/2-np.sin(x/9)*h*.18)/(h*.36))**2
    g[(d<1)&((x+2*y)%4==0)&((y%2)==0)&(r.random((h,w))<1.1-d)]=v; return g

# ------------------------------------------------------------------ title
LOGO={"P":"XXXXXX./XXXXXXX/XX...XX/XX...XX/XXXXXXX/XXXXXX./XX...../XX...../XX.....",
      "u":"....../....../XX..XX/XX..XX/XX..XX/XX..XX/XX..XX/XXXXXX/.XXXXX",
      "r":"...../...../XX.XX/XXXXX/XXX../XX.../XX.../XX.../XX...",
      "M":"XX.....XX/XXX...XXX/XXXX.XXXX/XXXXXXXXX/XX.XXX.XX/XX..X..XX/XX.....XX/XX.....XX/XX.....XX",
      "a":"....../....../.XXXX./XXXXXX/....XX/.XXXXX/XX..XX/XXXXXX/.XXXXX",
      "k":"XX..../XX..../XX..../XX..XX/XX.XX./XXXX../XXXX../XX.XX./XX..XX"}
def logo(g,y):
    gap=2; lw=sum(len(LOGO[c].split("/")[0])+gap for c in "PurMark")-gap
    q=grid(lw,9); x=0
    for c in "PurMark":
        rows=LOGO[c].split("/")
        for j,row in enumerate(rows):
            for i,ch in enumerate(row):
                if ch=="X": q[j,x+i]=0 if j<5 else 1
        x+=len(rows[0])+gap
    wide=lw*3//2                                    # half as wide again, twice as tall
    big=np.repeat(q,2,0)[:,[(2*i+1)//3 for i in range(wide)]]
    x0=(W-wide)//2
    o=outline(big,2); stamp(g,outline(o,3),x0-2,y-2)
    # the cat's ears on the M
    mx=x0+sum(len(LOGO[c].split("/")[0])+gap for c in "Pur")*3//2
    mw=len(LOGO["M"].split("/")[0])*3//2
    for s,x in ((0,mx),(1,mx+mw-4)):
        for k,(a,b) in enumerate(((0,0),(0,1),(0,2),(0,3))):
            line(g,x+(0 if s==0 else 3-k),y-5+k,x+(k if s==0 else 3),y-5+k,0 if k<3 else 1)
@cached
def title_bg():
    g=grid(W,HT,3)
    blend(g,60,160,3,2)
    logo(g,8)
    centre(g,32,"EMULATION BENCHMARKS",0)
    centre(g,128,"GAME.COM",0)
    centre(g,140,"YOU ARE BEING MEASURED",0)
    text(g,6,150,"VERSION 3",0)
    return g
@cached
def mascot(blink,beat):
    """the orange cat of the title, the measuring tape round its head, its eyes heavy"""
    w,h=84,76; p=Paint(w,h); c=42
    for s in (-1,1):
        p.poly([(c+s*37,36),(c+s*33,1),(c+s*7,20)],1); p.poly([(c+s*30,26),(c+s*29.5,9),(c+s*16,20)],2)
    p.ell(c,45,37,29,1)
    for s in (-1,1):
        p.ell(c+s*25,55,16,15,1)
        for k in (0,1,2): p.line([(c+s*40,47+k*6),(c+s*31,48+k*5.4)],2,1.6)
    for dx in (-7,0,7): p.poly([(c+dx-2.2,17),(c+dx+2.2,17),(c+dx,29)],2)
    for s in (-1,1): p.ell(c+s*8.5,58,10,7.5,0)
    p.ell(c,66.5,8,4.5,0)
    g=outline(p.done(),3)[1:-1,1:-1].copy()
    for y in range(h):
        for x in range(w):
            if g[y,x]==1 and (x*7+y*11)%23==0: g[y,x]=2 if y>36 else 0
    ey=41
    for s in (-1,1):
        x=c+s*17
        q=Paint(w,h)
        q.ell(x,ey,11,8.5,2)
        q.ell(x,ey+1,9.5,6.2,3); q.ell(x,ey+1,8,5,0); q.ell(x+1,ey+2,4.6,4.8,2); q.ell(x+1,ey+2,2.2,3.6,3)
        o=q.done(); stamp(g,o,0,0)
        lid=ey+(8 if blink else 0)
        q=Paint(w,h); q.poly([(x-10,ey-6),(x+10,ey-6),(x+10,lid),(x-10,lid)],1); o=q.done()
        o[(o>=0)&(((np.arange(w)[None,:]-x)/10.5)**2+((np.arange(h)[:,None]-ey-1)/8)**2>1)]=-1
        stamp(g,o,0,0)
        line(g,x-10,lid,x+9,lid,3); line(g,x-8,lid+1,x+7,lid+1,3) if not blink else None
        line(g,x-7,ey-4,x+6,ey-4,2)
        line(g,x-8,ey+10,x+8,ey+10,2)
        if not blink: rect(g,x-1,ey+2,x,ey+3,0)
    q=Paint(w,h); q.poly([(c-5,50),(c+5,50),(c,56)],2); o=q.done(); stamp(g,outline(o,3)[1:-1,1:-1],0,0); dot(g,c-2,51,0); dot(g,c-1,51,0)
    q=Paint(w,h); q.line([(c,56),(c,60),(c-4,63),(c-9,62),(c-12,59)],3,1.3); q.line([(c,60),(c+4,63),(c+9,62),(c+12,59)],3,1.3); stamp(g,q.done(),0,0)
    for s in (-1,1):
        for dx,dy in ((6,56),(9,59),(12,55),(6,60)): dot(g,c+s*dx,dy,3)
    # the measuring tape: light, black marks, its end standing out
    q=Paint(w,h); q.poly([(1,27),(c,24),(w-1,22),(w-1,30),(c,32),(1,35)],0); o=outline(q.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    for x in range(4+beat,w-2,3):
        t=R(27-5*(x-1)/(w-2))
        line(g,x,t+1,x,t+(4 if (x-beat)%12==4 else 2),3)
    return g
def title(n):
    s=n*60//RATE
    p=Pic(title_bg())
    w=(n//15)&1
    # seven whiskers: four on the right, the low one gold; three on the left
    for y0,y1 in ((93,84+w*2),(97,97),(101,112-w*2)): p.line(72,y0,28,y1,0)
    for y0,y1 in ((92,82+w*2),(96,93),(99,103)): p.line(127,y0,170,y1,0)
    for d in (0,1,2): p.line(127,102+d,172,115+d-w*2,3 if d==2 else 0 if d==0 else 1)
    p.spr(mascot(120<=s<132,(n//8)%3),58,45)
    return p

# ------------------------------------------------------------------ FLIGHT: a chain of cats, each falling upward out of the one below
def ground_y(x): return 119+R(3*math.sin(x*.045)+2*math.sin(x*.11+2))
@cached
def flight_bg():
    g=grid(W,HT,3)
    blend(g,20,62,3,2)
    g[62:]=2
    blend(g,84,104,2,1)
    g[104:]=1
    r=np.random.default_rng(3)
    for k in range(34):                                    # long thin clouds
        x=int(r.integers(0,W)); y=int(r.integers(30,96)); n=int(r.integers(10,34))
        v=int(g[y,min(W-1,x)]); v=max(0,v-1) if k&1 else min(3,v+1)
        for j in range(3):
            for i in range(n-abs(j-1)*8):
                if (x+i+y+j)&1==0 or j==1: dot(g,x+i+abs(j-1)*4,y+j,v)
    # the far hills: round sleeping heads along the horizon
    for x,y,rr in ((6,103,11),(28,105,9),(47,104,12),(120,105,10),(139,102,12),(163,103,10),(186,101,13)):
        p=Paint(W,HT); p.ell(x,y,rr,rr*1.05,1)
        for s in (-1,1): p.poly([(x+s*rr*.95,y-rr*.3),(x+s*rr*.8,y-rr*1.25),(x+s*rr*.25,y-rr*.9)],1)
        stamp(g,outline(p.done(),2)[1:-1,1:-1],0,0)
        for s in (-1,1):
            for i in (-2,-1,0,1,2): dot(g,x+s*rr//2+i,y-rr//3+(1 if abs(i)<2 else 0),2)
    for x in range(W):
        y=ground_y(x); g[y:,x]=1; g[y,x]=2
    yy,xx=np.mgrid[0:HT,0:W]; g[(g==1)&(yy>ground_y(0)+1)&((xx+2*yy)%4==0)&(yy%2==0)]=2
    for k in range(260):                                   # the tongue-pink land
        x=int(r.integers(0,W-2)); y=int(r.integers(124,158)); v=2 if k%3 else 0
        dot(g,x,y,v); dot(g,x+1,y,v)
    return g
@cached
def speaker(w,h,beat,side):
    """a loudspeaker box, seen a little from the side"""
    d=max(2,w//5); p=Paint(w+d,h+d//2+1)
    if side<0: face=(d,d//2,w+d,h+d//2); p.poly([(0,0),(d,d//2),(d,h+d//2),(0,h)],3); p.poly([(0,0),(w,0),(w+d,d//2),(d,d//2)],1)
    else: face=(0,d//2,w,h+d//2); p.poly([(w,d//2),(w+d,0),(w+d,h),(w,h+d//2)],3); p.poly([(d,0),(w+d,0),(w,d//2),(0,d//2)],1)
    x0,y0,x1,y1=face
    p.rect(x0,y0,x1,y1,3); p.rect(x0+1,y0+1,x1-1,y1-1,2); p.rect(x0+2,y0+2,x1-2,y1-2,3)
    g=outline(p.done(),3)
    cx=(x0+x1)/2+1
    n=2 if h>w*1.25 else 1
    for k in range(n):
        cy=y0+(y1-y0)*(k+.5)/n+1; rr=min(w,(h)/n)*.36
        q=Paint(g.shape[1],g.shape[0])
        rb=rr*(1.08 if beat else 1)
        q.ell(cx,cy,rb,rb,1); q.ell(cx,cy,rb*.78,rb*.78,3); q.ell(cx,cy,rb*.62,rb*.62,2); q.ell(cx,cy,rb*.3,rb*.3,3)
        stamp(g,q.done(),0,0)
        dot(g,R(cx-rr*.12),R(cy-rr*.12),1)
    return g
# x of the middle, y of the foot, width, height, side seen: the land of loudspeakers, the far ones first
SPEAKERS=((8,116,13,15,1),(25,114,10,11,1),(40,117,12,17,1),(55,114,9,11,1),(69,117,11,12,1),(131,116,11,14,-1),(146,113,10,11,-1),(160,118,13,18,-1),(178,114,11,13,-1),(194,117,12,16,-1),
          (3,131,17,21,1),(23,126,14,17,1),(48,133,17,14,1),(64,127,11,12,1),(136,128,15,12,-1),(153,135,18,19,-1),(177,128,13,17,-1),(199,136,19,23,-1),
          (13,150,21,17,1),(40,143,15,15,1),(160,150,19,15,-1),(188,156,22,21,-1))
@cached
def mound():
    p=Paint(150,22); p.ell(75,25,73,21,1); g=outline(p.done(),2)
    r=np.random.default_rng(5)
    for k in range(90):
        x=int(r.integers(14,136)); y=int(r.integers(8,21))
        if g[y,x]==1: dot(g,x,y,2 if k%3 else 0)
    return g
def odd(v): return int(v)|1
def flight(i,s):
    cam=at("0/eye0",s)[0]; sway=max(-3,min(3,R((cam-490)*.3)))
    T=s/60
    p=Pic(flight_bg())
    for k in range(9):
        x=(k*67+13-i*(1+k%3)//7)%204-2; y=(k*37+9-i*(1+k%2)//5)%94+4
        p.spr(mote(1 if k%3 else 0,k%4==0),x,y)
    ex,ey,sz=P("0/eye0",s); ew=odd(R(sz*.36))
    for x0,x1 in ((ex-ew//2+2,ex-ew//2+2),(ex+ew//2-2,ex+ew//2-2)): p.line(x0,0,x1,ey-ew//2,1)
    for x0,x1 in ((76,70),(103,104),(125,133),(184,197)): p.line(x0+sway,0,x1+sway,ground_y((x1+sway)%W)-4,1)
    beat=(i//8)&1
    for k,(x,y,w,h,side) in enumerate(SPEAKERS):
        if y<140: p.stand(speaker(w,h,(beat+k)&1,side),x+sway*(2 if y>125 else 1),y)
    p.mid(screen(ew,R(math.sin(T*.6)*1.6),(i%70)>=66),ex,ey)
    cats=[]
    for k in range(6):
        x,y,sz=at("0/cat%d"%k,s)
        w=max(5,min(75,odd(R(sz*.80))))
        cats.append((R(x*W/640),R(y*HT/480),w,NAMES[(0,1,2,3,0,2)[k]]))
    for k,(cx,cy,w,coat) in enumerate(cats):
        if cy+w<-12: break
        if k:
            px,py,pw,_=cats[k-1]
            bw=max(3,odd(R(w*.34))); x0=px+R(pw*MX); y0=py+R(pw*(MY+.07)); y1=cy+R(w*.2)
            if y0>y1:
                step=NECKH-2
                n=(y0-y1)//step+1
                for j in range(n+1):
                    u=j/n; y=R(y0+(y1-y0)*u); x=R(x0+(cx-x0)*u+math.sin(u*math.pi)*pw*(.10 if k&1 else -.16))
                    if -NECKH<y<HT: p.spr(neck(bw,coat,j&1),x-(bw+2)//2,y-NECKH//2)
            if pw>=10: m=lip(pw); p.spr(m,px+R(pw*MX)-m.shape[1]//2,py+R(pw*MY)-m.shape[0]//2+1)
        g=head(w,coat,(i+k*37)%83>=79,True)
        p.mid(g,cx,cy)
        if w>=14:
            q=paw(max(5,w//4),coat)
            for sx in (.05,.36): p.mid(q,cx+R(w*sx),cy+R(w*.45))
        if k==0 and cy<134: p.stand(mound(),100+sway,159)
    for k,(x,y,w,h,side) in enumerate(SPEAKERS):
        if y>=140: p.stand(speaker(w,h,(beat+k)&1,side),x+sway*2,y)
    for k in range(3):
        x=(k*90+i*(k+1)//3)%260-60; y=96+k*19
        p.spr(haze(64,13,0 if k==0 else 1,k),x,y)
    progress(p,i)
    return p

# ------------------------------------------------------------------ RACE: cars driven by smaller cars, on a tongue between teeth
HOR=70
def road_edge(d,y,fx):
    u=(y-HOR)/(159-HOR)
    return fx+(-9 if d<0 else 9)+((14 if d<0 else 188)-(fx+(-9 if d<0 else 9)))*u
def tooth(g,d,u,fx):
    """one tooth standing in its gum at the side of the road; u: 0 far away to 1.25 past us"""
    y=HOR+2+u**1.0*(159-HOR+26)
    yy=min(159.,y); x=road_edge(d,yy,fx)+d*(max(0,y-159)*.9)
    h=3+(y-HOR)*.30; w=2+(y-HOR)*.17
    p=Paint(W,HT)
    gx=x; s=d
    p.poly([(gx,y),(gx+s*w*1.45,y+h*.12),(gx+s*w*1.45,y+h*.75),(gx,y+h*.45)],2)                  # the gum
    p.poly([(gx+s*w*.08,y-h),(gx+s*w*.95,y-h*.93),(gx+s*w,y+h*.1),(gx+s*w*.08,y+h*.02)],0)       # front
    p.poly([(gx+s*w*.95,y-h*.93),(gx+s*w*1.45,y-h*.72),(gx+s*w*1.45,y+h*.2),(gx+s*w,y+h*.1)],1)  # side
    p.poly([(gx+s*w*.08,y-h),(gx+s*w*.55,y-h*1.12),(gx+s*w*1.45,y-h*.72),(gx+s*w*.95,y-h*.93)],1) # top
    o=outline(p.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    if h>10:
        line(g,R(gx+s*w*.95),R(y-h*.9),R(gx+s*w),R(y+h*.05),2)
        line(g,R(gx+s*w*.3),R(y-h*.8),R(gx+s*w*.3),R(y-h*.4),1)
RPH=10; TEETH=9
@cached
def race_bg(fx,ph):
    g=grid(W,HT,3)
    blend(g,26,62,3,2)
    g[62:]=2
    blend(g,84,150,2,3)
    for y in range(HOR,160):
        a=R(road_edge(-1,y,fx)); b=R(road_edge(1,y,fx))
        rect(g,a,y,b,y,1)
        z=420/(y-HOR+9)
        for x in range(max(0,a),min(W,b+1)):
            u=(x-fx)*z/34; v=z*1.9+ph*1.0/RPH*3
            n=math.sin(v*2.1+u*1.3)+math.sin(v*3.7-u*.9+2)+math.sin(u*2.9+v*.4)
            if n>2.0: g[y,x]=0
            elif n<-1.9: g[y,x]=2
        for x in range(max(0,a),min(W,a+1+(y-HOR)//14)): g[y,x]=2
        for x in range(max(0,b-(y-HOR)//14),min(W,b+1)): g[y,x]=2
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
    g=grid(46,32)
    p=Paint(46,32)
    for s,f in ((-1,lift==1),(1,lift==0)):
        x=23+s*17
        foot=29-(2 if f else 0)
        p.line([(23+s*18,7),(x+s*1.6,13),(x+s*2,19),(x,foot)],1,2.2)
        p.ell(x+s*2,foot+1,3,1.6,1)
    stamp(g,outline(p.done(),3)[1:-1,1:-1],0,0)
    rect(g,3,0,42,10,3)
    for y in range(8):
        for x in range(36): g[y+1+0,x+5]=0 if (x//4+y//4)%2==0 else 3
    rect(g,5,9,40,9,1)
    return g
# a car seen from behind. colour: body shade, shadow, light
CARS=((0,1,0),(1,2,0),(2,3,1))
@cached
def car(w,colour,face):
    b,d,l=CARS[colour]; h=R(w*.82); p=Paint(w,h+1); W0=w
    def q(x0,y0,x1,y1,v): p.rect(x0*w,y0*h,x1*w,y1*h,v)
    for s in (0,1):                                                 # wheels
        x=0 if s==0 else .78
        p.ell((x+.11)*w,h*.84,w*.11,h*.17,3); p.ell((x+.11)*w,h*.84,w*.045,h*.07,2)
    p.poly([(w*.2,h*.44),(w*.26,h*.06),(w*.74,h*.06),(w*.8,h*.44)],d)     # cabin frame
    p.poly([(w*.29,h*.4),(w*.32,h*.14),(w*.68,h*.14),(w*.71,h*.4)],3)     # its opening
    p.ell(w*.5,h*.3,w*.11,h*.12,d if colour else 1)                        # the driver
    for s in (-1,1): p.poly([(w*(.5+s*.11),h*.24),(w*(.5+s*.1),h*.11),(w*(.5+s*.02),h*.2)],d if colour else 1)
    q(.22,.0,.78,.09,l)
    p.poly([(w*.08,h*.5),(w*.14,h*.38),(w*.86,h*.38),(w*.92,h*.5),(w*.92,h*.78),(w*.08,h*.78)],b)
    q(.08,.64,.92,.78,d)
    q(.16,.43,.84,.53,l if colour!=2 else 1)
    q(.1,.55,.22,.64,0); q(.78,.55,.9,.64,0)
    q(.38,.66,.62,.74,0 if colour!=2 else 2)
    q(.04,.77,.96,.85,1);
    g=outline(p.done(),3)
    if w>=20:
        for x in (R(w*.13)+1,R(w*.82)+1): line(g,x,R(h*.6),x+R(w*.05),R(h*.6),2)
    return g
def carw(sz): return max(5,min(41,odd(R(sz*.55))))
def race(i,s):
    fx=123
    ph=(i//2)%RPH
    p=Pic(race_bg(fx,ph))
    for k in range(6):
        x=(k*71+29+i*(1+k%3)//8)%204-2; y=(k*23+7-i//9)%58+4
        p.spr(mote(1,k%3==0),x,y)
    x0,y0,_=P("1/finish0",s)
    p.stand(finish((i//7)&1),x0,y0+7)
    ex,ey,sz=P("1/eye0",s); T=s/60; ew=odd(R(sz*.36))
    p.mid(screen(ew,R(math.sin(T*.57)*1.6),(i%97)>=93),ex,ey-2)
    order=sorted(range(6),key=lambda c:at("1/car%d.0"%c,s)[1])
    for c in order:
        lvl=0
        while "1/car%d.%d"%(c,lvl) in Z:
            x,y,sz=at("1/car%d.%d"%(c,lvl),s)
            colour=(0,1,2)[int(Z["1/car%d.%d"%(c,lvl)][s][3])%3]
            w=carw(sz)
            g=car(w,colour,0)
            gx=R(x*W/640)-g.shape[1]//2
            bottom=min(HT+4,R(y*HT/480)+R(g.shape[0]*.45))
            gy=bottom-g.shape[0]
            p.spr(g,gx,gy); lvl+=1
    progress(p,i)
    return p

# ------------------------------------------------------------------ CROWD: a microphone tells the jokes, its stand is the comedian
def curtain(g,side,wave):
    for y in range(0,126):
        for n in range(56):
            x=n if side==0 else W-1-n
            edge=49+R(2.5*math.sin(y*.05+side*2+wave*math.pi/2)+y*.012)
            if n>edge: continue
            f=(n+2.2*math.sin(y*.045+n*.09+wave*math.pi/2+side*3)*(1 if 4<n<edge-4 else 0))%14
            v=3 if f<4 else 2 if f<7 else 1 if f<9 else 2 if f<12 else 3
            if n>=edge-1: v=3
            g[y,x]=v
    top=grid(58,8)
    for k in range(5):
        cx=k*13+3
        for y in range(8):
            for x in range(max(0,cx-7),min(58,cx+7)):
                if y<=7-((x-cx)/3.2)**2: top[y,x]=3
    stamp(g,top,0 if side==0 else W-56,0)
@cached
def crowd_bg(wave):
    g=grid(W,HT,3)
    y,x=np.mgrid[0:HT,0:W]; d=((x-100)/52)**2+((y-52)/56)**2; bz=bayer(HT,W)
    mortar=(y%5==0)|(((x+(y//5)%2*5)%10)==0)
    lit=d+(bz-.5)*.22
    wall=np.where(lit<.30,np.where(mortar,2,1),np.where(lit<.95,np.where(mortar,3,2),np.where(mortar&(bz<.5),2,3)))
    g[8:112,44:156]=wall[8:112,44:156]
    # the floor before the stage
    g[112:]=3
    # the beam from above
    for yy in range(0,56):
        hw=7+yy*.28
        for xx in range(int(100-hw),int(100+hw)+1):
            if (xx+2*yy)%4==0 and yy%2==0 and abs(xx-100)<hw: g[yy,xx]=1 if yy>8 else 2
    for side,(x0,x1) in enumerate(((52,8),(150,196))):
        for k in range(46):
            xx=R(x0+(x1-x0)*k/46); yy=R(40-k*1.0)
            if k%2==0: dot(g,xx,yy,2); dot(g,xx+1,yy,2)
    # the stage: a round wooden floor
    p=Paint(W,HT)
    p.ell(100,115,53,15,3); p.ell(100,111,53,14,2); p.ell(100,110,50,12.5,1); p.ell(100,110,34,8,2); p.ell(100,110,32,7,1); p.ell(100,110,17,4,2); p.ell(100,110,15,3,1)
    stamp(g,p.done(),0,0)
    for k in range(-4,5): line(g,100+k*5,110,100+k*13,121 if abs(k)<4 else 116,2) if k else None
    curtain(g,0,wave); curtain(g,1,(wave+2)%4)
    return g
@cached
def comedian(beat):
    """the grey cat that is the microphone's stand, both paws up, on its hind legs"""
    p=Paint(34,48)
    p.line([(21,35),(28,36),(31,31+beat),(29,26+beat)],1,3.2)
    for s in (-1,1):
        p.line([(17+s*4.5,23),(17+s*6,13),(17+s*3.4,3)],1,3.6)           # arms up
        p.ell(17+s*3.4,3,2.8,2.6,0)
        p.line([(17+s*3.2,33),(17+s*4,45)],1,3.8)                          # legs
        p.ell(17+s*4.8,45.5,3.2,1.9,0)
    p.ell(17,28,6,9,1); p.ell(17,29,3.4,6,0)
    g=outline(p.done(),3)
    h=head(19,"silver",False,False)
    stamp(g,h,18-h.shape[1]//2,8)
    return g
@cached
def mic(mouth,blink):
    """a microphone: a ball of wire with a face, a measuring tape round it, on its handle"""
    p=Paint(28,40)
    p.poly([(10,24),(18,24),(16.5,38),(11.5,38)],2); p.rect(12,25,13.5,37,1)
    p.rect(9,22,19,26,1)
    p.ell(14,12,13,12,1); p.ell(12,10,8,7,0)
    g=outline(p.done(),3)[1:-1,1:-1].copy()
    for y in range(0,25):
        for x in range(28):
            if g[y,x] in(0,1):
                u=(x-14)/13; v=(y-12)/12
                if u*u+v*v<.92:
                    lu=math.asin(max(-1,min(1,u/math.sqrt(max(.05,1-v*v)))))
                    lv=math.asin(max(-1,min(1,v)))
                    if (lu*4.2)%1<.22 or (lv*3.6+.5)%1<.2: g[y,x]=3 if g[y,x]==1 else 2
    # the tape
    rect(g,1,14,26,16,0); line(g,1,13,26,13,3); line(g,1,17,26,17,3)
    for x in range(3,26,3): dot(g,x,14,3); dot(g,x,15,3) if x%2 else None
    # its face
    for x in (9,19):
        if blink: line(g,x-2,9,x+2,9,3)
        else: rect(g,x-2,7,x+2,10,0); rect(g,x-3,7,x+3,7,3); rect(g,x-1,8,x,10,3); line(g,x-2,11,x+2,11,3)
    if mouth:
        q=Paint(28,40); q.ell(14,20.5,4+mouth*.5,1.2+mouth*1.3,3); q.ell(14,21+mouth*.4,2.5,mouth*.8,2); o=q.done(); stamp(g,o,0,0)
    else: line(g,10,20,18,20,3); dot(g,9,19,3); dot(g,19,19,3)
    return g
@cached
def laugher(step,open_):
    """the laughter: a great mouth with one eye's brow, on two thin legs, pointing"""
    p=Paint(30,42)
    for d,x,s in ((step,11,-1),(1-step,18,1)):
        kx=x+(-4 if d else 1)
        p.line([(x,22),(kx,30),(x+(0 if d else 1),39)],1,2.6)
        p.line([(x+(0 if d else 1),39),(x-5+(0 if d else 1),40)],1,2.4)
    p.line([(8,18),(2,22-step*2),(1,19-step*3)],1,2.4); p.ell(1.6,18-step*3,2.2,2.2,0)
    p.ell(15,13,11,12.6,1); p.ell(14,12,8.5,10,2)
    g=outline(p.done(),3)
    q=Paint(g.shape[1],g.shape[0]); ry=5+open_*2.2
    q.ell(14,15,7.4,ry+1.4,0); q.ell(14,15,6.2,ry,3); q.ell(14,15+ry*.6,4,ry*.35,2); stamp(g,q.done(),0,0)
    for x in range(10,20,3): rect(g,x,R(15-ry)+1,x+1,R(15-ry)+2,0); rect(g,x,R(15+ry)-2,x+1,R(15+ry)-1,0)
    return g
@cached
def fan(w,coat,eyes):
    """one of the audience, seen from behind; eyes: it has turned and looks at you"""
    h=R(w*1.05); p=Paint(w+2,h+2)
    cx=(w+2)/2
    for s in (-1,1): p.poly([(cx+s*w*.5,h*.55),(cx+s*w*.43,0),(cx+s*w*.1,h*.3)],2 if coat==0 else coat)
    p.ell(cx,h*.6,w*.5,h*.42,2 if coat==0 else coat)
    p.ell(cx,h*1.12,w*.36,h*.3,2 if coat==0 else coat)
    g=outline(p.done(),3)
    c=2 if coat==0 else coat
    if not eyes:
        for y in range(1,g.shape[0]):                 # light on the upper left edge
            for x in range(g.shape[1]//2+1):
                if g[y,x]==c and g[y-1,x]==3 and x%2==0: g[y,x]=max(0,c-1)
        if coat==0:                                    # a ginger one: striped
            for x in (-2,0,2):
                line(g,g.shape[1]//2+x,R(h*.32),g.shape[1]//2+x,R(h*.48),1)
    else:
        ey=R(h*.56)+1
        for s in (-1,1):
            ex=R(g.shape[1]/2-.5+s*w*.2)
            if w>=13: rect(g,ex-2,ey,ex+1,ey+2,0); rect(g,ex-1,ey+1,ex,ey+2,3); line(g,ex-2,ey-1,ex+1,ey-1,3)
            else: rect(g,ex-1,ey,ex,ey+1,0); dot(g,ex,ey+1,3)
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
    s=i*2
    if s<440: return False
    return (k*41)%97<(s-440)*97//80+8
def crowd(i,s,va):
    p=Pic(crowd_bg((i//8)%4))
    bx,by,_=P("2/comedian0.0",s); mx,my,_=P("2/comedian1.0",s)
    for k in range(10):
        x=(k*53+11+i*(1+k%3)//6)%108+46; y=(k*29+5+i*(k%2)//4-i//7)%92+10
        p.spr(mote(1 if k%3 else 0,False),x,y)
    m=0 if va<.02 else 1 if va<.1 else 2
    cat=comedian((i//9)&1)
    cy=by+19-cat.shape[0]
    p.spr(cat,bx-cat.shape[1]//2,cy)
    mc=mic(m,(i%100)>=96)
    gx=(mx+bx)//2 if abs(mx-bx)>3 else mx
    p.spr(mc,gx-mc.shape[1]//2,cy+8-mc.shape[0])
    lx,ly,_=P("2/laughter0",s)
    laugh=lx<215
    for k in range(2):
        x=(k*120+i*(1 if k==0 else -1)//2)%300-70; p.spr(haze(72,15,2 if k else 1,7+k),x,58+k*26)
    for y,x,sz,k in AUD:
        if laugh and y>=116: p.stand(laugher((i//5)&1,(i//3)&1),lx,ly+10-((i//5)&1)); laugh=False
        w=max(7,min(23,odd(R(sz*.25))))
        if x<-w or x>W+w: continue
        look=looking(i,k)
        coat=(0,2,2,0,3,2,0,1,2,3,2)[(k*5+k//7)%11]
        g=fan(w,coat,look)
        hop=1 if (i//6+k*5)%11==0 else 0
        p.spr(g,x-g.shape[1]//2,y-g.shape[0]*2//3-hop)
    progress(p,i)
    return p

# ------------------------------------------------------------------ BATTLE: a band plays its own funeral
@cached
def battle_bg():
    g=grid(W,HT,3)
    for x0,x1 in ((10,60),(35,120),(60,20),(85,160),(115,40),(140,180),(165,80),(190,140)):
        for y in range(30,100):
            x=R(x0+(x1-x0)*(y-30)/70)
            if (x+y)%3==0: dot(g,x,y,2);
            if y%5==0: dot(g,x+1,y,2)
    return g
@cached
def truss():
    """the lattice with its lamps, a little lower on the left"""
    g=grid(230,19)
    def yy(x): return R(9-x*6/230)
    for x in range(0,230):
        for d in (0,1): dot(g,x,yy(x)+d,1); dot(g,x,yy(x)+7+d,1)
        dot(g,x,yy(x)-1,3); dot(g,x,yy(x)+9,3)
    for x in range(0,230,11):
        line(g,x,yy(x)+2,x+5,yy(x+5)+6,1); line(g,x+5,yy(x+5)+6,x+11,yy(x+11)+2,1)
        line(g,x,yy(x)+1,x,yy(x)+7,2)
    return g
@cached
def lamp(on):
    g=grid(7,7)
    rect(g,1,0,5,2,3); rect(g,2,1,4,2,2)
    if on: rect(g,2,3,4,4,0); dot(g,1,3,1); dot(g,5,3,1); dot(g,3,5,0); dot(g,2,6,1); dot(g,4,6,1)
    else: rect(g,2,3,4,4,2)
    return g
@cached
def cab(beat):
    """one box of the wall of loudspeakers"""
    g=grid(21,26,3); rect(g,1,1,19,24,2); rect(g,2,2,18,23,3)
    p=Paint(21,26)
    for cy,rr in ((8,5.6),(19,4.2)):
        rb=rr+(.6 if beat else 0)
        p.ell(10.5,cy,rb+.4,rb+.4,2); p.ell(10.5,cy,rb-.8,rb-.8,3); p.ell(10.5,cy,rb*.42,rb*.42,2)
    stamp(g,p.done(),0,0)
    if beat: dot(g,10,7,1); dot(g,10,18,1)
    return g
@cached
def fire(ph):
    g=grid(96,36)
    for x in range(96):
        u=1-abs(x-48)/49
        t=int(12+18*u**.6+5*math.sin(x*.55+ph*2.1)+3*math.sin(x*1.3-ph*4.2))
        t=max(3,min(36,t))
        for y in range(36-t,36):
            d=y-(36-t)
            v=1 if d<4 else 0
            if d<2 and (x+y+ph)&1: continue
            g[y,x]=v
    return g
@cached
def guitar():
    """the giant guitar that stands behind the band"""
    p=Paint(58,100)
    p.poly([(29,0),(35,4),(37,12),(33,17),(25,17),(22,8),(25,3)],2)          # head
    for y in (5,10,15): p.ell(21,y,1.8,1.6,0); p.ell(38,y,1.8,1.6,0)
    p.rect(26,17,32,69,3); p.rect(27,17,31,69,2)
    p.poly([(14,56),(24,68),(29,64),(34,68),(44,56),(48,64),(42,78),(57,99),(44,98),(29,84),(14,98),(1,99),(16,78),(10,64)],2)
    p.poly([(16,61),(25,72),(29,69),(33,72),(42,61),(43,65),(38,77),(46,90),(29,78),(12,90),(20,77),(15,65)],1)
    g=outline(p.done(),3)
    for y in range(20,69,4): line(g,28,y,32,y,0)
    for x in (29,31): line(g,x,5,x,80,1)
    rect(g,23,74,36,77,0); rect(g,23,82,36,84,3)
    return g
@cached
def pyre():
    """what the guitar stands on"""
    g=grid(52,19)
    rect(g,8,0,43,6,3); rect(g,9,1,42,5,2); line(g,9,1,42,1,1)
    rect(g,2,6,49,12,3); rect(g,3,7,48,11,2); line(g,3,7,48,7,1)
    rect(g,0,12,51,18,3); rect(g,1,13,50,17,1); line(g,1,13,50,13,0)
    return g
@cached
def boards():
    g=grid(230,38,2)
    line(g,0,0,229,0,3); line(g,0,1,229,1,0)
    for y in (7,15,25): line(g,0,y,229,y,3); line(g,0,y+1,229,y+1,1)
    for x in range(5,230,23):
        for a,b in ((2,6),(9,14),(17,24),(27,37)): line(g,(x+a*7)%230,a,(x+a*7)%230,b,3)
    blend(g,26,38,2,3)
    return g
@cached
def candle(ph,tall):
    h=10 if tall else 7
    g=grid(7,h+8)
    rect(g,1,6,5,h+7,3); rect(g,2,7,4,h+6,0); line(g,4,7,4,h+6,1)
    fx=3+(0 if ph==0 else 1 if ph==1 else -1)
    rect(g,2,3,4,5,3); dot(g,fx,0,0); rect(g,3,1,3,4,0); rect(g,2,3,4,4,0); dot(g,3,4,1); dot(g,3,6,3)
    return g
@cached
def kitten(pose,fur,mouth):
    """a kitten hung on a string, its legs out"""
    base,dark,light,edge=COATS[NAMES[fur]]
    edge=3 if fur!=3 else 0
    if fur==3: base=2
    p=Paint(21,23)
    a=1 if pose else -1
    p.line([(10.5,16),(15+a,21),(19,18-a*2)],base,2)
    for s in (-1,1):
        p.line([(10.5+s*2,13),(10.5+s*8.4,11+s*a*3)],base,3)
        p.line([(10.5+s*2,17),(10.5+s*5.4,21-s*a*1.5)],base,3)
    p.ell(10.5,15,4.6,5,base); p.ell(10.5,16,2.6,3.2,light)
    for s in (-1,1): p.poly([(10.5+s*6.4,7),(10.5+s*6.2,0),(10.5+s*1.4,2.5)],base)
    p.ell(10.5,7,6.6,5.6,base); p.ell(10.5,9.6,3.2,2.2,light)
    g=outline(p.done(),edge)
    for s in (-1,1):
        x=11+s*3
        rect(g,x-1,6,x,8,0 if base!=0 else 3); dot(g,x,7,3); dot(g,x,8,3); line(g,x-1,5,x+1,5,3)
    dot(g,11,9,3); dot(g,12,9,3)
    if mouth: rect(g,10,11,12,12,3); dot(g,11,12,1)
    else: dot(g,10,11,3); dot(g,11,10,3); dot(g,12,11,3)
    return g
@cached
def player(bang,kind):
    """one of the band: long hair, a pale face, black or coloured clothes, a pointed guitar. bang: the head goes down"""
    p=Paint(36,46); c=18
    robe=(3,2,3,2)[kind]; hair=(2,1,3,3)[kind]
    for s in (-1,1):
        p.line([(c+s*2.4,28),(c+s*4,42)],robe,3.8); p.ell(c+s*4.6,43,3,1.8,3)
    p.poly([(c-6.5,17),(c+6.5,17),(c+4,31),(c-4,31)],robe)
    hy=9+bang*3
    p.ell(c,hy+3,7,8.5,hair)
    p.ell(c,hy+1,4.2,5.4,0)
    p.poly([(c-5,hy-2),(c,hy-6),(c+5,hy-2),(c+4,hy-2+bang*3),(c,hy-4+bang*3),(c-4,hy-2+bang*3)],hair)
    for s in (-1,1): p.line([(c+s*4.8,hy-2),(c+s*5.2,hy+9)],hair,2.4)
    g=outline(p.done(),3 if robe!=3 else 1)
    cc=c+1; hh=hy+2+bang
    for s in (-1,1): rect(g,cc+s*2-(1 if s<0 else 0),hh-1,cc+s*2+(0 if s<0 else 1),hh-1+(0 if bang else 1),3)
    rect(g,cc-1,hh+3,cc+1,hh+3+(1 if kind&1 or bang else 0),3)
    d=1 if kind<2 else -1
    q=Paint(38,48)
    def m(x): return x if d==1 else 38-x
    q.line([(m(15),28),(m(4),21)],3,2.4)
    q.poly([(m(14),25),(m(19),28),(m(30),25),(m(25),30),(m(30),36),(m(18),31),(m(12),32),(m(14),29)],1 if kind!=1 else 2)
    q.poly([(m(1),17),(m(6),20),(m(3),23)],0)
    o=outline(q.done(),3)[1:-1,1:-1]; stamp(g,o,0,0)
    line(g,m(5),22,m(18),29,0)
    for s,(x,y) in enumerate(((9,24),(22,29))):
        k=Paint(38,48); k.ell(m(x+(bang if s else 0)),y,2,1.9,0); stamp(g,outline(k.done(),3)[1:-1,1:-1],0,0)
    return g
@cached
def cathead_back(w,coat):
    h=R(w*.9); p=Paint(w+2,h+1); cx=(w+2)/2
    for s in (-1,1): p.poly([(cx+s*w*.5,h*.7),(cx+s*w*.44,0),(cx+s*w*.08,h*.35)],coat)
    p.ell(cx,h*.72,w*.5,h*.46,coat)
    g=outline(p.done(),3)
    for s in (-1,1): line(g,R(cx+s*w*.34),R(h*.24),R(cx+s*w*.36),R(h*.45),max(0,coat-1))
    for x in range(3,w-2,3): dot(g,x,h//2+2+(x%2)*2,max(0,coat-1))
    return g
CAND=((6,143,1),(13,146,0),(52,145,0),(59,142,1),(74,147,0),(122,147,0),(138,143,1),(145,146,0),(187,142,1),(194,146,0))
def battle(i,s):
    T=s/60
    cam=at("3/eye0",s)[0]-at("3/eye0",0)[0]
    sway=max(-9,min(9,R(cam*W/640)))
    beat=(i//8)&1
    p=Pic(battle_bg())
    # walls of loudspeakers
    for side in (0,1):
        x0=(-8 if side==0 else 150)+sway
        for cx in range(3):
            for cy in range(4): p.spr(cab((beat+cx+cy+side)&1),x0+cx*19,37+cy*24)
    p.spr(fire((i//4)%3),52+sway,90)
    p.spr(truss(),-15+sway,19)
    for k in range(17): p.spr(lamp((k+i//5)%3!=0),-6+k*13+sway,29-R((k*13+9)*6/230))
    # the four screens
    for k in range(4):
        x,y,sz=P("3/eye%d"%k,0); w=odd(R(sz*.33))
        v=math.sin(T*.6+k*.4)
        p.mid(screen(w+1,1 if v>.3 else -1 if v<-.3 else 0,(i+k*31)%89>=85,0),x+sway,y)
    p.spr(boards(),-15+sway,123)
    p.spr(pyre(),74+sway,122)
    gu=guitar(); p.spr(gu,100+sway-gu.shape[1]//2,27)
    # the strings, and the kittens that hang on them
    for k in range(7):
        a=P("3/string%d.0"%k,s); b=P("3/string%d.1"%k,s); c=P("3/string%d.2"%k,s)
        kx,ky,_=P("3/kitten%d"%k,s)
        v=(0,1,0,0,1,0,0)[k]
        p.line(a[0],a[1],b[0],b[1],v); p.line(b[0],b[1],c[0],c[1],v); p.line(c[0],c[1],kx,ky,v)
    for k in range(7):
        kx,ky,_=P("3/kitten%d"%k,s)
        p.mid(kitten(((i//8)+k)&1,(0,1,2,3,2,0,3)[k],(i//11+k*3)%4==0),kx,ky)
    for k in (0,3,1,2):
        x,y,_=P("3/player%d"%k,s)
        pl=player(((i//8)+k)&1,k); p.mid(pl,x+(-3,2,-2,3)[k],y-1)
    for k,(x,y,tall) in enumerate(CAND): p.stand(candle((i//4+k)%3,tall),x+sway,y+4)
    for k in range(2):
        x=(k*130+i*(1 if k==0 else -1)//2)%300-60; p.spr(haze(80,14,1,11+k),x,126+k*7)
    for k in range(17):
        x=k*13-8+sway+(k*7)%5; w=15+(k*5)%7; y=149+(k*11)%5-(1 if (i//8+k)%5==0 else 0)
        p.spr(cathead_back(w,(2,3,2,2,3,2)[k%6]),x,y)
    progress(p,i)
    return p

# ------------------------------------------------------------------ the result: inside the mouth
@cached
def result_bg():
    g=grid(W,HT,2)
    p=Paint(W,HT)
    for k in range(-1,11):
        x=k*21+2
        for top in (True,False):
            def y(v): return v if top else 159-v
            p.ell(x+9,y(1),12,8,1)
    stamp(g,p.done(),0,0)
    for k in range(-1,11):
        x=k*21+2
        for top in (True,False):
            def y(v): return v if top else 159-v
            q=Paint(W,HT); q.poly([(x+2,y(4)),(x+18,y(4)),(x+15,y(15)),(x+10,y(18)),(x+5,y(15))],0); stamp(g,outline(q.done(),3)[1:-1,1:-1],0,0)
    for side in (0,1):
        for k in range(4):
            y=22+k*30
            q=Paint(W,HT)
            def x(v): return v if side==0 else 200-v
            q.poly([(x(0),y),(x(9),y+4),(x(11),y+13),(x(9),y+22),(x(0),y+26)],0); stamp(g,outline(q.done(),3)[1:-1,1:-1],0,0)
    rect(g,14,20,185,139,0); rect(g,15,21,184,138,3)
    centre(g,25,"YOU HAVE BEEN MEASURED",0)
    text(g,24,37,"SCENE",1); text(g,111,37,"LOWEST FPS",1); line(g,22,46,177,46,2)
    for k,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE")): text(g,24,50+k*11,n,0)
    centre(g,96,"SPEED % = 4200/SECONDS",1)
    text(g,54,108,"CHECK",0)
    centre(g,128,"THAT IS ALL OF YOU.",1)
    return g
LOWX,LOWY=159,50; CHECKX,CHECKY=98,108; SAYY=118
@cached
def word(s,v): g=grid(width(s),7); text(g,0,0,s,v); return g

# ------------------------------------------------------------------ the whole show
def picture(n,va):
    if n<TITLE: return title(n)
    k,i=divmod(n-TITLE,SLOT); s=min(STEPS-1,i*60//RATE)
    if k==0: return flight(i,s)
    if k==1: return race(i,s)
    if k==2: return crowd(i,s,float(va[min(2999,1500+i*60//RATE)]))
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
def compose(p,g=None):
    if g is None: g=grid(W,HT,0)
    for o in p.ops:
        if o[0]=="s": stamp(g,o[1],o[2],o[3])
        else:
            c=clip(*o[2:])
            if c: run(g,o[1],*c)
    return g
def image(g,big=1):
    from PIL import Image
    a=np.array([(185,196,138),(138,150,96),(82,91,54),(30,36,20)],np.uint8)[g]
    return Image.fromarray(a).resize((g.shape[1]*big,g.shape[0]*big),Image.NEAREST)
