/* plat.c : picture, clock and sound of the VG 5000. The picture chip (EF9345) has a memory of its own: signs at 0000, what they are at 0800, their colours at 1000, our own shapes (numbers 64 to 127) at 1800 */
#include "plat.h"
__sfr __at 0x8F NUMBER; __sfr __at 0xCF VALUE; __sfr __at 0xAF SPEAKER;
volatile u16 tick;
void copy_out(void);
static u8 play,beat; static u16 due;
static const u8 TUNE[8]={98,82,65,55,73,62,49,41};
static void put(u8 r,u8 v) { NUMBER=r; VALUE=v; }
static void ready(void) { NUMBER=0; while (VALUE&0x80); }
static void run(u8 c) { put(8,c); ready(); }
static void set(u8 r,u8 v) { put(1,v); run(0x80|r); }	/* one of the chip's own settings */
static u8 block; static void place(u8 x,u8 y) { put(6,y|(block&4)<<3); put(7,x|(block&1)<<7|(block&2)<<5); }
static void byte(u8 v) { put(1,v); run(0x31); }
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
/* bands of lines and their colours, letters times 16 + paper: 0 black, 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 light blue, 7 white */
static const u8 LOOK[5][9]={ {10,0x74,13,0x20,0,0,0,0,0},{6,0x74,2,0x64,15,0x20,0,0,0},{10,0x64,5,0x24,8,0x30,0,0,0},{9,0x70,6,0x60,8,0x30,0,0,0},{2,0x34,22,0x70,0,0,0,0,0} };
void look(u8 k) { const u8* q=LOOK[k]; u8 y=8,n,x,c; hush();
	for (n=*q++,c=*q++;y<32;++y) { if (!n) { n=*q++; c=*q++; if (!n) { n=9; c=0x70; } } --n; if (y==31) c=0x70;
		put(0,1); put(2,k<4&&y<31?0x80:0); put(3,c); put(1,k<4&&y<31?64:32); place(0,y); for (x=40;x;--x) run(1); } block=0; }
void setup(void) { u8 y,x,i,n; tick=0; block=0; ready(); set(1,0x10); set(2,0x00); set(3,0x27); set(4,0x03); set(7,0x08);
	block=3; for (n=0;n<64;++n) for (i=0;i<10;++i) { x=i<3?n>>4:i<7?n>>2:n; x=(x&2?0x0F:0)|(x&1?0xF0:0); y=16+(n>>2); place((n&3)|i<<2,y); byte(x); } block=0; }
void show(void) { u8 p,n; copy_out(); if (play) { p=TUNE[(beat>>2^beat<<1)&7]; ++beat; for (n=(u8)(5000/16/p)*2;n;--n) { SPEAKER=n&1?8:0; for (due=p>>1;due;--due); } } }	/* the sound needs the processor: a short note after every picture */
void song(u8 on) { play=on; beat=0; }
void hush(void) { play=0; }
void type(u8 x,u8 y,const char* t) { place(x,y+8); while (*t) byte(*t++); }
void gauge(u8 a) { if (a<16) { put(0,1); put(1,32); put(2,0); put(3,0x07); place(20,31); do run(1); while (a--); } }
