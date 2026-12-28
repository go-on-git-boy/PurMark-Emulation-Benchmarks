; boot.s : a start program of our own for emulators, for those who don't own the console's. It opens the cartridge and
; jumps into our game; other games don't start with it
.setcpu "6502"
.code
        sei
        cld
        ldx #$ff
        txs
        ldy #0
l1:     lda word,y              ; the lock in a cartridge wants this word, eight bits and one more each
        ldx #9
l2:     pha
        and #$80
        beq l3
        lda #4
l3:     sta $6000
        pla
        asl a
        dex
        bne l2
        iny
        cpy #15
        bne l1
        ldx #8
l4:     lda $6000
        dex
        bne l4
        jmp $6000
word:   .byte "BIT CORPORATION"
none:   rti
.segment "VECTORS"
        .word none, $f000, $6003
