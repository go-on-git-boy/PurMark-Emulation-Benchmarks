"""gen.py OUTFILE : makes the CHIP-8 (XO-CHIP) benchmark. A small assembler, the pictures and the program."""
import sys,os
from math import *
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here if os.path.exists(here+'/art.py') else here+'/../common')
import numpy as np
from art import text,noise
T,N,SET=10,61,20   # a step lasts 10 pictures, 61 steps and 20 pictures to set up = 630 pictures a scene
BAY=(np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])+.5)/16
dith=lambda g:g>np.tile(BAY,(g.shape[0]//4+1,g.shape[1]//4+1))[:g.shape[0],:g.shape[1]]
bits=lambda a:np.packbits(np.asarray(a,bool),axis=1)
big=lambda a:bits(a).tobytes()                                   # 16 wide picture, two bytes a row
tiles=lambda a:b''.join(big(a[y:y+16,x:x+16]) for y in range(0,a.shape[0],16) for x in range(0,128,16))
def words(lines,w=128,h=64):
    im=np.zeros((h,w,3))
    for x,y,t in lines: text(im,x,y,t,(255,255,255))
    return im[...,0]>99
mid=lambda t:(129-6*len(t))//2
# ---------------------------------------------------------------- assembler
class Asm:
    def __init__(s): s.b=bytearray(); s.l={}; s.f=[]
    def pc(s): return 0x200+len(s.b)
    def at(s,n): s.l[n]=s.pc()
    def w(s,v): s.b+=bytes((v>>8&255,v&255))
    def ref(s,op,n,k=0): s.f.append((len(s.b),op,n,k)); s.w(0)
    def data(s,n,d,al=1):
        while s.pc()%al: s.b.append(0)
        s.at(n); s.b+=d
    def jp(s,n): s.ref(0x1000,n)
    def call(s,n): s.ref(0x2000,n)
    def I(s,n,k=0): s.w(0xF000); s.ref(None,n,k)              # I = a 16 bit address
    def ld(s,x,k): s.w(0x6000|x<<8|k&255)
    def add(s,x,k): s.w(0x7000|x<<8|k&255)
    def mov(s,x,y): s.w(0x8000|x<<8|y<<4)
    def addr(s,x,y): s.w(0x8004|x<<8|y<<4)
    def sub(s,x,y): s.w(0x8005|x<<8|y<<4)
    def draw(s,x,y,n=0): s.w(0xD000|x<<8|y<<4|n)
    def plane(s,n): s.w(0xF001|n<<8)
    def Iadd(s,x): s.w(0xF01E|x<<8)
    def load(s,x): s.w(0xF065|x<<8)                             # V0..Vx, I is set again after it each time
    def save(s,x): s.w(0xF055|x<<8)
    def mark(s,x): s.addr(12,x); s.addr(13,15)
    def loop(s,x,k,n): s.w(0x3000|x<<8|k); s.jp(n)              # until Vx = k
    def out(s):
        for p,op,n,k in s.f:
            v=s.l[n]+k
            if op is not None: assert v<4096,n; v|=op
            s.b[p:p+2]=bytes((v>>8,v&255))
        assert len(s.b)<=65536-512,len(s.b); return bytes(s.b)
a=Asm()
# ---------------------------------------------------------------- pictures
P=lambda s,w=16,h=16:np.array([[c not in ' .' for c in r.ljust(w)] for r in (s.split('\n')[1:]+['']*h)[:h]])
SHIP=[P("""


......####
....##....##
...#..####..#
..#..######..#
.##############
################
#.##.##.##.##.#%s
.##############
...##########
.....%s
....%s
"""%k) for k in(('#','##..##','#......#'),('.','.####','...##'))]
JET=[P("""


#
###
#####
##.####......
.##############
%s##############
.####.##########
..####.#######
....#####
...####
..###
"""%k) for k in('#','.')]
BLAST=[P("""



......#..#
...#.####.#
....######
..###.##.###
...##....##
...##....##
..###.##.###
....######
...#.####.#
......#..#
"""),P("""
...#....#....#
.#....#...#
...##......##.
..#...#..#...#
#....#....#....#
...#........#
.#............#
...#........#...
.#............#
...#........#
#....#....#....#
..#...#..#...#
...##......##
.#....#...#
...#....#....#
""")]
MAN=[P("""
...##
..####
...##
..####
.######
.#.##.#
.#.##.#
...##
%s"""%k,8,12) for k in("..#..#\n..#..#\n.#....#\n##....##","...##\n...##\n...##\n...###","..####\n..#..#\n..#...#\n.##...##")]
def scaled(p,k):       # a smaller one of a 16 point picture, standing at the bottom middle
    o=np.zeros((16,16),bool); n=max(2,round(16*k))
    for y in range(n):
        for x in range(n):
            c=p[int(y*16/n):max(int(y*16/n)+1,int((y+1)*16/n)),int(x*16/n):max(int(x*16/n)+1,int((x+1)*16/n))]; o[16-n+y,8-n//2+x]=c.mean()>.42
    return o
CAR=P("""


...##########
..#..........#
..#..........#
.#............#
.#.##########.#
################
#...########...#
#...########...#
################
################
##.##########.##
################
.###........###
.###........###
""")
BOT=P("""
.....######
....########
....#..##..#
....########
......####
..############
.##############
.##.##.##.##.##
.##.########.##
.##.##....##.##
.##.########.##
....########
....###..###
....###..###
...####..####
...####..####
""")
none=np.zeros((16,16),bool); ball=lambda r:np.hypot(*(np.mgrid[:16,:16]-7.5))<r
CARS=[scaled(CAR,k) for k in(.2,.3,.45,.65,.85,1)]+[ball(1.6),none]
BOTS=[scaled(BOT,k) for k in(.35,.55,.8,1)]+[ball(1.6),ball(3)&~ball(1.2),BLAST[1],none]
# FLIGHT: a land 8 times 84 points wide, 60 rows from row 4
W=8*84; X=np.arange(W); n1=noise(256,8,32,4,5)[0]; hg=16+30*np.interp(X/3,np.arange(256),n1)+3*np.sin(X/5); hg=np.clip(hg,9,40); Y=np.arange(4,64)[:,None]
dep=Y-(64-hg)[None]; land=dith(np.where(dep<0,0,np.clip(.62-dep/52,.12,1)))|((dep>=0)&(dep<1.6)); rs=np.random.RandomState(4)
for i in range(9):
    cx,cy=40+i*74+rs.randint(20),rs.randint(12,20)
    for k in range(4): land|=(np.hypot((X[None]-cx-k*7)/1.5,(Y-cy-(k%2)*2))<4+k%3)&(Y<cy+4)&dith(np.full(land.shape,.4))
for i in range(26):    # trees and houses
    cx=20+i*25+rs.randint(10); g=int(64-hg[min(cx,W-1)])-4; h=(X[None]-cx,Y-4-g)
    if i%3: land&=~(np.hypot(h[0],h[1]+8)<5.5); land|=(np.hypot(h[0],h[1]+8)<4.6)&((h[0]+h[1])%3>0)|(abs(h[0])<1)&(h[1]>-5)&(h[1]<2)
    else: q=(abs(h[0])<7)&(h[1]>-9)&(h[1]<3); land&=~q; land|=q&((abs(h[0])>5.5)|(h[1]<-7)|((h[1]//2)%2==0)&(h[0]//2%3==0)); land|=(h[1]<=-9)&(h[1]>-15)&(abs(h[0])<h[1]+16)
LAND=b''.join(bits(land)[:,c].tobytes() for c in range(84))
# RACE: a round of 26 pictures of the road, rows 16 to 63
RP=26; yy=np.arange(16,64)[:,None]; xx=np.arange(128)[None]; zz=52./(yy-13.5); curve=lambda p:15*sin(2*pi*p/RP)
mx=lambda p,y:64+curve(p)*((60-y)/44.)**2*2.2-curve(p)*.3
halfw=lambda y:3+(y-15)*1.02
def road(p):
    m=mx(p,yy); w=halfw(yy); d=abs(xx-m); st=((zz*2.6+p*4/RP*2)%2)<1; t=np.maximum(1,w*.09)
    im=np.where(d>w,dith(np.where(st,.42,.14)+0*d),False); im=np.where((d>w-t)&(d<w+t),st|(yy<22),im); im=np.where((d<t*.6)&~st,True,im)
    for k in range(6):
        z=((k-p*6/RP*1)%6+.35)*.9; y=13.5+52/z
        for s in(-1,1):
            if y<66 and y>17:
                h=int(46/z); cx=mx(p,y)+s*(halfw(y)*1.25+h*.35); q=np.hypot((xx-cx)/.8,yy-(y-h*.68))<h*.36; im=im&~(np.hypot((xx-cx)/.8,yy-(y-h*.68))<h*.36+1.5); im|=q&dith(np.where(xx<cx,.8,.45)+0*q)|(abs(xx-cx)<max(.6,h*.05))&(yy<y)&(yy>y-h*.4)
    return im
R0=[road(p) for p in range(RP)]
def lap(k):             # the way of car k: far to near, or near to far
    o=[]
    for i in range(N+1):
        p=i%RP; u=((i*(1.35 if k<2 else -.9)+k*17)%46)/46; z=6*(1-u)**1.6+.9; y=13.5+46/z; s=min(1,1.5/z*.95); j=min(5,int(np.searchsorted((.25,.37,.55,.75,.92),s)))
        x=mx(p,min(y,62))+(-.5,.45,.5,-.1)[k]*halfw(y); o+=[int(np.clip(x-8,0,126)),int(np.clip(y-15,0,50)),j*32]
    return bytes(o)
def me():
    return bytes(sum(([int(56-curve(i%RP)*.9)+(i//2)%2,47,5*32] for i in range(N+1)),[]))
# BATTLE: a round of 28 pictures of a walk through halls
BP=28; G=["#########","#...#...#","#.#...#.#","#.##.##.#","#...#...#","#.##.##.#","#.#...#.#","#...#...#","#########"]
way=[]
for s,(x,y,d) in enumerate(((1.5,1.5,0),(7.5,1.5,1),(7.5,7.5,2),(1.5,7.5,3))): way.append((x,y,d))
G=["#########","#.......#","#.#.#.#.#","#.......#","#.#.#.#.#","#.......#","#.#.#.#.#","#.......#","#########"]
def pose(p):
    s,t=divmod(p%BP,7); x,y,d=way[s]; u=min(1,t/5.); ang=d*pi/2+(pi/2)*max(0,(t-4)/3.); return x+cos(d*pi/2)*6*u*.98,y+sin(d*pi/2)*6*u*.98,ang
def hall(p):
    x,y,an=pose(p); im=np.zeros((64,128)); c,s=cos(an),sin(an); deps=[]
    for i in range(128):
        k=(i-63.5)/70; dx,dy=c-s*k,s+c*k; best=99
        for ax in(0,1):
            o,v,o2,v2=((x,dx,y,dy),(y,dy,x,dx))[ax]
            if abs(v)<1e-6: continue
            st=1 if v>0 else -1; e=floor(o)+(v>0)
            for _ in range(9):
                t=(e-o)/v; q=o2+t*v2; cel=e if v>0 else e-1; gx,gy=((cel,floor(q)),(floor(q),cel))[ax]
                if not(0<=gx<9 and 0<=gy<9): break
                if G[gy][gx]=='#':
                    if 0<t<best: best=t; tu=q%1; side=ax; ty=(gx*3+gy)%3
                    break
                e+=st
        deps.append(best); h=30/best; ys=np.arange(64); v=(ys-32+h)/(2*h); ins=(v>=0)&(v<1); r=np.floor(v*6); lw=.5/h/2*6
        if ty==0: ln=((v*6)%1<max(.14,lw*1.3))|(((tu*3+r%2*.5)%1)<max(.07,best*.03)); tx=np.where(ln,0,.75)
        elif ty==1: tx=np.where((abs(tu-.5)<.36)&(abs(v-.5)<.36),np.where((np.floor(v*12)%2==0)&(abs(tu-.5)<.25),1,.12),.6)
        else: tx=.35+.5*((np.floor(tu*4)+np.floor(v*4))%2)
        im[:,i]=np.where(ins,tx*(.68,.4)[side]/(1+best*.15),np.where(ys>32,np.clip((ys-36)/110,0,.2),0))
        e=(abs(ys-32-h)<.7)|(abs(ys-32+h)<.7); im[e,i]=1
    return dith(im)
B0=[hall(p) for p in range(BP)]
def foe(k):
    o=[]
    for i in range(N+1):
        if k<2:
            u=((i+k*9)%18); j=(0,0,0,1,1,1,1,2,2,2,2,2,3,3,3,6,6,7)[u]; x=(30,82)[k]+(6 if (i//18+k)%2 else -8)+int(3*sin(i*.9)); y=(24,26,29,32)[min(j,3)] if j<4 else 32
            o+=[x,y,j*32]
        else:
            u=i%6; tx=(24,86,40,70)[i//6%4]; o+=[int(62+(tx-62)*u/5.),int(44-13*u/5.),(5,5,4,4,4,6)[u]*32]
    return bytes(o)
GUN=np.zeros((16,32),bool); g=P("""
......####
......####
.....######
.....#.##.#
.....#.##.#
.....#.##.#
....########
....#.####.#
...##.####.##
...#..####..#
..##.######.##
..#..######..#
.##.########.##
.#..########..#
##.##########.##
#..##########..#
""")
# CROWD: the floor
fx,fy=np.arange(128)[None],np.arange(64)[:,None]; FLOOR=((fx+fy//12*8)%24==0)&(fy%3==0)|(fy%12==11)&(fx%3==0); FLOOR=FLOOR|dith(np.where(((fx//24+fy//12)%3==0),.13,0)+0*(fx+fy)); FLOOR[:9]=False
xor=lambda L:b''.join(tiles(L[(i+1)%len(L)]^L[i]) for i in range(len(L)))
# ---------------------------------------------------------------- program. VC VD check, VB step, VE VF for passing use
def step_end(n): a.call('END'); a.loop(11,N,n)
def setup(k,bg=None,pl=2):
    a.plane(3); a.w(0x00E0)
    if bg: a.plane(pl); a.I(bg); a.call('PAGE'+('3' if bg=='ROAD0' else '4'))
    a.plane(1); a.I('NAMES',k*63); a.call('NAME'); a.ld(11,0)
a.jp('MAIN')
a.at('PAGE4'); a.ld(1,0); a.jp('PG')
a.at('PAGE3'); a.ld(1,16)
a.at('PG'); a.ld(2,32); a.ld(3,16)
a.at('PG1'); a.ld(0,0)
a.at('PG2'); a.draw(0,1); a.Iadd(2); a.addr(0,3); a.loop(0,128,'PG2'); a.addr(1,3); a.loop(1,64,'PG1'); a.w(0x00EE)
a.at('NAME'); a.ld(0,30); a.ld(1,0); a.ld(2,7)                 # 72 x 7 points
a.at('NM1'); a.draw(0,1,7); a.Iadd(2); a.add(0,8); a.loop(0,30+72,'NM1'); a.w(0x00EE)
a.at('END'); a.I('TUNE'); a.Iadd(11); a.load(0); a.w(0xF03A); a.ld(0,8); a.w(0xF018); a.add(11,1); a.addr(12,11); a.addr(13,15); a.addr(13,12); a.addr(12,13)
a.w(0x4B00|15); a.call('NONAME')
a.at('WAIT'); a.w(0xFE07); a.loop(14,0,'WAIT'); a.ld(14,T); a.w(0xFE15); a.w(0x00EE)
a.at('NONAME'); a.plane(1); a.I('CUR'); a.load(1); a.I('PNAME',2); a.save(1); a.at('PNAME'); a.w(0xF000); a.w(0); a.jp('NAME')
def name(k): a.I('NAMEP',k*2); a.load(1); a.I('CUR'); a.save(1)
def scene(n): a.at(n); a.ld(14,SET); a.w(0xFE15)
def start(): a.call('WAIT')
a.at('MAIN'); a.w(0x00FF); a.ld(12,0); a.ld(13,0); a.I('SQUARE'); a.w(0xF002)
a.plane(3); a.w(0x00E0); a.plane(1); a.I('TITLE'); a.call('PAGE4'); a.ld(14,240); a.w(0xFE15)
a.at('TW'); a.w(0xFE07); a.loop(14,0,'TW')
# FLIGHT
scene('S1'); name(0); setup(0); a.plane(2); a.I('LAND'); a.ld(0,0)
for i in range(4): a.ld(1+i,4+15*i)
a.ld(5,15); a.at('F0')
for i in range(4): a.draw(0,1+i,15); a.Iadd(5)
a.add(0,8); a.loop(0,128,'F0')
a.plane(1); a.I('SQ1'); a.load(9); a.I('SHIPS')
for i in range(5): a.draw(i*2,i*2+1)
a.I('SQ2'); a.load(5); a.I('JETS')
for i in range(3): a.draw(i*2,i*2+1)
a.call('WAIT')
a.at('F1'); a.plane(2); a.w(0x00FC); a.w(0x00FC); a.I('LANDP'); a.load(1); a.I('FP',2); a.save(1); a.ld(2,60); a.addr(1,2); a.addr(0,15); a.I('LANDP'); a.save(1); a.ld(2,120); a.ld(3,4); a.ld(4,15); a.at('FP'); a.w(0xF000); a.w(0)
for i in range(4): a.draw(2,3,15); (a.Iadd(4),a.addr(3,4)) if i<3 else 0
a.plane(1); a.mov(10,11); a.ld(14,1); a.w(0x8AE2)               # VA: odd or even
a.w(0x4A00|0); a.ld(14,0); a.w(0x4A00|1); a.ld(14,32)           # VE: which of two pictures is on the screen
a.I('SQ1'); a.load(9); a.I('SHIPS'); a.Iadd(14)
for i in range(5): a.draw(i*2,i*2+1)
a.mark(0); a.mark(5)
for i in range(5): a.add(i*2,-(1+i%3)); a.add(i*2+1,(1,-1,0,1,-1)[i])
a.ld(10,127)
for i in range(5): a.w(0x8002|i*2<<8|10<<4)
a.I('SQ1'); a.save(9); a.ld(10,32); a.w(0x8EA3); a.I('SHIPS'); a.Iadd(14)
for i in range(5): a.draw(i*2,i*2+1)
a.w(0x8EA3); a.I('SQ2'); a.load(5); a.I('JETS'); a.Iadd(14)
for i in range(3): a.draw(i*2,i*2+1)
a.mark(2)
a.w(0x8EA3); a.mov(10,14); a.I('SWAY'); a.Iadd(11); a.mov(7,0); a.load(0); a.mov(6,0); a.mov(0,7)
for r,s in((0,1),(1,1),(2,1),(3,0),(4,1),(5,0)): a.addr(r,6) if s else a.sub(r,6)
a.I('SQ2'); a.save(5); a.I('JETS'); a.Iadd(10)
for i in range(3): a.draw(i*2,i*2+1)
step_end('F1')
# RACE
def picks(tab,pic,new):
    a.I(tab,3 if new else 0); a.Iadd(10); a.load(2); a.I(pic); a.Iadd(2); a.draw(0,1)
def round_(ptr,base,step,wrap,rows,first):
    # the next picture of a round: only what changes is drawn over the old one
    a.plane(2); a.I(ptr); a.load(0); a.I(ptr+'_',2); a.save(0); a.add(0,step); a.f.append((len(a.b),None,('HI',0x4000,base,wrap),0)); a.w(0); a.f.append((len(a.b),None,('HI',0x6000,base,0),0)); a.w(0); a.I(ptr); a.save(0)
    a.I('EIGHT'); a.load(7); a.ld(8,first); a.ld(9,32); a.at(ptr+'_'); a.w(0xF000); a.w(0)
    for r in range(rows):
        for i in range(8): a.draw(i,8); a.Iadd(9)
        if r<rows-1: a.add(8,16)
def three(): a.mov(10,11); a.addr(10,11); a.addr(10,11)
def objs(tabs,pic,marks=True):
    three(); a.plane(1)
    for t in tabs:
        picks(t,pic,0); picks(t,pic,1)
        if marks: a.mark(0)
scene('S2'); name(1); setup(1,'ROAD0'); a.plane(2); a.I('HILLS'); a.ld(0,0); a.ld(1,8); a.ld(2,8); a.at('R0'); a.draw(0,1,8); a.Iadd(2); a.addr(0,2); a.loop(0,128,'R0'); a.plane(1); a.ld(10,0)
for k in('C0','C1','C2','C3'): picks(k,'CARS',0)
a.call('WAIT'); a.at('R1'); round_('RPTR','ROAD',3,RP*3,3,16); objs(('C0','C1','C2','C3'),'CARS'); step_end('R1')
# CROWD
scene('S3'); name(2); setup(2,'FLOOR'); a.plane(1); a.ld(10,12)
for s in range(4):
    a.I('M%d'%s); a.load(9); a.I('MEN')
    for i in range(5): a.draw(i*2,i*2+1,12)
a.call('WAIT'); a.at('W1'); a.plane(1); a.I('GAIT'); a.Iadd(11); a.load(1); a.I('GT'); a.save(1)
for s in range(4):
    a.I('GT'); a.w(0x5EF3)                                       # VE: picture on the screen, VF: the new one
    a.I('MEN'); a.Iadd(14); a.I('M%d'%s); a.load(9); a.I('MEN'); a.Iadd(14)
    for i in range(5): a.draw(i*2,i*2+1,12)
    a.I('WALK%d'%s); a.Iadd(11); a.w(0x5AA3)
    for i in range(5):
        r=i*2+(i+s)%2; a.sub(r,10) if i in(1,2) else a.addr(r,10)
    a.mark(s*2)
    a.I('M%d'%s); a.save(9); a.I('GT',1); a.w(0x5EE3); a.I('MEN'); a.Iadd(14)
    for i in range(5): a.draw(i*2,i*2+1,12)
step_end('W1')
# BATTLE
scene('S4'); name(3); setup(3,'HALL0'); a.plane(1); a.ld(0,56); a.ld(1,48); a.I('GUN'); a.draw(0,1); a.ld(10,0)
for k in('E0','E1','E2'): picks(k,'BOTS',0)
a.call('WAIT'); a.at('B1'); round_('BPTR','HALL',4,BP*4,4,0); objs(('E0','E1','E2'),'BOTS'); step_end('B1')
# results
a.plane(3); a.w(0x00E0); a.plane(1); a.I('RESULT'); a.call('PAGE4'); a.ld(1,37); a.ld(0,70)
def hexd(r,hi):
    a.mov(3,r)
    if hi:
        for _ in range(4): a.w(0x8336)
    a.ld(4,15); a.w(0x8342); a.mov(4,3); a.addr(3,3); a.addr(3,3); a.addr(3,3); a.sub(3,4); a.I('HEX'); a.Iadd(3); a.draw(0,1,7); a.add(0,6)
for r in(13,12): hexd(r,1); hexd(r,0)
a.I('ASIT'); e=here+'/expected.txt'; ex=int(open(e).read(),16) if os.path.exists(e) else 0
a.w(0x3D00|ex>>8); a.I('NOTAS'); a.w(0x3C00|ex&255); a.I('NOTAS')
a.ld(0,0); a.ld(1,49); a.ld(2,32); a.ld(3,16); a.at('RS'); a.draw(0,1); a.Iadd(2); a.addr(0,3); a.loop(0,128,'RS')
a.at('STAY'); a.jp('STAY')
code=len(a.b); assert code<0xe00,code
# data
nm=[words([(0,0,t)],72,8)[:7] for t in('1/4 FLIGHT','2/4 RACE','3/4 CROWD','4/4 BATTLE')]
a.data('NAMES',b''.join(bits(n)[:,c].tobytes() for n in nm for c in range(9)))
a.at('NAMEP'); [a.ref(None,'NAMES',k*63) for k in range(4)]; a.data('CUR',bytes(2)); a.at('LANDP'); a.ref(None,'LAND',16*60)
a.at('RPTR'); a.b+=b'\0'; hr=len(a.b)-1; a.at('BPTR'); a.b+=b'\0'; hb=len(a.b)-1; a.data('GT',bytes(2)); a.data('EIGHT',bytes(range(0,128,16)))
a.data('SQUARE',bytes((0xF0,))*16); sc=(0,3,5,7,10,12); mel=np.random.RandomState(8); q=[]; 
for i in range(N+1): root=(-12,-12,-16,-14)[i//8%4]; f=440*2**((root+(sc[mel.randint(6)] if i%2 else (0,7)[i//2%2]))/12.); q.append(int(np.clip(round(64+48*log2(f/500)),0,255)))
a.data('TUNE',bytes(q)); a.data('SWAY',bytes(int(round(1.6*sin(i*.55)))&255 for i in range(N+1)))
a.data('SQ1',bytes((20,12,58,30,84,20,104,14,122,36))); a.data('SQ2',bytes((14,24,4,8,40,16)))
g=lambda i:(i//2%3)*12
a.data('GAIT',bytes(sum(([g(i),0] for i in range(0)),[])+[g(i) for i in range(N+2)]))
for s in range(4): a.data('WALK%d'%s,bytes(((1,2,1,1)[s]*(1 if ((i+s*4)//(9,8,12,7)[s])%2 else -1))&255 for i in range(N+1))); rs=np.random.RandomState(20+s); a.data('M%d'%s,bytes(int(v) for i in range(5) for v in(14+i*21+rs.randint(-4,4)+s*3,14+((s*5+i*3)%4)*10+rs.randint(0,3))))
a.data('MEN',b''.join(bits(m).tobytes() for m in MAN)); a.data('SHIPS',b''.join(map(big,SHIP))); a.data('JETS',b''.join(map(big,JET)))
a.data('CARS',b''.join(map(big,CARS))); a.data('BOTS',b''.join(map(big,BOTS))); a.data('GUN',big(g:=g and P("""
......####
......####
.....######
.....#.##.#
.....#.##.#
.....#.##.#
....########
....#.####.#
...##.####.##
...#..####..#
..##.######.##
..#..######..#
.##.########.##
.#..########..#
##.##########.##
#..##########..#
""")))
for k in range(3): a.data('C%d'%k,lap(k)); a.data('E%d'%k,foe(k))
a.data('C3',me()); hl=noise(128,8,16,9,4)[0]; HL=np.arange(8)[:,None]>=8-np.clip((hl-.3)*16,1,8)[None]; HL=dith(np.where(HL,.5,0)); a.data('HILLS',b''.join(bits(HL)[:,c].tobytes() for c in range(16)))
line=lambda n,t:(mid(t),1+12*n,t)
a.data('TITLE',tiles(words([line(0,'CHIP-8 BENCHMARK V1'),line(1,'PLAYS BY ITSELF, 42 S'),line(2,'TAKE THE TIME WITH A'),line(3,'WATCH FROM SCENE 1'),line(4,'TO THE RESULT PAGE')])))
a.data('RESULT',tiles(words([line(0,'CHIP-8 BENCHMARK V1'),line(1,'SPEED IN PER CENT ='),line(2,'4200 / YOUR SECONDS'),(34,37,'CHECK')])))
for n,t in(('ASIT','AS IT SHOULD BE'),('NOTAS','NOT AS IT SHOULD BE')): a.data(n,tiles(words([(mid(t),0,t)],128,16)))
a.data('HEX',b''.join(bits(words([(0,0,c)],8,8)[:7]).tobytes() for c in '0123456789ABCDEF'))
a.data('LAND',LAND); a.data('FLOOR',tiles(FLOOR)); a.data('ROAD0',tiles(R0[0])); a.data('HALL0',tiles(B0[0]))
a.data('ROAD',xor(R0),256); a.data('HALL',xor(B0),256); a.b[hr]=a.l['ROAD']>>8; a.b[hb]=a.l['HALL']>>8
for i,(p,op,n,k) in enumerate(a.f):
    if isinstance(n,tuple): a.l[n]=n[1]|((a.l[n[2]]>>8)+n[3])
o=a.out(); open(sys.argv[1],'wb').write(o); print('program',code,'file',len(o))
if len(sys.argv)>2:
    from PIL import Image
    Image.fromarray(np.vstack([np.hstack([np.vstack([np.zeros((16,128),bool),r]) for r in R0[::7]]),np.hstack(B0[::7]),np.hstack([np.vstack([np.zeros((4,512),bool),land[:,:512]])])]).astype(np.uint8)*255).save(sys.argv[2])
