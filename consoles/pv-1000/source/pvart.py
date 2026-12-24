# pvart.py : the pictures of the PV-1000. Its chip shows 8 by 8 squares out of the cartridge and nothing else, no moving things and no fine scrolling.
# So the program puts together a coarse picture of 56 by 46 points in six colours; a square shows two by two of them. 256 squares are there for a scene: all pairs
# of colours in all 14 shapes, and the letters. k black, c blue, g green, w white, r red, y yellow
from art import *
K=".kcgwry"
RGB=[None,(0,0,0),(0,0,255),(0,255,0),(255,255,255),(255,0,0),(255,255,0)]
CODE=[0,0,6,2,7,1,3] # the chip's numbers for them
SHIP=["...ww...","...ww...","..wrrw..","..wccw..",".wwwwww.","wwrwwrww","wk.ww.kw"]
SHIPL=["....ww..","....ww..","...wrw..","..wccw..",".wwwww..","wwrwww..","kk.wwww."]
SHIPM=[".....w..","....ww..","...wrw..","..wcww..",".wwww...","rwwww...",".kwrr..."]
flip=lambda a:[r[::-1] for r in a]
FOE=[["ww..","wrrk",".ww."],["w..ww.","wwrrrk","..www."],["w...ww..","ww.rrrk.","wwwwwwww","..rww..."]]
UFO=[[".yy.","rrrr"],["..yy..","ryryry",".rrrr."],["...yy...","..yccy..","rrrrrrrr",".ryyyyr."]]
CAR=[".yyyyyy.",".ycccc y.".replace(" ",""),"yykkkkyy","yyyyyyyy","rryyyyrr","yykkkkyy","kk....kk"]
TREE=["..kkkk..",".kygggk.","kgggyggk","kyggggyk",".kgyggk.","..kkkk..","...rr..."]
ROBOT=["..wwww..",".wrkkrw.",".wwwwww.","w.yyyy.w","wwyrryww","..yyyy..",".ww..ww.",".ww..ww."]
CRIT=[[".rr.","rwkr","rrrr",".r.r"],[".rr.","rwkr","rrrr","r..r"],[".rr.","rwkr","rrrr","r.r."],[".yy.","ykky","yyyy","y..y"]]
CRYS=[[".y.","ywy",".y."],[".y.",".w.",".y."],[".w.",".y.",".w."],[".y.",".w.",".y."]]
def shrink(a,w,h): return ["".join(a[int((y+.5)*len(a)/h)][int((x+.5)*len(a[0])/w)] for x in range(w)) for y in range(h)]
SZ=[(8,7),(6,5),(4,4),(3,3),(2,2),(1,1)]
def six(a): return [a if (w,h)==(len(a[0]),len(a)) else shrink(a,w,h) for w,h in SZ]
CAR3=["yccy","yyyy","rkkr"]; CARS=six(CAR); CARS[2]=CAR3; CARS[1]=[".cccc.","yyyyyy","rykkyr","kk..kk"]; CARS[3]=["ccc","ryr"]; CARS[4]=["cc","yy"]; CARS[5]=["y"]
TREES=six(TREE); TREES[1]=[".kkkk.","kgygyk","kygggk",".kkkk.","..rr.."]; TREES[2]=[".kk.","kygk","kggk",".rr."]; TREES[3]=[".k.","kyk",".r."]; TREES[4]=["kk","ky"]; TREES[5]=["k"]
ROBS=six(ROBOT); ROBS[0]=ROBOT; ROBS[1]=[".wwww.","wrkkrw","w.yy.w","wwrrww",".w..w.",".w..w."]; ROBS[2]=["wrrw","wyyw",".yy.",".ww."]; ROBS[3]=["wrw","wyw","w.w"]; ROBS[4]=["rr","ww"]; ROBS[5]=["r"]
OBS=[[("SHIP",[SHIPL,SHIPM,SHIP,flip(SHIPM),flip(SHIPL)]),("FOE",FOE),("UFO",UFO),("FLAKE",[["w"]])],[("CAR",CARS),("TREE",TREES)],[("CRIT",CRIT),("CRYS",CRYS)],[("ROBOT",ROBS),("SPARK",[["yr","ry"]])]]
def field(h,c): return [[c]*64 for _ in range(h)]
def cloud(p,x,y,w,c):
    for k,(a,b) in enumerate(((w//4,w*3//4),(w//8,w*7//8),(0,w))):
        for i in range(a,b): p[y+k][(x+i)%64]=c
def hills(p,base,height,c,R,n):
    v=[0]*64
    for _ in range(n):
        m,r,t=R.randrange(64),R.randint(5,12),R.uniform(.5,1)*height
        for x in range(64): d=min((x-m)%64,(m-x)%64); v[x]=max(v[x],t*(1-(d/r)**1.4) if d<r else 0)
    for x in range(64):
        for y in range(max(0,base-round(v[x])),base): p[y][x]=c
def pictures(LAND,H,Bs,floors):
    R=random.Random(4); k,c,g,w,r,y=range(1,7); L=LAND//4
    A=field(L,c)
    for q in ((3,3,12),(26,7,9),(44,2,14),(15,12,16),(50,11,11)): cloud(A,*q,w)
    hills(A,L,5,w,R,6); hills(A,L,3,g,R,7)
    B=field(L,c)
    for q in ((4,2,10),(40,5,13)): cloud(B,*q,w)
    for j in range(7): # the sun
        for i in range(8):
            if (i-3.5)**2+(j-3)**2<13: B[5+j][24+i]=y
    hills(B,L,8,r,R,4); hills(B,L,4,g,R,7)
    for x in range(64): # a town in front of the hills
        if x%16<9: h=R.choice((2,3,4,5)) if x%2==0 else h; [B[L-1-i].__setitem__(x,w if i&1 and x&7==1 else k) for i in range(h)]
    C=field((H-8)//4,k); f=[v//4 for v in floors]
    for _ in range(22): C[R.randrange(12)][R.randrange(64)]=w
    for j in range(6):
        for i in range(6):
            if (i-2.5)**2+(j-2.5)**2<8: C[2+j][40+i]=y
    b1,b2,b3=(v//4 for v in Bs); hills(C,b1,8,c,R,5)
    for yy in range(b1,b2):
        for x in range(64): C[yy][x]=c
    hills(C,b2,7,g,R,9)
    for yy in range(b2,b3):
        for x in range(64): C[yy][x]=g if (x+yy//3)%9 else k
    for v in f:
        for x in range(64): C[v][x]=r; C[v+1][x]=y if x&4 else r
    for yy in range(b3,len(C)):
        for x in range(64): C[yy][x]=w if yy==b3 or (x+yy*5)%16<3 else c
    return A,B,C
BOX=dict(SHIP=(32,),FOE=(8,16,24),UFO=(8,16,24),FLAKE=(8,),CRIT=(16,),CRYS=(8,),SPARK=(8,)); ONE=("SHIP","FLAKE","CRIT","CRYS","SPARK"); LOW=("CAR","TREE","ROBOT","CRIT")
def scenes(g):
    g["SIZEPX_"]=[box(q) for q in SIZES]
    H,LAND,arr,define=(g[k] for k in ("H","LAND","arr","define")); Bs=g["Bs"]
    # squares
    F=[glyph(chr(c)) for c in range(32,96)]; used=[c for c in " ABCDEFGHIKLMNOPRSTUVWY0123456789,.=%!-"]
    pats=[(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1),(1,1,0,0),(1,0,1,0),(1,0,0,1)]
    T=[(1,1,1,1),None]+[(c,)*4 for c in range(2,7)]
    for a in range(1,7):
        for b in range(a+1,7):
            for p in pats: T.append(tuple(b if v else a for v in p)); T.append(tuple(a if v else b for v in p))
    T=list(dict.fromkeys(T)); T.remove(None); T.insert(1,(1,1,1,1)); first=len(T); print("squares",first,"letters",len(used)); assert first+len(used)<=256
    num={t:i for i,t in reversed(list(enumerate(T))) if i!=1}
    M=bytearray(0x4000); R=RGB
    def tile(n,px):
        for p in range(3):
            for y in range(8): M[n*32+8+p*8+y]=sum(((CODE[px[y*8+x]]>>p)&1)<<(7-x) for x in range(8))
    for i,t in enumerate(T):
        if i!=1: tile(i,[t[(y//4)*2+x//4] for y in range(8) for x in range(8)])
    for i,c in enumerate(used): tile(first+i,[4 if v else 1 for v in glyph(c)])
    D=lambda a,c:sum((x-y)**2 for x,y in zip(R[a],R[c]))
    # the number of the square for any four points lies in the 8 bytes of each square that the chip does not use, and in the same places of the 8 KB after them
    for c0 in range(1,7):
        for c1 in range(1,7):
            for c2 in range(1,7):
                for c3 in range(1,7):
                    q=(c0,c1,c2,c3)
                    if q in num: n=num[q]
                    else:
                        s=sorted(set(q)); best=min(((sum(min(D(v,a),D(v,b)) for v in q),a,b) for a in s for b in s if a<b)); _,a,b=best; n=num[tuple(a if D(v,a)<=D(v,b) else b for v in q)]
                    A=(c0<<3|c1)<<8|c2<<5|c3; M[A]=n
    arr("LET","u8",[first+used.index(chr(c)) if chr(c) in used else first for c in range(32,96)]); 
    f5=[sum(glyph(chr(32+i))[y*8+x]<<(7-x) for x in range(8)) for i in range(64) for y in range(8)]
    big="PV-1000BENCHMARK"; ch=sorted(set(big)); 
    from importlib import import_module
    src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"letters.py")).read(); L={}; exec(src[src.index("L={"):src.index("def rows")],L); L=L["L"]
    arr("BIGF","u8",[int(v,16)<<3 for c in ch for v in L[c].split()]); define("BIGC",'"'+"".join(ch)+'"')
    room=[]
    # pictures behind: 64 points round
    for n,P in enumerate(pictures(LAND,H,Bs,g["floors"])):
        at=len(room)
        for r in P: # a row is runs of one colour, 64 points round: length less one times 8 and the colour. Each row lies in the 24 free bytes after 8 of those numbers
            q=[]; x=0
            while x<64:
                k=x
                while k<64 and r[k]==r[x] and k-x<32: k+=1
                q.append((k-x-1)<<3|r[x]); x=k
            assert len(q)<24,(n,len(q)); room.append(q+[0])
        define(f"PIC{n}",f"0x{0x2008+at*32:X}")
    # things
    at=[]; data=[]; mir=[]; n_=0; idx=[]; 
    for n in range(4):
        for nm,Ls in OBS[n]:
            define(nm,len(idx))
            for ai,a in enumerate(Ls):
                bx_=(BOX.get(nm) or g["SIZEPX_"])[ai if nm not in ONE else 0]//4; w=len(a[0]); assert all(len(r)==w for r in a),(nm,a); 
                for m in ((0,1) if nm in("FOE","CRIT") else (0,)):
                    q=flip(a) if m else a; o=len(data); data.append([w,len(a),(bx_-w+1)//2,(bx_-len(a)) if nm in LOW else (bx_-len(a))//2]+[K.index(c) for r in q for c in r])
                    if m: mir.append(o)
                    else: idx.append(o); 
                if nm not in("FOE","CRIT"): mir.append(o)
    ad=[]; rest=[]; pos=[]
    for v in data:
        if len(v)<=24: pos.append(f"(const u8*)0x{0x2008+len(room)*32:X}"); room.append(v)
        else: pos.append(f"objl+{len(rest)}"); rest+=v
    arr("objl","u8",[v&255 for v in rest]); arr("objo","u8* const",[pos[i] for i in idx]); arr("objm","u8* const",[pos[i] for i in mir])
    print("places of 24 bytes",len(room)); assert len(room)<=256
    for i,q in enumerate(room): M[0x2008+i*32:0x2008+i*32+len(q)]=bytes(v&255 for v in q)
    g["DATA"].extend(M)
    # the land: how far apart its upright lines are, and the road's half width, in points
    LH=g["LH"]; wide=g["wide"]; arr("LSP","u8",[max(3,round(3+l*13/(LH//4))) for l in range(LH//4)]); arr("RWI","u8",[max(1,round(wide(l*4+2)/4)) for l in range(LH//4)])
