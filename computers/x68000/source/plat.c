/* plat.c : screen, clock and sound of the Sharp X68000, without calls to its system */
#include "plat.h"
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
#define TOP 16
volatile u16 tick; void vbl(void); static u8 cur;
static const u8 RGB[16][3]={{0,0,0},{255,255,255},{210,40,40},{250,220,60},{60,90,220},{240,150,40},{20,120,40},{80,190,70},{110,110,120},{180,180,190},{130,80,40},{150,200,250},{100,150,235},{60,90,190},{170,70,190},{60,200,220}};
static void palette(u8 on) { s16 i,k; for (i=0;i<256;++i) { u16 c[3]; for (k=0;k<3;++k) c[k]=on?(RGB[i>>4][k]+RGB[i&15][k])>>4:0; R16(0xE82000+i*2)=c[1]<<11|c[0]<<6|c[2]<<1; } }
void show(void) { s16 k; u16 t=tick; while (t==tick); for (k=0;k<4;++k) { R16(0xE80018+k*4)=0; R16(0xE8001A+k*4)=cur?256:0; } cur^=1; scr=(u16*)0xC00000+(cur?256*512:0)+TOP*512; }
void blank(void) { u32* p=(u32*)0xC00000; u16 i; palette(0); for (i=0;i<32768;++i) { *p++=0; *p++=0; } for (i=0;i<32768;++i) { *p++=0; *p++=0; } }
void look(u8 k) { (void)k; palette(1); }
static void opm(u8 r,u8 v) { while (R8(0xE90003)&128); R8(0xE90001)=r; __asm__ volatile("nop; nop; nop"); while (R8(0xE90003)&128); R8(0xE90003)=v; __asm__ volatile("nop; nop; nop"); }
static const u8 KC[12]={0,1,2,4,5,6,8,9,10,12,13,14};
void voice(u8 n,u8 note,u8 loud) { static u8 was[3]={255,255,255}; if (note==255) { opm(8,n); was[n]=255; return; } opm(0x78+n,(15-loud)*2+(n?10:6)); if (was[n]==note) return; was[n]=note; opm(8,n); opm(0x28+n,(note/12+(n==2?1:2))<<4|KC[note%12]); opm(8,0x78|n); }
void drum(u8 a) { opm(8,7); if (a) opm(8,0x78|7); }
/* four operators in the order M1 M2 C1 C2; way 4: two pairs */
static void sound(void) { u16 i; s16 v,o; opm(1,2); opm(1,0); for (i=8;i<0x100;++i) opm(i,i>=0x60&&i<0x80?127:0); for (i=0;i<8;++i) opm(8,i); for (v=0;v<8;++v) { opm(0x20+v,0xC0|(v==7?7:(3<<3)|0)); for (o=0;o<4;++o) { u8 a=v+o*8; opm(0x40+a,o==0?2:1); opm(0x60+a,o==0?30:o==1?40:o==2?36:127); opm(0x80+a,0x1F); opm(0xA0+a,v==7?18:o==3?7:10); opm(0xC0+a,0); opm(0xE0+a,v==7?0x0F:0x28); } } opm(0x0F,0x80|28); opm(0x7F,8); opm(0x2F,0x50); }
void tick_(void) { ++tick; music(); }
void pc_main(void) { static const u16 C[9]={0x2D,0x04,0x06,0x26,0x237,0x05,0x28,0x228,0x1B}; s16 i; R8(0xE8E007)=0; R16(0xE80028)=0x110; for (i=0;i<9;++i) R16(0xE80000+i*2)=C[i]; for (i=9;i<20;++i) R16(0xE80000+i*2)=0; R16(0xE80028)=0x110; R16(0xE82400)=1; R16(0xE82500)=0x12E4; R16(0xE82600)=0x000F;
	R8(0xE88007)=0; R8(0xE88009)=0; R8(0xE88013)=0; R8(0xE88015)=0; R8(0xE88017)=0x40; R8(0xE88003)&=~0x10; *(volatile u32*)0x118=(u32)vbl; R8(0xE8E001)=15; sound(); cur=0; scr=(u16*)0xC00000+TOP*512; blank(); R8(0xE88009)=0x40; R8(0xE88015)=0x40; __asm__ volatile("move.w #0x2000,%sr"); main_(); }
