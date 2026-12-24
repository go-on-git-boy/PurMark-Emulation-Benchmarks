; start85.s: the TI-85: the snapshot starts here. Everything lies in the memory, nothing of the calculator's own programs is used
    .module start
    .globl _main, _tick
    .area _CODE
go: di
    ld sp,#0xF600
    ld a,#0x3C
    out (0),a           ; the display shows FC00
    ld a,#0x10
    out (2),a           ; contrast
    ld hl,#0xF600       ; a table for interrupts: always F7F7
    ld de,#0xF601
    ld bc,#0x0100
    ld (hl),#0xF7
    ldir
    ld a,#0xC3
    ld (0xF7F7),a
    ld hl,#clock
    ld (0xF7F8),hl
    ld a,#0xF6
    ld i,a
    im 2
    ld a,#0x0B
    out (3),a
    ei
    call _main
2$: halt
    jr 2$
clock:                  ; 256 times a second, every eighth counts
    push af
    push hl
    in a,(3)
    ld hl,#part8
    inc (hl)
    ld a,(hl)
    and #7
    jr nz,1$
    ld hl,#_tick
    inc (hl)
    jr nz,1$
    dec (hl)            ; stays at 255
1$: pop hl
    pop af
    ei
    ret
    .area _DATA
part8: .ds 1
_tick:: .ds 1
