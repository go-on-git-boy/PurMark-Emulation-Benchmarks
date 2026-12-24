# mkstart.py FOLDER : a start file of our own in place of the maker's, only for testing. The computer gets its first program from the chip of the printer; the emulator copies 256 bytes from 300 of that chip's file to address 2. This one reads the first sector of the disk to F000, looks at its sum and starts it at F010
import sys,os,subprocess,tempfile
h=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[h+"/../common",h+"/../../common"]; from ihx import read
t=tempfile.mkdtemp(); open(t+"/r.s","w").write("""	.module r
	.area _HEADER (ABS)
	.org 2
	di
	ld sp,#0xfff0
	ld hl,#0
9$:	dec hl
	ld a,h
	or l
	jr nz,9$
	ld a,#4
	out (0xf8),a
	ld a,#9
	out (0xf8),a
	ld hl,#0xf000
	ld c,#0
	call track
	ld hl,#0xf000
	ld bc,#0x0002
	xor a
5$:	add a,(hl)
	inc hl
	djnz 5$
	dec c
	jr nz,5$
	inc a
	jp z,0xf010
	halt
LAST=1
	.include \""""+h+"""/../disk.inc"
""")
subprocess.run("sdasz80 -o r.rel r.s && sdldz80 -i r.ihx r.rel",shell=True,cwd=t,check=True); m=read(t+"/r.ihx"); assert max(m)<0x100
b=bytearray(1024); b[0:2]=b"\x04\x00"; b[0x40:0x42]=b"\x04\x40"
for i,v in m.items(): b[0x300+i-2]=v
d=sys.argv[1]+"/pcw8256"; os.makedirs(d,exist_ok=True); open(d+"/40026.ic701","wb").write(b); open(d+"/40027.ic801","wb").write(b"\x04\x00"+bytes(1022))
