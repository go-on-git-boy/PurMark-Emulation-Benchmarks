# build.py OUT.b : PurMark for the first Tamagotchi (P1, E0C6S46: 4 bits, 32768 cycles a second, 32 by 16 points, one buzzer).
# The pictures are drawn by art.py and stored as the few instructions that change one picture into the next; the notes are calls between them.
import sys,os,math,re,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.path.append(H+"/../tamagotchi/source")   # our assembler for this processor
import art,lcd,e0c62
from asm import assemble
HALF=21                      # one note: 21/256 of a second. A picture lasts two notes
ROUNDS=3                     # sums made after every note: the work the check number is made of
NOTES=np.load(os.environ.get("NOTES",H+"/../../tools/show/notes.npz"))
BUZ=[4096,3276.8,2730.7,2340.6,2048,1638.4,1365.3,1170.3]
midi=lambda f:69+12*math.log2(f/440)
REST,KEEP,FART=8,9,10
# ---------------------------------------------------------------- the song as far as eight tones can
def voice(t):
    """the note of the riff at second t: the loudest of its three voices, the low one first"""
    k=min(int(t*12),599); a=NOTES["a"]; j=min(int(t*60),2999)
    for v in (0,1,2):
        if a[v,max(0,j-2):j+3].mean()>.0035: return float(NOTES["f"][v,k])
    return None
def buzzer(f,lo,hi):
    """the tone nearest in note name; high notes of the riff go to the high octave"""
    m=midi(f); up=m>(lo+hi)/2
    best=min(range(8),key=lambda n:(abs((midi(BUZ[n])-m+6)%12-6), (n>=4) if up else (n<4)))
    return best
JOKE=[10,24,34,43,54,70,116,125,134,142,158,190,268]   # steps of CROWD, 30 a second, when the microphone speaks
def song():
    """the calls for the title and the four scenes: one for every note"""
    ms=[midi(f) for f in (voice(i/12) for i in range(552)) if f]; lo,hi=np.percentile(ms,10),np.percentile(ms,90)
    out=[]
    starts=[0]+[(24*42+k*128*HALF)/256 for k in range(4)]; lens=[24*2]+[128]*4
    for part,(start,n) in enumerate(zip(starts,lens)):
        seq=[]
        fart=set()
        # no farts: the buzzer has no volume, so they could not be quiet
        for i in range(n):
            f=voice(start+i*HALF/256)
            x=REST if f is None else buzzer(f,lo,hi)
            if part and i>=122: x=REST            # the scene fades out
            if i in fart: x=FART
            seq.append(x)
        out.append(seq)
    return out
def coded(seq):
    """a note that goes on is not struck again"""
    o=[]; last=REST
    for x in seq:
        o.append(KEEP if x==last and x!=FART else x); last=REST if x==FART else x
    return o
# ---------------------------------------------------------------- the check number, calculated here the same way as the toy does it
def expected(ticks):
    c=[0,0,0,0]; ra=0; n=0
    rol=lambda v:((v<<1)|(v>>7))&255
    for t in range(ticks):
        n=(n+1)&255
        for r in range(ROUNDS):
            ra=(ra*5+17)&255; v=ra^n
            c[0]=(c[0]+v)&255; c[1]=rol(c[1])^c[0]; c[2]=(c[2]+c[1])&255; c[3]=rol(c[3])^c[2]
    return "%02X%02X%02X%02X"%tuple(c)
# ---------------------------------------------------------------- result pages: teeth above and below, as inside the mouth
FONT=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789. ",["25755","65656","34443","65556","74647","74644","34553","55755","72227","11152","55655","44447","57755","65555","25552","65644","25573","65655","34216","72222","55557","55552","55775","55255","55222","71247","75557","26227","71747","71317","55711","74717","74757","71122","75757","75717","00002","00000"]))
def text(f,line,s,col=0):
    for c in s:
        for y in range(5):
            for x in range(3):
                if int(FONT[c][y])>>(2-x)&1: f[line+y,col+x]=True
        col+=4
def teeth(f):
    for x in range(32):
        if x%4 in (1,2): f[0,x]=True; f[15,x]=True
def page(top,low):
    f=art.blank(); teeth(f); text(f,2,top); text(f,9,low); return f
NAMES=["FLIGHT","RACE","CROWD","BATTLE"]
# ---------------------------------------------------------------- the program
def enc(op,a,pc,ev,long):
    if op=="pset": return [0xE40|ev(a[0])>>8&31]
    return e0c62.enc(op,a,pc,ev,long)
RAM=dict(C=0x00,RA=0x08,NUM=0x0A,LAST=0x0C,ACC=0x0E,EL=0x10,NOTE=0x14,CNT=0x15,HOLD=0x17,TOT=0x20,DG=0x30,REM=0x40,HALFE=0x48,Q=0x4E)
def zero(addr,n): return [f"ld y,#{addr}"]+["ldpy my,a"]*0+sum((["ld my,a","inc y"] for _ in range(n)),[])
def runtime():
    L=[]
    def a(s): L.extend(x.strip() for x in s.strip().split("\n"))
    # tick: wait until the note's time has gone, play, do the work
    a("""
tick:
ld b,#0
ld xp,b
ld yp,b
ld y,#NOTE
ld my,a
wloop:
ld a,#15
ld xp,a
ld x,#$76
ld mx,#3
reread:
ld x,#$25
ld b,mx
ld x,#$24
ld a,mx
ld x,#$25
cp b,mx
jnz reread
ld y,#TMP
ldpy my,a
ld my,b
ld a,#0
ld xp,a
; delta = LAST - timer (it counts down), LAST = timer
ld x,#LAST
ld y,#TMP
ld a,mx
sub a,my
ld b,a
ldpy a,my
ldpx mx,a
ld a,mx
sbc a,my
push a
ld a,my
ld mx,a
pop a
ld x,#ACC
add mx,b
inc x
adc mx,a
ld x,#EL
add mx,b
inc x
adc mx,a
inc x
adc mx,#0
inc x
adc mx,#0
; has the time of a note gone?
ld x,#ACC
ld a,mx
inc x
ld b,mx
add a,#(256-HALF)&15
adc b,#(256-HALF)>>4
jnc wloop
ld x,#ACC
ldpx mx,a
ldpx mx,b
; the note
ld y,#NOTE
ld a,my
cp a,#8
jc tone
cp a,#9
jc rest
cp a,#10
jc work
; a fart: the buzzer stutters for a moment at its lowest tone, then is quiet
ld a,#15
ld xp,a
ld b,#4
brr:
ld x,#$74
ld mx,#7
ld x,#$54
and mx,#7
ld a,#6
br1:
add a,#15
jnz br1
ld x,#$54
or mx,#8
ld a,#6
br2:
add a,#15
jnz br2
add b,#15
jnz brr
jp work
rest:
ld a,#15
ld xp,a
ld x,#$54
or mx,#8
jp work
tone:
ld b,#15
ld xp,b
ld x,#$74
ld mx,a
ld x,#$54
and mx,#7
work:
ld a,#0
ld xp,a
ld x,#NUM
add mx,#1
inc x
adc mx,#0
ld y,#CNT
ld my,#ROUNDS
round:
; RA = RA*5+17 ; v = RA xor NUM
ld x,#RA
ld a,mx
inc x
ld b,mx
add a,a
adc b,b
add a,a
adc b,b
ld x,#RA
add a,mx
inc x
adc b,mx
add a,#1
adc b,#1
ld x,#RA
ldpx mx,a
ldpx mx,b
ld x,#NUM
xor a,mx
inc x
xor b,mx
call sum
ld y,#CNT
add my,#15
jnz round
ld a,#14
ld xp,a
ret
; sum : c0 += v, c1 = c1 turned left xor c0, c2 += c1, c3 = c3 turned left xor c2
sum:
ld y,#C
add my,a
inc y
adc my,b
ld y,#C+2
ldpy a,my
ld b,my
add a,a
adc b,b
adc a,#0
ld y,#C
xor a,my
inc y
xor b,my
ld y,#C+2
ldpy my,a
ld my,b
ld y,#C+4
add my,a
inc y
adc my,b
ld y,#C+6
ldpy a,my
ld b,my
add a,a
adc b,b
adc a,#0
ld y,#C+4
xor a,my
inc y
xor b,my
ld y,#C+6
ldpy my,a
ld my,b
ret
; a scene begins: its time starts at zero
begin:
ld a,#0
ld xp,a
ld x,#EL
ldpx mx,#0
ldpx mx,#0
ldpx mx,#0
ldpx mx,#0
ld a,#14
ld xp,a
ret
""")
    # a scene ends: its time is kept
    for k in range(4):
        a(f"end{k}:\nld y,#TOT+{4*k}\njp keep")
    a("""
keep:
ld a,#0
ld xp,a
ld yp,a
ld x,#EL
ldpy my,mx
inc x
ldpy my,mx
inc x
ldpy my,mx
inc x
ld my,mx
ld a,#14
ld xp,a
ret
; hold: 24 silent notes, two seconds
hold:
ld a,#0
ld xp,a
ld y,#HOLD
ld my,#8
inc y
ld my,#1
hloop:
ld a,#14
ld xp,a
calz n8
ld a,#0
ld xp,a
ld y,#HOLD
add my,#15
inc y
adc my,#15
ld y,#HOLD
ld a,my
inc y
ld b,my
or a,b
jnz hloop
ld a,#14
ld xp,a
ret
""")
    # the pictures a second of scene k, times ten: how often its time goes into 64*256*10 = 0x28000 (and half of it, to round). Q = tens, units
    a("""
speed:
ld a,#0
ld xp,a
ld yp,a
; X: the time of the scene. REM = 0x28000 + time/2
ld x,#Q
ldpx mx,#0
ldpx mx,#0
ld x,#REM
ldpx mx,#0
ldpx mx,#0
ldpx mx,#0
ldpx mx,#8
ldpx mx,#2
ld y,#HALFE
; half the time: each nibble turned right, taking the lowest bit of the one above
ld y,#HALFE+3
ld a,my
rcf
rrc a
ld my,a
ld y,#HALFE+2
ld a,my
rrc a
ld my,a
ld y,#HALFE+1
ld a,my
rrc a
ld my,a
ld y,#HALFE
ld a,my
rrc a
ld my,a
ld x,#REM
ld y,#HALFE
ld a,my
add mx,a
inc x
inc y
ld a,my
adc mx,a
inc x
inc y
ld a,my
adc mx,a
inc x
inc y
ld a,my
adc mx,a
inc x
adc mx,#0
divl:
; REM -= time ; if it went below zero, done
ld x,#REM
ld y,#SPD
ld a,my
sub mx,a
inc x
inc y
ld a,my
sbc mx,a
inc x
inc y
ld a,my
sbc mx,a
inc x
inc y
ld a,my
sbc mx,a
inc x
ld a,#0
sbc mx,a
jc done
ld x,#Q+1
add mx,#1
ld a,mx
cp a,#10
jnz divl
ld mx,#0
ld x,#Q
add mx,#1
jp divl
done:
ld a,#14
ld xp,a
ret
""")
    return L
def outline(code,tag):
    """a run of instructions that comes more than once is kept once and called"""
    code=list(code); subs=[]; k=0
    ok=lambda l:l.startswith(("ld x,","lbpx","ldpx"))
    while True:
        best=(0,None,None)
        for n in range(3,24):
            seen={}
            for i in range(len(code)-n+1):
                q=tuple(code[i:i+n])
                if not all(map(ok,q)): continue
                L=seen.setdefault(q,[])
                if not L or i>=L[-1]+n: L.append(i)
            for q,L in seen.items():
                gain=len(L)*n-len(L)*2-(n+1)
                if gain>best[0]: best=(gain,q,L)
        if best[0]<3: break
        g,q,L=best; name=f"o{tag}{k}"; k+=1
        for i in reversed(L): code[i:i+len(q)]=[f"call {name}"]
        subs+=[f"{name}:",*q,"ret"]
    return code,subs
def build(out):
    seq=song(); ticks=sum(len(s) for s in seq); exp=expected(ticks)
    T,S=art.frames()
    # ---- the script: the pictures, the notes between them
    script=[]; prev=[None]
    def show(f):
        c=lcd.cells(f); d=lcd.delta(prev[0],c); prev[0]=c; script.extend(x.strip() for x in d)
    def icons(n):
        # the eight pictures around the screen are the bar of the scene's progress
        lo=(1<<min(n,4))-1; hi=(1<<max(0,n-4))-1
        script.extend([f"ld x,#16",f"ldpx mx,#{lo}",f"ld x,#{128+57}",f"ldpx mx,#{hi}"])
    notes=[coded(s) for s in seq]
    for i,f in enumerate(T):
        show(f); script.extend(f"calz n{x}" for x in notes[0][2*i:2*i+2])
    for k in range(4):
        script.append("call begin")
        for i in range(art.PICS):
            show(S[k][i])
            if i%8==0: icons(i//8+1)
            script.extend(f"calz n{x}" for x in notes[k+1][2*i:2*i+2])
        script.append(f"call end{k}")
    icons(0)
    # ---- the check number is kept before anything goes on counting
    res=["results:","ld a,#0","ld xp,a","ld yp,a"]
    for p in range(8):   # digit p of the eight: the four bytes, high half first
        res+= [f"ld x,#C+{p^1}",f"ld y,#DG+{p}","ldpy my,mx"]
    res+=["ld a,#14","ld xp,a"]
    # right or wrong
    cmp=["ld a,#0","ld xp,a","ld yp,a"]
    for p in range(8): cmp+=[f"ld y,#DG+{p}","ld a,my",f"cp a,#{int(exp[p],16)}","jnz wrong"]
    cmp+=["ld a,#14","ld xp,a","jp right"]
    # ---- digits on a result page
    def putdigit(src,pos):
        o=["ld a,#0","ld yp,a",f"ld y,#{src}"]
        for k in range(3): o+=[f"ld x,#{lcd.addr(4*pos+k,1)}",f"call gl{k}"]
        return o
    empty=art.blank(); teeth(empty); base=lcd.cells(empty)
    def draw(f,skip):
        # the teeth and an empty middle come from one routine, a page adds its words
        c=lcd.cells(f); o=["call mouth"]; at=None
        for a in sorted(c):
            if a in skip or c[a]==base[a]: continue
            if at!=a: o.append(f"ld x,#{a}")
            o.append(f"lbpx {c[a]}"); at=(a+2)&255
        return o
    mouth=["mouth:"]; at=None
    for a in sorted(base):
        if at!=a: mouth.append(f"ld x,#{a}")
        mouth.append(f"lbpx {base[a]}"); at=(a+2)&255
    mouth.append("ret")
    res+=["pages:"]
    pages=[]
    for name,word in (("right","RIGHT"),("wrong","WRONG")):
        skip={lcd.addr(x,1) for x in range(32)}
        o=[f"{name}:","ld a,#14","ld xp,a"]+draw(page(word,"        "),skip)
        for p in range(8):
            o+=putdigit(f"DG+{p}",p)
            x=4*p+3; o+=[f"ld x,#{lcd.addr(x,1)}","lbpx 0"]
        o+=["call hold"]
        for k in range(4): o+=[f"call page{k}"]
        o+=[f"jp {name}"]
        pages+=o
    for k in range(4):
        # the lower line: the number at places 1 and 3, a point between them, then FPS
        low=page(NAMES[k].ljust(8),"  .  FPS")
        skip={lcd.addr(4*p+j,1) for p in (1,3) for j in range(3)}
        o=[f"page{k}:","ld a,#0","ld xp,a","ld yp,a",f"ld x,#TOT+{4*k}","ld y,#SPD"]+["ldpy my,mx","inc x"]*3+["ldpy my,mx",f"ld x,#TOT+{4*k}","ld y,#HALFE"]+["ldpy my,mx","inc x"]*3+["ldpy my,mx","call speed"]+draw(low,skip)
        o+=putdigit("Q",1)+putdigit("Q+1",3)+["call hold","ret"]
        pages+=o
    res+=cmp+pages+mouth
    # ---- where everything goes. A call stays in its half of the program (only a jump changes halves), so the second half has
    # its own copy of the routines the script needs
    rt=runtime()
    names={"TMP":0x50,"SPD":0x54}; names.update(RAM); names.update(HALF=HALF,ROUNDS=ROUNDS)
    head="".join(f"{k} = {v}\n" for k,v in names.items())
    start="""org $100
di
ld a,#0
ld xp,a
ld yp,a
ld b,#15
ld spl,b
ld sph,b
rdf
ld x,#0
zero:
"""+"ldpx mx,a\n"*16+"""ld b,xh
cp b,#8
jnz zero
ld b,#14
ld xp,b
ld x,#0
zero2:
"""+"ldpx mx,a\n"*16+"""ld b,xh
cp b,#5
jnz zero2
ld x,#$80
zero3:
"""+"ldpx mx,a\n"*16+"""ld b,xh
cp b,#13
jnz zero3
ld b,#15
ld xp,b
ld x,#$71
ld mx,a
ld x,#$26
ldpx mx,a
ld mx,a
ld x,#$79
ld mx,#2
ld x,#$78
ld mx,#3
ld x,#$54
or mx,#8
ld a,#14
ld xp,a
jp script
"""
    gl="".join(f"gl{k}:\nld a,my\nld b,my\nadd a,a\nadd a,a\nrcf\nrrc b\nrcf\nrrc b\nor a,#{k}\npset GLYPHS\njpba\n" for k in range(3))
    tab=""
    for d,ch in enumerate("0123456789ABCDEF"):
        for k in range(4):
            v=0
            if k<3:
                for y in range(5): v|=(int(FONT[ch][y])>>(2-k)&1)<<(y+1)
                if k%4 in (1,2): v|=0x80
            tab+=f"retd {v}\n"
    body="\n".join(rt)+"\n"+gl
    stubs=lambda p,q:"".join(f"{p}{n}:\nld a,#{n}\njpl tick{q}\n" for n in range(11))
    # the second half's routines: everything from tick to the end of keep
    k=next(i for i,l in enumerate(rt) if l=="; hold: 24 silent notes, two seconds" or l=="hold:")
    second=rt[:k]; labels={l[:-1] for l in second if l.endswith(":")}
    second=[re.sub(r"\b("+"|".join(labels)+r")\b",lambda m:m[1]+"_b",l) if not l.startswith(";") else l for l in second]
    def put(cut):
        a,asubs=outline(script[:cut],"a"); b,bsubs=outline(script[cut:],"b")
        b=[re.sub(r"^call (begin|end\d)$",r"call \1_b",l) for l in b]
        t=head+"org 0\n"+stubs("n","")+start+body+"script:\n"+"\n".join(a)+"\njp part2\n"+"\n".join(res+asubs)+"\nalign 256\nGLYPHS:\n"+tab+"lastword:\n"
        t+="org $1000\n"+stubs("m","_b")+"\n".join(second)+"\npart2:\n"+"\n".join(b)+"\njp results\n"+"\n".join(bsubs)+"\nlasthigh:\n"
        return t
    cut=len(script)*3//4
    while True:
        try:
            o,Sy=assemble(put(cut),enc,12)
            if Sy["lastword"]<=0x1000: break
        except SystemExit as e:
            if "twice" not in str(e): raise
        cut-=60
        assert cut>0
    assert Sy["lasthigh"]<=0x1800,("too long",hex(Sy["lasthigh"]))
    print("words",Sy["lastword"],"of 4096 and",Sy["lasthigh"]-0x1000,"of 2048; notes",ticks,"; check",exp)
    open(os.path.join(os.environ.get("SYM","/tmp"),"tama.sym"),"w").write("".join(f"{v:x} {k}\n" for k,v in sorted(Sy.items(),key=lambda t:t[1])))
    open(out,"wb").write(b"".join(bytes([o.get(a,0xFFB)>>8,o.get(a,0xFFB)&255]) for a in range(6144)))
    open(H+"/check.txt","w").write(exp+"\n")
if __name__=="__main__": build(sys.argv[1])
