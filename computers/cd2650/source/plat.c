/* plat.c : screen and time of the Central Data 2650. Its picture lies upright in the memory: the next letter to the right is 16 places on, 80 of them, 16 lines */
#include "plat.h"
#define SCREEN ((u8*)0x1000)
u16 tick; u8 old_[SB*H]; void beep_(u8 on); void cells(void); extern u8 buf[SB*H];
u8 rx0,rx1,ry0,ry1,rp,ps; const u8* pp; s16 mx,my,ml,mz; u8 mn; void put_(void); void linef(void);
/* lines that leave the picture are drawn here, the others in draw2650.asm */
void line_(void) { static s8 x,y,ex,ey,a,b; static s16 dx,dy,e,f; if ((rx0|rx1)<64&&ry0<H&&ry1<H) { linef(); return; }
	x=rx0; y=ry0; ex=rx1; ey=ry1; a=b=1; dx=ex-x; dy=ey-y; if (dx<0) { dx=-dx; a=-1; } if (dy<0) { dy=-dy; b=-1; } e=dx-dy;
	while (1) { rx0=x; ry0=y; put_(); if (x==ex&&y==ey) return; f=e+e; if (f>-dy) { e-=dy; x+=a; } if (f<dx) { e+=dx; y+=b; } } }
static u8 scene,play,*p; static u16 n; static const u8 WORK[4]={T_FLIGHT-1,T_RACE-1,T_CROWD-1,T_BATTLE-1};
void look(u8 k) { scene=k; p=SCREEN; for (n=0;n<1280;++n) *p++=32; p=old_; for (n=0;n<SB*H;++n) *p++=0; }
void show(void) { cells(); tick+=WORK[scene]; }	/* no clock: the time of a step was measured once */
void type(u8 x,u8 y,const char* t) { if (scene==4&&x>21) x+=5; p=SCREEN+((u16)(x+(scene<4?8:14))<<4)+(scene<4?14:y+4); while (*t) { *p=*t&63; ++t; p+=16; } }
void gauge(u8 a) { if (a<16) { p=SCREEN+(40<<4)+14; for (++a;a;--a) { *p=61; p+=16; *p=61; p+=16; } } }
void song(u8 on) { beep_(1); play=on; now(); now(); now(); now(); now(); now(); beep_(0); }
void hush(void) { play=0; }
