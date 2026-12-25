/* plat.c : picture, time and sound of the Matra Alice 32 and 90. The picture chip (EF9345) has a memory of its own: signs at 0000, what they are at 0800, their colours at 1000, our own shapes (numbers 64 to 127) at 1800 */
#include "plat.h"
#define CHIP ((volatile u8*)0xBF20)	/* its eight registers, eight places further on they also start the command */
extern u16 tick,half;
#pragma zpsym("tick")
#pragma zpsym("half")
void copy_out(void); void poll(void); void tone(void);
u8 buf[SB*H];
static u8 play,beat,block,m,c,y; static u16 n; static u8 e; static const u8* q;
static const u8 NOTE[8]={143,119,95,80,106,89,71,60};	/* half waves in steps of 6 clocks */
static void ready(void) { while (CHIP[0]&0x80); }
static void run(u8 a) { CHIP[8]=a; ready(); }
static void set(u8 r,u8 v) { CHIP[1]=v; run(0x80|r); }	/* one of the chip's own settings */
static void place(u8 a,u8 b) { CHIP[6]=b|(block&4)<<3; CHIP[7]=a|(block&1)<<7|(block&2)<<5; }
static void byte(u8 v) { CHIP[1]=v; run(0x31); }
u16 now(void) { poll(); return tick; }
/* bands of lines and their colours, letters times 16 + paper: 0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white */
static const u8 LOOK[5][9]={ {10,0x74,12,0x20,0,0,0,0,0},{6,0x74,2,0x64,14,0x20,0,0,0},{10,0x64,5,0x24,7,0x30,0,0,0},{9,0x70,6,0x60,7,0x30,0,0,0},{2,0x34,20,0x70,0,0,0,0,0} };
void look(u8 k) { u8 x; hush(); q=LOOK[k]; m=0;
	for (y=8;y<32;++y) { if (!m) { m=*q++; c=*q++; if (!m) { m=9; c=0x70; } } --m; x=k<4&&y<30;
		CHIP[0]=1; CHIP[2]=x?0x80:0; CHIP[1]=x?64:32; place(0,y); for (e=40;e;--e) { CHIP[3]=y<30&&(k>3||e>4&&e<37)?c:0x70; run(1); } if (!(y&3)) poll(); } block=0; }
static void shapes(void) { u8 x,i; for (n=0;n<64;++n) for (i=0;i<10;++i) { x=i<3?n>>4:i<7?n>>2:n; x=(x&2?0x0F:0)|(x&1?0xF0:0); place((n&3)|i<<2,16+(n>>2)); byte(x); } }
void setup(void) { ready(); set(1,0x10); set(2,0x00); set(3,0x27); set(4,0x03); set(7,0x08); block=3; shapes(); block=0; }
void show(void) { copy_out(); if (play) { half=NOTE[(beat>>2^beat<<1)&7]; ++beat; tone(); } }	/* the loudspeaker needs the processor: a short note after every picture */
void type(u8 x,u8 l,const char* t) { place(x,l+8); while (*t) byte(*t++); }
void gauge(u8 a) { if (a<16) { CHIP[0]=1; CHIP[1]=32; CHIP[2]=0; CHIP[3]=0x07; place(20,31); do run(1); while (a--); } }
void song(u8 on) { beat=0; play=on; }
void hush(void) { play=0; }
