/* plat.c : screen, clock and sound of the ABC 80 */
#include "plat.h"
#define CLOCK (*(volatile u8*)0xFDF0)	/* the computer counts it down 50 times a second */
__sfr __at 6 SOUND;
void copy_out(void);
static u8 was,play,beat,due; static u16 tick;
static const u8 TUNE[8]={0x81,0,0x83,0,0x81,0x81,0x83,0x91};	/* the chip knows two notes and a noise */
u16 now(void) { u8 a=CLOCK,n=was-a; was=a; tick+=n; if (n&&play) { if (due>n) { due-=n; if (due<8) SOUND=0; } else { due=12; SOUND=TUNE[beat++&7]; } } return tick; }
static u8* line_(u8 y) { return (u8*)0x7C00+(u16)(y&7)*128+(y>>3)*40; }
void look(u8 k) { u8 y; for (y=0;y<24;++y) { u8* p=line_(y); memset(p,32,40); if (k<4&&y<PAGES-1) *p=0x17; } }
void show(void) { now(); copy_out(); now(); }
void song(u8 on) { play=on; beat=0; due=1; }
void hush(void) { play=0; SOUND=0; }
void type(u8 x,u8 y,const char* t) { u8* d=line_(y)+x; while (*t) *d++=*t++; }
void gauge(u8 n) { u8* d=line_(PAGES-1)+20; *d=0x17; while (n--) *++d=0x7F; }
