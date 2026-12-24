; Tatung Einstein: a .COM program for its DOS, from 0x0100 on
DATA=0x08
CTRL=0x09
STAT=0x09
RAM=0xC000
STACK=0xF000
MAZE=0x0200
	.area _HEADER (ABS)
	.org 0x0100
	di
	jp go
