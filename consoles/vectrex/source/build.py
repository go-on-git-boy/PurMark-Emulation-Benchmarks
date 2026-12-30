# build.py OUT.vec [SYMBOLS] : PurMark for the Vectrex. Needs python3 only (the tracks of the music are in music.bin).
# The game rules and the check number are of version 2 (logic.py, the rays); the pictures are art.py's lines.
import sys,math,re
import m6809
from mini import Mini
from asm import assemble,image
from common import MAZE
from logic import LOGIC
import art
EXP=int(open("check.txt").read(),16)
m6809.DP[0]=0xD0
m=Mini(m6809.Cpu())
N=20; FN=18; CN=20; NC=10; NR=5; NCOL=40; NACT=80
STEPS=[333,333,333,166]; PIC=.03                    # a picture: 45000 cycles
m.consts(N=N,FN=FN,CN=CN,NC=NC,NR=NR,NCOL=NCOL,XL=8,XH=232,XR=127,YH=100,YR=63,HX=16,HY=10,LANE0=0,FL=4,CWID=240,SLOW=0,MEET=12,STEP=14,HALF=20)
m.array(x=N,y=N,vx=N,vy=N,h=N,ph=NR+1,pl=NR+1,qh=NR+1,ql=NR+1,way=NR+1,rh=NCOL+1,rk=NCOL+1,nh=NCOL+1,nk=NCOL+1,late=4)
m.table("SIN",[63*math.sin(a*math.pi/16) for a in range(40)]); m.table("LANE",[-26,0,26,-26]); m.table("maze",MAZE)
m.names.update(["yaw"]); m.vars.insert(0,("yaw",1))
m.table("END",[s&255 for s in STEPS]); m.table("ENDH",[s>>8 for s in STEPS])
m.c.extern=dict(psg=["r","v"],hex=[],wait=[],rays=["n","k"],take=[],reset=[],bar=["n"],picture=["k"],begin=["k"],tune=["k"])
for k,v in m.c.extern.items(): m.var(*[f"{k}_{a}" for a in v])
m.code(LOGIC[:LOGIC.index("def seen")])
m.code('''
def frame():
    wait(); tick+=1
    if tick==0: tock+=1
def scene(k):
    scn=4; fill=0; tick=0; tock=0; step=0; pic=0; stq=0
    if k==0: fly_start()
    elif k==1: race_start()
    elif k==2: crowd_start()
    else: battle_start(); rays(0,20); rays(20,20); take()
    begin(k); tune(k+1)
    frame(); scn=k; late[k]=0; tick=0
    while 1:
        frame(); stq+=1
        if stq>=3:
            stq=0
            if fill<116: fill+=1
        bar(fill)
        if tick>=17 or tock!=0:
            if done==0:
                if k==3: pic+=1; logic3()
                else: logic()
        picture(k)
        if tock==1 and tick==93: break
    done=0
def adv():
    step+=1
    if step==0: steph+=1
    i=step&7
    if scn==1 and i>=NC: i=0
    if scn==3: i=step&3; sum(ql[i]); sum(pl[i]); sum(rh[step&15])
    else: sum(x[i]); sum(y[i]); sum(vx[i])
    if step==END[scn] and steph==ENDH[scn]: done=1; steph=0
def logic():
    if scn==0: fly_step()
    elif scn==1: race_step()
    else: crowd_step()
    adv()
def logic3():
    if pic==1: battle_step(); adv(); rays(0,HALF)
    else: pic=0; rays(HALF,HALF); take()
def title():
    scn=4; tick=0; tock=0; begin(4); tune(0)
    while tick!=134: frame(); picture(4)
def result():
    scn=4; hex(); begin(5); tune(5)
    while 1: frame(); picture(5)
def main():
    c0=0; c1=0; c2=0; c3=0; done=0; steph=0; title()
    for q2 in range(4): scene(q2)
    result()
''')

# ------------------------------------------------------------------ the pictures
def U(px,py): return ((px-320)*.4,(240-py)*.4)       # a Dreamcast point in the console's units: x right, y up
def clamp(v,a,b): return max(a,min(b,v))
DATA={}                                              # label -> bytes
def blob(v):
    v=bytes(int(a)&255 for a in v)
    for k,w in DATA.items():
        if w==v: return k
    k=f"b{len(DATA)}"; DATA[k]=v; return k
def encode(strokes,scale):
    """strokes: lists of points in the list's units (y up) from the start point; a move or line is flag, up, right"""
    o=[];cx=cy=0.0; rx=ry=0
    for st in strokes:
        for k,(px,py) in enumerate(st):
            flag=255 if k else 0
            n=max(1,math.ceil(max(abs(px-cx),abs(py-cy))*127/scale/126))
            for i in range(1,n+1):
                tx=round((cx+(px-cx)*i/n)*127/scale); ty=round((cy+(py-cy)*i/n)*127/scale)
                if flag or (tx-rx or ty-ry):
                    dx,dy=tx-rx,ty-ry
                    if abs(dx)>127 or abs(dy)>127: raise ValueError("long")
                    o+=[dy,flag,dx]; rx,ry=tx,ty
            cx,cy=px,py
    return o+[0x80,0,0]
def simplify(pl,eps):
    """points that lie on the line anyway are left out"""
    if len(pl)<3: return pl
    a,b=pl[0],pl[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    best=0;at=0
    for i in range(1,len(pl)-1):
        p=pl[i]; d=abs(dy*(p[0]-a[0])-dx*(p[1]-a[1]))/L if L>1e-6 else math.hypot(p[0]-a[0],p[1]-a[1])
        if d>best: best,at=d,i
    if best>eps: return simplify(pl[:at+1],eps)[:-1]+simplify(pl[at:],eps)
    return [a,b]
def static_objects(layers):
    """lines that stand still, as records: brightness, time of a line, where it starts, list"""
    recs=[]
    for inten,polys in layers:
        polys=[simplify([U(*p) for p in pl],.5) for pl in polys]
        groups={}
        for pl in polys:
            L=max(max(abs(a[0]-b[0]),abs(a[1]-b[1])) for a,b in zip(pl,pl[1:]))
            sc=8 if L<=8 else 12 if L<=12 else 24 if L<=24 else 44 if L<=44 else 100
            groups.setdefault(sc,[]).append(pl)
        for sc,rest in groups.items():
            while rest:
                first=rest.pop(0); start=first[0]
                start=(clamp(round(start[0]),-127,127),clamp(round(start[1]),-127,127))
                run=[first]; end=first[-1]
                while rest and len(run)<20:
                    # the nearest next one, if it is close enough to be worth not starting again
                    i=min(range(len(rest)),key=lambda i:min(math.dist(end,rest[i][0]),math.dist(end,rest[i][-1])))
                    d0,d1=math.dist(end,rest[i][0]),math.dist(end,rest[i][-1])
                    if min(d0,d1)>90: break
                    nx=rest.pop(i)
                    if d1<d0: nx=nx[::-1]
                    run.append(nx); end=nx[-1]
                strokes=[[(p[0]-start[0],p[1]-start[1]) for p in pl] for pl in run]
                recs.append((inten,sc,start[1],start[0],blob(encode(strokes,sc))))
    return recs
def longest(polys): return max(max(abs(a[0]-b[0]),abs(a[1]-b[1])) for p in polys for a,b in zip(p,p[1:]))
def shape_list(name):
    pl=[simplify([(a,-b) for a,b in p],.06) for p in art.SHAPES[name]]
    f=longest(pl)
    return blob(encode(pl,f)),f
STEP_OF={"eye":8,"fourxeyes":8,"cathead":6,"cats":6,"eyes":10,"kitten":6,"car":4,"cartop":4,"body":6,"head":6,"laugh":4,"mouth":3,"finbar":6,"legl":6,"legr":6,"spark":3,"neck":3,"headopen":3,"tooth":1,"fire":3,"flame":3,"cone":3,"speaker":3}
def actors(acts):
    recs=[]
    for inten,name,f,step,per in acts:
        lst,part=shape_list(name)
        step=STEP_OF[re.sub(r"(_|-|\d).*$","",name).replace("speakerb","speaker")]
        length=(351+step-1)//step
        if name=="tooth": length=11
        elif name=="headopen" or name.startswith("neck"): length=208//step      # one head takes the next one's place
        elif name in ("fire","flame","cone"): length=12//step
        elif name.startswith("speaker"): length=42//step*1
        elif name=="spark": length=42//step
        track=[];last=None
        for i in range(length):
            r=f(i*step); e=(0,0,0)
            if r is not None:
                X,Y=U(r[0],r[1]); sc=round(r[2]*.4)
                if sc>=3 and round(r[2]*.4*part)>=1 and -127<=X<=127 and -127<=Y<=127: e=(round(Y),round(X),min(round(r[2]*.4*part),127))
            n=step
            if last==e and track[-4]+n<=255: track[-4]+=n
            else: track+=[n,*e]; last=e
        recs.append((inten,lst,blob(track+[0])))
    return recs
art.JOKEOPEN=[int(v) for v in re.search(r"WIDE_OPEN\[300\]=\{([^}]*)\}",open("jokes.h").read()).group(1).split(",")]
SCENES=[]
for make in (art.flight,art.race,art.crowd,art.battle):
    st,act=make(); SCENES.append((static_objects(st),actors(act)))
st,title_texts=art.title()
TY={"EMULATION BENCHMARKS":(92,20.0),"VECTREX":(422,19.0),"YOU ARE BEING MEASURED":(447,19.0),"VERSION 3":(470,19.0)}
for s,px,py,h in title_texts: y,h=TY[s]; st.append((100,art.letters(s,px,y,19.0,21.0,14.0)))
SCENES.append((static_objects(st),[]))
def line_of(s,px,py): return static_objects([(100,art.letters(s,px,py,19.0,22.0,14.0))])
fixed=[]
for s,py in (("YOU HAVE BEEN MEASURED",100),("SPEED = 4200/SECONDS",250),("CHECK",305),("VERSION 3",395)):
    fixed+=line_of(s,320 if s!="CHECK" else 320-22*9/2,py)
RESULT=static_objects(art.results_frame())+fixed; SCENES.append((RESULT,[]))
DYN={"row1":line_of("FLIGHT 33  RACE 33",320,160),"row1l":line_of("FLIGHT --  RACE --",320,160),"row2":line_of("CROWD 33  BATTLE 33",320,195),
     "row2l":line_of("CROWD --  BATTLE --",320,195),"right":line_of("AS IT SHOULD BE",320,340),"wrong":line_of("NOT AS IT SHOULD BE",320,340)}
# the eight figures of the check number, each a list of its own
GLYPH=[blob(encode([[(a*2.8,-b*2.0) for a,b in q] for q in art.FONT[c]],8)) for c in "0123456789ABCDEF"]
CHKX=[round((22*(i-1.0)-7)*.4) for i in range(8)]     # places after "CHECK "
CHKY=round((240-(305-10))*.4)
print("actors",[len(a) for s,a in SCENES],"static",[len(s) for s,a in SCENES])
assert max(len(a) for s,a in SCENES)<=NACT

# ------------------------------------------------------------------ the music
import os
MUS=open("music.bin","rb").read()
MLEN=11
def music_at(t): return int(t/(PIC*4))*MLEN
STARTS=[music_at(0),music_at(4),music_at(14.5),music_at(25),music_at(35.5),0]
COUNTS=[int(4/(PIC*4))]+[87]*4+[0]

ASM='''
	org 0
	db 'g',' ','G','C','E',' ','1','9','8','3',$80
	dw silence
	db $F8,$50,$20,-$56
	db %s,$80,0
	lds #$CBEA
	lda #$D0
	tfr a,dp
	ldx #$C880
@1:	clr ,x+
	cmpx #varend
	blo @1
	ldd #$C8AF
	std $C83D		; a new picture every 45000 cycles
	jmp main
silence: dw noadsr,noadsr
	db 0,$80
noadsr:	ds 0
	db 0,0,0,0,0,0,0,0
wait:	lda $D00D		; has the time for a picture run out already?
	bita #$20
	beq @1
	lda scn
	cmpa #4
	bhs @1
	ldx #late
	inc a,x
@1:	jsr $F192
	lda #$7F
	sta $D004
	lda mleft
	beq @9
	dec mwait
	bne @2
	lda #4
	sta mwait
	dec mleft
	beq quiet
	clr mreg
@2:	ldb #3
	stb mcnt
@3:	lda mreg
	cmpa #11
	bhs @9
	sta psg_r
	ldx mptr
	ldb ,x+
	stx mptr
	stb psg_v
	jsr psg
	inc mreg
	dec mcnt
	bne @3
@9:	rts
quiet:	clr mleft
	clr psg_v
	lda #8
	sta psg_r
	jsr psg
	inc psg_r
	jsr psg
	inc psg_r
	jmp psg
psg:	lda psg_r
	ldb psg_v
	jmp $F256
; tune_k: 0 the title, 1 to 4 the scenes, 5 silence
tune:	lda tune_k
	cmpa #5
	bhs quiet
	ldx #counts
	ldb a,x
	stb mleft
	ldx #starts
	asla
	ldd a,x
	addd #music
	std mptr
	lda #1
	sta mwait
	lda #11
	sta mreg
	rts
reset:	rts
; the picture k is about to be shown: its lists, and every actor at the start of its track
begin:	lda begin_k
	ldb #6
	mul
	addd #scenes
	tfr d,x
	ldd ,x
	std sptr
	lda 2,x
	sta nstat
	ldd 3,x
	std aptr
	lda 5,x
	sta nact
	ldx #actc
	ldb #NACT
	lda #1
@1:	sta ,x+
	decb
	bne @1
	ldx #actp
	ldb #NACT
	ldu #nothing-4
@2:	stu ,x++
	decb
	bne @2
	rts
nothing:	db 0
; one object: obj_int, obj_s, obj_y, obj_x, U: its list
obj:	jsr $F354
	lda #$7F
	sta $D004
	lda obj_y
	sta $D001
	lda #$CE
	sta $D00C
	clr $D000
	ldb obj_x
	inc $D000
	stb $D001
	clr $D005
	ldb #$40
@1:	bitb $D00D
	beq @1
	lda obj_s
	sta $D004
	cmpa #9		; short lines: the timer is done before it is asked
	blo @f
@2:	pulu a,b
	cmpa #$80
	beq @4
	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	lda #$40
@5:	bita $D00D
	beq @5
	clr $D00A
	pulu a,b
	cmpa #$80
	beq @4
	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	lda #$40
@6:	bita $D00D
	beq @6
	clr $D00A
	pulu a,b
	cmpa #$80
	beq @4
	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	lda #$40
@7:	bita $D00D
	beq @7
	clr $D00A
	bra @2
@4:	rts
@f:	pulu a,b
	cmpa #$80
	beq @4
@g:	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	pulu a,b
	cmpa #$80
	beq @8
	clr $D00A
	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	pulu a,b
	cmpa #$80
	beq @8
	clr $D00A
	sta $D001
	clr $D000
	stb $D00A
	pulu a
	inc $D000
	sta $D001
	clr $D005
	pulu a,b
	cmpa #$80
	beq @8
	clr $D00A
	bra @g
@8:	clr $D00A
	rts
bright:	cmpa lastint
	beq @1
	sta lastint
	jmp $F2AB
@1:	rts
picture:
	clr lastint
	lda nstat
	beq @acts
	sta cnt
	ldy sptr
@s:	lda ,y
	pshs y
	jsr bright
	puls y
	ldd 1,y
	sta obj_s
	stb obj_y
	lda 3,y
	sta obj_x
	ldu 4,y
	pshs y
	jsr obj
	puls y
	leay 6,y
	dec cnt
	bne @s
@acts:	lda nact
	beq @end
	sta cnt
	ldy aptr
	clr an
@a:	ldx #actc
	ldb an
	abx
	dec ,x
	bne @have
	pshs x
	ldx #actp
	ldb an
	aslb
	abx
	ldu ,x
	leau 4,u
	tst ,u
	bne @1
	ldu 3,y
@1:	stu ,x
	puls x
	lda ,u
	sta ,x
@have:	ldx #actp
	ldb an
	aslb
	abx
	ldx ,x
	lda 3,x
	beq @skip
	sta obj_s
	ldd 1,x
	sta obj_y
	stb obj_x
	lda ,y
	pshs y
	jsr bright
	puls y
	ldu 1,y
	pshs y
	jsr obj
	puls y
@skip:	leay 5,y
	inc an
	dec cnt
	bne @a
@end:	lda picture_k
	cmpa #4
	bne @r
	jmp words
@r:	cmpa #5
	bne @q
	jmp table
@q:	rts
; the small bar at the top right: how far the scene is
bar:	clr lastint
	lda #40
	jsr bright
	lda #83
	sta obj_y
	ldb #72
	stb obj_x
	lda #52
	sta obj_s
	ldu #rail
	jsr obj
	lda bar_n
	lsra
	lsra
	beq @1
	lsla
	ldb #3
	mul			; 0 to 174 in thirds
	lda #110
	jsr bright
	jsr $F354
	lda #$7F
	sta $D004
	lda #82
	sta $D001
	lda #$CE
	sta $D00C
	clr $D000
	lda #72
	inc $D000
	sta $D001
	clr $D005
	lda #$40
@2:	bita $D00D
	beq @2
	lda #52
	sta $D004
	clr $D001
	clr $D000
	lda bar_n
	lsra
	inc $D000
	sta $D001
	lda #$FF
	sta $D00A
	clr $D005
	lda #$40
@3:	bita $D00D
	beq @3
	clr $D00A
@1:	rts
words:	rts
; a line of text: Y points to the number of its parts, then the parts
group:	lda ,y+
	sta cnt
@s:	lda ,y
	pshs y
	jsr bright
	puls y
	ldd 1,y
	sta obj_s
	stb obj_y
	lda 3,y
	sta obj_x
	ldu 4,y
	pshs y
	jsr obj
	puls y
	leay 6,y
	dec cnt
	bne @s
	rts
; the result page: the lines that depend on the run
table:	clr lastint
	ldy #row1
	lda late
	ora late+1
	beq @3
	ldy #row1l
@3:	jsr group
	ldy #row2
	lda late+2
	ora late+3
	beq @4
	ldy #row2l
@4:	jsr group
	lda #100
	jsr bright
	clr an
@7:	ldb an		; figure an of the eight
	lsrb
	ldx #chk
	lda b,x
	ldb an
	bitb #1
	bne @8
	lsra
	lsra
	lsra
	lsra
@8:	anda #15
	lsla
	ldx #glyphs
	ldu a,x
	ldb an
	ldx #chkx
	lda b,x
	sta obj_x
	lda #CHKY
	sta obj_y
	lda #8
	sta obj_s
	jsr obj
	inc an
	lda an
	cmpa #8
	blo @7
	ldy #wrong
	lda c0
	cmpa #E0
	bne @5
	lda c1
	cmpa #E1
	bne @5
	lda c2
	cmpa #E2
	bne @5
	lda c3
	cmpa #E3
	bne @5
	ldy #right
@5:	jmp group
; (the check number needs no preparing any more)
hex:	ldx #chk
	lda c0
	sta ,x+
	lda c1
	sta ,x+
	lda c2
	sta ,x+
	lda c3
	sta ,x
	rts
; rays_k rays from column rays_n on (of version 2)
'''%",".join(f"'{c}'" for c in "PURMARK")
# of version 2 rays and take, taken over as they are
v2=open("rays.s").read()
ASM+=v2
def pair(y,x): return ((y&255)<<8)|(x&255)
def at(r): return pair(r[0],r[1])
consts={"NACT":NACT,"CHKY":CHKY&255,
        "E0":EXP>>24,"E1":EXP>>16&255,"E2":EXP>>8&255,"E3":EXP&255,"NCOL":NCOL}
for v,l in (("yp",2),("cellp",2),("sx",1),("ddx",1),("ddy",1),("fx",1),("fxr",1),("fy",1),("fyr",1),("dep",1),("cell",1),("col",1),("cole",1),
            ("mptr",2),("mleft",1),("mwait",1),("sptr",2),("aptr",2),("nstat",1),("nact",1),("cnt",1),("an",1),("obj_y",1),("obj_x",1),("obj_s",1),("lastint",1),("chk",15),("mreg",1),("mcnt",1)):
    m.names.add(v); m.vars.insert(0,(v,l))
m.array(actp=NACT*2,actc=NACT)
def db(v): return "".join("\tdb "+",".join(str(int(x)&255) for x in v[i:i+24])+"\n" for i in range(0,len(v),24))
dirs=[32*(math.cos(a*math.pi/16)-math.sin(a*math.pi/16)*(k-(NCOL-1)/2)/((NCOL-1)/2)*.85) for a in range(32) for k in range(NCOL)]
dirs=[v for d in dirs for v in (1 if d>=0 else 255,min(255,round(1024/max(1,abs(d)))))]
PH=[min(100,max(4,round(100*7/(d/4+3)))) for d in range(256)]
code=m.text()
code=code.replace("jsr result","jsr result")
t="".join(f"{k} = {v}\n" for k,v in consts.items())+ASM+code
t+="".join(f"{n}:\n{db(v)}" for n,v in m.tab.items())+"PHQ:\n"+db(PH)+"dirs:\n"+db(dirs)+db(MAZE[128:])+"mazem:\n"+db(MAZE[:128])
t+="scenes:\n"
for k,(s,a) in enumerate(SCENES): t+=f"\tdw s{k}\n\tdb {len(s)}\n\tdw a{k}\n\tdb {len(a)}\n"
for k,(s,a) in enumerate(SCENES):
    t+=f"s{k}:\n"+"".join(f"\tdb {i},{sc},{y&255},{x&255}\n\tdw {l}\n" for i,sc,y,x,l in s)
    t+=f"a{k}:\n"+"".join(f"\tdb {i}\n\tdw {l},{tr}\n" for i,l,tr in a)
t+="rail:\n"+db([0,255,127,0x80,0,0])
for k,r in DYN.items(): t+=f"{k}:\n\tdb {len(r)}\n"+"".join(f"\tdb {i},{sc},{y&255},{x&255}\n\tdw {l}\n" for i,sc,y,x,l in r)
t+="glyphs:\n\tdw "+",".join(GLYPH)+"\nchkx:\n"+db(CHKX)
t+="starts:\tdw "+",".join(map(str,STARTS))+"\ncounts:\n"+db(COUNTS)
t+="".join(f"{k}:\n{db(v)}" for k,v in DATA.items())+"music:\n"+db(MUS)+"romend:\n"
t+="\torg $C880\n"+"".join(f"{n}:\tds {l}\n" for n,l in m.vars)+"varend:\n"
if len(sys.argv)>2: open(sys.argv[2],"w").write(t)
o,S=assemble(t,m6809.enc)
print("cartridge",S["romend"],"memory",S["varend"]-0xC880,"of 874; lists",sum(map(len,DATA.values())),"music",len(MUS))
assert S["varend"]<0xCBB0
assert S["romend"]<=32768,"too big"
open(sys.argv[1],"wb").write(image(o,0,32768))
