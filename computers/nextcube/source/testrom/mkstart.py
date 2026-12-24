# mkstart.py FOLDER : a small start file of our own in place of the maker's, only for testing. It takes the disk image from the memory at 5000000, checks the label and starts the program the label names, as the maker's program does it from a disk
import sys,os,subprocess as s,tempfile
A="""
	.org 0
	.long 0x04010000,0x01000100
	.org 0x100
go:	move.w #0x2700,%sr
	lea 0x04000000,%a0
	move.w #255,%d0
1:	move.l #nmi+0x01000000,(%a0)+
	dbra %d0,1b
	move.l #0x04000000,%d0
	movec %d0,%vbr
	clr.l 0x05167FFC
2:	cmp.l #0x454E442E,0x05167FFC	| the end of the image is there
	bne.s 2b
	lea 0x05000000,%a0
	cmp.l #0x646C5633,(%a0)		| label, third version
	bne.s bad
	moveq #0,%d0
	moveq #0,%d1
	move.w #278,%d2
3:	move.w (%a0)+,%d1
	add.l %d1,%d0
	dbra %d2,3b
	move.l %d0,%d1
	swap %d1
	add.w %d1,%d0
	cmp.w (%a0),%d0
	bne.s bad
	lea 0x05000000,%a0
	move.l 124(%a0),%d0		| block of the start program
	mulu.l 92(%a0),%d0
	add.l %d0,%a0
	cmp.l #0x00870107,(%a0)
	bne.s bad
	move.l 4(%a0),%d0
	add.l 8(%a0),%d0
	move.l 20(%a0),%a1
	move.l %a1,%a2
	lea 32(%a0),%a0
4:	move.l (%a0)+,(%a1)+
	subq.l #4,%d0
	bhi.s 4b
	clr.l -(%sp)
	jsr (%a2)
bad:	move.l #0x55555555,0x0B000000
	bra.s bad
nmi:	rte
"""
t=tempfile.mkdtemp(); open(t+"/a.s","w").write(A); g="m68k-linux-gnu-"
s.check_call(f"{g}as -m68040 -o {t}/a.o {t}/a.s && {g}objcopy -O binary -j .text {t}/a.o {t}/a.bin",shell=True); b=open(t+"/a.bin","rb").read().ljust(0x20000,b"\0")
for d,n in (("nexts","rev_2.5_v66.bin"),("nextst","rev_3.3_v74.bin"),("next","rev_1.2.bin")): os.makedirs(sys.argv[1]+"/"+d,exist_ok=True); open(sys.argv[1]+"/"+d+"/"+n,"wb").write(b[:0x10000] if d=="next" else b)
