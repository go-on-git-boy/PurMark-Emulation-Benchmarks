/* plat.c : screen, clock and sound of the Osborne 1 */
#include "plat.h"
#define VRAM ((u8*)0xF000)	/* 128 letters a line, 52 of them are seen */
#define PIA ((volatile u8*)0x2C00)
__sfr __at 2 BRIGHT; __sfr __at 3 LETTERS;
volatile u16 tick; void copy_out(void); static u8 play;
u16 now(void) { poll(); return tick; }
/* which lines are bright, the others are dim */
static const u8 LOOK[5][2]={ {0,24},{0,8},{12,24},{8,16},{0,24} };
void look(u8 k) { const u8* q=LOOK[k]; u8 y; u8* p=VRAM; for (y=0;y<24;++y) { memset(p,32,128); BRIGHT=0; memset(p,y>=q[0]&&y<q[1]||y>=23?0xFF:0x7F,128); LETTERS=0; p+=128; poll(); } }
void show(void) { u16 t; copy_out(); if (play) { play^=2; if (play&2) { PIA[2]=0x20; t=now(); while (now()-t<2); PIA[2]=0; } } }	/* the loudspeaker has one note only: a short one after every second picture */
void song(u8 on) { play=on; }
void hush(void) { play=0; PIA[2]=0; }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*128+x+(y<23?6:2); while (*t) *d++=*t++; }
void gauge(u8 n) { u8* d=VRAM+23*128+30; u8 i; for (i=0;i<16;++i) *d++=i<=n?22:46; }
void setup(void) { PIA[1]=0; PIA[0]=0xFF; PIA[1]=0x04; PIA[0]=0xEA; PIA[3]=0; PIA[2]=0xFF; PIA[3]=0x04; PIA[2]=0; }	/* the picture starts at the first letter and the first line, drives off */
