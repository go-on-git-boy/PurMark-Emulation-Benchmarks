/* plat.c : screen, time and sound of the Sol-20 */
#include "plat.h"
#define SCREEN ((u8*)0xCC00)
extern u16 tick,half; extern u8 old_[SB*H]; void copy_out(void); void poll(void); void tone(void);
static u8 scene,play,beat,*p; static u16 n;
static const u8 NOTE[8]={106,89,70,59,79,66,53,44};	/* half waves in steps of 24 clocks */
u16 now(void) { poll(); return tick; }
void look(u8 k) { scene=k; p=SCREEN; for (n=0;n<1024;++n) { *p++=32; if (!((u8)n&31)) poll(); } p=old_; for (n=0;n<SB*H;++n) *p++=0; poll(); }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the sound needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { if (scene==4&&x>21) x+=5; p=SCREEN+((u16)(scene<4?14:y+4)<<6)+x+(scene<4?2:4); while (*t) *p++=*t++; poll(); }
void gauge(u8 a) { if (a<16) { p=SCREEN+14*64+24+a+a; *p=p[1]='='; } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
