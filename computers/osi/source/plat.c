/* plat.c : screen, time and sound of the Challenger 1P */
#include "plat.h"
#include <string.h>
#define SCREEN ((u8*)0xD000)
#define COLOURS ((u8*)0xD400)
#define IO(a) (*(volatile u8*)(a))
extern u16 tick;
#pragma zpsym("tick")
void copy_out(void);
static u8 play,beat,scene,i,j,c; static u16 then; static u8* p; static const u8* q;
static const u8 NOTE[8]={250,210,167,125,187,157,125,105};	/* 49152 / tone */
static void voice(void) { if (play&&tick-then>=4) { then=tick; c=NOTE[(beat>>2^beat<<1)&7]; IO(0xF7C0)=beat&1?c>>1:c; IO(0xF7E0)=2; ++beat; } }
u16 now(void) { poll(); voice(); return tick; }
/* how many lines of signs, and their colour (even numbers): 0 yellow, 2 red, 4 green, 6 olive, 8 blue, 10 violet, 12 sky blue */
static const u8 LOOK[5][9]={ {10,0,22,4,0,0,0,0,0},{10,12,14,4,8,0,0,0,0},{13,10,13,4,6,2,0,0,0},{10,2,8,0,14,10,0,0,0},{3,4,29,0,0,0,0,0,0} };
void look(u8 k) { scene=k; memset(SCREEN,32,1024); poll(); IO(0xD800)=2; p=COLOURS; q=LOOK[k]; while (*q) { for (i=*q++;i;--i) { memset(p,*q,32); p+=32; poll(); } ++q; } }
void show(void) { copy_out(); voice(); }
void type(u8 x,u8 y,const char* t) { y=scene<4?30:y+y+2; p=SCREEN+((u16)y<<5)+x+(scene==4?1:0); while (*t) *p++=*t++; }
void gauge(u8 a) { if (a<16) SCREEN[30*32+15+a]=0xA1; }
void song(u8 on) { beat=0; play=on; then=tick-4; }
void hush(void) { play=0; IO(0xF7E0)=0; }
