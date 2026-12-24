/* plat.c : screen and sound of the Commodore PET */
#include "plat.h"
#include <string.h>
#define VIA(n) (*(volatile u8*)(0xE840+(n)))
#define SCREEN ((u8*)0x8000)
void copy_out(void);
static u8 paper;
void blank(void) { memset(SCREEN,32,2000); }
/* the pages of text get lines of 10 points in place of 8 */
#define CRTC(r,v) { *(volatile u8*)0xE880=r; *(volatile u8*)0xE881=v; }
void look(u8 k) { paper=k==4; blank(); if (paper) { CRTC(4,29); CRTC(7,27); CRTC(9,9); } else { CRTC(9,7); CRTC(4,36); CRTC(7,30); } }
void show(void) { if (!paper) copy_out(); }
void type(u8 x,u8 y,const char* t) { u8* d=SCREEN+(u16)y*80+x; u8 c; while ((c=*t++)) *d++=(c>='a'?c-32:c)&0x3F; }
void __fastcall__ bar_(u8 n) { u8 i; for (i=0;i<32;++i) SCREEN[24*80+40+i]=i<=n?160:100; }
static const u8 TONE[52]={255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,255,251,237,223,211,199,188,177,167,157,148,140,132,125,117,111,104,98,93,87,82,78,73,69,65,61,58,54,51,48,45,43,40,38,36,34};
void voice(u8 n,u8 note,u8 loud) { if (n) return; if (note==255) { VIA(10)=0; return; } VIA(8)=TONE[note>51?51:note]; VIA(10)=loud>9?0x0F:0x01; }
void setup(void) { blank(); VIA(10)=0; }
