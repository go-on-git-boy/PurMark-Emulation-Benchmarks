# gen.py OUT.S OUT.h : tables and pictures for game.c, all made by the lines below
import sys,math
from common import *
T={"sine":SINE,"maze":MAZE}; H=[]
RATE=28636360/1820
T["tunel"]=[round(hz(n)*65536/RATE)&255 for n in TUNE]; T["tuneh"]=[round(hz(n)*65536/RATE)>>8 for n in TUNE]
T["bassl"]=[round(hz(n)/2*65536/RATE)&255 for n in BASS]; T["bassh"]=[round(hz(n)/2*65536/RATE)>>8 for n in BASS]
def rgb(r,g,b): return round(r*7/255)|round(g*7/255)<<3|round(b*3/255)<<6
# letters: 8 tables of 256, one for each line. 64, 65: the bar, empty and full
font=[]
for y in range(8):
    r=[0]*256
    for c in range(64):
        g=[0]+glyph(chr(32+c)); r[c]=g[y]
    r[64]=[0,31,0,0,0,31,0,0][y]; r[65]=[0,31,31,31,31,31,0,0][y]; font+=r
# 16 colours for each scene, kept as the colour of the left and of the right point of a byte
SKY,GR1,GR2,WHT,BLK=(110,190,255),(40,150,40),(90,200,60),(255,255,255),(0,0,0)
PAL=[[BLK,SKY,GR1,GR2,WHT,(150,150,170),(230,40,40),(255,220,60),(60,90,230),(255,140,40),(200,225,255)],
 [BLK,SKY,GR1,GR2,WHT,(90,90,100),(110,110,120),(220,40,40),(255,220,60),(60,90,230),(160,220,255),(20,20,20),(10,90,20),(120,70,30),(140,120,170)],
 [BLK,(20,20,90),(90,200,60),(140,80,30),(100,50,20),(255,140,60),(90,180,255),(255,230,80),(255,110,150),WHT,(40,40,140)],
 [BLK,(40,40,70),(70,70,110),(90,80,70),(130,110,90),(220,130,60),(170,90,40),(60,180,160),(30,120,110),(130,70,30),(90,45,20),(30,100,90),(15,65,60),(210,215,230),(230,30,30),(255,230,80)]]
pals=[]
for p in PAL:
    q=[rgb(*c) for c in p]+[0]*16; pals+=[q[v>>4] for v in range(256)]+[q[v&15] for v in range(256)]
# pictures: a point a byte, 0 is see-through. picw, pich, piclo, pichi
P=[];blob=bytearray()
def add(rows,key):
    w=max(len(r) for r in rows); P.append((len(blob),w,len(rows)))
    for r in rows: blob.extend(key.get(c,0) for c in r.ljust(w,"."))
def name(n): H.append(f"#define {n} {len(P)}\n")
U=["....333.....","...33333....","..3322233...",".1111111111.","111111111111","123112211321","..11111111.."]
name("I_UFO"); add(U,{"1":5,"2":6,"3":10}); add(U,{"1":7,"2":6,"3":4})
S=[".......11.......",".......11.......","......1331......",".....112211.....","...1111221111...","1111111221111111","1111.112211.1111","11.....33.....11"]
name("I_SHIP"); add(S,{"1":6,"2":7,"3":9}); add(S,{"1":4,"2":8,"3":9}); add(S,{"1":9,"2":4,"3":7})
name("I_CLOUD")
def cl(x,y): return "1" if min(((x-cx)/r)**2+((y-cy)/(r*.8))**2 for cx,cy,r in ((6,5,4),(12,4,4.5),(18,5,4)))<1 else "."
add(["".join(cl(x,y) for x in range(23)) for y in range(8)],{"1":4})
name("I_MAN")
for f in range(8):
    m=MAN[f&3]; add([r[::-1] for r in m] if f>3 else m,{"X":255})
CS=((20,18),(14,13),(10,9),(7,6),(4,4)); T["cw"]=[a for a,b in CS]; H.append(f"#define CSIZES {len(CS)}\n")
def crop(a):
    while set(a[-1])<={"."}: a=a[:-1]
    while set(a[0])<={"."}: a=a[1:]
    return a
name("I_CAR")
for body in (7,8,9):
    for w,h in CS: add(crop(scale(CAR,w,h)),{"#":body,"c":10,"y":8 if body!=8 else 4,"w":4,"k":11})
name("I_TREE")
for w,h in CS: add(scale(TREE,w,h),{"#":12,"w":13})
RS=((30,30),(22,22),(16,16),(11,11),(7,7)); T["rw"]=[a for a,b in RS]
name("I_ROB")
for w,h in RS: add(scale(ROBOT,w,h),{"#":13,"r":14,"y":15})
T["piclo"]=[p[0]&255 for p in P]; T["pichi"]=[p[0]>>8 for p in P]; T["picw"]=[p[1] for p in P]; T["pich"]=[p[2] for p in P]; T["pic"]=list(blob)
T["ph"]=[min(26,max(1,round(26*8/(d+2)))) for d in range(128)]
T["brick"]=[0]+[max(1,round(128/h)) for h in range(1,27)]
T["landz"]=[round(700/(y+3))&255 for y in range(26)]; ls=[round(13*256/(y+3)*.9) for y in range(26)]; T["landl"]=[v&255 for v in ls]; T["landh"]=[v>>8 for v in ls]
T["roadz"]=[min(255,round(980/(i+3)-26)) for i in range(32)]; T["roadw"]=[max(1,round(1+i*1.35)) for i in range(32)]
hl=[round(3.5+2.5*math.sin(x*math.pi/32)+1.5*math.sin(x*math.pi*5/64+1)) for x in range(128)]; T["hill"]=hl
def tab(n,v,al=0): return f"\t.global {n}\n"+(f"\t.balign {al}\n" if al else "")+f"{n}:\n"+"".join("\t.byte "+",".join(str(int(x)&255) for x in v[i:i+32])+"\n" for i in range(0,len(v),32))
open(sys.argv[1],"w").write('\t.section .progmem.gcc_sw_table,"a",@progbits\n'+tab("font",font,256)+tab("pals",pals,256)+"".join(tab(k,v) for k,v in T.items())+"\t.balign 2\n")
open(sys.argv[2],"w").write("".join(H)+"".join(f"extern const {'s8' if k=='sine' else 'u8'} {k}[{len(v)}] PROGMEM;\n" for k,v in T.items() if k not in("sine","maze")))
print("pictures",len(blob),"tables",sum(map(len,T.values())))
