# casio.py OUT.zip [CHECK] [ONLY] : the logic, the drawing and all tables as start files for the Casio CFX-9850G. ONLY 0 to 3 repeats one scene without an end, for measuring
import sys,os,zipfile,re,collections
from common import *
from logic import LOGIC,ROWS,RAY
from mini import Mini
import cas,cdraw
OUT=sys.argv[1]; CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
W,H,HZ=128,64,24; RATE=knob("RATE",20); SECONDS=[11,10,11,10]; STEPS=[RATE*s for s in SECONDS]; HILL=HZ
T=tables(W,H,HZ,0,fov=64,fast=1); G=H-HZ; NR=W//4; REACH=W//2+16; B0=6; NB=4
SMALLP=[n for n in P if not n.startswith("s") or n in("ship","shot")]; BIGP=["tree2","ufo2","rob2","ship"]; NS=len(SMALLP); PN=SMALLP+["B"+n for n in BIGP]
seg={k:bytearray(b"\xff"*65536) for k in range(8)}; mem={}; ram=[0x2000]
def lay(name,v,page=False):
    v=bytes(int(x)&255 for x in v); a=ram[0]
    if page or len(v)>=256: a=(a+255)//256*256
    elif a//256!=(a+len(v)-1)//256: a=(a+255)//256*256
    mem[name]=a; seg[0][a:a+len(v)]=v; ram[0]=a+len(v)
# ---- colors: 0 the display itself, 1 blue, 2 green, 3 orange. Plane 0 holds 2 and 3, plane 1 holds 1 and 3
def bits(r,p): return sum(128>>i for i,c in enumerate(r) if (c in(2,3) if p==0 else c in(1,3)))
INK=dict(shot=3,dot=3,boom=3,fan=2,treed=2,ufo0=3,car0=3,cloud=1); FILL=dict(tree=2,ufo=3,car=3,rob=3,man=3,me=2,ship=3,boom=0)
def color(n,ch,x,y):
    if ch==" ": return None
    b=n.lstrip("B") if n[0]=="B" else n; k=re.match(r"[a-z]+",b)[0]
    return INK.get(b,INK.get(k,1)) if ch=="#" else FILL.get(k,0)
def twice(c): # twice the size, slanting edges stay slanting
    n=len(c); q=lambda x,y: c[min(n-1,max(0,y))][min(n-1,max(0,x))]; o=[["" for _ in range(2*n)] for _ in range(2*n)]
    for y in range(n):
        for x in range(n):
            e,b,d,f,h=q(x,y),q(x,y-1),q(x-1,y),q(x+1,y),q(x,y+1); k=b!=h and d!=f
            o[2*y][2*x]=d if k and d==b else e; o[2*y][2*x+1]=f if k and b==f else e; o[2*y+1][2*x]=d if k and d==h else e; o[2*y+1][2*x+1]=f if k and h==f else e
    return ["".join(l) for l in o]
pict=[]; at=0
for n in PN:
    c=twice(cell(n[1:],16)) if n[0]=="B" else cell(n,16); s=len(c); c=[[color(n,ch,x,y) for x,ch in enumerate(r)] for y,r in enumerate(c)][::-1]
    for sh in range(8):
        pict+=[at&255,at>>8]; rows=[[None]*sh+r+[None]*(8-sh) for r in c]
        for x in range(0,s+8,8):
            for y in range(0,s,16):
                for f in (lambda r: sum(128>>i for i,v in enumerate(r) if v is None),lambda r: bits(r,0),lambda r: bits(r,1)):
                    seg[2][at:at+16]=bytes(f(r[x:x+8]) for r in rows[y:y+16]); at+=16
assert at<65536
# ---- land, street, floor, walls
def column(f,x,rows): return [[bits([f(x+i,y) for i in range(8)],p) for y in rows] for p in(0,1)]
up=lambda n: range(n-1,-1,-1)
hv=hills(256,10)
def sky(x,y): # 24 lines
    h=y-(HZ-10)
    if h>=0:
        top=next(k for k in range(10) if hv[k][x%256])
        if h==top: return 1
        if h>top: return 1 if hv[h][x%256] or (x+h)%2==0 else 2
    return 1 if (y<3 and (x+y)%2==0) or (y<8 and y%2==0 and (x+y)%4==0) else 0
lay("HILLT",[v for s in range(32) for v in sum(column(sky,s*8,up(HZ)),[])+[0]*16],True)
land=T.pop("land")
lay("LANDT",[v for ph in range(8) for s in range(16) for v in [bits([2 if land[d*8+ph][s*8+i] or (d+i)&1 else 0 for i in range(8)],0) for d in up(G)]+[0]*(64-G)],True)
lay("BANDS",[v for q in range(16) for v in [(0x55 if d&1 else 0xAA)*0+((0xAA if d&1 else 0x55) if (T["FAR"][d]+q)&8 else 0) for d in up(G)]+[0]*(64-G)],True)
road=bytearray(65536); wide=T["WIDE"]
for d in range(G):
    for s in range(8):
        for inv in(0,1):
            r=[]; mid=216+s; w=wide[d]; edge=max(1,w//7)
            for x in range(384):
                q=abs(x-mid)
                if q>w: c=2 if inv or (x+d)&1 else 0
                elif q>w-edge: c=3 if inv else 0
                elif q<=w//24 and not inv and w>3: c=3
                else: c=1 if (x+2*(d&1))%4==0 and d%2==0 else 0
                if q==w: c=1
                r.append(c)
            a=(d*8+s)*192+inv*96
            for p in(0,1): road[a+48*p:a+48*p+48]=bytes(bits(r[x:x+8],p) for x in range(0,384,8))
seg[4]=road; lay("ROADT",[b for m in range(256) for v in [(m&7)*192+31-(m>>3)] for b in(v&255,v>>8)],True)
def tile(x,y): x&=7; y&=7; return 2 if x==0 and y%2==0 or y==0 and x%2==0 else 0
lay("FLOORT",[v for t in range(8) for p in(0,1) for v in [bits([tile(x+t,63-i) for x in range(8)],p) for i in range(80)]],True)
for how in(0,1):
    for h in range(33):
        def wall(x,y):
            if abs(y-31.5)<h:
                if how: return 3 if (x+y)&1 else 1
                return 1 if (y-32+h)%6==0 or (x+(3 if ((y-32+h)//6)&1 else 0))%8==0 else 3
            if y<32: return 1 if (x+2*(y&1))%4==0 and y%2==0 and y<24 else 0
            return 2 if (x+y)&1 or y>52 else 0
        a=(how*128+h)*128; seg[3][a:a+128]=bytes(sum(column(wall,0,up(H)),[]))
lay("PICT",pict,True); lay("FONT",[v for c in LETTERS for v in [q<<1 for q in FONT[c][::-1]]+[0]*3],True)
seg[1]=bytearray((a*b)>>8 for a in range(256) for b in range(256))
# ---- the language
EXT=dict(spr="xyp",land="",road_="",floor_="",maze_="",ray="",marks="",text="xynp",hexa="xyv",bar="",wipe="",cls="",start="",tact="",pause="n",flip="")
m=Mini(None); cpu=m.c=cas.Casio({k+"_":list(v) for k,v in EXT.items()},None)
tab=dict(T); S={}; TX=[]
def say(s):
    if len(s)&1: s+=" "
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
def line(x,y,s): return f"text({x},{y},{say(s)})"
X=3
TITLE=line(X,2,"CASIO CFX-9850")+"; "+line(X,10,"BENCHMARK")+"; "+line(X,24,"4 SCENES 42 SECONDS")+"; "+line(X,32,"PLAYS BY ITSELF")+"; "+line(X,46,"VERSION 1")
RES=line(X,1,"RESULTS")+"; "+line(X+7,1,"FPS")+"\n"
for k in range(4): RES+=f"    text({X},{10+7*k},{say(NAMES[k])}); two(lowest[{k}]); hexa({X+7},{10+7*k},num)\n"
RES+=f"    text({X},41,{say('CHECK')}); hexa({X+4},41,c0); hexa({X+5},41,c1); hexa({X+6},41,c2); hexa({X+7},41,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: {line(X,48,'AS IT SHOULD BE')}\n    else: {line(X,48,'NOT AS IT SHOULD BE')}\n    {line(X,57,'VERSION 1')}"
NT,NU,NC,NM,NF=knob('NT',32),knob('NU',8),knob('NC',12),knob('NM',30),4
C=dict(W=W,H=H,HZ=HZ,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=14,REACH=REACH,SHY=32+53,FOOT=9,NC=NC,NM=NM,NF=NF,NB=NB,NR=NR,DEEP=60,MID=H//2,WALK=1,ONLY=ONLY,NEAR=7,LEFTM=8,RIGHTM=W-8,TOPM=22,LOWM=H-8,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]; pick=lambda n: i("B"+n) if n in BIGP else i(n)
tab.update(UFO=near8(i("ufo0"),i("ufo1"),pick("ufo2")),TREE=near8(i("tree0"),i("tree1"),pick("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),i("car2"),i("card")),ROBOT=[pick("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[7,13,9],UX=[b8(v) for v in(-30,20,-5,35,-18,8,30,-38)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(26*(1-k/16)) for k in range(16)],STEPS=STEPS,BARN=[s//10 for s in STEPS],FANX=[5,40,75,110],FANY=[30,54,42,20],TEXT=TX,PARTP=[0,6,12,18])
for n in("TUNE",): tab.pop(n)
src=LOGIC.replace("TITLE",TITLE).replace("RESULT",RES).replace("fill(0,ALL,0)","cls()").replace("clear()","pass").replace("ready()","pass").replace("quiet()","pass")
def change(a,b):
    global src
    assert src.count(a)==1,a; src=src.replace(a,b)
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<6: gone+=1")
change("for k in range(NB): seen[k]=255\n","for k in range(NB): seen[k]=255\n    marks()\n")
a=src.index("def frame():"); b=src.index("def page():"); src=src[:a]+"def frame():\n    if noise: noise-=1\n    tact(); flip()\n"+src[b:]
src=re.sub(r"count=0; second=0; start\(\)","start()",src); change("wait(1); flip(); wait(1)","flip()"); change("wait(PAUSE)","pause(4)"); change("wait(1); flip()","flip()"); change("while 1: wait(1)","while 1: pause(1)")
change("spr(shx,shy,P_ship)","spr(shx,shy+4,P_Bship)") if 0 else None
change("low=255;",f"low={RATE};")
src+="""
def name():
    wipe(); text(0,H-6,6,PARTP[part]); bar()
"""
m.array(**{k+"_":n for k,n in dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=NR+1,how=NR+1,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,lowest=4).items()})
for k,v in EXT.items(): m.var(*[f"{k}__{q}" for q in v])
m.const=C; m.tab=tab; m.code(logic(src,set(C)|set(tab)|{"range","down","mulh","add2","neg"}))
for n,v in tab.items(): lay(n,v)
# ---- where the variables are: registers, first the pairs and what the drawing uses, then what is used most
draw=cdraw.text(H,G,NB,B0,RATE,NS); need=set(re.findall(r"\$(\w+)",draw)); uses=collections.Counter(re.findall(r"\$([\w]+)"," ".join(m.out)))
reg={}; free=0x3F; top=0
for l,h in sorted(cpu.pairs): reg[l]=top; reg[h]=top+1; top+=2
single=sorted([n for n,l in m.vars if l==1 and n not in reg and n not in m.arr],key=lambda n:(n not in need,-uses[n]))
a=0x1B00
for n in single:
    if top<free: reg[n]=top; top+=1
    else: mem[n]=a; a+=1; assert n not in need
print("in registers",top,"in memory",len([n for n in single if n not in reg]))
for n,l in m.vars:
    if n in m.arr:
        if a//256!=(a+l-1)//256: a=(a+255)//256*256
        mem[n]=a; a+=l
mem["WAS"]=a; mem["ZERO"]=0x1D00; mem["CELLS"]=0x1E00; assert a<0x1D00
sym=dict(mem,WALLT=0,DLY=0x3F,FRM=0x41,LAST=0x42,T3=0x43,T4=0x44,T2=0x46,A=0x48,T=0x49,R=0x4A,Q=0x4C,P=0x4E,V=0x50,TABLES=0x2000,TABLEN=(ram[0]-0x2000+63)//64); assert ram[0]<0x7F00
code=cas.resolve(draw.split("\n")+m.out,reg,mem); out,_=cas.assemble(code,sym); assert len(out)<=32768,len(out)
print("commands",len(out),"bytes, tables in the memory",ram[0]-0x2000,"pictures",at)
rom=b"".join(bytes(seg[k]) for k in range(8))
with zipfile.ZipFile(OUT,"w") as f:
    for n,d in(("hcd62121.bin",out.ljust(32768,b"\xff")),("cfx9850.bin",rom)):
        z=zipfile.ZipInfo(n,(1980,1,1,0,0,0)); z.compress_type=zipfile.ZIP_DEFLATED; f.writestr(z,d)
