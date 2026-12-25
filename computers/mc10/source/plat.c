/* plat.c : screen, time and sound of the TRS-80 MC-10 */
#include "plat.h"
#include "letters.h"
#define SCREEN ((u8*)0x4000)
#define VIDEO (*(volatile u8*)0xBFFF)
extern u16 tick,half; extern u8 mode; 
#pragma zpsym("tick")
#pragma zpsym("half")
#pragma zpsym("mode")
void copy_out(void); void poll(void); void tone(void);
u8 buf[SB*H];
static u8 play,beat,scene; static u16 n; static u8* p; static const u8* f; static u8 i;
static const u8 NOTE[8]={143,119,95,80,106,89,71,60};	/* half waves in steps of 6 clocks */
u16 now(void) { poll(); return tick; }
void look(u8 k) { scene=k; p=SCREEN; if (k<4) { for (n=0;n<1536;++n) *p++=0; mode=0x78; } else { for (n=0;n<512;++n) *p++=0x60; mode=0; } VIDEO=mode; poll(); }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the loudspeaker needs the processor: a short note after every picture */
void type(u8 x,u8 y,const char* t) { if (scene<4) { p=SCREEN+88*16+x; while (*t) { f=FONT+((u16)(*t-33)<<3); for (i=0;i<8;++i) { *p=*f++; p+=16; } p-=127; ++t; } } else { p=SCREEN+((u16)y<<5)+x; while (*t) *p++=*t++&0x3F|0x40; } }
void gauge(u8 a) { p=SCREEN+90*16+8+(a>>1); f=0; i=a&1?0xFF:0xF0; p[0]=i; p[16]=i; p[32]=i; p[48]=i; }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
