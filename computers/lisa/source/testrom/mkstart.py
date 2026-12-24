# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing: sets the memory up as the maker's program does, screen at the end of the memory. Its floppy routine (FE0094) takes the sectors from a copy of the disk image in memory at 80000, because the real one needs the maker's program in the drive's own processor
import sys,os,subprocess as s,tempfile
A="""
	.org 0
	.long 0x480,go
	.org 0x84
	bra.w mon
	.org 0x94
	bra.w read
	.org 0x100
go:	move.w #0x2700,%sr
	lea 0x8000,%a0		| the memory's segments: 0 to 7 are 128 KB of RAM each
	moveq #0,%d0
1:	move.w #0x700,(%a0)
	move.w %d0,8(%a0)
	add.w #0x100,%d0
	add.l #0x20000,%a0
	cmp.w #0x800,%d0
	bne.s 1b
2:	move.w #0xC00,(%a0)	| nothing
	add.l #0x20000,%a0
	cmp.l #0xFC8000,%a0
	bne.s 2b
	move.w #0x900,(%a0)	| FC0000 inputs and outputs
	move.w #0,8(%a0)
	add.l #0x20000,%a0
	move.w #0xF00,(%a0)	| FE0000 this program
	move.w #0,8(%a0)
	jmp 0xFE0000+3f
3:	tst.w 0xFCE012		| normal work from here
	lea 0x480,%sp
	move.b #0x1F,0xFCE800	| the screen: the last 32 KB of the megabyte
	move.l #0xF8000,0x110
	clr.b 0x1B3
	move.l #60000,%d0
4:	subq.l #1,%d0
	bne.s 4b
	clr.w 0x80052
wait:	cmp.w #0x100,0x80052	| the last word before the data: the image is there
	bne.s wait
	move.l #100000,%d0
5:	subq.l #1,%d0
	bne.s 5b
	lea 0x80054,%a0		| the injected image: sector 0 to 20000
	lea 0x20000,%a1
	moveq #127,%d0
5:	move.l (%a0)+,(%a1)+
	dbra %d0,5b
	jmp 0x20000
read:	move.w %d1,%d3		| sector, track
	lsr.w #8,%d3
	and.w #255,%d1
	moveq #12,%d0
	moveq #0,%d2
6:	tst.w %d1
	beq.s 8f
	add.w %d0,%d3
	subq.w #1,%d1
	addq.w #1,%d2
	cmp.w #16,%d2
	bne.s 6b
	moveq #0,%d2
	subq.w #1,%d0
	bra.s 6b
8:	mulu #512,%d3
	lea 0x80054,%a0
	add.l %d3,%a0
	move.w #127,%d0
9:	move.l (%a0)+,(%a2)+
	dbra %d0,9b
	moveq #0,%d0
	rts
mon:	bra.s mon
"""
d=sys.argv[1]+"/lisa2"; os.makedirs(d,exist_ok=True); t=tempfile.mkdtemp(); open(t+"/a.s","w").write(A); g="m68k-linux-gnu-"
s.check_call("%sas -m68000 -o %s/a.o %s/a.s && %sld -Ttext 0 -e 0 -o %s/a.elf %s/a.o && %sobjcopy -O binary -j .text %s/a.elf %s/a.bin && %snm %s/a.o"%(g,t,t,g,t,t,g,t,t,g,t),shell=True); b=bytearray(open(t+"/a.bin","rb").read().ljust(0x4000,b"\0"))
b[-16:]=bytes(v for k in range(0x18,0x20) for v in (0,k))	# numbers of the interrupts
def w(n,v): open(d+"/"+n,"wb").write(bytes(v))
w("341-0175-h",b[0::2]); w("341-0176-h",b[1::2])
w("341-0290-b",bytes([0xEA])*0xFF0+bytes([0x4C,0,0x10])+bytes(9)+bytes([0xF0,0x1F,0,0x10]))	# the drive's processor: does nothing
w("341-0064a.u9f",bytes([0,0x0E,0x33,0x3E,0xC4]).ljust(0x400,b"\0"))	# the keyboard's processor: switches the power on and stops
w("341-0172-a",bytes(256)); w("341-0080-b",bytes(0x800))
# the picture's timing, 56 steps of 16 points a line: 1 end of line, 2 no vertical pulse, 4 next word, 8 end of picture, 20 no interrupt. 364 lines of 45 words and 15 dark lines
T=[]
for i in range(256):
    c=i&63
    if not i&128: v=0x72|(4 if c<45 else 0)|(c==55)
    else: v=0x50|(4 if 4<=c<22 else 0)|(0 if c!=55 else 9 if i&64 else 1)
    T.append(v)
w("341-0229-a.rom",T)
