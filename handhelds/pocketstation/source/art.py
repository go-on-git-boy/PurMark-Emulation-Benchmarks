# art.py : every picture of the show, drawn for 32 by 32 points, one bit. X dark, o light, . leaves what is there.
# Where the figures are comes from the Dreamcast version (tools/show); where 32 points are too few for two things
# that stand close together, a figure is moved a few points so that both can be seen (see the *_tables below).
import os,json,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
def show_dir():
    return os.environ.get("SHOW_DIR",H+"/../../../tools/show")

SPR={}
def spr(name,art,halo=0):
    r=art.split("/"); w=max(len(x) for x in r); r=[x.ljust(w,".") for x in r]
    if halo:                       # a light rim round the figure
        g=[["." for _ in range(w+2)] for _ in range(len(r)+2)]
        for y,row in enumerate(r):
            for x,c in enumerate(row):
                if c!=".":
                    for a,b in ((-1,0),(1,0),(0,-1),(0,1),(0,0)):
                        if g[y+1+b][x+1+a]==".": g[y+1+b][x+1+a]="o"
        for y,row in enumerate(r):
            for x,c in enumerate(row):
                if c!=".": g[y+1][x+1]=c
        r=["".join(x) for x in g]
    assert len(r[0])<=32,(name,len(r[0]))
    SPR[name]=r

# ------------------------------------------------------------------ small letters, 3 by 5
FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|K 5 5 6 5 5|L 4 4 4 4 7|M 5 7 7 5 5|N 6 5 5 5 5|O 2 5 5 5 2|P 6 5 6 4 4|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|W 5 5 7 7 5|Y 5 5 2 2 2|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|. 0 0 0 0 2|  0 0 0 0 0""".split("|")}
LETTERS="".join(FONT)

# ------------------------------------------------------------------ title: PurMark, the measured cat, the console's name
spr("logo","XXX.........X...X.........X../X.X.X.X.XXX.XX.XX..XX.XXX.X.X/XXX.X.X.X...X.X.X.X.X.X...XX./X...X.X.X...X...X.X.X.X...X.X/X...XXX.X...X...X..XX.X...X.X")
spr("logoears","X...X/XX.XX")
CAT=["..X.............X..",
     "..XX...........XX..",
     "XXXXXXXXXXXXXXXXXXX",     # the measuring tape
     "XoooooooooooooooooX",     # its marks move, drawn by the program
     "XXXXXXXXXXXXXXXXXXX",
     ".XoXXXXoooooXXXXoX.",     # heavy lids
     ".XooXXoooooooXXooX.",
     ".XoooooooXoooooooX.",
     ".XoooooXoXoXooooXX.",
     "..XooooooooooooXX..",
     "...XXXXXXXXXXXXX..."]
spr("cat","/".join(CAT))
spr("catshut","/".join(CAT[:6]+[".XoooooooooooooooX."]+CAT[7:]))

# ------------------------------------------------------------------ FLIGHT
# heads thrown back, the mouth open on top: the next cat's neck goes into it. Coats: striped, grey, white, dark
BIG=["X.XXXXXXX.X",
     "XXXoXoXoXXX",
     "XoXXXXXXXoX",
     "XoooooooooX",
     "XoXXoooXXoX",
     "XooooXooooX",
     ".XoooooooX.",
     "..XXXXXXX.."]
MIDH=["X.XXXXX.X",
      "XXoXoXoXX",
      "XoXXXXXoX",
      "XoooooooX",
      "XoXXoXXoX",
      "XoooXoooX",
      ".XoooooX.",
      "..XXXXX.."]
SMALL=["X.XXX.X","XXoXoXX","XoooooX","XoXoXoX",".XoooX.","..XXX.."]
def marks(r,at): return ["".join("X" if (x,y) in at and c=="o" else c for x,c in enumerate(row)) for y,row in enumerate(r)]
def dark(r): return [r[0],r[1]]+["".join(c if c=="." else ("o" if c=="X" and 0<x<len(row)-1 and y<len(r)-1 and y>2 else "X") for x,c in enumerate(row)) for y,row in enumerate(r) if y>=2]
for n,r in (("head",BIG),("mid",MIDH),("small",SMALL)):
    w=len(r[0]); c=w//2
    spr(n+"0","/".join(marks(r,{(c,3),(c-1,3) if n=="head" else (c,3),(1,5),(w-2,5),(c+1,3) if n=="head" else (c,3)})),1)
    spr(n+"1","/".join(marks(r,{(x,y) for x in range(w) for y in (3,5,6) if (x+y)%3==0 and y!=(3 if n=="small" else 4)})),1)
    spr(n+"2","/".join(r),1)
    spr(n+"3","/".join(dark(r)),1)
spr("tiny","X.X/XXX/XoX",1)
# the screen with the tired eye
spr("eye","XXXXXXXXX/XoooooooX/XooXXXooX/XoXXoXXoX/XooXXXooX/XoooooooX/XXXXXXXXX",1)
spr("eyeleft","XXXXXXXXX/XoooooooX/XoXXXoooX/XXXoXXooX/XoXXXoooX/XoooooooX/XXXXXXXXX",1)
spr("eyeshut","XXXXXXXXX/XoooooooX/XoooooooX/XXXXXXXXX/XooXoXooX/XoooooooX/XXXXXXXXX",1)
# the far hills are heads with closed eyes
spr("hill","..XXXXX../.X.....X./X.XX.XX.X/X.......X")
# loudspeakers: black boxes whose cones breathe
def speaker(w,h,b):
    g=[["X"]*w for _ in range(h)]; cx,cy=w//2,h//2
    for a,c in ((0,-2),(-1,-1),(1,-1),(-2,0),(2,0),(-1,1),(1,1),(0,2)) if h>=7 else ((0,-1),(-1,0),(1,0),(0,1)): g[cy+c][cx+a]="o"
    if b: g[cy][cx]="o"
    return "/".join("".join(r) for r in g)
for b in (0,1):
    spr(f"box7{b}",speaker(5,7,b),1); spr(f"box5{b}",speaker(5,5,b),1)

# ------------------------------------------------------------------ RACE
spr("car11","..XXXXXXX../.XoooooooX./.XoooooooX./XXXXXXXXXXX/XooXXXXXooX/XXXXoooXXXX/XXXXXXXXXXX/.XX.....XX.",1)
spr("car9","..XXXXX../.XoooooX./XXXXXXXXX/XoXXXXXoX/XXXXXXXXX/.XX...XX.",1)
spr("car7",".XXXXX./.XoooX./XXXXXXX/XoXXXoX/.X...X.",1)
spr("car5",".XXX./XoooX/XXXXX/X...X",1)
spr("car3","XXX/XXX/X.X",1)
spr("drv7",".XXXXX./.XoooX./XXXXXXX/.X...X.",1)
spr("drv5",".XXX./XoooX/XXXXX",1)
spr("drv3",".X./XXX",1)
spr("tooth0","XX/XX",1)
spr("tooth1",".X./XoX/XXX/XXX",1)
spr("tooth2",".XX./XooX/XooX/XXXX/XXXX",1)
spr("tooth3",".XXX./XoooX/XoooX/XoooX/XXXXX/XXXXX/XXXXX",1)
spr("screen","XXXXXXXXX/XooXXXooX/XoXXoXXoX/XooXXXooX/XXXXXXXXX",1)
spr("screenshut","XXXXXXXXX/XoooooooX/XXXXXXXXX/XoXoXoXoX/XXXXXXXXX",1)

# ------------------------------------------------------------------ CROWD
# the microphone: a ball of wire with a tape round it, and a mouth
BALL=["...XXXXX...",".XXoXoXoXX.",".XoXoXoXoX.","XXXXXXXXXXX","XoooooooooX","XoooooooooX","XoooooooooX",".XoooooooX.","..XXXXXXX.."]
def ball(m):
    r=list(BALL)
    mouth=[["XoooooooooX","XooXXXXXooX","XoooooooooX"],["XooXXXXXooX","XoXXXXXXXoX","XooooooooooX"[:11]],["XooXXXXXooX","XoXXoXoXXoX","XoXXXXXXXoX"]][m]
    r[4:7]=mouth
    if m==2: r[7]=".XooXXXooX."
    return "/".join(r)
for m in range(3): spr(f"mic{m}",ball(m),1)
# the comedian is its stand: a cat that holds it up
spr("comic","X.......X/XX.....XX/XoXXXXXoX/XooooooooX/XoXXoXXoX/XoooXoooX/.XoooooX./..XoooX.."[:0]+
    "X.....X/XXXXXXX/XoXXXoX/XoooooX/.XXXXX./.XoooX./.XoooX./XXX.XXX",1)
spr("laugh0",".XXXXX./XoooooX/XoXXXoX/XoXXXoX/XoXXXoX/XoooooX/.XXXXX./..X.X../.X...X./XX...XX",1)
spr("laugh1",".XXXXX./XoooooX/XoooooX/XXXXXXX/XoooooX/XoooooX/.XXXXX./..X.X../..X.X../.XX.XX.",1)
spr("head_b","X....X/XX..XX/XXXXXX/XXXXXX/XXXXXX/XXXXXX",1)
spr("look","o..o")

# ------------------------------------------------------------------ BATTLE
spr("kit0","X...X/XXXXX/XoXoX/XXXXX/.XXX.",1)
spr("kit1","X...X/XXXXX/XXXXX/XXoXX/.XXX.",1)
spr("wall0","XXXXX/XXoXX/XoXoX/XXoXX/XXXXX")
spr("wall1","XXXXX/XXXXX/XXoXX/XXXXX/XXXXX")
spr("tv","XXXXXXXXX/XoooXoooX/XoXoXoXoX/XoooXoooX/XXXXXXXXX")
spr("tvl","XXXXXXXXX/XoooXoooX/XXooXXooX/XoooXoooX/XXXXXXXXX")
spr("tvs","XXXXXXXXX/XoooXoooX/XXXXXoooX/XoooXoooX/XXXXXXXXX")
spr("ghead",".XXX./XXXXX/.XXX./XXXXX",1)
spr("gbody","XX...XX/XXX.XXX/XXXXXXX/.XXoXX./..XXX..",1)
spr("play0",".XXX./XXoXX/XXXXX/.XXX./XXXXX/XXXXX/.X.X./.X.X.",1)
spr("play1","...../.XXX./XXXXX/XXoXX/XXXXX/XXXXX/.X.X./.X.X.",1)
spr("fire0","..X../.XX../.XXX./XXoXX/XXoXX",1)
spr("fire1","...X./.X.X./.XXX./XXoXX/XXoXX",1)
spr("ears","X...X/XXXXX/XXXXX",1)

# ------------------------------------------------------------------ result pages: inside the mouth, teeth above and below
spr("jawup","XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX/oooXoooXoooXoooXoooXoooXoooXoooX/XoXXXoXXXoXXXoXXXoXXXoXXXoXXXoXX")
spr("jawdn","XoXXXoXXXoXXXoXXXoXXXoXXXoXXXoXX/oooXoooXoooXoooXoooXoooXoooXoooX/XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX")

NAMES=list(SPR)

# ------------------------------------------------------------------ where the figures are, one entry for every picture
SCENE_PICS=336             # 10.5 seconds at 32 pictures a second
def step_of(n): return min(599,n*630//SCENE_PICS)
def R(v): return int(math.floor(v+.5))
def tables():
    Z=np.load(show_dir()+"/show.npz"); J=json.load(open(show_dir()+"/show.json"))
    T={}
    def add(name,f): T[name]=[f(step_of(n)) for n in range(SCENE_PICS)]
    X=lambda k,s: R(float(Z[k][s][0])/20)
    Y=lambda k,s: R(float(Z[k][s][1])/15)
    S=lambda k,s: float(Z[k][s][2])/20
    # FLIGHT: heads by their real places; never closer than a short neck to the one below
    def chain(s):
        out=[]; prev=None
        for k in range(6):
            key=f"0/cat{k}"; x=X(key,s); y=Y(key,s)
            size=min(k,3); h=(8,8,6,3)[size]
            if k==0: y=max(23,min(25,y)); x=max(8,min(19,x))
            else: y=min(y,prev[1]-prev[3]//2-4-(h-h//2))
            prev=(x,y,size,h); out.append(prev)
        return out
    for k in range(6):
        add(f"f_x{k}",lambda s,k=k: chain(s)[k][0]); add(f"f_y{k}",lambda s,k=k: max(-20,chain(s)[k][1])); add(f"f_s{k}",lambda s,k=k: chain(s)[k][2])
    add("f_ex",lambda s: max(25,min(27,X("0/eye0",s)+1))); add("f_ey",lambda s: Y("0/eye0",s)-1)
    add("f_pan",lambda s: R((float(Z["0/eye0"][s][0])-490)/20))
    # RACE
    add("r_fx",lambda s: X("1/finish0",s)); add("r_fy",lambda s: max(9,min(11,Y("1/finish0",s)-5)))
    add("r_ex",lambda s: min(X("1/finish0",s)-11,X("1/eye0",s)-6)); add("r_ey",lambda s: max(6,min(8,Y("1/eye0",s))))
    for c in range(6):
        key=f"1/car{c}.0"
        def size(s,c=c,key=key):
            z=S(key,s); return 4 if z>=2.2 else 3 if z>=1.6 else 2 if z>=1.1 else 1 if z>=.75 else 0
        add(f"r_x{c}",lambda s,key=key: X(key,s)); add(f"r_y{c}",lambda s,key=key: max(17,min(31,Y(key,s)+3))); add(f"r_s{c}",size)
        add(f"r_dx{c}",lambda s,c=c,key=key: max(-2,min(2,X(f"1/car{c}.1",s)-X(key,s))))
    order=[]
    for n in range(SCENE_PICS):
        s=step_of(n); order+=sorted(range(6),key=lambda c:float(Z[f"1/car{c}.0"][s][1]))
    T["r_order"]=order
    # CROWD
    add("c_bx",lambda s: X("2/comedian0.0",s)); add("c_mx",lambda s: X("2/comedian1.0",s))
    add("c_my",lambda s: max(7,min(10,Y("2/comedian1.0",s))))
    add("c_lx",lambda s: (lambda x: min(60,max(27,x-3)) if x<36 else 60)(X("2/laughter0",s)))
    mouth=J["jokes"]["mouth_open_0_to_255"]
    add("c_mouth",lambda s: (lambda v: 2 if v>140 else 1 if v>40 else 0)(mouth[s//2] if s//2<len(mouth) else 0))
    # BATTLE: the camera's sway, and the seven kittens spread so that they don't cover one another
    add("b_sway",lambda s: R((float(Z["3/eye1"][s][0])-286)/20))
    base=[(3,11),(3,17),(9,16),(16,13),(23,16),(29,11),(29,17)]
    mean=[(float(Z[f"3/kitten{k}"][:,0].mean())/20,float(Z[f"3/kitten{k}"][:,1].mean())/15) for k in range(7)]
    for k in range(7):
        bx,by=base[k]
        add(f"b_kx{k}",lambda s,k=k,bx=bx: bx+max(-1,min(1,R((float(Z[f'3/kitten{k}'][s][0])/20-mean[k][0])*.5))))
        add(f"b_ky{k}",lambda s,k=k,by=by: by+max(-1,min(1,R((float(Z[f'3/kitten{k}'][s][1])/15-mean[k][1])*.5))))
    return T
