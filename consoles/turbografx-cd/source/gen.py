# gen.py SYSTEM : makes assets.h, tables.h and data.bin for one console out of art.py
import sys,math,random
from art import *
from systems import SYS
S=SYS[sys.argv[1]]; W,H,LAND,LH=S["W"],S["H"],S["LAND"],S["LH"]; EN=S["enc"]
O=["/* made by gen.py */"]+[f"#define {k} {S[k]}" for k in ("W","H","LAND","LH")]; DATA=bytearray(); BANK=S.get("bank")
def arr(n,t,v,st="static "): v=list(v); O.append(f"{st}const {t} {n}[{len(v)}]={{{','.join(map(str,v))}}};")
def define(n,v): O.append(f"#define {n} {v}")
def data(name,b):
    b=bytes(b)
    if BANK:
        room=BANK-len(DATA)%BANK
        if len(b)>room: DATA.extend(bytes(room))
        define(name,f"{len(DATA)//BANK},{len(DATA)%BANK},{len(b)}")
    else: DATA.extend(bytes(-len(DATA)%S.get('align',2))); define(name,f"0,{len(DATA)}ul,{len(b)}")
    DATA.extend(b)
lum=lambda c:(c[0]*3+c[1]*6+c[2])/10
near=lambda c,L:min(range(len(L)),key=lambda k:sum((a-b)**2 for a,b in zip(L[k],c)))
# ---- squares behind. NC colours in a list, NP lists. A square takes the list that holds all its colours
NC,NP,FLIP=S["bgcol"],S["bgpal"],S["flip"]; RES=S.get("respal",0)
class Back:
    def __init__(s,cols,first=None): s.cols={k:rgb(v) for k,v in cols[0].items()}; s.alt=cols[1]; s.lev(); s.T=[]; s.M={}; s.P=[]; s.usedB=False; s.same=s.alike()
    def lev(s): # a console with four levels: chosen by hand for each scene
        if not S.get("levels"): return
        g=lambda c:"%02x"%(int(c)*56+28)*3; a,*b=S["levels"][COL.index(next(c for c in COL if c[0].keys()==s.cols.keys() and rgb(c[0][0])==s.cols[0]))]
        s.cols={k:rgb(g(a[k])) for k in s.cols}; s.alt=[g(c) for c in b[0]] if s.alt else None
    def alike(s): # greys: colours that look alike are one
        seen={}; return {k:seen.setdefault(S["greys"](v),k) for k,v in s.cols.items() if not(s.alt and 1<=k<=4)} if S.get("greys") else {}
    def lists(s,need): # few colours in a list: put the sets together
        need=sorted({frozenset(n) for n in need},key=lambda n:-len(n)); P=[]
        for n in need:
            c=[p for p in P if len(p|n)<=NC-1]
            if any(n<=p for p in P): continue
            if c: q=max(c,key=lambda p:len(p&n)); q|=n
            else: P.append(set(n))
        while (S.get("greys") or S.get("fewer")) and len(P)>NP//(2 if s.alt else 1): # still too many: leave out the list used least, its squares take the nearest colours
            P.sort(key=lambda p:(999 if {14,15}<=p else 0)+sum(1 for t in s.all if set(t)-{0}<=p)); P.pop(0)
        assert len(P)<=NP//(2 if s.alt else 1),(len(P),"lists of colours")
        s.P=[sorted(p) for p in P]
    def fit(s,t): # not more colours in a square than a list has
        t=[s.same.get(c,c) for c in t]
        u=sorted(set(t)-{0},key=lambda c:-t.count(c))
        if len(u)>NC-1: keep=u[:NC-1]; m={c:(keep[near(s.cols[c],[s.cols[k] for k in keep])]) for c in u}; m[0]=0; t=[m[c] for c in t]
        return tuple(t)
    def put(s,t): # returns (number, list, flips)
        t=s.fit(t); u=set(t)-{0}
        if S.get("fewer") and not any(u<=set(q) for q in s.P): # no list holds all its colours: the nearest ones of the best list
            D=lambda a,b:sum((x-y)**2 for x,y in zip(s.cols[a],s.cols[b])); f=lambda q,c:min([0]+list(q),key=lambda k:D(k,c)); q=min(s.P,key=lambda q:sum(D(f(q,c),c) for c in t)); t=tuple(f(q,c) for c in t); u=set(t)-{0}
        elif S.get("greys") and not any(u<=set(q) for q in s.P):
            L=lum; f=lambda q,c:min([0]+list(q),key=lambda k:abs(L(s.cols[k])-L(s.cols[c]))); q=min(s.P,key=lambda q:sum(abs(L(s.cols[f(q,c)])-L(s.cols[c])) for c in t)); t=tuple(f(q,c) for c in t); u=set(t)-{0}
        if NC>=16: p=0; k=t
        else: p=min((i for i,q in enumerate(s.P) if u<=set(q)),key=lambda i:len(s.P[i])); k=tuple(s.P[p].index(c)+1 if c else 0 for c in t)
        if k in s.M: return (*s.M[k],p) if 0 else (s.M[k][0],s.M[k][1],p)
        n=len(s.T); s.T.append(k); s.M[k]=(n,0)
        if FLIP:
            h=tuple(k[y*8+7-x] for y in range(8) for x in range(8)); v=tuple(k[(7-y)*8+x] for y in range(8) for x in range(8)); hv=tuple(h[(7-y)*8+x] for y in range(8) for x in range(8))
            for q,f in ((h,1),(v,2),(hv,3)): s.M.setdefault(q,(n,f))
        return n,0,p
def cut(im): w,h=im.size; px=list(dots(im)); return [[px[(y+j)*w+x+i] for j in range(8) for i in range(8)] for y in range(0,h,8) for x in range(0,w,8)]
def stat_tiles(name): # nothing, black, the letters of the name, a bar of 0 to 8 points
    return [[0]*64,[14]*64]+[[15 if v else 14 for v in glyph(c)] for c in name.ljust(6)]+[[14 if y in (0,7) else 15 if x<n or y in (1,6) else 14 for y in range(8) for x in range(8)] for n in range(9)]
Bs=S["bands"]; wide=lambda l:2+l*W*.42/LH
floors=S["floors"]; 
def room(rich): # how many different squares these pictures have at the most
    P,F=backs(W,H,LAND,LH,Bs,floors,wide,S.get('period',256),rich,S['sprpal']=='shared'); most=[]
    for im in P:
        px=im.load(); most.append(len({min(q) if FLIP else q[0] for q in ((t,tuple(v for r in range(8) for v in t[r*8:r*8+8][::-1]),tuple(v for r in range(7,-1,-1) for v in t[r*8:r*8+8]),t[::-1]) for t in (tuple(px[x+i,y+j] for j in range(8) for i in range(8)) for y in range(0,H-7,8) for x in range(0,256,8)))}))
    return P,F,most
for RICH in (1,.8,.6,.45,.3,.2,.1,0): # as much detail as there is room for, scene by scene
    P_,FARL,M_=room(RICH); PICT=globals().get("PICT") or [None]*3
    for k in range(3):
        if PICT[k] is None and (RICH==0 or k not in S.get("plain",()) and (S.get("own") or M_[k]<=min(S["maxbg"],S.get("detail",9999))-18-(170 if S.get("frontafter") else 0))): PICT[k]=P_[k]; print("detail",SCENES[k],RICH)
OB=objects(); objo=[]; objl=[]; n_id=0; MIR=[]
def spal(scene_objs,maxc): # one list of colours for all things of a scene
    px=[]
    for _,L in scene_objs:
        for im in L[:2]: px+=[p[:3] for p in dots(im) if p[3]>127]
    q=Image.new("RGB",(len(px),1)); q.putdata(px); q=q.quantize(maxc,Image.MEDIANCUT,kmeans=3); p=q.getpalette()[:maxc*3]; return [tuple(p[i:i+3]) for i in range(0,len(p),3)]
SC=S["sprcol"]; SPN=S["sprpal"]; CW,CH=S["cell"]
BGN=[]
def encode_scene(n):
    global n_id
    cols=COL[n]; b=Back(cols); st=stat_tiles(SCENES[n])
    if n<3: tiles=cut(PICT[n]); 
    else: tiles=walltiles()
    b.all=[b.fit(t) for t in st+tiles]
    if NC<16: b.lists([set(b.fit(t))-{0} for t in st+tiles])
    ents=[b.put(t) for t in st]; assert ents[0][0]==0
    arr(f"stat{n}","u16",[EN["ent"](*e) for e in ents])
    LD=S["landrow"] if n<2 else 99; rows=H//8
    np=len(b.P) if NC<16 else 1
    if n<3:
        es=[b.put(t) for t in tiles]; A=[es[r*32:(r+1)*32] for r in range(rows)]
        for r in (rows-1,): A[r]=[ents[1]]*32
        m=b"".join(EN["entb"](EN["ent"](*e)) for r in A for e in r); data(f"MAPA{n}",m)
        if n<2: data(f"MAPB{n}",b"".join(EN["entb"](EN["ent"](e[0],e[1],e[2]+np)) for r in A[LAND//8:] for e in r)) # the same squares with the other colours
    else:
        if S.get("wallplain"): define("WALLBASE",len(b.T)); es=[]; b.T+=[b.fit(t) for t in tiles]
        else: es=[b.put(t) for t in tiles]; arr("walle","u16",[EN["ent"](*e) for e in es])
    print(SCENES[n],"squares",len(b.T),"lists",np); assert len(b.T)<=S["maxbg"],len(b.T)
    data(f"BG{n}",b"".join(EN["tile"](t) for t in b.T))
    BGN.append(len(b.T))
    # colours
    one=lambda alt:[[b.cols.get(c,(0,0,0)) if not(alt and b.alt and 1<=c<=4) else rgb(b.alt[c-1]) for c in ([0]+p)] for p in (b.P if NC<16 else [list(range(1,16))])]
    pals=one(0)+(one(1) if n<2 else [])
    # things in front
    tiles=[]; idx={}; classes=[]; first=n_id; obs=OB[n]; land_other=pals[1] if (NC>=16 and n<2) else pals[0]
    if SPN=="shared": sp=spal(obs,10 if n<2 else 15); offs=6 if n<2 else 1; sprpals=[land_other[:offs]+sp]
    elif SPN!="class" and (SC>=16 or SPN=="one"): sp=spal(obs,SC-1); offs=1; sprpals=[[(0,0,0)]+sp]
    else: sprpals=[]
    for ci,(nm,L) in enumerate(obs):
        define(nm,n_id)
        if SPN!="one" and (SC<16 or SPN=="class"): sp=sorted(spal([(nm,L)],SC-1),key=lum); offs=1; sprpals.append([(0,0,0)]+([(84,)*3,(140,)*3,(196,)*3] if S.get("levels") else sp)); pl=len(sprpals)-1
        else: pl=0
        for im in L:
            w,h=im.size; px=[0 if p[3]<128 else offs+near(p[:3],sp) for p in dots(im)]
            W2,H2=-(-w//CW)*CW,-(-h//CH)*CH; g=[[0]*W2 for _ in range(H2)]
            for y in range(h):
                for x in range(w): g[H2-h+y][x]=px[y*w+x]
            for mir in ((0,1) if not S["sprflip"] else (0,)):
                if mir and nm not in ('FOE','CRIT'): MIR.append(objo[-1]); continue
                q=[r[::-1] for r in g] if mir else g; o=[]
                for y in range(0,H2,CH):
                    for x in range(0,W2,CW):
                        c=tuple(q[y+j][x+i] for j in range(CH) for i in range(CW))
                        if not any(c): continue
                        if c not in idx: idx[c]=len(tiles); tiles.append(c)
                        o.append((x-(W2-w if mir else 0),y-(H2-h),idx[c]))
                o.sort(key=lambda c:c[1]); rec=[len(o),pl,W2-CW]+[v&255 for c in o for v in c]
                (MIR if mir else objo).append(len(objl)) ; objl.extend(rec)
            n_id+=1
    data(f"FG{n}",b"".join(EN["sprite"](t) for t in tiles)); print("   things",len(tiles),"cells"); assert len(tiles)<=S["maxfg"]
    data(f"PALB{n}",b"".join(EN["pal"](p) for p in pals)); data(f"PALF{n}",b"".join(EN["pal"](p) for p in sprpals)); define(f"NPB{n}",len(pals)); define(f"NPF{n}",len(sprpals))
if S.get("own"): __import__(S["own"]).scenes(globals()) # a console without squares
else:
    for n in range(4): encode_scene(n)
if S.get("front"): # a second picture chip: something in front of all, 0 lets the other chip through
    LA,F_=S["LAND"],S["floors"]
    def cloud(d,x,y,w,a,b):
        for k,(o,r) in enumerate(((0,.5),(.22,.8),(.45,1),(.7,.75),(.9,.45))): h=w*.22*r; d.ellipse((x+o*w-w*.16*(1+r)/2,y-h,x+o*w+w*.16*(1+r)/2,y+h*.7),fill=b if k&1 else a)
    for n in range(4):
        im=Image.new("P",(256,H)); d=ImageDraw.Draw(im); R=__import__("random").Random(9)
        if n==0: c=["000000","ffffff","d8ecff","b0d0f8"]; [cloud(d,x,y,w,1,2) for x,y,w in ((30,26,60),(150,14,44),(196,60,34),(96,72,30))]
        elif n==1: c=["000000","ffe0b8","ffc890"]; [cloud(d,x,y,w,1,2) for x,y,w in ((40,22,50),(170,34,60),(110,58,30))]
        elif n==2:
            c=["000000","104018","186028","e05070","ffd040"]
            for f in F_[1:]:
                for x in range(4,252,7):
                    h=R.randint(4,11); y=f+1; d.polygon([(x-3,y),(x+R.randint(-3,3),y-h),(x+3,y)],fill=1+(x&1))
                    if R.random()<.2: d.ellipse((x-2,y-h-3,x+2,y-h+1),fill=3+(x>>1&1))
        else:
            c=["000000","586070","303848","90a0b0","40ff80"]; B_=H-9
            for sx in (0,1):
                q=lambda x:(159 if W==160 else 255)-x if sx else x
                d.polygon([(q(0),0),(q(46),0),(q(12),30),(q(12),B_-44),(q(60),B_),(q(0),B_)],fill=1); d.polygon([(q(0),0),(q(38),0),(q(7),28),(q(7),B_-42),(q(50),B_),(q(0),B_)],fill=2)
                d.line([(q(46),0),(q(12),30),(q(12),B_-44),(q(60),B_)],fill=3)
                X,Y=(68,60) if W==160 else (116,104)
                d.line([(q(X),Y),(q(X-8),Y),(q(X-8),Y+8)],fill=4)
                d.line([(q(X),Y+24),(q(X-8),Y+24),(q(X-8),Y+16)],fill=4)
        T_=[tuple([0]*64)]; M_=[]
        for t in cut(im):
            t=tuple(min(v,NC-1) for v in t)
            if t not in T_: T_.append(t)
            M_.append(T_.index(t))
        base=BGN[n] if S.get("frontafter") else 0; print("front",n,len(T_)); define(f"FRONTAT{n}",base); assert base+len(T_)<=512; data(f"BGX{n}",b"".join(EN["tile"](t) for t in T_)); data(f"MAPX{n}",b"".join(EN["entb"](EN["ent"](t+base,0,S.get("frontpal",15))) for t in M_)); data(f"PALX{n}",EN["pal"]([rgb(k) for k in c]))
if objo: arr("objl","u8",objl,""); arr("objo","u16",objo,"")
if MIR: arr("objm","u16",MIR,"")
# ---- the pages with letters: letters whole, lower and upper half for lines between two rows, large letters
if not S.get('own') or S.get('pages'):
    CO=S.get("pagecol",3); FT=[glyph(chr(32+i)) for i in range(64)]; P=[[v*CO for v in f] for f in FT]+[[0]*32+[v*CO for v in f[:32]] for f in FT]+[[v*CO for v in f[32:]]+[0]*32 for f in FT]
    define("LARGE_T",192); lines=S["title"]; LT=[]
    for l in lines:
        for c in l:
            if c!=" " and c not in LT: LT.append(c)
    for c in LT: f=glyph(c); g=[f[y//2*8+x//2]*(1 if y<7 else 2) for y in range(16) for x in range(16)]; P+=[[g[(y+j)*16+x+i] for j in range(8) for i in range(8)] for y in (0,8) for x in (0,8)]
    define("BIG_TITLE"," ".join(f"{{ static const u8 t[]={{{','.join(str(255 if c==' ' else LT.index(c)+1) for c in l)},0}}; big({(20-2*len(l))//2},{y},t); }}" for l,y in zip(lines,(0,2) if "BENCHMARK" not in lines else (1,3)))+("" if "BENCHMARK" in lines else f' text({(20-len(S.get("subtitle","BENCHMARK"))+1)//2},3,"{S.get("subtitle","BENCHMARK")}");'))
    print("page",len(P)); data("PAGE",b"".join(EN["tile"](p) for p in P)); data("PALP",EN["pal"]([rgb("101830"),rgb("ffc040"),rgb("ff7040"),rgb("ffffff")]+[(0,0,0)]*(NC-4))); define("SYSNAME",'"'+S["name"]+'"')
if S.get('squares'): q=[i*i//4 for i in range(512)]; arr('squares','u8',[v&255 for v in q]+[v>>8 for v in q],'')
if S.get('table'): q=[i*i//4 for i in range(512)]; define('SQUARES','{'+','.join(str(v) for v in [v&255 for v in q]+[v>>8 for v in q])+'}')
# ---- the film on the disc: its colours, the squares it stands in, the noise of an explosion for the CD unit's sound chip
if "film" in S: data("FILMPAL",open("film.bin","rb").read(128)); data("BANG",open("bang.bin","rb").read())
# ---- numbers
u=lambda v:int(v)&255
define("SYSNAME",'"'+S["name"]+'"') if S.get("own") else 0
arr("sine","s8",[round(127*math.sin(i*math.tau/256)) for i in range(256)])
Z=lines_of(LAND,LH,H); arr("deep","u8",[u(z) for z in Z]+[0]); arr("SIZEPX","u8",[box(s) for s in SIZES])
zl=[min(LH-1,max(1,40*(LH+2)/(40+4*d)-2)) for d in range(256)]; arr("zline","u8",[round(l) for l in zl]); arr("zwide","u8",[min(255,round(wide(l))) for l in zl]); szs=[36*W/256**1*0+34*l/LH*S.get("grow",1) for l in zl]; arr("zsize","u8",[near((s,),[(q,) for q in SIZES]) for s in szs])
arr("floors","u8",floors); define("BAND1",Bs[0]); define("BAND2",Bs[1]); define("BAND3",Bs[2])
define("LAND_ST",round(256*1.4/LH*W/160*.8)); define("LAND_A0",2)
NCc=S.get('rays',W//8); half=S.get('half',(H//8-1)//2*8); f=S.get("zoom",.62) # the view: tan of half the angle
an=[math.atan(((i+.5)*W/NCc-W/2)/(W/2)*f) for i in range(NCc)]; arr("fan","s16",[round(a*512/math.tau) for a in an]); arr("flat","u8",[min(255,round(math.cos(a)*256)) for a in an])
arr("delta","u16",[min(0x3FFF,round(256/max(1e-9,math.cos(a*math.pi/256)))) for a in range(129)])
arr("high","u8",[min(half,round(.5*W/2/f*16/max(d,1))) for d in range(256)]); arr("tall","u8",[min(S.get("tallmax",250),round(.5*W/2/f*16/max(d,1))) for d in range(256)]) if S.get("own") else 0; arr("rsize","u8",[near((.75*W/2/f*16/max(d,1),),[(q,) for q in SIZES]) for d in range(256)])
arr("side_","u8",[min(255,round(W/2/f*8/max(1,2*k))) for k in range(128)])
mz=["1111222233331111","1000000000000001","1010220110330301","1010000000000301","2010301011110002","2000300010000002","2030302010220202","3000002000000203","3011103033330003","3000100000000003","1020102022022011","1020000000000011","1000331011033001","2020300000003021","2000000022000002","2222111133332222"]
arr("maze","u8",[int(c) for r in mz for c in r])
# ---- the tune, own: 32 steps, two voices and a bass; 0 is a rest. Numbers are half tones from A1 on
T1="A4 0 C5 E5 0 D5 C5 0 B4 0 D5 G5 0 F5 E5 0 A4 0 E5 A5 0 G5 F5 E5 D5 0 F5 E5 D5 C5 B4 0".split(); T2="E5 E5 0 A5 G5 0 E5 D5 C5 0 E5 0 G5 0 F5 0 D5 D5 0 F5 E5 0 D5 C5 B4 0 D5 0 E5 0 G5 0".split(); BA="A2 A2 E3 A2 G2 G2 D3 G2 F2 F2 C3 F2 E2 E2 B2 E2".split()
def semi(n):
    if n=="0": return 0
    return {"C":-9,"D":-7,"E":-5,"F":-4,"G":-2,"A":0,"B":2}[n[0]]+12*(int(n[1])-2)+13
arr("tune1","u8",map(semi,T1)); arr("tune2","u8",map(semi,T2)); arr("bassn","u8",map(semi,BA))
if "freq" in S: arr("period","u16",[0]+[min(S["freqmax"],max(1,round(S["freq"](55*2**((i-1)/12))))) for i in range(1,64)])
open("assets.h","w").write("\n".join(O)+"\n"); open("data.bin","wb").write(DATA); print("data",len(DATA))
