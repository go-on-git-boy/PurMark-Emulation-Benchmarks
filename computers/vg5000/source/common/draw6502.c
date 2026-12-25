/* draw6502.c : what goes with m6502.s */
#include "plat.h"
#if PW>=100&&(!defined(TEXT)||defined(HUDLETTERS))
static u8* place_(u8 y,u8 x) { return (u8*)(rowl[y]|(u16)rowh[y]<<8)+x; }
#ifndef FONT0
#define FONT0 32
#endif
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-FONT0)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
#if FONT0==32
void letter(u8 x,u8 y,u8 c,char t) { eight(place_(y*(PH/16)+(PH/16-8)/2,x),t); }
#endif
void hudtext(const char* t) { u8 x=0; while (*t) eight(place_(PH+(HUDH-8)/2,x++),*t++); }
#endif
