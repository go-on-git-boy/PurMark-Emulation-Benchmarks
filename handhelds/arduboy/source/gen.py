# gen.py : writes assets.h, everything the game reads: the small pictures (drawn here), the letters, where the Dreamcast
# version has its figures at every moment (tools/show/show.npz) and its tune as notes (tools/show/notes.npz).
# In the pictures: W lit, k dark, : every other point lit, . lets the back show. Needs python3 with numpy.
import os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def near(n):
    for p in (os.environ.get("SHOWDIR","")+"/"+n,H+"/../../../tools/show/"+n,H+"/../tools/show/"+n):
        if os.path.exists(p): return p
    raise SystemExit("not found: "+n)
Z=np.load(near("show.npz")); N=np.load(near("notes.npz"))
def R(v): return int(math.floor(v+.5))

# ------------------------------------------------------------------ drawing
def grid(w,h,v="."): return [[v]*w for _ in range(h)]
def dot(g,x,y,v):
    x=R(x); y=R(y)
    if 0<=y<len(g) and 0<=x<len(g[0]): g[y][x]=v
def rect(g,x0,y0,x1,y1,v):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): dot(g,x,y,v)
def line(g,x0,y0,x1,y1,v):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(int(n)+1): dot(g,x0+(x1-x0)*i/int(n),y0+(y1-y0)*i/int(n),v)
def ell(g,cx,cy,rx,ry,v):
    for y in range(len(g)):
        for x in range(len(g[0])):
            if ((x-cx)/(rx+.15))**2+((y-cy)/(ry+.15))**2<=1: g[y][x]=v
def poly(g,pts,v):
    for y in range(len(g)):
        xs=[]
        for k in range(len(pts)):
            (x0,y0),(x1,y1)=pts[k],pts[(k+1)%len(pts)]
            if (y0<=y<y1) or (y1<=y<y0): xs.append(x0+(y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for a,b in zip(xs[::2],xs[1::2]):
            for x in range(int(math.ceil(a-.3)),int(math.floor(b+.3))+1): dot(g,x,y,v)
def ring(g,v="k"):
    """one point of v round the figure"""
    h,w=len(g),len(g[0]); o=grid(w+2,h+2)
    for y in range(h):
        for x in range(w): o[y+1][x+1]=g[y][x]
    for y in range(h+2):
        for x in range(w+2):
            if o[y][x]=="." and any(0<=y+b<h+2 and 0<=x+a<w+2 and o[y+b][x+a] not in (".",v+"_") and 0<=y+b-1<h and 0<=x+a-1<w and g[y+b-1][x+a-1]!="." for a,b in ((1,0),(-1,0),(0,1),(0,-1))): o[y][x]=v
    return o
def pic(s):
    r=s.split("/"); w=max(map(len,r)); return [list(x.ljust(w,".")) for x in r]
def mir(s): return "/".join(r+r[::-1][1:] for r in s.split("/"))

SPR=[]          # (name, grid)
def add(name,g): SPR.append((name,g))

# ------------------------------------------------------------------ the cats' heads of FLIGHT, mouth wide open
HEADW=(7,11,15,19,25,31)
def head(w,coat,shut):
    """coat 0 orange (striped), 1 grey (speckled), 2 white, 3 dark"""
    if w==7:
        g=pic("W.....W/WW...WW/WWWWWWW/WkWWWkW/WWWWWWW/WkkkWWW/.WWWWW.")
        if coat==3: g=pic("W.....W/WW...WW/WkWWWkW/WkkkkkW/WWkkkWW/WkkkkkW/.WWWWW.")
        if coat<2:
            for x,y in ((1,2),(5,2),(3,3),(3,2),(5,5),(1,4)): dot(g,x,y,"k")
        if shut: line(g,1,3,5,3,"W" if coat==3 else "k")
        return ring(g)
    h=R(w*.92); g=grid(w,h); c=(w-1)/2
    top=R(w*.2); cy=(top+h-1)/2; ry=(h-1-top)/2
    for sx in (0,1):
        m=lambda x: x if not sx else w-1-x
        poly(g,[(m(w*.06),h*.55),(m(w*.1),0),(m(w*.44),top+1.5)],"W")
        if w>=15: poly(g,[(m(w*.14),h*.34),(m(w*.16),R(w*.09)+1),(m(w*.3),top+1)],"k")
        elif coat==3: dot(g,m(2),2,"k")
    ell(g,c,cy,c,ry,"W")
    fill={0:"W",1:"W",2:"W",3:"k"}[coat]
    ell(g,c,cy,c-1,ry-1,fill)
    face=grid(w,h); ell(face,c,cy,c-1,ry-1,"x")
    def on(x,y): x=R(x); y=R(y); return 0<=y<h and 0<=x<w and face[y][x]=="x"
    if coat==1:                                     # grey: every other point dark round the muzzle
        for y in range(h):
            for x in range(w):
                if on(x,y) and (x+y)&1 and ((x-w*.4)**2/(w*.3)**2+(y-(cy+ry*.5))**2/(ry*.55)**2)>1: g[y][x]="k"
    if coat==0:                                     # orange: broad stripes on brow and cheeks
        for k in (-1,0,1):
            x=R(c+k*max(2,w*.17))
            for y in range(top+1,top+2+R(w*.14)):
                if on(x,y): g[y][x]="k"
        for k in (0,1,2):
            y=R(cy-1+k*max(2,w*.14))
            for x in list(range(1,R(w*.16)+1))+list(range(w-1-R(w*.16),w-1)):
                if on(x,y): g[y][x]="k"
    ink="W" if coat==3 else "k"
    # heavy eyes: a lid over each, half closed
    ew=max(1,R(w*.11)); ey=R(cy-ry*.3)
    for x in (R(w*(.48 if w>=15 else .42)),R(w*(.78 if w>=15 else .75))):   # the head turned: the mouth to one side
        if w>=15:
            rect(g,x-ew,ey-1,x+ew,ey+(2 if w>=25 else 1),"W")
            if coat!=3: line(g,x-ew,ey-2,x+ew,ey-2,"k"); line(g,x-ew,ey+(3 if w>=25 else 2),x+ew,ey+(3 if w>=25 else 2),"k"); line(g,x-ew-1,ey-1,x-ew-1,ey+1,"k"); line(g,x+ew+1,ey-1,x+ew+1,ey+1,"k")
            line(g,x-ew,ey-1,x+ew,ey-1,"k")
            rect(g,x-(1 if w>=25 else 0),ey,x,ey+(1 if w>=25 else 0),"k")
            if shut: rect(g,x-ew,ey-1,x+ew,ey+(2 if w>=25 else 1),"k" if coat==3 else "W"); line(g,x-ew,ey+1,x+ew,ey+1,ink)
        else:
            line(g,x-1,ey,x+(1 if x>c else 0),ey,ink)
            if not shut: dot(g,x,ey+1,ink)
    nx=R(w*(.63 if w>=15 else .58)); ny=R(cy+ry*.12)
    line(g,nx-(1 if w>=15 else 0),ny,nx+(1 if w>=15 else 0),ny,ink); 
    if w>=19: dot(g,nx,ny+1,ink)
    # the mouth, wide open: the next cat comes out of it
    my=cy+ry*.5; mx=w*.29 if w>=15 else w*.35; mrx=max(2,w*.21); mry=max(1.3,ry*.36)
    ell(g,mx,my,mrx+1,mry+1,"W"); ell(g,mx,my,mrx,mry,"k")
    if w>=15:
        for x in range(R(mx-mrx)+2,R(mx+mrx)-1,2): dot(g,x,my-mry+.6,"W"); dot(g,x,my+mry-.4,"W")
    if w>=25: line(g,mx-2,my+mry-2,mx+2,my+mry-2,"W")
    o=ring(g)
    if w<15: return o
    W=w//4; wide=grid(len(o[0])+2*W,len(o))           # whiskers
    for y in range(len(o)):
        for x in range(len(o[0])): wide[y][x+W]=o[y][x]
    y=R(cy+ry*.2)+1
    for x0,d in ((W,-1),(len(o[0])+W-1,1)):
        line(wide,x0+d,y,x0+d*W,y-2,"W"); line(wide,x0+d,y+2,x0+d*W,y+3,"W")
    return wide
for w in HEADW:
    for coat in range(4):
        add(f"HEAD_{w}_{coat}",head(w,coat,False))
for w in HEADW[2:]:
    add(f"SHUT_{w}",head(w,2,True))

# ------------------------------------------------------------------ title
LOGO={"P":"WWWWW./WW..WW/WW..WW/WWWWW./WW..../WW..../WW....",
      "u":"....../....../WW..WW/WW..WW/WW..WW/WW..WW/.WWWWW",
      "r":"...../...../WW.WW/WWWW./WW.../WW.../WW...",
      "M":"WW...WW/WWW.WWW/WWWWWWW/WW.W.WW/WW...WW/WW...WW/WW...WW",
      "a":"....../....../.WWWW./....WW/.WWWWW/WW..WW/.WWWWW",
      "k":"WW..../WW..../WW..WW/WW.WW./WWWW../WW.WW./WW..WW"}
def logo():
    w=sum(len(LOGO[c].split("/")[0])+1 for c in "PurMark")-1; g=grid(w,9); x=0
    for c in "PurMark":
        a=pic(LOGO[c])
        for j,r in enumerate(a):
            for i,v in enumerate(r):
                if v=="W": g[j+2][x+i]="W"
        if c=="M":                                    # the two ears of the M
            for j,r in enumerate(pic("W.....W/WW...WW")):
                for i,v in enumerate(r):
                    if v=="W": g[j][x+i]="W"
        x+=len(a[0])+1
    return g
add("LOGO",logo())
def mascot(shut):
    """the orange cat, the measuring tape round its head, its eyes heavy"""
    w,h=39,28; g=grid(w,h); c=19
    for sx in (0,1):
        m=lambda x: x if not sx else w-1-x
        poly(g,[(m(3),13),(m(5),0),(m(15),6)],"W"); poly(g,[(m(6),8),(m(7),3),(m(11),6)],":")
    ell(g,c,16,18,11,"W")
    for dx in (-3,0,3): line(g,c+dx,13,c+dx,14,"k")
    for sx in (-1,1):                                 # cheeks striped
        for k in (0,1,2): line(g,c+sx*18,14+k*3,c+sx*14,14+k*3,"k")
        x=c+sx*7                                      # heavy lids, the eyes half shut
        line(g,x-4,15,x+4,15,"k"); line(g,x-5,16,x-5,16,"k")
        if shut: line(g,x-3,17,x+3,17,"k")
        else:
            rect(g,x-2,16,x+2,16,"k"); rect(g,x-2,17,x+2,17,"k"); rect(g,x-1,18,x+1,18,"k"); dot(g,x-1,16,"W")
            dot(g,x-4,17,"k"); dot(g,x+4,17,"k"); line(g,x-3,19,x+3,19,"k")
    rect(g,c-2,20,c+2,20,"k"); rect(g,c-1,21,c+1,21,"k")
    line(g,c,22,c,23,"k"); line(g,c-1,23,c-4,24,"k"); line(g,c+1,23,c+4,24,"k"); line(g,c-4,24,c-6,22,"k"); line(g,c+4,24,c+6,22,"k")
    for x,y in ((c-6,20),(c-8,21),(c+6,20),(c+8,21)): dot(g,x,y,"k")
    # the measuring tape
    rect(g,0,7,w-1,12,"k"); rect(g,1,8,w-2,11,"W")
    for x in range(3,w-2,2): line(g,x,8,x,9 if (x//2)%3 else 10,"k")
    return ring(g)
add("MASCOT",mascot(False)); add("MASCOT_SHUT",mascot(True))

# ------------------------------------------------------------------ CROWD
add("COMIC",ring(pic(
"..W.........W.../..WW.......WW.../..WWWWWWWWWWW.../.WWWWWWWWWWWWW../.WkkkWWWWWkkkW../WWWkWWWWWWWkWWW./.WWWWWWkWWWWWW../.WWkWWkkkWWkWW../..WWkkWWWkkWW.../...WWWWWWWWW....."
"/....WWWWWWW...../...WW:::::WW..W./...W::WWW::W..WW/...W:WWWWW:W...W/...W:WWWWW:W..WW/....WWWWWWW.WWW./....WW:::WW...../....WW...WW...../...WWW...WWW....")))
def mic(mouth):
    g=grid(15,18)
    rect(g,5,13,9,17,"W"); line(g,7,14,7,17,"k")
    ell(g,7,7,7,7,"W"); ell(g,7,7,6,6,"k")
    for y in range(1,14):
        for x in range(1,14):
            if g[y][x]=="k" and (x%3==1 or y%3==1) and y<6: g[y][x]="W"
    rect(g,0,5,14,7,"W"); 
    for x in range(2,13,2): dot(g,x,5,"k")
    for x in (4,10): line(g,x-1,8,x+1,8,"W"); dot(g,x,9,"W")
    if mouth==0: line(g,5,11,9,11,"W")
    elif mouth==1: rect(g,5,10,9,12,"W"); rect(g,6,11,8,11,"k")
    else: ell(g,7,11,3,2,"W"); ell(g,7,11,2,1,"k")
    return ring(g)
for m in range(3): add(f"MIC{m}",mic(m))
def laugher(step,op):
    """the laughter: a great mouth on two thin legs"""
    g=grid(14,21)
    ell(g,6,6,5,6,"W"); ell(g,6,6,3.4,3.6+op,"k")      # the mouth, wide, teeth above and below
    for x in (4,6,8): line(g,x,3-op,x,4-op,"W"); dot(g,x,9+op,"W")
    for d,x in ((step,4),(1-step,8)):
        line(g,x,12,x-(2 if d else 0),16,"W"); line(g,x-(2 if d else 0),16,x,19,"W"); line(g,x-2,20,x,20,"W")
    line(g,11,9,13,12,"W"); rect(g,12,12,13,13,"W")
    return ring(g)
add("LAUGH0",laugher(0,0)); add("LAUGH1",laugher(1,1))
add("HEADBACK",ring(pic("W.......W/WW.....WW/W:W...W:W/W::WWW::W/W:::::::W/W:::::::W/W:::::::W/.W:::::W./..WWWWW..")))

# ------------------------------------------------------------------ BATTLE
def guitar():
    g=grid(19,48)
    poly(g,[(9,0),(13,3),(11,9),(7,9),(6,3)],"W")
    for y in (2,5,7): line(g,3,y,5,y,"W"); line(g,13,y,15,y,"W")
    rect(g,7,9,11,36,"W"); line(g,9,9,9,36,"k")
    for y in range(12,36,3): line(g,7,y,11,y,"k")
    poly(g,[(2,31),(9,37),(16,31),(18,47),(14,47),(9,41),(4,47),(0,47)],"W")
    rect(g,6,37,12,39,"k"); line(g,7,38,11,38,"W")
    for x,y in ((3,42),(4,40),(15,42),(14,40)): dot(g,x,y,"k")
    return ring(g)
add("GUITAR",guitar())
K=("W.....W../WW...WW../WWWWWWW../WkWWWkW../WWWkWWW../.WWWWW.../WWWWWWW../W.WWW.W../..W.W..W./.WW.WWWW.",
   "W.....W../WW...WW../WWWWWWW../WkWWWkW../WWWkWWW../W.WWW.W../WWWWWWW../..WWW..../..W.W..W./..W.WWWW.")
for p in range(2):
    add(f"KIT{p}0",ring(pic(K[p])))
    g=pic(K[p])
    for y,r in enumerate(g):
        for x,v in enumerate(r):
            if v=="W" and y>0 and (x+y)&1 and y!=2: r[x]="k"
    add(f"KIT{p}1",ring(g))
P=(("..WWWWW..",".WWkkkWW.",".WkWWWkW.",".WWkWkWW.",".WkWWWkW.","..WkkkW..","..WWWWW..",".WkWWWkW.","WkkWWWkkW","..WkkkW..","..Wk.kW..","..Wk.kW..","..Wk.kW..",".WWk.kWW."),
   ("..WWWWW..",".WWkkkWW.","WWkWWWkWW","WWWkWkWWW","WWkWWWkWW","W.WkkkW.W","..WWWWW..","WWkWWWkWW","..kWWWk..","..WkkkW..",".Wk...kW.",".Wk...kW.","WWk...kWW"))
def player(bang,kind):
    g=pic("/".join("."+r+"." for r in P[bang]))
    if kind in (0,3):                                 # a guitar across the player
        m=lambda x: x if kind==0 else 10-x
        line(g,m(0),6,m(6),9,"k"); line(g,m(0),7,m(6),10,"W"); line(g,m(0),8,m(6),11,"k")
        poly(g,[(m(5),9),(m(10),8),(m(9),10),(m(10),12),(m(5),11)],"W"); dot(g,m(7),10,"k")
    if kind==2:
        for y in (2,3,4,5): dot(g,2,y,"k"); dot(g,8,y,"k")
    return ring(g)
for k in range(4):
    for b in range(2): add(f"PLAY{k}{b}",player(b,k))

# ------------------------------------------------------------------ RACE: the banner over the finish
def banner():
    g=grid(19,8)
    for y in range(7):
        for x in range(19):
            g[y][x]="W" if (x//2+y//2)%2==0 else "k"
    return ring(g)
add("BANNER",banner())

# ------------------------------------------------------------------ letters, 3 wide (M and W 5), 5 high
FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|K 5 5 6 5 5|L 4 4 4 4 7|N 6 5 5 5 5|O 2 5 5 5 2|P 6 5 6 4 4|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|X 5 5 2 5 5|Y 5 5 2 2 2|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|. 0 0 0 0 2|: 0 2 0 2 0""".split("|")}
FONT["M"]=[17,27,21,17,17]; FONT["W"]=[17,17,21,21,10]; FONT[" "]=[0,0,0,0,0]
ORDER=" ABCDEFGHIKLMNOPRSTUVWXY0123456789.:"

# ------------------------------------------------------------------ out
def emit(name,vals,typ="uint8_t"):
    return f"static const {typ} {name}[] PROGMEM={{{','.join(str(int(v)) for v in vals)}}};\n"
out=["/* made by gen.py */\n"]
for name,g in SPR:
    h=len(g); w=len(g[0]); b=[w,h]
    yy=(h+7)//8
    for p in range(yy):
        for x in range(w):
            m=ink=0
            for k in range(8):
                y=p*8+k
                v=g[y][x] if y<h else "."
                if v!=".": m|=1<<k
                if v=="W" or (v==":" and (x+y)&1) or (v=="f" and x&1 and y&1): ink|=1<<k
            b+=[m,ink]
    out.append(emit("S_"+name,b))
out.append("static const uint8_t* const HEADS[] PROGMEM={"+",".join(f"S_HEAD_{w}_{c}" for w in HEADW for c in range(4))+"};\n")
out.append("static const uint8_t* const SHUTS[] PROGMEM={"+",".join(f"S_SHUT_{w}" for w in HEADW[2:])+"};\n")
out.append(emit("HEADW",HEADW))
# letters: a column in a byte
glyph=[]; 
for c in ORDER:
    w=5 if c in "MW" else 3
    col=[sum(((FONT[c][j]>>(w-1-i))&1)<<j for j in range(5)) for i in range(w)]
    glyph+=(col+[0,0])[:5]
out.append(emit("GLYPH",glyph)); out.append(f'static const char ORDER[] PROGMEM="{ORDER}";\n')

# the show's places: keys, the game goes straight from one to the next. 375 is where FLIGHT's chain starts anew
KEYS=sorted(set(list(range(0,600,20))+[374,375,599]))
out.append(f"#define NKEYS {len(KEYS)}\n"); out.append(emit("KEYS",KEYS,"uint16_t"))
def clamp(v,a,b): return max(a,min(b,v))
def X(v): return clamp(R(v*.15+16),-127,127)
def Y(v): return clamp(R(v*.15-4),-127,127)
def track(name,table,cols):
    rows=[]
    for n in table:
        for s in KEYS:
            x,y,sz,i=Z[n][min(s,len(Z[n])-1)]
            rows+=[X(x),Y(y),clamp(R(sz),0,127)][:cols]
    out.append(emit(name,rows,"int8_t"))
track("T_FEYE",["0/eye0"],2)
track("T_CHAIN",[f"0/cat{k}" for k in range(6)],3)
ids=[int(Z[f"0/cat{k}"][s][3]) for s in (0,599) for k in range(6)]
out.append(emit("CATID",[i%8 for i in ids]))
RC=[f"1/car{c}.{l}" for c in range(6) for l in range(4) if f"1/car{c}.{l}" in Z.files]
track("T_CARS",RC,3)
out.append(f"#define NCARS {len(RC)}\n")
out.append(emit("CARWHO",[int(n[5]) for n in RC])); out.append(emit("CARLVL",[int(n[7]) for n in RC]))
out.append(emit("CARCOL",[(2,0,1)[int(Z[n][0][3])%3] for n in RC]))
track("T_REYE",["1/eye0"],2); track("T_FINISH",["1/finish0"],2)
track("T_STAGE",["2/comedian0.0","2/comedian1.0"],2)
track("T_LAUGH",["2/laughter0"],2)
track("T_BEYE",["3/eye0"],2)
track("T_BEND",[f"3/string{k}.1" for k in range(7)],2)
track("T_KIT",[f"3/kitten{k}" for k in range(7)],2)
track("T_PLAY",[f"3/player{k}" for k in range(4)],2)
out.append(emit("EYEX",[X(Z[f"3/eye{k}"][0][0]) for k in range(4)]))
out.append(emit("STRX",[X(Z[f"3/string{k}.0"][0][0]) for k in range(7)]))
# sine, a full turn in 64 steps, 127 high
out.append(emit("SINE",[R(math.sin(i*math.pi/32)*127) for i in range(64)],"int8_t"))

# ------------------------------------------------------------------ RIFFAGE: two notes and the farts, 12 times a second
TICKS=552
f=N["f"]; a=N["a"]; va=N["va"]; noise=N["noise"]
MIDI=sorted(set())
def midi(hz): return R(69+12*math.log2(hz/440))
notes=[[],[]]; drum=[]; fart=[]
for k in range(TICKS):
    j=k*5
    for v,(src,) in enumerate(((0,),(1,))):
        on=a[src,max(0,j-2):j+3].mean()>.0035
        notes[v].append(midi(f[src,k]*2) if on else 0)
    drum.append(1 if any(noise[t]>.014 and noise[t]>1.4*noise[max(0,t-4)] for t in range(j,j+5)) else 0)
    show=k/12                                                  # CROWD runs from 25 s to 35.5 s
    fart.append(1 if 25<=show<35.5 and va[j:j+5].max()>.02 else 0)
lo=min(n for v in notes for n in v if n); hi=max(max(v) for v in notes)
out.append(emit("LEAD",[(n-lo+1 if n else 0)|(128 if fart[k] else 0) for k,n in enumerate(notes[0])]))
out.append(emit("SECOND",[(n-lo+1 if n else 0)|(128 if drum[k] else 0) for k,n in enumerate(notes[1])]))
out.append(emit("PITCH",[0]+[R(440*2**((n-69)/12)*65536/15625) for n in range(lo,hi+1)],"uint16_t"))
out.append(f"#define MUSIC_TICKS {TICKS}\n")
# how wide the microphone's mouth is, two bits for every 12th of a second
m=[0 if va[min(2999,k*5)]<.02 else 1 if va[min(2999,k*5)]<.1 else 2 for k in range(TICKS)]
out.append(emit("MOUTH",[m[k] for k in range(300,432)]))
print("".join(out))
