.section .text.start,"ax"
.globl _start
_start: and $-16,%rsp
 call main
1: mov $1000000,%edi
 call sceKernelUsleep
 jmp 1b
.data
.balign 16
.globl procparam,pltgot
procparam: .quad 0x60
 .long 0x4942524f, 5
 .long 0x08050001, 0x02000009
 .fill 8,8,0
 .quad 1
pltgot: .quad 0,0,0
