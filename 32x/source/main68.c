/* main68.c : the part of the Mega Drive: the picture behind and the sound. The SH2s say what to show through the shared registers:
   0 scene (1..5, 5 is an empty page), 2 across, 4 down, 6 music, 8 a noise */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32; typedef short s16;
#define DATA 0x890000
#include "back.h"
#define REG(n) (*(volatile u16*)(0xA15120+(n)))
#define CTRL (*(volatile u16*)0xC00004)
#define CTRLL (*(volatile u32*)0xC00004)
#define VDP (*(volatile u16*)0xC00000)
volatile u16 tick; static u16 shown,noise; void copyw(const void*,u32);
static void at(u16 a) { CTRLL=0x40000000UL|(u32)(a&0x3FFF)<<16|a>>14; }
static void z80(u16 to,u8 v) { *(volatile u16*)0xA11100=0x100; while (*(volatile u16*)0xA11100&0x100); *(volatile u8*)(0xA00000+to)=v; *(volatile u16*)0xA11100=0; }
void each_picture(void) { (void)CTRL; if (shown) { at(0xFC00); VDP=0; VDP=-REG(2); CTRLL=0x40000010; VDP=0; VDP=REG(4); } }
static void sound_on(void) { *(volatile u16*)0xA11100=0x100; *(volatile u16*)0xA11200=0x100; while (*(volatile u16*)0xA11100&0x100); volatile u8* o=(u8*)0xA00000; const u8* p=(const u8*)DATA; for (u16 i=0;i<Z80_n;i++) *o++=*p++; o=(u8*)0xA01F00; *o++=0; *o=0; *(volatile u16*)0xA11200=0; for (volatile int i=0;i<40;++i); *(volatile u16*)0xA11100=0; *(volatile u16*)0xA11200=0x100; }
static void back(u16 k) { static const struct { u32 t,m,p; u16 n; } B[4]={{BACK0_T,BACK0_M,BACK0_P,BACK0_n},{BACK1_T,BACK1_M,BACK1_P,BACK1_n},{BACK2_T,BACK2_M,BACK2_P,BACK2_n},{BACK3_T,BACK3_M,BACK3_P,BACK3_n}};
	__asm__ volatile("move.w #0x2700,%sr"); shown=0; CTRL=0x8134; if (k<4) { CTRLL=0xC0000000; copyw((void*)B[k].p,64); at(32); copyw((void*)B[k].t,(u32)B[k].n*16); at(0xE000); copyw((void*)B[k].m,2048); shown=1; } else { CTRLL=0xC0000000; for (u16 i=0;i<64;i++) VDP=0; at(0xE000); for (u16 i=0;i<2048;i++) VDP=0; } CTRL=0x8174; __asm__ volatile("move.w #0x2000,%sr"); }
int main(void) {
	static const u8 set[19]={0x04,0x34,0x30,0x30,0x07,0x7C,0,0,0,0,0xFF,0,0x81,0x3F,0,2,1,0,0}; for (u16 i=0;i<19;i++) CTRL=0x8000|i<<8|set[i]; at(0); for (u32 i=0;i<32768;i++) VDP=0; CTRLL=0x40000010; for (u16 i=0;i<40;i++) VDP=0;
	sound_on(); while (*(volatile u32*)0xA15120!=0x4D5F4F4B); while (*(volatile u32*)0xA15124!=0x535F4F4B); *(volatile u16*)0xA15100|=0x8000; for (u16 i=0;i<16;i+=2) REG(i)=0; /* now they may start */
	__asm__ volatile("move.w #0x2000,%sr"); u16 is=0,music=0;
	for (;;) { u16 k=REG(0); if (k!=is&&k==REG(0)) { is=k; if (k) back(k-1); REG(10)=k; } k=REG(6); if (k!=music) { music=k; z80(0x1F00,k); } k=REG(8); if (k!=noise) { noise=k; if (k) z80(0x1F01,k&15); } } }
