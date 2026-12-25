/* plat.c : screen, time and sound of the JR-100 */
#include "plat.h"
#define SCREEN ((u8*)0xC100)
#define SIGNS ((u8*)0xC000)
#define ROMFONT ((const u8*)0xE000)
#define CHIP(n) (*(volatile u8*)(0xC800+(n)))
extern u16 tick;
#pragma zpsym("tick")
void copy_out(void); void poll(void);
u8 buf[SB*H];
static u8 play,beat,scene,first,i; static u16 n,then; static u8* p;
static const u16 NOTE[8]={3422,2874,2282,1918,2558,2150,1708,1438};	/* half waves in clocks, minus 2 */
static void voice(void) { if (play&&tick-then>=8) { then=tick; n=NOTE[(beat>>2^beat<<1)&7]; if (beat&1) n>>=2; ++beat; CHIP(4)=n; CHIP(5)=n>>8; } }	/* timer 1 plays by itself: bass and melody in turn */
u16 now(void) { poll(); voice(); return tick; }
void look(u8 k) { scene=k;
	for (i=0;i<128;++i) SIGNS[i]=((i&4?i>>3:i>>5)&2?0xF0:0)|((i&4?i>>3:i>>5)&1?0x0F:0);	/* 16 signs of four blocks: 8 = above left, 4 = above right, 2, 1 = below */
	for (first=0,i=0;i<8;++i) first|=ROMFONT[i]; first=first?0:32;	/* where the computer keeps its letters: a space as sign 0 or at 32 */
	i=k<4?0x80:first?0:32; p=SCREEN; for (n=0;n<768;++n) *p++=i; poll(); }
void show(void) { copy_out(); voice(); }
void type(u8 x,u8 y,const char* t) { if (scene<4) y=23; else y+=y>1?5:3; p=SCREEN+((u16)y<<5)+x; while (*t) { *p++=first?*t-32:*t&63; ++t; } }
void gauge(u8 a) { if (a<16) SCREEN[23*32+16+a]=0x8F; }
void song(u8 on) { beat=0; play=on; then=tick-8; CHIP(11)=0xC0; }
void hush(void) { play=0; CHIP(11)=0; }
