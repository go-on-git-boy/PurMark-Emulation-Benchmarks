/* plat.c : screen of the Kaypro II */
#include "plat.h"
#define VRAM ((u8*)0x3000)	/* 128 letters a line, 80 of them are seen */
volatile u16 tick; void copy_out(void);
u16 now(void) { poll(); return tick; }
void look(u8 k) { u8 y; u8* p=VRAM; k; for (y=24;y;--y) { memset(p,32,128); p+=128; poll(); } }
void show(void) { copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*128+x+(y<23?20:0); while (*t) *d++=*t++; }
void gauge(u8 n) { u8* d=VRAM+23*128+48; u8 i,c; for (i=0;i<16;++i) { c=i<=n?'8':'.'; *d++=c; *d++=c; } }
void setup(void) { }
