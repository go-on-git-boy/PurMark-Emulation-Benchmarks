.section .start,"ax"
.globl begin
begin: ila $1,0x3ffd0
 il $0,0
 stqd $0,0($1)
 br start
