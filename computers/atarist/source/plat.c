/* plat.c : screen, clock and sound of the Atari ST */
#include "plat.h"
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
volatile u16 tick; static u8 mem[2*32000+256]; static u8* page_[2]; static u8 cur; void vbl(void);
static const u16 RGB[16]={0x000,0x777,0x611,0x761,0x236,0x741,0x031,0x252,0x333,0x555,0x421,0x467,0x347,0x235,0x525,0x266};
static void ay(u8 r,u8 v) { R8(0xFF8800)=r; R8(0xFF8802)=v; }
static void colours(u8 on) { s16 i; for (i=0;i<16;++i) R16(0xFF8240+i*2)=on?RGB[i]:0; }
void show(void) { u32 a=(u32)page_[cur]; u16 t; R8(0xFF8201)=a>>16; R8(0xFF8203)=a>>8; t=tick; while (t==tick); cur^=1; scr=(u16*)page_[cur]; }
void blank(void) { u32* p; s16 i,k; colours(0); for (k=0;k<2;++k) { p=(u32*)page_[k]; for (i=0;i<8000;++i) *p++=0; } }
void look(u8 k) { (void)k; colours(1); }
static const u16 PER[52]={
#include "period.h"
};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { ay(8+n,0); return; } p=PER[note>51?51:note]; ay(n*2,p); ay(n*2+1,p>>8); ay(8+n,loud); }
void drum(u8 a) { if (a) { ay(6,12); ay(7,0xDC); ay(10,14); } else ay(7,0xF8); }
void tick_(void) { ++tick; music(); }
void pc_main(void) { u32 a=((u32)mem+255)&~255ul; page_[0]=(u8*)a; page_[1]=(u8*)a+32000; draw_init(); 
	R8(0xFFFA07)=0; R8(0xFFFA09)=0; R8(0xFFFA13)=0; R8(0xFFFA15)=0; *(volatile u32*)0x70=(u32)vbl; R8(0xFF8260)=0; R8(0xFF820A)=2; ay(7,0xF8); cur=0; scr=(u16*)page_[0]; blank(); R8(0xFF8201)=a>>16; R8(0xFF8203)=a>>8; __asm__ volatile("move.w #0x2300,%sr"); main_(); }
