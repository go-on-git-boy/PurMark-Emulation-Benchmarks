# driver.py > sound.s : the program of the sound processor (Z80). It plays the recording out of the cartridge, 20,338 numbers a second. Every number takes exactly SLOT steps of the processor, so this file counts them and fills up the rest.
SLOT=176
O=[]
def w(t): O.append(t)
class S: # one number
    def __init__(s,extra=0): s.c=extra; s.do("ld a,(hl)",7); s.do("inc l",4); s.do("ld (0x4001),a",13)
    def do(s,t,c): w("\t"+t); s.c+=c
    def end(s,left=0):
        n=SLOT-left-s.c; assert n>=0,(n,len(O))
        while n>=60: k=min(15,(n-30)//13); w(f"\tld b,#{k}\n\tdjnz ."); n-=7+13*k-5
        b=3*n%4; assert n>=7*b,n
        for _ in range(b): w("\tld a,#0") # 7 steps
        for _ in range((n-7*b)//4): w("\tnop")
w(""";sound.s, made by driver.py
	.module sound
	.area _HEADER (ABS)
	.org 0
	di
	ld sp,#0x1FF0
	im 1
	jp idle
	.org 0x38
	push af ; a new picture: count its groups of 11 numbers. The interrupt stays off (it is asked for during a whole line) until the 9th number of the group allows it again
	ld a,#32
	ld (0x1F04),a
	pop af
	reti
; ---- quiet, until the game says where to play
idle:	di
	ld hl,#0x4000
	ld (hl),#0x2B
	nop
	nop
	inc l
	ld (hl),#0x80
	dec l
	ld b,#6
	ld de,#silent
1$:	ld (hl),#0x28
	ld a,(de)
	inc de
	inc l
	push af
	pop af
	ld (hl),a
	dec l
	push af
	pop af
	djnz 1$
	ld a,#0x9F
	ld (0x7F11),a
	ld a,#0xBF
	ld (0x7F11),a
	ld a,#0xDF
	ld (0x7F11),a
	ld a,#0xFF
	ld (0x7F11),a
	ld a,#0x2A
	ld (0x4000),a
2$:	ld a,(0x1F00)
	or a
	jr z,2$
start:	di
	ld a,(0x1F00)
	ld b,a
	xor a
	ld (0x1F00),a
	ld a,b
	cp #2
	jr z,idle
	exx
	call bank
	ld de,#0x1D00
	ld bc,#224
	ldir
	ld bc,#0x7FFF
	exx
	ld hl,#0x1D00
	ld d,#0
	xor a
	ld (0x1F04),a
	ld a,#0x2A
	ld (0x4000),a
	ei
	jp none
silent:	.db 0,1,2,4,5,6
bank:	push af
	ld hl,(0x1F01)
	inc hl
	ld (0x1F01),hl
	dec hl
	ld a,l
	ld b,h
	ld hl,#0x6000""")
for _ in range(8): w("\tld (hl),a\n\trrca")
w("\tld (hl),b\n\tld h,#0x80\n\tpop af\n\tret")
for name,fill in (('none',0),('more',1)):
    w(name+":")
    for i in range(11):
        s=S()
        if i==10:
            s.do("bit 0,d",8)
            s.end(20); w("\tjp nz,more\n\tjp none"); continue # 10 or 20
        if fill:
            s.do("exx",4)
            if i==0: s.do("ld a,h",4); s.do("or a",4); s.do("call z,bank",10)
            for _ in range(5 if i==0 else 3): s.do("ldi",19)
            if i==9: s.do("ld d,#0x1D",7)
            if i==0: s.do("ld bc,#0x7FFF",10)
            s.do("exx",4)
        if i==8: # may the cartridge be read during the next group? Only from the 5th to the 29th group of a picture: before and after it the picture chip copies
            for t,c in (("di",4),("ld a,(0x1F04)",13),("dec a",4),("ld (0x1F04),a",13),("ei",4),("sub #3",7),("cp #25",7),("sbc a,a",4),("ld d,a",4)): s.do(t,c)
        if i==9: # and is there room for more?
            for t,c in (("exx",4),("ld a,e",4),("exx",4),("sub l",4),("cp #210",7),("sbc a,a",4),("and d",4),("ld d,a",4)): s.do(t,c)
        if i==5: s.do("ld a,(0x1F00)",13); s.do("or a",4); s.do("jp nz,start",10)
        s.end()
open('sound.s','w').write("\n".join(O)+"\n")
