# rgbart.py : the pictures for consoles whose program paints 320 by 240 points of 16 bits by itself (fb/fb.h).
# Behind: whole pictures, drawn twice as large and made smaller, twice as wide as the screen so that a line can begin anywhere; every line also starts one point later, so whole words can be copied.
# In front: rows of runs (how many points to leave out, how many to paint, their colours)
from art import *
import struct
from letters import L as LETTERS
def scenes(g):
    S=g["S"]; H,LAND,LH,arr,define,D=(g[k] for k in ("H","LAND","LH","arr","define","DATA")); X=320; V=H-8; Bs=g["Bs"]; big=S.get("big"); fmt=">H" if big else "<H"; ORDER=(0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5); bits=S.get("bits",565)
    def col(c,x=0,y=0): # dots between two shades, so that slopes stay even
        t=(ORDER[(y&3)*4+(x&3)]+.5)/16; q=lambda v,n:min(n,int(max(0,v)*n/255+t))
        if bits=="ycc": r,g,b=(max(0,min(255,v)) for v in c); Y=16+.257*r+.504*g+.098*b; return q(Y,63)<<10|q(128+.439*r-.368*g-.071*b,31)<<5|q(128-.148*r-.291*g+.439*b,31)
        return q(c[0],31)<<11|q(c[1],63)<<5|q(c[2],31) if bits==565 else q(c[0],31)<<10|q(c[1],31)<<5|q(c[2],31)|0x8000
    flat=lambda c:col(c,1,1)
    mix=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*t for i in range(3))
    def put(name,b): D.extend(bytes(-len(D)%4)); define(name,len(D)); D.extend(b)
    P,far=backs(X*2,H*2,LAND*2,LH*2,[b*2 for b in Bs],[f*2+1 for f in g["floors"]],lambda l:2+l*X*2*.42/(LH*2),X*2,1)
    for n in range(3):
        px=list(dots(P[n])); base={k:rgb(v) for k,v in COL[n][0].items()}; alt=dict(base); base.setdefault(13,(0,0,0)); alt.setdefault(13,(0,0,0))
        if COL[n][1]: alt.update({i+1:rgb(c) for i,c in enumerate(COL[n][1])})
        hz=((206,226,248),(255,226,180),(24,28,70))[n]; b=bytearray()
        def line(y,cols):
            t=(y/LAND)**2.4*.55 if n<2 and y<LAND else max(0,.62*(1-(y-LAND)/LH*2.1)) if n<2 else .45*(1-y/Bs[0]) if y<Bs[0] else 0; r=[]
            for x in range(X): q=[cols[px[(y*2+j)*X*2+x*2+i]] for j in (0,1) for i in (0,1)]; r.append(col(mix(tuple(sum(c[k] for c in q)/4 for k in range(3)),hz,t),x,y))
            return r
        for r in [line(y,base) for y in range(V)]+([line(y,alt) for y in range(LAND,V)] if n<2 else []):
            r=r*3
            for s in (0,1): b+=struct.pack(fmt[0]+"640H",*r[s:s+640])
        put(f"BACK{n}",b)
    # walls: three kinds, five shades, three sizes; a column of the picture is a row here
    R=random.Random(4); T=[]
    for k in range(3):
        bh,bw=((16,16),(32,32),(16,32))[k]; tone={}; t=[[0]*64 for _ in range(64)]
        for y in range(64):
            for x in range(64):
                row=y//bh; q=(x+(row%2)*bw//2)%64; c=q//bw; yy=y%bh; xx=q%bw; v=9+tone.setdefault((row,c),R.randrange(-2,3))+R.choice((-1,0,0,0,1))
                if yy<2: v+=3
                if xx<2: v+=2
                if yy>=bh-2 or xx>=bw-2: v=3
                if k==2 and 16<=y<48 and 16<=x<48: v=2 if y in (16,47) or x in (16,47) else 15 if y//4%2 and R.random()<.45 else 5
                t[y][x]=min(15,max(1,v))
        T.append(t)
    b=bytearray(); PAIR=(((224,112,84),(34,12,14)),((112,190,120),(12,28,20)),((124,156,224),(14,18,42)))
    for k,(hi,lo) in enumerate(PAIR):
        for dark in range(5):
            for size in (1,2,4):
                for x in range(64):
                    for y in range(64):
                        q=[T[k][(y//size*size+j)%64][(x//size*size+i)%64] for j in range(size) for i in range(size)]; v=max(0,sum(q)/len(q)-dark*2.2)/15; b+=struct.pack(fmt,flat(mix(lo,hi,v)))
    put("WALLTEX",b); b=bytearray(); M=V//2
    for y in range(V): # ceiling and floor: a line is four points again and again
        d=abs(y+.5-M)/M; c=mix((14,16,34),(66,82,140),d) if y<M else mix((16,14,12),(150,124,92),d); b+=struct.pack(fmt[0]+"4H",*(col(c,x,y) for x in range(4)))
    put("ROOM",b)
    # things
    objs=[]; nid=0; at=[]; info=[]; body=bytearray()
    def add(im):
        w,h=im.size; px=list(dots(im)); o=[w,h]
        if S.get("key"): # a plain picture with one colour that stands for nothing
            body.extend(bytes(-len(body)%4)); i=len(body); q=[S["key"] if c[3]<128 else col(c[:3],k%w,k//w) for k,c in enumerate(px)]; assert all(v!=S["key"] or px[k][3]<128 for k,v in enumerate(q)); body.extend(struct.pack(fmt[0]+f"{len(q)}H",*q)); return i
        for y in range(h):
            r=[]; x=0; last=0
            while x<w:
                if px[y*w+x][3]<128: x+=1; continue
                e=x
                while e<w and px[y*w+e][3]>=128: e+=1
                r.append([x-last,e-x]+[col(px[y*w+i][:3],i,y) for i in range(x,e)]); last=e; x=e
            o.append(len(r)); [o.extend(q) for q in r]
        body.extend(bytes(-len(body)%4)); i=len(body); body.extend(struct.pack(fmt[0]+f"{len(o)}H",*o)); return i
    for n in range(4):
        for nm,L in g["OB"][n]:
            define(nm,nid); kinds=[(SIZES[k],None) for k in range(6)] if len(L)==len(SIZES) else [(s,None) for s in (8,16,24)] if nm in ("FOE","UFO") else [(dict(SHIP=32,FLAKE=5,CRIT=16,CRYS=11,SPARK=7)[nm],k) for k in range(len(L))]
            f=dict(SHIP=lambda k:ship((24,12,0,-12,-24)[k]),FOE=lambda k:foe(),UFO=lambda k:ufo(),FLAKE=lambda k:flake(),CAR=lambda k:car(),TREE=lambda k:tree(),CRIT=critter,CRYS=crystal,ROBOT=lambda k:robot(),SPARK=lambda k:spark())[nm]
            for size,k in kinds:
                p=round(size*1.25)+(nm=="CRIT")*4; im=f(k or 0); im=im.resize((p,p),Image.BOX); bx=box(size) if nm!="CRYS" else 8; a=add(im); m=add(im.transpose(Image.FLIP_LEFT_RIGHT)) if nm in ("FOE","UFO","CRIT") else a
                info+=[a,m,p,bx//2,12 if nm=="CRYS" else bx]; nid+=1
    put("THINGS",body); arr("thing_","u32",info)
    arr("LET","u8",[int(v,16) for i in range(64) for v in LETTERS[chr(32+i)].split()]); define("PAGE_TOP",f"{16 if False else 0}")
    b=bytearray() # the page behind the letters
    for y in range(H):
        for x in range(X): b+=struct.pack(fmt,col(mix((14,22,54),(6,8,20),y/H) if (y//2+x//2)%16 else (24,36,76),x,y))
    put("PAPER",b)
