# start.s : the cartridge's first word and the ways to the picture and the sound chip, Tomy Tutor. The computer's menu jumps to 8002
	.section .start,"ax"
	.byte 0x55,0x55
	limi 0
	lwpi 0xF000
	li r10,0xF0FC
	li r1,0xF020
1:
	clr *r1+
	ci r1,0xF0FC
	jne 1b
	li r1,setup_
	li r2,16
2:
	movb *r1+,@>E002
	jmp 5f
5:
	dec r2
	jne 2b
	bl @main
4:
	jmp 4b
setup_:	.byte 2,0x80,0x82,0x81,6,0x82,0xFF,0x83,3,0x84,0x36,0x85,7,0x86,1,0x87
	.text
	.global setw,setr,vreg,vcopy,vfill,vget,out,note,vstat
setw:
	ori r1,0x4000
setr:
vreg:
	swpb r1			# low byte first
	movb r1,@>E002
	swpb r1
	movb r1,@>E002
	jmp 1f
1:
	b *r11
# the picture chip needs up to 8 millionths of a second a byte: 22 steps of the processor each time round
vcopy:
	movb *r1+,@>E000
	jmp 1f
1:
	dec r2
	jne vcopy
	b *r11
vfill:
	swpb r1
2:
	movb r1,@>E000
	jmp 1f
1:
	jmp 1f
1:
	dec r2
	jne 2b
	b *r11
vget:
	jmp 1f
1:
	movb @>E000,*r1+
	dec r2
	jne vget
	b *r11
out:
	swpb r1
	movb r1,@>E000
	b *r11
note:
	swpb r1
	movb r1,@>E200
	b *r11
vstat:
	clr r1
	movb @>E002,r1
	swpb r1
	b *r11
