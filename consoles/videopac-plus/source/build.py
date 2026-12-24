# build.py OUT.bin [EXPECT] : the whole game, four parts of 3 KB. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, i8048.py) are here
import sys,math,ast
import i8048
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)

TK=[2,3,2,2]; SEC=[50//t for t in TK]; STEPS=[500//t for t in TK]      # 50ths of a second for a picture, pictures a second
# ---- letters are in the picture chip
TEXT="OYSY"+"DSE2"+"4 E "+"2SC "+"BENCHMARK 2"+"FPS "+"RGT "+"IH  "+"WOG "+"RN  "
CODE={c:i for i,c in enumerate("0123456789:$ ?LP+WERTUIOQSDFGHJKAZXCVBM.-*%=YN/#")}
def b8(rows): return [sum(1<<i for i,c in enumerate(q[:8].ljust(8,".")) if c in "#X") for q in (rows+["........"]*8)[:8]]
UF=b8(["...XX...","..XXXX..",".XXXXXX.","XXXXXXXX","X.XX.XX.","XXXXXXXX",".XXXXXX.","...XX..."]); CA=b8(["..XXXX..",".X....X.",".X....X.","XXXXXXXX","X.XXXX.X","XXXXXXXX","XX....XX","XX....XX"])
SH=b8(["...XX...","...XX...","..XXXX..","..XXXX..",".XXXXXX.","XXXXXXXX","XX.XX.XX","X..XX..X"]); RO=b8(["..XXXX..","..X.X...","..XXXX..","XXXXXXXX","X.XXXX.X","..XXXX..","..X..X..",".XX..XX."])
MN=[b8(MAN[k]) for k in (0,2)]
fn={f.name:ast.unparse(f) for f in ast.parse(LOGIC.replace("1+(g<<1)+g","1+g+(g>>1)")).body}
MUL="""
def mul(u,v):
    a=0; sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    for k in down(7):
        if u&1: a=a+v
        a=a>>1; u=u>>1
    if neg(sg): return -a
    return a
"""
PLUS='''
def pic(i):
    # the picture of the second chip from a table: how many, colours, which sign; or 128 + how many letters, and these. 0: the end
    vc(0,0x80)
    while V[i]!=0:
        d=V[i]
        if neg(d):
            i+=1
            while d!=128: vp(7,V[i]); i+=1; d-=1
        else:
            a=V[i+1]; b=V[i+2]; i+=3
            while d!=0: vp(a,b); d-=1
def own(b):
    # from here on ten lines of the own sign b are written, one with each vp
    vc(31,0x20); vc(b,0x40); vc(0x40,0x80); vp(0x80,b|0xA0); vc(0x80,0x80)
def signs():
    # the signs that stay as they are
    a=0
    for j in range(NS):
        own(j)
        for i in down(10): vp(G[a],0); a+=1
def see(a): vc(0x40|a,0xA0)
'''
COMMON='''
def music():
    if play!=0 and tick!=was:
        was=tick
        if tick&15==0:
            k=NOTE[(tick>>4)&15]
            for d in down(3): vput(0xA7+d,k)
            if k==0xF0: vput(0xAA,0xC6)
            else: vput(0xAA,0xE5)
        elif tick&15==12: vput(0xAA,0)
def ready():
    while fl!=0: music()
def begin():
    ready(); 
    for i in down(4): vd[i<<2]=0xF8
    for i in down(12): ch(i,0,0xF8,12,0)
    fl=2; ready(); gc=0; vput(0xA0,0)
    for i in down(16):
        a=0x40+(i<<2); vput(a,0xF8); vput(a+1,0xF8); vput(a+2,0xE4); vput(a+3,1)
def shape(n,g):
    # sprite n gets picture g
    n=(n<<3)|0x80; g=g<<3
    for d in down(8): vput(n+d,PIC[g+d])
'''
RUN='''
def scene():
    see(0); begin(); signs(); vc(0,0); pic(0); step=0; nj=0; SCN_start(); SCN_in(); SCN_out(); ready(); gc=GCTL; vput(0xA0,GCTL)
    see(1)
    while tick<30 and tock==0: music()
    tick=30; tock=0
    last=tick; from1=tick; secs=0; worst=0; barp=0; barn=0; n10=0
    while n10!=10:
        SCN_step(); SCN_out(); SCN_sum()
        while tick-last<TK: music()
        last=tick; step+=1; barn+=1; secs+=1
        if secs==SEC:
            a=tick-from1; from1=tick; secs=0
            if a>worst: worst=a
            n10+=1
        if barn==BARN and barp<9: barn=0; vc(0,0x80); vc(0,0x20); vc(27+barp,0x40); vp(0xF0,0xA0); barp+=1
    vlow[SK]=worst
    while tock<2 or tock==2 and tick<18: music()
    tick=0; tock=0
'''
FLY='''
def fly_in():
    for i in down(4): shape(i,0); vd[(i<<2)+2]=SCOL[i]
    vput(0xA3,0); p1=0; p2=0; p3=0
    for i in down(3):
        # clouds
        ch(3+i,20+(i<<5)+(i<<4),40+(i<<3),0x3F,7)
    for j in range(4): four(j,20,SQY[j],SQC[j],SQO[j])
def fly_out():
    ready()
    for i in down(FN):
        a=i<<2; vd[a]=y[i]+16; vd[a+1]=x[i]
        if h[i]!=0: vd[a+2]=0x3C
        else: vd[a+2]=SCOL[i]
    a=asr(SIN[(step>>2)&31])
    for i in down(3): ch(i,66+a+(i<<4),180+((i&1)<<3),0x3D+0,FCOL[i])
    a=step; drift(0,a); drift(1,a>>1); a=-a; drift(2,a); drift(3,a>>1)
    fl=2
    # the land: three signs with lines that go down at three speeds
    p1=roll(4,p1,3); p2=roll(5,p2,2); p3=roll(6,p3,1)
def roll(e,p,o):
    own(e); c=p
    for i in down(10):
        vp(STR[c],0); c+=1
        if c==10: c=0
    if p<o: p=p+10
    return p-o
def fly_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
FOUR='''
def four(n,p,q,c,o):
    # group n: four times the same picture of the chip, 16 points apart
    qx[n]=p; d=(n<<4)|0x40; a=(c<<3)-(q>>1); b=(o<<1)|((c>>5)&1)
    if (c<<3)<(q>>1): b=b^1
    for i in down(4): vput(d,q); vput(d+1,p+(i<<4)); vput(d+2,a); vput(d+3,b); d=d+4
'''
DRIFT='''
def drift(n,a):
    # a group goes to and fro
    a=a&127
    if a>=64: a=127-a
    qx[n]=a+QB
'''
QUAD='''
def quad(n,p,q,t,o):
    # four letters of the chip, 16 points apart, from place t of the text table
    qx[n]=p; n=(n<<4)|0x40; b=q>>1
    for i in down(4):
        c=TEXT[t+i]
        if t>=64: c=HEX[dg[t-64+i]]
        d=(c<<3)-b; a=(c>>5)&1
        if d>=256-b: a=a^1
        k=n+(i<<2); vput(k,q); vput(k+1,p+(i<<4)); vput(k+2,d); vput(k+3,(o<<1)|a)
'''
TITLE='''
def title():
    see(0); begin(); play=1; vput(0xA3,0); vc(0,0xC0); signs(); vc(0,0); pic(TEXTS); see(1); tick=0; tock=0
    while tick!=200: music()
    tick=0; tock=0
'''
RACE='''
def race_in():
    for i in down(4): shape(i,1)
    vput(0xA3,0); rr=0
    for i in down(ROWS): road()
def at(d):
    # depth d: q the line, w half the road, m its middle
    d=d>>2; q=RY[d]; w=RW[d]; m=mul(bend-128,RB[d]); m=80+asr(m)
def race_out():
    ready()
    for i in down(NC):
        at(y[i]); a=x[i]-128; a=mul(a,w)<<1; a=m-4+a; d=i<<2
        if q>140: vd[d]=q-16; vd[d+1]=a-4; vd[d+2]=CCOL[i]|4
        else: vd[d]=q-6; vd[d+1]=a; vd[d+2]=CCOL[i]
    for i in down(4):
        d=(i<<6)-pos; at(d); q=q&254; c=0x27
        if q>130: c=0x37
        ch(i<<1,m-w-4,q-12,c,1); ch((i<<1)+1,m+w-4,q-12,c,1)
    fl=2
    for kk in down(RPP): road()
def road():
    # one line of the road for the second chip
    rr+=1
    if rr>=ROWS: rr=0
    at(RD[rr]); a=(m-w-2)>>2; b=(m+w-2)>>2; e=(m-2)>>2; vc(0,0x80); vc(rr+7,0); g=0xA1; o=0x90; q=0xA0
    if (rr-(pos>>4))&1: g=0xA2; o=0xF0; q=0xA1
    d=0
    while d!=a: vp(0xA3,g); d+=1
    vp(o,0xA0); d+=1
    while d<b:
        if d==e: vp(0xF0,q)
        else: vp(0x80,0xA0)
        d+=1
    vp(o,0xA0); d+=1
    while d<40: vp(0xA3,g); d+=1
def race_sum(): i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])
'''
CROWD='''
def crowd_in():
    vput(0xA3,0)
    for i in down(4):
        j=i; four(j,20,FLY[j],0x3A,PCOL[j]^6); i=j
def crowd_out():
    ready()
    for i in down(CN):
        b=FLY[i&3]-HOPT[h[i]]; a=8+x[i]
        if i<4: d=i<<2; vd[d]=b-2; vd[d+1]=a; vd[d+2]=CCOL[i]
        else:
            c=0x34+((vy[i]>>2)&1)
            ch(i-4,a,b,c,PCOL[i&3])
    a=step; drift(0,a); drift(2,a+40); a=-a; drift(1,a); drift(3,a+70)
    fl=2; a=(step>>2)&1
    for i in down(4): shape(i,2+a)
    # the people behind and the water move: each time one of the four signs is made anew
    d=step&3; own(d+3); e=step>>2
    for i in down(10): vp(AUD[((d<<3)&0x18)|((e+i)&7)],0)
def crowd_sum(): i=step&7; sum(x[i]); sum(y[i]); sum(vx[i])
'''
BATTLE='''
def battle_in():
    vput(0xA3,0); px=99; shape(0,4)
    for i in range(1,4): shape(i,4)
def field():
    # the part of the maze round the walker
    a=0; b=0
    if ph[0]>=8: a=7
    if qh[0]>=8: b=8
    if a!=px or b!=py:
        px=a; py=b; vc(0,0x80)
        for g in down(16):
            vc(g+3,0); vp(0x80,0xA0)
            for i in range(36):
                k=0xA2; w=0xC4
                if wall(px+(i>>2),py+(g>>1)): k=0xA1; w=0xB1
                vp(w,k)
def battle_out():
    field(); ready()
    for i in down(4):
        a=ph[i]-px; b=qh[i]-py; d=i<<2
        if a<9 and b<8: a=(a<<4)+(pl[i]>>4)+2; b=(b<<4)+(b<<2)+(ql[i]>>4)+(ql[i]>>6)+38; vd[d]=b; vd[d+1]=a; vd[d+2]=BCOL[i]
        else: vd[d]=0xF8
    for i in down(6):
        # six looks along the way ahead, marked where they end
        a=yaw+i-3; a=a&31; c=SIN[a+8]; d=SIN[a]; a=(ph[0]<<4)|(pl[0]>>4); b=(qh[0]<<4)|(ql[0]>>4); look()
        rl[i]=w; q=(b>>4)-py
        if (a>>4)-px<9 and q<8: ch(i,a-(px<<4),(q<<4)+(q<<2)+(b&15)+37,0x27,7)
        else: ch(i,0,0xF8,12,0)
    fl=2
def battle_sum(): i=step&3; sum(ql[i]); sum(pl[i]); sum(rl[i])
'''
RESULT='''
def result():
    play=0; vput(0xAA,0); see(0); begin(); vput(0xA3,0); signs(); vc(0,0); pic(TEXTS)
    # the slowest second of each scene in pictures a second
    for i in down(4):
        a=vlow[i]; e=0; w=0; b=0
        for k in down(50):
            e=e+SECT[i]
            while e>=a: e=e-a; w+=1
        while w>=10: w=w-10; b+=1
        vc(7+(i<<1),0x20); vc(21,0x40); vp(6,b+48); vp(6,w+48)
    vc(16,0x20); vc(20,0x40); hex(c0); hex(c1); hex(c2); hex(c3)
    i=RIGHT
    if c0!=E0 or c1!=E1 or c2!=E2 or c3!=E3: i=WRONG
    vc(18,0); pic(i); see(1)
    while 1: pass
def hex(o): vp(6,HEX[o>>4]); vp(6,HEX[o&15])
'''
# ---- the second picture chip: 40 by 24 signs of 8 by 10 points in eight colours. 1 red, 2 green, 4 blue; the lowest bit of a line is its left point
TI=[(4,8,"VIDEOPAC+ G7400 BENCHMARK"),(6,15,"VERSION 1"),(10,8,"FOUR SCENES, 42 SECONDS"),(12,8,"IT PLAYS BY ITSELF.")]
RE=[(2,8,"VIDEOPAC+ G7400       V1"),(4,8,"SCENE      LOWEST FPS")]+[(7+2*i,8,n) for i,n in enumerate(("FLIGHT","RACE","CROWD","BATTLE"))]+[(16,8,"CHECK")]
def sg(rows):
    if not rows: return [0]*10
    return [sum(1<<i for i,c in enumerate(r) if c=="#") for r in rows]
UPW=["".join("#" if x+1>=8-(y+1)*.8 else "." for x in range(8)) for y in range(10)]; DNW=[r[::-1] for r in UPW]
DIT=["#.#.#.#.",".#.#.#.#"]*5; DI2=["#...#...","..#...#."]*5; DI3=["........","...#....","........",".......#","........"]*2
BRK=["#######.","#######.","#######.","#######.","........","###.####","###.####","###.####","###.####","........"]; BEA=["########","########","........","##....##",".##..##.","..####..","..####..",".##..##.","##....##","########"]
AUD=[0x18,0x3C,0x3C,0x18,0x7E,0xFF,0xFF,0xDB, 0,0x66,0x66,0x3C,0xFF,0x99,0,0x81, 0xC3,0xC3,0x81,0xE7,0xFF,0x3C,0,0, 0xF0,0x3C,0x0F,3,0,0xC0,0xF0,0x3C]
def rle(cells): # cells: (colours, sign), or a letter
    o=[]; at=None; tx=None
    for c in cells:
        if isinstance(c,str):
            if tx is None: tx=len(o); o.append(128)
            o[tx]+=1; o.append(ord(c)); at=None; continue
        tx=None
        if at is not None and tuple(o[at+1:at+3])==c and o[at]<127: o[at]+=1
        else: at=len(o); o+=[1,*c]
    return o+[0]
def write(t,rows=24):
    q=[P_(0)]*40*rows
    for y,x,w in t:
        for i,c in enumerate(w): q[y*40+x+i]=c
    return rle(q)
def P_(bg,fg=0,k=0): return (0x80|bg<<4|fg,0xA0+k)
def hills(bg,fg,at): # two lines of hills
    r1=[P_(bg)]*40; r2=[P_(bg)]*40
    for x,w in at:
        r1[x+1]=P_(bg,fg,1); r1[x+w]=P_(bg,fg,2)
        for i in range(x+2,x+w): r1[i]=P_(fg)
        r2[x]=P_(bg,fg,1); r2[x+w+1]=P_(bg,fg,2)
        for i in range(x+1,x+w+1): r2[i]=P_(fg)
    return r1+r2
S_=lambda bg,n=1,fg=0,k=0: [P_(bg,fg,k)]*40*n
N_=lambda w,n: [P_(0)]*3+list(w)+[P_(0)]*(37-len(w))+[P_(0)]*40*(n-1)
VF=rle(N_('FLIGHT',2)+S_(4,3)+S_(4,1,6,3)+S_(6,2)+hills(6,5,((3,6),(14,3),(24,8)))+S_(2,2,6,6)+S_(2,3,3,5)+S_(2,7,3,4)+S_(2,1))
VR=rle(N_('RACE',2)+S_(4,2)+S_(5,1)+S_(1)+S_(3))
VC=rle(N_('CROWD',2)+S_(4,3,5,3)+S_(3,1,1,1)+S_(4,2,6,4)+S_(5,2,3,5)+S_(3,1,1,1)+S_(4,2,7,3)+S_(1,2,6,4)+S_(3,1,1,1)+S_(4,2,2,5)+S_(5,2,6,3)+S_(3,1,1,1)+S_(4,3,6,6))
VB=rle(N_('BATTLE',24))
VT=write(TI); VE=write(RE); VX=write([(0,8,"AS IT SHOULD BE")],1); VY=write([(0,8,"NOT AS IT SHOULD BE!")],1)
def page(names): return "\n".join(fn[n] for n in names)
class P: pass
def part(k):
    m=Mini(None); regs=dict(a="r2",b="r3",i="r4",d="r5",vput_r="r6",vput_v="r7",vp_t="r6",vp_u="r7",vc_t="r6",vc_u="r7",ch_n="r6",ch_q="r7")
    fixed=["c0","c1","c2","c3","step","play","was","phase","tock","from1","secs","barp","barn","last","worst"]
    m.array(vd=64,qx=4,vlow=4); m.consts(E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255) 
    if k in(0,1,2): m.array(x=[4,4,8][k],y=[4,4,8][k],vx=[4,4,8][k],vy=[4,4,8][k],h=[4,4,8][k])
    if k==2: m.alias(drift_n=("four_n",0),drift_a=("four_p",0))
    if k==3: m.array(ph=4,pl=4,qh=4,ql=4,way=4,h=4,rl=6)
    m.alias(tick=("31",0),fl=("29",0),gc=("30",0)); m.names.add("ch_p")
    m.consts(FN=4,CN=8,NC=4,NR=3,XL=8,XH=150,XR=127,YH=170,YR=127,HX=8,HY=14,FL=4,CWID=144,SLOW=0,MEET=8,STEP=48,TK=TK[k%4],SEC=SEC[k%4],SK=k%4,BARN=STEPS[k%4]//9,NLEN=[6,4,5,6][k%4],QB=[20,20,20,20][k%4],GCTL=0x20,NS=[4,3,3,3][k%4],ROWS=15,RPP=4,TEXTS=[len(VF),0,len(VC),0][k%4],RIGHT=len(VC)+len(VE),WRONG=len(VC)+len(VE)+len(VX))
    m.table("NOTE",[0x92,0x49]*0+[0xCC,0xCC,0xAA,0xCC,0xCC,0xF0,0xAA,0xF0,0xCC,0xCC,0xAA,0xCC,0xF0,0xAA,0xCC,0xF0])
    m.table("PIC",[UF,CA,MN[0]+MN[1],RO][k%4]); m.table("LANE",[-26,0,26,-26])
    m.c=i8048.Cpu({}); m.c.extern=dict(ch=["n","p","q","c","o"],vput=["r","v"],vp=["t","u"],vc=["t","u"],**({"wall":["a","b"],"look":[]} if k==3 else {}))
    if k==3: m.names|={"wall","look"}; m.var("wall_a","wall_b","w","c")
    src=page(["seed","rnd","sum"])+(PLUS+COMMON).replace("gc=0x28","gc=0x20")+(FOUR if k in (0,2) else "")+RUN.replace("SCN",["fly","race","crowd","battle"][k%4])
    for a,b in (("shape(i,0)","shape(i,0)"),): pass
    if k==0: src+=page(["fly_start","fly_step"])+FLY+DRIFT+TITLE
    if k==1: src+=page(["race_start","race_step"])+RACE+MUL
    if k==2: src+=page(["crowd_start","crowd_step"])+CROWD+DRIFT+RESULT
    if k==3: src+=page(["go","battle_start","battle_step"])+BATTLE
    T=""; 
    if k==0: m.table("STR",[255,255,255,0xEE,0x55,0,0,0x11,0xAA,0xEE]); m.table("G",sum([sg(x) for x in ("",UPW,DNW,DIT)],[])); m.table("V",VF+VT); m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(32)]); m.table("SCOL",[0x18,0x08,0x18,0x28]); m.table("FCOL",[1,7,3]); m.table("SQY",[60,84,108,132]); m.table("SQC",[0x3D,0x3F,0x3D,0x3F]); m.table("SQO",[6,7,2,7])
    if k==1:
        z=[max(4,i*4) for i in range(64)]; yy=[min(216,round(84+132*(1-v/256)**2)) for v in z]
        m.table("G",sum([sg(x) for x in ("",DIT,DI2)],[])); m.table("V",VR); m.table("RD",[min(range(64),key=lambda d:abs(yy[d]-(91+10*r)))*4 for r in range(15)]); m.table("RY",yy); m.table("RW",[min(70,round((v-84)*.5+4)) for v in yy]); m.table("RB",[min(120,(i*i)//22) for i in range(64)]); m.table("CCOL",[8,24,56,40])
    if k==2: m.table("G",sum([sg(x) for x in ("",BRK,BEA)],[])); m.table("V",VC+VE+VX+VY); m.table("AUD",AUD); m.table("HEX",b"0123456789ABCDEF"); m.table("SECT",SEC); m.table("CCOL",[8,24,56,40]); m.table("PCOL",[7,3,1,5]); m.table("HOPT",[0,4,8,10,12,14,16,16,16,16,14,12,10,8,4,2]); m.table("FLY",[52,102,152,202])
    if k==3: m.table("G",sum([sg(x) for x in ("",BRK,DI3)],[])); m.table("V",VB); m.table("SIN",[int(63*math.sin(a*math.pi/16))>>3 for a in range(40)]); m.table("BCOL",[56,8,24,40])
    src=src.replace("shape(i,1)","shape(i,0)").replace("shape(i,2+a)","shape(i,a)").replace("shape(0,4)","shape(0,0)").replace("shape(i,4)","shape(i,0)")
    src+="\ndef main():\n"+("    title()\n" if k==0 else "    if phase==2: result()\n" if k==2 else "")+"    scene()\n"+("    phase=2\n" if k==3 else "")+"    asm('mov a,#$%02X\\njmp swb')\n"%(0xAC|3-[1,2,3,2][k])
    if k==0: src=src.replace("    title()\n    scene()","    asm('mov a,#7\\nmovd p4,a\\nmovd p5,a\\nmov a,#15\\nmovd p6,a\\nmov a,#14\\nmovd p7,a'); c0=0; c1=0; c2=0; c3=0; tick=0; tock=0; title(); phase=1\n    scene()")
    for v in fixed: m.var(v)
    m.code(src)
    # the most used names go inside
    use=m.c.use; ins=fixed+["ch_p","ch_c","ch_o"]; names=[n for n,l in m.vars if l==1 and n not in regs and n not in ins]
    ins+=sorted([n for n in names],key=lambda n:-use.get(n,0))[:32-len(ins)]
    w=dict(regs); w.update({n:"i" for n in ins}); w.update(tick="i",fl="i",gc="i")
    m2=Mini(i8048.Cpu(w)); m2.c.extern=m.c.extern; m2.arr=m.arr; m2.tab=m.tab; m2.const=m.const; m2.names=set(m.names); m2.vars=list(m.vars); m2.ali=m.ali; m2.code(src)
    asm='''
;;; vput
vput:	mov a,r6
	mov r0,a
	orl p1,#$10
	anl p1,#$F7
	mov a,r7
	movx @r0,a
	orl p1,#8
	anl p1,#$EF
	ret
;;; vp
vc:	mov r0,#2		; an order for the second picture chip: r6 the value, r7 which order
	jmp vps
vp:	mov r0,#0		; a sign for it: r6 colours, r7 which one
vps:	orl p1,#$18
	anl p1,#$DF
	mov a,r6
	movx @r0,a
	inc r0
	mov a,r7
	movx @r0,a
	mov r0,#6
	mov r6,#40
@2:	movx a,@r0		; busy? But never wait for ever
	jb7 @3
	jmp @4
@3:	djnz r6,@2
@4:	orl p1,#$20
	anl p1,#$EF
	ret
;;; ch
ch:	mov a,r6
	rl a
	rl a
	add a,#16
	mov r1,a
	mov a,r7
	movx @r1,a
	inc r1
	mov r0,#ch_p
	mov a,@r0
	movx @r1,a
	inc r1
	mov a,r7
	rr a
	anl a,#$7F
	cpl a
	inc a
	mov r7,a
	mov r0,#ch_c
	mov a,@r0
	rl a
	rl a
	rl a
	anl a,#$F8
	add a,r7
	movx @r1,a
	inc r1
	mov r7,#0
	jc @1
	inc r7
@1:	mov a,@r0
	swap a
	rr a
	anl a,#1
	xrl a,r7
	mov r7,a
	mov r0,#ch_o
	mov a,@r0
	rl a
	orl a,r7
	movx @r1,a
	ret
'''
    if k==3: asm+=''';;; wall
	room 86
wall:	mov r0,#wall_b		; one bit for each field
	mov%s a,@r0
	anl a,#15
	rl a
	mov r1,a
	mov r0,#wall_a
	mov%s a,@r0
	anl a,#8
	jz @1
	inc r1
@1:	mov%s a,@r0
	anl a,#7
	add a,#lo(bits)
	movp a,@a
	mov r0,a
	mov a,r1
	call maze__get
	anl a,r0
	ret
look:	mov r0,#c		; from a, b in steps of c, d to a wall, 20 at most: w
	mov%s a,@r0
	mov r6,a
	mov r7,#0
@3:	mov a,r2
	add a,r6
	mov r2,a
	mov a,r3
	add a,r5
	mov r3,a
	inc r7
	swap a
	anl a,#15
	rl a
	mov r1,a
	mov a,r2
	cpl a
	jb7 @4
	inc r1
@4:	cpl a
	swap a
	anl a,#7
	add a,#lo(bits)
	movp a,@a
	mov r0,a
	mov a,r1
	call maze__get
	anl a,r0
	jnz @5
	mov a,r7
	xrl a,#20
	jnz @3
@5:	mov r0,#w
	mov a,r7
	mov%s @r0,a
	ret
bits:	db 1,2,4,8,16,32,64,128
	room 1
'''%tuple("" if w.get(n)=="i" else "x" for n in("wall_b","wall_a","wall_a","c","w")); m2.tab["maze"]=[sum(1<<i for i in range(8) if MAZE[y*16+x*8+i]) for y in range(16) for x in range(2)]
    txt=asm+m2.text()
    for n,v in m2.tab.items():
        if n+"__get" in txt: txt+=f";;; T{n}\n\troom {len(v)+4}\n{n}__get:	add a,#lo({n})\n	movp a,@a\n	ret\n{n}:	db "+",".join(map(str,v))+"\n"
    bl=[";;; "+b for b in txt.split(";;; ")[1:]]; bl.sort(key=lambda b:0 if b.startswith(";;; main\n") else 1)
    head='''
	org $400
	jmp boot
	jmp irq
	retr
	nop
	nop
	nop
	jmp main
swb:	outl p1,a		; the other part comes in at the same place
	jmp entry
boot:	dis i
	clr a
	mov r0,#phase
	mov @r0,a
	mov r0,#c0
	mov @r0,a
	dis tcnti
	mov a,#$AF
	jmp swb
entry:	sel rb1
	mov r5,#0
	mov r6,#0
	sel rb0
	sel mb0
	en i
	jmp main
; at the end of every picture: the clock, and half of the 64 bytes for figures and signs
irq:	sel rb1
	mov r3,a
	in a,p1
	mov r4,a
	orl p1,#$30
	anl p1,#$F7
	mov r0,#$A1
	movx a,@r0
	mov a,r4
	orl a,#$28
	anl a,#$EF
	outl p1,a
	inc r7
	mov a,r7
	jnz @1
	mov r0,#tock
	inc @r0
@1:	mov a,r5
	jz @3
	dec r5
	mov r0,#$A0
	mov r2,a
	anl p1,#$F7
	clr a
	movx @r0,a
	orl p1,#8
	mov a,r2
	mov r0,#0
	jb0 @2
	mov r0,#32
@2:	mov r2,#32
@4:	movx a,@r0
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
	inc r0
	djnz r2,@4
	mov r1,#qx		; and where the groups of four are
	mov r0,#$41
	mov r2,#4
@5:	movx a,@r1
	orl p1,#$10		; the memory must not take this value as well
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
	anl p1,#$EF
	inc r1
	mov a,r0
	add a,#16
	mov r0,a
	djnz r2,@5
	mov r0,#$A0
	mov a,r6
	anl p1,#$F7
	movx @r0,a
	orl p1,#8
@3:	mov a,r4
	outl p1,a
	mov a,r3
	retr
'''
    defs="\n".join(m2.ali)+"\n"; ad=32
    for n in ins: defs+=f"{n} = {ad}\n"; ad+=1
    ex=0
    for n,l in m2.vars:
        if n not in w: defs+=f"{n} = {ex}\n"; ex+=l
    def lay(low,high):
        t=defs+head+"".join(low)+"\tdb 0\nlowend:\n\torg $800\n"+"".join(high)+"\tdb 0\nhighend:\n"
        try: o,S=assemble(t,i8048.enc)
        except SystemExit as e:
            if "twice" in str(e): return
            raise
        return (t,o,S) if S["lowend"]<=0x800 else None
    for cut in range(len(bl),0,-1): # fill the first half, then with whatever small piece still fits
        q=lay(bl[:cut],bl[cut:])
        if q: break
    low,high=bl[:cut],bl[cut:]
    for x in list(high):
        g=[y for y in high if y is not x]; v=lay(low+[x],g) if len(x)<1500 else None
        if v: low.append(x); high=g; q=v
    if q[2]["highend"]>0x1000: # another order leaves other holes between the tables
        import random; R=random.Random(k)
        for _ in range(400):
            g=high[:]; R.shuffle(g); v=lay(low,g)
            if v and v[2]["highend"]<q[2]["highend"]: q=v
            if q[2]["highend"]<=0x1000: break
    t,o,S=q
    print("part",k,"low",S["lowend"]-0x400,"high",S["highend"]-0x800,"of 1024 and 2048; outside memory",ex,"names inside",len(ins))
    if S["highend"]>0x1000 : print("TOO LONG")
    return bytes(o.get(a,255)&255 for a in range(0x400,0x1000))
if __name__=="__main__":
    q=[part(k) for k in range(4)]; open(sys.argv[1],"wb").write(q[3]+q[2]+q[1]+q[0])
