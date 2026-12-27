/* console_gb.c : Game Boy. Tiles 0 to 254 at 0x8000, the spark at 255, map at 0x9800 */
#define IO(a) (*(volatile u8*)(0xFF00+(a)))
#ifndef BANK_FILM
#define BANK_FILM 2
#endif
extern const u8* g_ptr; extern u8* g_to; extern u8 g_len; void out4(void); void out1(void);
volatile u16 ticks; static u16 fbank,mbank; static volatile u8 mon; static const u8* mp;
#define SWITCH(b) { *(volatile u8*)0x2000=(u8)(b); *(volatile u8*)0x3000=(b)>>8; }
void music_irq(void) { u8 n; if (!mon) return; SWITCH(mbank); n=*mp; if (n==255) { ++mbank; SWITCH(mbank); mp=(const u8*)0x4000; n=*mp; } if (n==254) { mon=0; IO(0x26)=0; } else { mp++; for (;n;n-=2) { u8 r=*mp++; IO(r)=*mp++; } } SWITCH(fbank); }
void con_start(void) { u16 n; u8 i; while (IO(0x44)<145) ; IO(0x40)=0; for (n=0;n<0x2000;n++) *(u8*)(0x8000+n)=0; for (i=0;i<4;i++) *(u8*)(0x8FF4+i)=0x18; for (i=0;i<160;i++) *(u8*)(0xFE00+i)=0; IO(0x42)=IO(0x43)=0; IO(0x48)=0x00; IO(0x47)=0; IO(0x4A)=144; fbank=BANK_FILM; SWITCH(fbank);
	IO(0x26)=0x80; IO(0x24)=0x77; IO(0x25)=0xFF; IO(0x1A)=0; for (i=0;i<16;i++) IO(0x30+i)=i<8?0xFF:0; IO(0x1A)=0x80; IO(0x0F)=0; IO(0xFF)=1; IO(0x40)=0x93; __asm__("ei"); }
static u8 shades; void con_screen(u8 on) { IO(0x47)=on?shades:0xFF; }
void con_colors(const u8* p) { (void)p; shades=0xE4; } /* make.py: number 0 is white, 3 black */
void con_wait(void) { u8 t=(u8)ticks; while ((u8)ticks==t) ; }
void con_music(void) { mbank=1; mp=(const u8*)0x4000; mon=1; }
const u8* con_film(unsigned long at) { u16 b=BANK_FILM+(u16)(at>>14); __critical { fbank=b; SWITCH(b); } return (const u8*)(0x4000|((u16)at&0x3FFF)); }
const u8* con_next_bank(void) { __critical { ++fbank; SWITCH(fbank); } return (const u8*)0x4000; }
void con_tiles(u16 slot,const u8* d,u8 n) { g_to=(u8*)(0x8000+(slot<<4)); g_ptr=d; g_len=n<<2; out4(); }
void con_map(u16 at,const u8* d,u8 n) { g_to=(u8*)(0x9800+at); g_ptr=d; g_len=n; out1(); }
#define FAST_MAP
#define FAST_TILES
const u8* g_map(const u8* p); const u8* g_tiles(const u8* p); /* sdcc: de in, bc back */
#define con_film_map g_map
#define con_film_tiles g_tiles
void con_sparks(void) { u8 i,y,*o=(u8*)0xFE00; for (i=0;i<NB;i++) { y=yh[i]; *o++=life[i]?(u8)((y>>1)+(y>>3)+(y>>5)+16):0; *o++=xh[i]+4; *o++=255; *o++=0; } }
