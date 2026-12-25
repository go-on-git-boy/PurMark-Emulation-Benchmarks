# mkstart.py FOLDER : small start files of our own in place of the maker's, only for testing. The start program reads the first sector of the disk ("IPLPRO"), loads the program behind it to 0000 and starts it, as the computer does by its description. Needs sdcc
import sys,os,subprocess,tempfile
d=sys.argv[1]+"/mz2000"; t=tempfile.mkdtemp()
open(t+"/a.s","w").write("""
	.area _A (ABS)
	.org 0x0000		; the maker's program is here, the memory that will be 0000 to 7FFF is seen at 8000
	di
	ld sp,#0xfff0
	ld a,#0x82		; line 3 of port C must stay on
	out (0xe3),a
	ld a,#0x07
	out (0xe3),a
	ld a,#0x0f
	out (0xe9),a
	xor a
	out (0xe8),a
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
	ld hl,#0xf000
	call read
	ld hl,#0xf001
	ld a,(hl)
	cp #'I
	jr nz,stop
	ld hl,(0xf014)		; length
	ld a,l
	or a
	jr z,3$
	inc h
3$:	ld b,h			; sectors
	ld hl,(0xf01e)		; first sector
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
	ld hl,(0xf016)
	set 7,h
4$:	push bc
	call read
	pop bc
	inc e
	bit 4,e
	jr z,5$
	ld e,#0
	inc d
5$:	djnz 4$
	ld a,#0x02		; line 1 of port C goes on: the memory takes its place and the processor starts at 0000
	out (0xe3),a
	inc a
	out (0xe3),a
	jr stop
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
        for i,v in enumerate(r[4:4+r[0]]): m[(r[1]<<8|r[2])+i]=v
b=bytes(m.get(i,255) for i in range(0x800))
for n,f in (("mz2000","mz20ipl.bin"),("mz2200","mz2200ipl.bin"),("mz80b","ipl.rom")):
    d=sys.argv[1]+"/"+n; os.makedirs(d,exist_ok=True); open(d+"/"+f,"wb").write(b)
    for c in ("font.bin","mzfont.rom"): open(d+"/"+c,"wb").write(bytes(0x800))
