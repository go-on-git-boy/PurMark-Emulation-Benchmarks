; Memotech MTX: a program in memory from 0x4000 on
DATA=0x01
CTRL=0x02
STAT=0x02
RAM=0xC000
STACK=0xF000
MAZE=0x4100
	.area _HEADER (ABS)
	.org 0x4000
	di
	xor a,a
	out (0x00),a
	jp go
