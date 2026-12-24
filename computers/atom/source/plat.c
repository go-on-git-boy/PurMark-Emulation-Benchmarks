/* plat.c : screen and sound of the Acorn Atom */
#include "plat.h"
#include <string.h>
#define VRAM ((u8*)0x8000)
#define PORT(n) (*(volatile u8*)(0xB000+(n)))
#define VIA(n) (*(volatile u8*)(0xB800+(n)))
extern u16 half;
#pragma zpsym("half")
static u8 text_; void copy_out(void);
void show(void) { if (!text_) copy_out(); }
void blank(void) { memset(VRAM,0,6144); }
void paper(void) { text_=1; PORT(0)=0; PORT(2)=0; memset(VRAM,32,512); }
/* green points in FLIGHT and CROWD, light ones in RACE and BATTLE: the picture chip has these two colours for its finest pictures */
void look(u8 k) { if (k>3) return; blank(); text_=0; PORT(0)=0xF0; PORT(2)=k&1?8:0; }
/* letters of the picture chip, 32 in a line, 16 lines */
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*32+x; u8 c; while (*t) { c=*t++; if (c>=97) c-=32; *d++=c&63; } }
static const u16 HALF[12]={7645,7216,6811,6428,6067,5727,5405,5102,4816,4545,4290,4050};
void voice(u8 n,u8 note,u8 loud) { u16 h; u8 off; if (n) return; if (note==255||loud<8) { half=0; return; } h=HALF[note%12]; for (note/=12;note;--note) h>>=1; off=!half; half=h; if (off) { VIA(8)=(u8)h; VIA(9)=h>>8; } }
void drum(u8 a) { a; }
void setup(void) { PORT(3)=0x8A; paper(); }
