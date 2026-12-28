.section .text.start,"ax"
.globl _start
_start: and $-16,%rsp
 call main
1: mov $1000000,%edi
 call sceKernelUsleep
 jmp 1b
.data
.balign 16
.globl procparam,dynroom,dynroom_end,pltgot
procparam: .quad 0x60
 .long 0x4942524f, 3
 .quad 0x04508001
 .fill 9,8,0
pltgot: .quad 0,0,0
.balign 16
dynroom: .fill 1024,1,1
dynroom_end:
