# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing. It calls the cartridges as the maker's does after a reset, and hands interrupts on. Needs ca65, ld65
import sys,os,subprocess
A="""	.org $C000
reset:	sei
	cld
	ldx #$ff
	txs
	lda #15
	sta $F4
@a:	lda $F4
	ora #12
	sta $FE05
	lda $F4
	sta $FE05
	lda $8006
	bpl @n
	ldx $8007
	lda $8000,x
	bne @n
	lda $8001,x
	cmp #'('
	bne @n
	ldx $F4
	lda #1
	jsr $8003
@n:	dec $F4
	bpl @a
@s:	jmp @s
irq:	sta $FC
	pla
	pha
	and #$10
	bne @s2
	jmp ($0204)
@s2:	jmp @s2
nmi:	rti
"""
open("/tmp/e.s","w").write(A+"\t.res $FFFA-*\n\t.word nmi,reset,irq\n"); open("/tmp/e.cfg","w").write("MEMORY { R: start=$C000,size=$4000,file=%O; } SEGMENTS { CODE: load=R; }")
subprocess.run("ca65 /tmp/e.s -o /tmp/e.o && ld65 -C /tmp/e.cfg -o /tmp/e.bin /tmp/e.o",shell=True,check=True)
os.makedirs(sys.argv[1]+"/electron",exist_ok=True); open(sys.argv[1]+"/electron/os_basic.ic2","wb").write(bytes(0x4000)+open("/tmp/e.bin","rb").read())
open(sys.argv[1]+"/electron/plus1.rom","wb").write(bytes(0x2000))  # an empty one for the cartridge box
