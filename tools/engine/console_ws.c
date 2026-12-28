/* console_ws.c : WonderSwan Color (-DCOLOR) and WonderSwan. 224 x 144, one layer of 8 x 8 tiles, 16 lists of colours; the film is read from the cartridge in pieces of 64 KB at 0x2000:0.
   Colour: 1024 tiles of 4 bits in two banks, sent by the chip that copies from the cartridge; the recording is played by the sound's copy chip. Grey: 512 tiles of 2 bits, sent by the processor.
   Tile 511 is the spark. The screen keeps its own 75 pictures a second; the game's 60 steps come from the timer that counts lines (12000 a second),
   and every change on the screen waits for the pause between two pictures */
#include <i86.h>
#include <conio.h>
#define OUT(p,v) outp(p,v)
#define OUTW(p,v) outpw(p,v)
#define RAM(a) ((u8 __far*)MK_FP(0,a))
#define MAP_AT 0x1800
#define SPR_AT 0x1600
#define SPARK_TILE 511
#ifdef COLOR
#define TILE_AT(t) (0x4000+((u16)(t)<<5))
#define SH 5
#else
#define TILE_AT(t) (0x2000+((u16)(t)<<4))
#define SH 4
#endif
volatile u16 ticks,frames;
void idle(void);
#pragma aux idle = "sti" "hlt";
static u8 bank_,on_,spark_;
#ifndef COLOR
extern u16 spos_[2],sleft_[2]; /* the recording: there is no copy chip for sound, the line interrupt hands it over (start_ws.asm) */
#endif
static void copy(u16 to,const u8* from,u16 n) { u16 __far* d=(u16 __far*)MK_FP(0,to); const u16* s=(const u16*)from; n>>=1; while (n--) *d++=*s++; }
void con_start(void) { u16 i; OUT(0x00,0); OUT(0xB2,0);
#ifdef COLOR
	OUT(0x60,0xC0);
	for (i=0;i<0x100;i++) ((u16 __far*)MK_FP(0,0xFE00))[i]=0;
#endif
	for (i=0x1600;i<0x4000;i+=2) *(u16 __far*)MK_FP(0,i)=0;
	OUT(0x07,MAP_AT>>11); OUT(0x04,SPR_AT>>9); OUT(0x05,0); OUT(0x06,0); OUT(0x10,0); OUT(0x11,0); OUT(0x01,0);
	OUT(0x14,1);
#ifdef COLOR
	OUTW(0xA4,200);
#else
	OUTW(0xA4,LINES_A_SAMPLE);
#endif
	OUT(0xA2,0x03); OUT(0x91,0x09); OUT(0x90,0);
	OUT(0xB6,0xFF); OUT(0xB2,0xC0); }
void con_screen(u8 on) { on_=on; OUT(0x00,on?0x05:0); }
void con_wait(void) { static u16 seen; u16 f; while (ticks==seen) idle(); seen++; if ((u16)(ticks-seen)>1) seen=ticks; f=frames; while (frames==f) idle(); }
void con_colors(const u8* p) { u16 i;
#ifdef COLOR
	u16 __far* d=(u16 __far*)MK_FP(0,0xFE00); u8 best=0; u16 top=0; spark_=1; /* tile 511, colours of list 8 */
	for (i=0;i<256;i++) { u16 v=p[i*2]|(u16)p[i*2+1]<<8, r=v&15, g=v>>4&15, b=v>>8&15; d[i]=r<<8|g<<4|b; if (i>=128&&i<144&&i&15&&r+g+g+b>top) { top=r+g+g+b; best=i&15; } }
	{ u16 __far* t=(u16 __far*)MK_FP(0,TILE_AT(SPARK_TILE)); for (i=0;i<16;i++) t[i]=0; for (i=3;i<5;i++) { u8 k; for (k=0;k<4;k++) ((u8 __far*)t)[i*4+k]=best>>k&1?0x18:0; } }
#else
	/* the grey chip: 8 greys out of 16 (ports 0x1C on), then each of the 16 lists takes 4 of them (ports 0x20 on). Number 0 of a byte is white */
	u8 k; for (i=0;i<4;i++) OUT(0x1C+i,(u8)((15-(i*2)*15/7)|(15-(i*2+1)*15/7)<<4));
	for (i=0;i<16;i++) { u8 c[4]; for (k=0;k<4;k++) c[k]=p[i*4+k]&7; OUT(0x20+i*2,c[0]|c[1]<<4); OUT(0x21+i*2,c[2]|c[3]<<4); }
	{ u16 __far* t=(u16 __far*)MK_FP(0,TILE_AT(SPARK_TILE)); u8 n=1,top=0; for (i=49;i<64;i++) if (i&3&&(p[i]&7)>=top) { top=p[i]&7; n=i&3; spark_=(u8)(((i>>2)-8)<<1|1); } /* the lightest of the sprite lists whose number 0 is clear */
		for (i=0;i<8;i++) t[i]=0; t[3]=t[4]=(u16)((n&1?0x18:0)|(n&2?0x1800:0)); }
	OUT(0x01,p[0]&7);
#endif
}
const u8* con_film(unsigned long at) { bank_=(u8)(at>>16); OUT(0xC2,bank_); return (const u8*)MK_FP(0x2000,(u16)at); }
const u8* con_next_bank(void) { OUT(0xC2,++bank_); return (const u8*)MK_FP(0x2000,0); }
void con_tiles(u16 slot,const u8* d,u8 n) { u16 end; if (slot>=SPARK_TILE) slot++; end=slot+n;
	if (slot<SPARK_TILE&&end>SPARK_TILE) { con_tiles(slot,d,(u8)(SPARK_TILE-slot)); con_tiles(SPARK_TILE,d+((SPARK_TILE-slot)<<SH),(u8)(end-SPARK_TILE)); return; }
#ifdef COLOR
	if (FP_SEG(d)==0x2000) { OUTW(0x40,FP_OFF(d)); OUT(0x42,2); OUTW(0x44,TILE_AT(slot)); OUTW(0x46,(u16)n<<SH); OUT(0x48,0x80); return; }
#endif
	copy(TILE_AT(slot),d,(u16)n<<SH); }
void con_map(u16 cell,const u8* d,u8 n) { copy(MAP_AT+(cell<<1),d,(u16)n<<1); }
void con_music(void) {
#ifdef COLOR
	u32_ at=MUSIC_AT, n=MUSIC_BYTES; OUT(0x52,0); OUT(0x89,0x80); OUT(0x90,0x22); OUT(0x94,0x0F);
	OUTW(0x4A,(u16)at); OUT(0x4C,(u8)(at>>16)); OUTW(0x4E,(u16)n); OUT(0x50,(u8)(n>>16)); OUT(0x52,0x80|RATE_BITS);
#else
	_disable(); spos_[0]=0; spos_[1]=(u16)(MUSIC_AT>>4); sleft_[0]=(u16)MUSIC_BYTES; sleft_[1]=(u16)(MUSIC_BYTES>>16); OUT(0x89,0x80); OUT(0x90,0x22); OUT(0x94,0x0F); _enable();
#endif
}
/* the result page's words start in row 1: shown 4 lines higher, so the margins above and below are the same. The row that comes in at the bottom is the empty top row again */
#define SHIFT_PAGE
void con_shift(void) { u8 i; for (i=0;i<28;i++) *(u16 __far*)MK_FP(0,MAP_AT+18*64+i*2)=*(u16 __far*)MK_FP(0,MAP_AT+i*2); OUT(0x11,4); }
void con_sparks(void) { u8 i; u8 __far* s=RAM(SPR_AT); u8 n=0; for (i=0;i<NB;i++) if (life[i]) { u16 x=xh[i],y=yh[i]; s[0]=(u8)SPARK_TILE; s[1]=spark_; /* tile 511 and its list of colours */ s[2]=(u8)((y>>1)+(y>>3)+(y>>5)-4); s[3]=(u8)(x+(x>>2)+(x>>3)-4); s+=4; n++; }
	OUT(0x06,n); }
