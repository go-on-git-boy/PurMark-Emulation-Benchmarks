/* sound.c : runs on the sound processor (SPC700) and plays the tune by itself. In 0xF4: 1 play, 2 silence; every change of 0xF5 is a noise. Waves from 0x1000, their list at 0x0F00 */
#include "notes.h"
typedef unsigned char u8; typedef unsigned u16;
#define P(a) (*(volatile u8*)(a))
static void dsp(u8 r,u8 v) { P(0xF2)=r; P(0xF3)=v; }
static const u8 START[]={0x6C,0xE0,0x4C,0,0x5C,0xFF,0x5D,0x0F,0x0C,0x38,0x1C,0x38,0x2C,0x14,0x3C,0xEC,0x0D,0x50,0x4D,0x07,0x6D,0x80,0x7D,0x05,0x2D,0,0x3D,0,0x0F,0x40,0x1F,0x28,0x2F,0x14,0x3F,0x0A,0x4F,0,0x5F,0,0x6F,0,0x7F,0};
/* left, right, wave, attack and decay, sustain and release for the 8 voices: tune, the same a little off, bells, bass, drum, snare, hat, noises */
static const u8 VOICE[8][5]={{52,36,1,0x8F,0x73},{26,44,0,0x9F,0x92},{20,40,2,0xAF,0x71},{40,40,3,0xBF,0xE0},{80,80,4,0xFF,0xE0},{48,56,5,0xFF,0xE0},{30,20,6,0xFF,0xE0},{70,70,7,0xFF,0xE0}};
static void note(u8 v,u16 f) { v<<=4; dsp(v|2,f); dsp(v|3,f>>8); }
int main(void) {
	u8 i,k,on=0,fx,beat=0,s,b; volatile u8* e; P(0xF1)=0; for (i=0;i<sizeof START;i+=2) dsp(START[i],START[i+1]);
	for (i=0;i<8;++i) { dsp(i<<4,VOICE[i][0]); dsp(i<<4|1,VOICE[i][1]); dsp(i<<4|4,VOICE[i][2]); dsp(i<<4|5,VOICE[i][3]); dsp(i<<4|6,VOICE[i][4]); }
	/* the echo's memory holds anything after power on. Clear it, and let the chip take over its place and length (up to 0.24 seconds) while it still can't write there */
	for (e=&P(0x8000);e!=&P(0xA800);++e) *e=0;
	P(0xFA)=133; P(0xF1)=1; for (i=0;i<20;) if (P(0xFD)) ++i;
	dsp(0x6C,0); dsp(0x5C,0); note(4,0x800); note(5,0x1000); note(6,0x1400); note(7,0xC00); fx=P(0xF5); P(0xF4)=0x55;
	for (;;) { while (!P(0xFD)); /* 60 times a second */
		if (P(0xF5)!=fx) { fx=P(0xF5); note(7,0x800+((u16)(fx&7)<<8)); dsp(0x4C,0x80); }
		i=P(0xF4); if (i==2) { if (on) dsp(0x5C,0x7F); on=0; } else if (i==1&&!on) { on=1; beat=0; }
		if (!on) continue; b=beat&7; s=beat>>3; if (!b) { k=0x43; note(0,tune[s]); note(1,tune[s]+4); note(2,tune[s]<<1); if (s&1) k&=~2; if (!(s&1)) k|=4; if (!(s&3)) { note(3,bass[s>>2]); k|=0x18; } if ((s&3)==2) k|=0x28; dsp(0x4C,k); }
		beat=beat+1; }
}
