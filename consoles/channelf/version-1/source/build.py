# build.py OUT.chf [EXPECT] [ONLY] : the whole game. Needs python3 only: the compiler (mini.py) and the assembler (asm.py, f8.py) are here
# The program is six parts of 2.5 KB; each has the 64 bytes of memory for itself, only the check number and the tone stay.
import sys,math,ast,re
import f8
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
EXP=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16)
STEPS=[196,208,254,254]; POS={4:0,0:1,1:2,2:3,3:4,5:5} # title, scenes, results
fn={f.name:ast.unparse(f) for f in ast.parse(LOGIC).body}; page=lambda names:"\n".join(fn[n] for n in names)
MUL='''
def mul(u,v):
    a=0; sg=u^v
    if neg(u): u=-u
    if neg(v): v=-v
    for k in down(7):
        if u&1: a=a+v
        a=a>>1; u=u>>1
    if neg(sg): return -a
    return a
'''
def b8(rows,n=7): return [sum(1<<(7-i) for i,c in enumerate(q[:8].ljust(8,".")) if c in "#X") for q in (rows+["........"]*n)[:n]]
P={"blank":[0]*7}
P["ufo"]=b8(["..XXXX..","XXXXXXXX","X.X..X.X","XXXXXXXX","..XXXX.."]); P["ship"]=b8(["...X....","...X....","..XXX...",".XXXXX..","XXXXXXX.","XX.X.XX."]); P["cloud"]=b8(["..XX....",".XXXXX..","XXXXXXXX",".XXXXXX."])
P["car"]=b8([".XXXXX..",".X...X..","XXXXXXX.","XX.X.XX.","XXXXXXX.","XX...XX."]); P["car2"]=b8(["........","..XX....",".X..X...",".XXXX...",".X..X..."]); P["tree"]=b8(["..X.....",".XXX....","XXXXX...",".XXX....","..X.....","..X....."]); P["tree2"]=b8(["........","........","..X.....",".XXX....","..X....."]); P["dot"]=b8(["X"])
for k,m_ in enumerate((0,2)): P[f"man{k}"]=b8(["..XX....","..XX....",".XXXX...","X.XX.X..","..XX....",".X..X...","X....X.."] if k==0 else ["..XX....","..XX....",".XXXX...",".XXXX...","..XX....","..XX....","..XX...."])
P["fan"]=b8(["..X.....","X.X.X...",".XXX....","..X.....",".X.X...."]); P["rob"]=b8([".XX.....","XXXX....","XXXX....",".XX.....","X..X...."])
def part(k):
    big=k>3; org=0x800+POS[k]*0xA00
    text={4:["CHANNEL F","BENCHMARK 1","42 SECONDS FROM","FLIGHT TO RESULTS"],5:["RESULTS","FULL SPEED IS","42 SECONDS","SAME RUN","RIGHT","WRONG"]}.get(k) or [["FLIGHT","RACE","CROWD","BATTLE"][k]]
    chars=sorted(set("".join(text))-{" "}|(set("0123456789ABCDEF") if k==5 else set()))
    pn=["blank"]+{0:["ufo","ship","cloud"],1:["car","car2","tree","tree2","dot"],2:["man0","man1","fan"],3:["rob","dot"]}.get(k,[])+chars; PI={n:i for i,n in enumerate(pn)}
    letter=lambda c:[v<<3 for v in glyph(c)]
    pics=sum((P[n] if n in P else letter(n) for n in pn),[])
    # places named directly: r0 to r3 belong to the drawing
    where=dict(a=4,b=5,i=6,d=7,tmp1=8,tmp0=9,spr_g=0,spr_x=1,spr_y=2,spr_c=3,box_w=0,box_x=1,box_y=2,box_c=3)
    ext=dict(spr=["x","y","g","c"],box=["x","y","w","c"])
    if k==3: ext["wall"]=["a","b"]
    def make(level):
        m=Mini(f8.Cpu(where,level)); m.c.extern=ext; m.names|=set(where); 
        if k==3: m.names|={"wall"}; m.var("wall_a","wall_b")
        for v in ["c0","c1","c2","c3","tone","step"]: m.var(v)
        if k<3: m.array(**{v:4 for v in ("x","y","vx","vy","h")} if k!=1 else {v:3 for v in ("x","y","vx","vy","h")})
        if k==0: m.array(ox=4,oy=4)
        if k==1: m.array(ox=3,oy=3,om=4)
        if k==2: m.array(ox=4,oy=4)
        if k==3: m.array(ph=3,pl=3,qh=3,ql=3,way=3,ox=3,oy=3,lx=2,ly=2)
        m.consts(FN=4,CN=4,NC=3,NR=2,XL=4,XH=97,XR=63,YH=27,YR=15,HX=8,HY=5,FL=2,CWID=92,SLOW=0,MEET=5,STEP=48,STEPS=STEPS[k%4],BARN=STEPS[k%4]//10,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255,**{"P_"+n:v for n,v in PI.items() if len(n)>1})
        m.table("PICS",pics); m.table("T0",sum(([PI[c] if c!=" " else 0 for c in t.ljust(17)] for t in text),[]))
        if k==5: m.table("HEX",[PI[c] for c in "0123456789ABCDEF"])
        if k==0: m.table("SIN",[24*math.sin(a*math.pi/16) for a in range(32)]); m.table("LINE",[43,44,46,48,51,54,57,60]); m.table("CX",[8,40,70])
        if k==1:
            yy=[round(24+36*(1-i/64)**1.8) for i in range(64)]; m.table("RY",yy); m.table("RW",[round((v-24)*1.15+3) for v in yy]); m.table("RB",[min(120,(i*i)//26) for i in range(64)]); m.table("CARS",[PI["car2"]]*4+[PI["car"]]*4); m.table("LANE",[-26,0,26,-26])
        if k==2: m.table("HOPT",[0,1,2,3,3,4,4,4,4,4,3,3,2,1,1,0]); m.table("FLY",[17,31,17,31])
        if k==3: m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); m.tab["maze"]=[sum(1<<(7-i) for i in range(8) if MAZE[y*16+x*8+i]) for y in range(16) for x in range(2)]
        nx="    asm('jmp $%X')\n"%(0x802+0xA00*(POS[k]+1))
        COMMON='''
def blank(c):
    # the whole picture in one colour, rows black behind
    for j in down(64): box(0,j,125,0); box(125,j,2,0)
def rows(j,n,a,b):
    # n rows from j on get the colours behind them
    for d in down(n): box(125,j+d,1,a); box(126,j+d,1,b)
def text(p,w,n,c):
    # n letters from place p of the text, w: line, j: column
    for i in down(n): spr(j+(i<<2)+(i<<1),w,T0[p+i],c)
'''
        LOOP='''
def main():
    blank(0); START; j=5; text(0,4,6,1); box(60,7,40,1); box(60,9,40,1); IN; step=0
    for w in down(150):
        for d in down(125): pass
    while step!=STEPS:
        tone=TONE[step&31]; STEP; OUT; SUM
        box(BAR[step>>1],8,1,1); step+=1
    tone=0; box(0,0,1,0)
'''+nx
        SUM3="i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])"
        if k<4: m.table("BAR",[60+i*80//STEPS[k] for i in range(STEPS[k]//2)]); m.table("TONE",[0,0,0,0,0,0,0,0]*4 if 0 else [v for v in (0x80,0x80,0,0,0xC0,0xC0,0,0,0x80,0x80,0,0,0x80,0,0xC0,0,0x40,0x40,0,0,0xC0,0xC0,0,0,0x80,0x80,0,0,0xC0,0,0x40,0)])
        if k==0: src=page(["seed","rnd","sum","fly_start","fly_step"])+COMMON+'''
def fly_in():
    rows(14,28,2,0); rows(42,20,0,2)
    for i in down(4): ox[i]=x[i]; oy[i]=y[i]+14
    land=0; sh=40
def fly_out():
    for i in down(FN): 
        spr(ox[i],oy[i],P_ufo,0); a=x[i]; b=y[i]+14; ox[i]=a; oy[i]=b
        if h[i]!=0: d=1
        else: d=2
        spr(a,b,P_ufo,d)
    a=(pos>>2)&7
    if a!=land:
        for i in down(2): d=LINE[(land+(i<<2))&7]; box(4,d,100,0); d=LINE[(a+(i<<2))&7]; box(4,d,100,3)
        land=a
    a=40+SIN[(step>>2)&31]
    for i in down(3): b=50+((i&1)<<2); spr(sh+(i<<3)+i,b,P_ship,0); spr(a+(i<<3)+i,b,P_ship,i+1)
    sh=a
'''+LOOP.replace("START","fly_start()").replace("IN;","fly_in();").replace("STEP;","fly_step();").replace("OUT;","fly_out();").replace("SUM",SUM3)
        if k==1: src=page(["seed","rnd","sum","race_start","race_step"])+MUL+COMMON+'''
def race_in():
    rows(14,10,2,0); rows(24,38,0,2)
    for i in down(4): om[i]=54
    for i in down(3): ox[i]=4; oy[i]=50
def at(d):
    # depth d: q the line, w half the road, m its middle
    d=d>>2; q=RY[d]; w=RW[d]; m=RB[d]; m=mul(bend-128,m); m=54+asr(m,2)
def post(m,c):
    if q>44: b=P_tree
    elif q>32: b=P_tree2
    else: b=P_dot
    if m-w>=4 and m>=w: spr(m-w,q-4,b,c)
    if m+w<98: spr(m+w,q-4,b,c)
def race_out():
    for i2 in down(4): at((i2<<6)-opos); post(om[i2],0); at((i2<<6)-pos); om[i2]=m; post(m,3)
    opos=pos
    for i in down(NC):
        at(y[i]); a=mul(x[i]-128,w); a=m-3+a+a
        if a<4 or a>=98: a=4
        d=oy[i]; spr(ox[i],d,CARS[d>>3],0); d=q-4; ox[i]=a; oy[i]=d; spr(a,d,CARS[d>>3],i+1)
'''+LOOP.replace("START","race_start(); opos=0").replace("IN;","race_in();").replace("STEP;","race_step();").replace("OUT;","race_out();").replace("SUM",SUM3.replace("&3; ","&1; "))
        if k==2: src=page(["seed","rnd","sum","crowd_start","crowd_step"])+COMMON+'''
def crowd_in():
    rows(14,48,2,3); box(4,27,100,3); box(4,41,100,3)
    for i in down(16): spr(5+(i<<2)+(i<<1),44,P_fan,1); spr(5+(i<<2)+(i<<1),52,P_fan,1)
    for i in down(4): ox[i]=4; oy[i]=17
def crowd_out():
    for i in down(CN):
        spr(ox[i],oy[i],P_man0+((vy[i]+255>>2)&1),0); a=x[i]+4; b=FLY[i]-HOPT[h[i]]; b+=2; ox[i]=a; oy[i]=b
        spr(a,b,P_man0+((vy[i]>>2)&1),1+(i&1))
    # the watchers: a wave goes through them
    for d in down(5):
        a=(step-d)&15; a=5+(a<<2)+(a<<1); b=2
        if d>=4: b=1
        spr(a,44,P_fan,b); spr(a,52,P_fan,b)
'''+LOOP.replace("START","crowd_start()").replace("IN;","crowd_in();").replace("STEP;","crowd_step();").replace("OUT;","crowd_out();").replace("SUM",SUM3)
        if k==3: src=page(["seed","rnd","sum","go","battle_start","battle_step"]).replace("h[g] = 0","pass").replace("1 + (g << 1) + g","1 + (g << 1)").replace("if h[g] != 0:\n            h[g] = h[g] - 1\n        elif go","if go")+COMMON+'''
def battle_in():
    py=99; rows(14,48,2,3)
def line(n,e):
    # line n of the part of the maze round the walker: 16 fields of 6 by 5 points. e: also the free ones
    for i in down(16):
        c=0
        if wall(i,n+py): c=1
        if c+e!=0:
            d=(n<<2)+n+15
            for q in down(5): box(5+(i<<2)+(i<<1),d+q,6,c)
def battle_out():
    if step!=0:
        for i in down(2): spr(lx[i],ly[i],P_dot,0)
    a=0
    if qh[0]>=8: a=7
    if a!=py:
        py=a
        for j in down(9): line(j,1)
    ln-=1
    if ln>=9: ln=8
    line(ln,0)
    for i in down(3):
        a=pl[i]>>4; a=(ph[i]<<2)+(ph[i]<<1)+(a>>2)+(a>>3)+4; b=qh[i]-py
        if b>=9: b=0
        b=(b<<2)+b+15
        if ql[i]<80: b-=2
        elif ql[i]>=176: b+=2
        if step!=0: spr(ox[i],oy[i],P_rob,0)
        ox[i]=a; oy[i]=b; spr(a,b,P_rob,i+1)
    for i in down(2):
        # two looks along the way ahead, marked where they end
        d=(yaw+(i<<2)-2)&31; a=(ph[0]<<4)|(pl[0]>>4); b=(qh[0]<<4)|(ql[0]>>4); w=0; c=asr(SIN[d+8],3); d=asr(SIN[d],3)
        while w!=20:
            q=a; j=b; a=a+c; b=b+d; w+=1
            if wall(a>>4,b>>4): break
        sum(w); a=(q>>2)+(q>>3)+5; b=(j>>2)+(j>>4)+15
        if py!=0: b=b-35
        if b>=60: b=16
        lx[i]=a; ly[i]=b; spr(a,b,P_dot,2)
'''+LOOP.replace("START","battle_start()").replace("IN;","battle_in();").replace("STEP;","battle_step();").replace("OUT;","battle_out();").replace("SUM","i=step&1; sum(ql[i]); sum(pl[i])")
        if k==4: src=COMMON+'''
def main():
    tone=0; blank(0); j=4; text(0,8,9,1); text(17,18,11,1); text(34,34,15,1); text(51,44,17,1); c0=0; c1=0; c2=0; c3=0
    for w in down(250):
        for i in down(10):
            for d in down(125): pass
'''+nx
        if k==5: src=COMMON+'''
def hexd(a): spr(j,43,HEX[a>>4],1); j+=6; spr(j,43,HEX[a&15],1); j+=6
def main():
    blank(0); j=5; text(0,6,7,1); text(17,18,13,1); text(34,27,10,1); text(51,43,8,1); j=57; hexd(c0); hexd(c1); hexd(c2); hexd(c3); j=5
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(68,53,5,1)
    else: text(85,53,5,1)
    while 1: pass
'''
        m.code(src); return m
    m=make({}); m=make({**f8.levels(m.c.calls),"main":3}); L=f8.levels(m.c.calls); over={n:v for n,v in L.items() if v>2 and n!="main"}
    if over: print("part",k,"too deep",over)
    asm='''
; picture g at x,y in colour c: 7 rows of 8 points, only those that are set
spr:	lr a,r3
	com
	sl 4
	sl 1
	sl 1
	outs 1
	dci PICS
	lr a,r0
'''+"\tadc\n"*7+'''	lis 7
	lr r3,a
@1:	lm
	lr r0,a
	lr a,r2
	com
	ni $3F
	lisu (tone)>>3
	lisl (tone)&7
	xs s
	outs 5
	lr a,r1
	lr 9,a
	lr a,r0
	ci 0
	bz @4
@2:	lr a,r0
	as 0
	lr r0,a
	bnc @3
	lr a,9
	com
	outs 4
	li $60
	outs 0
	li $50
	outs 0
@3:	lr a,9
	inc
	lr 9,a
	lr a,r0
	ci 0
	bnz @2
@4:	lr a,r2
	inc
	lr r2,a
	dec 3
	bnz @1
	pop
; w points from x,y on
box:	lr a,r3
	com
	sl 4
	sl 1
	sl 1
	outs 1
	lr a,r2
	com
	ni $3F
	lisu (tone)>>3
	lisl (tone)&7
	xs s
	outs 5
@1:	lr a,r1
	com
	outs 4
	li $60
	outs 0
	li $50
	outs 0
	lr a,r1
	inc
	lr r1,a
	dec 0
	bnz @1
	pop
'''
    if k==3: asm+='''
wall:	lisu (wall_b)>>3	; one bit for each field
	lisl (wall_b)&7
	lr a,s
	ni 15
	sl 1
	lr r0,a
	lisu (wall_a)>>3
	lisl (wall_a)&7
	lr a,s
	ni 8
	bz @1
	lr a,r0
	inc
	lr r0,a
@1:	lr a,s
	ni 7
	inc
	lr r3,a
	dci maze
	lr a,r0
	adc
	lm
@2:	dec 3
	bz @3
	sl 1
	br @2
@3:	ni $80
	pop
'''
        # wall keeps r1 and r2; r0 and r3 are free there
    def alloc(m): # names that only one function needs share their places with those of functions that never run at the same time
        KEEP={"nj","pos","want","bend","ra","rb","rc","rx","turn","yaw","opos","oc","land","sh","py","ln"}; o=""; free=list(range(16,58))+[10,11,63]
        if k in(4,5): free=list(range(16,58))+[10,11]
        fix={n:58+j for j,n in enumerate(["c0","c1","c2","c3","tone"])}; one=[n for n,l in m.vars if l==1 and n not in where and n not in fix]
        def reach(f,seen=None):
            seen=set() if seen is None else seen
            for g in m.c.calls.get(f,()):
                if g not in seen: seen.add(g); reach(g,seen)
            return seen
        R={f:reach(f) for f in m.c.calls}; arg={f"{f}_{a}":f for f,p in list(m.funcs.items())+list(ext.items()) for a in p}
        for n,l in m.vars:
            if l>1: a=free[0]; o+=f"{n} = {a}\n"; free=free[l:]
        for n,a in fix.items(): o+=f"{n} = {a}\n"
        slots=[]
        for n in one:
            u={arg[n]} if n in arg else m.c.users.get(n,set())
            if n in KEEP or len(u)!=1: o+=f"{n} = {free.pop(0)}\n" if free else (print("no place for",n) or f"{n} = 63\n"); continue
            f=next(iter(u))
            for s in slots:
                if all(f!=g and g not in R.get(f,()) and f not in R.get(g,()) for g in s[1]): s[1].append(f); s[2].append(n); break
            else: slots.append([0,[f],[n]])
        for s in slots:
            a=free.pop(0) if free else (print("no place for",s[2]) or 63); o+="".join(f"{n} = {a}\n" for n in s[2])
        return o,len(free)
    defs,left=alloc(m)
    t=defs+f"	org ${org:X}\n	db $55,0\n	jmp main\n"+m.text()+asm+"".join(f"{n}:	db "+",".join(map(str,v))+"\n" for n,v in m.tab.items())+"theend:\n"
    open(f"/tmp/chf-{k}.asm","w").write(t); o,S=assemble(t,f8.enc)
    print("part",k,"bytes",S["theend"]-org,"places left",left)
    if S["theend"]-org>2560: print("TOO LONG")
    return bytes(o.get(a,255)&255 for a in range(org,org+0xA00))
if __name__=="__main__":
    q=[part(k) for k in (4,0,1,2,3,5)]; open(sys.argv[1],"wb").write(b"".join(q))
