/* sound7.c : the small processor's program: takes the notes that the large one leaves in shared memory and gives them to the sound channels */
#include "regs.h"
__asm__(".section .start,\"ax\"\n.arm\n.global _start\n_start: mov r0,#0x4000000\nstr r0,[r0,#0x208]\nmsr cpsr_c,#0xDF\nldr sp,=0x380FE00\nldr r0,=main\nbx r0\n.pool\n.text\n");
#define CNT(v) R32(0x4000400+(v)*16)
#define SAD(v) R32(0x4000404+(v)*16)
#define TMR(v) R16(0x4000408+(v)*16)
#define PNT(v) R16(0x400040A+(v)*16)
#define LEN(v) R32(0x400040C+(v)*16)
int main(void) {
	Shared* s=SHARED; R16(0x4000304)=1; R16(0x4000504)=0x200; R16(0x4000500)=0x807F; for (int i=0;i<16;i++) CNT(i)=0; u32 used=0;
	/* the interrupt of the picture's end wakes this processor; nobody answers it, the flag is taken back by hand */
	R16(0x4000004)=8; R32(0x4000210)=1; s->awake=0x37;
	for (;;) { __asm__ volatile("swi 6":::"r0","r1","r2","r3","memory"); R32(0x4000214)=1;
		while (s->awake==0x38&&s->read!=s->write) { u32 r=s->read&63,v=s->ev[r].voice&15,w=s->ev[r].wave&15,loud=s->ev[r].loud,side=s->ev[r].side; u32 c=loud|side<<16;
			if (!loud) { CNT(v)=0; used&=~(1u<<v); } else if (w<3&&(used>>v&1)&&(CNT(v)>>31)) { TMR(v)=(u16)-s->ev[r].timer; CNT(v)=c|1u<<27|0u<<29|1u<<31; }
			else { CNT(v)=0; SAD(v)=s->wave[w]; TMR(v)=(u16)-s->ev[r].timer; PNT(v)=0; LEN(v)=s->len[w]/4; CNT(v)=c|(w<3?1u:2u)<<27|1u<<31; if (w<3) used|=1u<<v; else used&=~(1u<<v); }
			s->read=s->read+1; } } }
