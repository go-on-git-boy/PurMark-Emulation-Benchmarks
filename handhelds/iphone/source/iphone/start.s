@ start.s : where the system starts the program, and the divisions that the processor doesn't have
    .text
    .syntax unified
    .globl start
    .p2align 2
start:
    ldr r0, [sp]
    add r1, sp, #4
    mov r7, #0
    bic sp, sp, #7
    bl _main
    bl _exit
    .private_extern dyld_stub_binding_helper
    .globl dyld_stub_binding_helper
dyld_stub_binding_helper: @ never used, all names are looked up at the start
    b dyld_stub_binding_helper
