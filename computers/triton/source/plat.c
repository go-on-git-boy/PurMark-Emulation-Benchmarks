/* plat.c : screen, time and sound of the Triton */
#include "plat.h"
extern u8 beep; extern u16 tick; void copy_out(void); void wait(void);
#define SCREEN ((u8*)0x1000)	/* 16 lines of 64 letters. 18 (hexadecimal) is the upper block, 19 the lower one, 7A both */
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
static const u8 NOTE[8]={0x40,0,0x40,0x40,0,0x40,0x40,0};
static u8 scene,play,beat;
u16 now(void) { wait(); return ++tick; }
void look(u8 k) { scene=k; memset(SCREEN,32,1024); }
void show(void) { beep=0; if (play) beep=NOTE[beat&7]; ++beat; copy_out(); tick+=WORK[scene]; }	/* the computer has one tone, which sounds while the picture goes to the screen */
void type(u8 x,u8 y,const char* t) { static u8* d; d=SCREEN+((u16)y<<6)+x+(scene<4?4:15); while (*t) *d++=*t++; }
void gauge(u8 a) { if (a<16) SCREEN[15*64+40+a]=0x7A; }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
