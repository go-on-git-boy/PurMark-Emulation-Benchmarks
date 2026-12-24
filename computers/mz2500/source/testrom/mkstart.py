# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. The start program reads the first sector of the disk ("IPLPRO"), loads the program behind it to 0000 and starts it, as the computer does by its description. Needs sdcc
import sys,os,subprocess,tempfile
d=sys.argv[1]+"/mz2500"; os.makedirs(d,exist_ok=True); t=tempfile.mkdtemp()
open(t+"/a.s","w").write("""
	.area _A (ABS)
	.org 0x8000
	di			; seen at 0000 first
	ld sp,#0xfff0
	ld hl,#0
	ld de,#0x8000
	ld bc,#0x200
	ldir
	jp go
go:	xor a			; memory 0 to 3 below
	out (0xb4),a
	ld b,#4
1$:	out (0xb5),a
	inc a
	djnz 1$
	ld a,#0x80		; motor on, first drive, double density
	out (0xdc),a
	xor a
	out (0xde),a
2$:	in a,(0xd8)		; until the drive is ready
	rlca
	jr nc,2$
	ld a,#0x03		; to track 0
	call cmd
	ld de,#0		; d = track * 2 + side, e = sector
	ld hl,#0x9000
	call read
	ld hl,#0x9001
	ld a,(hl)
	cp #'I
	jr nz,stop
	ld hl,(0x9014)		; length
	ld a,l
	or a
	jr z,3$
	inc h
3$:	ld b,h			; sectors
	ld hl,(0x901e)		; first sector
	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld d,h
	ld a,l
	rrca
	rrca
	rrca
	rrca
	ld e,a
	ld hl,(0x9016)
4$:	push bc
	call read
	pop bc
	inc e
	bit 4,e
	jr z,5$
	ld e,#0
	inc d
5$:	djnz 4$
	jp 0
stop:	jr stop
read:	ld a,d			; one sector to hl
	and #1
	out (0xdd),a
	ld a,d
	srl a
	cpl
	out (0xdb),a
	ld a,#0x13
	call cmd
	ld a,d
	srl a
	cpl
	out (0xd9),a
	ld a,e
	inc a
	cpl
	out (0xda),a
	ld c,#0xdb
	ld a,#0x7f		; read
	out (0xd8),a
	call short
6$:	in a,(0xd8)
	cpl
	bit 1,a
	jr z,7$
	in a,(c)
	ld (hl),a
	inc hl
	jr 6$
7$:	rrca
	jr c,6$
	ret
cmd:	cpl
	out (0xd8),a
	call short
8$:	in a,(0xd8)
	rrca
	jr nc,8$
	ret
short:	push bc
	ld b,#40
9$:	djnz 9$
	pop bc
	ret
""")
subprocess.check_call("sdasz80 -o a.rel a.s && sdldz80 -i a.ihx a.rel >/dev/null",shell=True,cwd=t)
m={}
for l in open(t+"/a.ihx"):
    r=bytes.fromhex(l.strip()[1:])
    if r[3]==0:
        for i,v in enumerate(r[4:4+r[0]]): m[(r[1]<<8|r[2])-0x8000+i]=v
open(d+"/ipl.rom","wb").write(bytes(m.get(i,255) for i in range(0x8000)))
for n,l in (("cg.rom",0x800),("kanji.rom",0x40000),("kanji2.rom",0x20000),("dict.rom",0x40000),("sasi.rom",0x8000),("phone.rom",0x4000)): open(d+"/"+n,"wb").write(bytes(l))
