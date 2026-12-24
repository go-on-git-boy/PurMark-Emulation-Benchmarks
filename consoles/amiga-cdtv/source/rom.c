/* the start program for the Commodore CDTV: it finds the file BENCH on the disc, loads it to 400 and starts it. Written from scratch, no part of Commodore's system */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned long u32;
#define COLOUR(v) (*(volatile u16*)0xDFF180=(v))
#define D8(o) (*(volatile u8*)(0xE90000+(o)))
#define D16(o) (*(volatile u16*)(0xE90000+(o)))
#define D32(o) (*(volatile u32*)(0xE90000+(o)))
static void wait(u32 n) { while (n--) (void)*(volatile u8*)0xBFE001; }
static void fail(u16 c) { for (;;) { COLOUR(c); wait(100000); COLOUR(0); wait(100000); } }
static void order(const u8* c) { u16 i; D8(0xB3)=0xFC; for (i=0;i<7;++i) { D8(0xA1)=c[i]; wait(100); } D8(0xB3)=0xFF; wait(20000); }
/* N sectors from AT on to TO: the drive is told which, then the DMA chip fetches them */
static u16 load(u32 at,u16 n,u8* to) { u8 c[7]; u32 t; c[0]=2; c[1]=at>>16; c[2]=at>>8; c[3]=at; c[4]=n>>8; c[5]=n; c[6]=0; D16(0xE4)=0; D8(0x43)=0x90; order(c); D32(0x80)=(u32)n*1024; D32(0x84)=(u32)to; D16(0xE0)=0; COLOUR(0x024); for (t=0;t<8000000;++t) if (D8(0x41)&0x20) break; D16(0xE2)=0; D16(0xE4)=0; COLOUR(0x012); return t<8000000; }
static u32 be(const u8* p) { return (u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3]; }
static const u8 SIZE[7]={0x84,0,8,0,0,0,0}; /* 2048 bytes a sector */
void rom_main(void) { u8 *t=(u8*)0xF0000,*s; u16 i,k; u32 at,n; COLOUR(0x012); *(volatile u8*)0xE8004A=0x90; *(volatile u8*)0xE80048=0xE9; wait(1000); D8(0xBD)=0; D8(0xB9)=0xFF; D8(0xB3)=0xFF; wait(1000000); order(SIZE); /* the drive needs a moment to find the disc */
	for (i=0;i<2048;++i) t[i]=0; for (k=0;k<5;++k) { if (load(16,1,t)&&t[1]=='C'&&t[2]=='D') break; wait(700000); } if (k==5) fail(0xFF0); at=be(t+162); if (!load(at,1,t)) fail(0xF0F);
	for (i=0;i<2048&&t[i];i+=t[i]) { s=t+i; if (s[33]=='B'&&s[34]=='E'&&s[35]=='N'&&s[36]=='C'&&s[37]=='H') { at=be(s+6); n=be(s+14); if (!load(at,(n+2047)>>11,(u8*)0x400)) fail(0x0FF); D8(0x43)=0; COLOUR(0); ((void(*)(void))0x400)(); } } fail(0xFFF); }
