# gen.py OUT.s OUT.h : tables and pictures for game.c, all made by the lines below
import sys,math
from common import *
T={"sine":SINE,"maze":MAZE}
RATE=float(13983)
def fr(n): v=round(hz(n)*65536/RATE); return v
T["tunel"]=[fr(n)&255 for n in TUNE]; T["tuneh"]=[fr(n)>>8 for n in TUNE]; T["bassl"]=[fr(n)&255 for n in BASS]; T["bassh"]=[fr(n)>>8 for n in BASS]
def col(h,s,l): return h<<5|s<<3|l     # hue, how strong, how light
YEL,ORA,RED,PUR,VIO,BLU,TEA,GRN=range(8)
G=lambda l: l or 0x20                  # a grey; 0 itself is see-through
# ---- sprites: 16 colours at most in an art, a set of colours for each copy
items=[]; arts={}; blob=bytearray(); H=[]
def art(rows,key): # two points a byte
    w=len(rows[0]); w+=w&1; b=bytearray()
    for r in rows:
        v=[key.get(c,0) for c in r.ljust(w,".")]; b+=bytes(v[i]<<4|v[i+1] for i in range(0,w,2))
    k=(bytes(b),w)
    if k not in arts: arts[k]=len(blob); blob.extend(b)
    return arts[k],w,len(rows)
def add(rows,key,pal): o,w,h=art(rows,key); items.append((o,w,h,pal)); return len(items)-1
def name(n): H.append(f"#define {n} {len(items)}\n")
name("I_TEXT")
for k in range(64):
    g=glyph(chr(32+k)); add(["".join("#" if v>>(4-x)&1 else "." for x in range(5))+"." for v in g],{"#":1},[G(7)])
name("I_MAN")
K={"X":1,"o":2}
for pal in ([col(ORA,3,6)],[col(BLU,3,6)],[col(YEL,3,6)],[col(RED,3,6)],[G(6)]):
    for f in range(8):
        m=["".join(c*2 for c in r) for r in MAN[f&3] for _ in (0,1)]
        if f>3: m=[r[::-1] for r in m]
        add(m,K,pal)
name("I_UFO")
U=["......3333......","....33333333....","...3322332233...","..111111111111..",".11111111111111.","1111111111111111","1231123112311231",".11111111111111.","....11111111...."]; Q={str(i):i for i in range(10)}
for p in ([G(5),col(RED,3,5),col(BLU,2,7)],[col(YEL,3,6),col(RED,3,3),G(7)]): add(U,Q,p)
name("I_SHIP")
S=[".......11.......",".......11.......","......1331......","......1331......",".....112211.....","...1111221111...",".11111122111111.","1111111221111111","1111.112211.1111","11.....22.....11",".......33......."]
for p in ([col(RED,3,3),col(YEL,3,6),col(ORA,3,6)],[G(7),col(BLU,3,4),col(ORA,3,6)],[col(YEL,3,6),col(PUR,3,4),col(ORA,3,6)]): add(S,Q,p)
name("I_CLOUD")
def cl(x,y): v=min(((x-cx)/r)**2+((y-cy)/(r*.8))**2 for cx,cy,r in ((9,8,6),(17,6,7),(25,8,5),(31,9,4))); return "1" if v<.7 else "2" if v<1.05 else "."
add(["".join(cl(x,y) for x in range(36)) for y in range(13)],Q,[G(7),col(BLU,2,6)])
name("I_FLOOR")
add(["1"*32,"".join("1" if x%5 else "2" for x in range(32)),"".join("3" if (x*7)%11>2 else "2" for x in range(32)),"".join("3" if (x*5)%13 else "4" for x in range(32)),"".join("4" if x%3 else "3" for x in range(32))],Q,[col(GRN,3,6),col(GRN,3,4),col(ORA,3,3),col(ORA,3,1)])
CS=((24,24),(16,16),(12,12),(8,8),(6,6)); H.append(f"#define CSIZES {len(CS)}\n"); T["cw"]=[a for a,b in CS]
def crop(a): 
    while set(a[-1])<={"."}: a=a[:-1]
    while set(a[0])<={"."}: a=a[1:]
    return a
name("I_CAR")
for p in ([col(RED,3,3)],[col(BLU,3,4)],[col(YEL,3,5)]):
    for w,h in CS: add(crop(scale(CAR,w,h)),{"#":1,"c":2,"y":3,"w":4,"k":5},p+[col(BLU,2,6),col(YEL,3,7),G(7),G(0)])
name("I_TREE")
for w,h in CS: add(scale(TREE,w,h),{"#":1,"w":2},[col(GRN,3,1),col(ORA,3,1)])
RS=((48,48),(32,32),(24,24),(16,16),(10,10)); T["rw"]=[a for a,b in RS]
name("I_ROB")
for p in ([G(5),col(RED,3,4),col(YEL,3,6)],[G(7),G(7),G(7)]):
    for w,h in RS: add(scale(ROBOT,w,h),{"#":1,"r":2,"y":3},p)
# a place for each on sprite page 0, never over the border of a quarter
shelf=[]; order=sorted(range(len(items)),key=lambda i:(-items[i][2],-items[i][1])); pos={}; top=[0]*4
for i in order:
    o,w,h,p=items[i]
    for s in shelf:
        if s[3]>=h and s[1]+w<=128: break
    else:
        q=next(q for q in range(4) if top[q]+h<=128); s=[q,0,top[q],h]; top[q]+=h; shelf.append(s)
    pos[i]=((s[0]&1)*128+s[1],(s[0]>>1)*128+s[2]); s[1]+=w
T["itx"]=[pos[i][0] for i in range(len(items))]; T["ity"]=[pos[i][1] for i in range(len(items))]; T["itw"]=[i[1] for i in items]; T["ith"]=[i[2] for i in items]
T["itol"]=[i[0]&255 for i in items]; T["itoh"]=[i[0]>>8 for i in items]; pals=[]; pi=[]
for i in items:
    p=tuple((i[3]+[0]*5)[:5])
    if p not in pals: pals.append(p)
    pi.append(pals.index(p)*5)
T["itp"]=pi; T["pal"]=[v for p in pals for v in p]; T["art"]=list(blob); H.append(f"#define NITEM {len(items)}\n")
# ---- walls: 48 heights (2 to 96), 16 columns of 2 points, 4 sorts
bins=[]; wq=[];wy=[]
for h in range(96,0,-2):
    for b in bins:
        if b[0]+h<=128: break
    else: b=[0,len(bins)]; bins.append(b)
    wq.append(b[1]); wy.append(b[0]); b[0]+=h
wq.reverse(); wy.reverse(); NB=len(bins); T["wbin"]=wq; T["wtop"]=wy; H.append(f"#define NBIN {NB}\n") # a bin: 32 wide, 128 high
assert NB*4<=16*6,NB
bp=[];bx=[];by=[]
for s in range(4):
    for h in range(48): n=s*NB+wq[h]; bp.append(2+n//16); bx.append((n&7)*32); by.append((n>>3&1)*128+wy[h])
T["wpage"]=bp; T["wx"]=bx; T["wyy"]=by
rows=[]
for s in range(4):
    for d in range(4):
        hu=(ORA,TEA)[s>>1]; l=(5,3)[s&1]; m=(1,1)[s&1]; f=lambda v: max(0,v-d)
        A=col(hu,3,f(l)); B=col(hu,3,f(l-1)); M=col(0,0,f(m+1)) or col(0,0,0)+0x20
        for t in range(3): rows+=[M]*32 if t==0 else [M if (x+(8 if t==2 else 0))%16<2 else (A if (x+(8 if t==2 else 0))%32<16 else B) for x in range(32)]
T["brick"]=rows
brk=[]; 
for h in range(96,0,-2): pass
T["ph"]=[min(48,max(1,round(48*8/(d+2)))) for d in range(128)] # half the height
# land, 58 lines; road, 60 lines
T["landz"]=[round(1500/(y+5))&255 for y in range(58)]; T["lands"]=[v&255 for y in range(58) for v in [round(17*256/(y+5)*.9)]]; T["landsh"]=[round(17*256/(y+5)*.9)>>8 for y in range(58)]
T["roadz"]=[min(255,round(1900/(i+4)-26)) for i in range(60)]; T["roadw"]=[max(1,round(1+i*.92)) for i in range(60)]; T["roade"]=[1+i//14 for i in range(60)]
open(sys.argv[1],"w").write("".join(c_table(k,v,"const __attribute__((used)) unsigned char") for k,v in T.items())); open(sys.argv[2],"w").write("".join(H))
print("tables",sum(map(len,T.values())),"items",len(items),"rows",top,"bins",NB)
