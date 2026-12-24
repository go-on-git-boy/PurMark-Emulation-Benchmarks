# gen.py coleco|crv OUT : tables and pictures for game.c, all made by the lines below
import sys,math
from common import *
which=sys.argv[1]; T={}
T["sine"]=SINE; T["maze"]=MAZE; T["font"]=font8()
clk=3579545/32 if which=="coleco" else 2000000/32
def nt(n): d=min(1023,round(clk/hz(n))); return [d&15,d>>4]
T["tune"]=sum(map(nt,TUNE),[]); T["bass"]=sum(map(nt,BASS),[])
def q16(a): return [v>>8 for v in a]+[v&255 for v in a]   # 16 by 16 sprite
def pad(a): a=[r.ljust(16,".")[:16] for r in a]; return a+["."*16]*(16-len(a))
SP=lambda art,on: q16(bits(pad(art),on))
T["spr_ufo"]=SP(UFO,"#")+SP(["................"]*3+["......####......","....########....","................","................",".#..#..#..#.....","................","................"],"#")
man=[[ "".join(c*2 for c in r) for r in m for _ in (0,1)] for m in MAN]
T["spr_man"]=sum((SP(m,"X") for m in man),[])+sum((SP([r[::-1] for r in m],"X") for m in man),[])
def sizes(art,on):
    o=[]
    for h in (32,24):
        a=scale(art,h,h); k=h//2
        for y,x in ((0,0),(0,k),(k,0),(k,k)): o+=SP([r[x:x+k] for r in a[y:y+k]],on)
    for h in (16,12,8,5): o+=SP(scale(art,h,h),on)
    return o
T["spr_car"]=sizes(CAR,"#kw"); T["spr_tree"]=sizes(TREE,"#w"); T["spr_rob"]=sizes(ROBOT,"#r")
# hills: 4 rows of 32 signs
H=[14+9*math.sin(x*math.pi/64)+5*math.sin(x*math.pi*5/128+1)+2*math.sin(x*math.pi*11/128) for x in range(256)]
o=[]
for r in range(4):
    for c in range(32):
        for y in range(8):
            Y=31-(r*8+y); v=0
            for x in range(8): v=v<<1|(1 if Y<H[c*8+x] and not (Y>H[c*8+x]-3 and (x+Y)%2) else 0)
            o.append(v)
T["hills"]=o
# land: 64 lines, fields that run together in the distance; a line changes its two colours to move
o=[];z=[]
for r in range(8):
    for c in range(32):
        for y in range(8):
            Y=r*8+y; v=0
            for x in range(8): v=v<<1|(int(math.floor((c*8+x-127.5)*12/(Y+6)))&1)
            o.append(v)
T["landp"]=o; T["landz"]=[round(min(2600,1400/(y+5)))&255 for y in range(64)]
T["roadz"]=[min(255,round(1500/(i+3)-26)) for i in range(48)]; T["roadw"]=[max(2,round(3+i*1.95)) for i in range(48)]
# tiles: sky, floor, water (twice, to scroll), then 5 groups of 16: wall in two kinds and two sides
wt=[0x18,0x3C,0x66,0xC3,0x81,0x00,0x10,0x00]; fl=[255,255,0xEE,0xBB,0xEE,0x44,0x10,0]
T["water"]=wt+wt; T["tiles"]=[0]*8+fl+wt+wt; T["tilec"]=[0x55]*8+[0x25,0x35]+[0x85,0x65,0x85,0x65,0x65,0x65]+[0xF4]*8+[0x74]*8
def group(kind,side):
    brick=[0,0xFB,0xFB,0xFB,0,0xBF,0xBF,0xBF] if kind<2 else [0xFF,0x81,0xBD,0xA5,0xA5,0xBD,0x81,0xFF]
    fg=[(0x8,0x6),(0xD,0x4),(0xB,0xA)][kind][side]; p=[];c=[]
    for k in range(16): # 0-7: top edge with k+1 lines (7: full); 8-15 the same for the lower edge
        for y in range(8):
            n=k%8+1; w=y>=8-n if k<8 else y<n
            if w: p.append(brick[y]); c.append(fg<<4|1)
            elif k<8: p.append(0); c.append(0x11)
            else: p.append([0xAA,0x55][y&1]); c.append(0xE1)
    return p,c
gp=[];gc=[]
for kind,side in ((0,0),(0,1),(1,0),(1,1)): p,c=group(kind,side); gp+=p; gc+=c
gp+=[0]*8+[0xAA,0x55]*4; gc+=[0x11]*8+[0xE1]*8
T["wallp"]=gp; T["wallc"]=gc
T["ph"]=[min(80,round(80*8/(d+4))) for d in range(128)]
def pack(d): # see more() in game.c
    o=[];i=0;lit=[]
    def out():
        nonlocal lit
        while lit: o.append(len(lit[:127])); o.extend(lit[:127]); lit=lit[127:]
    while i<len(d):
        n=1
        while i+n<len(d) and d[i+n]==d[i] and n<127: n+=1
        if n>2: out(); o.extend((128+n,d[i])); i+=n
        else: lit.append(d[i]); i+=1
    out(); return o+[0]
for k in ("font","hills","spr_car","spr_tree","spr_rob","tiles","tilec","wallp","wallc"): T[k]=pack([x&255 for x in T[k]])
if which=="crv": del T["landp"]
if which=="coleco":
    open("maze.inc","w").write("".join("\t.db "+",".join(map(str,MAZE[i:i+16]))+"\n" for i in range(0,256,16))); del T["maze"]; open(sys.argv[2],"w").write("".join(c_table(k,v) for k,v in T.items()))
else:
    low=False; o=""
    for k,v in T.items():
        if k in("spr_ufo","landz"): low=k=="spr_ufo"
        o+=c_table(k,v,'const __attribute__((used'+(',section(".low")' if low else "")+')) unsigned char')
    open(sys.argv[2],"w").write(o)
print("tables",sum(map(len,T.values())))
