
;;; vb: has the television begun a new picture? counts it and moves the tune on
vb:	sknitf2
	jmp vb1
	ret
vb1:	inrw tick
	nop
	jmp music
vb1_:	sknitf2		; waits for the next picture
	jmp vb1
	jmp vb1_
;;; where: hl a path. Its place at this moment (gx, gy, drawing fr_) and at the next (hx, hy)
where:	ldaw at
	add a,l
	mov l,a
	mov a,h
	aci a,0
	mov h,a
	ldax hl+
	mov b,a
	ani a,254
	staw gx
	mov a,b
	ani a,1
	staw fr_
	ldax hl+
	mov b,a
	ani a,254
	staw gy
	mov a,b
	ani a,1
	sll a
	addw fr_
	staw fr_
	ldax hl+
	ani a,254
	staw hx
	ldax hl+
	ani a,254
	staw hy
	ret
;;; put: a figure at gx, gy (gx 0: not there): hl its shapes (x, y, colour, number), de the place in the list, c how many less 1
put:	eqiw gx,0
	jmp put1
put0:	mvi a,0
	stax de+
	stax de+
	inx de
	inx de
	dcr c
	jmp put0
	ret
put1:	ldax hl+
	addw gx
	skncy
	jmp put8
	lti a,228
	jmp put8
	staw r0
	ldax hl+
	addw gy
	skncy
	jmp put9
	stax de+
put2:	ldax hl+
	stax de+
	ldaw r0
	stax de+
	ldax hl+
	stax de+
	dcr c
	jmp put1
	ret
put8:	inx hl
put9:	mvi a,0
	stax de+
	jmp put2
;;; chain: the chain of cats sways: every shape by the number of its height
;;; swap: another pose of the chain: its shapes, its list, its table
swap:	lxi hl,CHAINS
	lxi de,CHAINP*32+0x2000
	mvi b,6
swap1:	mvi c,255
	block
	dcr b
	jmp swap1
	mvi c,127
	block
	lxi hl,CHAINL
	lxi de,CHAIN0*4+0x3200
	mvi c,CHAINN*4-1
	block
	lxi hl,CHAINT1
	shld cht
	ret
chain:	lhld cht
	lxi de,CHAIN0*4+0x3202
	mvi a,CHAINN
	staw r0
	mvi b,0xFF
chain1:	ldax hl+
	mov c,a
	ldax bc
	addx hl+
	stax de
	inx de
	inx de
	inx de
	inx de
	dcrw r0
	eqiw r0,0
	jmp chain1
	ret
;;; spot: shape n to x, y
spot:	ldaw spot_n
	call slot0
	ldaw spot_y
	lti a,232
	mvi a,0
	gti a,24
	mvi a,0
	stax hl+
	inx hl
	ldaw spot_x
	stax hl
	ret
slot0:	mov b,a
	sll a
	sll a
	mov l,a
	mvi h,0x32
	mov a,b
	offi a,64
	mvi h,0x33
	ret
patch:	ldaw patch_n
	call slot0
	ldaw patch_y
	stax hl+
	inx hl
	ldaw patch_x
	stax hl+
	ldaw patch_t
	stax hl
	ret
;;; poke2: the bar gets one piece longer
poke2:	ldaw poke2_n
	call slot0
	inx hl
	mvi a,12
	stax hl
	ret
;;; row: row r of the crowd, every second head up when b
row:	ldaw row_r
	mov c,a
	sll a
	add a,c
	sll a
	sll a
	add a,c		; 13 times r
	adi a,HEAD0
	call slot0
	ldaw row_r
	sll a
	sll a
	sll a
	sll a
	adi a,184
	mov b,a
	ldaw row_b
	sll a
	staw r0
	sll a
	staw r0
	mvi c,12
row1:	mov a,c
	ani a,1
	addw row_b
	ani a,1
	eqi a,0
	mvi a,4
	mov d,a
	mov a,b
	sub a,d
	stax hl+
	inx hl
	inx hl
	inx hl
	dcr c
	jmp row1
	ret
flames:	ldaw flames_k
	eqi a,0
	jmp flam1
	mvi a,12
	jmp flam2
flam1:	mvi a,9
flam2:	nop
FLAMELIST
	ret
poke:	ldaw hi_
	mov h,a
	ldaw lo_
	mov l,a
	ldaw t
	stax hl
	ret
;;; clear: a dark screen without shapes
clear:	mvi a,0
	mov 0x3600,a
	mvi a,0x03
	mov 0x3400,a
	lxi hl,0x3020
	mvi b,1
clear1:	mvi a,0x11
	stax hl+
	mov a,l
	eqi a,0
	jmp clear1
	dcr b
	jmp clear1
	lxi hl,0x3200
	mvi b,1
clear2:	mvi a,0
	stax hl+
	mov a,l
	eqi a,0
	jmp clear2
	dcr b
	jmp clear2
	jmp vb
;;; load: hl the list of a scene: shapes, how many, list, how many fours, squares. The chip shows them when all is there
load:	call next
	lxi de,0x2000
load1:	mvi c,31
	block
	dcrw r2
	eqiw r2,0
	jmp load1
	pop hl
	call next
	lxi de,0x3200
load2:	mvi c,15
	block
	dcrw r2
	eqiw r2,0
	jmp load2
	pop hl
	call next
	lxi de,0x3023
	mviw r2,15
load3:	mvi c,24
	block
	inx de
	inx de
	inx de
	inx de
	inx de
	inx de
	inx de
	dcrw r2
	eqiw r2,0
	jmp load3
	pop hl
show:	lxi hl,0x3400
	mvi a,0x13
	stax hl+
	mvi a,0
	stax hl+
	stax hl+
	mvi a,0xF0
	stax hl+
	jmp vb
;;; next: hl a place in the list of a scene: a word and a number (r2). hl becomes the word, the place after them waits on the stack
next:	pop bc
	mov a,c
	staw ld0
	mov a,b
	staw ld1
	ldax hl+
	mov c,a
	ldax hl+
	mov b,a
	ldax hl+
	staw r2
	inx hl
	push hl
	mov a,c
	mov l,a
	mov a,b
	mov h,a
	ldaw ld0
	mov c,a
	ldaw ld1
	mov b,a
	push bc
	ret
;;; page: an empty page: 120 shapes that together hold ten lines of 24 letters twice, black between red edges
page:	lxi hl,0x2000
page1:	mvi a,0
page2:	stax hl+
	stax hl+
	stax hl+
	stax hl+
	mov a,l
	eqi a,0
	jmp page1
	mov a,h
	eqi a,0x30
	jmp page1
	lxi hl,0x3020
	mvi a,0x88
	mvi c,31
page3:	stax hl+
	dcr c
	jmp page3
	lxi hl,0x31E0
	mvi c,31
page4:	stax hl+
	dcr c
	jmp page4
	lxi hl,0x3200
	mviw r0,0	; line
	mviw r1,0	; number of the shape
page5:	mviw r2,0
page6:	ldaw r0
	lxi de,ROWY
	add a,e
	mov e,a
	ldax de
	stax hl+
	ldaw r0
	lxi de,ROWC
	add a,e
	mov e,a
	ldax de
	stax hl+
	ldaw r2
	sll a
	sll a
	sll a
	sll a
	adi a,32
	stax hl+
	ldaw r1
	stax hl+
	inrw r1
	nop
	inrw r2
	nop
	eqiw r2,12
	jmp page6
	inrw r0
	nop
	eqiw r0,10
	jmp page5
	jmp show
;;; divide: 600 times the steps by the pictures of the television: three figures
divide:	mviw q0,0
	mviw q1,0
	mviw q2,0
	lxi hl,NUM
	ldax hl+
	staw r0
	ldax hl+
	staw r1
	ldax hl+
	staw r2
div1:	ldaw r0
	subw total_l
	staw r0
	ldaw r1
	sbbw total_h
	staw r1
	ldaw r2
	sbi a,0
	staw r2
	oni a,128
	jmp div2
	ret
div2:	inrw q2
	nop
	eqiw q2,10
	jmp div1
	mviw q2,0
	inrw q1
	nop
	eqiw q1,10
	jmp div1
	mviw q1,0
	inrw q0
	nop
	jmp div1
;;; music: a note every 20 pictures: first a drum, then the note and its fifth in turn. The sound chip takes its orders byte after byte
music:	eqiw song,0
	jmp mus1
	ret
mus1:	inrw beat
	nop
	eqiw beat,20
	jmp mus2
	mviw beat,0
	inrw nstep
	nop
	mvi a,1
	mov 0x3600,a
	call pause
	mvi a,0x20
	mov 0x3600,a
	call pause
	mvi a,40
	oniw nstep,1
	jmp mus3
	mvi a,3
mus3:	mov 0x3600,a
	call pause
	mvi a,DRUMV
	mov 0x3600,a
	mviw r3,6
mus4:	call pause
	mvi a,0
	mov 0x3600,a
	dcrw r3
	eqiw r3,0
	jmp mus4
	ret
mus2:	ldaw beat
	eqi a,2
	jmp mus5
	jmp musa
mus5:	eqi a,5
	jmp mus6
	jmp musb
mus6:	eqi a,8
	jmp mus7
	jmp musa
mus7:	eqi a,11
	jmp mus8
	jmp musb
mus8:	eqi a,14
	jmp mus9
	jmp musa
mus9:	eqi a,17
	ret
musb:	lxi hl,NOTE5
	jmp musc
musa:	lxi hl,NOTES
musc:	ldaw nstep
	ani a,31
	add a,l
	mov l,a
	mvi a,2
	mov 0x3600,a
	call pause
	mvi a,0xC0
	mov 0x3600,a
	call pause
	ldax hl
	mov 0x3600,a
	call pause
	mvi a,TONEV
	mov 0x3600,a
	ret
pause:	mvi a,40
paus1:	dcr a
	jmp paus1
	ret
