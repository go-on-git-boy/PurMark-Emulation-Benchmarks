# art.py : every picture of the show, drawn for the GameKing's 48 by 32 points in four shades.
# A picture is a background plus figures and lines in front of it. Shades: 0 white, 1 light grey, 2 dark grey, 3 black.
# Places, sizes and movements come from the Dreamcast version (tools/show); the pictures themselves are drawn here.
import os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def near(n):
    for p in (os.environ.get(n.split(".")[0].upper()),H+"/../../../tools/show/"+n,H+"/../tools/show/"+n):
        if p and os.path.exists(p): return p
    raise SystemExit(n+" not found (tools/show in the repository)")
Z=np.load(near("show.npz")); NOTES=np.load(near("notes.npz"))
W,HT=48,32
TITLE=240; SLOT=630; STEPS=600; SHOWN=TITLE+4*SLOT

def R(v): return int(math.floor(v+.5))
def at(name,s): v=Z[name][min(s,len(Z[name])-1)]; return float(v[0]),float(v[1]),float(v[2]),v[3]
def P(name,s): x,y,sz,_=at(name,s); return R(x*W/640),R(y*HT/480),sz*W/640

# ------------------------------------------------------------------ drawing
KEY={"o":0,"-":1,"=":2,"#":3}
def grid(w,h,v=-1): return np.full((h,w),v,np.int8)
def pic(s):
    r=s.split("/"); g=grid(max(map(len,r)),len(r))
    for j,row in enumerate(r):
        for i,c in enumerate(row):
            if c in KEY: g[j,i]=KEY[c]
    return g
def mir(s): return "/".join(r+r[::-1][1:] for r in s.split("/"))
def dot(g,x,y,v):
    if 0<=x<g.shape[1] and 0<=y<g.shape[0]: g[y,x]=v
def rect(g,x0,y0,x1,y1,v):
    x0=max(0,x0); y0=max(0,y0)
    if x1>=x0 and y1>=y0: g[y0:y1+1,x0:x1+1]=v
def line(g,x0,y0,x1,y1,v):
    dx,dy=abs(x1-x0),abs(y1-y0); sx=1 if x1>=x0 else -1; sy=1 if y1>=y0 else -1; major=max(dx,dy); minor=min(dx,dy); e=major//2
    for i in range(major+1):
        dot(g,x0,y0,v)
        e-=minor; side=e<0
        if side: e+=major
        if dx>=dy: x0+=sx; y0+=sy if side else 0
        else: y0+=sy; x0+=sx if side else 0
def stamp(g,s,x,y):
    h,w=s.shape
    x0=max(0,x); y0=max(0,y); x1=min(g.shape[1],x+w); y1=min(g.shape[0],y+h)
    if x1>x0 and y1>y0:
        a=s[y0-y:y1-y,x0-x:x1-x]; d=g[y0:y1,x0:x1]; d[a>=0]=a[a>=0]
def ring(g,v):
    o=np.full((g.shape[0]+2,g.shape[1]+2),-1,np.int8); o[1:-1,1:-1]=g
    m=o>=0; n=m.copy()
    n[1:]|=m[:-1]; n[:-1]|=m[1:]; n[:,1:]|=m[:,:-1]; n[:,:-1]|=m[:,1:]
    o[n&~m]=v; return o

# letters 3 by 5 (M and W 5 wide)
FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|K 5 5 6 5 5|L 4 4 4 4 7|N 6 5 5 5 5|O 2 5 5 5 2|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|Y 5 5 2 2 2|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|  0 0 0 0 0""".split("|")}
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
def centre(g,y,s,v): text(g,(W-width(s)+1)//2,y,s,v)

class Pic:
    def __init__(s,bg): s.bg=bg; s.ops=[]
    def spr(s,g,x,y): s.ops.append(("s",g,x,y))
    def mid(s,g,x,y): s.spr(g,x-g.shape[1]//2,y-g.shape[0]//2)
    def line(s,x0,y0,x1,y1,v):
        c=clip(x0,y0,x1,y1)
        if c: s.ops.append(("l",v)+c)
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
def cached(f):
    C={}
    def g(*a):
        if a not in C: C[a]=f(*a)
        return C[a]
    return g

# how far the scene is: the small bar at the top right, as on the Dreamcast
@cached
def bar(n):
    g=grid(10,3,3); rect(g,1,1,n,1,0) if n else None; return g
def progress(p,s): p.spr(bar(min(8,s*9//STEPS)),37,0)

# ------------------------------------------------------------------ title: logo, the cat with the tape, the console's name
# P u r M a r k, the M with the cat's ears
LOGO=("###./#..#/###./#.../#...","..././#.#/#.#/###",".../.../###/#../#..","#...#/##.##/#.#.#/#...#/#...#",".../###/..#/###/###",".../.../###/#../#..","#../#.#/##./#.#/#.#")
def logo(g,y):
    x=(W-(4+3+3+5+3+3+3+6))//2
    for k,a in enumerate(LOGO):
        a=a.replace("..././","..././")
        rows=a.split("/")
        if k==1: rows=["...","...","#.#","#.#","###"]
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=="#": dot(g,x+i,y+j,0)
        if k==3:
            for dx,dy in ((0,-1),(0,-2),(1,-1),(4,-1),(4,-2),(3,-1)): dot(g,x+dx,y+dy,0)
        x+=max(map(len,rows))+1
# the orange cat: ears, the measuring tape round its head (wider than the head), heavy eyes, nose, stoned grin
CAT=[
"....-.............-....",
"....--...........--....",
"....-o-.........-o-....",
"....-oo---------oo-....",
"#######################",
"#ooooooooooooooooooooo#",
"#o#o#o#o#o#o#o#o#o#o#o#",
"#######################",
"..#--=---=--=---=--#...",
"..#-######---######-#..",
"..#--oo#o-----o#oo--#..",
"..#--oo#o--=--o#oo--#..",
"..#---==--===--==---#..",
"..#------oo#oo------#..",
"...#--#-ooo#ooo-#--#...",
"....#--#########--#....",
".....#####ooo#####.....",
".........#####.........",
]
def mascot(blink):
    rows=list(CAT)
    if blink: rows[10]="..#--------------- --#.."; rows[11]="..#--####--=--####--#.."
    rows=[r.replace(" ","-")[:23] for r in rows]
    return pic("/".join(rows))
@cached
def title_bg():
    g=grid(W,HT,3)
    logo(g,2)
    centre(g,27,"GAMEKING",0)
    text(g,40,9,"V2",1)
    return g
MASC=cached(lambda b:mascot(b))
def title(n):
    p=Pic(title_bg())
    w=(n//30)&1
    # seven whiskers, three on one side and four on the other, the low one gold (here: the brightest)
    for y0,y1 in ((19,16+w),(20,20),(21,24-w)): p.line(12,y0,2,y1,2)
    for y0,y1 in ((19,15+w),(20,18),(21,21)): p.line(35,y0,45,y1,2)
    p.line(35,22,45,25-w,0)
    p.spr(MASC(150<=n<160),12,8)
    return p

# ------------------------------------------------------------------ FLIGHT: a chain of cats over a land of loudspeakers
# heads: f = the fur's shade. Widths 3,5,7,9,11,13; a light or grey head stands out against the dark sky by itself, so it
# carries only its face: two heavy eyes, the mouth wide open at the lower left (the next cat comes out of it), its teeth
HEADS={3:"f.f/fff/#ff",
 5:"f...f/ff.ff/f#f#f/fffff/##ff./.ff..",
 7:"f.....f/ff...ff/fffffff/f##f##f/ff#ff#f/o#offff/###fff./o#off../.fff...",
 9:"f.......f/ff.....ff/fffffffff/fffffffff/f##fff##f/ff#ffff#f/fffffffff/#o#o#ffff/#####fff./#o#o#ff../.fffff...",
 11:"f.........f/ff.......ff/f=f.....f=f/fffffffffff/fffffffffff/f###fff###f/fo#fffff#of/fffffffffff/#o#o##f#fff/######ffff./######fff../#o#o#fff.../.ffffff....",
 13:"f...........f/ff.........ff/f=ff.....ff=f/fffffffffffff/fffffffffffff/f####fff####f/ffo#fffff#off/fffffffffffff/fffffffff=fff/#o#o#o#ffffff/#######ffffff/#######fffff./#o#o#o#ffff../.ffffffff...."}
FUR=(0,1,0,3,0,0,1,0)   # the Dreamcast's eight coats as shades
@cached
def head(w,coat,shut):
    s=HEADS[w]; f=FUR[coat]
    g=pic(s.replace("f",{0:"o",1:"-",3:"#"}[f]))
    rows=s.split("/")
    if f==3:   # the dark cat: black with light eyes and teeth, a light rim round it
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c=="#" and j<len(rows)*.6: g[j,i]=0
    if shut and w>=9:
        for j,row in enumerate(rows):
            for i,c in enumerate(row):
                if c in "o#" and j==len(rows)//2+(0 if w<11 else 0): g[j,i]=f
    return ring(g,0 if f==3 else 3)
@cached
def neck(w,coat):
    f=FUR[coat]; g=grid(w+2,4,3)
    for y in range(4):
        for x in range(1,w+1): g[y,x]=f
        if coat in (0,4) and y%4==1: g[y,1:max(2,w//2+1)]=1
        if f==3: g[y,0]=0; g[y,w+1]=0
    return g
@cached
def speaker(w,h,b):
    g=grid(w,h,3); rect(g,1,0,w-2,0,1)
    cx=(w-1)//2; cy=h//2
    if w>=5 and h>=5: rect(g,cx,cy-1,cx+1,cy,2); dot(g,cx,cy,1 if b else 2)
    else: dot(g,cx,cy,2 if b else 3)
    return g
@cached
def flight_bg(sway,beat):
    g=grid(W,HT,2)
    for y in range(12,22):
        for x in range(W):
            if (x+2*y)%4<(y-10)//2: g[y,x]=1
    # strings it all hangs from
    for x0,x1 in ((30,28),(41,44)): line(g,x0+sway,0,x1+sway,19,1)
    # sleeping heads along the horizon
    for x,y,r in ((3,21,3),(11,20,2),(33,21,2),(40,20,3),(47,21,2)):
        x+=sway
        rect(g,x-r+1,y-2,x+r-1,y-2,1); rect(g,x-r,y-1,x+r,y+1,1); dot(g,x-1,y,3); dot(g,x+1,y,3)
    rect(g,0,22,W-1,31,1)
    # the land of loudspeakers
    for k,(x,y,w,h) in enumerate(((0,21,4,5),(5,23,5,5),(11,21,4,4),(16,23,3,4),(30,23,3,4),(34,21,4,5),(39,23,5,5),(44,20,4,6),(1,26,6,6),(41,27,7,5),(8,28,5,4),(35,27,5,5))):
        stamp(g,speaker(w,h,(beat+k)&1),x+sway,y)
    # the pink mound the chain grows out of
    for y in range(26,32):
        half=R(13*math.sqrt(max(0,1-((y-33)/8)**2)))
        rect(g,23+sway-half,y,23+sway+half,y,1); dot(g,23+sway-half-1,y,3); dot(g,23+sway+half+1,y,3)
    for x,y in ((15,30),(20,28),(27,29),(32,31),(23,31),(17,27),(30,27),(12,31)): dot(g,x+sway,y,2)
    return g
# a screen with a tired eye: white, dark lids, a pupil that looks about
@cached
def screen(w,h,look,shut):
    g=grid(w,h,3); rect(g,1,1,w-2,h-2,0)
    cx=(w-1)//2; cy=h//2
    if shut: rect(g,1,1,w-2,h-2,1); line(g,2,cy,w-3,cy,3); return g
    for x in range(2,w-2): dot(g,x,cy-2 if h>=7 else cy-1,3)
    dot(g,1,cy-1 if h>=7 else cy,3); dot(g,w-2,cy-1 if h>=7 else cy,3)
    if h>=7: rect(g,cx-1+look,cy-1,cx+1+look,cy+1,2); dot(g,cx+look,cy,3); dot(g,cx-1+look,cy-1,0); line(g,2,cy+2,w-3,cy+2,2)
    else: rect(g,cx+look,cy-1,cx+1+look,cy,3)
    return g
def flight(i,s):
    cam=at("0/eye0",s)[0]; sway=max(-1,min(1,R((cam-490)*W/640)))
    p=Pic(flight_bg(sway,(i//9)&1))
    # motes drifting in the sky
    for n in range(3):
        x=(n*19+5-i//10)%48; y=(n*7+3-i//23)%18
        p.spr(MOTE,x,y)
    ex,ey,_=P("0/eye0",s); T=s/60
    p.line(ex-3,0,ex-3,ey-4,1); p.line(ex+3,0,ex+3,ey-4,1)
    p.mid(screen(9,7,R(math.sin(T*.6)*1.3),(i%84)>=80),ex,ey)
    cats=[]
    for k in range(6):
        x,y,sz,ident=at(f"0/cat{k}",s); sz*=W/640
        w=max(3,min(13,int(sz*2.1)|1))
        cats.append((R(x*W/640),R(y*HT/480),w,int(ident)%8))
    for k,(cx,cy,w,coat) in enumerate(cats):
        if cy+w//2<0: break
        h=head(w,coat,(i+k*37)%97>=92)
        top=cy-h.shape[0]//2
        if k:
            px,py,pw,_=cats[k-1]
            nw=max(1,R(w*.22)); y0=py+pw//5; y1=cy+w//3; mx=px-pw//4
            ys=[]; y=y0-3
            while y>y1: ys.append(y); y-=4
            ys.append(y1)
            for y in ys:
                u=min(1,max(0,(y0-y-2)/max(1,y0-y1))); x=R(mx+(cx-mx)*u)
                if -4<y<HT: p.spr(neck(nw,coat),x-(nw+2)//2,y)
        p.spr(h,cx-h.shape[1]//2,top)
        if w>=9:   # the whiskers, the low one long
            y=cy+2; p.line(cx+w//2+1,y,cx+w//2+4,y-1,1); p.line(cx+w//2,y+2,cx+w//2+4,y+3,0)
    progress(p,s)
    return p
MOTE=pic("o")

# ------------------------------------------------------------------ RACE: cars driven by cars on a tongue between teeth
@cached
def race_bg(fx,phase):
    g=grid(W,HT,2)
    for y in range(0,16):
        for x in range(W):
            if y<9 and (x+2*y)%4<(9-y)//2: g[y,x]=3
            if y>=11 and (x+2*y)%4<(y-9)//2: g[y,x]=1
    top=15
    def edge(d,y):
        u=(y-top)/(31-top)
        return (fx-2)+((4)-(fx-2))*u if d<0 else (fx+2)+(44-(fx+2))*u
    for y in range(top,32):
        a=R(edge(-1,y)); b=R(edge(1,y))
        rect(g,a,y,b,y,1)
        z=80/(y-top+3)
        for x in range(max(0,a+1),min(W,b)):
            u=(x-fx)*z
            if int(z*.8+phase/2+(int(u/17)&1)*1.5)%3==0 and (int(u/5)+y)%4==0: g[y,x]=2
    # teeth in dark gums, nearer and larger
    for d in (-1,1):
        for t in range(7):
            u=((t+phase/6)/7)**1.5
            y=R(top+u*(34-top)); hh=1+R(u*5); tw=1+R(u*3)
            x=R(edge(d,min(31,y)))
            x0=x-tw if d<0 else x+1
            rect(g,x0-1,y-hh,x0+tw,y+1+hh//3,3)
            rect(g,x0,y-hh,x0+tw-1,y-1,0)
    return g
# the finish line: a chequered banner on two posts
@cached
def banner(lift):
    g=grid(9,9)
    for x,up in ((1,lift==1),(7,lift==0)):
        rect(g,x,4,x,7 if up else 8,0)
        dot(g,x-1 if x<4 else x+1,7 if up else 8,0)
    for x in range(9):
        for y in range(4): g[y,x]=0 if (x//2+y//2)%2 else 3
    return g
# cars seen from behind: a cabin with its window, a body with lamps, two black wheels. Widths 3,5,7,9
CARS={3:"ooo/#.#",5:".###./.#c#./#bbb#/##.##",7:".#####./.#ccc#./#bbbbb#/#bbbbb#/#b#b#b#/##...##",
      9:"..#####../..#ccc#../.#######./#bbbbbbb#/#bbbbbbb#/#b##b##b#/#########/##.....##"}
@cached
def car(w,colour):
    b,c=(("o","-"),("-","o"))[colour]
    g=pic(CARS[w].replace("b",b).replace("c",c))
    o=np.full((g.shape[0]+2,g.shape[1]+2),-1,np.int8); o[1:-1,1:-1]=g; return o
def race(i,s):
    fx,fy,_=P("1/finish0",s)
    p=Pic(race_bg(fx,(i//3)%6))
    p.mid(banner((i//7)&1),fx+1,fy-4)
    ex,ey,_=P("1/eye0",s); T=s/60
    p.line(ex-1,0,ex-1,ey-4,1)
    p.mid(screen(7,7,R(math.sin(T*.57)*1.1),(i%115)>=111),ex-1,ey)
    order=sorted(range(6),key=lambda c:at(f"1/car{c}.0",s)[1])
    for c in order:
        lvl=0; top=None
        while f"1/car{c}.{lvl}" in Z.files:
            x,y,sz,ident=at(f"1/car{c}.{lvl}",s); sz*=W/640
            colour=(0,1)[lvl&1]
            w=max(3,min(9,int(sz*1.7)|1))
            if lvl and sz<1.3: break
            g=car(w,colour); gh=g.shape[0]-2
            bottom=min(31,R(y*HT/480)+R(sz*.5)) if lvl==0 else top
            gy=bottom-gh
            if lvl and gy<10: break
            p.spr(g,R(x*W/640)-g.shape[1]//2,gy-1); top=gy; lvl+=1
    progress(p,s)
    return p

# ------------------------------------------------------------------ CROWD: the microphone tells the jokes, the comedian is its stand
@cached
def crowd_bg(wave,look):
    g=grid(W,HT,3)
    # the brick wall in the light
    for y in range(2,23):
        for x in range(11,37):
            d=((x-24)/13)**2+((y-11)/13)**2
            mortar=(y%4==1) or (y%4==3 and (x+(y//4)%2*4)%8==0)
            if d<.5: g[y,x]=2 if mortar else 1
            else: g[y,x]=3 if mortar else 2
    # the stage
    for y,a,b,v in ((20,17,31,3),(21,14,34,2),(22,13,35,2),(23,15,33,3)):
        rect(g,a,y,b,y,v)
    rect(g,16,21,32,22,1)
    # the curtains, their folds moving
    for side in (0,1):
        for y in range(0,24):
            sh=R(.7*math.sin(y*.3+wave*math.pi/4+side*2))
            for n in range(11):
                x=n if side==0 else 47-n
                q=(n+(sh if 0<n<9 else 0))%4
                g[y,x]=3 if n==10 or q==3 else (2,1,2)[q]
    # the audience from behind: two rows of heads with ears, the light on their upper edge
    rect(g,0,24,W-1,31,3)
    BACK=pic("=...=/==.==/=====/=====")
    for row,(y,off) in enumerate(((23,1),(27,4))):
        for k in range(-1,9):
            x=off+k*6
            stamp(g,ring(BACK,3),x-3,y-1)
    if look:   # now they all look at you
        for row,(y,off) in enumerate(((23,1),(27,4))):
            for k in range(-1,9):
                x=off+k*6
                if (k+row*2)%3>=look: continue
                dot(g,x-1,y+2,0); dot(g,x+1,y+2,0)
    return g
# the microphone: a ball of wire mesh with a face, a measuring tape round it
@cached
def mic(m):
    g=pic("..ooo../.o=o=o./o=o=o=o/-------/o#ooo#o/oo###oo/.ooooo.")
    if m==0: rect(g,2,5,4,5,3)
    if m==1: rect(g,2,5,4,5,3); dot(g,3,6,3)
    if m==2: rect(g,1,5,5,5,3); rect(g,2,6,4,6,3)
    return ring(g,3)
# the comedian, the microphone's stand: a small grey cat with a tail
@cached
def comic(): return ring(pic("o.....o../oo...oo../ooooooo../#o#o#o#../#ooooo#../.#ooo#...../.#ooo#..#/.#ooo#..#/.#o#o###./.##.##..."),3)
# the laughter: a great mouth on two thin legs
@cached
def laugher(step,open_):
    g=grid(7,12)
    rect(g,1,0,5,7,1); rect(g,0,1,6,6,1)
    for x,y in ((1,0),(5,0),(0,1),(6,1),(0,6),(6,6),(1,7),(5,7),(2,0),(3,0),(4,0),(2,7),(3,7),(4,7),(0,2),(0,3),(0,4),(0,5),(6,2),(6,3),(6,4),(6,5)):
        if (x,y) not in ((1,0),(5,0),(1,7),(5,7)): g[y,x]=3
    rect(g,2,2,4,4+open_,3); rect(g,2,2,4,2,0); 
    if open_: dot(g,3,5,0)
    for d,x in ((step,2),(1-step,4)):
        rect(g,x,8,x,9,0); dot(g,x+(-1 if d else 0),10,0); dot(g,x+(-1 if d else 0),11,0); dot(g,x+(-2 if d else -1),11,0)
    return ring(g,3)
def looking(s): return 0 if s<466 else 1 if s<480 else 2 if s<494 else 3
def crowd(i,s):
    va=float(NOTES["va"][min(2999,1500+s)])
    p=Pic(crowd_bg((i//7)%8,looking(s)))
    bx,by,_=P("2/comedian0.0",s); mx,my,_=P("2/comedian1.0",s)
    m=0 if va<.02 else 1 if va<.1 else 2
    cat=comic(); cy=by-5
    p.spr(cat,bx-4,cy)
    mc=mic(m); gy=my-5
    p.spr(mc,mx-mc.shape[1]//2,gy)
    # the handle, and the paw that holds it up
    p.line(mx,gy+8,mx,cy+2,0); p.line(mx+1,gy+8,mx+1,cy+2,3); p.line(bx+3,cy+7,mx+1,cy+1,0)
    lx=R(at("2/laughter0",s)[0]*W/640); ly=R(at("2/laughter0",s)[1]*HT/480)
    if lx<52: p.spr(laugher((i//8)&1,(i//5)&1),lx-4,ly-7+((i//8)&1))
    progress(p,s)
    return p

# ------------------------------------------------------------------ BATTLE: a band plays its own funeral
@cached
def guitar():
    return pic("..===../..=o=../..===../...o.../...=.../...o.../...=.../...o.../...=.../...o.../...=.../...o.../...=.../...o.../...=.../.=.o.=./.==o==./..=o=../.=ooo=./==...==/=.....=")
@cached
def battle_bg(sway,fire,beat):
    g=grid(W,HT,3)
    # the truss and its lamps
    for x in range(W):
        yy=R(4.6-x/40)
        dot(g,x,yy-1,1); dot(g,x,yy+2,1)
        if x%4==0: dot(g,x,yy,2); dot(g,x,yy+1,2)
        if x%8==3: dot(g,x,yy+3,0 if (x//8+beat)%3 else 2)
    # the walls of loudspeakers
    for side in (0,1):
        x0=(0 if side==0 else 40)+sway
        rect(g,x0,8,x0+7,24,2)
        for k,y in enumerate((9,14,19)):
            rect(g,x0+2,y,x0+5,y+3,3); rect(g,x0+3,y+1,x0+4,y+2,1 if (beat+k+side)%2 else 3)
    # the fire behind the band, bright: the band stands dark against it
    for n,(cx,w) in enumerate(((15,6),(32,6))):
        cx+=sway
        for x in range(cx-w,cx+w+1):
            t=int(6+4*(1-abs(x-cx)/(w+1))+.8*math.sin(x*1.3+fire*2.1+n))
            for y in range(25-t,25):
                g[y,x]=2 if y<25-t+2 else 1 if y<22 else 0
    # the stage: boards, candles
    rect(g,0,25,W-1,28,2); line(g,0,25,W-1,25,1)
    for k,x in enumerate((2,5,42,45)):
        x+=sway; rect(g,x,27,x,28,0); dot(g,x,26,1 if (fire+k)%2 else 0)
    # the first heads of the audience
    rect(g,0,30,W-1,31,3)
    for k,x in enumerate(range(3,50,7)):
        y=29+(k%2)
        rect(g,x-2,y+1,x+2,31,3); dot(g,x-2,y,3); dot(g,x+2,y,3); dot(g,x-1,y+1,1); dot(g,x+1,y+1,1); dot(g,x,y+1,1)
    # the four screens, and the giant guitar in front of them
    for k in range(4):
        x,y,_=P(f"3/eye{k}",0); rect(g,x+sway-3,y-4,x+sway+2,y+3,3); rect(g,x+sway-2,y-3,x+sway+2,y+2,1)
    gu=guitar(); stamp(g,gu,24+sway-gu.shape[1]//2,3)
    return g
@cached
def pupil(look,shut):   # the tired eye on its screen: white between heavy lids
    g=grid(5,6,1)
    if shut: line(g,0,3,4,3,3); return g
    line(g,0,1,4,1,2); rect(g,1,2,3,4,0); rect(g,0,3,4,3,0); rect(g,2+look,2,2+look,3,3)
    return g
KIT=("o...o/ooooo/o#o#o/.ooo.","o...o/ooooo/o#o#o/o...o")
@cached
def kitten(pose,f): return pic(KIT[pose].replace("o",{0:"o",1:"-"}[f]))
# the band: long hair, pale faces, dark clothes, black shapes against the fire; two with guitars
PLAY=("###/#o#/.#./###/###/###/#.#/#.#","###/#o#/###/.#./###/.#./#.#/#.#")
@cached
def player(bang,kind):
    g=grid(5,9); stamp(g,pic(PLAY[bang]),1,1 if bang==0 else 0)
    if kind==0: line(g,0,3,4,6,3); dot(g,0,4,3)
    if kind==3: line(g,4,3,0,6,3); dot(g,4,4,3)
    return g
def battle(i,s):
    T=s/60
    cam=at("3/eye0",s)[0]-at("3/eye0",0)[0]
    sway=max(-2,min(2,R(cam*W/640)))
    p=Pic(battle_bg(sway,(i//4)%3,(i//9)&1))
    for k in range(7):
        a=P(f"3/string{k}.0",s); b=P(f"3/string{k}.1",s); c=P(f"3/string{k}.2",s)
        p.line(a[0],a[1],b[0],b[1],2); p.line(b[0],b[1],c[0],c[1],2)
    for k in range(4):
        x,y,_=P(f"3/eye{k}",0); x+=sway
        look=1 if math.sin(T*.6+k*.4)>.3 else -1 if math.sin(T*.6+k*.4)<-.3 else 0
        p.spr(pupil(look,(i+k*31)%97>=93),x-2,y-3)
    for k in range(4):
        x,y,_=P(f"3/player{k}",s)
        p.mid(player(((i//9)+k)&1,k),x+(-1,0,0,1)[k],y-1)
    for k in range(7):
        kx,ky,_=P(f"3/kitten{k}",s)
        p.mid(kitten(((i//11)+k)&1,(1,1,0,1,1,0,1)[k]),kx,ky)
    progress(p,s)
    return p

# ------------------------------------------------------------------ the result: inside the mouth
def teeth(g,n):
    """teeth above and below that close in over the first seconds; n points high"""
    for x in range(0,W,6):
        for top in (True,False):
            for j in range(n):
                y=j if top else 31-j
                a,b=(x,x+4) if j<n-1 else (x+1,x+3)
                rect(g,a,y,b,y,0); dot(g,x+5,y,3)
@cached
def result_head(n):
    g=grid(W,HT,2)
    teeth(g,n)
    rect(g,3,6,44,25,3)
    centre(g,7,"YOU HAVE",0); centre(g,13,"BEEN",0); centre(g,19,"MEASURED",0)
    return g
NAMES=("FLIGHT","RACE","CROWD","BATTLE")
FPSX,LOWX,ROWY,CHECKY,OKX=28,37,(1,7,13,19),26,38
@cached
def result_table():
    g=grid(W,HT,3)
    for x in (0,46):   # the teeth at both sides
        for y in range(0,HT,6):
            rect(g,x,y,x+1,y+3,0); rect(g,x,y+4,x+1,y+5,2)
    for k,n in enumerate(NAMES): text(g,3,ROWY[k],n,1)
    rect(g,3,24,44,24,2)
    return g
def glyph(s,v=0):
    g=grid(width(s),5,3); text(g,0,0,s,v); return g

# ------------------------------------------------------------------ the whole show
HEADLINE=150    # pictures of "you have been measured" before the numbers
def picture(n):
    """picture n of the show; the figures of the result page are set by the console itself"""
    if n<TITLE: return title(n)
    k,i=divmod(n-TITLE,SLOT); s=min(STEPS-1,i)
    return (flight,race,crowd,battle)[k](s,s)
