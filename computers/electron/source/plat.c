/* plat.c : screen and sound of the Acorn Electron */
#include "plat.h"
#include <string.h>
#define HI ((u8*)0x5800)
#define ULA(n) (*(volatile u8*)(0xFE00+(n)))
extern const u8 font8[]; extern u8 top[2],low[2];
#pragma zpsym("top")
#pragma zpsym("low")
/* the colours of each scene: points and paper above line 68 of the picture, then below it (0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white) */
static const u8 INK[5][4]={ {7,4,2,0},{1,6,3,0},{7,4,3,0},{6,0,3,0},{7,4,7,4} };
static u8 text_; void copy_out(void);
void show(void) { if (!text_) copy_out(); }
void blank(void) { memset(HI,0,10240); }
static void pair(u8* d,u8 a,u8 b) { u8 h=0,l=0; a^=7; b^=7; if (a&4) h|=0xC0; if (a&2) h|=0x0C; if (a&1) l|=0x0C; if (b&4) h|=0x30; if (b&2) l|=0x30; if (b&1) l|=0x03; d[0]=h; d[1]=l; }
void look(u8 k) { const u8* p=INK[k]; text_=k==4; blank(); pair(top,p[0],p[1]); pair(low,p[2],p[3]); }
void paper(void) { }
void type(u8 x,u8 y,const char* t) { u8* d; const u8* f; u8 i,c,l; while (*t) { c=*t++; if (c>='a') c-=32; f=font8+(u16)(u8)(c-32)*8; for (i=0;i<8;++i) { l=y+i; d=HI+(u16)(l>>3)*320+(u16)x*8; d[l&7]=f[i]; } ++x; } }
static const u8 HALF[52]={238,224,212,200,189,178,168,158,149,141,133,126,118,112,105,99,94,88,83,79,74,70,66,62,59,55,52,49,46,44,41,39,37,35,33,31,29,27,26,24,23,21,20,19,18,17,16,15,14,13,12,12};
void voice(u8 n,u8 note,u8 loud) { if (n) return; if (note==255||loud<8) { ULA(7)=0x24; return; } ULA(6)=HALF[note>51?51:note]; ULA(7)=0x22; }	/* the screen of 40 letters, two colours; sound on or off */
void drum(u8 a) { a; }
void setup(void) { ULA(7)=0x24; ULA(2)=0; ULA(3)=0x2C; look(4); }
