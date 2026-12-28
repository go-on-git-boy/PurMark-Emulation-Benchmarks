# build.py OUT.bin [CHECK] : the Tamagotchi P1 (E0C6S46: 4 bits, 32768 cycles a second, 32 by 16 points), 4 pictures a second
import sys,os,math
import e0c62
from mini import Mini
from asm import assemble
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
ST=[int(v) for v in os.environ.get("STEPS","34,25,30,40").split(",")]; W,H=32,16
A=dict(UFO="..XXX...|.XXXXX..|XX.X.XX.|.XXXXX..",JET="X.....X.|XX.X.XX.|.XXXXX..|...X....",BOOM="X..X..X.|..X.X...|.X.X.X..|X..X..X.",SHIP="...X....|..XXX...|.XX.XX..|XXXXXXX.",
 CARB="..XXXX..|.X....X.|XXXXXXXX|X.XXXX.X|XX....XX",CARM="..XX....|.X..X...|XXXXXX..|X....X..",CARS=".XX.....|XXXX....",TREE=".XXX....|XXXXX...|.XXX....|..X.....|..X.....",
 MAN0=".X......|XXX.....|.X......|X.X.....",MAN1=".X......|.XX.....|.X......|.X......",MAN2="XXX.....|.X......|.X......|X.X.....",ROBA=".XXXXXX.|.X.XX.X.|XXXXXXXX|X.XXXX.X|..X..X..|.XX..XX.",ROBB=".XXX....|XX.XX...|.XXX....|.X.X....")
PN=list(A)
# letters of three by five points, drawn for this game
F=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789. ",["25755","65656","34443","65556","74647","74644","34553","55755","72227","11152","55655","44447","57755","65555","25552","65644","25573","65655","34216","72222","55557","55552","55775","55255","55222","71247","25552","26227","61247","61216","55711","74616","34652","71222","25252","25316","00002","00000"]))
SRC='''
def rnd():
    ra=(ra<<2)+ra+17
    return ra>>3
def name(p,l):
    # text p, eight letters, in line l
    a=p<<3
    for i in range(8): b=a+i; letter(i,l,TXT[b])
def tail():
    # end of every step: check number, note, picture, time
    a=step&3; sum(x[a]); sum(y[a]); tune(TUNE[step>>1]); mark(sc)
    show(); ti=ti+wait(4); step+=1
def page(n):
    clr(); name(sc,1); mark(sc); show(); b=wait(n); step=0; ti=0; ra=sc+9
def done(): silent(); total[sc]=ti; sc+=1
def fly():
    page(8)
    for i in range(4): x[i]=(i<<2)+(i<<1); y[i]=i+i; vx[i]=VX[i]; vy[i]=1; h[i]=0
    while step<ST0:
        hills(step<<1&15)
        for i in range(4):
            a=x[i]+vx[i]; x[i]=a
            if a>=24: vx[i]=0-vx[i]
            a=y[i]+vy[i]; y[i]=a
            if a>=8: vy[i]=0-vy[i]; vx[i]=0-vx[i]; h[i]=3
            p=i&1
            if h[i]!=0: h[i]=h[i]-1; p=P_BOOM
            if x[i]<25 and y[i]<12: spr(x[i],y[i],p)
        b=SHX[step&15]; spr(b,11,P_SHIP); b=b+3; a=9-(step&3); dot(b,a); dot(b,a-2)
        tail()
    done()
def race():
    page(8)
    bend=3; way=1; z=0; k=9
    while step<ST1:
        road(); bend=bend+way
        if bend==7: way=255
        if bend==0: way=1
        for i in range(8):
            a=ROAD[(bend<<3)+i]; b=HALF[i]; l=a-b; r_=a+b; j=i+8; dot(l,j); dot(r_,j)
            if step+i&3==0: dot(a,j)
        z=z+1&7; b=(bend<<3)+z; a=ROAD[b]; x[step&3]=a
        if z<3: spr(a-2,z+7,P_CARS)
        elif z<5: spr(a+1,z+6,P_CARM)
        elif z<7: spr(a+1,z+5,P_CARB)
        j=z+4&7
        a=ROAD[(bend<<3)+j]+HALF[j]+2
        if a<28: spr(a,j+5,P_TREE)
        a=SHX[step&15]; y[step&3]=a; spr(a,11,P_CARB)
        tail()
    done()
def crowd():
    page(8)
    for i in range(6): x[i]=(i<<2)+i; vx[i]=1+(i&2)-(i&1)-(i&1)-(i&2); h[i]=0
    while step<ST2:
        floors()
        for i in range(6):
            a=x[i]+vx[i]; x[i]=a
            if a>=29: vx[i]=0-vx[i]; x[i]=x[i]+vx[i]
            b=h[i]; p=P_MAN0+(step+i&1)
            if b!=0: b-=1; h[i]=b; p=P_MAN2
            elif rnd()&7==1: h[i]=4
            y[i]=FLO[i]-HOP[b]; spr(x[i],y[i],p)
        tail()
    done()
def battle():
    page(8)
    cx=1; cy=1; dir=1; rd=5
    while step<ST3:
        clr()
        a=cx+DX[dir]; b=cy+DY[dir]; j=DX[dir+1]; k=DY[dir+1]; wx=a; wy=b
        if step&1:
            if wall(a,b):
                if wall(cx+j,cy+k): dir+=2
                dir=dir+1&3
            else: cx=a; cy=b
        wx=cx; wy=cy; z=0
        while 1:
            if wall(wx-j,wy-k): piece(PL[z])
            else: piece(PL[z]+1)
            if wall(wx+j,wy+k): piece(PR[z])
            else: piece(PR[z]+1)
            wx=wx+DX[dir]; wy=wy+DY[dir]; z+=1
            if wall(wx,wy): piece(PF[z]); break
            if z==3: break
        x[step&3]=cx+dir; y[step&3]=cy+z; rd-=1
        if rd==0: rd=7
        if z>=2:
            if rd<4: spr(12+(step&1),5,P_ROBA)
            else: spr(13+(step&1),6,P_ROBB)
        tail()
    done()
def number(v):
    # speed: 160 * steps / time, as 12.3, in the lower line
    j=0; k=0; a=N0[sc]; b=N1[sc]
    while 1:
        if a<v:
            if b==0: break
            b-=1
        a=a-v; j+=1
        if j==10: j=0; k+=1
    letter(1,1,k+26); letter(2,1,36); letter(3,1,j+26); letter(5,1,5); letter(6,1,15); letter(7,1,18)
def hexa(l,v_): a=v_>>4; letter(l,1,HX[a]); a=v_&15; letter(l+1,1,HX[a])
def main():
    c0=0; c1=0; c2=0; c3=0
    clr(); name(4,0); name(5,1); show(); b=wait(8); b=wait(8); b=wait(8); b=wait(8); b=wait(8); b=wait(8); b=wait(8); b=wait(8)
    sc=0; fly(); race(); crowd(); battle()
    while 1:
        clr(); a=6
        if c0==E0 and c1==E1 and c2==E2 and c3==E3: a=7
        name(a,0); hexa(0,c0); hexa(2,c1); hexa(4,c2); hexa(6,c3); show(); b=wait(8); b=wait(8); b=wait(8); b=wait(8)
        for sc in range(4): clr(); name(sc,0); number(total[sc]); mark(sc); show(); b=wait(8); b=wait(8); b=wait(8)
'''
TX=["FLIGHT  ","RACE    ","CROWD   ","BATTLE  ","TAMA P1 ","BENCH V1","WRONG   ","RIGHT   "]; order="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789. "
def pre(m):
    m.array(x=8,y=8,vx=8,vy=8,h=8,total=4)
    m.c.extern=dict(sum=["v"],spr=["x","y","p"],dot=["x","y"],letter=["c","l","v"],clr=[],show=[],wait=["n"],hills=["p"],road=[],floors=[],tune=["n"],silent=[],mark=["s"],wall=["x","y"],piece=["p"]); T=m.table
    m.consts(**{f'ST{k}':v for k,v in enumerate(ST)},E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255,**{"P_"+n:i for i,n in enumerate(PN)})
    T("TXT",[order.index(c) for t in TX for c in t]); T("VX",[1,-1,2,-2]); T("SHX",[round(12+9*math.sin(i*math.pi/8)) for i in range(16)]); T("HX",[(26+i if i<10 else i-10) for i in range(16)])
    T("N0",[v*160 for v in ST]); T("N1",[v*160>>8 for v in ST]); T("TUNE",[3,2,1,2,3,4,5,4,3,2,1,0,1,2,3,4,5,4,3,2,1,1]); f=lambda i:(i+.7)/8; T("ROAD",[round(16+(b-3.5)*3.2*(1-f(i))**1.6) for b in range(8) for i in range(8)]); T("HALF",[round(1+13*f(i)) for i in range(8)]);
    T("FLO",[1,6,11,1,6,11]); T("HOP",[0,1,1,1,1]); T("DX",[0,1,0,-1,0]); T("DY",[-1,0,1,0,-1]); T("PL",[0,4,8]); T("PR",[2,6,10]); T("PF",[12,12,13,14])
RX=[(0,0),(5,2),(10,4),(13,6)]
def line(P,x0,y0,x1,y1):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(n+1): P.add((round(x0+(x1-x0)*i/n),round(y0+(y1-y0)*i/n)))
def pieces():
    o=[]
    for z in range(3):
        (a,b),(c,d)=RX[z],RX[z+1]
        for side in (0,1):
            m=(lambda x:31-x) if side else (lambda x:x)
            P=set(); line(P,m(a),b,m(c),d); line(P,m(a),15-b,m(c),15-d); line(P,m(c),d,m(c),15-d); o.append(P)
            P=set(); line(P,m(a),d,m(c),d); line(P,m(a),15-d,m(c),15-d); line(P,m(c),d,m(c),15-d); o.append(P)
    for z in (1,2,3):
        a,b=RX[z]; P=set(); line(P,a,b,31-a,b); line(P,a,15-b,31-a,15-b); line(P,a,b,a,15-b); line(P,31-a,b,31-a,15-b)
        P|={(x,y) for x in range(a,32-a) for y in range(b,16-b) if (x+2*(y&1))%4==0 and y%2==0}; o.append(P)
    return o
def paint(P,fixed=False):
    # the points of a picture as a program: address 4 * column + row / 4
    q={}
    for x,y in P: k=x*4+(y>>2); q[k]=q.get(k,0)|1<<(y&3)
    o=[]; at=0
    for k in sorted(q):
        o+=[f"\tld x,#{k}"] if fixed and k-at>1 else ["\tinc x"]*(k-at); at=k
        o.append(f"\tor mx,#{q[k]}")
    return "\n".join(o)+"\n\tjp back\n"
def asm():
    t=''';;; sum : c0 += v, c1 = c1 turned left ^ c0, c2 += c1, c3 = c3 turned left ^ c2
sum:	ld y,#c0
	add my,a
	inc y
	adc my,b
	ld y,#c1
	ldpy a,my
	ld b,my
	add a,a
	adc b,b
	adc a,#0
	ld y,#c0
	xor a,my
	inc y
	xor b,my
	ld y,#c1
	ldpy my,a
	ld my,b
	ld y,#c2
	add my,a
	inc y
	adc my,b
	ld y,#c3
	ldpy a,my
	ld b,my
	add a,a
	adc b,b
	adc a,#0
	ld y,#c2
	xor a,my
	inc y
	xor b,my
	ld y,#c3
	ldpy my,a
	ld my,b
	ret
;;; spr : picture p at x y. The start address 4 x + y / 4, then a jump into the program that draws it for these last two bits of y
spr:	ld y,#spr_p
	ld my,a
	ld a,#1
	ld xp,a
	ld y,#spr_x
	ldpy a,my
	ld b,my
	add a,a
	adc b,b
	add a,a
	adc b,b
	ld xh,b
	ld y,#spr_y
	ld b,my
	rcf
	rrc b
	rcf
	rrc b
	add a,b
	ld xl,a
	ld a,my
	and a,#3
	add a,a
	ld y,#spr_p
	ld b,my
	rcf
	rrc b
	jnc @1
	add a,#8
@1:	jp sprjump
back:	ld a,#0
	ld xp,a
	ret
;;; dot
dot:	ld y,#dot_y
	ldpy my,a
	ld y,#dot_x
	ldpy a,my
	ld b,my
	cp b,#2
	jnc @9
	add a,a
	adc b,b
	add a,a
	adc b,b
	ld xh,b
	ld y,#dot_y
	ld b,my
	rcf
	rrc b
	rcf
	rrc b
	add a,b
	ld xl,a
	ld a,#1
	ld xp,a
	ld a,my
	ld b,#1
	fan a,#1
	jz @1
	add b,b
@1:	fan a,#2
	jz @2
	add b,b
	add b,b
@2:	or mx,b
	ld a,#0
	ld xp,a
@9:	ret
;;; show : the picture goes to the display. Its right half counts backwards
show:	ld a,#1
	ld yp,a
	ld a,#14
	ld xp,a
SHOWCODE
	ld a,#0
	ld yp,a
	ld xp,a
	ret
;;; wait : until n sixteenths of a second have gone since the last time; the true number comes back
wait:	ld y,#wait_n
	ld my,a
	ld a,#15
	ld xp,a
@1:	ld x,#$76
	ld mx,#3	; the watchdog
	ld x,#$25	; the 256 Hz timer counts down
	ld b,mx
	ld y,#last
	ld a,my
	sub a,b
	ld y,#wait_n
	cp a,my
	jc @1
	ld y,#last
	ld my,b
	ld b,#0
	ld xp,b
	ret
;;; tune : note n, 0 to 7
tune:	ld b,#15
	ld xp,b
	ld x,#$74
	ld mx,a
	ld x,#$54
	and mx,#7
	ld b,#0
	ld xp,b
	ret
;;; silent
silent:	ld b,#15
	ld xp,b
	ld x,#$54
	or mx,#8
	ld b,#0
	ld xp,b
	ret
;;; mark : the small picture above the screen that belongs to scene s
mark:	ld b,#14
	ld xp,b
	ld x,#16
	ld b,#1
	fan a,#1
	jz @1
	add b,b
@1:	fan a,#2
	jz @2
	add b,b
	add b,b
@2:	ld mx,b
	ld b,#0
	ld xp,b
	ret
;;; wall : is field x y a wall? The maze repeats every eight fields
wall:	and a,#7
	rcf
	rrc a
	ld b,a
	ld y,#wall_x
	ld a,my
	jc @1
	and a,#7
	jp @2
@1:	or a,#8
@2:	ld x,#14
	call MAZE__get
	ld a,[14]
	ld b,#0
	ret
;;; piece : one part of the picture of the maze
piece:	ld b,#0
	add a,a
	adc b,b
	add a,#(PIECES&15)
	adc b,#(PIECES>>4&15)
	push a
	ld a,#1
	ld xp,a
	pop a
	ld x,#0
	jp sprjump
;;; letter : v at place c of line l, three columns of five points
letter:	ld y,#letter_v
	ldpy my,a
	ld my,b
	add a,a
	adc b,b
	ld y,#letter_v
	add my,a
	inc y
	adc my,b
	ld y,#letter_c
	ld a,my
	ld b,#1
	ld xp,b
	ld xh,a
	ld y,#letter_l
	ld a,my
	add a,a
	ld xl,a
	call column
	call column
	call column
	ld a,#0
	ld xp,a
	ret
column:	ld y,#letter_v
	ldpy a,my
	ld b,my
	call FONT__get
	inc x
	inc x
	ld y,#letter_v
	add my,#1
	inc y
	adc my,#0
	ret
;;; clr
clr:	ld a,#1
	ld xp,a
	ld x,#0
@1:	nop
CLR
	ld a,xh
	cp a,#8
	jnz @1
	ld a,#0
	ld xp,a
	ret
;;; road : empty, the sky with a line under it
road:	ld a,#1
	ld xp,a
	ld x,#0
@1:	nop
ROADCODE
	ld a,xh
	cp a,#8
	jnz @1
	ld a,#0
	ld xp,a
	ret
;;; floors
floors:	ld a,#1
	ld xp,a
	ld x,#0
@1:	nop
FLOORS
	ld a,xh
	cp a,#8
	jnz @1
	ld a,#0
	ld xp,a
	ret
;;; hills : empty, two rows of hills at the bottom, moved by p
hills:	ld y,#ring
	ld yl,a
	ld a,#1
	ld xp,a
	ld x,#0
	ld b,#0
HILLS
	ld a,#0
	ld xp,a
	ret
'''
    show=[]
    for hf in (0,1):
        show.append(f"\tld x,#{hf*128}\n\tld y,#{2*hf}"); g="\tldpx mx,my\n\tinc y\n\tldpx mx,my\n"; b="\n".join(["\tinc y"]*3)
        for x in range(16):
            if x==8: show.append("\tinc x\n\tinc x")
            show.append(g+b)
        for x in range(31,15,-1):
            if x==31: show.append(f"\tld x,#{hf*128+40}")
            if x==23: show.append(f"\tld x,#{hf*128+58}")
            show.append(f"\tld y,#{x*4+2*hf}\n"+g.rstrip())
    t=t.replace("SHOWCODE","\n".join(show)).replace("ROADCODE","\n".join("\tlbpx $80\n\tlbpx 0" if x%4 else "\tlbpx $C0\n\tlbpx 0" for x in range(8))).replace("FLOORS","\n".join("\tlbpx $20\n\tlbpx $84" for x in range(8))).replace("CLR","\n".join(["\tlbpx 0"]*16))
    t=t.replace("HILLS","\n".join("\tlbpx 0\n\tldpx mx,b\n\tldpx mx,my\n\tinc y" for x in range(32)))
    # a picture for every one of the four heights; the jump table has two words for each of them
    names=[]
    for i,n in enumerate(PN):
        for h in range(4): names.append(f"S{i}_{h}"); t+=f";;; {names[-1]}\n{names[-1]}:\n"+paint({(x,y+h) for y,r in enumerate(A[n].split("|")) for x,c in enumerate(r) if c=="X"})
    for i,P in enumerate(pieces()): names.append(f"Q{i}"); t+=f";;; Q{i}\nQ{i}:\n"+paint(P,True)
    return t,names
hh=[round(1.7+1.4*math.sin(i*math.pi/8)+.8*math.sin(i*math.pi*3/8)) for i in range(16)]
AR={}
def compile(hot):
    m=Mini(e0c62.Cpu(hot)); pre(m); AR.update({f"{n}_{p}":i for n,ps in m.c.extern.items() for i,p in enumerate(ps)}); m.names|={"last","ring"}|set(AR); m.code(SRC); return m
m=compile([]); one=[n for n,l in m.vars if l==1]; use=m.c.use
hot=sorted(one,key=lambda n:(-use.get(n,0),n))[:7]; m=compile(hot)
D="".join(f"{n} = {2*i}\n" for i,n in enumerate(hot)); at=16
for n,l in m.vars:
    if l>1: D+=f"{n} = {at}\n"; at+=16
D+=f"ring = {at}\n"; ring=at; at+=48
for n,l in m.vars:
    if l==1 and n not in hot: D+=f"{n} = {at}\n"; at+=2
D+=f"last = {at}\n"; at+=1; D+="".join(f"{a} = {at+2*i}\n" for a,i in AR.items()); at+=6; print("memory",at,"of 230 nibbles; fast ones:",*hot); assert at<228
code,names=asm(); m.table("MAZE",[int(c=="X") for r in "XXXXXXXX,X.....X.,X.XXX.X.,X.X...X.,X.X.XXX.,X.......,XXX.X.XX,....X...".split(",") for c in r])
m.table("FONT",[sum((int(F[c][y])>>(2-x)&1)<<(y+1) for y in range(5)) for c in order for x in range(3)])
def tab(n): v=m.tab[n]; return f"\troom {len(v)+3}\n{n}__get:\tadd a,#({n}&15)\n\tadc b,#({n}>>4&15)\n\tjpba\n{n}:\n"+"".join(f"\tretd {q}\n" for q in v)
first="\torg 0\n"+"".join(("PIECES:" if n=="Q0" else "")+f"\tjpl {n}\n" for n in names)+"sprjump:\tjpba\n"+tab("MAZE")
nl="\n"
start="\torg $100\n\tdi\n\tld a,#0\n\tld xp,a\n\tld yp,a\n\tld b,#15\n\tld spl,b\n\tld sph,b\n\trdf\n\tld x,#0\nzero:"+"\tldpx mx,a\n"*16+"\tld b,xh\n\tcp b,#0\n\tjnz zero\n\tld x,#ring\n"+"".join(f"\tldpx mx,#{0xF0>>v&15}\n" for v in hh*3)+"\tld b,#14\n\tld xp,b\n\tld x,#0\nzero2:"+"\tldpx mx,a\n"*16+"\tld b,xh\n\tcp b,#0\n\tjnz zero2\n\tld b,#15\n\tld xp,b\n\tld x,#$71\n\tld mx,a\n\tld x,#$26\n\tldpx mx,a\n\tld mx,a\n\tld x,#$79\n\tld mx,#2\n\tld x,#$78\n\tld mx,#3\n\tld xp,a\n\tjp main\n"
bl=[tab(n) for n in sorted(m.tab,key=lambda n:-len(m.tab[n])) if n!="MAZE"]
# bank 1 holds the pictures that are programs: jumps reach them, calls would not
draw=code[code.index(";;; S0_0"):].split(";;; ")[1:]; code=code[:code.index(";;; S0_0")]; n1=0; low=[]; high=[]
for q in draw:
    k=q.count("\n\t")+3
    if n1+k<2040: high.append(q); n1+=k
    else: low.append(q)
cut=lambda L:"".join(q.split("\n",1)[1] for q in L)
text=D+first+start+e0c62.tidy(m.text())+code+cut(low)+"".join(bl)+"last_word:\n\torg $1000\n"+cut(high)+"last_high:\n"
o,S=assemble(text,e0c62.enc,12); open("/tmp/tama.asm","w").write(text); open("/tmp/tama.sym","w").write("\n".join(f"{v:x} {k}" for k,v in sorted(S.items(),key=lambda t:t[1]) if v>255 and "__" not in k))
print("words",S["last_word"],"of 4096 and",S["last_high"]-4096,"of 2048"); assert S["last_word"]<=4096 and S["last_high"]<=0x1800
open(sys.argv[1],"wb").write(b"".join(bytes([o.get(a,0xFFB)>>8,o.get(a,0xFFB)&255]) for a in range(6144)))
