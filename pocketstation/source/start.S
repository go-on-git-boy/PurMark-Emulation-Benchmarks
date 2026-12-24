@ the first sector says what the file is, as every PocketStation program has it; then the start
    .syntax unified
    .section .head,"ax"
    .ascii "SC"
    .byte 0x11, 0 @ how many blocks: card.py fills it in
    @ the name in the letters of the memory card's screen
    .byte 0x82,0x61, 0x82,0x64, 0x82,0x6d, 0x82,0x62, 0x82,0x67, 0x82,0x6c, 0x82,0x60, 0x82,0x71, 0x82,0x6a
    .org 0x50
    .hword 0
    .ascii "MCX0"
    .byte 1, 0
    .word 0
    .word go+1
    .hword 0, 0x7FFF, 0x0421, 0,0,0,0,0,0,0,0,0,0,0,0,0
    .org 0x80
    .incbin "icon4.bin"
    .org 0x100
    .hword 1, 16
    .word icon1
icon1:
    .incbin "icon1.bin"
    .org 0x200
    .thumb
    .thumb_func
    .global go
go: @ who shall be called for interrupts, how fast the processor runs; both are calls of the console's start program
    movs r0,#1
    ldr r1,=interrupt+1
    svc 1
    movs r0,#7
    svc 4
    ldr r0,=start+1
    bx r0
    .ltorg
