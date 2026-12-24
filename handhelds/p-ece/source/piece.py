# piece.py OUT.pfi [CHECK] [ONLY] : the P/ECE. ONLY 0 to 3 repeats one scene without an end, for measuring
# The processor draws every point itself, one byte each with 49 shades; on the way to the display they become patterns of its four greys.
import sys,os,math,struct
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,"gcom_"))
import numpy as np
from PIL import Image
from asm import assemble,image
import s1c33,art
from common import *
from logic import LOGIC
CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else 0x54BA6B7B; ONLY=int(sys.argv[3]) if len(sys.argv)>3 else 9
SCENES=("FLIGHT","RACE","CROWD","BATTLE")
W,H,HZ,SEE=128,88,32,79; G=H-HZ; NR=64; HZT=60; PACE=eval(os.environ.get('PACE','[2,2,2,2]')); LONG=[630//p for p in PACE]; MID=40; NT,NU,NC,NM,NB,DEEP=knob('NT',32),knob('NU',8),knob('NC',8),knob('NM',64),4,knob('DEEP',60)
T=tables(W,H,HZ,0,fov=64); T.pop("land"); near=7.0; K=(G-1)*near; dist=lambda z: near+(63-z)*VIEW
# ---------------------------------------------------------------- pictures: 0 light to 48 dark
rng=np.random.default_rng(7)
def noise(n):
    v=np.zeros((n,n))
    for f in(4,8,16,32,64):
        g=rng.random((f,f)); i=np.arange(n)*f/n; a=i.astype(int); t=i-a; t=t*t*(3-2*t); g=np.pad(g,((0,1),(0,1)),"wrap")
        u=g[a][:,a]*(1-t)[None]+g[a][:,a+1]*t[None]; d=g[a+1][:,a]*(1-t)[None]+g[a+1][:,a+1]*t[None]; v+=(u*(1-t)[:,None]+d*t[:,None]-.5)/f**.5
    return v
NZ=noise(256); NZ/=NZ.std(); by=lambda a:np.clip(np.rint(a),0,48).astype("uint8")
def soft(a,h,v): # as seen from afar: h points and v lines become one
    q=a.astype(float)
    for ax,n in((1,h),(0,v)): n=min(n,q.shape[ax]); q=sum(np.roll(q,i-n//2,ax) for i in range(n))/n
    return q
def levels(a,n,light): return [by(soft(a,1<<m,[1,2,8,32,64][m])*(1-.13*m)+light*.13*m) for m in range(n)]
data={}
x=np.arange(256); sky=[]
for s in(0,1):
    a=np.zeros((HZ,256))
    for y in range(HZ): a[y]=(17-17*y/HZ if s==0 else 3+9*y/HZ)+NZ[(y*5)%256]*(1.6 if s==0 else 1.0)
    for k,(hh,pen) in enumerate(((21,15),(12,27))):
        t=HZ-hh*(.6+.25*np.sin(x*2*math.pi/256*(3+2*k)+k+s*2)+.13*np.sin(x*2*math.pi/256*(8+3*k)+s)+.07*np.sin(x*2*math.pi/256*(21+k)))
        sl=np.roll(t,-2)-np.roll(t,2)
        for y in range(HZ): m=y>=t; a[y][m]=(pen+np.clip(sl*3,-6,9)+NZ[(y*9+90*k)%256]*2)[m]; a[y][m&(y<t+1)]=pen+13
    sky.append(by(a))
data["SKYT"]=np.stack(sky)
yy,xx=np.mgrid[0:64,0:256]; wrap=NZ[(yy*4)%256,xx]; fine=NZ[(yy*4+128)%256,(xx*3)%256]
f=((xx//16)+(yy//32))&1; e=((xx%16)==0)|((yy%32)<2); a=np.where(f==1,5,27)+wrap*2.5+fine*2; a[e]=36; TX=levels(a,5,12)          # fields
a=np.where((yy//32)&1,20,12)+wrap*3+fine*3.5; GR=levels(a,4,14)                                                                        # grass
u=np.abs(xx-128+.5); a=31+fine*2+wrap; a=np.where(u>50,np.where((yy//16)&1,2,40),a); a[(u>46)&(u<49)]=3; a[(u<2)&((yy//32)==0)]=2; a[u>58]=44; RD=levels(a,4,18)
data["LANDT"]=np.stack(TX+GR+RD); LGRASS,LROAD=5,9
f=((xx//32)+(yy//32))&1; a=np.where(f==1,4,18)+wrap*2+fine*1.5; a[((xx%32)==0)|((yy%32)==0)]=32; c=((xx%64-32)**2+(yy%64-32)**2)**.5; a[(c>10)&(c<11.6)]=32; data["FLOORT"]=by(a)
a=np.zeros((H,W)); Y,X=np.mgrid[0:H,0:W]
a=np.where(Y<MID,46-22*(1-Y/MID),42-26*(Y-MID)/(H-MID))+NZ[(Y*6)%256,X]*2; a[SEE:]=48; data["HALLT"]=by(a)
# walls: columns of 32 points, twice each because two columns of the display get one ray; two sides, five distances
wall=[]
for m in range(5):
    for s in(0,1):
        q=np.mgrid[0:32,0:32][0]; c=np.mgrid[0:32,0:32][1]; r=q//8; b=(c+(r%2)*8)%16; edge=((q%8)==0)|(b==0)
        v=np.where(edge,40,np.where(((q%8)==1)|(b==1),3,9)+NZ[(q*8)%256,(c*8+r*40)%256]*3+((r*5+(c+(r%2)*8)//16*3)%4)*2.2)+s*9
        v=soft(v,1+m//2,1+m//2)*(1-.17*m)+44*.17*m; wall.append(np.repeat(by(v).T.reshape(-1),2))
data["WALLT"]=np.concatenate(wall)
# things in front: 255 lets through what is behind
PIC={}; SPR=bytearray(); SPT=[]
def thing(name,im,w,line=1):
    a=np.array(im.resize((w,w),Image.LANCZOS if w>=24 else Image.BOX)).astype(int); on=a[...,3]>127; l=(a[...,0]*3+a[...,1]*6+a[...,2])/10
    s=np.sort(l[on]); lo,hi=s[len(s)//25],s[-1-len(s)//25]; q=40-40*np.clip((l-lo)/max(1,hi-lo),0,1)**.8; q=np.rint(q/16)*16 if w<45 else q; p=np.pad(on,1) # small things only in whole greys, so that they stand out
    if w>7 and line: q[on&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])]=48
    put(name,np.where(on,by(q),255))
def put(name,q):
    c=np.where((q<255).any(0))[0]; m=min(c[0],q.shape[1]-1-c[-1]); q=q[:,m:q.shape[1]-m]; r=np.where((q<255).any(1))[0]; q=q[r[0]:]
    PIC[name]=(len(SPT),q); SPT.append((q.shape[1],q.shape[0],len(SPR))); SPR.extend(q.astype("uint8").tobytes())
S8=[round(118*7/dist(8*i+5)) for i in range(8)]
for i,b in enumerate((24,12,0,-12,-24)): thing(f"ship{i}",art.ship(b),42)
for i in range(8): thing(f"ufo{i}",art.ufo() if i&1 else art.foe(),max(6,round(S8[i]*.42)))
for i in range(8): thing(f"tree{i}",art.tree(),max(8,round(S8[i]*.62)))
for i in range(8): thing(f"car{i}",art.car(),max(6,round(S8[i]*.46)))
thing("me",art.car(),42); T["TALL"]=[255]+[max(1,min(255,round(1150/n))) for n in range(1,256)]
RS=[max(6,min(66,round(2*T["TALL"][min(255,4*(4*i+4))]*.72))) for i in range(16)]
for i,n in enumerate(RS): thing(f"rob{i}",art.robot(),n)
for k in range(4): thing(f"man{k}",art.critter(k),17)
for k in range(4): thing(f"fan{k}",art.crystal(k),14)
def burst():
    im,d=art.canvas()
    for r,c,o in((31,"402010",0),(23,"ff8020",.2),(14,"ffffd0",.4)): d.polygon([(256+8*r*(1 if k&1 else .55)*math.cos(k*math.pi/9+o),256+8*r*(1 if k&1 else .55)*math.sin(k*math.pi/9+o)) for k in range(18)],fill=art.rgb(c))
    return im
thing("boom",burst(),28); thing("shot",art.spark(),9); thing("dot",art.flake(),6)
yy,xx=np.mgrid[0:16,0:44]; c=np.zeros((16,44),bool)
for p,q,r in((9,10,5),(17,7,6),(27,7,6),(34,10,5),(22,11,6)): c|=(xx-p)**2+(yy-q)**2<=r*r
c[14:]=False; p=np.pad(c,1); inn=p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:]; put("cloud",np.where(c,np.where(inn,np.clip(yy*.9-2,0,12),30),255))
data["SPRT"]=np.frombuffer(bytes(SPR),"uint8")
# letters, 5 by 7, drawn here
CH=" 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.-"
FL="""..... .###. ..#.. .###. ####. ...#. ##### .###. ##### .###. .###. .###. ####. .###. ####. ##### ##### .###. #...# .###. ..### #...# #.... #...# #...# .###. ####. .###. ####. .#### ##### #...# #...# #...# #...# #...# ##### ..... .....
..... #...# .##.. #...# ....# ..##. #.... #.... ....# #...# #...# #...# #...# #...# #...# #.... #.... #...# #...# ..#.. ...#. #..#. #.... ##.## ##..# #...# #...# #...# #...# #.... ..#.. #...# #...# #...# #...# #...# ....# ..... .....
..... #..## ..#.. ....# ....# .#.#. ####. #.... ...#. #...# #...# #...# #...# #.... #...# #.... #.... #.... #...# ..#.. ...#. #.#.. #.... #.#.# #.#.# #...# #...# #...# #...# #.... ..#.. #...# #...# #...# .#.#. .#.#. ...#. ..... .....
..... #.#.# ..#.. ..##. .###. #..#. ....# ####. ..#.. .###. .#### ##### ####. #.... #...# ####. ####. #.### ##### ..#.. ...#. ##... #.... #.#.# #..## #...# ####. #...# ####. .###. ..#.. #...# #...# #.#.# ..#.. ..#.. ..#.. ..... #####
..... ##..# ..#.. .#... ....# ##### ....# #...# ..#.. #...# ....# #...# #...# #.... #...# #.... #.... #...# #...# ..#.. ...#. #.#.. #.... #...# #...# #...# #.... #.#.# #.#.. ....# ..#.. #...# #...# #.#.# .#.#. ..#.. .#... ..... .....
..... #...# ..#.. #.... ....# ...#. #...# #...# .#... #...# ....# #...# #...# #...# #...# #.... #.... #...# #...# ..#.. #..#. #..#. #.... #...# #...# #...# #.... #..#. #..#. ....# ..#.. #...# .#.#. ##.## #...# ..#.. #.... .##.. .....
..... .###. .###. ##### ####. ...#. .###. .###. .#... .###. .###. #...# ####. .###. ####. ##### #.... .#### #...# .###. .##.. #...# ##### #...# #...# .###. #.... .##.# #...# ####. ..#.. .###. ..#.. #...# #...# ..#.. ##### .##.. .....""".split("\n")
FL=[l.split() for l in FL]; assert all(len(l)==len(CH) for l in FL),[len(l) for l in FL]
GLY=[[[FL[r][i][c]=="#" for c in range(5)] for r in range(7)] for i in range(len(CH))]
data["FONT"]=np.array([[sum(1<<c for c in range(5) if g[r][c]) for r in range(7)]+[0] for g in GLY],"uint8")
def word(a,x,y,s,pen,k=1):
    for ch in s:
        g=np.array(GLY[CH.index(ch)]).repeat(k,0).repeat(k,1); h=a[y:y+7*k,x:x+5*k]; h[g]=pen; x+=6*k
strips=[]
for i,n in enumerate(SCENES): a=np.full((H-SEE,W),48,"uint8"); word(a,3,1,n,0); word(a,45,1,f"{i+1}-4",16); a[1:8,69:125]=16; a[2:7,70:124]=48; strips.append(a)
data["STRIPT"]=np.stack(strips)
def paste(a,name,X,Y):
    q=PIC[name][1]; r=a[Y:Y+q.shape[0],X:X+q.shape[1]]; q=q[:r.shape[0],:r.shape[1]]; r[q<255]=q[q<255]
a=np.zeros((H,W),"uint8"); Y0=50; a[:Y0]=np.pad(sky[0],((Y0-HZ,0),(0,0)),"edge")[:,60:60+W]
for y in range(Y0,H): d=(y-Y0+2)/(H-Y0+2)*55; du=55/d; m=min(4,max(0,round(math.log2(du)))); a[y]=TX[m][int(K/d*4)%64][((np.arange(W)-64)*du).astype(int)%256]
paste(a,"cloud",4,20); paste(a,"cloud",84,24); paste(a,"tree5",4,45); paste(a,"tree4",110,46); paste(a,"ship2",45,38); paste(a,"car6",78,57); paste(a,"man1",18,60); paste(a,"man3",36,61); paste(a,"rob4",104,56)
a[0:26]=48; a[2]=0; a[24]=0; word(a,35,5,"P-ECE",0,2); a[20:22]=48; b=np.zeros((9,W),"uint8")+0; word(b,13,1,"CORE BENCHMARK 2.0",48); a[25:34]=b
a[77:]=48; word(a,10,79,"42 SECONDS NO KEYS",0); a[19:23]=48; data["PAGET"]=a
a=np.zeros((H,W),"uint8"); a[:9]=48; word(a,3,1,"RESULT",0); word(a,60,1,"VERSION 2.0",0); a[79:]=48; word(a,7,80,"42 SECONDS IS RIGHT",0); data["ENDT"]=a
if "PICS" in os.environ: # to look at
    o=Image.new("L",(256*4,1100),200); y=0
    for k in("SKYT","LANDT","FLOORT","HALLT","PAGET","ENDT"):
        q=data[k]; q=q if q.ndim==3 else q[None]
        for i,p in enumerate(q): o.paste(Image.fromarray(255-p*5),(i%4*256,y+i//4*(p.shape[0]+4)))
        y+=(len(q)+3)//4*(p.shape[0]+4)
    X=0; y+=90
    for n,(i,q) in PIC.items():
        if X+q.shape[1]>1020: X=0; y+=80
        o.paste(Image.fromarray(np.where(q==255,200,255-q*5).astype("uint8")),(X,y-q.shape[0])); X+=q.shape[1]+3
    o.save(os.environ["PICS"])
# ---------------------------------------------------------------- tables and program
SX={}; TXT=[]
def say(s):
    if s not in SX: SX[s]=len(TXT); TXT.extend(CH.index(c) for c in s)
    return f"{len(s)},{SX[s]}"
RES=f"cover(1); text(3,12,{say('SLOWEST SECOND')})\n"
for k,n in enumerate(SCENES): RES+=f"    text(3,{21+9*k},{say(n)}); two(lowest[{k}]); hexa(51,{21+9*k},num); text(69,{21+9*k},{say('PICTURES')})\n"
RES+=f"    text(3,59,{say('CHECK')}); hexa(51,59,c0); hexa(63,59,c1); hexa(75,59,c2); hexa(87,59,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(3,69,{say('AS IT SHOULD BE')})\n    else: text(3,69,{say('NOT AS IT SHOULD BE')})"
i=lambda n:PIC[n][0]
C=dict(SEE=SEE,ALL=H,W=W,H=H,HZ=HZ,CX=W//2+32,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=10,REACH=88,SHY=32+72,FOOT=11,NC=NC,NM=NM,NF=6,NB=NB,NR=NR,DEEP=DEEP,MID=MID,ONLY=ONLY,LEFTM=8,RIGHTM=120,TOPM=16,LOWM=77,NEAR=8,NOISE=24,HZT=HZT,
    **{f"E{k}":CHECK>>(24-8*k)&255 for k in range(4)},**{"P_"+n:v[0] for n,v in PIC.items()},P_ship=i("ship0"),P_fan=i("fan0"))
tab=dict(T); [tab.pop(k) for k in("RAY","FC")]
DU=[round(256*(G-1)/(d+1)) for d in range(G)]
tab.update(UFO=[i(f"ufo{k}") for k in range(8)],TREE=[i(f"tree{k}") for k in range(8)],CAR=[i(f"car{k}") for k in range(8)],ROBOT=[i(f"rob{k}") for k in range(16)],
    CLX=[40,120,200],CLY=[14,20,12],CARZ=[5+56*k//NC for k in range(NC)],UX=[b8(v) for v in(-60,50,-10,20,-35,70,5,-80)][:NU],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(40*(1-k/16)) for k in range(16)],PACE=PACE,BARN=[l//10 for l in LONG],LAPS=[l>>8 for l in LONG],LEFT=[l&255 for l in LONG],TUNEV=[2]*4,
    FANX=[5,30,52,70,95,118],FANY=[18,64,32,76,24,50],BANKED=[2,1,0,1,2,3,4,3],TEXT=TXT,
    VFAR=[round(4*K/(d+.6))%64 for d in range(G)],LV=[min(4,max(0,round(math.log2(v/256)))) for v in DU],LV3=[min(3,max(0,round(math.log2(v/256)))) for v in DU],ROADW=[math.ceil(57*(d+1)/(G-1)) for d in range(G)],WL=[0]+[min(4,int(1150/a/26)) for a in range(1,256)])
rev=lambda v:int(f"{v:08b}"[::-1],2)
words=dict(DUT=("h",DU),WSTEP=("h",[0]+[min(8191,round(16*256/a)) for a in range(1,256)]),PACK=("h",[sum(((v>>(2*b)&3)>>1)<<b|((v>>(2*b)&3)&1)<<(b+8) for b in range(4)) for v in range(256)]),
    INCS=("w",[round(f*2**32/32000) for f in NOTE]+[0]*3),SPTAB=("w",[v for w_,h_,o in SPT for v in (w_|h_<<16,o)]),PAGES=("b",[rev(0xB0|(10+k&15)) for k in range(16)]))
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
DRAW='''
def cover(cv): asm("ld.ub r0,[r15+cover__cv_]\\ncall COPYPAGE")
def text(x,y,n,p):
    lx=x; ly=y
    for ti in range(n): ch=TEXT[p+ti]; letter()
def letter(): asm("call LETTER"); lx+=6
def hexa(x,y,v): lx=x; ly=y; ch=(v>>4)+1; letter(); ch=(v&15)+1; letter()
def fill(fy,fn,fv): pass
def spr(x,y,p): asm("call SPRITE")
def name(): asm("call STRIP")
def land(): asm("call LANDS")
def road_(): asm("call ROADS")
def floor_(): asm("call FLOORS")
def maze_(): asm("call WALLS")
def ray(): asm("call RAYS")
def clear(): pass
def ready(): asm("call CONVERT")
def start(): last=ticks; sc=0
def flip(): asm("call SHOW")
def wait(n):
    while 1:
        tk=ticks-last
        if tk>=n: break
        asm("halt")
    last=last+tk; sc=sc+tk
    if sc>=HZT:
        sc=sc-HZT
        if count<low: low=count
        count=0
def quiet(): vol0=0; vol1=0; hiss=0
def tone(tv):
    if tv>=NOISE: hiss=1; vol0=110-((36-tv)<<2); return
    hiss=0; asm("call PITCH"); vol0=90-((beat&7)<<2); vol1=0
    if beat&31<16: vol1=60-((beat&15)<<1)
'''
src=LOGIC
def change(a,b,n=1):
    global src
    assert src.count(a)==n,(a,src.count(a)); src=src.replace(a,b)
change("ROBOT[z>>4]","ROBOT[z>>2]")
change("&127,CLY","&255,CLY"); change("mid[d]=rh;","mid[d]=rh; mil[d]=rl;"); change("P_fan)","P_fan+((step>>2)+i&3))"); change("P_man1 if (step+i)&2 else P_man0","P_man0+((step>>1)+i&3)")
change("shx=CX+SIN[(step<<1)+64&255]","shx=CX+(SIN[(step<<1)+64&255]<<3)"); change("spr(shx,shy,P_ship)","spr(shx,shy,P_ship+BANKED[(step>>4)&7])")
change("x=(at_c[k]<<2)+34; y=MID+32+mulh(TALL[z],240)","x=fst[k]+at_c[k]+33; y=MID+32+TALL[(z<<2)+2]"); change("if z>8: spr","if z>5: spr")
change("spin=244","spin=252"); change("look-=4","look-=2"); change("look+=4","look+=2")
change("for n in down(WALK): add2(px,pxl,dh,dl); add2(py,pyl,eh,el)","if step&1: add2(px,pxl,dh,dl); add2(py,pyl,eh,el)")
change("a=look+RAY[c]; gh=px; gl=pxl; ih=py; il=pyl; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]; n=0\n","a=look; dh=COSH[a]; dl=COSL[a]; eh=SINH[a]; el=SINL[a]\n")
change("n=mulh(n<<2,FC[c]); hh[c]=TALL[n]; how[c]=((gh&240)!=o); add(n)","hh[c]=TALL[n]; how[c]=o; txu[c]=m; add(n); add(m)")
change("    for step in range(STEPS[part]):\n","    step=255; left=LEFT[part]; lap=LAPS[part]\n    while 1:\n        step+=1\n"); change("add(score); name(); frame()\n","add(score); name(); frame()\n        left-=1\n        if left==0:\n            if lap==0: break\n            lap-=1\n")
change("if bar==BARN[part]: bar=0; gone+=1","if bar==BARN[part]:\n            bar=0\n            if gone<10: gone+=1")
change("wait(PAUSE)","for k in down(4): wait(60)"); change("TITLE;","cover(0);"); change("RESULT; ",RES+"\n    ")
arrays=dict(rob=NB,seen=NB,at_c=NB,fst=NB,tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,mil=G,hh=NR,how=NR,txu=NR,hit=NB,hx_=NB,lowest=4)
names=set(C)|set(tab)|set(FN)|{"ticks"}
m=Mini(s1c33.Cpu()); m.consts(**C)
for k,v in tab.items(): m.table(k,v)
m.arr={k+"_":n for k,n in arrays.items()}
for k in list(arrays): m.names.add(k+"_")
m.names.add("ticks"); m.code(logic(src+DRAW,names))
WV="snext sph0 sph1 sinc0 sinc1 slfsr".split(); equ="".join(f"{k} = {4*n}\n" for n,k in enumerate(WV)); a=4*len(WV); equ+=f"ticks = {a}\n"; a+=1 # what the interrupts use, then the rest
for k,_ in m.vars: equ+=f"{k} = {a}\n"; a+=1
for k,l in m.arr.items(): equ+=f"{k} = {a}\n"; a+=l
IRAM=(a+3)//4*4
equ+="".join(f"{k} = {int(v)&255}\n" for k,v in C.items())
db=lambda n,v:"\n".join([f"{n}:"]+["\tdb "+",".join(str(x&255) for x in v[k:k+64]) for k in range(0,len(v),64)])+"\n"
small="".join(db(k,v) for k,v in m.tab.items())+"\talign 4\n"+"".join(db(k,list(struct.pack("<%d%s"%(len(v),dict(b="B",h="H",w="I")[t]),*v))) + "\talign 4\n" for k,(t,v) in words.items())
BIG=0xC08000; big={}; o=BIG
for k,v in data.items(): o=(o+255)&~255; big[k]=o; o+=v.nbytes
equ+="".join(f"{k} = {v}\n" for k,v in big.items())
FAST=open(os.path.join(HERE,"piece_","draw.s") if os.path.exists(os.path.join(HERE,"piece_","draw.s")) else os.path.join(HERE,"draw.s")).read()
for n,r in enumerate(BAY): equ+=f"BAY{n} = {sum(v<<(8*k) for k,v in enumerate(r))}\n"
A=equ+f"IRAM = {IRAM}\nFB = $100000\nOUT = $103000\nSND = $104000\nNSND = 256\nSPRV = SPRT\n"+FAST.split("; ---- START")[0]+f"\n\torg {IRAM}\n"+FAST.split("; ---- START")[1]+"\nFASTEND:\n\torg $C00400\n"+FAST.split("; ---- START")[2]+m.text()+"\talign 4\nTABS:\n"+small+"\talign 4\nFASTCOPY:\n"
out,sym=assemble(A,s1c33.enc,big=False)
if "SYM" in os.environ: open(os.environ["SYM"],"w").write(A+"\n"+"\n".join(f"{v:06x} {k}" for k,v in sorted(sym.items(),key=lambda t:t[1])))
fast=image(out,IRAM,sym["FASTEND"]); assert sym["FASTEND"]<0x1C00 and sym["FASTCOPY"]+len(fast)<=BIG,(hex(sym["FASTEND"]),hex(sym["FASTCOPY"]))
rom=bytearray(b"\xff"*0x80000); lo=image(out,0xC00000,sym["FASTCOPY"]); rom[:len(lo)]=lo; rom[len(lo):len(lo)+len(fast)]=fast
assert o<=0xC80000,hex(o)
for k,v in data.items(): p=big[k]-0xC00000; rom[p:p+v.nbytes]=v.astype("uint8").tobytes()
head=struct.pack("<II",0x50464931,48)+struct.pack("<HHHHIHHIIII",32,0,0,0,24000000,0,0,0x100000,0x140000,0xC80000,0xC80000); head+=bytes(48-len(head))
open(sys.argv[1],"wb").write(head+rom); print("variables",hex(IRAM),"fast code until",hex(sym["FASTEND"]),"slow code",hex(sym["TABS"]-0xC00000),"tables",hex(sym["FASTCOPY"]-0xC00000),"all",hex(o-0xC00000))
