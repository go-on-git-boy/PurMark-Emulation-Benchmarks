/* sound.c : the program of the sound processor (Z80, 3.58 MHz): eight voices of the FM chip YM2151, drums and voices of the sample chip. Its own clock, 60 times a second */
#include "build/notes.h"
typedef unsigned char u8;
#define FM_A (*(volatile u8*)0xF000)
#define FM_D (*(volatile u8*)0xF001)
#define PCM (*(volatile u8*)0xF002)
#define BANK (*(volatile u8*)0xF004)
#define PIN7 (*(volatile u8*)0xF006)
#define LATCH (*(volatile u8*)0xF008)
static void ym(u8 a,u8 d) { while (FM_D&0x80); FM_A=a; while (FM_D&0x80); FM_D=d; }
/* own instruments: for the four parts of a voice: multiple, loudness, attack, decay, second decay, sustain/release; and how they are joined */
static const u8 LEAD[25]={0x71,0x32,0x01,0x02, 0x24,0x2A,0x1C,0x08, 0x1F,0x1F,0x1F,0x1F, 0x0A,0x0C,0x09,0x08, 0x04,0x04,0x03,0x03, 0x26,0x26,0x26,0x28, 0x2C};
static const u8 LOW[25]= {0x01,0x03,0x00,0x01, 0x1A,0x28,0x20,0x02, 0x1F,0x1F,0x1F,0x1F, 0x0E,0x0A,0x0A,0x06, 0x02,0x02,0x02,0x02, 0x16,0x16,0x16,0x17, 0x30};
static const u8 SOFT[25]={0x02,0x01,0x01,0x04, 0x20,0x08,0x26,0x0C, 0x14,0x12,0x14,0x12, 0x04,0x04,0x04,0x04, 0x01,0x01,0x01,0x01, 0x14,0x14,0x14,0x14, 0x1C};
static const u8 BELL[25]={0x01,0x07,0x02,0x0E, 0x1E,0x10,0x26,0x14, 0x1F,0x1F,0x1F,0x1F, 0x0C,0x0B,0x0E,0x0C, 0x06,0x06,0x06,0x06, 0x24,0x25,0x25,0x26, 0x04};
static const u8* const KIND[8]={LEAD,LOW,SOFT,SOFT,BELL,BELL,LEAD,LOW};
static void voice(u8 ch,const u8* p,u8 side) { u8 i,r=0x40+ch; for (i=0;i<24;++i) { ym(r,*p++); r+=8; } ym(0x20+ch,side|*p); }
static void note(u8 ch,u8 k) { ym(8,ch); ym(0x28+ch,k); ym(8,0x78|ch); }
static u8 beat,s,on,was,turn; static void play(u8 n,u8 ch) { PCM=0x78&(ch<<3); PCM=0x80|n; PCM=ch<<4; }
void each(void) __critical __interrupt(0) { u8 b,l=LATCH; ym(0x14,0x2A); if (l!=was) { was=l; on=l&0x10; beat=0; s=0; if (!on) for (b=0;b<8;++b) ym(8,b); else play(6,8); }
	if (!on) return; b=beat;
	if (!b) { note(0,tune[s]); if (!(s&1)) note(2,tune5[s]); if (!(s&3)) { note(1,bass[s>>2]); note(3,tune[s]-16); play(1,1); if (!s) play(3,4); } if ((s&3)==2) play(2,2); note(4,high[s]); }
	if (b==2) { note(5,high[(s+2)&31]+16); if (!(s&1)) note(7,bass[s>>2]+16); if ((was&3)==3&&(s&7)==5) play(4,4); }
	if (b==4) { note(6,tune5[s]); note(4,high[(s+4)&31]); if ((s&7)==7) play(5,2); } if (b==6) note(5,high[(s+6)&31]+16);
	if (++beat==8) { beat=0; s=(s+1)&31; } }
void main(void) { u8 i; BANK=0; PIN7=1; PCM=0x78; ym(1,2); ym(1,0); ym(0x0F,0); ym(0x18,0xC0); ym(0x19,0x80|20); ym(0x1B,2); for (i=0;i<8;++i) { ym(8,i); voice(i,KIND[i],i<2?0xC0:i&1?0x40:0x80); ym(0x30+i,(i&1)<<4); ym(0x38+i,i>3?0x20:0); } was=0; on=0; ym(0x12,198); ym(0x14,0x2A); __asm__("im 1\n ei"); for (;;) ; }
