/* plat.c : screen, time and sound of the Microtan 65 */
#include "plat.h"
#include <string.h>
#define SCREEN ((u8*)0x0200)
#define IO(a) (*(volatile u8*)(a))
extern u16 tick;
#pragma zpsym("tick")
void copy_out(void);
static u8 play,beat,scene; static u16 then,c; static u8* p;
static const u16 NOTE[8]={426,358,284,213,319,268,213,179};	/* 46875 / tone */
static void ay(u8 r,u8 v) { IO(0xBC00)=r; IO(0xBC01)=v; }
static void voice(void) { if (play&&tick-then>=6) { then=tick; c=NOTE[beat>>2&7]; if (!(beat&3)) { ay(0,(u8)c); ay(1,c>>8); ay(8,12); } else if ((beat&3)==2) ay(8,8); c=NOTE[(beat^beat>>3)&7]>>2; ay(2,(u8)c); ay(3,0); ay(9,10); ++beat; } }
u16 now(void) { poll(); voice(); return tick; }
void look(u8 k) { scene=k; IO(0xBFF3)=0; memset(SCREEN,32,512); poll(); }
void show(void) { copy_out(); voice(); }
void type(u8 x,u8 y,const char* t) { IO(0xBFF3)=0; p=SCREEN+((u16)y<<5)+x; while (*t) *p++=*t++; }
void gauge(u8 a) { if (a<16) { c=IO(0xBFF0); SCREEN[15*32+15+a]=0x3C; } }
void song(u8 on) { ay(7,0x3C); beat=0; play=on; then=tick-6; }
void hush(void) { play=0; ay(8,0); ay(9,0); ay(10,0); }
