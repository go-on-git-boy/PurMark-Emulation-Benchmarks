# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: reads block 0 to A000 and jumps there; and the drive's sequencer, for reading only
import sys,os,subprocess as s,tempfile
d=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); t=tempfile.mkdtemp()
open(t+"/a.s","w").write("""
DECODE = $0200
TWOS = $0300
dst = $10
want = $12
cnt = $13
field = $14
	.org $F000
go:	sei
	cld
	ldx #$FF
	txs
	stx $FFDF		; everything on, 1 MHz
	stx $FFD3
	stx $FFD2
	lda #0
	sta $FFD0
	lda $C0EA
	lda $C0E9
	lda $C0EE
	lda $C0EC
	jsr tables
	lda #0
	sta dst
	sta want
	lda #$A0
	sta dst+1
	jsr sector
	inc dst+1
	lda #2
	sta want
	jsr sector
	jmp $A000
%s	.res $FFFA-*
	.word go,go,go
"""%open(os.path.dirname(H)+"/read.inc").read()); open(t+"/a.cfg","w").write("MEMORY { A: start=$F000,size=$1000,file=%O; } SEGMENTS { CODE: load=A,type=ro; }")
s.check_call("ca65 %s/a.s -o %s/a.o && ld65 -C %s/a.cfg -o %s/a.bin %s/a.o"%((t,)*5),shell=True); b=open(t+"/a.bin","rb").read()
os.makedirs(d+"/apple3",exist_ok=True); open(d+"/apple3/apple3.rom","wb").write(b)
# the sequencer: 16 states, a step each half millionth of a second, 8 steps a bit. Address: state bits 3 and 2 at 7 and 6, bit 1 at 0, bit 0 at 5; 10 no pulse, 2 a whole byte is there
NOP,SL0,SL1,CLR=8,9,13,0
C1,C2,D1,D2=12,13,14,15			# with W1 to W11, the steps since the last bit, as 0 to 10
W=lambda n:n-1
F=[i for i in range(16) if i not in (W(1),W(4))]; P,HOLD=F[:11],F[11:]	# waiting for the second bit of the next byte; then the byte stays three steps longer, so that a loop of 7 steps of the processor can't miss it
def rule(q,st,pulse):
    if not q:
        if st==C1: return SL1,C2
        if st==C2: return SL1,W(6)
        if st==D1: return SL1,D2
        if st==D2: return SL0,W(6)
        n=st+1
        if pulse: return SL1,W(1)
        return (SL0,W(4)) if n>=11 else (NOP,W(n+1))
    if st in HOLD: k=HOLD.index(st); return (CLR,C1) if k==2 else (NOP,HOLD[k+1])
    if st not in P: return (NOP,P[0]) if pulse else (NOP,W(1))
    n=P.index(st)
    if pulse: return NOP,HOLD[0]
    return (CLR,D1) if n==10 else (NOP,P[n+1])
r=bytearray(256)
for a in range(256):
    st=(a>>7&1)<<3|(a>>6&1)<<2|(a&1)<<1|(a>>5&1); op,nx=rule(a&2,st,not a&16); r[a]=nx<<4|op
os.makedirs(d+"/a3fdc",exist_ok=True)
for f in ("a3fdc","apple3"): open(d+"/"+f+"/341-0028-a.rom","wb").write(r)
