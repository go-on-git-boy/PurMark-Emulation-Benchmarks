; term68.s : sends the picture to a terminal, only the letters that have changed. Three blocks on top of each other are one letter
	.setcpu 6800
	.export _copy_out
	.export _out_
	.export _ob
	.export _old_
	.export queue
	.export head
	.export tail
	.export qpage
	.code
; the queue: 1024 letters from a page on that four divides. head and tail are the places where the next letter goes in and comes out
queue:	ldaa #>QEND
	anda #0xfc
	staa qpage+1
	staa @head
	staa @tail
	clr head+1
	clr tail+1
	rts
_out_:	ldaa @_ob
outa:	stx @save
	ldx @head
	staa 0,x
	inx
	stx @next
	ldab @next		; round
	andb #3
qpage:	orab #0
	stab @next
	ldx @next
o1:	cpx @tail		; full: wait
	beq o1
	stx @head
	ldx @save
	rts
_copy_out: ldaa #0x1e		; to the corner, then two lines down
	bsr outa
	ldaa #10
	bsr outa
	bsr outa
	ldx #_buf
	stx @src
	ldx #_old_
	stx @dst
	clra
	staa @lines		; lines and places that the terminal still has to go
	staa @col
	ldaa #16
	staa @rows
row:	clr g
grp:	ldx @src		; eight blocks in three lines
	ldaa 0,x
	staa @b0
	ldaa 8,x
	staa @b1
	ldaa 16,x
	staa @b2
	inx
	stx @src
	ldx @dst
	ldab 0,x
	eorb @b0
	stab @d
	ldab 8,x
	eorb @b1
	orab @d
	stab @d
	ldab 16,x
	eorb @b2
	orab @d
	beq same
	ldaa @b0
	staa 0,x
	ldaa @b1
	staa 8,x
	ldaa @b2
	staa 16,x
	stab @d
	ldaa @lines		; down
	beq p2
	ldaa #13
	bsr outa
p1:	ldaa #10
	bsr outa
	dec lines
	bne p1
	clr col
p2:	ldaa @col		; to the right: the picture begins at the first place of eight
	cmpa @g
	bhi p3
	ldaa #9
	jsr outa
	inc col
	bra p2
p3:	clrb			; three bits are one letter
	asl b0
	rolb
	asl b1
	rolb
	asl b2
	rolb
	ldaa #>SHAPE
	addb #<SHAPE
	adca #0
	staa @tp
	stab @tp+1
	ldx @tp
	ldaa 0,x
	jsr outa
	inc at
	asl d
	bne p3
	ldaa @at		; the group is written to its end: the terminal stands at the next one
	clr at
	cmpa #8
	beq p4
	dec col			; not to its end: it still stands in this one, and the next jump goes to the next
p4:	inc col
same:	ldx @dst
	inx
	stx @dst
	inc g
	ldaa @g
	cmpa #8
	beq r0
	jmp grp
r0:	inc lines
	ldaa @src+1
	adda #16
	staa @src+1
	bcc r1
	inc src
r1:	ldaa @dst+1
	adda #16
	staa @dst+1
	bcc r2
	inc dst
r2:	dec rows
	beq r3
	jmp row
r3:	rts
SHAPE:	.byte 0x20,0x5F,0x2D,0x3D,0x27,0x3A,0x22,0x23	; nothing, below, middle, both, above, above and below, upper two, all
	.zp
_ob:	.byte 0
head:	.word 0
tail:	.word 0
next:	.word 0
save:	.word 0
src:	.word 0
dst:	.word 0
tp:	.word 0
lines:	.byte 0
col:	.byte 0
rows:	.byte 0
g:	.byte 0
d:	.byte 0
b0:	.byte 0
b1:	.byte 0
b2:	.byte 0
at:	.byte 0
	.bss
_old_:	.ds 384
QUEUE:	.ds 1023
QEND:	.ds 1025
