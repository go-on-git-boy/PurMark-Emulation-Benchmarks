/* snd.c : the tune, played by the console's second processor. Each picture the first one sends 128 + 16 * tune + how long a bang shall last */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16;
#define OWN_CELLS
#include "tune.h"
__sfr __at 0x04 ADR; __sfr __at 0x05 DAT; __sfr __at 0x08 NMI_ON;
extern volatile u8 cmd; static u8 song,bang;
static void w(u8 r,u8 v) { while (ADR&0x80); ADR=r; __asm__("ex (sp),hl\nex (sp),hl"); DAT=v; while (ADR&0x80); }
/* two square voices, the bass on the first voice made of waves, the noise on the third square voice */
static u8 last;
static void tone(u8 ch,u8 n,u8 v) { u16 p; if (!n) v=0; if (ch<2) { p=period[n]; w(ch*2,(u8)p); w(ch*2+1,p>>8); w(8+ch,v>2?v-2:0); return; }
	if (n!=last) { last=n; w(0x28,0x01); if (n) { p=fmtone[n]; w(0xA5,p>>8); w(0xA1,(u8)p); w(0x28,0xF1); } } }
static void noise(u8 v) { w(10,v>15?15:v); }
#include "cells.h"
static const u8 voice[]={0x31,1, 0x35,2, 0x39,1, 0x3D,1, 0x41,30, 0x45,127, 0x49,12, 0x4D,127, 0x51,31, 0x55,31, 0x59,31, 0x5D,31, 0x61,8, 0x65,0, 0x69,6, 0x6D,0, 0x71,0, 0x75,0, 0x79,0, 0x7D,0, 0x81,0x2F, 0x85,0x2F, 0x89,0x2F, 0x8D,0x2F, 0xB1,0x04, 0xB5,0xC0, 6,10, 7,0x1C, 8,0, 9,0, 10,0, 0x28,0x01};
void main(void) { u8 i,c; for (i=0;i<sizeof voice;i+=2) w(voice[i],voice[i+1]); w(0x4D,20); w(0x45,24); NMI_ON=1; for (;;) { while (!(c=cmd)); cmd=0; if (!(c&0x80)) continue; song=c>>4&3; if (c&15) bang=c&15; music(); } }
