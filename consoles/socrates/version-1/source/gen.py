# gen.py PW PH NS RL FORMAT > data.c : the tables and the pictures. Own drawings, made by the lines below
# PW PH: the picture in points, NS: strips across, RL: lines of the road, FORMAT 1: a bit a point (mask and picture in turn), 8: a byte a point (255 = nothing)
import math,random,sys
from PIL import Image,ImageDraw
PW,PH,NS,RL=map(int,sys.argv[1:5]); F=sys.argv[5]; ALIGN=len(sys.argv)>6 and sys.argv[6]=="lsb"
R=random.Random(64); o=['#include "plat.h"']
MOVED=("font8","hill","scale1","race_z",*(("sine",) if "HUDFONT" in __import__("os").environ else ()))  # these may go to another place in memory
def tab(t,name,v,dim=""):
    if name in MOVED: o.append("#ifdef MOVE\n#pragma rodata-name(push,\"MOVED\")\n#endif")
    o.append(f"CONST {t} {name}[{dim or len(v)}]={{"+",".join(map(str,v))+"};")
    if name in MOVED: o.append("#ifdef MOVE\n#pragma rodata-name(pop)\n#endif")
tab("s8","sine",[round(127*math.sin(i*math.pi/128)) for i in range(256)])
MZ=["1111111111111111","1000000100000001","1000000100000001","1000200000020001","1000000100000001","1110111110111011","1000000300000001","1000000300000001","1003000000030001","1000000300000001","1000000300000001","1110111110111011","1000000200000001","1000000000000001","1000000200000001","1111111111111111"]
tab("u8","maze",[int(c) for r in MZ for c in r])
H=lambda d:min(80,max(2,round(80*140/max(d,1))))
tab("u8","gauge",[H(i*8+4) for i in range(128)]+[H(i*32+16) for i in range(128)])
tab("u16","ray",[min(65535 if i==0 else round(256/abs(math.sin(i*math.pi/512))),0x7000) for i in range(257)])
tab("u8","fish",[min(255,round(256*math.cos(((x+.5)/NS*128-64)*math.pi/512))) for x in range(NS)])
SX=[-20,20,0,0,-8,8,0]; SY=[2,2,-12,5,-3,-3,-3]
DIRS=16 if PW<100 else 64
tab("s8","ship",[v for a in range(DIRS) for x,y in zip(SX,SY) for c,d in ((math.cos(a*2*math.pi/DIRS),math.sin(a*2*math.pi/DIRS)),) for v in (round(x*c-y*d),round(x*d+y*c))])
tab("u8","scale1",[min(255,4000//max(1,i*2+1)) for i in range(136)])
tab("u8","hill",[max(2,round(24+12*math.sin(i*math.pi/64+1)+9*math.sin(i*math.pi/32+3)+5*math.sin(i*3*math.pi/64))) for i in range(256)])
V=[min(95,round(l*95/(RL-1))) for l in range(RL)]
tab("u8","race_v",V); tab("u8","race_z",[round(2600/(v+6))&255 for v in V]); tab("u8","race_w",[min(255,round((v+4)*52/64*PW/256)) for v in V])
NOTES=[0,7,12,7,15,12,7,3,-4,3,8,3,12,8,3,0,-2,5,10,5,14,10,5,2,-5,2,7,2,11,7,2,-1]; BASS=[0,0,-4,-4,-2,-2,-5,-5]
tab("u8","tune",[n+12 for n in NOTES]); tab("u8","bassline",[n+12 for n in BASS])
# ---- pictures, drawn large on 256 by 256 and made small
COL={'k':(0,0,0),'w':(255,255,255),'r':(210,40,40),'y':(250,220,60),'b':(60,90,220),'o':(240,150,40),'g':(20,120,40),'G':(80,190,70),'a':(110,110,120),'l':(180,180,190),'n':(130,80,40),'s':(150,200,250),'m':(100,150,235),'d':(60,90,190),'p':(170,70,190),'c':(60,200,220)}
ORDER="kwrybogGalnsmdpc"; PAL=[COL[c] for c in ORDER]
def cv(): im=Image.new("RGBA",(256,256)); d=ImageDraw.Draw(im); return im,(lambda k,*q:d.rectangle(q,fill=COL[k])),(lambda k,*q:d.ellipse(q,fill=COL[k])),(lambda k,*q:d.polygon(q,fill=COL[k]))
def man(step,left):
    im,r,e,p=cv(); a=(0,44,0,-44)[step]; e('r',40,6,216,150); e('w',62,40,124,96); e('w',132,40,194,96); dx=-14 if left else 14
    r('k',82+dx,54,104+dx,86); r('k',152+dx,54,174+dx,86); r('k',90,112,166,124); r('r',62,134,194,196); r('r',10,136-a//2,58,164-a//2); r('r',198,136+a//2,246,164+a//2)
    p('b',(80,190),(124,190),(112+a,250),(64+a,250)); p('b',(132,190),(176,190),(192-a,250),(144-a,250)); return im
def car():
    im,r,e,p=cv(); r('k',14,170,66,254); r('k',190,170,242,254); p('r',(44,110),(78,20),(178,20),(212,110)); p('s',(70,104),(94,40),(162,40),(186,104)); r('r',8,104,248,214); r('y',20,130,66,164); r('y',190,130,236,164); r('k',90,136,166,168); r('w',100,180,156,200); r('l',8,202,248,216); return im
def tree():
    im,r,e,p=cv(); r('n',108,150,148,255)
    for x,y,q in ((128,66,64),(70,116,62),(186,116,62),(128,136,56)): e('g',x-q,y-q,x+q,y+q)
    for x,y,q in ((110,50,30),(56,100,28),(176,96,28),(120,120,24)): e('G',x-q,y-q,x+q,y+q)
    return im
def robot():
    im,r,e,p=cv(); r('l',76,0,180,64); r('y',88,20,120,42); r('y',136,20,168,42); r('k',116,64,140,76); r('a',44,76,212,168); r('k',92,92,164,136); r('r',112,102,144,126); r('l',4,76,38,176); r('l',218,76,252,176); r('l',60,168,112,244); r('l',144,168,196,244); r('k',44,236,116,255); r('k',140,236,212,255); return im
def shot(): im,r,e,p=cv(); e('o',10,10,246,246); e('y',50,50,206,206); e('w',90,90,166,166); return im
def blast():
    im,r,e,p=cv()
    for c,q in (('r',124),('y',86),('w',46)): p(c,*[(128+(q if i%2 else q*.55)*math.cos(i*math.pi/9),128+(q if i%2 else q*.55)*math.sin(i*math.pi/9)) for i in range(18)])
    return im
def cloud(): im,r,e,p=cv(); e('w',0,90,110,250); e('w',50,10,170,240); e('w',130,60,254,250); return im
def sun(): im,r,e,p=cv(); e('y',4,4,252,252); return im
LIST=[("MAN",[(man(s,f),16,20) for f in (0,1) for s in range(4)]),("CAR",[(car(),w,h) for w,h in ((48,32),(28,18),(16,10),(8,6))]),("TREE",[(tree(),w,h) for w,h in ((44,44),(28,28),(16,16),(8,8))]),("ROBOT",[(robot(),w,h) for w,h in ((48,64),(28,38),(16,20))]),("SHOT",[(shot(),w,w) for w in (16,8)]),("BLAST",[(blast(),24,20)]),("CLOUD",[(cloud(),40,14)]),("SUN",[(sun(),20,20)])]
def small(im,w,h):
    im=im.resize((w,h),Image.BOX); g=[[None]*w for y in range(h)]
    for y in range(h):
        for x in range(w):
            q=im.getpixel((x,y))
            if q[3]>=120: g[y][x]=min(range(16),key=lambda i:sum((a-b)**2 for a,b in zip(PAL[i],[c*255//max(1,q[3]) if 0 else c for c in q[:3]])))
    return g
LIGHT={'k':0,'w':4,'r':2,'y':4,'b':0,'o':3,'g':1,'G':3,'a':1,'l':3,'n':1,'s':2,'m':2,'d':1,'p':2,'c':3}
def dot(c,x,y): v=LIGHT[ORDER[c]]; return v==4 or (v==3 and not (x&1 and y&1)) or (v==2 and (x+y)&1) or (v==1 and (not x&1) and (not y&1))
data=[]; off=[]; ws=[]; hs=[]; n=0; hdr=[]
# the pages of the cartridge: which pictures go into which. COL16: the console's number of each colour, black is 8 (0 = nothing there)
import os
NEED={0:"",1:"BLAST CLOUD SUN",2:"CAR TREE",3:"MAN",4:"ROBOT SHOT"}[int(os.environ["PG"])].split(); COL16=dict(k=8,w=9,r=5,y=7,b=3,o=6,g=4,G=10,a=11,l=12,n=13,s=14,m=3,d=3,p=1,c=2)
for name,l in LIST:
    hdr.append(f"#define S_{name} {n}")
    for im,w,h in l:
        w=max(3,round(w*PW/256)); h=max(3,round(h*PH/160)); g=small(im,w,h); off.append(len(data)); 
        if F=="1":
            wb=(w+7)//8; W=wb*8; edge=PW>100
            for y in range(h):
                for b in range(wb):
                    m=v=0
                    for i in range(8):
                        x=b*8+i; s=x<w and g[y][x] is not None; k=(1<<i) if ALIGN else 128>>i
                        if s and (dot(g[y][x],x,y) if w>11 or edge and PH>99 else g[y][x]): v|=k
                        near=s or (edge and any(0<=x+a<w and 0<=y+c<h and g[y+c][x+a] is not None for a,c in ((1,0),(-1,0),(0,1),(0,-1))))
                        if not near: m|=k
                    data+= [m,v]
        elif F=="4":  # words: the mask, then the four planes
            for y in range(h):
                for b in range((w+15)//16):
                    q=[g[y][x] if x<w else None for x in range(b*16,b*16+16)]; data.append(sum(32768>>i for i in range(16) if q[i] is None))
                    for k in range(4): data.append(sum(32768>>i for i in range(16) if q[i] is not None and q[i]>>k&1))
        else:  # two points a byte, the left one low; then the same moved by a point
            for q in (0,1):
                for y in range(h if name in NEED else 0):
                    r=[0]*q+[0 if c is None else COL16[ORDER[c]] for c in g[y]]; r+=[0]*(len(r)&1); data+=[r[i]|r[i+1]<<4 for i in range(0,len(r),2)]
        if n==(0): pass
        ws.append(w); hs.append(h)
        if name in ("MAN","BLAST","CLOUD") and im is l[0][0]: hdr+= [f"#define {name}_W {w}",f"#define {name}_H {h}"]
        n+=1
tab("u16" if F=="4" else "u8","spr_data",data or [0]); tab("u16","spr_off",off); tab("u8","spr_w",ws); tab("u8","spr_h",hs)
open("sprites.h","w").write("\n".join(hdr)+"\n#define NSPR %d\n"%n+"extern CONST "+("u16" if F=="4" else "u8")+" spr_data[]; extern CONST u8 spr_w[],spr_h[]; extern CONST u16 spr_off[]; extern CONST u8 font8[512],tune[32],bassline[8];\n")
exec(open("letters.py").read().split("print(")[0])
# letters, 8 lines of 8 bits, the highest bit on the left (or the lowest)
def rows(c): r=[0]+[int(h,16)<<2 for h in L[c].split()]; r=[v|v>>1 if c not in 'MNW#%&@$' and PW>=200 and "THIN" not in __import__("os").environ else v for v in r]; return [int(f"{v:08b}"[::-1],2) for v in r] if ALIGN else r
if PW>=100 and PH>=100 or "FONT" in __import__("os").environ: tab("u8","font8",[v for i in (range(33,56) if "HUDFONT" in __import__("os").environ else range(64)) for v in rows(chr(32+i))])
print("\n".join(o))
