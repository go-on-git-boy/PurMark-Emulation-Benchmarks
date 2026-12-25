/* plat.c : screen and time of the NEC TK-80 with the picture unit TK-80BS */
#include "plat.h"
#define SCREEN ((u8*)0x7E00)
extern u16 tick; extern u8 old_[SB*H]; void copy_out(void);
static u8 scene,*p; static u16 n; static const u8 WORK[4]={T_FLIGHT-1,T_RACE-1,T_CROWD-1,T_BATTLE-1};
void look(u8 k) { scene=k; p=SCREEN; for (n=0;n<512;++n) *p++=32; p=old_; for (n=0;n<SB*H;++n) *p++=0; }
void show(void) { copy_out(); tick+=WORK[scene]; }	/* no clock: the time of a step was measured once */
void type(u8 x,u8 y,const char* t) { p=SCREEN+((u16)y<<5)+x; while (*t) *p++=*t++; }
void gauge(u8 a) { if (a<16) { p=SCREEN+14*32+15; for (++a;a;--a) *p++=61; } }
void song(u8 on) { }
void hush(void) { }
