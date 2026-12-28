# art.py : every picture of the show, drawn for 32 by 16 points. The places of the figures come from the Dreamcast version (tools/show/show.npz)
import os,math,numpy as np
H=os.path.dirname(os.path.abspath(__file__))
Z=np.load(os.environ.get("SHOW",H+"/../../../tools/show/show.npz"))
RATE=60*42/256          # steps of the Dreamcast that pass between two pictures
PICS=64                 # pictures of one scene slot (10.5 seconds)
TITLE=24
def blank(): return np.zeros((16,32),bool)
def put(f,x,y,art):
    """sprite with the top left corner at x y. X dark, o light, . as it was"""
    for j,row in enumerate(art.split("/")):
        for i,c in enumerate(row):
            if c!="." and 0<=x+i<32 and 0<=y+j<16: f[y+j,x+i]=c=="X"
def mid(f,x,y,art):
    r=art.split("/"); put(f,x-len(r[0])//2,y-len(r)//2,art)
def dot(f,x,y,v=True):
    if 0<=x<32 and 0<=y<16: f[y,x]=v
def line(f,x0,y0,x1,y1,dash=0,v=True):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(n+1):
        if dash and (i+dash)%3==0: continue
        dot(f,round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n),v)
def step_of(i): return min(599,int(round(i*RATE)))
def at(name,s): return Z[name][s]
def R(v): return int(math.floor(v+.5))

# ---------------------------------------------------------------- title: the name, and a cat that is measured
LOGO={"P":"XXX/X.X/XXX/X../X..","u":".../X.X/X.X/X.X/XXX","r":".../XX./X../X../X..","M":"X...X/XX.XX/X.X.X/X...X/X...X","a":".../XX./.XX/X.X/XXX","k":"X../X.X/XX./XX./X.X"}
def logo(f,x,y):
    for c in "PurMark":
        put(f,x,y,LOGO[c]); x+=len(LOGO[c].split("/")[0])+1
CATFACE=["..X...........X..","..XX.........XX..","..XXX.......XXX..","..XXXXXXXXXXXXX..",
         "..X...........X..","..X.ooo...ooo.X..","..X.oXo...oXo.X..","..X...........X..","XXXXX..XXX..XXXXX","..X.....X.....X..","XXXX..X.X.X..XXXX","..X....X.X....X..","...XXXXXXXXXXX..."]
def title(i):
    t=i*42/256; f=blank()
    logo(f,2,0)
    # the head: ten rows under the name, one row of space above it
    x=10
    put(f,x,6,".X.........X.")
    put(f,x,7,".XX.......XX.")
    # the measuring tape round its head, with its marks moving past
    for k in range(15):
        f[8,9+k]=True
        f[9,9+k]=(k+i//4)%2==0
    put(f,x,10,".X.........X.")
    shut=i in (9,19)
    put(f,x,11,".X.XXX.XXX.X." if not shut else ".X.........X.")
    put(f,x,12,".X..X...X..X." if not shut else ".X.XXX.XXX.X.")
    put(f,x,13,".X....X....X.")
    put(f,x,14,".X..XX.XX..X.")
    put(f,x,15,"..XXXXXXXXX..")
    # whiskers, three on each side
    w=(i//6)%2
    for k,y in enumerate((11,13,15)):
        dy=(k-1)*w
        for d in range(5):
            yy=min(15,y+(dy if d<3 else 0))
            dot(f,4+d,yy); dot(f,27-d,yy)
    return f

# ---------------------------------------------------------------- FLIGHT: a chain of cats, each falling upward out of the mouth of the one below
# heads of five widths. The mouth is the light hole, from which the next one comes
HEAD={3:"X.X/XoX/XXX",
      5:"X...X/XXoXX/XoXoX/.XXX.",
      7:"X.....X/XXoooXX/XooXooX/XXXXXXX/.XXXXX.",
      9:"X.......X/XX.ooo.XX/XXXoooXXX/XooXXXooX/XXXXXXXXX/.XXXXXXX./..XXXXX..",
      11:"X.........X/XX.......XX/XXXXoooXXXX/XXXoooooXXX/XooXXXXXooX/XXoXXXXXoXX/XXXXXXXXXXX/.XXXXXXXXX./..XXXXXXX.."}
def speaker(f,x,y,w,h,beat):
    """a loudspeaker box with a cone that breathes"""
    for j in range(h):
        for k in range(w): dot(f,x+k,y+j,j in (0,h-1) or k in (0,w-1))
    cx,cy=x+w//2,y+h//2
    dot(f,cx,cy)
    if beat and w>=5 and h>=5:
        for d in (-1,1): dot(f,cx+d,cy); dot(f,cx,cy+d)
EYEBOX="XXXXXXXXX/X.......X/X..XXX..X/X.X.X.X.X/X..XXX..X/X.......X/XXXXXXXXX"
def screen_eye(f,x,y,look=0,shut=False):
    put(f,x,y,"XXXXXXXXX/XoooooooX/XoooooooX/XoooooooX/XoooooooX/XoooooooX/XXXXXXXXX")
    if shut: put(f,x+2,y+3,"XXXXX"); return
    put(f,x+2,y+2,".XXX./X...X/.XXX.")
    put(f,x+3+look,y+2,".X./XXX/.X.")
def flight(i):
    s=step_of(i); T=s/60; f=blank()
    beat=(i//3)%2
    ex,ey,_,_=at("0/eye0",s)
    e=R(ex/20)-2; ey=min(5,R((ey-70)/20)-4)
    # strings the eye screen hangs on, and one that hangs in the sky
    line(f,e+3,0,e+3,ey-1)
    line(f,3,0,4,8,dash=1)
    screen_eye(f,e,ey,look=R(math.sin(T*.6)),shut=(i%23)==22)
    # the land of loudspeakers along the bottom
    for k,(x,y,w,h) in enumerate(((0,12,5,4),(4,13,5,3),(23,13,5,3),(27,13,5,3))):
        speaker(f,x,y,w,h,(beat+k)%2)
    cats=[at(f"0/cat{k}",s) for k in range(6)]
    pos=[]
    for x,y,sz,_ in cats:
        w=11 if sz>=80 else 9 if sz>=55 else 7 if sz>=36 else 5 if sz>=21 else 3
        cx,cy=R(x/20),R((y-140)/20)
        if pos:                       # a long neck between two heads: never less than two rows
            px,py,pw,_=pos[-1]
            cy=min(cy,py-len(HEAD[pw].split("/"))//2-2-(len(HEAD[w].split("/"))+1)//2)
        pos.append((cx,cy,w,sz))
    def shown(k): return pos[k][3]>=14 and pos[k][1]>=-2
    for k in range(5):
        if not shown(k+1): break
        x,y,w,_=pos[k]; X,Y,W,_=pos[k+1]
        ya=y-len(HEAD[w].split("/"))//2; yb=Y+len(HEAD[W].split("/"))//2
        for yy in range(yb,ya+1):
            u=(ya-yy)/max(1,ya-yb); xx=R(x+(X-x)*u+math.sin(u*math.pi)*(1.4 if k%2 else -1.4))
            for n in (-2,2): dot(f,xx+n,yy,False)
            dot(f,xx-1,yy); dot(f,xx,yy,False); dot(f,xx+1,yy)
    for k in range(5,-1,-1):
        if not shown(k): continue
        x,y,w,_=pos[k]; art=HEAD[w]; r=art.split("/")
        for j,row in enumerate(r):
            for n,c in enumerate(row):
                if c!=".":
                    for dx in (-1,0,1): dot(f,x-w//2+n+dx,y-len(r)//2+j,False)
        mid(f,x,y,art)
    return f

# ---------------------------------------------------------------- RACE: a road of tongue between teeth, cars driven by smaller cars, a finish line that walks backwards
CAR={9:"..XXXXX../.XooooXX./XXXXXXXXX/XoXXXXXoX/XXXXXXXXX/.XX...XX.",
     7:".XXXXX./.XoooX./XXXXXXX/XoXXXoX/.X...X.",
     5:".XXX./XoooX/XXXXX/.X.X.",
     3:"XXX/X.X",
     2:"XX"}
def car(f,x,bottom,w):
    """a car seen from behind, standing on row bottom; returns its top row"""
    r=CAR[w].split("/"); top=bottom-len(r)+1
    if w>=5:
        for j,row in enumerate(r):
            for n in range(-1,w+1): dot(f,x-w//2+n,top+j,False)
    put(f,x-w//2,top,CAR[w]); return top
def race(i):
    s=step_of(i); T=s/60; f=blank()
    ex,ey,_,_=at("1/eye0",s)
    fx=R(at("1/finish0",s)[0]/20)+1
    e=R(ex/20)-10
    put(f,e,0,"XXXXXXXXX/XoooooooX/XoooooooX/XoooooooX/XXXXXXXXX")
    if (i%31)==29: put(f,e+2,2,"XXXXX")
    else:
        lk=R(math.sin(T*.57)); put(f,e+2+lk,1,".XXX./XXoXX/.XXX.")
    # the finish line: a chequered banner on two legs, walking
    for n in range(0,12):
        for j in range(4): dot(f,fx-6+n,j,(n//2+j//2)%2==0)
    lift=i//4%2
    for side,sx in enumerate((-6,5)):
        line(f,fx+sx,4,fx+sx,6 if side==lift else 7)
    # the road: two edges from the finish to the front, with teeth that come nearer
    for side in (-1,1):
        x0=fx+(5 if side>0 else -6); x1=16+side*15
        for y in range(8,16):
            u=(y-8)/7; x=R(x0+(x1-x0)*u); dot(f,x,y)
        for t in range(3):
            u=((t+(i//2)*.5)%3)/3; u=u*u*.6+u*.4
            y=R(8+u*7); x=R(x0+(x1-x0)*u)+side
            h=1 if u<.3 else 2 if u<.65 else 3
            for k in range(h):
                dot(f,x,y-k); 
                if u>.45: dot(f,x+side,y-k)
    order=sorted(range(6),key=lambda c:at(f"1/car{c}.0",s)[1])
    for c in order:
        x,y,sz,_=at(f"1/car{c}.0",s)
        x=R(x/20); y=max(9,min(15,R((y-100)/20)))
        w=9 if sz>=52 else 7 if sz>=38 else 5 if sz>=22 else 3
        top=car(f,x,y,w)
        # the smaller car on top of it drives it, as long as it stays below the finish line
        if w>=5:
            x2=R(at(f"1/car{c}.1",s)[0]/20); hop=1 if (i//4+c)%4==0 else 0
            sm={9:5,7:5,5:3}[w]
            if top-1-hop-len(CAR[sm].split("/"))>=5:
                top=car(f,x2,top-1-hop,sm)
                if w>=9 and top>=9: car(f,x2,top-1,3)
    return f

# ---------------------------------------------------------------- CROWD: a microphone tells the jokes, the comedian is its stand
MOUTH=[0,0,0,0,0,0,0,0,0,0,120,160,162,144,132,165,174,162,157,129,102,88,58,92,133,137,109,82,87,104,103,83,61,59,81,93,99,108,100,81,75,57,87,132,146,135,121,96,58,52,48,22,2,95,136,141,117,94,82,87,102,107,97,75,60,47,29,5,0,0,136,183,210,234,247,252,253,248,233,207,179,162,134,84,85,73,71,75,75,75,89,105,88,35,5]+[0]*19+[112,131,108,80,80,92,96,84,61,42,91,129,145,132,91,58,49,25,59,83,95,104,103,90,72,46,16,120,163,170,153,135,152,177,172,156,146,121,95,79,51,28,80,129,163,175,168,165,166,151,134,140,139,123,114,115,112,113,113,108,100,90,83,84,87,85,72,42]+[0]*7+[53,82,92,91,102,113,99,77,79,62,23,15]
def mouth_open(s):
    k=s//2
    return MOUTH[k] if k<len(MOUTH) else 0
def crowd(i):
    s=step_of(i); T=s/60; f=blank()
    # the curtains on both sides: heavy cloth, its folds wave
    for y in range(0,12):
        a=1 if ((y+i//6)%6)<3 else 0
        for x in range(6):
            d=x!=2+a and x!=4+a
            if x==5: d=False
            if y==11: d=x%2==0 and x<5
            dot(f,x,y,d); dot(f,31-x,y,d)
    mx=at("2/comedian1.0",s)[0]; bx=at("2/comedian0.0",s)[0]
    m=R(mx/20)
    # the microphone: a ball of wire, its mouth as far open as the sound is loud
    mo=mouth_open(s)
    put(f,m-4,0,"..XXXXX../.X.X.X.X./XXXXXXXXX/.X.....X./..XXXXX..")
    if mo>150: put(f,m-2,3,"XXXXX"); put(f,m-1,4,"XoX")
    elif mo>60: put(f,m-1,3,"XXX")
    else: put(f,m-1,3,"X.X")
    # the comedian, its stand, holding it up: a cat with a tail
    c=R(bx/20)
    dot(f,c,5)
    put(f,c-2,6,"X...X/XXXXX/XoXoX/XXXXX")
    put(f,c-1,10,"X.X")
    dot(f,c+3,10); dot(f,c+4,9); dot(f,c+4,8); dot(f,c+2,10)
    line(f,c-6,11,c+6,11)
    # the laughter walks in from the right: a mouth on two legs
    l=R(at("2/laughter0",s)[0]/20)
    if l<34:
        big=(i//2)%2; y=3+(i//2%2)
        for j in range(-1,10):
            for n in range(-4,5): dot(f,l+n,y+j,False)
        put(f,l-2,y,".XXX./X...X/X.X.X/X...X/.XXX." if big else ".XXX./XXXXX/X...X/XXXXX/.XXX.")
        put(f,l-2,y+5,".X.X./.X.X./XX.XX" if (i//2)%2 else ".X.X./X...X/X...X")
        dot(f,l-3,y+2)
    # the audience, seen from behind: a row of heads with ears
    laugh=(3.2<T<3.9) or T>9.2
    look=T>7.9
    for k in range(5):
        x=1+k*6+(1 if k>2 else 0)
        up=1 if laugh and (i+k)%2 else 0
        put(f,x,13-up,".X.X./.XXX./XXXXX")
        if up: put(f,x,15,"XXXXX")
        if look: put(f,x+1,14-up,"oXo")
    if look:
        # eyes in the dark between the curtain and the stage
        for x,y in ((7,8),(10,6),(22,6),(25,9),(8,3),(24,3)):
            if (i+x)%11: dot(f,x,y); 
    return f

# ---------------------------------------------------------------- BATTLE: a band plays its own funeral; seven kittens hang on the strings of a giant guitar
KIT="X.X/XXX/.X."
def battle(i):
    s=step_of(i); T=s/60; f=blank()
    sway=R(math.sin(T*.08)*1.4)          # the camera goes to and fro
    g=16+sway
    # the frame of lamps above
    for x in range(32): dot(f,x,0,(x-sway)%4!=1 or (i//6+x//4)%2==0)
    # the walls of loudspeakers
    beat=(i//6)%2
    for side in (0,1):
        x=(0 if side==0 else 30)+sway
        for k,y in enumerate((2,6,10,14)):
            put(f,x,y,"XX/XX/XX" if (beat+k)%2 else "XX/X./XX")
            if side and (beat+k)%2==0: put(f,x,y+1,".X")
    # four screens, a tired eye in each
    for k,x in enumerate((-12,-7,4,9)):
        put(f,g+x,2,"XXXX/XooX/XXXX")
        if (i+k*7)%29!=28: dot(f,g+x+1+(1 if math.sin(T*.6+k*.1)>0 else 0),3)
    # the giant guitar in the middle: head, neck with strings, body
    put(f,g-2,1,".XXX./XXXXX/.XXX.")
    for y in range(4,11): dot(f,g-1,y); dot(f,g+1,y)
    for y in range(4,11,2): dot(f,g,y)
    put(f,g-3,11,"XX...XX/XXX.XXX/XXXXXXX/.XXXXX./..XXX..")
    # fire at its foot
    for n in (-4,4):
        for k in range(1+((n>0)+i//2)%2): dot(f,g+n,15-k)
    # seven kittens hang on the strings
    for k,dx in enumerate((-11,-7,-3,0,3,7,11)):
        y=at(f"3/kitten{k}",s)[1]
        bob=max(0,min(1,R((y-[225,190,215,160,230,205,235][k])/50)))
        xx=g+dx
        yy=5 if k==3 else (7,6,7,0,7,6,7)[k]-bob
        for j in range(-1,4):
            for n in range(-2,3):
                if k==3 or abs(n)<2: dot(f,xx+n,yy+j,False)
        if k!=3: dot(f,xx,5) if yy>6 else None
        put(f,xx-1,yy,"X.X/XXX/XXX" if (i//3+k)%9 else "X.X/XXX/X.X")
    # the band: four players banging their heads, the outer two with a guitar held across
    for k,x in enumerate((3,8,20,25)):
        x+=sway
        bang=1 if (i//2+k)%2 else 0
        for j in range(10,16):
            for n in range(-1,5): dot(f,x+n,j,False)
        if bang: put(f,x,12,".XX./XXXX/.XX./X..X")
        else: put(f,x,11,".XX./.XX./XXXX/.XX./X..X")
        if k==0: line(f,x-1,15,x+4,12)
        if k==3: line(f,x+4,15,x-1,12)
    return f

SCENES=[flight,race,crowd,battle]
def scene(k,i): return SCENES[k](min(i,61))
def frames(): return [title(i) for i in range(TITLE)],[[scene(k,i) for i in range(PICS)] for k in range(4)]
def save(path,fr,cols=8,big=8):
    from PIL import Image,ImageDraw
    rows=(len(fr)+cols-1)//cols
    im=Image.new("RGB",(cols*(32*big+10),rows*(16*big+10)),(200,60,60))
    for n,f in enumerate(fr):
        a=np.where(f,0,235).astype(np.uint8)
        im.paste(Image.fromarray(a).resize((32*big,16*big),Image.NEAREST),((n%cols)*(32*big+10),(n//cols)*(16*big+10)))
    im.save(path)
if __name__=="__main__":
    t,S=frames()
    save("/tmp/title.png",t[::3],4)
    for k in range(4): save(f"/tmp/s{k}.png",S[k][::4],4)
