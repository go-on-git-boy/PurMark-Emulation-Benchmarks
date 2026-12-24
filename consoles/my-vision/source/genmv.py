# gensg.py : makes assets.h and data.bin for the My Vision out of art.py. Its screen has two colours in 8 points side by side, things in front have one
import math,sys
from art import *
from systems import SMS
W,H,LAND,LH=256,192,96,88; Bs=SMS["bands"]; floors=SMS["floors"]; AT=int(sys.argv[1],0)
O=["/* made by gensg.py */"]+[f"#define {k} {v}" for k,v in (("W",W),("H",H),("LAND",LAND),("LH",LH))]; DATA=bytearray()
def arr(n,t,v): v=list(v); O.append(f"static const {t} {n}[{len(v)}]={{{','.join(map(str,v))}}};")
def define(n,v): O.append(f"#define {n} {v}")
def pack(b): # a byte of 8 signs, then for each either one byte or two: how far back (up to 1023), how many (3 to 66)
    b=bytes(b)+bytes(-len(b)%32); o=bytearray(); i=0; at={}
    while i<len(b):
        f=0; q=bytearray()
        for k in range(8):
            if i>=len(b): break
            n=0; far_=0
            for j in reversed(at.get(b[i:i+3],[])):
                if i-j>1023: break
                m=3
                while m<66 and i+m<len(b) and b[j+m]==b[i+m]: m+=1
                if m>n: n=m; far_=i-j
            if n>=3: f|=1<<k; q+=bytes(((far_>>8)|(n-3)<<2,far_&255))
            else: n=1; q.append(b[i])
            for z in range(i,i+n): at.setdefault(b[z:z+3],[]).append(z)
            i+=n
        o.append(f); o+=q
    return bytes(o)
def data(n,b): define(n,f"0x{AT+len(DATA):04X}u,{(len(b)+31)//32}"); DATA.extend(pack(b))
TMS=[(0,0,0),(0,0,0),(33,200,66),(94,220,120),(84,85,237),(125,118,252),(212,82,77),(66,235,245),(252,85,84),(255,121,120),(212,193,84),(230,206,128),(33,176,59),(201,91,186),(204,204,204),(255,255,255)]
dist=lambda a,b:sum((p-q)**2 for p,q in zip(a,b)); near=lambda c,L:min(range(len(L)),key=lambda k:dist(L[k],c))
MAPC=[{0:5,5:10,6:4,7:5,8:7,9:1,10:14,11:4,12:15,14:1,15:15},{0:9,5:10,6:9,7:11,8:15,9:6,10:13,11:6,14:1,15:15},{0:1,1:4,2:4,3:5,4:7,5:4,6:5,7:12,8:2,9:3,10:6,11:10,12:10,14:1,15:15},{0:1,1:6,2:10,3:10,4:11,5:8,6:6,7:9,8:12,9:12,10:2,11:4,12:5,13:4,14:1,15:15}]
wide=lambda l:2+l*W*.42/LH; PICT,far=backs(W,H,LAND,LH,Bs,floors,wide,128,.35); O.append(f"#define FARL {far}")
def two(t,m): # a square: 8 bytes of dots, 8 bytes of colours
    P=[];C=[]
    for y in range(8):
        r=[m[c] for c in t[y*8:y*8+8]]; u=sorted(set(r),key=lambda c:(-r.count(c),c)); a=u[0]; b=u[1] if len(u)>1 else a; bits=0
        for x,c in enumerate(r):
            if c not in (a,b): c=min((a,b),key=lambda q:dist(TMS[q],TMS[c]))
            if c==b and b!=a: bits|=128>>x
        if b<a and b!=a: a,b=b,a; bits^=255 # the same way round everywhere
        P.append(bits); C.append(b<<4|a)
    return bytes(P),bytes(C)
def stat(name): return [[0]*64,[14]*64]+[[15 if v else 14 for v in glyph(c)] for c in name.ljust(6)]+[[14 if y in (0,7) else 15 if x<n or y in (1,6) else 14 for y in range(8) for x in range(8)] for n in range(9)]
def cut(im,rows): px=list(dots(im)); return [[[px[(r*8+j)*256+x*8+i] for j in range(8) for i in range(8)] for x in range(32)] for r in rows]
obs=objects(); objo=[];objl=[];objm=[]; n_id=0
COLR=dict(SHIP=15,FOE=9,UFO=7,FLAKE=15,CAR=8,TREE=12,CRIT=11,CRYS=7,ROBOT=14,SPARK=10)
def things(n):
    global n_id; cells=[]; idx={}
    for nm,L in obs[n]:
        define(nm,n_id)
        for im in L:
            w,h=im.size; px=list(dots(im)); W2=-(-w//16)*16; H2=-(-h//16)*16; g=[[0]*W2 for _ in range(H2)]
            dark=60 if nm not in("SHIP","TREE") else 30
            for y in range(h):
                for x in range(w): p=px[y*w+x]; g[H2-h+y][x]=int(p[3]>127 and (w<=8 or sum(p[:3])/3>dark))
            for mir in (0,1):
                if mir and nm not in("FOE","CRIT"): objm.append(objo[-1]); continue
                q=[r[::-1] for r in g] if mir else g; o=[]
                for y in range(0,H2,16):
                    for x in range(0,W2,16):
                        c=bytes(sum(q[y+j][x+k+i]<<(7-i) for i in range(8)) for k in (0,8) for j in range(16))
                        if any(c):
                            if c not in idx: idx[c]=len(cells); cells.append(c)
                            o.append((x-(W2-w if mir else 0),y-(H2-h),idx[c]))
                (objm if mir else objo).append(len(objl)); objl.extend([len(o),COLR[nm],0]+[v&255 for c in o for v in c])
            n_id+=1
    assert len(cells)<=64; data(f"FG{n}",b"".join(cells)); print("things",len(cells))
def put3(n,sets): # three lists of squares, one for each third of the screen
    for k,T in enumerate(sets): assert len(T)<=256,(n,k,len(T)); data(f"P{n}_{k}",b"".join(t[0] for t in T)); data(f"C{n}_{k}",b"".join(t[1] for t in T)); print(SCENES[n],k,len(T))
for n in range(4):
    m=dict(MAPC[n]); 
    for k in range(16): m.setdefault(k,{1:2,2:12,3:12,4:12}.get(k,1))
    st=[two(t,m) for t in stat(SCENES[n])]
    if n==3: put3(n,[st+[two([c for c in t],m) for t in walltiles()]]); define("WALLBASE",len(st)); things(n); continue
    sets=[list(st) for _ in range(3)]; ids=[{} for _ in range(3)]; names=[]
    def add(k,t):
        if t not in ids[k]: ids[k][t]=len(sets[k]); sets[k].append(t)
        return ids[k][t]
    top=LAND//8 if n<2 else 23
    for r,row in enumerate(cut(PICT[n],range(top))): names+=[add(r//8,two(t,m)) for t in row]
    if n<2: # the land: dots only; its colours change with the stripes. Every row's squares stand together, first those of ground and road, then those with the white line
        states=1 if n==0 else 3; runs=[]; nm=[]
        for s in range(states):
            rx=[0]*LH
            if n==1:
                q=128*256.; v=0
                for l in range(LH-1,-1,-1): rx[l]=q/256; q+=v/16; v+=(s-1)*64
            for r in range(LH//8):
                k=(LAND//8+r)//8; A={};B={}; row=[]
                for x in range(32):
                    p=[]; kind=0
                    for j in range(8):
                        l=r*8+j; bits=0
                        for i in range(8):
                            X=x*8+i
                            if n==0: c=PICT[0].getpixel((X,LAND+l)); v=c in(2,3,4)
                            else: u=abs(X+.5-rx[l]); v=u<wide(l)
                            bits|=int(v)<<(7-i)
                        p.append(bits)
                    if n==1:
                        d=[]
                        for j in range(8): l=r*8+j; d.append(sum((abs(x*8+i+.5-rx[l])<max(.6,wide(l)/22) and l>=far)<<(7-i) for i in range(8)))
                        if any(d) and all(v==255 for v in p): kind=1; p=d
                    row.append((kind,bytes(p)))
                for kd,p in row: (B if kd else A).setdefault(p,0)
                base=len(sets[k])
                for i,p in enumerate(A): A[p]=base+i; sets[k].append((p,bytes(8)))
                for i,p in enumerate(B): B[p]=base+len(A)+i; sets[k].append((p,bytes(8)))
                runs+=[base,len(A),len(B)]; nm+=[(B if kd else A)[p] for kd,p in row]
        arr(f"runs{n}","u8",runs); [data(f"LANDN{n}"+(f"_{k}" if n else ""),bytes(nm[k*LH*4:k*LH*4+LH*4])) for k in range(states)]
    if n==2: # the water: its squares get new colours too
        pass
    data(f"NAMES{n}",bytes(names)); put3(n,sets); things(n)
arr("objl","u8",objl); arr("objo","u16",objo); arr("objm","u16",objm)
m={0:1,1:15,2:11}; FT=[glyph(chr(32+i)) for i in range(64)]; P=FT+[[0]*32+f[:32] for f in FT]+[f[32:]+[0]*32 for f in FT]; LT=[]; lines=("MY VISION","BENCHMARK")
for l in lines:
    for c in l:
        if c!=" " and c not in LT: LT.append(c)
for c in LT: f=glyph(c); g=[f[y//2*8+x//2]*(1 if y<7 else 2) for y in range(16) for x in range(16)]; P+=[[g[(y+j)*16+x+i] for j in range(8) for i in range(8)] for y in (0,8) for x in (0,8)]
define("LARGE_T",192); define("SYSNAME",'"MY VISION"'); m[2]=10
define("BIG_TITLE"," ".join(f"{{ static const u8 t[]={{{','.join(str(255 if c==' ' else LT.index(c)+1) for c in l)},0}}; big({(20-2*len(l))//2},{y},t); }}" for l,y in zip(lines,(1,3))))
T=[two(t,m) for t in P]; assert len(T)<=256; data("PAGEP",b"".join(t[0] for t in T)); data("PAGEC",b"".join(t[1] for t in T))
import re as _r; g=open("gen.py").read(); S=dict(SMS,freq=lambda f:10738635/6/16/f,freqmax=4095); arr("sine","s8",[round(127*math.sin(i*math.tau/256)) for i in range(256)]); u=lambda v:int(v)&255; EN=None
exec(g[g.index("Z=lines_of(LAND,LH,H); arr"):g.index("open(\"assets.h\"")])
open("assets.h","w").write("\n".join(O)+"\n"); open("data.bin","wb").write(DATA); print("data",len(DATA),hex(AT+len(DATA))); assert AT+len(DATA)<=0x6000
