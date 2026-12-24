# gen.py OUT : tables and pictures for game.c, all made by the lines below
import sys,math
from common import *
T={}; T["sine"]=SINE; T["maze"]=MAZE; T["font"]=font8()
def au(n): return min(255,round(1789773/28/2/hz(n)-1))
T["tune"]=[au(n) for n in TUNE]; T["bass"]=[au(n) for n in BASS]
def two(art,colour): # rows of squares to points of two bits
    return [[colour.get(c,0) for c in r] for r in art]
def shifted(px,w,s): # s points to the right, w bytes a line
    o=[]
    for r in px:
        r=[0]*s+r; r+=[0]*(w*4-len(r))
        o+=[r[i]<<6|r[i+1]<<4|r[i+2]<<2|r[i+3] for i in range(0,w*4,4)]
    return o
def figures(c): return sum((shifted(two([r for r in m for _ in (0,1)],{"X":c}),3,s) for m in MAN for s in range(4)),[])
ship=[0x18,0x18,0x3C,0x3C,0x7E,0xFF,0xFF,0xDB,0x99,0x18]
T["man"]=figures(1)+ship+[0]*54+figures(2)
U=[".....XXX....","....XXXXX...","...XoXoXoX..",".XXXXXXXXXX.","XXXXXXXXXXXX","XoXXoXXoXXoX",".XXXXXXXXXX.","....XXXX....","............"]
T["ufo"]=sum((shifted(two(U,{"X":1,"o":2}),4,s) for s in range(4)),[])+sum((shifted(two(U,{"X":2,"o":1}),4,s) for s in range(4)),[])
H=[10+6*math.sin(x*math.pi/40)+4*math.sin(x*math.pi*5/80+1)+2*math.sin(x*math.pi*11/80) for x in range(160)]
def hill(x,y): return 0 if y>=H[x] else 3
T["hills"]=sum(([hill(x*4+0,23-y)<<6|hill(x*4+1,23-y)<<4|hill(x*4+2,23-y)<<2|hill(x*4+3,23-y) for x in range(40)] for y in range(24)),[])
o=[]
for y in range(64):
    r=[int(math.floor((x-79.5)*17/(y+6)))&1 for x in range(160)]
    o+=[r[i]<<6|r[i+1]<<4|r[i+2]<<2|r[i+3] for i in range(0,160,4)]+[0]*24
T["landp"]=o; T["landz"]=[round(1400/(y+5))&255 for y in range(64)]; T["landx"]=[0]*64
T["roadz"]=[min(255,round(1400/(i+3)-26)) for i in range(44)]; T["roadw"]=[max(1,round(1+i*.62)) for i in range(44)]
def eight(art,on): 
    o=[]
    for h in (16,12,8,6,4):
        w=8 if h>8 else h; a=scale(art,w,h); b=bits([r.ljust(8,".") if w==8 else ("."*((8-w)//2)+r).ljust(8,".") for r in a],on); o+=b+[0]*(16-h)
    return o
T["car"]=eight(CAR,"#kw"); T["tree"]=eight(TREE,"#w"); T["robot"]=eight(ROBOT,"#r")
T["ph"]=[min(36,round(36*8/(d+2))) for d in range(128)]
open(sys.argv[1],"w").write('\t.segment "RODATA"\n'+"".join(s_table(k,v) for k,v in T.items())); print("tables",sum(map(len,T.values())))
