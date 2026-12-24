/* the sound of the Viper board: after every beat the half of the queue that has gone out is mixed anew. Whole numbers only, it runs in the interrupt */
#include "g.h"
volatile u32 beats,at[2]; volatile int playing,hit[2]; static const s16 *tune,*boom; static int length,blast; static u32 pos;
static inline void out32(u32 a,u32 v) { __asm__ volatile("stwbrx %0,0,%1; eieio"::"r"(v),"r"(a):"memory"); }
#define B(a) (*(volatile u8*)(a))
void sound_open(void) { out32(0x80041030,0); B(0x800410E0)=0xFF; out32(0x80050260,8<<16|3); B(0x80050270)=0; B(0x80060080)=0; B(0xFFE10000)=0x60; }
void sound_tune(const s16* t,int n,const s16* b,int m) { tune=t; length=n; boom=b; blast=m; pos=0; }
void beat(void) { int i,k; s32* o=(s32*)(beats&1?0xFFF000:0xFFF800); if (B(0x800600A0)!=3) return; ++beats;
	for (i=0;i<128;++i) { s32 l=0,r=0; if (playing) { l=tune[pos]*3/4; r=tune[pos+1]*3/4; pos+=2; if (pos>=(u32)length) pos=0; for (k=0;k<2;++k) if (hit[k]) { if (at[k]>=(u32)blast) hit[k]=0; else { s32 v=boom[at[k]]*hit[k]>>8; l+=v; r+=v; at[k]+=2; } } l=l>32767?32767:l<-32768?-32768:l; r=r>32767?32767:r<-32768?-32768:r; } o[0]=o[2]=l<<16; o[1]=o[3]=r<<16; o+=4; }
	B(0x800600B0)=0; }
