/* plat.c : screen, time and sound of the Orao */
#include "plat.h"
#include <string.h>
#include "letters.h"
#define SCREEN ((u8*)0x6000)
extern u16 tick; extern u8 half;
#pragma zpsym("tick")
#pragma zpsym("half")
void copy_out(void); void wait(void); void tone(void);
static const u8 WORK[5]={T_FLIGHT-2,T_RACE-2,T_CROWD-2,T_BATTLE-2,0};
static u8 play,beat,scene,i; static u8* p; static const u8* f; static u8 TURN[256];
static const u8 NOTE[8]={90,75,60,51,67,56,45,38};
u16 now(void) { wait(); return ++tick; }
void look(u8 k) { scene=k; memset(SCREEN,0,8192); if (!TURN[1]) { i=0; do { u8 a=i,b=0,n; for (n=8;n;--n) { b=b<<1|a&1; a>>=1; } TURN[i]=b; } while (++i); } }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } tick+=WORK[scene]; }	/* the sound needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { y=scene<4?29:y+y+1; p=SCREEN+((u16)y<<8)+x; while (*t) { if (*t>32) { f=FONT+((u16)(*t-33)<<3); for (i=0;i<8;++i) { *p=TURN[*f++]; p+=32; } p-=256; } ++p; ++t; } }
void gauge(u8 a) { if (a<16) { p=SCREEN+233*32+15+a; for (i=0;i<6;++i) { *p=255; p+=32; } } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
