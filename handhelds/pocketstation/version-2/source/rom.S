@ A small start program for emulators of the PocketStation, written for this benchmark. It stands in for the console's own
@ one: it starts the first program on the card and knows two of the console's calls (1: whom to call for interrupts, 4: how fast).
    .syntax unified
    .arm
    .text
    ldr pc,=reset
    ldr pc,=stop
    ldr pc,=call
    ldr pc,=stop
    ldr pc,=stop
    nop
    ldr pc,=irq
    ldr pc,=fiq
    .ltorg
stop: b stop
reset:
    msr cpsr_c,#0xD3
    ldr r0,=0x0A00000C      @ no interrupts yet
    mvn r1,#0
    str r1,[r0]
    str r1,[r0,#4]
    ldr r0,=0x0D000000      @ an empty picture
    mov r1,#0x40
    mov r2,#0
    add r3,r0,#0x100
    mov r4,#32
1:  str r2,[r3],#4
    subs r4,r4,#1
    bne 1b
    str r1,[r0]
    mov r0,#0               @ the memory: jumps for interrupts at the start, the rest empty
    adr r1,table
    mov r2,#16
2:  ldr r3,[r1],#4
    str r3,[r0],#4
    subs r2,r2,#1
    bne 2b
    mov r3,#0
3:  str r3,[r0],#4
    cmp r0,#0x800
    bne 3b
    msr cpsr_c,#0xD2        @ a stack for each kind
    mov sp,#0x140
    msr cpsr_c,#0xD1
    mov sp,#0x180
    msr cpsr_c,#0xD3
    mov sp,#0x1F0
    @ the program's blocks (1, and as many as its file has) one after another at 0x02000000
    ldr r5,=0x08002000
    ldrb r4,[r5,#3]
    ldr r0,=0x06000000
    mov r1,#1
    str r1,[r0]
    mov r1,#0
    str r1,[r0,#8]
    add r2,r0,#0x100
    mov r3,#0
    mov r6,#0
4:  sub r1,r3,#1
    cmp r3,#0
    moveq r1,#15
    cmp r3,r4
    movhi r1,#15
    str r1,[r2],#4
    cmp r1,#15
    movne r7,#1
    orrne r6,r6,r7,lsl r3
    add r3,r3,#1
    cmp r3,#16
    bne 4b
    str r6,[r0,#8]
    mov r1,#2
    str r1,[r0]
    ldr r0,[r5,#0x5C]
    msr cpsr_c,#0x1F        @ interrupts may come now
    mov sp,#0x800
    bx r0
table:                      @ goes to address 0
    ldr pc,[pc,#24]
    ldr pc,[pc,#24]
    ldr pc,[pc,#24]
    ldr pc,[pc,#24]
    ldr pc,[pc,#24]
    nop
    ldr pc,[pc,#20]
    ldr pc,[pc,#20]
    .word reset, stop, call, stop, stop, irq, fiq, 0
fiq: subs pc,lr,#4
irq: push {r0-r3,r12,lr}
    mov r0,#0x44
    ldr r0,[r0]
    cmp r0,#0
    adrne lr,1f
    bxne r0
    ldreq r0,=0x0A000010    @ nobody wants it
    mvneq r1,#0
    streq r1,[r0]
1:  pop {r0-r3,r12,lr}
    subs pc,lr,#4
call:                       @ the number is in the Thumb instruction before
    push {r2,r3,lr}
    mrs r2,spsr
    tst r2,#0x20
    ldrhne r3,[lr,#-2]
    ldreq r3,[lr,#-4]
    and r3,r3,#0xFF
    cmp r3,#1
    beq 2f
    cmp r3,#4
    beq 3f
    b 9f
2:  mov r3,#0x40
    ldr r2,[r3,r0,lsl #2]
    str r1,[r3,r0,lsl #2]
    mov r0,r2
    b 9f
3:  ldr r3,=0x0B000000
    ldr r2,[r3]
    str r0,[r3]
4:  ldr r0,[r3]
    tst r0,#0x10
    beq 4b
    and r0,r2,#15
9:  ldmfd sp!,{r2,r3,pc}^
    .ltorg
