/* plat.c : screen, clock and sound of the Jupiter Ace */
#include "plat.h"
#include "letters.h"
#define VRAM ((u8*)0x2400)
#define SIGNS ((u8*)0x2C00)
volatile u16 tick; u16 half; static u8 play,beat; void copy_out(void); void tone(void);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void look(u8 k) { static u8 made; u8 i,j; k; memset(VRAM,32,768); if (made) return; made=1; memset(SIGNS,0,1024); for (i=0;i<16;++i) for (j=0;j<8;++j) SIGNS[(u16)i*8+j]=j<4?(i&1?0xF0:0)|(i&2?15:0):(i&4?0xF0:0)|(i&8?15:0); memcpy(SIGNS+264,FONT,sizeof FONT); }
static const u16 NOTE[8]={474,398,316,266,355,298,237,199};	/* half waves in steps of 26 clocks */
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the loudspeaker needs the processor: a short note after every picture */
void song(u8 on) { play=on; beat=0; }
void hush(void) { play=0; }
void type(u8 x,u8 y,const char* t) { u8* d=VRAM+(u16)y*32+x; while (*t) *d++=*t++; }
void gauge(u8 n) { u8* d=VRAM+23*32+15; ++n; while (n--) *d++=15; }
