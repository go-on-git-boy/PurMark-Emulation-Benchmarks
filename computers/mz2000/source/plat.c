/* plat.c : screen, clock and sound of the Sharp MZ-2000 and MZ-80B */
#include "plat.h"
volatile u16 tick; extern u16 half; extern u8 older; extern u8 old[5504];
void draw_init(void); void copy_out(void); void outp(u8 port,u8 v); void fill(u8 lines,u8 v); void tone(void); void poll(void);
#define SEE outp(0xE8,0x80|wide)	/* the screen memory lies over C000 to FFFF */
#define HIDE outp(0xE8,wide)
static u8 wide,all; static u16 note_;
u16 now(void) { poll(); return tick; }
void blank(void) { u8 b; SEE; if (older) fill(64,0); else for (b=all?1:3;b<4;++b) { outp(0xF7,b); fill(64,0); } all=0; HIDE; memset(old,0,sizeof old); }
void look(u8 k) { k; blank(); }
void show(void) { SEE; copy_out(); HIDE; half=note_; tone(); }	/* the loudspeaker needs the processor: a short piece of the tune after every picture */
static const u16 PERIOD[12]={1178,1112,1050,991,935,883,833,786,742,701,661,624};
void voice(u8 n,u8 note,u8 loud) { u16 p; u8 o; if (n) return; if (note==255||loud<8) { note_=0; return; } p=PERIOD[note%12]; for (o=note/12;o;--o) p>>=1; note_=p; }
#define SIGN ((volatile u8*)0xC000)
void setup(void) { u8 i,k,a,b,c; u8* t=(u8*)0x9600;
	draw_init();
	for (i=0;;) { a=b=c=0; for (k=0;k<4;++k) { if (i&(u8)(128>>k)) a|=(u8)(3<<k*2); if (i&(u8)(8>>k)) b|=(u8)(3<<k*2); } for (k=0;k<8;++k) if (i&(u8)(128>>k)) c|=(u8)(1<<k); t[i]=a; t[256+i]=b; t[512+i]=c; if (!++i) break; }	/* here the lowest bit is on the left */
	wide=0; HIDE; *SIGN=0x55; SEE; *SIGN=0xAA; HIDE; older=*SIGN==0xAA; wide=older?0:0x20;	/* a MZ-80B has no screen memory at C000 */
	outp(0xE0,0x10); outp(0xE3,0);
	if (older) { outp(0xF4,2); outp(0xE8,0x80); memset((u8*)0xD000,0x20,0x1000); }
	else { outp(0xE8,0xE0); memset((u8*)0xD000,0x20,0x1000); outp(0xF4,0); outp(0xF5,15); outp(0xF6,7); outp(0xF7,3); }
	HIDE; all=1; blank(); if (!older) outp(0xF7,3); }
