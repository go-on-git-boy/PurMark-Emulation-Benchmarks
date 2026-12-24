# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: the list of the 50 Hz interrupt, supervisor mode with trap 0, a cartridge at C000. The second processor's file is empty
import sys,os,subprocess as s,tempfile
A="""
	.org 0
	.long 0x40000,go
	.org 0x68
	.long irq
	.org 0x80
	.long super,call
	.org 0x100
super:	or.w #0x2000,(%sp)
	rte
call:	cmp.b #0x1c,%d0
	bne.s 1f
	move.l 0x28000,(%a0)
	move.l %a0,0x28000
1:	moveq #0,%d0
	rte
irq:	movem.l %d0-%d7/%a0-%a6,-(%sp)
	btst #3,0x18021
	beq.s 2f
	move.l 0x28000,%d0
1:	beq.s 2f
	move.l %d0,%a0
	move.l %a0,-(%sp)
	move.l 4(%a0),%a1
	jsr (%a1)
	move.l (%sp)+,%a0
	move.l (%a0),%d0
	bra.s 1b
2:	move.b #0x1f,0x18021
	movem.l (%sp)+,%d0-%d7/%a0-%a6
	rte
go:	clr.l 0x28000
	move.l #100000,%d0
1:	subq.l #1,%d0
	bne.s 1b
	lea 0x3f000,%a0
	move.l %a0,%usp
	move.w #0,%sr
	lea 0xc000,%a3
	cmp.l #0x4AFB0001,(%a3)
	bne.s 1f
	move.w 6(%a3),%d0
	jsr (%a3,%d0.w)
1:	bra.s 1b
"""
d=sys.argv[1]+"/ql"; os.makedirs(d,exist_ok=True); t=tempfile.mkdtemp(); open(t+"/a.s","w").write(A); g="m68k-linux-gnu-"
s.check_call("%sas -m68000 -o %s/a.o %s/a.s && %sld -Ttext 0 -e 0 -o %s/a.elf %s/a.o && %sobjcopy -O binary -j .text %s/a.elf %s/a.bin"%(g,t,t,g,t,t,g,t,t),shell=True); b=open(t+"/a.bin","rb").read()
open(d+"/ql.js 0000.ic33","wb").write(b.ljust(0x8000,b"\0")); open(d+"/ql.js 8000.ic34","wb").write(bytes(0x4000)); open(d+"/bql010-sqpp","wb").write(bytes(0x4000)); open(d+"/ipc8049.ic24","wb").write(b"\x04\x00".ljust(0x800,b"\0"))
