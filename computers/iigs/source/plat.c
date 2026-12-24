/* plat.c : colours and sound of the Apple IIGS */
#include "plat.h"
#define REG(a) (*(volatile u8*)(a))
/* the colours of each scene: so many lines, colour of the paper, colour of the points (red, green, blue, 4 bits each) */
static const u16 BANDS[5][43]={
 {30,0x24A,0xFFF, 14,0x35B,0xFFF, 14,0x46C,0xFFF, 14,0x57D,0xFFF, 12,0x69E,0x013, 10,0x9CE,0x041, 16,0x360,0xBE5, 20,0x250,0xAE4, 28,0x140,0x8D3, 16,0x130,0x6B2, 26,0,0xFD4, 0},
 {26,0x24A,0xFFF, 16,0x36C,0xFFF, 14,0x58D,0xFFF, 12,0x8BE,0x041, 10,0xACE,0x041, 14,0x250,0xBD6, 22,0x240,0x9C5, 60,0x130,0x8D3, 26,0,0xFD4, 0},
 {30,0x219,0xFD8, 20,0x42B,0xFE8, 20,0x63C,0xFFF, 20,0x85D,0xFFF, 20,0xA8E,0xFFF, 48,0x035,0x7EF, 4,0x030,0x7E4, 12,0x400,0xE95, 26,0,0xFD4, 0},
 {30,0x002,0xCCF, 24,0x112,0xCCF, 20,0x213,0xFC8, 26,0x313,0xFA5, 20,0x212,0xFC8, 24,0x111,0xCCD, 30,0x222,0xCCC, 26,0,0xFD4, 0},
 {28,0x24A,0xFD4, 172,0,0xFFF, 0} };
void put(u16 to,u8 v); void copy_out(void);	/* into bank E1 */
#pragma zpsym("gc")
void show(void) { copy_out(); }
void blank(void) { clear_to(PH+HUDH); }
void look(u8 k) { const u16* b=BANDS[k>4?4:k]; u8 line_no=0,pal=0,n; while (*b) { n=(u8)b[0]; put(0x9E00+pal*32,(u8)b[1]); put(0x9E01+pal*32,(u8)(b[1]>>8)); put(0x9E1E+pal*32,(u8)b[2]); put(0x9E1F+pal*32,(u8)(b[2]>>8)); for (;n&&line_no<200;--n) { put(0x9D00+line_no,pal); ++line_no; } ++pal; b+=3; } }
static void wait_(void) { while (REG(0xC03C)&128); }
static void doc(u8 r,u8 v) { wait_(); REG(0xC03C)=0x0F; REG(0xC03E)=r; REG(0xC03D)=v; }
static void ram(u16 a,u8 v) { wait_(); REG(0xC03C)=0x4F; REG(0xC03E)=(u8)a; REG(0xC03F)=a>>8; REG(0xC03D)=v; }
/* 92.5 a second for note 0, a wave of 256 bytes read by a chip with 8 voices on */
static const u16 FREQ[52]={135,144,152,161,171,181,192,203,215,228,241,256,271,287,304,322,341,362,383,406,430,456,483,511,542,574,608,644,683,723,766,812,860,911,965,1023,1084,1148,1216,1289,1365,1446,1532,1623,1720,1822,1930,2045,2167,2296,2432,2577};
static u8 was[3];
void voice(u8 n,u8 note,u8 loud) { u16 f; if (note==255) { doc(0x40+n,0); was[n]=255; return; } if (was[n]!=note) { was[n]=note; f=FREQ[note>51?51:note]; doc(n,(u8)f); doc(0x20+n,f>>8); } doc(0x40+n,loud<<3); }
void drum(u8 a) { doc(0x43,a?90:0); }
void setup(void) { u16 i; u8 r=1; for (i=0;i<256;++i) { ram(i,i<96?0xB0:0x50); r=r&1?(r>>1)^0xB8:r>>1; ram(256+i,(r&0x7F)|0x40); }
	for (i=0;i<4;++i) { doc(0x40+(u8)i,0); doc(0x80+(u8)i,i==3); doc(0xC0+(u8)i,0); doc((u8)i,0); doc(0x20+(u8)i,i==3?2:1); doc(0xA0+(u8)i,0); was[i==3?0:i]=255; } doc(0xE1,14); }
