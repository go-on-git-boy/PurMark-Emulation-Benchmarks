# mkstart.py FOLDER : our own test start files for MAME's Apple IIGS (ROM 03). The test puts the disc into the memory from 02/0000 on; the driver of slot 5 reads it there
import sys,os,subprocess as s,tempfile
A='''	.p816
	.org $C071
irq:	.byte $E2,$40,$50,$B8,$5C,$10,$00,$E1	; as in the real one: an interrupt goes on at E1/0010
	.res $C500-*,0
drv:	clc			; a block: the number at 46, to 44
	xce
	rep #$30
	.a16
	.i16
	lda $46
	xba
	asl
	tax
	ldy $44
	lda #511
	phb
	mvn #$02,#$00
	plb
	sep #$30
	.a8
	.i8
	sec
	xce
	clc
	rts
	.res $C5FF-*,0
	.byte <drv
	.res $F000-*,0
reset:	sei
	cld
	ldx #$FF
	txs
	lda #$80
	sta $C036
	lda #0
	sta $C02D
	sta $C041
	clc
	xce
	rep #$30
	.a16
	.i16
	lda #0
	sta f:$020000
	sep #$30
	.a8
	.i8
	sec
	xce
wait:	lda f:$020000
	beq wait
	.res $F100-*,0
go:	lda #0
	sta $44
	sta $46
	sta $47
	lda #8
	sta $45
	jsr drv
	ldx #$50
	jmp $0801
	.res $FFE4-*,0
	.word irq+3,irq+3,irq+3,irq+3,0,irq+3
	.res $FFF4-*,0
	.word irq,0,irq,irq,reset,irq
'''
d=sys.argv[1]+"/apple2gs"; os.makedirs(d,exist_ok=True); t=tempfile.mkdtemp(); open(t+"/a.s","w").write(A)
s.check_call(f"ca65 {t}/a.s -o {t}/a.o && ld65 -t none -S 0xC071 -o {t}/a.bin {t}/a.o",shell=True); b=bytes(0xC071)+open(t+"/a.bin","rb").read(); assert len(b)==0x10000,len(b)
open(d+"/341-0748","wb").write(b+bytes(0x10000)); open(d+"/341-0728","wb").write(bytes(0x20000)); open(d+"/apple2gs.chr","wb").write(bytes(0x1000)); open(d+"/341s0632-2.bin","wb").write(b"\x80\xfe".ljust(0xF00,b"\0")+b"\0\x10"*128)
