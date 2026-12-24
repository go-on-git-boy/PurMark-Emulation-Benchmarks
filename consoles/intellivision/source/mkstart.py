# mkstart.py DIR : own start programs in place of the console's, only for tests: exec.bin and grom.bin. They do what this game needs: start it, pass on the interrupt
import sys
from asm import assemble
import cp1610
T='''
	org $1000
	mvii #$2F1,sp
	b boot
	org $1004
	pshr r0
	gswd r0
	pshr r0
	pshr r1
	pshr r2
	pshr r3
	pshr r4
	pshr r5
	mvi $100,r0
	mvi $101,r1
	swap r1
	addr r1,r0
	mvii #back,r5
	jr r0
back:	pulr r5
	pulr r4
	pulr r3
	pulr r2
	pulr r1
	pulr r0
	rswd r0
	pulr r0
	pulr pc
boot:	mvi $500A,r4
	mvi $500B,r1
	swap r1
	addr r1,r4
	incr r4
@1:	mvi@ r4,r0
	tstr r0
	bneq @1
	jr r4
'''
o,S=assemble(T,cp1610.enc,16); open(sys.argv[1]+"/exec.bin","wb").write(b"".join(o.get(0x1000+i,0).to_bytes(2,"big") for i in range(4096))); open(sys.argv[1]+"/grom.bin","wb").write(bytes(2048))
