# start.s : where the program begins, and the way into a function of the system
.section .start,"ax"
.globl begin
begin: lis 2,.TOC.@ha
 addi 2,2,.TOC.@l
 li 0,0
 stdu 1,-128(1)
 bl .cmain
 nop
 li 11,3
 li 3,0
 sc
.section .text
.globl sys_in
sys_in: mflr 0
 std 0,16(1)
 std 2,40(1)
 stdu 1,-128(1)
 lwz 0,0(12)
 lwz 2,4(12)
 mtctr 0
 bctrl
 addi 1,1,128
 ld 2,40(1)
 ld 0,16(1)
 mtlr 0
 blr
.section .entry,"a"
.globl entry
.balign 8
entry: .long begin,0
# The sound part of the RPCS3 emulator asks the system's own library where memory for everybody lies. When that library is not there, nobody answers;
# then this function of ours does: it asks the kernel for such a place (call 330). Where the real library is there, it is used and this one is not
.section .text
area_code: mr 6,4
 lis 3,0x1000
 li 4,0x20f
 lis 5,0x1000
 li 11,330
 sc
 blr
.section .rodata
area_name: .asciz "sysPrxForUser"
.balign 4
area_fn: .long area_code,0
area_nid: .long 0xB5D5F64E
area_at: .long area_fn
.section .ents,"a"
.balign 4
 .byte 0x1C,0
 .short 1,1,1,0,0
 .long 0,area_name,area_nid,area_at
.section .param1,"a"
.balign 8
 .long 0x24,0x13bcc5f6,0x00330000,0x00360001,1001,0x100000,0x100000,0,0
.section .param2,"a"
.balign 8
 .long 0x40,0x1b434cec,4,0,ents,ents_end,stubs_begin,stubs_end,0,0,0,0,0,0,0,0
