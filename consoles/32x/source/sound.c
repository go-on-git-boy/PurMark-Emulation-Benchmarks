/* sound.c : the program of the sound processor (Z80): six voices of the FM chip, three tones and the noise of the PSG, and drums as numbers. It runs beside the game and has its own clock, 60 times a second */
#include "notes.h"
typedef unsigned char u8; typedef unsigned int u16;
#define A0 (*(volatile u8*)0x4000)
#define D0_ (*(volatile u8*)0x4001)
#define A1 (*(volatile u8*)0x4002)
#define D1 (*(volatile u8*)0x4003)
#define PSG (*(volatile u8*)0x7F11)
volatile __at(0x1F00) u8 mode; /* 0 silence, 1 as in version 1, 2 since version 2 */ volatile __at(0x1F01) u8 bang; /* a noise the game asks for */
static const u8* from; static u16 left; static u8 beat,s,was,nv; static u8 vol[4];
static void ym(u8 a,u8 d) { while (A0&0x80); A0=a; while (A0&0x80); D0_=d; } static void ym2(u8 a,u8 d) { while (A0&0x80); A1=a; while (A0&0x80); D1=d; }
/* own instruments: for the four parts of a voice: multiple, loudness, attack, decay, second decay, sustain/release; and how they are joined */
static const u8 LEAD[26]={0x71,0x32,0x01,0x02, 0x24,0x2A,0x1C,0x08, 0x1F,0x1F,0x1F,0x1F, 0x0A,0x0C,0x09,0x08, 0x04,0x04,0x03,0x03, 0x26,0x26,0x26,0x28, 0x2C,0xC0};
static const u8 LOW[26]= {0x01,0x03,0x00,0x01, 0x1A,0x28,0x20,0x02, 0x1F,0x1F,0x1F,0x1F, 0x0E,0x0A,0x0A,0x06, 0x02,0x02,0x02,0x02, 0x16,0x16,0x16,0x17, 0x30,0xC0};
static const u8 SOFT[26]={0x02,0x01,0x01,0x04, 0x20,0x08,0x26,0x0C, 0x14,0x12,0x14,0x12, 0x04,0x04,0x04,0x04, 0x01,0x01,0x01,0x01, 0x14,0x14,0x14,0x14, 0x1C,0xC0};
static void voice(u8 ch,const u8* p) { u8 i,r=0x30,c=ch>=3?ch-3:ch; for (i=0;i<24;++i) { if (ch<3) ym(r+c,*p++); else ym2(r+c,*p++); r+=4; } if (ch<3) { ym(0xB0+c,*p++); ym(0xB4+c,*p); } else { ym2(0xB0+c,*p++); ym2(0xB4+c,*p); } }
static void note(u8 ch,u16 f) { u8 c=ch>=3?ch-3:ch,k=ch>=3?ch+1:ch; ym(0x28,k); if (ch<3) { ym(0xA4+c,f>>8); ym(0xA0+c,f); } else { ym2(0xA4+c,f>>8); ym2(0xA0+c,f); } ym(0x28,0xF0|k); }
static void tone(u8 ch,u16 f,u8 v) { PSG=0x80|ch<<5|(f&15); PSG=f>>4&63; vol[ch]=v; }
static void quiet(void) { u8 i; for (i=0;i<3;++i) { ym(0x28,i); ym(0x28,i+4); PSG=0x9F|i<<5; vol[i]=15; } PSG=0xFF; vol[3]=15; left=0; }
/* 60 times a second */
void each(void) __critical __interrupt(0) { u8 i,b; if (mode!=was) { was=mode; beat=0; s=0; quiet(); }
	if (was) { b=beat; if (!b) { note(0,tune[s]); if (!(s&1)) note(2,tune5[s]); if (!(s&3)) { note(1,bass[s>>2]); note(3,tune[s]-2048); from=kick; left=2000; } if ((s&3)==2) { from=snare; left=1600; } PSG=0xE4; vol[3]=s&1?8:5; }
		if (was==2) { if (b==4) { note(4,tune[s]+2048); PSG=0xE5; vol[3]=9; } if (b==2&&!(s&1)) note(1,bass[s>>2]+2048); }
		if (!(b&1)) tone(b&2?1:0,arp[(s+(b>>1)*2)&31]>>(was==2&&b&4?1:0),6);
		if (++beat==8) { beat=0; s=(s+1)&31; } }
	if (bang) { tone(2,0x100+(u16)bang*64,2); PSG=0xE6; vol[3]=3; bang=0; }
	for (i=0;i<4;++i) { b=vol[i]; if (b<15) { PSG=0x90|i<<5|b; if (beat&1) vol[i]=b+1; } else PSG=0x9F|i<<5; }
	while (A0&0x80); A0=0x2A; }
void main(void) { ym(0x22,0); ym(0x27,0); ym(0x2B,0x80); was=0; voice(0,LEAD); voice(1,LOW); voice(2,SOFT); voice(3,SOFT); voice(4,LEAD); quiet(); A0=0x2A; __asm__("im 1\n ei");
	for (;;) { __asm__("di"); if (left) { --left; D0_=*from++; } __asm__("ei"); __asm__("ld b,#12\n00001$: djnz 00001$"); } }
