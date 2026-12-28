/* console_ngpc.c : Neo Geo Pocket Color. 160 x 152, two planes of tiles (0x9000 in front, 0x9800 behind), 16 lists of 3 colours each and one behind both,
   512 tiles at 0xA000, 64 sprites. The film's pictures write both planes; its map places 0 to 1023 are the front one, 1024 on the back one.
   Tile 0 is empty, 501 the spark, 502 to 510 the time bar. Sound: the recording, fed to the two 8 bit converters by the processor's copying machine (start_ngpc.s).
   The film lies in the cartridge in pieces of 64 KB; sdcc's pointers have 16 bits, so only the assembler part reads it.
   MONO: the first Neo Geo Pocket. Same machine, but 8 greys, two lists of 3 greys for each plane and for the sprites; bit 13 of a map entry and bit 5 of a sprite's second byte say which list */
#define RAM8(a) (*(volatile u8*)(a))
#define RAM16(a) (*(volatile u16*)(a))
#define OWN_RESULTS
#undef DARK_TICKS
#define DARK_TICKS 3 /* the first picture is there at once: a cut, as on the Dreamcast */
#define FAST_TILES
#define FAST_MAP
#define SPARK_TILE 501
#define BAR_TILE 502
#ifdef MONO
#define GOLD_PAL 1
#define BONE_PAL 0
#else
#define GOLD_PAL 3
#define BONE_PAL 2
#endif
#define CHECK_X 56
#define CHECK_Y 112
#define VERDICT_X 36
#define VERDICT_Y 124
volatile u16 ticks,snd_left; u16 fp_lo,fp_hi; static u8 bank_,nspr;
void snd_start(void); const u8* g_tiles(const u8* p); const u8* g_map(const u8* p);
#define con_film_tiles g_tiles
#define con_film_map g_map
static void seek(void) { u8 n=(u8)(FILM_BANK+bank_); fp_hi=n<32?0x20+n:0x80+n-32; }
const u8* con_film(unsigned long at) { bank_=(u8)(at>>16); fp_lo=(u16)at; seek(); return 0; }
const u8* con_next_bank(void) { bank_++; fp_lo=0; seek(); return 0; }
static void words(u16 to,const u8* p,u16 n) { do { RAM16(to)=p[0]|(u16)p[1]<<8; to+=2; p+=2; } while (--n); }
static void sprites_off(void) { u8 i=0; do { RAM8(0x8801+(u16)i*4)=0; } while (++i<64); }
static void sprite(u8 n,u16 tile,u8 x,u8 y,u8 pal) { u16 a=0x8800+(u16)n*4; RAM8(a+2)=x; RAM8(a+3)=y; RAM8(a)=(u8)tile;
#ifdef MONO
	RAM8(a+1)=(u8)(tile>>8)|0x18|(pal?0x20:0); }
#else
	RAM8(a+1)=(u8)(tile>>8)|0x18; RAM8(0x8C00+n)=pal; }
#endif
void con_start(void) { u16 i; u8 k,x;
	RAM8(0xB8)=0xAA; RAM8(0xB9)=0xAA; RAM8(0xA2)=0x80; RAM8(0xA3)=0x80;
	RAM8(0x8004)=0; RAM8(0x8000)=0xC0; RAM8(0x8002)=0; RAM8(0x8003)=0; RAM8(0x8005)=152; RAM8(0x8020)=0; RAM8(0x8021)=0; RAM8(0x8030)=0; RAM8(0x8032)=0; RAM8(0x8033)=0; RAM8(0x8034)=0; RAM8(0x8035)=0; RAM8(0x8118)=0x80; RAM16(0x83F0)=0; RAM16(0x83E0)=0;
	for (i=0x9000;i!=0xA000;i+=2) RAM16(i)=0;
	for (i=0xA000;i!=0xA010;i+=2) RAM16(i)=0;
	/* the spark: a dot of 2 x 2 */
	for (i=0;i<8;i++) RAM16(0xA000+SPARK_TILE*16+i*2)=i==3||i==4?0x0140:0;
	/* the time bar, 3 lines high: the first k points gold, the rest dark */
	for (k=0;k<9;k++) { u16 row=0; for (x=0;x<8;x++) row|=(u16)(x<k?1:2)<<(14-2*x); for (i=0;i<8;i++) RAM16(0xA000+(BAR_TILE+k)*16+i*2)=i<3?row:0; }
	sprites_off();
#ifdef MONO
	RAM8(0x8012)=7; /* outside the window: black */
#endif
	/* 12000 a second for the sound: timers 1 and 3 count 24000 a second, up to 2 */
	RAM8(0x20)=0x80; RAM8(0x24)=0x04; RAM8(0x28)=0x04; RAM8(0x23)=2; RAM8(0x27)=2; RAM8(0x20)=0x8A; }
void con_screen(u8 on) { if (on) RAM8(0x8004)=160; else { RAM8(0x8004)=0; sprites_off(); } }
#ifdef MONO
/* 6 greys of the front plane, 6 of the back one, the one behind both, 6 of the sprites; 0 white, 7 black */
static void greys(u16 to,const u8* p) { u8 i; for (i=0;i<3;i++) { RAM8(to+i)=p[i]; RAM8(to+4+i)=p[3+i]; } }
void con_colors(const u8* p) { greys(0x8109,p); greys(0x8111,p+6); RAM8(0x8118)=0x80|p[12]; greys(0x8101,p+13); }
#else
void con_colors(const u8* p) { words(0x8280,p,64); words(0x8300,p+128,64); words(0x83E0,p+256,1); words(0x8200,p+258,16); }
#endif
void con_wait(void) { u16 t=ticks; while (ticks==t) ; }
void con_music(void) { snd_left=MUSIC_TICKS; snd_start(); }
void con_tiles(u16 slot,const u8* d,u8 n) { words(0xA000+slot*16,d,(u16)n*8); }
void con_map(u16 cell,const u8* d,u8 n) { words(0x9000+cell*2,d,n); }
/* 60 times a second: the ten sparks and the time bar, all sprites */
void con_sparks(void) { u8 i,y,n=0; u16 t;
	for (i=0;i<NB;i++) if (life[i]) { y=yh[i]; y-=(y>>2)+(y>>5)+(y>>6); sprite(n,SPARK_TILE,(u8)(xh[i]-3),(u8)(y-3),0); n++; } else RAM8(0x8801+(u16)n*4)=0,n++;
	t=step/19; /* 0 to 31 points */
	for (i=0;i<4;i++) { y=t>8?8:(u8)t; t-=y; sprite(10+i,BAR_TILE+y,124+i*8,8,1); } }
static const u8 rows_[4]={R_ROWS};
#define con_row(k) rows_[k]
/* the result page's numbers: sprites, so they stand anywhere */
static void con_text(u8 x,u8 y,u8 pal,const char* s) { static const char set[]=GLYPHS; for (;*s;s++,x+=6) { u8 i; if (*s==' ') continue; for (i=0;set[i];i++) if (set[i]==*s) { sprite(nspr,GLYPH_AT+i,x,y,pal); nspr++; break; } } }
