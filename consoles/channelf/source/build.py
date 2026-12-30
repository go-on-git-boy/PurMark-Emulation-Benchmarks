# build.py OUT.chf : PurMark for the Channel F, version 2. Needs python3 with Pillow and numpy.
# The sim and its check number are version 1's (logic.py). The pictures are drawn here on the computer (render.py, art.py),
# and the console only writes the points that change from one step to the next. One routine does all drawing.
import sys,math,ast,os
import numpy as np
import f8
from mini import Mini
from asm import assemble
from common import *
from logic import LOGIC
import render
EXP=int(open("check.txt").read(),16)
STEPS=[196,208,254,254]
PAD=[int(v) for v in open("pad.txt").read().split()]          # how long a step waits after drawing: FLIGHT RACE CROWD BATTLE and the title, measured in FreeChaF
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
# ------------------------------------------------------------------ pictures as lists of runs
def arr(p):
    a=np.array(p.im,dtype=np.uint8)
    a[:,125]=2; a[:,126]=2                    # every row gets the light grey background
    return a
def runs(prev,cur):
    """[(y,x,n,c)]: the points that differ, joined into level lines of one colour"""
    out=[]
    for y in range(64):
        x=0
        while x<128:
            if prev is not None and prev[y,x]==cur[y,x]: x+=1; continue
            c=cur[y,x]; end=x+1; j=x+1
            while j<128 and cur[y,j]==c and j-x<255:
                if prev is None or prev[y,j]!=c: end=j+1
                elif j-end>=3: break
                j+=1
            out.append((y,x,end-x,int(c))); x=end
    return out
UNIT_POINT,UNIT_RUN=1.0,3.0
POINT=0.035       # waiting units that drawing one point stands for
def pack(q):
    """runs of one colour, in reading order: a new row or a long way takes two bytes, the next one on the row takes one"""
    o=[]; count=0; ly=lx=None
    for y,x,n,c in q:
        while n:
            if y==ly and 0<x-lx<16 and n: m=min(n,8); o.append((x-lx)<<3|(m-1))
            else:
                m=min(n,4); o+=[0x80|((~y)&63)<<1|((m-1)>>1), ((m-1)&1)<<7|x]
            count+=1; ly,lx=y,x; x+=m; n-=m
            if count==255: yield count,o; o=[]; count=0; ly=None
    if count: yield count,o
def frame_bytes(prev,cur,target):
    r=runs(prev,cur); cost=sum(n*UNIT_POINT+UNIT_RUN for y,x,n,c in r)
    wait=max(0,min(255,round(target-cost*POINT))) if target else 0
    o=[wait]
    for c in (0,1,2,3):
        for count,body in pack([t for t in r if t[3]==c]): o+=[count,((~c)&3)<<6]+body
    return o+[0],cost
def stream(k):
    n=STEPS[k]; pics=[arr(render.SCENES[k](round(i*351/(n-1)))) for i in range(n)]
    out,c0=frame_bytes(None,pics[0],0); costs=[]
    prev=pics[0]
    for i in range(n):
        b,c=frame_bytes(prev,pics[i],PAD[k]); out+=b; costs.append(c); prev=pics[i]
    print("scene",k,"bytes",len(out),"first",c0,"cost a step: mean",round(sum(costs)/n),"max",max(costs))
    return out
def tones(k):
    """the tune as the console's three tones, one for every two steps: from the notes of RIFFAGE. In CROWD the farts are
    short low blips between the notes."""
    z=np.load("arr2.npz"); F,A,va=z['f'],z['a'],z['va']
    starts=[14.5,4,25,35.5,0]; t0=starts[k]; n=STEPS[k]//2 if k<4 else 40; dur=10.5 if k<4 else 4; out=[]
    for i in range(n):
        t=t0+i*dur/n; j=min(int(t*60),A.shape[1]-1); slot=min(int(t*12),F.shape[1]-1)
        a=A[:,j:j+int(dur/n*60)+1].max(axis=1); v=int(np.argmax(a)); f=F[v,slot]
        tone=0
        if a[v]>(0.015,0.06,0.06,0.02,0.06)[k]*A.max() and f>0: tone=0xC0 if f<95 else 0x80 if f<140 else 0x40
        if k==2 and va[j:j+6].max()>.02 and i%FART==0: tone=0 if os.environ.get('NOFART') else 0xC0
        elif k==2 and tone==0xC0: tone=0x80          # in CROWD only the farts are low
        if i%GATE or (k==2 and i%6==3) or (k==0 and i%8==7): tone=0        # the console has one loudness: gaps make it softer
        if os.environ.get('ONLYFART') and not (k==2 and tone==0xC0 and va[j:j+6].max()>.02 and i%FART==0): tone=0
        if k==0 and tone==0xC0 and i%4<2: tone=0x80
        if k in(0,3) and tone==0 and out and out[-1]: tone=out[-1]
        out.append(tone)
    return out
GATE,FART=1,10
def const_table(name,v): return name+":\n"+"".join("\tdb "+",".join(str(int(a)&255) for a in v[i:i+24])+"\n" for i in range(0,len(v),24))
DRAW='''
; draws one list from DC on: a waiting time, then groups (count, colour, then y, x, n for each run), 0 ends it
draw:	lm
	lr r3,a
	lisu (tone)>>3
	lisl (tone)&7
@g:	lm
	ci 0
	bz @w
	lr r0,a
	lm
	outs 1
@r:	lm
	lr r2,a
	ni $80
	bz @n
	lr a,r2
	sr 1
	ni $3F
	xs s
	lr r4,a
	outs 5
	lr a,r2
	ni 1
	sl 1
	lr r2,a
	lm
	lr r5,a
	ni $80
	bz @1
	lr a,r2
	inc
	lr r2,a
@1:	lr a,r2
	inc
	lr r2,a
	lr a,r5
	ni $7F
	lr r5,a
	br @go
@n:	lr a,r2
	sr 1
	sr 1
	sr 1
	as 5
	lr r5,a
	lr a,r2
	ni 7
	inc
	lr r2,a
@go:	lr a,r5
	com
	lr r1,a
@p:	lr a,r1
	outs 4
	li $60
	outs 0
	li $50
	outs 0
	lr a,r1
	ai 255
	lr r1,a
	dec 2
	bnz @p
	dec 0
	bnz @r
	br @g
@w:	lr a,s		; the tone of this step, also when nothing was drawn
	outs 5
	lr a,r3
	ci 0
	bz @x
@d:	li 40
	lr r2,a
@e:	ds r2
	bnz @e
	lr a,r3
	ni 31
	bnz @f
	li 0		; the tone anew: it dies away otherwise
	outs 5
	lr a,s
	outs 5
@f:
	ds r3
	bnz @d
@x:	pop
'''.replace("ds r","dec ")
def part(k,org,size,streams):
    where=dict(a=4,b=5,i=6,d=7,tmp1=8,tmp0=9)
    def make(level):
        m=Mini(f8.Cpu(where,level)); m.c.extern=dict(anim=[],begin=[],hexd=["p","v"],right=[],wrong=[]); 
        if k==3: m.c.extern["wall"]=["a","b"]
        m.names|=set(where)|{"wall"}
        if k==3: m.var("wall_a","wall_b")
        for v in ["c0","c1","c2","c3","tone","step"]: m.var(v)
        for x in ("begin_","hexd_p","hexd_v"): pass
        m.var("hexd_p","hexd_v")
        if k<3: m.array(**{v:4 for v in ("x","y","vx","vy","h")} if k!=1 else {v:3 for v in ("x","y","vx","vy","h")})
        if k==3: m.array(ph=3,pl=3,qh=3,ql=3,way=3,ox=3,oy=3,lx=2,ly=2)
        m.consts(FN=4,CN=4,NC=3,NR=2,XL=4,XH=97,XR=63,YH=27,YR=15,HX=8,HY=5,FL=2,CWID=92,SLOW=0,MEET=5,STEP=48,STEPS=STEPS[k] if k<4 else 80,E0=EXP>>24,E1=EXP>>16&255,E2=EXP>>8&255,E3=EXP&255)
        if k==1: m.table("LANE",[-26,0,26,-26])
        if k==3: m.tab["maze"]=[sum(1<<(7-i) for i in range(8) if MAZE[y*16+x*8+i]) for y in range(16) for x in range(2)]; m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)])
        nx="    asm('jmp $%X')\n"%(org+size+2)
        LOOP='''
def main():
    begin(); step=0
    while step!=STEPS:
        STEP; anim(); SUM; step+=1
    tone=0
'''+nx
        SUM3="i=step&3; sum(x[i]); sum(y[i]); sum(vx[i])"
        if k==0: src=page(["seed","rnd","sum","fly_start","fly_step"])+LOOP.replace("begin();","fly_start(); nj=0; begin();").replace("STEP;","fly_step();").replace("SUM",SUM3)
        if k==1: src=page(["seed","rnd","sum","race_start","race_step"])+LOOP.replace("begin();","race_start(); nj=0; begin();").replace("STEP;","race_step();").replace("SUM",SUM3.replace("&3; ","&1; "))
        if k==2: src=page(["seed","rnd","sum","crowd_start","crowd_step"])+LOOP.replace("begin();","crowd_start(); nj=0; begin();").replace("STEP;","crowd_step();").replace("SUM",SUM3)
        if k==3: src=page(["seed","rnd","sum","go","battle_start","battle_step"]).replace("h[g] = 0","pass").replace("1 + (g << 1) + g","1 + (g << 1)").replace("if h[g] != 0:\n            h[g] = h[g] - 1\n        elif go","if go")+'''
def looks():
    # two looks along the way ahead of the first walker (version 1 marked their ends)
    for i in down(2):
        d=(yaw+(i<<2)-2)&31; a=(ph[0]<<4)|(pl[0]>>4); b=(qh[0]<<4)|(ql[0]>>4); w=0; c=asr(SIN[d+8],3); d=asr(SIN[d],3)
        while w!=20:
            a=a+c; b=b+d; w+=1
            if wall(a>>4,b>>4): break
        sum(w)
'''+LOOP.replace("begin();","battle_start(); begin();").replace("STEP;","battle_step(); looks();").replace("SUM","i=step&1; sum(ql[i]); sum(pl[i])")
        if k==4: src='''
def main():
    c0=0; c1=0; c2=0; c3=0; begin(); step=0
    while step!=80:
        anim(); step+=1
    tone=0
'''+nx
        if k==5: src='''
def main():
    tone=0; begin(); hexd(0,c0>>4); hexd(1,c0&15); hexd(2,c1>>4); hexd(3,c1&15); hexd(4,c2>>4); hexd(5,c2&15); hexd(6,c3>>4); hexd(7,c3&15)
    if c0==E0 and c1==E1 and c2==E2 and c3==E3: right()
    else: wrong()
    while 1: pass
'''
        m.code(src); return m
    m=make({}); m=make({**f8.levels(m.c.calls),"main":3}); L=f8.levels(m.c.calls); over={n:v for n,v in L.items() if v>2 and n!="main"}
    if over: print("part",k,"too deep",over)
    asm=DRAW
    # begin: the first picture of the part; r10, r11 keep the place in the list
    asm+=f"begin:\tdci FIRST\n\tpi_draw\n"
    asm=(DRAW if k!=2 else DRAW.replace('	li 0		; the tone anew','	li 0\n	outs 5\n	lr a,s		; a fart is cut short: it is quiet\n	ci $C0\n	bz @f\n	li 0		; the tone anew'))+'''
begin:	lr k,p
	dci LIST
	pi draw
	lr h,dc
	pk
'''
    if k<5: asm+='''
; the next picture of the scene, and the tone of this step
anim:	lr k,p
	lisu (step)>>3
	lisl (step)&7
	lr a,s
	sr 1
	dci TONES
	adc
	lm
	lisu (tone)>>3
	lisl (tone)&7
	lr s,a
	li 0		; a tone starts anew only after silence
	outs 5
	lr dc,h
	pi draw
	lr h,dc
	pk
'''+const_table("TONES",tones(k))
    if k==5: asm+='''
; hexd(p,v): figure v at place p of the check number
hexd:	lr k,p
	lisu (hexd_p)>>3
	lisl (hexd_p)&7
	lr a,s
	sl 4
	lisu (hexd_v)>>3
	lisl (hexd_v)&7
	as s
	lr r0,a
	dci FIGS
	lr a,r0
	adc
	adc
	lm
	lr qu,a
	lm
	lr ql,a
	lr dc,q
	pi draw
	pk
right:	lr k,p
	dci RIGHT
	pi draw
	pk
wrong:	lr k,p
	dci WRONG
	pi draw
	pk
'''
    def alloc(m):
        KEEP={"nj","pos","want","bend","ra","rb","rc","rx","turn","yaw"}; o=""; free=list(range(16,58))+[63]
        fix={n:58+j for j,n in enumerate(["c0","c1","c2","c3","tone"])}; one=[n for n,l in m.vars if l==1 and n not in where and n not in fix]
        def reach(f,seen=None):
            seen=set() if seen is None else seen
            for g in m.c.calls.get(f,()):
                if g not in seen: seen.add(g); reach(g,seen)
            return seen
        R={f:reach(f) for f in m.c.calls}; arg={f"{f}_{a}":f for f,p in list(m.funcs.items())+list(m.c.extern.items()) for a in p}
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
    defs,left=alloc(m)
    t=defs+"".join(f"{n} = {v}\n" for n,v in streams.items())+f"\torg ${org:X}\n\tdb $55,0\n\tjmp main\n"+m.text()+asm+"".join(f"{n}:	db "+",".join(map(str,v))+"\n" for n,v in m.tab.items())+"theend:\n"
    o,S=assemble(t,f8.enc)
    n=S["theend"]-org
    if size<0x10000: assert n<=size
    return bytes(o.get(a,255)&255 for a in range(org,org+(size if size<0x10000 else n)))
def build():
    order=(4,0,1,2,3,5)
    names=lambda k,at: dict({"LIST":at.get(k,0x1000)},**({"FIGS":at.get("figs",0x1000),"RIGHT":at.get("right",0x1000),"WRONG":at.get("wrong",0x1000)} if k==5 else {}))
    # first the lengths of the six parts, then everything behind them
    sizes={}; 
    for k in order: sizes[k]=len(part(k,0x800,0x10000,names(k,{})))+8
    base=0x800+sum(sizes.values()); data=bytearray(); at={}
    def add(name,b): at[name]=base+len(data); data.extend(b)
    title,_=frame_bytes(None,arr(render.title()),0); add(4,title+[min(255,PAD[4]),0]*80)
    for k in range(4): add(k,stream(k))
    res=arr(render.results()); b,_=frame_bytes(None,res,0); add(5,b)
    # the check number's figures, and the line that says whether it is right: what each changes on the result page
    figs=[]
    for p in range(8):
        for v in range(16):
            q=render.results(); render.text(q,"0123456789ABCDEF"[v],render.CHKX+p*4,render.CHKY,render.LT)
            fb,_=frame_bytes(res,arr(q),0); figs.append(base+len(data)); data.extend(fb)
    add("figs",sum(([a>>8,a&255] for a in figs),[]))
    for name,line,c in (("right","AS IT SHOULD BE",render.GR),("wrong","NOT AS IT SHOULD BE",render.RD)):
        q=render.results(); render.centred(q,line,43,c); b,_=frame_bytes(res,arr(q),0); add(name,b)
    end=base+len(data); print("parts",[sizes[k] for k in order],"data",len(data),"cartridge ends at %X"%end)
    out=bytearray(); org=0x800
    for k in order: out+=part(k,org,sizes[k],names(k,at)); org+=sizes[k]
    assert end<=0x10000,"too big"
    return bytes(out)+bytes(data)
if __name__=="__main__": open(sys.argv[1],"wb").write(build())
