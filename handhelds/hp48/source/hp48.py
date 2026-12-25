# hp48.py OUT.zip [CHECK] [ONLY] : the logic, the drawing and all tables as a start file for the HP 48GX. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os,zipfile
from common import *
from logic import LOGIC,ROWS,RAY
from mini import Mini
import sat,drawing
OUT=sys.argv[1]; CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W,H,HZ=136,64,24; HZT=32; PACE=eval(os.environ.get("PACE","[2,3,3,4]")); STEPS=[336//p for p in PACE]; HILL=8
T=tables(W,H,HZ,0,fov=64); G=H-HZ; NR=W//4; REACH=W//2+8
TONE=24
PN=[n for n in P if not n.startswith("s") or n in("ship","shot")]
def nibs(r): return [sum(1<<k for k in range(4) if r[x+k] not in(0," ",".")) for x in range(0,len(r),4)] # the left point is the lowest bit
def b2(v): v=int(v)&255; return [v&15,v>>4]
def b5(v): return [int(v)>>4*k&15 for k in range(5)]
mem={}; sym={}; top=[0x40000]
def lay(name,v,at=None):
    a=top[0] if at is None else at; sym[name]=a
    for k,x in enumerate(v): mem[a+k]=x
    if at is None: top[0]=(a+len(v)+15)//16*16
# ---- the pictures: every one in four places, points that stay and points that are set, five nibbles each
lay("PICS",[]); pict=[]; LINE=0; todo=[]
for n in PN:
    c=cell(n,16); k0=next(k for k,r in enumerate(c) if r.strip())
    for s in range(4):
        a=top[0]; v=[]
        for r in c[k0:]: r=" "*s+r+" "*(4-s); v+=nibs([ch==" " for ch in r])+nibs([ch=="#" for ch in r])
        lay("last",v); todo.append((a,k0))
# ---- land, street, hills
land=T.pop("land"); hv=hills(256,HILL)
lay("HILLT",[v for r in hv for v in (nibs(r)+nibs(r))[:112]])
lay("LANDT",[v for inv in(0,1) for d in range(G) for ph in range(8) for v in nibs([(land[d*8+ph][x]^inv^1)&((x+2*(d&1))%4==0) for x in range(W)])+[0]*14])
strip=[]
for d in range(G):
    for inv in(0,1):
        for s in range(4):
            r=[]; mid=63*4+s-32
            for x in range(98*4):
                g=((x+d)&1==0) if inv else (d&1==0 and (x+(d&2))%4==0)
                q=abs(x-mid); wd=T["WIDE"][d]
                r.append(1 if q==wd or (q==0 and not inv) else 0 if q<wd else g)
            strip+=nibs(r)+[0]*14
lay("STRIP",strip); lay("MIDT",[v for m in range(256) for v in b5(63-(m>>2)+(m&3)*112)])
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]
lay("FLOORT",[v for t in range(8) for r in range(16) for v in nibs([fl[r&7][(x+t)&7]=="#" for x in range(8)])*8])
lay("FLOORM",[v for y in range(4) for v in [[1,0,4,0][y]]*16]); lay("BARS",[v for g in range(8) for v in [15]*(2*min(g,6))+[0]*(16-2*min(g,6))])
lay("FONT",[(v>>2&1)|(v&2)|(v&1)<<2 for c in LETTERS for v in FONT[c]])
# ---- notes: half a wave in ticks of 1/8192 second; the key in which they come out best
use=sorted(set(T["TUNE"])); err=lambda b: max(abs(math.log2(round(b/2**(k/12))/(b/2**(k/12)))) for k in use)
best=min((b/10 for b in range(300,480)),key=err); print("notes off by at most %.0f cents, lowest %.0f Hz"%(err(best)*1200,4096/best/2**(-1/12)))
lay("TONES",[v for k in range(TONE) for v in b5(round(best/2**(k/12)))]+[v for k in range(16) for v in b5([60,44,71,37,80,49,66,33,75,41,58,90,47,69,39,83][k])])
# ---- the language
m=Mini(None); EXT=dict(spr="xyp",land="",road_="",floor_="",maze_="",ray="",marks="",text="xynp",hexa="xyv",bar="",wipe="",cls="",start="",ticks="",tick0="",tone="v",quiet="",flip="")
m.c=cpu=sat.Saturn({k+"_":list(v) for k,v in EXT.items()})
tab=dict(T); S={}; TX=[]
def say(s):
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
def line(x,y,s): return f"text({x},{y},{say(s)})"
X=6
TITLE=line(X,2,"HP 48")+"; "+line(X,10,"BENCHMARK")+"; "+line(X,24,"4 SCENES 42 SECONDS")+"; "+line(X,32,"PLAYS BY ITSELF")+"; "+line(X,46,"VERSION 1")
RES=line(X,1,"RESULTS")+"; "+line(X+14,1,"FPS")+"\n"
for k in range(4): RES+=f"    text({X},{10+7*k},{say(NAMES[k])}); two(lowest[{k}]); hexa({X+14},{10+7*k},num)\n"
RES+=f"    text({X},41,{say('CHECK')}); hexa({X+8},41,c0); hexa({X+10},41,c1); hexa({X+12},41,c2); hexa({X+14},41,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: {line(X,48,'AS IT SHOULD BE')}\n    else: {line(X,48,'NOT AS IT SHOULD BE')}\n    {line(X,57,'VERSION 1')}"
NT,NU,NC,NM,NF,NB=knob('NT',16),knob('NU',8),knob('NC',12),knob('NM',16),4,4
C=dict(W=W,H=H,HZ=HZ,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=14,REACH=REACH,SHY=32+54,FOOT=9,NC=NC,NM=NM,NF=NF,NB=NB,NR=NR,DEEP=60,MID=H//2,WALK=1,PAUSE=4*HZT,ONLY=ONLY,NEAR=7,LEFTM=8,RIGHTM=W-8,TOPM=22,LOWM=H-8,NOISE=TONE,HZT=HZT,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=near8(i("ufo0"),i("ufo1"),i("ufo2")),TREE=near8(i("tree0"),i("tree1"),i("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),i("car2"),i("card")),ROBOT=[i("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[7,13,9],UX=[b8(v) for v in(-30,20,-5,35,-18,8,30,-38)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(26*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[s//10 for s in STEPS],TUNEV=[4,4,4,6],FANX=[5,40,75,110],FANY=[30,54,42,20],TEXT=TX,PARTP=[0,6,12,18])
src=LOGIC.replace("TITLE",TITLE).replace("RESULT",RES).replace("fill(0,ALL,0)","cls()").replace("clear()","pass").replace("ready()","pass")
def change(a,b):
    global src
    assert src.count(a)==1,a; src=src.replace(a,b)
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<6: gone+=1")
change("for k in range(NB): seen[k]=255\n","for k in range(NB): seen[k]=255\n    marks()\n")
src=src.replace("spr(","spr(")+"""
def name():
    wipe(); text(1,H-6,6,PARTP[part]); bar()
def wait(n):
    while ticks()<n: pass
    sc+=ticks(); tick0()
    if sc>=HZT:
        sc-=HZT
        if count<low: low=count
        count=0
"""
m.array(**{k+"_":n for k,n in dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR+1,how=NR+1,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4).items()})
for k,v in EXT.items(): m.var(*[f"{k}__{a}" for a in v])
m.const=C; m.tab=tab; m.code(logic(src,set(C)|set(tab)|{"range","down","mulh","add2","neg"}))
# ---- places of the variables; pairs of low and high halves side by side
place={}; a=0x80100
for l,h in sorted(cpu.pairs): place[l]=a; place[h]=a+2; a+=4
for n,l in m.vars:
    if n not in place: place[n]=a; a+=2*l
assert a<0x80100+0x2000; used=(a-0x80100)//2
for k,n in enumerate("OUTV LOUD PERIOD TICKS BASE LAST WAY SCR SCRM".split()): sym[n]=0x80000+8*k
sym.update(WAS=0x80060,KEEP=0x80080,IO=0xE0000,CELLS=0x90000,BUF0=0x84000+16*48+8,BUF1=0x86000+16*48+8); sym.update(place)
def where(n): b,_,o=n.partition("+"); return place[b]+2*int(o or 0)
for n,v in tab.items(): lay(n,[x for q in v for x in b2(q)])
lay("MUL",[x for p in range(256) for q in range(256) for x in b2(p*q>>8)],0x20000)
code=drawing.text(H,HZ,HILL,G,NR)+sat.resolve(m.out,where)
sym.setdefault("PICT",top[0]); sym["WALLT"]=sym["PICT"]+(15*len(todo)+15)//16*16; sym["SPRL"]=0; end=sym["WALLT"]+66*16
out,sy,_=sat.assemble(code,sym)
LEN=35; lay("PICT",[x for a,k in todo for x in b5(a)+b5(k*48)+b5(sy["SPRL"]+k*LEN)],sym["PICT"])
walls=[]
for h in range(H//2+1):
    for how in(0,1):
        a,b=((15,14),(5,10))[how]; f,s=(b,a) if (H//2-h)%2==0 else (a,b); walls+=b5((H//2-h)*48)+b5(sy["WALL"]+(H//2-h)*26)+[f,s,0,0,0,0]
lay("WALLT",walls,sym["WALLT"])
assert max(out)<0x20000 and end<0x80000 and not set(out)&set(mem)
for k,v in out.items(): mem[k]=v
print("commands",max(out)//2,"bytes, tables",(end-0x40000)//2,"variables",used)
rom=bytes(mem.get(2*k,0)|mem.get(2*k+1,0)<<4 for k in range(1<<19))
z=zipfile.ZipInfo("gxrom-r",(1980,1,1,0,0,0)); z.compress_type=zipfile.ZIP_DEFLATED
with zipfile.ZipFile(OUT,"w") as f: f.writestr(z,rom)
if os.environ.get("SYM"): open(os.environ["SYM"],"w").write("\n".join(f"{v:05x} {k}" for k,v in sorted(sy.items(),key=lambda q:q[1])))
