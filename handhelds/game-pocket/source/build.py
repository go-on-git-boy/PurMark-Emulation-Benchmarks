# build.py OUT.bin [CHECK] : the Game Pocket Computer (uPD78C06, 75 by 64 points, black and white). env ONLY=0..3 repeats one scene, PACE=[..]
import sys,os
from asm import assemble
import u7801
from common import *
from logic import LOGIC,COLS
import common
for q,v in {'=':[0,7,0,7,0],'%':[5,1,2,4,5]}.items(): FONT[q]=v
LETTERS+='=%'
CHECK=int(sys.argv[2],16) if len(sys.argv)>2 else int(open("check.txt").read(),16); ONLY=int(os.environ.get("ONLY",9))
# W: what is drawn is one point wider than the display, ROW: one line of the picture in memory
W,H,HZ,ROW=76,64,24,76; HZT=60; PACE=eval(os.environ.get("PACE","[10,14,10,14]")); STEPS=[630//p for p in PACE]; assert max(STEPS)<256
class Gp(u7801.Cpu): # DE shows the place in the picture, BC the place in a table
    def shift(s,m,k): # this processor only turns bits round
        if k>0: m.e("\tadd a,a\n"*k)
        else: m.e("\trlr a\n"*-k+f"\tani a,{255>>-k}")
    def do_at(s,m,x):
        t=m.temp(); m.ex(x.args[1]); s.st(m,t); m.ex(x.args[0])
        m.e(f"\tadi a,lo(ATH)\n\tmov l,a\n\tmvi h,hi(ATH)\n\tldax hl\n\tmov d,a\n\tmov a,l\n\tadi a,8\n\tmov l,a\n\tldax hl\n\taddw {t}\n\tmov e,a\n\tmov a,d\n\taci a,0\n\tmov d,a"); m.free()
    def do_put(s,m,x): m.ex(x.args[0]); m.e("\tstax de+")
    def do_orp(s,m,x): m.ex(x.args[0]); m.e("\torax de\n\tstax de+")
    def do_andrun(s,m,x):
        t=m.temp(); m.ex(x.args[1]); s.st(m,t); m.ex(x.args[0]); m.e(f"\tmov b,a\n\tldaw {t}\n\tmov c,a\n\tcall lessrun"); m.free()
    def do_src(s,m,x):
        n=x.args[0].id; t=m.temp(); m.ex(x.args[1]); s.st(m,t); m.ex(x.args[2]); m.e(f"\tadi a,lo({n})\n\tmov c,a\n\tldaw {t}\n\taci a,hi({n})\n\tmov b,a"); m.free()
    def do_get(s,m,x): m.e("\tldax bc\n\tinx bc")
    def do_mulh(s,m,x):
        t=m.temp(); m.ex(x.args[0]); s.st(m,t); m.ex(x.args[1]); m.e(f"\tmov c,a\n\tldaw {t}\n\tmov b,a\n\tcall mulh_"); m.free()
T=tables(W,H,HZ,1); G=H-HZ
NT,NU,NC,NM,NF,NB=knob('NT',8),knob('NU',6),knob('NC',6),knob('NM',12),4,4
PN=[n for n in P if not n.startswith("s") or n in("ship","shot")]
def col(rows,x): return sum(1<<y for y in range(8) if rows[y][x])
# every picture in eight heights: lines of 8 above, lines of 8, points above, width, then for every column what stays and what is drawn
PICS=[]; PL=[]
for n in PN:
    c=cell(n,16); xs=[x for x in range(16) if any(c[y][x]!=" " for y in range(16))]; x0,w=xs[0],xs[-1]-xs[0]+1
    for s in range(8):
        big=[" "*16]*s+c+[" "*16]*(8-s); g=[k for k in range(3) if any(big[k*8+y][x]!=" " for y in range(8) for x in range(16))]
        PL.append(len(PICS)); d=[g[0],len(g),x0,w]
        for k in g:
            for x in range(x0,x0+w): d+=[sum(1<<y for y in range(8) if big[k*8+y][x]==" "),sum(1<<y for y in range(8) if big[k*8+y][x]=="#")]
        PICS+=d
tab=dict(T); land=tab.pop("land")
hv=hills(256,8); tab["HILLS"]=[col(hv,x) for x in range(256)]
LV=[]
for g in range(G//8):
    for ph in range(8): LV+=[col([land[(g*8+d)*8+ph] for d in range(8)],x) for x in range(W)]
LV=[v&(85<<(x&1)) for x,v in enumerate(LV)]; tab["LAND"]=LV; # W is even, so a place is odd or even in the whole table
tab["LAND"]=LV; tab["LH"]=[(i*W)>>8 for i in range(G)]; tab["LL"]=[(i*W)&255 for i in range(G)]
fl=["#.#.#.#.","........","#.......","........","#.......","........","#.......","........"]
tab["FLOOR"]=[sum(1<<y for y in range(8) if fl[(y+k)&7][x]=="#") for k in range(8) for x in range(8)]
tab["BIT"]=[1<<k for k in range(8)]; tab["DARK"]=[0x55,0xAA,0x55,0xAA]; tab["PALE"]=[0x11,0x00,0x44,0x00]; tab["MASK"]=[(255<<k)&255 for k in range(8)]
tab["WALLA"]=[0x77,0x55]; tab["WALLB"]=[0xFF,0xAA]
tab["FONT"]=sum(([sum(1<<(y+1) for y in range(5) if FONT[c][y]>>(2-x)&1) for x in range(3)]+[0] for c in LETTERS),[])
S={}; TX=[]
def say(s): # length and place of a text
    if s not in S: S[s]=len(TX); TX.extend(LETTERS.index(c) for c in s)
    return f"{len(s)},{S[s]}"
for n in NAMES: say(n)
TITLE=f"text(1,0,{say('GAME POCKET')}); text(1,1,{say('BENCHMARK')}); text(1,3,{say('4 SCENES')}); text(1,4,{say('42 SECONDS')}); text(1,5,{say('PLAYS BY ITSELF')}); text(1,7,{say('VERSION 1')})"
RES=f"text(1,0,{say('VERSION 1')}); text(6,0,{say('FPS')})\n"
for k in range(4): RES+=f"    text(1,{k+1},{say(NAMES[k])}); two(D1[{k}]); hexa(6,{k+1},num); text(7,{k+1},{say('.')}); digit({k+1},D2[{k}])\n"
RES+=f"    text(1,5,{say('42.2 SEC=100%')}); text(1,6,{say('CHECK')}); hexa(4,6,c0); hexa(5,6,c1); hexa(6,6,c2); hexa(7,6,c3)\n    if c0==E0 and c1==E1 and c2==E2 and c3==E3: text(1,7,{say('AS IT SHOULD BE')})\n    clear()"
C=dict(ALL=H//8,W=W,H=H,HZ=HZ,BW=10,CX=W//2+32-1,GROUND=G,NT=NT,GAP=64//NT,NU=NU,UY=14,REACH=46,SHY=32+53,FOOT=3,NC=NC,NM=NM,NF=NF,NB=NB,NR=19,DEEP=knob('DEEP',44),MID=32,WALK=1,PAUSE=240,ONLY=ONLY,NEAR=7,LEFTM=6,RIGHTM=70,TOPM=22,LOWM=56,NOISE=23,HZT=HZT,FLOORA=0x11,FLOORB=0x44,**{"P_"+n:i for i,n in enumerate(PN)},**{f"E{i}":CHECK>>(24-8*i)&255 for i in range(4)})
i=lambda n:C["P_"+n]
tab.update(UFO=[*near8(i("ufo0"),i("ufo1"),i("ufo2"))],TREE=near8(i("tree0"),i("tree1"),i("tree2"),i("treed")),CAR=near8(i("car0"),i("car1"),i("car2"),i("card")),ROBOT=[i("rob2"),i("rob1"),i("rob0"),i("rob0")],
    CLX=[10,50,95],CLY=[7,13,9],UX=[b8(v) for v in(-24,16,-4,28,-14,6,24,-30)][:NU],CARZ=[5+56*k//NC for k in range(NC)],GAPS=[64//NT*k for k in range(NT)],SHOT=[round(26*(1-k/16)) for k in range(16)],PACE=PACE,STEPS=STEPS,BARN=[-(-s//10) for s in STEPS],TUNEV=[8,10,8,12],FANX=[5,40,75,110],FANY=[30,54,42,20],TEXT=TX,PARTP=[0,6,12,18],
    N0=[s*600&255 for s in STEPS],N1=[s*600>>8&255 for s in STEPS],N2=[s*600>>16 for s in STEPS])
arrays=dict(tx=NT,uz=NU,boom=NU,cz=NC,lane=NC,mx=NM,my=NM,mvx=NM,mvy=NM,hop=NM,mid=G,hh=20,how=20,seen=NB,at_c=NB,rob=NB,hit=NB,hx_=NB,MAP=256,lowest=4,grass=4,D1=4,D2=4)
near={"seen_","rob_","at_c_","grass_"}
slow={'aim_','spin_','score_','gone_','bar_','first_','turn_','part_','beat_','two__v_','num_','lean_','mark__n_','shy_','shx_','hexa__v_','digit__v_','digit__y_'}
m=Mini(Gp(far={k+"_" for k in arrays}-near|slow))
names=set(C)|set(tab)|set(FN)|{"range","down","neg"}
m.consts(**C); m.c.extern={"spr_":["x","y","p"],"tone_":["v"],"run4_":["v"],"field_":["h","l"],"tiles_":["o"],"wall_":["h","a","b"],"four_":["a","m","e","k"],**{k+"_":[] for k in "copy ray clear ready flip start quiet halt divide".split()}}
for k,v in tab.items(): m.table(k,v)
src=(LOGIC+COLS).replace("TITLE",TITLE).replace("RESULT",RES).replace("part*6","PARTP[part]").replace("    lowest[part]=low\n","    r0=N0[part]; r1=N1[part]; r2=N2[part]; divide(); D1[part]=q0; D2[part]=q1\n")
src=src.replace("wait(PACE[part]); flip()","pace(PACE[part]); flip()")
def swap(name,new): # another version of one function of the drawing
    global src
    a=src.index("def "+name+"("); b=src.find("\ndef ",a+5); src=src[:a]+new.strip("\n")+src[b if b>0 else len(src):]
swap("fill","""
def fill(y,n,v):
    at(y,0)
    for fr in range(n): run4(v)
""")
swap("land","""
def land():
    hills(); ph=(cam>>1)&7
    for g in range(GROUND>>3):
        t=(g<<3)|ph
        for d in range(8):
            inv=inv>>1
            if (FAR[(g<<3)+d]+pos)&8: inv=inv|128
        at(3+g,0); field(LH[t],LL[t])
""")
swap("floor_","""
def floor_():
    at(0,0); tiles(k<<3)
""")
swap("maze_","""
def maze_():
    for c in range(NR):
        at(0,c<<2); k=how[c]; wall((hh[c]-1)<<3,WALLA[k],WALLB[k])
""")
m.table("HIGH",[(sum(1<<y for y in range(8) if 32-a<=r*8+y<32+a)) for a in range(1,33) for r in range(8)]) # which points of a column are wall
src=src.replace("for b in down(W>>2): put(a); put(m); put(e); put(k)","four(a,m,e,k)")
marks="""
def mark(n):
    # the robots stand in a copy of the maze, so that a ray finds them on its way
    for k in range(NB): MAP[rob[k]]=n&(k+2)
"""
src+=marks+"""
def wait(n):
    while tk<n: halt()
    tk=0
def pace(n):
    # time by the console's own clock: 60 parts a second. Too late: go on from here
    due+=n
    if neg(due-tk): due=tk
    while tk!=due: halt()
    a=tk-last; last=tk; tl=tl+a
    if tl<a: th+=1
def digit(y,v):
    at(y,60); v=v<<2
    for tr in range(4): put(FONT[v+tr])
"""
src=src.replace("    for k in range(NB): seen[k]=255\n","    for k in range(NB): seen[k]=255\n    mark(255)\n").replace("    maze_()\n","    mark(0); maze_()\n",1).replace("def scene():","def scene():\n    copy()")
src=src.replace("low=255; count=0; second=0; start()","due=0; last=0; th=0; tl=0; start()").replace("count+=1; ","").replace("tone(NOISE+(noise<<1))","tone(NOISE+noise)")
for k,l in arrays.items(): m.names.add(k+"_"); m.arr[k+"_"]=l
for k in ("tk_","per","left","new"): m.var(k)
for f,a in m.c.extern.items(): m.var(*[f"{f}_{q}" for q in a])
m.code(logic(src,names))
A="""
mulh_:	mov a,c
	staw mc_
	mvi a,0
MULBITS	ret
;;; the timer: it makes the tone, and every note has its number of half waves in a 30th of a second
tick:	dcrw left
	jmp tick1
	push va
	ldaw new	; a new note begins together with its number
	mov tm0,a
	ldaw per
	staw left
	inrw tk_
	nop
	inrw tk_
	nop
	pop va
tick1:	ei
	reti
tone_:	ldaw tone__v
	adi a,lo(PER)
	mov l,a
	mvi h,hi(PER)
	ldax hl
	mov b,a
	mov a,l
	adi a,32
	mov l,a
	ldax hl
	di
	staw per
	mov a,b
	staw new
	ei
	mvi a,0
	mov tmm,a
	ret
quiet_:	mvi a,3
	mov tmm,a
	ret
start_:	mviw tk_,0
	ret
halt_:
clear_:
ready_:	ret
divide_:	mviw q0_,0
	mviw q1_,0
div1:	ldaw r0_
	subw tl_
	staw r0_
	ldaw r1_
	sbbw th_
	staw r1_
	ldaw r2_
	sbi a,0
	staw r2_
	oni a,128
	jmp div2
	ret
div2:	inrw q1_
	nop
	eqiw q1_,10
	jmp div1
	mviw q1_,0
	inrw q0_
	nop
	jmp div1
ray_:	ldaw gl_	; DE and BC hold the place, n counts down
	mov e,a
	ldaw gh_
	mov d,a
	ldaw il_
	mov c,a
	ldaw ih_
	mov b,a
	mviw n_,DEEP-1
ray1:	mov a,d
	staw o_
	mov a,e
	addw dl_
	mov e,a
	mov a,d
	adcw dh_
	mov d,a
	mov a,c
	addw el_
	mov c,a
	mov a,b
	adcw eh_
	mov b,a
	ani a,0xF0
	mov l,a
	mov a,d
	rlr a
	rlr a
	rlr a
	rlr a
	ani a,15
	ora a,l
	mov l,a
	mvi h,hi(MAP_)
	ldax hl
	eqi a,0
	jmp ray8
ray7:	dcrw n_
	jmp ray1
	jmp ray9
ray8:	nei a,1
	jmp ray9
	; a robot: number + 2. Only the first ray that meets it counts
	adi a,lo(seen_)-2
	mov l,a
	mvi h,0xFF
	ldax hl
	eqi a,255
	jmp ray7
	mvi a,DEEP-1
	subw n_
	stax hl
	mov a,l
	adi a,lo(at_c_)-lo(seen_)
	mov l,a
	ldaw c_
	stax hl
	jmp ray7
ray9:	mov a,d
	staw gh_
	mvi a,DEEP-1
	subw n_
	staw n_
	aniw o_,0xF0
	ret
copy_:	lxi hl,MAZE
	lxi de,MAP_
	mvi b,255
copy1:	ldax hl+
	stax de+
	dcr b
	jmp copy1
	ret
;;; lessrun: so many bytes (B) keep only the points of C
lessrun:	mov a,b
	oni a,1
	jmp less1
	ldax de
	ana a,c
	stax de+
	mov a,b
less1:	oni a,2
	jmp less2
	ldax de
	ana a,c
	stax de+
	ldax de
	ana a,c
	stax de+
	mov a,b
less2:	rlr a
	rlr a
	ani a,63
	sui a,1
	mov b,a
	skncy
	ret
less3:	ldax de
	ana a,c
	stax de+
	ldax de
	ana a,c
	stax de+
	ldax de
	ana a,c
	stax de+
	ldax de
	ana a,c
	stax de+
	dcr b
	jmp less3
	ret
run4_:	ldaw run4__v
	mvi b,18
run1:	stax de+
	stax de+
	stax de+
	stax de+
	dcr b
	jmp run1
	ret
four_:	mvi c,18
four1:	ldaw four__a
	stax de+
	ldaw four__m
	stax de+
	ldaw four__e
	stax de+
	ldaw four__k
	stax de+
	dcr c
	jmp four1
	ret
;;; field_: a line of the land, dark and light turned round by the bits of inv
field_:	ldaw field__l
	adi a,lo(LAND)
	mov l,a
	ldaw field__h
	aci a,hi(LAND)
	mov h,a
	ldaw inv_
	ani a,0x55
	mov b,a
	ldaw inv_
	ani a,0xAA
	mov c,a
	mviw sx,18
field1:	ldax hl+
	xra a,b
	stax de+
	ldax hl+
	xra a,c
	stax de+
	ldax hl+
	xra a,b
	stax de+
	ldax hl+
	xra a,c
	stax de+
	dcrw sx
	jmp field1
	ret
;;; wall_: a column of the maze, 4 points wide; its height in the table, its two patterns
wall_:	ldaw wall__h
	mov l,a
	mvi h,hi(HIGH)
	mviw sx,3
wall1:
	ldax hl
	anaw wall__a
	mov b,a
	ldax hl+
	anaw wall__b
	mov c,a
	mov a,b
	stax de+
	mov a,c
	stax de+
	mov a,b
	stax de+
	mov a,c
	stax de
	mov a,e
	adi a,73
	mov e,a
	mov a,d
	aci a,0
	mov d,a
	dcrw sx
	jmp wall1
	; the lower half stands on the floor
	ldaw wall__a
	xri a,FLOORA
	staw wall__a
	ldaw wall__b
	xri a,FLOORB
	staw wall__b
	mviw sx,3
wall2:
	ldax hl
	anaw wall__a
	xri a,FLOORA
	mov b,a
	ldax hl+
	anaw wall__b
	xri a,FLOORB
	mov c,a
	mov a,b
	stax de+
	mov a,c
	stax de+
	mov a,b
	stax de+
	mov a,c
	stax de
	mov a,e
	adi a,73
	mov e,a
	mov a,d
	aci a,0
	mov d,a
	dcrw sx
	jmp wall2
	ret
tiles_:	lxi hl,FLOOR
	ldaw tiles__o
	add a,l
	mov l,a
	mviw sx,75
tiles1:	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	ldax hl+
	stax de+
	mov a,l
	sui a,8
	mov l,a
	dcrw sx
	jmp tiles1
	ret
;;; spr_: a picture, x and y with 32 added, y of the lowest line
spr_:	ldaw spr__y
	sui a,31
	gti a,0
	ret
	lti a,80
	ret
	; the uppermost line plus 16 is a-1+1
	mov b,a
	ani a,7
	mov c,a
	ldaw spr__p
	add a,a
	add a,a
	add a,a
	add a,c
	mov c,a
	adi a,lo(PICL)
	mov l,a
	mvi h,hi(PICL)
	ldax hl
	mov e,a
	mov a,c
	adi a,lo(PICH)
	mov l,a
	mvi h,hi(PICH)
	ldax hl
	mov h,a
	mov a,e
	mov l,a
	mov a,b
	rlr a
	rlr a
	rlr a
	ani a,31
	addx hl+
	sui a,2
	staw sg		; the line of 8 it begins in
	ldax hl+
	staw sn
	ldaw spr__x
	sui a,40
	addx hl+
	mov b,a		; its left side
	ldax hl+
	mov c,a		; its width
	mviw sk,0
	mov a,b
	oni a,128
	jmp spr1
	; it begins left of the display
	adi a,32
	oni a,128
	jmp spr0
	ret
spr0:	mov a,b
	xri a,255
	adi a,1
	mov b,a
	mov a,c
	subnb a,b
	ret
	nei a,0
	ret
	mov c,a
	mov a,b
	staw sk
	add a,a
	add a,l
	mov l,a
	mov a,h
	aci a,0
	mov h,a
	mvi b,0
	jmp spr2
spr1:	mvi a,75
	subnb a,b
	ret
	nei a,0
	ret
	; so many columns fit
	gta a,c
	jmp spr3
	jmp spr2
spr3:	mov e,a
	mov a,c
	sub a,e
	staw sk
	mov a,e
	mov c,a
spr2:	mov a,b
	staw sx
	mov a,c
	sui a,1
	staw sw
	ldaw sk
	add a,a
	staw sk
spr4:	ldaw sg
	lti a,8
	jmp spr6
	push hl
	adi a,lo(ATH)
	mov l,a
	mvi h,hi(ATH)
	ldax hl
	mov d,a
	mov a,l
	adi a,8
	mov l,a
	ldax hl
	addw sx
	mov e,a
	mov a,d
	aci a,0
	mov d,a
	pop hl
	ldaw sw
	mov b,a
spr5:	ldax de
	anax hl+
	orax hl+
	stax de+
	dcr b
	jmp spr5
	jmp spr7
spr6:	; a line outside of the display
	ldaw sw
	add a,a
	adi a,2
	add a,l
	mov l,a
	mov a,h
	aci a,0
	mov h,a
spr7:	ldaw sk
	add a,l
	mov l,a
	mov a,h
	aci a,0
	mov h,a
	inrw sg
	nop
	dcrw sn
	eqiw sn,0
	jmp spr4
	ret
;;; flip_: the picture to the three drivers of the display
flip_:	lxi hl,0xC000
	mviw fg,0
flip1:	; chip 0 counts downwards from 49, chip 1 upwards from 0, chip 2 from 0 and from 25
	ldaw fg
	ani a,3
	rlr a
	rlr a
	rlr a
	ani a,0xC0
	mov c,a
	oniw fg,4
	jmp flip2
	mvi a,0x10
	mov b,a
	mov a,c
	call order
	mvi b,0x14
	jmp flip3
flip2:	mvi b,8
	mov a,c
	ori a,49
	call order
	mvi b,0x0C
flip3:	mov a,b
	mov c,a
	ori a,2
	mov b,a
	call fifty
	; the right third
	ldaw fg
	ani a,3
	rlr a
	rlr a
	rlr a
	ani a,0xC0
	offiw fg,4
	adi a,25
	mvi b,0x20
	call order
	mvi b,0x26
	mvi c,0x24
	call half
	inx hl
	inrw fg
	nop
	eqiw fg,8
	jmp flip1
	ret
fifty:	call half
half:
PUTS	ret
order:	mov pb,a	; an order for the drivers in B
	mov a,b
	ori a,2
	mov pa,a
	mov a,b
	mov pa,a
	ret
"""
A=A.replace("MULBITS","".join(f"\tclc\n\toffiw mc_,{1<<k}\n\tadd a,b\n\trlr a\n" for k in range(8)))
A=A.replace("PUTS","\tldax hl+\n\tmov pb,a\n\tmov a,b\n\tmov pa,a\n\tmov a,c\n\tmov pa,a\n"*25)
for v in "sg sn sk sx sw fg mc_".split(): m.var(v)
D=""; w=0xFF80; fa=0xC300
def far(n,l):
    global fa,D
    if (fa&255)+l>256: fa=(fa+255)&~255
    D+=f"{n} = {fa}\n"; fa+=l
for k,l in arrays.items():
    if k+"_" in near: D+=f"{k}_ = {w}\n"; w+=l
    else: far(k+"_",l)
SC=[n for n,l in m.vars]
for n in SC:
    if n in slow: far(n,1)
    else: D+=f"{n} = {w}\n"; w+=1
print("fast memory",w-0xFF80,"of 128, other up to",hex(fa)); assert w<=0x10000
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
n_=[round(6250/max(1,round(1500000/16/(2*f)))) for f in NOTE][:24]; n_+=[36]*(24-len(n_))+[90,40,80,30,70,28,60,34]; per=[round(6250/n) for n in n_]+[n-1 for n in n_]; pt=dict(m.tab); LANDV=pt.pop("LAND")
pt["PER"]=per; pt["ATH"]=[(0xC000+ROW*y)>>8 for y in range(8)]+[(0xC000+ROW*y)&255 for y in range(8)]; pt["PICL"]=[f"(PICS+{v})&255" for v in PL]; pt["PICH"]=[f"(PICS+{v})>>8" for v in PL]
by=lambda n,v:f"{n}:"+"".join("\tdb "+",".join(q if isinstance(q,str) else str(int(q)&255) for q in v[i:i+16])+"\n" for i in range(0,len(v),16))
tb="\talign 256\n"+"".join(("" if len(v)==256 else f"\troom {len(v)}\n")+by(n,v) for n,v in sorted(pt.items(),key=lambda t:-len(t[1])))+by("LAND",LANDV)+by("PICS",PICS)
t=D+f"DEEP = {C['DEEP']}\nFLOORA = {C['FLOORA']}\nFLOORB = {C['FLOORB']}\n"+"""
	org 0x4000
	db 0x55
	dw go
	org 0x400F
	jmp tick
	org 0x4020
go:	di
	lxi sp,0xC800
	mvi a,0
	mov pa,a
	mov pb,a
	mov mb,a	; port B gives out the picture
	lxi hl,0xFF80
	mvi b,127
go1:	stax hl+
	dcr b
	jmp go1
	lxi hl,0xC000
	mvi c,5
go2:	mvi b,255
go3:	stax hl+
	dcr b
	jmp go3
	dcr c
	jmp go2
	mvi b,0x38	; all three on, first line 0, chip 0 counts down
	mvi a,0x39
	call order
	mvi a,0x3E
	call order
	mvi a,0x3B
	call order
	mvi b,8
	mvi a,0x3A
	call order
	mvi a,250
	mov tm0,a
	staw new
	mvi a,24
	staw per
	staw left
	mvi a,3
	mov tmm,a
	stm
	mvi a,0xFD
	mov mk,a
	ei
	jmp main_
"""+u7801.tidy(m.text())+A+tb+"end0:\n"
t=t.replace("	dw go","	db lo(go),hi(go)")
open("/tmp/gp.asm","w").write(t); o,S2=assemble(t,u7801.enc,big=False)
print("program and tables",S2["end0"]-0x4000,"of 32768"); assert S2["end0"]<=0xC000
open("/tmp/gp.sym","w").write("\n".join(f"{v:x} {k}" for k,v in sorted(S2.items(),key=lambda t:t[1]) if 0x4000<=v<0xC000))
open(sys.argv[1],"wb").write(bytes(o.get(a,255)&255 for a in range(0x4000,0xC000)))
