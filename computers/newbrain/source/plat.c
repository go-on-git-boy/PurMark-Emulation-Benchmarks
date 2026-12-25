/* plat.c : screen and clock of the NewBrain, which has no sound */
#include "plat.h"
#define VRAM ((u8*)0x7002)	/* 64 letters a line, 40 of them are seen */
__sfr __at 7 SWITCHES; __sfr __at 8 PLACE; __sfr __at 12 KIND;
volatile u16 tick; void copy_out(void);
u16 now(void) { poll(); return tick; }
void look(u8 k) { u8 y; u8* p=VRAM; k; for (y=0;y<24;++y) { memset(p,32,40); p+=64; poll(); } }
void show(void) { copy_out(); }
void song(u8 on) { on; }
void hush(void) { }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+((u16)y<<6)+x+(y<23?4:2); while (*t) *d++=*t++; }
void gauge(u8 n) { u8 i; for (i=0;i<=n&&i<16;++i) VRAM[23*64+20+i]='='; }
void setup(void) { u8* p=(u8*)0x7000; memset(p,32,0x600); p[0x602]=0; p[0x603]=0;	/* two zeros after the last line end the picture */
	PLACE=0xE0; KIND=0; SWITCHES=0x04; }
