# boot.s : beginning of each of the four parts of the cartridge: the header that the computer looks for, and the copying of the whole program to the memory expansion at 0xA000
	.text
	.byte 0xAA,1,0,0
	.short 0,list,0,0,0,0
list:
	.short 0,go
	.byte 9
	.ascii "BENCHMARK"
	.byte 0
	.balign 2
go:
	limi 0
	lwpi 0x8300
	li r1,copy		# the loader has to stand where nothing is switched away
	li r2,0x8320
1:
	mov *r1+,*r2+
	ci r1,done
	jne 1b
	b @>8320
copy:
	li r3,0x6000
	li r2,0xA000
2:
	clr *r3+		# switch the next part on
	li r1,0x6080
3:
	mov *r1+,*r2+
	ci r2,0xFFFE
	jeq 6f
	ci r1,0x8000
	jne 3b
	jmp 2b
6:
	b @>A000
done:
	.org 0x80
