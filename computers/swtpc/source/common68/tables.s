; tables.s : first in the program, at a page: the jump to the beginning, then the small tables of draw68.s
	.export BITS
	.export LEFTS
	.export RIGHTS
	.export PATS
	.export CELLS
	.code
	jmp start
	.byte 0,0,0,0,0
BITS:	.byte 128,64,32,16,8,4,2,1
LEFTS:	.byte 255,127,63,31,15,7,3,1
RIGHTS:	.byte 128,192,224,240,248,252,254,255
PATS:	.byte 0,0xaa,0x55,255
	.byte 0,0,0,0
CELLS:	.byte 1,0,0,0,1,0,0,0
	.byte 0,0,0,0,0,0,1,0
	.byte 0,0,1,0,0,0,0,0
	.byte 1,0,0,0,1,1,0,0
	.byte 0,0,0,0,0,0,0,0
	.byte 0,1,1,0,0,0,1,0
	.byte 0,0,0,0,1,0,0,0
	.byte 0,1,0,0,0,0,0,0
