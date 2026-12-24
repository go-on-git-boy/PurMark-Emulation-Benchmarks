/* plat.c : screen, clock and sound of the Amiga. The whole program lies in chip memory */
#include "plat.h"
#define C16(a) (*(volatile u16*)(0xDFF000+(a)))
#define C32(a) (*(volatile u32*)(0xDFF000+(a)))
volatile u16 tick; static u8 mem[2*32000+8]; static u8* page_[2]; static u8 cur; void vbl(void); static u16 cop[2][72]; static s8 wave[16],noise[512];
static const u16 RGB[16]={0x000,0xFFF,0xD22,0xFD3,0x45D,0xE92,0x172,0x5B4,0x667,0xBBC,0x852,0x9CF,0x69E,0x35B,0xA4B,0x3CD};
static void list(u8 n,u8 on) { u16* p=cop[n]; s16 k; u32 a=(u32)page_[n];
#define M(r,v) *p++=r; *p++=v;
	M(0x8E,0x4881) M(0x90,0x10C1) M(0x92,0x38) M(0x94,0xD0) M(0x100,0x4200) M(0x102,0) M(0x104,0) M(0x108,120) M(0x10A,120) for (k=0;k<4;++k,a+=40) { M(0xE0+k*4,a>>16) M(0xE2+k*4,a) } for (k=0;k<16;++k) { M(0x180+k*2,on?RGB[k]:0) } M(0xFFFF,0xFFFE) }
void show(void) { u16 t; C32(0x80)=(u32)cop[cur]; t=tick; while (t==tick); cur^=1; scr=(u16*)page_[cur]; }
void blank(void) { u32* p; s16 i,k; for (k=0;k<2;++k) list(k,0); for (k=0;k<2;++k) { p=(u32*)page_[k]; for (i=0;i<8000;++i) *p++=0; } }
void look(u8 k) { (void)k; for (k=0;k<2;++k) list(k,1); }
static const u16 PER[52]={
#include "period.h"
};
static u8 bass;
void voice(u8 n,u8 note,u8 loud) { u16 b=0xA0+n*16; if (note==255) { C16(b+8)=0; if (n==2) { bass=0; C16(0xD8)=0; } return; } C16(b+6)=PER[note>51?51:note]; C16(b+8)=loud*3; }
void drum(u8 a) { (void)bass; C16(0xD8)=a?48:0; }
void tick_(void) { ++tick; music(); }
void pc_main(void) { s16 i; u16 r=1; u32 a=((u32)mem+7)&~7ul; page_[0]=(u8*)a; page_[1]=(u8*)a+32000; draw_init(); for (i=0;i<16;++i) wave[i]=i<8?60:-60; for (i=0;i<512;++i) { r=r*25173+13849; noise[i]=(s8)(r>>8)/2; }
	C16(0x96)=0x7FFF; blank(); for (i=0;i<4;++i) { u16 b=0xA0+i*16; C32(b)=(u32)(i<3?wave:noise); C16(b+4)=i<3?8:256; C16(b+6)=i<3?1000:300; C16(b+8)=0; } C16(0x9E)=0xFF;
	*(volatile u32*)0x6C=(u32)vbl; C32(0x80)=(u32)cop[0]; C16(0x88)=0; C16(0x96)=0x83CF; cur=1; scr=(u16*)page_[1]; C16(0x9C)=0x7FFF; C16(0x9A)=0xC020; __asm__ volatile("move.w #0x2000,%sr"); main_(); }
