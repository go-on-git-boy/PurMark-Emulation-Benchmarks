/* sound7.c : the small processor's program. The music lies ready in the console's own 4 bit form, one piece for the title and one for each scene, left and right: two sound channels play it by themselves.
   This processor only has to start them. It never sleeps and uses no interrupt (one emulator crashes when it wakes up): it watches which line of the picture is being drawn, and the large one never waits for it. */
#include "regs.h"
__asm__(".section .start,\"ax\"\n.arm\n.global _start\n_start: mov r0,#0x4000000\nstr r0,[r0,#0x208]\nmsr cpsr_c,#0xDF\nldr sp,=0x380FE00\nldr r0,=main\nbx r0\n.pool\n.text\n");
#define CNT(v) R32(0x4000400+(v)*16)
#define SAD(v) R32(0x4000404+(v)*16)
#define TMR(v) R16(0x4000408+(v)*16)
#define PNT(v) R16(0x400040A+(v)*16)
#define LEN(v) R32(0x400040C+(v)*16)
int main(void) { Shared* s=SHARED; R16(0x4000304)=1; R16(0x4000504)=0x200; R16(0x4000500)=0x807F; for (int i=0;i<16;i++) CNT(i)=0; u32 last=0;
	for (;;) { while (R16(0x4000006)>=192) ; while (R16(0x4000006)<192) ; u32 n=s->order; if (n==last||n>>8!=ORDERS) continue; last=n; n&=7; CNT(0)=0; CNT(1)=0; if (n>=5) continue; /* 5: silence */
		for (int v=0;v<2;v++) { SAD(v)=s->at[n][v]; TMR(v)=(u16)-(16756991/s->rate); PNT(v)=1; LEN(v)=s->words[n][v]-1; } for (int v=0;v<2;v++) CNT(v)=(u32)LOUD|(v?127u:0u)<<16|2u<<27|2u<<29|1u<<31; } }
