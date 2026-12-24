# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing. It waits, and hands interrupts on as the maker's does. Needs ca65, ld65
import sys,os,subprocess
A="""	.org $F000
reset:	ldx #$ff
	txs
	cld
@s:	jmp @s
irq:	sta $FF
	pla
	pha
	and #$10
	bne @b
	lda $FF
	pha
	jmp ($0204)
@b:	jmp @b
nmi:	rti
"""
open("/tmp/e.s","w").write(A+"\t.res $FFFA-*\n\t.word nmi,reset,irq\n"); open("/tmp/e.cfg","w").write("MEMORY { R: start=$F000,size=$1000,file=%O; } SEGMENTS { CODE: load=R; }")
subprocess.run("ca65 /tmp/e.s -o /tmp/e.o && ld65 -C /tmp/e.cfg -o /tmp/e.bin /tmp/e.o",shell=True,check=True)
d=sys.argv[1]+"/atom"; os.makedirs(d,exist_ok=True); open(d+"/abasic.ic20","wb").write(bytes(0x1000)+open("/tmp/e.bin","rb").read())
for f in ("afloat.ic21","dosrom.u15"): open(d+"/"+f,"wb").write(bytes(0x1000))
