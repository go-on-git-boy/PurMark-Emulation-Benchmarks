/* plat.c : screen, time and sound of the Basic Master Jr. */
#include "plat.h"
#include "letters.h"
#define SCREEN ((u8*)0x0900)
extern u16 tick,half;
#pragma zpsym("tick")
#pragma zpsym("half")
void copy_out(void); void tone(void);
u8 buf[SB*H];
static u8 play,beat,scene,i; static u16 n; static u8* p; static const u8* f;
static const u8 NOTE[8]={90,75,60,51,67,56,45,38};	/* half waves in steps of 8 clocks */
u16 now(void) { do n=tick; while (n!=tick); return n; }	/* the clock may beat in between */
void look(u8 k) { scene=k; p=SCREEN; for (n=768;n;--n) { p[0]=p[1]=p[2]=p[3]=p[4]=p[5]=p[6]=p[7]=0; p+=8; } }
void show(void) { half=NOTE[(beat>>2^beat<<1)&7]; copy_out(); if (play) { ++beat; tone(); } }	/* the sound needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { y=scene<4?23:y>1?y+5:y+3; p=SCREEN+((u16)y<<8)+x; while (*t) { if (*t>32) { f=FONT+((u16)(*t-33)<<3); for (i=0;i<8;++i) { *p=*f++; p+=32; } p-=256; } ++p; ++t; } }
void gauge(u8 a) { if (a<16) { p=SCREEN+185*32+16+a; for (i=0;i<6;++i) { *p=255; p+=32; } } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
