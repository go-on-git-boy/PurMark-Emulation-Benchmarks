/* cd.h : the CD unit: loading into the Arcade Card while the title stands, then music from the disc */
#include "disc.h"
#include "needs.h"
static u32 check; extern ZP u8 sum_[2]; void sector(void); void ram8(u8);
static u8 od[10];
#define PH (P8(0x1800)&0xF8)
static void cd_put(u8 v) { while (PH!=0xD0); P8(0x1801)=v; P8(0x1802)|=0x80; while (P8(0x1800)&0x40); P8(0x1802)&=0x7F; }
static u8 cd_ack(void) { u8 v=P8(0x1801); P8(0x1802)|=0x80; while (P8(0x1800)&0x40); P8(0x1802)&=0x7F; return v; }
static void cd_reset(void) { volatile u16 k; P8(0x1804)|=2; for (k=0;k<400;k++); P8(0x1804)&=0xFD; for (k=0;k<400;k++); P8(0x1802)=0; }
static void cd_order(u8 n) { u8 i; if (P8(0x1800)&0x80) cd_reset(); P8(0x1801)=0x81; P8(0x1800)=0x81; for (i=0;i<n;i++) cd_put(od[i]); }
static u8 cd_end(void) { u8 r; while (PH!=0xD8); r=cd_ack(); while (PH!=0xF8); cd_ack(); while (P8(0x1800)&0x80); return r; }
static void lba(u8 at,u32 v) { od[at]=(u8)(v>>16); od[at+1]=(u8)(v>>8); od[at+2]=(u8)v; }
static void none(u8 a,u8 b) { u8 i; for (i=0;i<10;i++) od[i]=0; od[0]=a; od[1]=b; }
/* music: the head goes to the place and waits, then plays up to the other place. In sectors, 75 a second */
static void cd_seek(u16 from) { none(0xD8,0); lba(3,MUSIC+from); cd_order(10); cd_end(); }
static void cd_play(u16 to) { none(0xD9,3); lba(3,MUSIC+to); cd_order(10); cd_end(); }
#define AT(n) ((u16)(((u32)(240+(n)*630)*75*1000)/59826))
static void music(u8 n) { if (PART>=0) { cd_seek(AT(PART)); cd_play(AT(PART+1)); } else if (n==0) cd_play(AT(4)); }
/* the Arcade Card's first way in: from this place on, one byte after the other */
static void card(u32 a) { P8(0x1A09)=0x11; P8(0x1A07)=1; P8(0x1A08)=0; P8(0x1A05)=0; P8(0x1A06)=0; P8(0x1A02)=(u8)a; P8(0x1A03)=(u8)(a>>8); P8(0x1A04)=(u8)(a>>16); }
/* the small bar at the top right, as in the scenes: three figures of 16 by 16 points at the end of the picture memory */
#define BARAT 0x7D00
static void bar(u8 full) { u8 i,p,y; for (i=0;i<3;i++) for (p=0;p<4;p++) { at(BARAT+i*64+p*16); for (y=0;y<16;y++) { u16 f=i==2?0xFFFC:0xFFFF,g=0; u8 k; if (y>4||p>1) f=0; else if (y&&y<4) { for (k=0;k<16;k++) { u8 x=i*16+k; if (x>=1&&x<=full) g|=0x8000>>k; } } word(p==0?f&~g:p==1?g:0); } } }
static void bar_on(void) { u8 i; at(0x7F00); for (i=0;i<64;i++) { word(i<3?13+64:0); word(i<3?200+32+i*16:0); word(i<3?(BARAT>>5)+i*2:0); word(i<3?0x8F:0); }
	P8(0x402)=0xF1; P8(0x403)=1; P8(0x404)=(1<<3|0<<6|1)&255; P8(0x405)=(1<<3|0<<6|1)>>8; P8(0x404)=(u8)(7<<3|6<<6|1); P8(0x405)=(7<<3|6<<6|1)>>8; }
static void read(u16 from,u16 n,u8 show) { u16 i,all=from; u8 was=0;
again:	card((u32)from<<11); sum_[0]=sum_[1]=0; for (i=0;i<n;i++) { if (!(u8)i) { if (i&&cd_end()) goto bad; none(8,0); lba(1,CARD+from+i); od[4]=n-i>=256?0:(u8)(n-i); cd_order(6); } sector(); if (show) { u8 f=(u8)(((u32)i*44+n/2)/n); if (f!=was) bar(was=f); } }
	if (!cd_end()) return; bad: goto again; }
static void begin(const Scene*,u8); static void on(u8); static void vsync(void);
static void disc_in(void) { u16 s; P8(0x1802)=0; P8(0x180F)=0; P8(0x180D)=0x80; P8(0x180D)=0;
	if (P8(0x1AFE)!=0x10||P8(0x1AFF)!=0x51) { u16 i; u8 k; /* there is no Arcade Card: say so and stop */
		for (i=0;i<2048;i++) { if (!(i&63)) at(i); word(i>=896&&i<960&&(i&63)<32?256+(i&31):i>=960&&i<1024&&(i&63)<32?288+(i&31):320); }
		at(4096); for (i=0;i<65;i++) { for (k=0;k<8;k++) word(i<64?needs[i*8+k]:0); for (k=0;k<8;k++) word(0); }
		P8(0x402)=0; P8(0x403)=0; P8(0x404)=0; P8(0x405)=0; P8(0x404)=GOLD&255; P8(0x405)=GOLD>>8; reg(5,0x80); for (;;); }
	read(0,FIRST,0); s=(u16)sum_[1]<<8|sum_[0]; check^=s^SUM1; begin(&scenes[0],0); bar(0); bar_on(); vsync(); reg(5,0xC8);
	read(FIRST,CARDS-FIRST,1); s=(u16)sum_[1]<<8|sum_[0]; check^=(u32)(u16)(s^SUM2)<<16; vsync(); reg(5,0x88); cd_seek(0); }
