/* plat.c : screen of the Xerox Alto. The lists of display control blocks and the letters are made by make.py, the picture is sent by show() in start.asm */
#include "plat.h"
#include "draw.h"
extern u16 bits[1536],row[128],page[2048]; extern const u8 FONT[464]; extern u16* listat; extern const u16 LISTS[2];
u8 old_[SB*H]; static u8 scene,full;
void look(u8 k) { static u16 n; static u16* p; scene=k; full=0; if (k<4) { p=bits; for (n=0;n<1536;++n) *p++=0; p=row; for (n=0;n<128;++n) *p++=0; p=old_; for (n=0;n<SB*H;++n) *p++=0; }
	else { p=page; for (n=0;n<2048;++n) *p++=0; } *listat=LISTS[k<4?0:1]; }
static void sign(u16* q,const u8* f,u8 left) { static u8 i; static u16 v; for (i=0;i<8;++i) { v=f[i]; if (left) *q=*q&255|v<<8; else *q=*q&0xFF00|v; q+=16; } }
void type(u8 x,u8 y,const char* t) { static u16* q; static u8 c; q=scene<4?row:page+((u16)y<<7); q+=x>>1; while (*t) { c=*t++; if (c>32) sign(q,FONT+((u16)(c-33)<<3),!(x&1)); if (x&1) ++q; ++x; } }
void gauge(u8 a) { while (full<=a&&full<16) { type(12+full,0,"="); ++full; } }
void hush(void) { }
