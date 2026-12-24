; boot.s : the first sector of the disk. The computer reads it to F000 and starts it at F010. It reads the game from track 1 on to address 0
	.module boot
	.area _HEADER (ABS)
	.org 0xf000
	.db 0,0,40,9,2,1,3,2,0x2a,0x52,0,0,0,0,0,0	; one side, 40 tracks, 9 sectors of 512, one track for the system; the last one makes the sum right
	di
	ld sp,#0xf000
	ld a,#0x80		; the first 64 KB, for reading and writing
	out (0xf0),a
	inc a
	out (0xf1),a
	inc a
	out (0xf2),a
	inc a
	out (0xf3),a
	ld a,#4			; the disk controller does not interrupt
	out (0xf8),a
	ld a,#9			; motor
	out (0xf8),a
	ld hl,#0
	ld c,#1
0$:	call track
	inc c
	ld a,c
	cp #TRACKS+1
	jr nz,0$
	ld a,#10
	out (0xf8),a
	jp 0
LAST=9
	.include "disk.inc"
