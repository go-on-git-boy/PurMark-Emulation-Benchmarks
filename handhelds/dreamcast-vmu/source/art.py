# art.py : every picture of the show, drawn for the VMU's 48 by 32 points, one bit. True is a dark point.
# Places, sizes and movements come from the Dreamcast version (tools/show/show.npz); the pictures themselves are drawn here.
import os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
Z=np.load(os.environ.get("SHOW",H+"/../../../tools/show/show.npz"))
NZ=np.load(os.environ.get("NOTES",H+"/../../../tools/show/notes.npz"))
W,HT=48,32
RATE=1                  # steps of the Dreamcast that pass between two pictures (30 pictures a second)
PICS=630//RATE          # pictures of one scene slot (10.5 seconds)
TITLE=240//RATE         # 4 seconds
def blank(): return np.zeros((HT,W),bool)
def R(v): return int(math.floor(v+.5))
def PX(x): return x*W/640
def PY(y): return y*HT/480
def at(name,s): return Z[name][s]

# ------------------------------------------------------------------ drawing
def dot(f,x,y,v=True):
    if 0<=x<W and 0<=y<HT: f[y,x]=v
def rect(f,x0,y0,x1,y1,v=True):
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): dot(f,x,y,v)
def put(f,x,y,art):
    """X dark, o light, . leaves what is there"""
    for j,row in enumerate(art.split("/")):
        for i,c in enumerate(row):
            if c!=".": dot(f,x+i,y+j,c=="X")
def halo(f,x,y,art,n=1):
    """a light rim round a figure, then the figure"""
    for j,row in enumerate(art.split("/")):
        for i,c in enumerate(row):
            if c!=".":
                for a in range(-n,n+1):
                    for b in range(-n,n+1):
                        if abs(a)+abs(b)<=n: dot(f,x+i+a,y+j+b,False)
    put(f,x,y,art)
def line(f,x0,y0,x1,y1,v=True,dash=None):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(n+1):
        if dash and (i+dash[1])%dash[0]==0: continue
        dot(f,R(x0+(x1-x0)*i/n),R(y0+(y1-y0)*i/n),v)
def bar(f,i):
    """how far the scene is: the small bar at the top right, as on the Dreamcast"""
    rect(f,35,0,47,3,False)
    n=min(10,i*10//200+1)
    rect(f,36,1,36+n-1,1)
    for x in range(36+n,46):
        if x%2: dot(f,x,1)

# ------------------------------------------------------------------ title
# PurMark, the M with the cat's ears on it
LOGO={"P":"XXXX./XX.XX/XX.XX/XXXX./XX.../XX...",
      "u":"...../...../XX.XX/XX.XX/XX.XX/.XXXX",
      "r":"..../..../XXXX/XX../XX../XX..",
      "M":"XX...XX/XXX.XXX/XXXXXXX/XX.X.XX/XX...XX/XX...XX",
      "a":"...../...../.XXXX/XX.XX/XX.XX/.XXXX",
      "k":"XX.../XX.../XX.XX/XXXX./XXXX./XX.XX"}
def logo(f,x,y):
    for c in "PurMark":
        art=LOGO[c]; put(f,x,y,art)
        if c=="M": put(f,x,y-2,"X.....X/XX...XX")
        x+=len(art.split("/")[0])+1
FONT={l[0]:[int(v) for v in l[2:].split()] for l in """A 2 5 7 5 5|B 6 5 6 5 6|C 3 4 4 4 3|D 6 5 5 5 6|E 7 4 6 4 7|F 7 4 6 4 4|G 3 4 5 5 3|H 5 5 7 5 5|I 7 2 2 2 7|J 1 1 1 5 2|K 5 5 6 5 5|L 4 4 4 4 7|M 5 7 7 5 5|N 6 5 5 5 5|O 2 5 5 5 2|P 6 5 6 4 4|Q 2 5 5 6 3|R 6 5 6 5 5|S 3 4 2 1 6|T 7 2 2 2 2|U 5 5 5 5 7|V 5 5 5 5 2|W 5 5 7 7 5|X 5 5 2 5 5|Y 5 5 2 2 2|Z 7 1 2 4 7|0 7 5 5 5 7|1 2 6 2 2 7|2 6 1 2 4 7|3 6 1 2 1 6|4 5 5 7 1 1|5 7 4 6 1 6|6 3 4 7 5 7|7 7 1 2 2 2|8 7 5 7 5 7|9 7 5 7 1 6|. 0 0 0 0 2|  0 0 0 0 0|% 5 1 2 4 5|= 0 7 0 7 0""".split("|")}
def width(s): return 4*len(s)-1
def text(f,x,y,s):
    for c in s:
        for j in range(5):
            for i in range(3):
                if FONT[c][j]>>(2-i)&1: dot(f,x+i,y+j)
        x+=4
def centre(f,y,s): text(f,(W-width(s)+1)//2,y,s)
# the head, the measuring tape round it, the heavy eyes (stoned, never shut but for the slow blink)
CATHEAD=("..X...........X../"
         "..XX.........XX../"
         "..XoX.......XoX../"
         "..XooXXXXXXXooX../"
         "XXXXXXXXXXXXXXXXX/"      # the tape
         "XoXoXoXoXoXoXoXoX/"
         "XXXXXXXXXXXXXXXXX/"
         ".XoXXXXoooXXXXoX./"      # heavy lids
         ".XoooXXoooXXoooX./"
         ".XoooooXXXoooooX./"      # nose
         ".XooXooooooXoooX./"
         "..XooXXXXXXooX.../"
         "...XXXXXXXXXX....")
CAT=["....X.........X....",
     "....XX.......XX....",
     "....XoX.....XoX....",
     "....XooXXXXXooX....",
     "...XXXXXXXXXXXXX...",   # the tape, with its marks
     "...X.X.X.X.X.X.X...",
     "...XXXXXXXXXXXXX...",
     "....XoooooooooX....",
     "....XXXXoooXXXX....",   # lids
     "....XoXXoooXXoX....",   # pupils
     "....XooooXooooX....",   # nose
     "....XooXoXoXooX....",   # mouth
     ".....XooXoXooX.....",
     "......XXXXXXX......"]
def title(s):
    i=s//3
    f=blank()
    lw=sum(len(LOGO[c].split("/")[0])+1 for c in "PurMark")-1
    logo(f,(W-lw)//2,2)
    art=list(CAT)
    if i in range(38,42): art[9]="....XoooooooooX...."
    x=(W-19)//2; y=10
    put(f,x,y,"/".join(art))
    # the marks on the tape move round
    for k in range(13):
        dot(f,x+3+k,y+5,(k+i//5)%2==0 or k in (0,12))
    # seven whiskers, three on one side, four on the other, the low one heavier (the gold one)
    w=(i//10)%2
    for y0,y1 in ((8,7+w),(10,10),(12,13-w)): line(f,x+3,y+y0,x-7,y+y1)
    for y0,y1 in ((7,5+w),(9,8),(11,11),(13,14-w)): line(f,x+15,y+y0,x+25,y+y1)
    centre(f,26,"DREAMCAST" if i<40 else "VMU")
    return f

# ------------------------------------------------------------------ FLIGHT
# a chain of cats, each falling upward out of the mouth of the one below, over a land of breathing loudspeakers
HEADS={11:("X.........X/XX.......XX/XoXXXXXXXoX/XoXXoXoXXoX/XoXXXXXXXoX/XoooooooooX/XoXXoooXXoX/XooooXooooX/.XooXoXooX./..XXXXXXX.."),
        9:("X.......X/XX.....XX/XoXXXXXoX/XoXoXoXoX/XoXXXXXoX/XoXXoXXoX/XoooXoooX/.XoXoXoX./..XXXXX.."),
        7:("X.....X/XX...XX/XoXXXoX/XoXoXoX/XXoXoXX/XoooooX/.XXXXX."),
        5:("X...X/XXXXX/XoXoX/XoXoX/.XXX."),
        3:("X.X/XXX/XoX")}
def fur(k,x,y):
    """the coats: orange, grey, white, dark"""
    c=(0,1,2,3,0,2)[k]
    if c==0: return x%2==0 and y%2==0
    if c==1: return x%2==0 and (y+x//2)%2==0
    if c==2: return False
    return True
def neck(k,x,y):
    c=(0,1,2,3,0,2)[k]
    return (x%2==0 and y%2==0) if c==0 else not (x%2==1 and y%2==1) if c==1 else False if c==2 else True
def hsize(w):
    r=HEADS[w].split("/"); return len(r)
def cathead(f,cx,cy,w,k):
    """cx: middle, cy: top row of the head"""
    art=HEADS[w].split("/"); x0=cx-w//2
    s={(x,y) for y,row in enumerate(art) for x,c in enumerate(row) if c!="."}
    rim=(-2,-1,0,1,2) if k==0 else (-1,0,1)
    for x,y in s:
        for a in rim:
            for b in rim: dot(f,x0+x+a,cy+y+b,False)
    for x,y in s:
        c=art[y][x]; X,Y=x0+x,cy+y
        v=c=="X"                                       # light faces: the coat shows on the necks
        dot(f,X,Y,v)
    if w>=11:
        y=cy+len(art)-4
        for side in (-1,1):
            x=cx+side*(w//2+1)
            line(f,x,y,x+side*3,y-1); line(f,x,y+2,x+side*3,y+3)
def body(f,x0,y0,x1,y1,w,k):
    """the long body of a cat from the mouth below (x0 y0) up to its own head (x1 y1)"""
    n=y0-y1
    if n<=0: return
    for y in range(max(0,y1),y0+1):
        u=(y0-y)/n
        x=R(x0+(x1-x0)*u+math.sin(u*math.pi)*(1.2 if k%2 else -1.2))
        a=x-w//2; b=a+w-1
        m=1 if y>y0-3 else 2                          # narrower where it leaves the mouth, so the ears stay
        rect(f,a-m,y,b+m,y,False)
        for xx in range(a,b+1): dot(f,xx,y,xx in (a,b) or neck(k,xx,y))
def speaker(f,x,y,w,h,beat):
    """a black loudspeaker box with a light cone that breathes"""
    rect(f,x-1,y-1,x+w,y+h,False)
    rect(f,x,y,x+w-1,y+h-1)
    cx=x+w//2; cy=y+h//2
    if w>=7 and h>=7:
        ring=((0,-2),(1,-2),(-1,-2),(0,2),(1,2),(-1,2),(2,0),(2,1),(2,-1),(-2,0),(-2,1),(-2,-1))
        for a,b in ring: dot(f,cx+a,cy+b,False)
        if beat: dot(f,cx,cy,False)
    elif w>=5 and h>=5:
        for a,b in ((0,-1),(0,1),(-1,0),(1,0)): dot(f,cx+a,cy+b,False)
        if beat:
            for a,b in ((-1,-1),(1,1),(-1,1),(1,-1)): dot(f,cx+a,cy+b,False)
    else:
        dot(f,cx,cy,False)
        if beat: dot(f,cx-1,cy,False)
def flight(s):
    i=s//3                  # the little movements go 20 times a second, the places from the Dreamcast as often as there are pictures
    T=s/60; f=blank()
    cam=Z["camera"][0][s]
    ex,ey,_,_=at("0/eye0",s)
    ecx=R(PX(ex)); ecy=R(PY(ey))
    sway=R(PX(ex-490))                                        # the camera pans
    # the sky: a few motes drifting, the strings it all hangs from
    for n in range(4):
        x=(n*13+4-i//10)%48; y=(n*7+3-i//18)%18
        dot(f,x,y)
    line(f,5+sway,0,7+sway,19,dash=(2,0))
    line(f,44+sway,0,47+sway,19,dash=(2,0))
    # the far hills: round heads with closed eyes along the horizon
    for n,x in enumerate((1,10,35)):
        put(f,x+sway,22+n%2,"..XXXX../.X....X./X.XXXX.X")
    # the screen with the tired eye, on two strings
    line(f,ecx-3,0,ecx-3,ecy-5); line(f,ecx+3,0,ecx+3,ecy-5)
    eyescreen(f,ecx,ecy,R(math.sin(T*.6)),(i%70) in (66,67,68))
    # the land of loudspeakers: a dark field of boxes of many heights, their cones breathing
    beat=(i//8)%2
    rect(f,0,30,47,31)
    for n,(x,y,w,h) in enumerate(((-1,25,6,7),(6,28,5,4),(12,29,4,3),(32,28,5,4),(38,26,5,6),(44,25,6,7),(27,29,4,3),(18,29,4,3))):
        speaker(f,x+sway,y,w,h,(beat+n)%2)
    # the chain
    cats=[at(f"0/cat{k}",s) for k in range(6)]
    pos=[]
    for k,(x,y,sz,_) in enumerate(cats):
        w=11 if sz>=55 else 9 if sz>=36 else 7 if sz>=24 else 5 if sz>=14 else 3
        cx=R(PX(x)); cy=R(PY(y))
        top=cy-hsize(w)//2
        if k==0: top=min(cy-hsize(w)//2+2,HT-hsize(w))
        elif pos: top=min(top,pos[-1][1]-hsize(w)-4)        # always some neck between two heads
        pos.append((cx,top,w))
    # from the lowest up: a head, then the body of the next one out of its mouth
    for k in range(6):
        cx,top,w=pos[k]
        if top+hsize(w)<0: break
        if k:
            px,ptop,pw=pos[k-1]
            bw=5 if w>=7 else 3
            body(f,px,ptop+(2 if pw>=9 else 1),cx,top+hsize(w)-1,bw,k)
        cathead(f,cx,top,w,k)
    bar(f,i)
    return f

def eyescreen(f,cx,cy,look,shut):
    """one of the big screens with a tired eye, 11 by 7"""
    rect(f,cx-6,cy-4,cx+6,cy+4,False)
    rect(f,cx-5,cy-3,cx+5,cy+3); rect(f,cx-4,cy-2,cx+4,cy+2,False)
    if shut: put(f,cx-3,cy,"XXXXXXX"); return
    put(f,cx-4,cy-2,"..XXXXX../.X.....X./X.......X/.X.....X./..XXXXX..")
    put(f,cx-1+look,cy-1,"XXX/XoX/XXX")

# ------------------------------------------------------------------ RACE
# a road of tongue between teeth, cars driven by smaller cars, a finish line that walks backwards
CARS={15:"....XXXXXXX..../...XoooooooX.../...XoooooooX.../.XXXXXXXXXXXXX./XXXXXXXXXXXXXXX/XooXXXXXXXXXooX/XXXXXoooooXXXXX/XXXXXXXXXXXXXXX/XXXoooooooooXXX/.XXX.......XXX.",
      13:"...XXXXXXX.../..XoooooooX../..XoooooooX../.XXXXXXXXXXX./XXXXXXXXXXXXX/XooXXXXXXXooX/XXXXXXXXXXXXX/XXoooooooooXX/.XXX.....XXX.",
      11:"..XXXXXXX../.XoooooooX./.XoooooooX./XXXXXXXXXXX/XoXXXXXXXoX/XXXXXXXXXXX/XXoooooooXX/.XX.....XX.",
      9:".XXXXXXX./.XoooooX./XXXXXXXXX/XoXXXXXoX/XXXXXXXXX/.XX...XX.",
      7:".XXXXX./.XoooX./XXXXXXX/XoXXXoX/.X...X.",
      5:".XXX./XoooX/XXXXX/.X.X.",
      3:".X./XXX/X.X",
      2:"XX/XX"}
def car(f,x,bottom,w):
    """a car from behind, standing on row bottom; returns its top row"""
    r=CARS[w].split("/"); top=bottom-len(r)+1
    (halo if w>=7 else put)(f,x-w//2,top,CARS[w]); return top
def carw(sz): return 15 if sz>=66 else 13 if sz>=54 else 11 if sz>=44 else 9 if sz>=32 else 7 if sz>=21 else 5 if sz>=14 else 3 if sz>=8 else 2
def race(s):
    i=s//3                  # the little movements go 20 times a second, the places from the Dreamcast as often as there are pictures
    T=s/60; f=blank()
    ex,ey,_,_=at("1/eye0",s)
    fx,fy,_,_=at("1/finish0",s)
    fcx=R(PX(fx))+0
    pan=R(PX(fx-395))
    # the road: from the finish line to the front
    top=16
    def edge(side,y):
        u=(y-top)/(31-top)
        return (fcx-5+(-2-(fcx-5))*u) if side<0 else (fcx+5+(49-(fcx+5))*u)
    for y in range(top,HT):
        a=R(edge(-1,y)); b=R(edge(1,y)); a1=R(edge(-1,min(31,y+1))); b1=R(edge(1,min(31,y+1)))
        for x in range(a+1,b):
            # the tongue's surface, coming towards us
            d=(150/(y-13)+i*.9)
            if int(d)%4==0 and (x+y)%4==0: dot(f,x,y)
        line(f,a,y,a1,min(31,y+1)); line(f,b,y,b1,min(31,y+1))
    # the teeth along both sides, standing in dark gums
    for side in (-1,1):
        for t in range(5):
            u=((t+(i%12)/12)/5)**1.6
            y=R(top+1+u*(31-top)); h=2+R(u*6); tw=2+R(u*3)
            x=R(edge(side,min(31,y)))
            x0=x-tw-1 if side<0 else x+2
            rect(f,x0-1,y-h-1,x0+tw,y,False)
            rect(f,x0,y-h,x0+tw-1,y)
            if tw>=3: dot(f,x0,y-h,False); dot(f,x0+tw-1,y-h,False)
            if h>=4: rect(f,x0+1,y-h+1,x0+tw-2,y-max(2,h//3),False)
            elif tw>=3: dot(f,x0+1,y-h+1,False)
    # the finish: a chequered banner on two legs that walk
    y0=9
    lift=(i//6)%2
    for side,sx in enumerate((-8,7)):
        foot=top-(1 if side==lift else 0)
        rect(f,fcx+sx-1,y0+4,fcx+sx+2,foot,False); rect(f,fcx+sx,y0+4,fcx+sx+1,foot)
    rect(f,fcx-9,y0-1,fcx+9,y0+4,False)
    for n in range(-8,9):
        for j in range(4): dot(f,fcx+n,y0+j,((n+8)//2+j//2)%2==0)
    # the screen with the eye
    ecx=R(PX(ex))-1; ecy=R(PY(ey))
    eyescreen(f,min(ecx,fcx-16),ecy-1,R(math.sin(T*.57)),(i%95) in (90,91,92))
    # the cars, the farthest first
    order=sorted(range(6),key=lambda c:at(f"1/car{c}.0",s)[1])
    for c in order:
        x,y,sz,_=at(f"1/car{c}.0",s)
        w=carw(sz)
        bottom=min(31,max(top+1,R(PY(y))+2))
        tp=car(f,R(PX(x)),bottom,w)
        # smaller cars on top of it drive it
        lvl=1
        while f"1/car{c}.{lvl}" in Z.files and w>=5:
            x2,y2,sz2,_=at(f"1/car{c}.{lvl}",s)
            w2=carw(sz2)
            if w2>=w: w2=max(3,w-2)
            hop=1 if (i//6+c+lvl)%5==0 else 0
            rows=len(CARS[w2].split("/"))
            if tp-hop-rows+2<15: break                        # it stays clear of the banner and the eye
            tp=car(f,R(PX(x2)),tp+1-hop,w2); lvl+=1
    bar(f,i)
    return f

# ------------------------------------------------------------------ CROWD
# a microphone tells the jokes, the comedian is its stand; the laughter walks in; the audience laughs, then all look at you
def voice(s): return float(NZ["va"][min(2999,1500+s)])
def crowd(s):
    i=s//3                  # the little movements go 20 times a second, the places from the Dreamcast as often as there are pictures
    T=s/60; f=blank()
    bx,by,_,_=at("2/comedian0.0",s); mx,my,_,_=at("2/comedian1.0",s)
    c=R(PX(bx)); m=R(PX(mx))
    # the wall: bricks, only hinted
    for y in range(3,23,4):
        for x in range(12,37):
            if (x+(y//4)*3)%6<2: dot(f,x,y)
    # the stage
    for x in range(12,37):
        u=(x-24)/12.5
        if abs(u)<=1:
            d=R(2*math.sqrt(1-u*u))
            rect(f,x,22-d,x,22+d,False); dot(f,x,22-d); dot(f,x,22+d); dot(f,x,23+d)
    # the curtains on both sides, their folds wave
    for side in (0,1):
        for y in range(0,25):
            wave=R(.8*math.sin(y*.45+i*.09+side*2))
            for n in range(11):
                x=n if side==0 else W-1-n
                d=(n+(wave if 0<n<10 else 0))%4!=2
                if n==10: d=True
                if y<2 and side==1: d=False
                dot(f,x,y,d)
        for n in range(11):
            x=n if side==0 else W-1-n
            dot(f,x,25,n%4 in (0,1))
    # the comedian, the microphone's stand: a cat on its hind legs, both paws up
    cy=R(PY(by))-2
    halo(f,c-4,cy-4,
         ".X.....X./"
         ".XX...XX./"
         ".XXXXXXX./"
         ".X.XXX.X./"
         ".XXXXXXX./"
         "..XXoXX..")
    for side in (-1,1):                                       # its whiskers
        line(f,c+side*5,cy,c+side*7,cy-1); line(f,c+side*5,cy+1,c+side*7,cy+2)
    halo(f,c-2,cy+2,"XXXXX/XXXXX/XXXXX/XX.XX/XX.XX")
    line(f,c+3,cy+5,c+5,cy+3); line(f,c+5,cy+3,c+5,cy+1)      # tail
    my0=R(PY(my))-1
    line(f,c-2,my0+4,c-2,cy-4); line(f,c+2,my0+4,c+2,cy-4)    # the paws that hold it up
    # the microphone: a ball of wire with a mouth, open as loud as it speaks
    halo(f,m-4,my0-5,"..XXXXX../.XoXoXoX./XXXXXXXXX/XoXoXoXoX/XXXXXXXXX/XoXoXoXoX/XXXXXXXXX/.XoXoXoX./..XXXXX..")
    v=voice(s)
    if v>.12: put(f,m-3,my0-1,".XXXXX./XXoooXX/XXXXXXX/.XXXXX.")
    elif v>.02: put(f,m-3,my0,"XXXXXXX/XooooXX/.XXXXX.")
    else: put(f,m-3,my0,"ooooooo/XXXXXXX/ooooooo")
    # the laughter walks in: a mouth on two legs
    lx,ly,_,_=at("2/laughter0",s)
    l=R(PX(lx)); y=R(PY(ly))-8+((i//5)%2)
    if l<W+5:
        open_=(i//4)%2
        halo(f,l-4,y,"..XXXXX../.XoooooX./XoXXXXXoX/XoXoXoXoX/XoXXXXXoX/XoXXXXXoX/XoXoXoXoX/.XoooooX./..XXXXX.." if open_ else
                     "..XXXXX../.XoooooX./XoooooooX/XoXXXXXoX/XoXoXoXoX/XoXXXXXoX/XoooooooX/.XoooooX./..XXXXX..")
        step=(i//5)%2
        halo(f,l-3,y+9,"..X.X../..X.X../.X...X./XX..XX." if step else "..X.X../..X..X./..X..X./.XX..XX")
        line(f,l-4,y+5,l-7,y+7 if open_ else y+4)
    # the audience, seen from behind: rows of heads with ears. They laugh, then they all look at you
    laugh=(3.2<T<3.9) or T>9.2
    look=T>7.9
    for k,x in enumerate(range(3,48,9)):                      # the row behind: only ears and crowns
        up=1 if laugh and (i//3+k)%2 else 0
        halo(f,x,25-up,"X...X/XX.XX/X.X.X")
    for k,x in enumerate(range(-2,48,9)):                     # the front row, dark against the light
        up=1 if laugh and (i//3+k)%2==0 else 0
        halo(f,x,27-up,"X....X/XX..XX/XXXXXX/XXXXXX/XXXXXX/XXXXXX")
        if look and (i+k*19)%60>2: put(f,x+1,29-up,"o..o")
    if T>7.9:
        # eyes in the dark
        for n,(x,y) in enumerate(((13,5),(32,9),(14,17),(33,18),(12,11),(35,4),(31,15),(16,2))):
            if T>7.9+n*.12 and (i+n*17)%50>3:
                rect(f,x-1,y-1,x+3,y+1,False); dot(f,x,y); dot(f,x+2,y)
    bar(f,i)
    return f

# ------------------------------------------------------------------ BATTLE
# a band plays its own funeral; seven kittens hang on the strings of a giant guitar
def battle(s):
    i=s//3                  # the little movements go 20 times a second, the places from the Dreamcast as often as there are pictures
    T=s/60; f=blank()
    sway=R(PX(at("3/eye1",s)[0]-286))                         # the camera goes to and fro
    g=24+sway
    beat=(i//5)%2
    # the frame of lamps
    rect(f,0,6,47,6)
    for n,x in enumerate(range(3,48,6)):
        dot(f,x+sway,7)
        if (n+i//5)%3==0: dot(f,x+sway-1,8); dot(f,x+sway,8); dot(f,x+sway+1,8)
    # walls of loudspeakers
    for side in (0,1):
        x0=(0 if side==0 else 43)+sway
        rect(f,x0-1,9,x0+5,26,False)
        for k,y in enumerate((9,15,21)):
            rect(f,x0,y,x0+4,y+4)
            if (beat+k+side)%2: put(f,x0+1,y+1,".o./o.o/.o.")
            else: dot(f,x0+2,y+2,False)
    # seven strings, from the guitar to the kittens
    places=[]
    for k in range(7):
        # where it hangs: the Dreamcast's place across; up and down three heights, so the screens stay visible
        x,y,_,_=at(f"3/kitten{k}",s)
        kx=max(2,min(45,R(PX(x))+(0,0,-1,0,2,-2,0)[k]))
        swing=1 if PY(y)>14 else 0
        ky=(13,3,17,17,17,3,13)[k]+(swing if k not in (1,5) else 0)
        places.append((kx,ky))
    for k,(kx,ky) in enumerate(places):
        if k!=3:
            x0,y0=g+(-2 if kx<g else 2),20
            mx,my=(x0+kx)/2,min(ky,y0)-6
            last=(x0,y0)
            for n in range(1,9):
                t=n/8
                p=(R((1-t)**2*x0+2*t*(1-t)*mx+t*t*kx),R((1-t)**2*y0+2*t*(1-t)*my+t*t*(ky-2)))
                line(f,last[0],last[1],p[0],p[1]); last=p
    # four screens, dark, a tired eye in each
    for k,dx in enumerate((-12,-6,2,8)):
        x=g+dx; y=10
        rect(f,x-1,y-1,x+5,y+5,False)
        rect(f,x,y,x+4,y+4)
        if (i+k*23)%83>3:
            d=1 if math.sin(T*.6+k*.4)>0 else 0
            put(f,x,y+1,".ooo./ooooo/.ooo.")
            put(f,x+1+d,y+1,"XX/XX/oo")
        else: rect(f,x+1,y+2,x+3,y+2,False)
    # the giant guitar in the middle: head at the top, a dark neck with light strings, the body as a V
    halo(f,g-3,0,"..XXX../XXXXXXX/.XXXXX./XXXXXXX/..XXX..")
    rect(f,g-2,5,g+2,21,False)
    for y in range(5,22):
        dot(f,g-1,y); dot(f,g+1,y)
        if y%3==0: dot(f,g,y)
    halo(f,g-6,21,"XXX.......XXX/XXXXX...XXXXX/.XXXXXXXXXXX./..XXXXoXXXX../....XXXXX....")
    # fire at its foot
    for n,x in enumerate((-9,9)):
        h=3+(i//3+n*2)%3
        for k in range(h):
            dot(f,g+x,26-k); 
            if k<h-2: dot(f,g+x-1,26-k); dot(f,g+x+1,26-k)
    # the boards of the stage
    rect(f,0,27,47,27)
    # seven kittens hang on the strings
    KIT=("X...X/XXXXX/XoXoX/.XXX./..X..","X...X/XXXXX/XoXoX/.XXX./.X...")
    for k,(kx,ky) in enumerate(places): halo(f,kx-2,ky-2,KIT[(i//6+k)%2])
    # the band: four players banging their heads, the outer two hold their guitars across
    for k in range(4):
        x=R(PX(at(f"3/player{k}",s)[0]))+(-1,1,-1,1)[k]
        bang=1 if (i//5+k)%2 else 0
        hair=".XXX./XoooX/XXoXX/.XXX./XXXXX/XXXXX/.X.X./XX.XX"
        if bang: hair="...../.XXX./XXXXX/XoXoX/XXXXX/XXXXX/.X.X./XX.XX"
        halo(f,x-2,20,hair)
        if k in (0,3):
            d=1 if k==0 else -1
            line(f,x-4*d,22,x+4*d,26,False); line(f,x-4*d,23,x+4*d,27)
            rect(f,x+3*d-1,26,x+3*d+1,27)
    # candles and the first heads of the audience
    for x in (16,31):
        x+=sway
        dot(f,x,26); dot(f,x,25); dot(f,x,23 if (i//4+x)%3 else 24)
    for k,x in enumerate(range(1,48,8)):
        halo(f,x,29,"X...X/XXXXX/XXXXX")
    bar(f,i)
    return f

SCENES=[flight,race,crowd,battle]
def step_of(k,i): return min(599,i*RATE)
def scene(k,i): return SCENES[k](step_of(k,i))
def frames(): return [title(i*RATE) for i in range(TITLE)],[[scene(k,i) for i in range(PICS)] for k in range(4)]
def image(f,big=8,pad=0):
    from PIL import Image
    a=np.where(f,20,235).astype(np.uint8)
    return Image.fromarray(a).resize((W*big,HT*big),Image.NEAREST)
def sheet(path,fr,cols=4,big=8):
    from PIL import Image
    rows=(len(fr)+cols-1)//cols
    im=Image.new("RGB",(cols*(W*big+10),rows*(HT*big+10)),(200,60,60))
    for n,f in enumerate(fr): im.paste(image(f,big),((n%cols)*(W*big+10),(n//cols)*(HT*big+10)))
    im.save(path)
if __name__=="__main__":
    import sys
    sheet("/tmp/title.png",[title(i) for i in (0,60,120,180)])
    for k in range(4): sheet(f"/tmp/s{k}.png",[scene(k,i) for i in (5,40,75,110,135,170,190,208)])
