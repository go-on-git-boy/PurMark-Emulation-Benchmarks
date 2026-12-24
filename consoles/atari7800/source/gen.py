# gen.py OUT.s : tables and pictures for game.c, all made by the lines below. The part from 9000 to FFF7 is laid out here
import sys,math
from common import *
T={}; T["sine"]=SINE; T["maze"]=MAZE; mem=bytearray(b'\0'*0x6FF8)
def at(a,v): 
    for i,x in enumerate(v): mem[a-0x9000+i]=x&255
# two voices of the sound chip: the nearest of its few notes
def tia(f,kinds): return min(((abs(math.log(31440/k/(d+1)/f)),c,d) for c,k in kinds for d in range(32)))[1:]
t=[tia(hz(n),((4,2),(12,6),(6,31))) for n in TUNE]; T["tunec"]=[c for c,d in t]; T["tunef"]=[d for c,d in t]; T["bassf"]=[tia(hz(n)/2,((6,31),))[1] for n in BASS]
def px4(rows): return [[r[i]<<6|r[i+1]<<4|r[i+2]<<2|r[i+3] for i in range(0,len(r),4)] for r in rows]
def pages(base,lo,rows): # line 0 on the highest page
    n=len(rows)
    for y,r in enumerate(rows): at(((base+n-1-y)<<8)+lo,r)
def two(art,m): return [[m.get(c,0) for c in r] for r in art]
def tall(a,h=16): return a+[[0]*len(a[0])]*(h-len(a))
C0=0xC0
for k in range(8):
    m=MAN[k&3]; m=["".join(c*2 for c in r) for r in m for _ in (0,1)]
    m=[r[::-1] if k>3 else r for r in m]; pages(C0,k*4,px4(two(m,{"X":1+(k&1)})))
pages(C0,32,px4(tall(two(["......3333......","....33333333....","...3322332233...","..111111111111..",".11111111111111.","1111111111111111","1231123112311231",".11111111111111.","....11111111...."],{"1":1,"2":2,"3":3}))))
pages(C0,36,px4(tall(two([".......11.......",".......11.......","......1331......","......1331......",".....112211.....","...1111221111...",".11111122111111.","1111111221111111","1111.112211.1111","11.....22.....11",".......33......."],{"1":1,"2":2,"3":3}))))
fl=[[1]*32,[1]*32,[2 if x%5 else 1 for x in range(32)],[2 if (x*7)%11>2 else 3 for x in range(32)],[2 if x%7 else 0 for x in range(32)],[2 if x%3==0 else 0 for x in range(32)]]
pages(C0,44,[r[:4] for r in px4([[0]*32]*11+[r[:16]+r[:16] for r in fl][:5])])
at((C0<<8)+44,[]) # the floor is 8 bytes wide: its second half follows
for y in range(16):
    a=((C0+15-y)<<8)+44; r=[mem[a-0x9000+i] for i in range(4)]
cl=[[1 if ((x-16)/15)**2+((y-6)/5.5)**2+.25*math.sin(x*.9)<1 else 0 for x in range(32)] for y in range(16)]
pages(C0,48,px4(cl))
def sized(art,m,lo):
    for (w,h,b),o in zip(((16,16,4),(12,12,3),(8,8,2),(8,6,2),(4,4,1)),(0,4,7,9,11)):
        a=scale(art,w if h!=6 else 6,h); a=[r.center(w,".") for r in a]; pages(C0,lo+o,px4(tall(two(a,m))))
sized(CAR,{"#":1,"c":2,"y":3,"w":3,"k":2},64); sized(TREE,{"#":1,"w":3},80); 
sized(ROBOT,{"#":1,"y":2,"r":3},96)
for y in range(16): # 8 bytes of floor at 56
    s=mem[((C0+15-y)<<8)+44-0x9000:((C0+15-y)<<8)+48-0x9000]; at(((C0+15-y)<<8)+56,bytes(s)+bytes(s))
# letters: 8 pages from B0, 320 points; 64 empty bar, 65 full bar
f=font8(1)
for c in range(64):
    for y in range(8): at(((0xB0+7-y)<<8)+c,[f[c*8+y]])
for y in range(8): at(((0xB0+7-y)<<8)+64,[255 if y in(2,5) else 0,255 if 1<y<6 else 0])
# signs of the maze: 8 pages from A0: 4 sorts of 16, 64 ceiling, 65 floor
for g in range(4):
    a,b=((1,0),(2,0),(1,2),(2,1))[g]
    for k in range(16):
        for y in range(8):
            n=k%8+1; w=y>=8-n if k<8 else y<n; br=[b,a,a,a,b,a,a,a][y]; r=[br]*4
            if y in(1,2,3): r[3]=b
            if y in(5,6,7): r[1]=b
            if not w: r=[0]*4 if k<8 else [3 if (x+y)&1 else 0 for x in range(4)]
            at(((0xA0+7-y)<<8)+g*16+k,px4([r])[0])
for y in range(8): at(((0xA0+7-y)<<8)+64,[0,0x33 if y&1 else 0xCC])
# grass: two pages with the same
at(0x9800,[0x55]*32); at(0x9900,[0x55]*32)
# road: 44 widths, with the line in the middle and without; two pages each
W=[max(1,round(1+i*.325)) for i in range(44)]; lo=[];hi=[];pos=[0xEE,0]
for v in range(2):
    for i in range(44):
        n=W[i]*2; w=W[i]*4; r=[1]*(w*2)
        for x in range(min(4,max(1,w//9))): r[x]=r[-1-x]=2
        if v:
            for x in range(max(1,w//24)): r[w-1-x]=r[w+x]=2
        b=px4([r])[0]
        if pos[1]+n>256: pos=[pos[0]+2,0]
        at((pos[0]<<8)+pos[1],b); at((pos[0]+1<<8)+pos[1],b); lo.append(pos[1]); hi.append(pos[0]); pos[1]+=n
assert pos[0]<=0xFC,hex(pos[0]); T["roadlo"]=lo; T["roadhi"]=hi; T["roadwb"]=[2*w for w in W]; T["roadw"]=[w*4 for w in W]
T["roadz"]=[min(255,round(1400/(i+3)-26)) for i in range(44)]
# land: 64 lines, two sorts, and a list for each
D0=0xD000; E=0xE800; dl=[];dh=[]
for v in range(2):
    for y in range(64):
        r=[1+((int(math.floor((x-79.5)*17/(y+6)))+v)&1) for x in range(160)]; a=D0+(v*64+y)*40; at(a,px4([r])[0]); l=E+(v*64+y)*10
        at(l,[a&255,0xE0|12,a>>8,0,(a+20)&255,0xE0|12,(a+20)>>8,80,0,0]); dl.append(l&255); dh.append(l>>8)
T["landdlo"]=dl; T["landdhi"]=dh; T["landz"]=[round(1400/(y+5))&255 for y in range(64)]
T["ph"]=[min(64,round(64*8/(d+3))) for d in range(128)]
T["pals"]=[0x0F,0x0F,0x0F, 0x1C,0x36,0x0F, 0x06,0x0F,0x9C, 0xC8,0x0A,0x44, 0x34,0x26,0x04, 0x1A,0x86,0x0E, 0x9C,0x0F,0x46, 0xC2,0xC9,0x24]
open(sys.argv[1],"w").write('\t.segment "RODATA"\n'+"".join(s_table(k,v) for k,v in T.items())+'\t.segment "PICS"\n'+"".join("\t.byte "+",".join(map(str,mem[i:i+32]))+"\n" for i in range(0,len(mem),32))); print("tables",sum(map(len,T.values())))
