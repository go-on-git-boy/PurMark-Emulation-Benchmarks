# kern.py gg|sms : writes kernel.s, the interrupts. The console plays a recording: two bytes for the sound chip every two lines (456 cycles), without a gap, also while the picture memory is written and while the lower part of the picture changes from line to line. So everything here is counted
import sys
GG=sys.argv[1]=='gg'; S=int(sys.argv[2]); PIECES=int(sys.argv[3]); TILES=int(sys.argv[4]) # S: first line of the lower part
o=[]; PAL=32 if GG else 16
SAMPLE=[("ld a,(hl)",7),("inc hl",6),("out (0x7F),a",11)]*2
def out(l): o.extend("\t"+a for a,_ in l)
def pad(n):
    r=[]
    while n>=26 : r.append(("jr .+2",12)); n-=12
    F={0:[],4:[4],7:[7],8:[4,4],9:[9],10:[10],11:[4,7],12:[12],13:[4,9],14:[7,7],15:[4,4,7],16:[4,12],17:[4,4,9],18:[7,7,4],19:[12,7],20:[4,4,12],21:[9,12],22:[10,12],23:[4,12,7],24:[12,12],25:[4,12,9]}; T={4:"nop",7:"ld a,#0",9:"ld a,i",10:"jp .+3",12:"jr .+2"}
    assert n in F,n; return r+[(T[k],k) for k in F[n]]
OKP={0}|{4,7}|set(range(8,5000))
class Slots: # ops one after the other; every 456 cycles the two bytes. An op is a list of instructions that may not be divided
    def __init__(s,pre,post): s.t=0; s.pre,s.post=pre,post; s.n=0; s.sam=sum(c for _,c in pre+SAMPLE+post); s.sample()
    def sample(s): out(s.pre+SAMPLE+s.post); s.t=s.sam-sum(c for _,c in s.post); s.t=s.sam-0; s.n+=1; s.at=s.t
    # time is counted from the first instruction of the sample block
    def op(s,l):
        c=sum(x for _,x in l)
        if 456-(s.t+c) not in OKP: s.next()
        out(l); s.t+=c; assert s.t<=456
    def next(s): out(pad(456-s.t)); s.sample()
U=lambda s: s.op([(s and None,0)])
def I(*l): return [(a,c) for a,c in l]
outa=lambda p: ("out (%s),a"%p,11)
def reg(v,r): return I(("ld a,#%d"%v if isinstance(v,int) else "ld a,(%s)"%v,7 if isinstance(v,int) else 13),outa("0xBF"),("ld a,#0x%02X"%(0x80|r),7),outa("0xBF"))
def vaddr(a): return I(("ld a,#0x%02X"%(a&255),7),outa("0xBF"),("ld a,#0x%02X"%(a>>8),7),outa("0xBF"))
IN=I(("ex af,af'",4),("exx",4),("in a,(0xBF)",11)); EX=["\texx","\tex af,af'","\tei","\tret"]
L=lambda n: o.append(n+":")
# ---- upper part: every second line
def up(name,nxt): L(name); out(IN+SAMPLE); o.append("\tdjnz 1$"); o.append("\tld iy,#%s"%nxt); o.append("1$:"); o.extend(EX)
up("up_n","vb"); up("up_s","pre")
# ---- the lines before the lower part: its colours, then every line
L("pre"); out(IN); q=Slots([],[]); q.op(I(("ld de,(_pal_low)",20))); q.op(I(("ld c,#0xBE",7)))
q.next()
q.pre=[("ex de,hl",4)]; q.post=[("ex de,hl",4)] # from here HL is the colours
o[-6:-6]=[] ; q.op(I(("ex de,hl",4))); q.sam+=8
fill=456-q.t-52-PAL*16-0
if not GG: q.op(pad(fill-60) if fill>90 else [("nop",4)])
q.op(vaddr(0xC000))
ack=False
for i in range(PAL):
    q.op(I(("outi",16)))
    if q.n==3 and not ack: q.op(I(("in a,(0xBF)",11))); ack=True # early: at the end of a long colour change the next interrupt could already be waiting and get lost
q.op(I(("ex de,hl",4))); q.pre=[]; q.post=[]; q.sam-=8; q.next()
print("before the lower part: slots",q.n,"early ack",ack,file=sys.stderr)
q.op(([] if ack else I(("in a,(0xBF)",11)))+I(("ld de,(_x_ptr)",20),("ld a,(de)",7),outa("0xBF"),("ld a,#0x88",7),outa("0xBF"),("inc e",4),("inc e",4),("ld iy,#lo_a",14)))
o.extend(EX)
xw=I(("ld a,(de)",7),outa("0xBF"),("ld a,#0x88",7),outa("0xBF"),("inc e",4))
L("lo_a"); out(IN+xw[:4]+SAMPLE+xw[4:]+[("inc e",4)]); o.append("\tjr z,1$"); o.extend(EX); o.append("1$:"); o.append("\tld iy,#vb"); o.extend(EX)
# ---- after the last line: 35 times 456 cycles
L("vb"); out(IN); q=Slots([],[]); q.op(I(("exx",4),("push hl",11),("push de",11),("push bc",11))); q.pre=[("exx",4)]; q.post=[("exx",4)]; q.sam+=8
q.op(I(("ld hl,(_tick)",16),("inc hl",6),("ld (_tick),hl",16))); q.op(I(("ld a,(_off_)",13),("or a",4),("jp nz,idle",10))); q0=q.t
q.next()
q.op(reg("_x_top",8)); q.op(reg(1,10)); q.op(vaddr(0x7F00)); q.op(I(("ld hl,#0xDC00",10),("ld c,#0xBE",7)))
for i in range(64): q.op(I(("outi",16)))
q.op(vaddr(0x7F80)); q.op(I(("ld hl,#0xDC80",10)))
for i in range(128): q.op(I(("outi",16)))
q.op(vaddr(0xC000)); q.op(I(("ld hl,(_pal_top)",16)))
for i in range(PAL): q.op(I(("outi",16)))
q.op(I(("ld a,(_vbank)",13),("ld (0xFFFE),a",13))); q.op(I(("ld (_spsave),sp",20),("ld sp,(_vsp)",20)))
q.op(I(("ld hl,(_vtiles)",16)))
for k in range(TILES): q.op(I(("pop de",10),("ld a,e",4),outa("0xBF"),("ld a,d",4),outa("0xBF"))); [q.op(I(("outi",16))) for i in range(32)]
q.op(I(("ld sp,(_spsave)",20))); q.op(I(("ld a,(_cbank)",13),("ld (0xFFFE),a",13)))
used=q.n; print("slots used",used,"of 35, left cycles",(35-used)*456+456-q.t,file=sys.stderr); assert used<=35
while q.n<36: q.next()
o.append("\tjp tail")
L("idle"); base=q0; out(pad(456-base-10-7)); o.append("\tld c,#34"); o.append("\tjp 2$"); o.append("2$:"); # the loop: 456 each
s=I(("exx",4))+SAMPLE+I(("exx",4)); out(s); c=sum(x for _,x in s); o.append("\tdec c"); o.append("\tjp z,3$"); out(pad(456-c-4-10-10)); o.append("\tjp 2$"); o.append("3$:"); out(pad(456-c-14)); out(s); L("tail")
open("kernel.s","w").write("\n".join(o)+"\n")
