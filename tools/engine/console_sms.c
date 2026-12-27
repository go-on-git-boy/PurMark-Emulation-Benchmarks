/* console_sms.c : Master System. Tiles 0 to 446 at 0x0000, map at 0x3800, sprites at 0x3F00 with their tile at 447 */
__sfr __at 0xBE VDATA; __sfr __at 0xBF VCTRL; __sfr __at 0x7F PSG;
#define SLOT1 (*(volatile u8*)0xFFFE)
#define SLOT2 (*(volatile u8*)0xFFFF)
#ifndef BANK_FILM
#define BANK_FILM 2
#endif
extern const u8* g_ptr; extern u16 g_len; void out32(void); void outfast(void);
volatile u16 ticks; static u8 fbank,mon,mbank; static const u8* mp;
void music_irq(void) { u8 n; if (!mon) return; n=*mp; if (n==255) { SLOT1=++mbank; mp=(const u8*)0x4000; n=*mp; } if (n==254) { mon=0; PSG=0x9F; PSG=0xBF; PSG=0xDF; PSG=0xFF; return; } mp++; while (n--) PSG=*mp++; }
static void vaddr(u16 a) { __asm__("di"); VCTRL=(u8)a; VCTRL=a>>8; __asm__("ei"); }
static void vreg(u8 r,u8 v) { __asm__("di"); VCTRL=v; VCTRL=0x80|r; __asm__("ei"); }
void con_start(void) { static const u8 rg[11]={0x06,0xA0,0xFF,0xFF,0xFF,0xFF,0xFF,0,0,0,0xFF}; u8 i; u16 n; VCTRL; for (i=0;i<11;i++) vreg(i,rg[i]); PSG=0x9F; PSG=0xBF; PSG=0xDF; PSG=0xFF; vaddr(0x4000); for (n=0x4000;n;n--) VDATA=0;
	vaddr(0x4000|447*32+12); for (i=0;i<8;i++) VDATA=0x18; /* a spark: a small square in colour 15 of the sprites */ vaddr(0x7F00); VDATA=0xD0; }
void con_screen(u8 on) { vreg(1,on?0xE0:0xA0); }
void con_colors(const u8* p) { u8 i; vaddr(0xC000); for (i=0;i<16;i++) VDATA=p[i]; for (i=0;i<16;i++) VDATA=i==8||i==15?0x0F:p[i]; }
void con_wait(void) { u8 t=(u8)ticks; while ((u8)ticks==t) ; }
void con_music(void) { SLOT1=mbank=1; mp=(const u8*)0x4000; mon=1; }
const u8* con_film(unsigned long at) { fbank=BANK_FILM+(u8)(at>>14); SLOT2=fbank; return (const u8*)(0x8000|((u16)at&0x3FFF)); }
const u8* con_next_bank(void) { SLOT2=++fbank; return (const u8*)0x8000; }
void con_tiles(u16 slot,const u8* d,u8 n) { vaddr(0x4000|slot<<5); g_ptr=d; g_len=(u16)n<<5; out32(); }
void con_map(u16 cell,const u8* d,u8 n) { vaddr(0x7800+(cell<<1)); g_ptr=d; g_len=n<<1; outfast(); }
#define FAST_MAP
#define FAST_TILES
const u8* g_tiles(const u8* p);
#define con_film_tiles g_tiles
const u8* g_map(const u8* p); /* sdcc: hl in, de back */
#define con_film_map g_map
void con_sparks(void) { u8 i,y; vaddr(0x7F00); for (i=0;i<NB;i++) { y=yh[i]; VDATA=life[i]?(u8)(y-(y>>3)-4):0xE0; } VDATA=0xD0; vaddr(0x7F80); for (i=0;i<NB;i++) { y=xh[i]; VDATA=y+(y>>1)+(y>>4); VDATA=447-256; } }
