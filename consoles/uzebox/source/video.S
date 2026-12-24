; the picture and the sound of the Uzebox: the processor makes both itself, 1820 cycles for each of 262 lines.
; 9 lines tell the screen that a new picture begins, then black ones in which the game goes on, then either
; 8 lines with text, 4 black, 208 with the picture (52 rows of 96 points), or a page: 18 rows of text, 12 lines each
#include <avr/io.h>
#define PC _SFR_IO_ADDR(PORTC)
#define PB _SFR_IO_ADDR(PORTB)
#define TF _SFR_IO_ADDR(TIFR1)
#define ROWS 52
#define FIRST 29	/* the black line after which the picture begins */
#define LAST 5		/* black lines below */
	.equ LEFT,170		/* from the end of the line signal to the first point */
	.section .bss
	.global tick, fb, mode, snd, hud, pal
tick:	.space 2
line:	.space 1
mode:	.space 1		; 0: picture with one line of text, 1: page of text
pal:	.space 1		; high part of the place of the colours in the cartridge
snd:	.space 10		; two voices: speed 0 2, loudness 4 5, how far in the wave 6 8
hud:	.space 36
fb:	.space 48*ROWS		; two points a byte
	.section .text
.macro delay n
	.if (\n)>750
	ldi r16,250
774:	dec r16
	brne 774b
	delay (\n)-750
	.else
	.if (\n)>=3
	ldi r16,(\n)/3
771:	dec r16
	brne 771b
	.endif
	.rept (\n)%3
	nop
	.endr
	.endif
.endm
; whatever happened before: from here on the time since the line began is always the same
.macro level base
	lds r16,TCNT1L
	subi r16,\base
	sbrs r16,0
	rjmp .+0
	.rept 2
	sbrs r16,1
	rjmp .+0
	.endr
	.rept 4
	sbrs r16,2
	rjmp .+0
	.endr
.endm
.macro nextline
772:	sbis TF,OCF1A
	rjmp 772b
	sbi TF,OCF1A
	level 2
	delay ENTRY-2
.endm
	.equ ENTRY,18
; the line signal: 136 cycles low, and one step of the sound
.macro hsync
	cbi PB,0
	lds r18,snd+6
	lds r19,snd+7
	lds r20,snd
	lds r21,snd+1
	add r18,r20
	adc r19,r21
	sts snd+6,r18
	sts snd+7,r19
	lds r18,snd+8
	lds r17,snd+9
	lds r20,snd+2
	lds r21,snd+3
	add r18,r20
	adc r17,r21
	sts snd+8,r18
	sts snd+9,r17
	ldi r20,128
	lds r18,snd+4
	lds r21,snd+5
	sbrc r19,7
	neg r18
	sbrc r17,7
	neg r21
	add r20,r18
	add r20,r21
	sts OCR2A,r20		; 45 so far
	delay 136-2-45
	sbi PB,0
.endm
	.global TIMER1_COMPA_vect
TIMER1_COMPA_vect:
	push r16
	in r16,_SFR_IO_ADDR(SREG)
	push r16
	level ENTRY
	push r17
	push r18
	push r19
	push r20
	push r21
	hsync
	lds r16,line
	inc r16
	sts line,r16
	cpi r16,FIRST
	brne 2f
	rjmp active
2:	cpi r16,FIRST+LAST
	brne out
	rjmp vsync
out:	pop r21
	pop r20
	pop r19
	pop r18
	pop r17
	pop r16
	out _SFR_IO_ADDR(SREG),r16
	pop r16
	reti
.macro five			; as long as the five pushes above, so that all lines begin at the same place
	delay 10
.endm
.macro half low,rest
	cbi PB,0
	delay \low-2
	sbi PB,0
	delay \rest
.endm
.macro pulses low
	ldi r18,3
773:	nextline
	five
	half \low,910-\low-2
	half \low,20
	dec r18
	brne 773b
.endm
vsync:	pulses 68
	pulses 774
	pulses 68
	nextline
	five
	hsync
	ldi r16,0
	sts line,r16
	lds r18,tick
	lds r19,tick+1
	subi r18,0xFF
	sbci r19,0xFF
	sts tick,r18
	sts tick+1,r19
	rjmp out
active:	push r0
	push r22
	push r23
	push r24
	push r25
	push r26
	push r27
	push r28
	push r29
	push r30
	push r31
	ldi r22,0xFF
	lds r24,mode
	tst r24
	breq 3f
	ldi r28,lo8(fb)
	ldi r29,hi8(fb)
	ldi r24,18
4:	rcall text
	adiw r28,36
	ldi r25,4
	rcall black
	dec r24
	brne 4b
	rjmp done
3:	ldi r28,lo8(hud)
	ldi r29,hi8(hud)
	rcall text
	ldi r25,4
	rcall black
	ldi r28,lo8(fb)
	ldi r29,hi8(fb)
	ldi r24,ROWS*4
	lds r25,pal
7:	nextline
	five
	hsync
	delay LEFT-8
	movw r26,r28		; 1
	mov r31,r25		; 1
	ldi r23,48		; 1
	ld r30,X+		; 2
	lpm r20,Z		; 3
8:	out PC,r20
	inc r31
	delay 9
	nop
	lpm r21,Z
	out PC,r21		; 15 after the first
	dec r31
	ld r30,X+
	lpm r20,Z
	delay 5
	dec r23
	brne 8b			; 30 for both
	out PC,r23
	dec r24
	mov r23,r24
	andi r23,3
	brne 9f
	adiw r28,48
9:	tst r24
	breq 1f
	rjmp 7b
1:
	ldi r25,1
	rcall black
done:	pop r31
	pop r30
	pop r29
	pop r28
	pop r27
	pop r26
	pop r25
	pop r24
	pop r23
	pop r22
	pop r0
	rjmp out
black:	nextline
	five
	hsync
	dec r25
	breq 1f
	rjmp black
1:	ret
; 8 lines with the 36 signs at r28
text:	ldi r19,0
	mov r0,r19
5:	nextline
	five
	hsync
	delay LEFT-11
	movw r26,r28		; 1
	ldi r31,hi8(font)	; 1
	add r31,r0		; 1
	ldi r23,36		; 1
	ldi r21,0		; 1
	ld r30,X+		; 2
	lpm r20,Z		; 3
	nop
6:	.irp b,4,3,2,1,0
	sbrc r20,\b
	out PC,r22
	sbrs r20,\b
	out PC,r21
	nop
	nop
	.endr
	out PC,r21
	ld r30,X+
	lpm r20,Z
	nop
	dec r23
	brne 6b			; 40 a sign
	inc r0
	sbrs r0,3
	rjmp 5b
	ret
