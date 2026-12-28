/* sub.c : the program of the CD unit's processor. It plays the music from the disc, plays CROWD's voice on the unit's sound chip,
   and lets the unit's picture chip turn and scale a floor of 320 by 144 points 150 times in every scene. That picture is not shown: it goes into the SAME RUN CHECK */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32;
#include "cdunit.h"
#include "build/gensub.h"
#define R8(a) (*(volatile u8*)(0xFF8000+(a)))
#define R16(a) (*(volatile u16*)(0xFF8000+(a)))
#define WORD 0x80000
/* ---- the CD drive. It is told what to do 75 times a second */
static volatile u8 want[10]; static volatile u16 send; /* how often the order in want is still to be sent */
static volatile u8 waits,late; static void voice_go(void);
void drive(void) { /* CROWD: the voice starts when the music does, which the drive shows by its bit for "not sound": first set, then clear */
	if (waits==1&&((R8(0x36)&1)||++late>75)) waits=2; else if (waits==2&&(!(R8(0x36)&1)||late>75)) { waits=0; voice_go(); }
	u8 sum=0; const u8 zero=0; for (u16 i=0;i<8;i+=2) { u8 a=send?want[i]:zero,b=send?want[i+1]:zero; R16(0x42+i)=a<<8|b; sum+=a+b; } if (send) --send; R16(0x4A)=~sum&15; /* the last word starts the order */ }
static void order(u8 what,u16 sector) { /* sector: from the start of the music track */
	u32 s=sector+MUSIC_AT+150; u16 m=s/4500,sec=s/75%60,f=s%75; __asm__ volatile("move.w #0x2700,%sr");
	want[0]=what; want[1]=0; want[2]=m/10; want[3]=m%10; want[4]=sec/10; want[5]=sec%10; want[6]=f/10; want[7]=f%10; want[8]=0; send=1; __asm__ volatile("move.w #0x2000,%sr"); }
/* ---- the sound chip: one voice that plays out of a ring of 32 KB, filled a piece of 4 KB at a time */
#define PCM(r,v) (*(volatile u8*)(0xFF0001+(r)*2)=(v))
#define PLAYS (*(volatile u8*)0xFF0023) /* voice 0: upper byte of the place it plays */
static void pause_(void) { for (volatile u8 i=0;i<6;++i); }
static u32 from; static u16 next_; static u8 voice_on;
static void piece(u16 b) { PCM(7,0x80|b); pause_(); volatile u8* o=(volatile u8*)0xFF2001; const u8* p=(const u8*)FART_AT+from;
	u16 n=from<FART_BYTES?FART_BYTES-from<4096?FART_BYTES-from:4096:0; for (u16 i=0;i<n;++i,o+=2) *o=*p++; for (u16 i=n;i<4096;++i,o+=2) *o=0; from+=4096; if (b==7) *(volatile u8*)(0xFF2001+4095*2)=0xFF; }
static void voice_stop(void) { voice_on=0; PCM(8,0xFF); }
static void voice_ready(void) { voice_stop(); from=0; for (u16 b=0;b<8;++b) piece(b); next_=0; }
static void voice_go(void) { PCM(7,0xC0); pause_(); PCM(0,FART_LOUD); PCM(1,0xFF); PCM(2,FART_RATE*2048UL/32552&255); PCM(3,FART_RATE*2048UL/32552>>8); PCM(4,0); PCM(5,0); PCM(6,0); pause_(); PCM(8,0xFE); voice_on=1; }
static void voice(void) { if (!voice_on) return; u16 at=PLAYS>>4&7; if (at!=next_) { piece(next_); next_=next_+1&7; } if (from>FART_BYTES+32768UL) voice_stop(); }
/* ---- the picture chip */
static inline s16 sn(u16 a) { return SINE[a&1023]; }
static inline s32 mul_(s16 a,s16 b) { s32 r=a; __asm__("muls.w %1,%0":"+d"(r):"d"(b)); return r; }
#define H_ 144
#define W_ 320
#define STAMPS 64
#define MAP_AT 0x20000
#define TRACE 0x28200
#define IMAGE 0x30000
static void floor_in(u16 n) { /* 64 pieces of 32 by 32 points, and a ground of 128 by 128 of them */
	volatile u16* s=(volatile u16*)(WORD+512); u16 r=n*7919+1; for (u16 k=1;k<STAMPS;++k) for (u16 i=0;i<256;++i) { r^=r<<7; r^=r>>9; r^=r<<8; u16 c=(k+(i>>5)+n)&15; /* shifts and sums only: a division would take this processor far longer */ *s++=(r&7)?(c<<12|c<<8|c<<4|c):r>>3; }
	volatile u16* m=(volatile u16*)(WORD+MAP_AT); u16 row=n; for (u16 y=0;y<128;++y) { u16 k=row; for (u16 x=0;x<128;++x) { *m++=(k+1)*4; k+=5; if (k>=STAMPS-1) k-=STAMPS-1; } row+=3; if (row>=STAMPS-1) row-=STAMPS-1; } }
static void floor_(u16 step,u16 last) { /* the last one of a scene lies straight and in its own size: turned pictures differ by single points between emulators */ u16 a=last?0:step*7+(sn(step*5)>>6); s16 zoom=last?2048:2300+(sn(step*6+256)>>3),cx=mul_(zoom,sn(a+256))>>14,sx=mul_(zoom,sn(a))>>14;
	s32 U=((s32)(2048+(sn(step*3)>>7))<<11)-mul_(160,cx)+mul_(72,sx),V=((s32)(2048+(sn(step*4+256)>>7))<<11)-mul_(160,sx)-mul_(72,cx); u32 d=(u32)(u16)cx<<16|(u16)sx,*t=(u32*)(WORD+TRACE);
	for (s16 i=0;i<H_;++i) { *t++=(U<<8&0xFFFF0000)|((u32)V>>8&0xFFFF); *t++=d; U-=sx; V+=cx; }
	while (R16(0x58)&0x8000); R16(0x58)=7; R16(0x5A)=MAP_AT>>2; R16(0x5C)=H_/8-1; R16(0x5E)=IMAGE>>2; R16(0x60)=0; R16(0x62)=W_; R16(0x64)=H_; R16(0x66)=TRACE>>2; }
void main(void) {
	R8(3)&=~4; /* the shared memory in one piece */ R16(0x34)=0x4000; R8(0x37)=4; R16(0x32)=1<<4; voice_stop(); u16 last=R16(0x10); R16(0x22)=0; R16(0x20)=0x1234; __asm__ volatile("move.w #0x2000,%sr");
	u16 scene=0,done=DRAWINGS; u32 sum=0;
	for (;;) { voice(); (void)R16(0x0C); /* the stop watch, so that this loop is not taken for one that only waits */
		u16 c=R16(0x10); if (c!=last) { last=c; u16 what=c&255,part=R16(0x12);
			if (what==CD_PLAY) { voice_stop(); order(3,PART_AT[part]); }
			if (what==CD_SCENE) { /* the drive is told first: it takes a moment to get there */ scene=part; R16(0x22)=0; R16(0x14)=0; voice_stop(); order(3,PART_AT[part+1]-LEAD); if (part==2) voice_ready(); waits=part==2; late=0; floor_in(part); done=0; sum=0; }
			if (what==CD_STOP) { voice_stop(); waits=0; order(1,0); } }
		if (done<DRAWINGS&&R16(0x14)>=done*(600/DRAWINGS)&&!(R16(0x58)&0x8000)) { floor_(done*(600/DRAWINGS),done==DRAWINGS-1); if (++done==DRAWINGS) { while (R16(0x58)&0x8000) voice(); const volatile u32* p=(const u32*)(WORD+IMAGE); for (u16 i=0;i<40*H_/8;++i,p+=8) sum=(sum<<1|sum>>31)^*p; R16(0x24)=sum>>16; R16(0x26)=sum; R16(0x22)=scene+1; } } } }
