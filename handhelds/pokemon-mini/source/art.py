# art.py : every picture of the show, drawn for the Pokemon mini's 96 by 64 points.
# A picture is a background plus a list of figures and lines in front of it. 0 light, 1 dark, 2 grey (every other picture), -1 lets the back show.
# Places, sizes and movements come from the Dreamcast version (tools/show/show.npz); the pictures themselves are drawn here.
import os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def _show():
    for p in (os.environ.get("SHOW"),H+"/../../../tools/show/show.npz",H+"/../tools/show/show.npz"):
        if p and os.path.exists(p): return np.load(p)
Z=_show()
W,HT=96,64
RATE=36; TITLE=144; SLOT=378; SHOWN=TITLE+4*SLOT
def R(v): return int(math.floor(v+.5))
def PX(x): return x*W/640
def PY(y): return y*HT/480
def at(name,s): v=Z[name][min(s,len(Z[name])-1)]; return float(v[0]),float(v[1]),float(v[2])
def P(name,s): x,y,sz=at(name,s); return R(PX(x)),R(PY(y)),sz

# ------------------------------------------------------------------ drawing
def grid(w,h,v=-1): return np.full((h,w),v,np.int8)
def dot(g,x,y,v=1):
    if 0<=x<g.shape[1] and 0<=y<g.shape[0]: g[y,x]=v
def rect(g,x0,y0,x1,y1,v=1):
    x0=max(0,x0); y0=max(0,y0)
    if x1>=x0 and y1>=y0: g[y0:y1+1,x0:x1+1]=v
def box(g,x0,y0,x1,y1,edge=1,fill=0): rect(g,x0,y0,x1,y1,edge); rect(g,x0+1,y0+1,x1-1,y1-1,fill)
def art(g,x,y,s,key={"X":1,"o":0,":":2}):
    for j,row in enumerate(s.split("/")):
        for i,c in enumerate(row):
            if c in key: dot(g,x+i,y+j,key[c])
def pic(s):
    r=s.split("/"); g=grid(max(map(len,r)),len(r)); art(g,0,0,s); return g
def mir(s): return "/".join(r+r[::-1][1:] for r in s.split("/"))
def line(g,x0,y0,x1,y1,v=1):
    dx=abs(x1-x0); dy=-abs(y1-y0); sx=1 if x0<x1 else -1; sy=1 if y0<y1 else -1; e=dx+dy
    while 1:
        dot(g,x0,y0,v)
        if x0==x1 and y0==y1: break
        t=2*e
        if t>=dy: e+=dy; x0+=sx
        if t<=dx: e+=dx; y0+=sy
def ell(g,cx,cy,rx,ry,v):
    for y in range(int(cy-ry)-1,int(cy+ry)+2):
        for x in range(int(cx-rx)-1,int(cx+rx)+2):
            if ((x-cx)/(rx+.01))**2+((y-cy)/(ry+.01))**2<=1: dot(g,x,y,v)
def poly(g,pts,v):
    ys=[p[1] for p in pts]
    for y in range(max(0,int(min(ys))),min(g.shape[0],int(max(ys))+2)):
        xs=[]
        for k in range(len(pts)):
            (x0,y0),(x1,y1)=pts[k],pts[(k+1)%len(pts)]
            if (y0<=y<y1) or (y1<=y<y0): xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for a,b in zip(xs[::2],xs[1::2]): rect(g,int(math.ceil(a-.001)),y,int(math.floor(b+.001)),y,v)
def outline(g,v=1):
    """a ring of one point round a figure"""
    o=np.full((g.shape[0]+2,g.shape[1]+2),-1,np.int8); o[1:-1,1:-1]=g
    m=o>=0; n=m.copy()
    n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
    o[n&~m]=v; return o
def stamp(g,s,x,y):
    h,w=s.shape
    x0=max(0,x); y0=max(0,y); x1=min(g.shape[1],x+w); y1=min(g.shape[0],y+h)
    if x1>x0 and y1>y0:
        a=s[y0-y:y1-y,x0-x:x1-x]; d=g[y0:y1,x0:x1]; d[a>=0]=a[a>=0]
def checker(g,x0,y0,x1,y1,a,b,n=1,dx=0):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): dot(g,x,y,a if ((x+dx)//n+(y-y0)//n)%2 else b)

FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|J 1 1 1 5 2|K 5 5 6 5 5|L 4 4 4 4 7|M 5 7 7 5 5|N 6 5 5 5 5|O 2 5 5 5 2|P 6 5 6 4 4|Q 2 5 5 6 3|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|W 5 5 7 7 5|X 5 5 2 5 5|Y 5 5 2 2 2|Z 7 1 2 4 7|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|. 0 0 0 0 2|  0 0 0 0 0""".split("|")}
FONT["M"]=[17,27,21,17,17]; FONT["W"]=[17,17,21,21,10]   # the two letters that need five dots, so they are not read as H
def wide(c): return 5 if c in "MW" else 3
def width(s): return sum(wide(c)+1 for c in s)-1
def text(g,x,y,s,v=1):
    for c in s:
        w=wide(c)
        for j in range(5):
            for i in range(w):
                if FONT[c][j]>>(w-1-i)&1: dot(g,x+i,y+j,v)
        x+=w+1
def centre(g,y,s,v=1): text(g,(W-width(s))//2,y,s,v)

# ------------------------------------------------------------------ a picture: background and things in front
class Pic:
    def __init__(s,bg): s.bg=bg; s.ops=[]
    def spr(s,g,x,y):
        h,w=g.shape
        if x<W and y<HT and x+w>0 and y+h>0: s.ops.append(("s",g,x,y))
    def mid(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]//2)
    def line(s,x0,y0,x1,y1,v=1):
        c=clip(x0,y0,x1,y1)
        if c:
            if c[0]>c[2]: c=c[2:]+c[:2]
            s.ops.append(("l",v)+c)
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
CACHE={}
def cached(f):
    def g(*a):
        k=(f.__name__,)+a
        if k not in CACHE: CACHE[k]=f(*a)
        return CACHE[k]
    return g

# how far the scene is: the small bar at the top right, as on the Dreamcast
@cached
def bar(n):
    g=grid(20,5,0); rect(g,1,1,18,3,2); rect(g,1,1,n,3,1) if n else None; return g
def progress(p,i): p.spr(bar(min(18,i*19//SLOT)),74,1)

# ------------------------------------------------------------------ cats' heads
COATS=("orange","grey","white","dark")
@cached
def head(w,coat,mouth,shut=False):
    """a cat's head w points wide, seen from the front, mouth wide open for the next cat's body"""
    fur={"orange":2,"grey":2,"white":0,"dark":1}[coat]; ink=0 if coat=="dark" else 1
    if w<=9:
        T={3:"X.X/XXX/XXX",5:"X...X/XXXXX/XfXfX/XfffX/.XXX.",7:"X.....X/XX...XX/XfXXXfX/XXXfXXX/XfffffX/XfXXXfX/.XXXXX.",
           9:"X.......X/XX.....XX/XfXXXXXfX/XfffffffX/XooXfXooX/XfffffffX/XffXXXffX/.XfXXXfX./..XXXXX.."}
        s=T[w if w in T else w+1]; g=pic(s.replace("f","."))
        for j,row in enumerate(s.split("/")):
            for i,c in enumerate(row):
                if c=="f": g[j,i]=fur
        if coat=="dark" and w>=7:
            g[g==1]=1
            for j,row in enumerate(s.split("/")):
                for i,c in enumerate(row):
                    if c=="X" and 0<i<len(row)-1 and 2<j<len(s.split("/"))-1: g[j,i]=0
        return outline(g,0)
    h=R(w*.94); g=grid(w,h); c=(w-1)/2
    eh=max(3,R(w*.3)); top=eh-2
    for pts,inner in (([(w*.14,h*.5),(w*.14,0),(w*.46,top+1)],[(w*.2,h*.3),(w*.19,2.5),(w*.34,top+1)]),
                      ([(w*.54,top+1),(w*.9,0),(w*.9,h*.5)],[(w*.66,top+1),(w*.82,2.5),(w*.83,h*.3)])):
        poly(g,pts,1)
        if w>=13: poly(g,inner,0)
    cy=(top+h-1)/2; ry=(h-1-top)/2
    ell(g,c,cy,c,ry,1); ell(g,c,cy,c-1,ry-1,fur)
    ink=0 if coat=="dark" else 1
    # heavy eyes on the right half: a lid low over each
    ew=max(1,R(w*.11)); ey=R(cy-ry*.22); eh2=max(1,R(w*.09))
    for x in (R(w*.47),R(w*.76)):
        if shut: line(g,x-ew,ey+1,x+ew,ey+1,ink); continue
        rect(g,x-ew,ey,x+ew,ey+eh2,0); rect(g,x-ew,ey-1,x+ew,ey-1,1)
        rect(g,x,ey,x+(1 if ew>1 else 0),ey+eh2-(1 if eh2>1 else 0),1)
        rect(g,x-ew,ey+eh2+1,x+ew,ey+eh2+1,1) if w>=17 else None
    nx=R(w*.62); ny=R(cy+ry*.22)
    ell(g,nx,ny+1,max(1,w*.19),max(1,w*.11),0); rect(g,nx-1,ny,nx+(1 if w>=15 else 0),ny,1)
    if w>=15: line(g,nx,ny+1,nx,ny+2,1)
    if coat in("orange","grey") and w>=15:
        for x in (R(w*.56),R(w*.67)): line(g,x,top+2,x,top+2+w//12,1)
    # the mouth, wide open: the next cat comes out of it
    mx=w*.24; my=cy+ry*.36; r=max(1.5,w*.19)
    ell(g,mx,my,r+1.5,r+1,1); ell(g,mx,my,r+.5,r,0); ell(g,mx,my,r-.8,r*.8-.5,1)
    for x in range(R(mx-r)+2,R(mx+r)-1,2): dot(g,x,R(my-r*.8)+1,0); dot(g,x+1,R(my+r*.8)-1,0)
    o=outline(g,0)
    if w<11: return o
    wide=np.full((o.shape[0],o.shape[1]+w//3),-1,np.int8); wide[:,:o.shape[1]]=o      # the whiskers
    x=w-1; y=R(w*.62)
    line(wide,x,y,x+w//3+1,y-1,1); line(wide,x,y+2,x+w//3+1,y+4,1)
    return wide

@cached
def slice_(w,coat,ph):
    """a piece of a cat's long body, to be set one under the other"""
    g=grid(w+2,8,0)
    for y in range(8):
        g[y,1]=1; g[y,w]=1
        for x in range(2,w):
            v={"orange":2,"grey":2,"white":0,"dark":1}[coat]
            if coat=="orange" and y%4==0 and x<w-1: v=1 if (x<w//2+1) else 2
            if coat=="grey" and (x+y*2)%5==0: v=0
            if coat=="white" and x==w-1: v=2
            if coat=="dark" and x==2 and y%2==0: v=0
            g[y,x]=v
    return g

# ------------------------------------------------------------------ title
LOGO={"P":"XXXXX./XX..XX/XX..XX/XXXXX./XX..../XX..../XX....",
      "u":"....../....../XX..XX/XX..XX/XX..XX/XX..XX/.XXXXX",
      "r":"...../...../XX.XX/XXXX./XX.../XX.../XX...",
      "M":"XX...XX/XXX.XXX/XXXXXXX/XX.X.XX/XX...XX/XX...XX/XX...XX",
      "a":"....../....../.XXXX./....XX/.XXXXX/XX..XX/.XXXXX",
      "k":"XX..../XX..../XX..XX/XX.XX./XXXX../XX.XX./XX..XX"}
def logo(g,y):
    lw=sum(len(LOGO[c].split("/")[0])+1 for c in "PurMark")-1; x=(W-lw)//2
    for c in "PurMark":
        a=LOGO[c]
        for dx,dy,v in ((1,1,2),(0,0,1)):
            art(g,x+dx,y+dy,a,{"X":v})
            if c=="M": art(g,x+dx,y-2+dy,"X.....X/XX...XX",{"X":v})
        x+=len(a.split("/")[0])+1
MASCOT=mir("""X................../XXX................/XXXX.............../XXXooX............./XXoooXX............/XXoooooXXXXXXXXXXXX/XXooooX::::::::::::/XXoX:::::::::::::::/X::::::::::::::::::/X::::::::::::::::::""".replace("\n",""))
@cached
def mascot(blink,beat):
    """the orange cat with the measuring tape round its head, its eyes heavy"""
    w,h=37,30; g=grid(w,h); c=18
    for side in (0,1):
        def m(pts): return [(x if side==0 else w-1-x,y) for x,y in pts]
        poly(g,m([(4,0),(3,13),(15,6)]),1); poly(g,m([(5,3),(5,9),(10,6)]),0)
    ell(g,c,17,18,12.4,1); ell(g,c,17,17,11.4,2)
    for dx in (-3,0,3): line(g,c+dx,13,c+dx,14,1)
    for sx in (-1,1):
        x=c+sx*7
        ell(g,x,17,4,2.6,1); ell(g,x,17,3,1.6,0)
        if blink: rect(g,x-3,15,x+3,17,2); line(g,x-4,17,x+4,17,1)
        else: rect(g,x-1,17,x+1,18,1); rect(g,x-4,15,x+4,16,2); line(g,x-4,16,x+4,16,1)
    ell(g,c-3,23,4,3,0); ell(g,c+3,23,4,3,0)
    rect(g,c-2,20,c+2,21,1); dot(g,c-2,20,0); dot(g,c+2,20,0)
    art(g,c-5,23,"X...XXX...X/.XXX.X.XXX.",{"X":1}); line(g,c,21,c,23,1)
    for x,y in ((c-5,22),(c-3,21),(c+4,21),(c+6,22)): dot(g,x,y,1)
    # the measuring tape
    rect(g,1,8,w-2,12,0); line(g,1,7,w-2,7,1); line(g,1,12,w-2,12,1); line(g,1,7,1,12,1); line(g,w-2,7,w-2,12,1)
    for x in range(3+beat,w-2,2): line(g,x,8,x,8 if (x-beat)%6 else 10,1)
    return outline(g,0)
def title(n):
    s=n*60//RATE
    bg=grid(W,HT,0)
    logo(bg,2); centre(bg,11,"EMULATION BENCHMARKS")
    centre(bg,49,"POKEMON MINI"); centre(bg,58,"YOU ARE BEING MEASURED")
    text(bg,1,42,"V3")
    p=Pic(bg)
    beat=(n//9)&1
    w=(n//18)&1
    # seven whiskers, three on one side, four on the other, the low one heavier (the gold one)
    for y0,y1 in ((31,28+w),(34,34),(37,40-w)): p.line(29,y0,12,y1)
    for y0,y1 in ((30,26+w),(33,31),(36,37),(39,42-w)): p.line(67,y0,84,y1)
    p.line(67,40,84,43-w); 
    p.spr(mascot(120<=s<132,beat),29,17)
    return p

# ------------------------------------------------------------------ FLIGHT
@cached
def flight_bg(sway,beat):
    g=grid(W,HT,0)
    rect(g,0,0,95,13,2)                                   # the sky, darker above
    for y in range(14,20):
        for x in range(96):
            if (x+2*y)%4<(20-y)//2: g[y,x]=2
    # strings it all hangs from
    for x0,x1 in ((60,66),(72,79),(82,93),(25,22)): line(g,x0+sway,0,x1+sway,40,1)
    # the far hills: round sleeping heads along the horizon
    for x,y,r in ((2,39,7),(16,38,5),(29,39,6),(62,38,5),(76,39,7),(91,38,6)):
        x+=sway
        ell(g,x,y,r,r*.9,1); ell(g,x,y,r-1,r*.9-1,0)
        for s in (-1,1): line(g,x+s*(r//2)-1,y-r//2+1,x+s*(r//2)+1,y-r//2+1,1)
    rect(g,0,42,95,63,2)
    # the land of loudspeakers
    for k,(x,y,w,h) in enumerate(((0,40,9,12),(10,43,8,8),(19,41,7,9),(27,44,8,7),(58,43,7,7),(66,41,9,10),(76,44,8,8),(85,40,11,13),(3,53,11,11),(84,54,12,10),(16,52,9,8),(72,53,10,9),(37,43,7,6))):
        x+=sway; box(g,x,y,x+w-1,y+h-1,1,2); rect(g,x+1,y,x+w-2,y,0)    # quiet: only the lid catches the light
        cx=x+w//2; cy=y+h//2+1; r=(min(w,h)-3)/2
        b=(beat+k)&1
        ell(g,cx,cy,r,r,1); ell(g,cx,cy,r-1,r-1,2)
        dot(g,cx,cy,1)
        if b and r>2: dot(g,cx,cy,0)
    # the mound the chain grows out of
    ell(g,45+sway,70,34,14,1); ell(g,45+sway,70,33,13,0)
    for y in range(58,64):
        for x in range(10,82):
            if ((x-45-sway)/32)**2+((y-70)/12)**2<1 and (x*3+y*5)%7==0: g[y,x]=2
    return g
@cached
def screen(w,h,look,shut,ring=0):
    """a screen with a tired eye"""
    g=grid(w,h,1); rect(g,1,1,w-2,h-2,0)
    cx=(w-1)//2; cy=h//2
    if shut: line(g,2,cy,w-3,cy,1); dot(g,cx-2,cy+1,1); dot(g,cx+2,cy+1,1); return outline(g,ring)
    for x in range(2,w-2):
        u=(x-cx)/(cx-1.5); d=R((h/2-2.2)*(1-u*u))
        dot(g,x,cy-d,1); dot(g,x,cy+d,1)
    rect(g,cx-1+look,cy-1,cx+1+look,cy+1,1); 
    if h>=12: rect(g,cx-1+look,cy-2,cx+1+look,cy+2,1); dot(g,cx-2+look,cy,1); dot(g,cx+2+look,cy,1)
    dot(g,cx+look,cy,0)
    return outline(g,ring)
def odd(v): return int(v)|1
def flight(i,s):
    cam=at("0/eye0",s)[0]; sway=max(-1,min(1,R(PX(cam-490))))
    p=Pic(flight_bg(sway,(i//9)&1))
    # motes drifting in the sky
    for n in range(3):
        x=(n*37+9-i//6)%96; y=(n*11+4-i//11)%30
        p.spr(MOTE,x,y)
    ex,ey,_=P("0/eye0",s)
    p.line(ex-5,0,ex-5,ey-6); p.line(ex+5,0,ex+5,ey-6)
    T=s/60
    p.mid(screen(17,13,R(math.sin(T*.6)*1.4),(i%84)>=80),ex,ey)
    # the chain: from the lowest up, each body out of the mouth below
    cats=[]
    for k in range(6):
        x,y,sz=at(f"0/cat{k}",s)
        w=max(3,min(33,odd(R(sz*.34)))) 
        cats.append((R(PX(x)),R(PY(y)),w,COATS[(0,1,2,3,0,2)[k]]))
    for k,(cx,cy,w,coat) in enumerate(cats):
        if cy+w<0: break
        if k:
            px,py,pw,_=cats[k-1]
            bw=max(3,odd(R(w*.34))); y0=py+R(pw*.22); y1=cy+R(w*.34); px-=R(pw*.26) if pw>=11 else 0
            if y0>y1:
                ys=list(range(y0-7,y1-1,-7))
                if not ys or ys[-1]>y1: ys.append(y1)
                for y in ys:
                    if y>=64 or y<-4: continue
                    u=min(1,(y0-y-3)/max(1,y0-y1)); x=R(px+(cx-px)*u+math.sin(u*math.pi)*(2 if k%2 else -2))
                    p.spr(slice_(bw,coat,0),x-(bw+2)//2,y)
        g=head(w,coat,True,(i+k*37)%97>=92)
        p.spr(g,cx-(w+4)//2,cy-g.shape[0]//2)
    progress(p,i)
    return p
MOTE=pic(".o./oXo/.o.")

# ------------------------------------------------------------------ RACE
@cached
def race_bg(fx,phase):
    """sky, the tongue of a road between teeth"""
    g=grid(W,HT,1)
    for y in range(20,36):
        for x in range(96):
            if y>=30 or (x+2*y)%4<(y-20)//3+1: g[y,x]=2
    for y in range(36,64):
        for x in range(96):
            if y<44 and (x+2*y)%4<(44-y)//2: g[y,x]=2
    top=30
    def edge(d,y):
        u=(y-top)/(63-top)
        return (fx-6)+((4)-(fx-6))*u if d<0 else (fx+6)+(99-(fx+6))*u
    for y in range(top,64):
        a=R(edge(-1,y)); b=R(edge(1,y))
        rect(g,a,y,b,y,2)
        z=190/(y-top+4)
        for x in range(max(0,a+2),min(96,b-1)):
            u=(x-fx)*z
            if int(z*1.3+phase/2+(int(u/40)&1)*1.5)%3==0 and (int(u/9)+y)%3==0: g[y,x]=0
        dot(g,a,y,1); dot(g,b,y,1)
    # teeth in dark gums, nearer and larger
    for d in (-1,1):
        for t in range(10):
            u=((t+phase/6)/10)**1.7
            y=R(top+1+u*(66-top)); hh=2+R(u*11); tw=2+R(u*8)
            x=R(edge(d,min(63,y)))
            x0=x-tw if d<0 else x+1
            rect(g,x0-1,y-hh-1,x0+tw,y+1+hh//4,1)
            rect(g,x0,y-hh,x0+tw-1,y-1,0)
            if tw>=4:
                dot(g,x0,y-hh,1); dot(g,x0+tw-1,y-hh,1)
                line(g,x0+tw-2,y-hh+2,x0+tw-2,y-2,2)
    return g
@cached
def banner(lift):
    g=grid(17,13)
    for x,f in ((2,lift==1),(13,lift==0)):
        rect(g,x,5,x+1,11-(1 if f else 0),1); d=-1 if x<8 else 1
        dot(g,x+d,11-(1 if f else 0),1)
    rect(g,0,0,16,6,1)
    for x in range(1,16):
        for y in range(1,6): g[y,x]=0 if ((x-1)//2+(y-1)//2)%2 else 1
    return outline(g,0)
# cars seen from behind: a windscreen frame, a light body with lamps, two black wheels
@cached
def car(w,colour):
    body=(0,0,2)[colour]
    if w<=3: return outline(pic({0:"ooo/ooo/X.X",1:"ooo/XXX/X.X",2:":::/:::/X.X"}[colour]),1)
    ch=max(1,R(w*.26)); bh=max(2,R(w*.34)); wh=max(1,R(w*.13)); g=grid(w,ch+bh+wh)
    m=max(1,R(w*.2))
    rect(g,m,0,w-1-m,ch-1,body)                          # the cabin
    if w>=9: rect(g,m+1,1,w-2-m,ch-1,1)                  # its window
    rect(g,0,ch,w-1,ch+bh-1,body)
    line(g,1,ch,w-2,ch,1)
    if w>=9:
        for x in (1,w-3): rect(g,x,ch+2,x+1,ch+2,1)        # lamps
    if w>=13: line(g,5,ch+bh-2,w-6,ch+bh-2,1)
    ww=max(1,R(w*.2))
    rect(g,0,ch+bh,ww,ch+bh+wh-1,1); rect(g,w-1-ww,ch+bh,w-1,ch+bh+wh-1,1)
    return outline(g,1)
def carw(sz): return max(3,min(21,odd(R(sz*.29))))
def race(i,s):
    fx,fy,_=P("1/finish0",s)
    p=Pic(race_bg(fx,(i//2)%6))
    p.mid(banner((i//7)&1),fx,fy-7)
    ex,ey,_=P("1/eye0",s); T=s/60
    p.mid(screen(11,11,R(math.sin(T*.57)*1.4),(i%115)>=111),ex,ey)
    order=sorted(range(6),key=lambda c:at(f"1/car{c}.0",s)[1])
    for c in order:
        lvl=0; top=None
        while f"1/car{c}.{lvl}" in Z.files:
            x,y,sz=at(f"1/car{c}.{lvl}",s)
            colour=(1,0,2)[int(Z[f"1/car{c}.{lvl}"][s][3])%3]
            w=carw(sz)
            if lvl and w<5: break
            g=car(w,colour)
            gx=R(PX(x))-g.shape[1]//2
            bottom=R(PY(y))+g.shape[0]//2 if lvl==0 else top+3
            if lvl==0: bottom=min(63+2,R(PY(y))+R(sz*.08))
            gy=bottom-g.shape[0]
            if lvl and gy<23: break
            p.spr(g,gx,gy); top=gy; lvl+=1
    progress(p,i)
    return p

# ------------------------------------------------------------------ CROWD
CATX=47
@cached
def crowd_bg(wave,look):
    g=grid(W,HT,1)
    # the brick wall in the light
    for y in range(3,50):
        for x in range(19,77):
            d=((x-47)/27)**2+((y-27)/27)**2
            mortar=(y%4==0) or (x+(y//4)%2*4)%8==0
            if d<.33: g[y,x]=2 if mortar else 0
            elif d<1.0: g[y,x]=1 if mortar else 2
            elif not mortar: g[y,x]=2 if (x+y)%3==0 else 1
    # the stage
    ell(g,47,48,23,5,0); ell(g,47,47,23,4.6,1); ell(g,47,47,21.6,3.6,0); ell(g,47,47,14,2,2); ell(g,47,47,12,1.2,0)
    # the curtains, their folds moving
    for side in (0,1):
        for y in range(0,50):
            sh=R(1.1*math.sin(y*.16+wave*math.pi/4+side*2))
            for n in range(20):
                x=n if side==0 else 95-n
                q=(n+(sh if 1<n<18 else 0))%6
                v=(1,1,2,0,2,1)[q]
                if n>=19: v=0
                g[y,x]=v
    # the audience, seen from behind: two rows of heads with ears
    rect(g,0,50,95,63,2); line(g,0,50,95,50,1)
    rows=((51,13,4),(58,14,10))
    BACK=pic("X.......X/XX.....XX/XXXXXXXXX/XXXXXXXXX/XXXXXXXXX/.XXXXXXX./..XXXXX..")
    for row,(y,step,off) in enumerate(rows):
        head_=outline(BACK,2)
        for k in range(-1,10):
            x=off+k*step+((k*5+row*3)%3-1); stamp(g,head_,x-5,y-1)
        rect(g,0,y+7,95,y+7 if row==0 else 63,1)
    if look:
        # now they all look at you
        for row,(y,step,off) in enumerate(rows):
            for k in range(-1,10):
                x=off+k*step+((k*5+row*3)%3-1)
                if (k+row*2)%3>=look: continue
                for d in (-3,2): rect(g,x+d,y+3,x+d+1,y+4,0); dot(g,x+d+(d<0),y+4,1)
    return g
@cached
def mic(mouth,blink):
    """the microphone, a ball of wire with a face, a measuring tape round it"""
    g=grid(15,19)
    rect(g,5,13,9,18,1); line(g,6,13,6,17,0)
    ell(g,7,7,7,7,1); ell(g,7,7,6,6,0)
    for y in range(2,13):
        for x in range(1,14):
            if g[y,x]==0 and (x%3==1 or y%3==0): g[y,x]=2
    rect(g,1,6,13,8,0); line(g,1,5,13,5,1); line(g,1,9,13,9,1)
    for x in range(2,13,2): dot(g,x,6,1)
    if mouth: ell(g,7,11,3,.6+mouth,0); ell(g,7,11,2,mouth-.3,1)
    else: line(g,5,11,9,11,1)
    return outline(g,0)
COMIC=("..X...........X../..XXX.......XXX../..XooXXXXXXXooX../..XoooooooooooX../.XoooooooooooooX./.XoXXXoooooXXXoX./.XooXXoooooXXooX./.XoooooooXoooooX./"
       "..XooooXoXooooX../...XXXXXXXXXXX.../....X:::::::X..../...XX:::::::XX.X./...X::ooooo::XXX./...X::ooooo::X.../...XX:ooooo:XX.../....X:::::::X..../....X::XXX::X..../....XooX.XooX..../....XXXX.XXXX....")
@cached
def comic(): g=pic(COMIC); g[g==0]=2; art(g,0,0,COMIC,{':':0}); return outline(g,0)
@cached
def laugher(step,open_):
    """the laughter: a great mouth on two thin legs"""
    g=grid(13,20)
    ell(g,6,6,5,6,1); ell(g,6,6,4,5,2)
    ell(g,5,7,3,2+open_,0); ell(g,5,7,2,1+open_,1); rect(g,4,5-open_,7,5-open_,0)
    for d,x in ((step,4),(1-step,8)):
        line(g,x,11,x+(-2 if d else 0),15,1); line(g,x+(-2 if d else 0),15,x,18,1); line(g,x-2,19,x,19,1)
    line(g,11,8,12,11,1)
    return outline(g,0)
HAND=pic("oXXo/XooX/XooX/oXXo")
def voice(s,N): return float(N["va"][min(2999,1500+s)])
def crowd(i,s,va,look):
    s30=s
    p=Pic(crowd_bg((i//7)%8,look))
    bx,by,_=P("2/comedian0.0",s); mx,my,_=P("2/comedian1.0",s)
    m=0 if va<.02 else 1 if va<.1 else 2
    cat=comic(); cy=by+1-cat.shape[0]//2
    # the paws hold it up
    top=cy+1
    p.spr(cat,bx-cat.shape[1]//2,cy)
    mc=mic(m,False); gy=my-8
    for d in (-1,1):
        p.line(bx+d*5,cy+12,mx+d*4,gy+17,0); p.line(bx+d*6,cy+12,mx+d*5,gy+17,1); p.line(bx+d*4,cy+12,mx+d*3,gy+17,1)
    p.spr(mc,mx-mc.shape[1]//2,gy)
    lx=R(PX(at("2/laughter0",s)[0])); ly=R(PY(at("2/laughter0",s)[1]))
    if lx<104: p.spr(laugher((i//6)&1,1 if (i//4)&1 else 0),lx-7,ly-11+((i//6)&1))
    progress(p,i)
    return p

# ------------------------------------------------------------------ BATTLE
@cached
def guitar():
    g=grid(21,48)
    poly(g,[(10,0),(13,3),(12,9),(8,9),(7,3)],2)
    for y in (2,5): dot(g,6,y,0); dot(g,14,y,0)
    rect(g,9,9,11,37,1); line(g,10,9,10,37,0)
    for y in range(12,37,3): dot(g,9,y,2); dot(g,11,y,2)
    poly(g,[(5,33),(10,37),(15,33),(20,47),(16,47),(10,41),(4,47),(0,47)],2)
    rect(g,8,35,12,39,0); line(g,10,35,10,39,1)
    return outline(g,1)
@cached
def pupil(look):
    g=grid(5,5); rect(g,1,0,3,4,1); rect(g,0,1,4,3,1); dot(g,2+look,2,0); return g
@cached
def battle_bg(sway,fire,beat):
    g=grid(W,HT,1)
    # the truss with its lamps
    for y in (9,13): line(g,0,y+1,95,y-1,0)
    for x in range(1,96,6):
        yy=R(10-x/48)
        line(g,x,yy,x+3,yy+3,2); line(g,x+3,yy+3,x+6,yy,2)
        if (x//6+beat)%3: rect(g,x+2,yy+5,x+3,yy+6,0)
    # the walls of loudspeakers
    for side in (0,1):
        x0=(0 if side==0 else 80)+sway
        rect(g,x0-1,17,x0+16,49,1); line(g,x0 if side else x0+15,17,x0 if side else x0+15,48,2); 
        for k,y in enumerate((18,29,40)):
            for x in (x0,x0+8):
                box(g,x,y,x+7,y+9,1,1); line(g,x,y,x+6,y,2); line(g,x,y,x,y+8,2)
                r=3 if (beat+k+side)%2 else 2.4
                ell(g,x+3.5,y+4.5,r,r,2); ell(g,x+3.5,y+4.5,r-1,r-1,1); rect(g,x+3,y+4,x+4,y+5,2)
    # the fire behind the band
    for n,(cx,w) in enumerate(((36,9),(60,9))):
        cx+=sway
        for x in range(cx-w,cx+w+1):
            u=1-abs(x-cx)/(w+1)
            t=int(3+8*u+2*math.sin(x*1.9+fire*1.7+n))
            for y in range(48-t,49):
                v=2 if y<48-t+3 else 0
                if y>43 and (x+y+fire)%3==0: v=2
                dot(g,x,y,v)
    # the stage: boards, candles, the guitar's foot
    rect(g,0,49,95,58,2); line(g,0,49,95,49,0)
    for y in (52,55): line(g,0,y,95,y,1)
    for x in range(3,96,13): dot(g,x+y%5,53,1); dot(g,(x+7)%96,56,1)
    rect(g,40+sway,49,56+sway,52,1); line(g,41+sway,50,55+sway,50,0)
    for k,x in enumerate((4,8,27,31,65,69,86,90)):
        x+=sway; rect(g,x-1,52,x+1,57,1); line(g,x,53,x,56,0)
        rect(g,x-1,49+(fire+k)%2,x+1,51,1); dot(g,x,50+(fire+k)%2,0); dot(g,x,51,0)
    # the first heads of the audience
    rect(g,0,62,95,63,1)
    for k,x in enumerate(range(2,100,9)):
        y=61+(k%2)
        ell(g,x,y+2,4,3,1)
        for d in (-1,1):
            poly(g,[(x+d*4,y-3),(x+d*4,y+1),(x+d*1,y)],1); line(g,x+d*4,y-3,x+d*1,y,0)
        line(g,x-1,y,x+1,y,0)
    # the four screens and the giant guitar in front of them
    for k in range(4):
        x,y,_=P(f"3/eye{k}",0)
        e=screen(11,10,0,False,1).copy(); h,w=e.shape
        rect(e,w//2-2,h//2-2,w//2+2,h//2+2,0); dot(e,w//2-3,h//2,1); dot(e,w//2+3,h//2,1)
        stamp(g,e,x+sway-w//2,y+1-h//2)
    gu=guitar(); stamp(g,gu,48+sway-gu.shape[1]//2,3)
    return g
KIT=("o.....o/oo...oo/ooooooo/oXXoXXo/ooooooo/oooXooo/.oXoXo./o.ooo.o/.ooooo./..ooo../.oo.oo./.o...o.",
     "o.....o/oo...oo/ooooooo/oXXoXXo/ooooooo/oooXooo/.ooXoo./..ooo../ooooooo/o.ooo.o/..o.o../..o.o..")
@cached
def kitten(pose,fur):
    k=KIT[pose].replace("o","O")
    g=pic(k.replace("O","."))
    for j,row in enumerate(k.split("/")):
        for i,c in enumerate(row):
            if c=="O": g[j,i]=fur
    return outline(g,1)
PLAYER=("...:::::.../..:::::::../..::ooo::../..:oXoXo:../..::ooo::../..::oXo::../...XXXXX.../..XXXXXXX../.o.XXXXX.o./...XXXXX.../...XX.XX.../...XX.XX.../..ooo.ooo..",
        ".........../...:::::.../..:::::::../..:::::::../..::ooo::../..:oXoXo:../..::XXX::../..XXXXXXX../.oXXXXXXXo./...XXXXX.../...XX.XX.../...XX.XX.../..ooo.ooo..")
@cached
def player(bang,kind):
    g=pic(PLAYER[bang])
    if kind in (0,3):
        d=1 if kind==0 else -1
        def m(x): return x if d==1 else 10-x
        line(g,m(0),6,m(5),9,0); line(g,m(0),7,m(5),10,1)
        poly(g,[(m(4),8),(m(10),9),(m(8),10),(m(10),12),(m(4),10)],0)
    return g
def battle(i,s):
    T=s/60
    cam=at("3/eye0",s)[0]-at("3/eye0",0)[0]
    sway=max(-3,min(3,R(PX(cam))))
    p=Pic(battle_bg(sway,(i//4)%3,(i//9)&1))
    for k in range(4):
        x,y,_=P(f"3/eye{k}",0); x+=sway
        look=1 if math.sin(T*.6+k*.4)>.3 else -1 if math.sin(T*.6+k*.4)<-.3 else 0
        if (i+k*31)%97>=93: p.mid(screen(11,10,0,True,1),x,y+1)
        else: p.mid(pupil(look),x,y+1)
    for k in range(7):
        a=P(f"3/string{k}.0",s); c=P(f"3/string{k}.2",s)
        p.line(a[0],a[1],c[0],c[1],0)
    pts=[]
    for k in range(7):
        kx,ky,_=P(f"3/kitten{k}",s)
        pts.append((kx,ky))
    for k,(kx,ky) in enumerate(pts):
        p.mid(kitten(((i//11)+k)&1,(0,2,0,0,2,0,0)[k]),kx,ky+1)
    for k in range(4):
        x,y,_=P(f"3/player{k}",s)
        pl=player(((i//9)+k)&1,k); p.mid(pl,x+(-2,1,-1,2)[k],y)
    progress(p,i)
    return p

# ------------------------------------------------------------------ the result: inside the mouth
def mouth_bg():
    g=grid(W,HT,0)
    for x in range(-2,96,8):
        for top in (True,False):
            def y(v): return v if top else 63-v
            poly(g,[(x+1,y(0)),(x+7,y(0)),(x+4,y(3))],1)
            line(g,x+8,y(0),x+8,y(1),1)
    return g
def result(low,check,right):
    g=mouth_bg()
    centre(g,4,"YOU HAVE BEEN MEASURED")
    text(g,5,11,"SCENE"); text(g,45,11,"FPS"); text(g,66,11,"LOWEST"); line(g,3,17,92,17,2)
    for k,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE")):
        y=20+k*7; text(g,5,y,n); text(g,45,y,"36"); 
    return g

# ------------------------------------------------------------------ the whole show
def looking(s):
    """how many of the audience look at you: none, then more and more"""
    return 0 if s<466 else 1 if s<480 else 2 if s<494 else 3
def picture(n,NOTES):
    if n<TITLE: return title(n)
    k,i=divmod(n-TITLE,SLOT); s=min(599,i*60//RATE)
    if k==0: return flight(i,s)
    if k==1: return race(i,s)
    if k==2: return crowd(i,s,float(NOTES["va"][min(2999,1500+i*60//RATE)]),looking(s))
    return battle(i,s)
def run(g,x0,y0,x1,y1,v):
    """a dark (1) or light (0) line as the console draws it: one step along the longer side for every point"""
    dx,dy=abs(x1-x0),abs(y1-y0); sx=1 if x1>=x0 else -1; sy=1 if y1>=y0 else -1; major=max(dx,dy); minor=min(dx,dy); e=major//2
    for i in range(major+1):
        g[y0,x0]=v
        e-=minor; side=e<0
        if side: e+=major
        if dx>=dy: x0+=sx; y0+=sy if side else 0
        else: y0+=sy; x0+=sx if side else 0
def compose(p):
    g=p.bg.copy()
    for o in p.ops:
        if o[0]=="s": stamp(g,o[1],o[2],o[3])
        else: run(g,*o[2:],o[1])
    return g
def image(g,big=5):
    from PIL import Image
    a=np.array([232,30,128],np.uint8)[g]
    return Image.fromarray(a).resize((g.shape[1]*big,g.shape[0]*big),Image.NEAREST)
