; start.s: the start of the TI-83 Plus: memory, clock, then the game
    .module start
    .globl _main, _tick, l__INITIALIZER, s__INITIALIZER, s__INITIALIZED
    .area _HEADER (ABS)
    .org 0
    di
    jp go
    .org 0x38           ; the clock: 256 times a second, every eighth counts
    push af
    push hl
    in a,(4)
    xor a
    out (3),a
    ld a,#2
    out (3),a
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
    .org 0x66
    retn
    .org 0x100
go: im 1
    ld a,#0
    out (4),a
    ld a,#1
    out (6),a           ; the second 16 KB of the start file
    ld a,#0x41
    out (7),a           ; memory at 8000
    ld sp,#0
    jp 0x4000           ; leaves the state after switching on
back:
    ld hl,#0x8000       ; everything starts as nothing
    ld de,#0x8001
    ld bc,#0x6FFF
    ld (hl),#0
    ldir
    ld a,#2
    out (3),a
    ei
    call _main
2$: halt
    jr 2$
    .org 0x4000
    jp back
    .area _DATA
part8: .ds 1
_tick:: .ds 1
