/* console_acan.c : Funtech Super A'can. A 68000 of 10.7 MHz, 64 KB of memory, 128 KB of picture memory: two pictures of 256 x 240 points in 255 of 32768 colors, made of squares of 64 bytes that lie in columns, so that a column of 8 points is one piece of memory.
   The film: every picture in codes of one or two bytes (pack_acan.cpp, make_acan.py), drawn by decode.s into the hidden picture while the last one shows.
   The song: 256 samples of 8 bits a sixtieth of a second, into a ring in the sound memory that 16 voices play together (one alone is very soft); a little program of the sound processor starts them. */
#define R16(a) (*(volatile u16*)(a))
#define VID(r) R16(0xF00000+(r))
#define FILM(at) ((const u8*)((u32_)film+(at))) /* gcc -mshort calculates 16 bits of a place unless told not to */
#define BARRIER __asm__ volatile("":::"memory")
volatile u16 ticks; extern u8 turn_; extern const u8 film[]; extern const u16 handlers_[]; const u8* next_;
u32_ draw_(const u8* codes,u8* to,const void* tables,const u8* squares,long back);
static u16 target; static volatile u8 hidden_,flip_,hold_,song_; static u8 ahead_; static const u32_* volatile colors_; static const u32_* later_; static u16 left_; static u32_ sum_; static const u8* squares_; static u16 mem_[8192]; static u16* tab_;
#define PAGE_(n) ((u8*)((n)?0xF50000ul:0xF40000ul))
#ifdef PROFILE
u32_ took_[1300]; static u16 pn_; static u32_ clock_(void) { u16 a,v; do { a=ticks; v=VID(2)&511; } while (a!=ticks); return (u32_)a*262+(v>=240?v-240:v+22); }
#endif
const u8* con_film(unsigned long k) { const SCENE* s=&scenes[k]; const u16* p=(const u16*)FILM(s->tables); u16 i,n=s->n; u16* o=mem_; for (i=0;i<n+256;i++) { *o++=handlers_[*p++]; *o++=*p++; } for (i=0;i<512;i++) *o++=*p++; for (i=0;i<512;i++) { *o++=handlers_[*p++]; *o++=*p++; }
	tab_=mem_+n*2; squares_=FILM(s->book+32768l); next_=FILM(s->codes); left_=pictures_in[k]; if (k==5) song_=0; return next_; }
const u8* con_next_bank(void) { return 0; }
const u8* con_film_tiles(const u8* p) { turn_=1; if (ahead_) { ahead_=0; return p; } if (!left_) return p; while (flip_) BARRIER;
#ifdef PROFILE
	took_[pn_]=clock_();
#endif
	{ u32_ s=draw_(next_,PAGE_(hidden_),tab_,squares_,hidden_?-0x10000l:0x10000l); sum_=(sum_<<1|sum_>>31)+s; } left_--;
#ifdef PROFILE
	took_[pn_]=clock_()-took_[pn_]; pn_++;
#endif
	return p; }
const u8* con_film_map(const u8* p) { flip_=1; return p; }
/* "dark" keeps the last picture up, as the Dreamcast does between scenes; the next one and its colors then change at the same moment */
void con_colors(const u8* p) { later_=(const u32_*)p; }
void con_screen(u8 on) { while (flip_&&!on) BARRIER; if (!on) { hold_=1; return; } colors_=later_; hold_=0; while (flip_) BARRIER; if (left_) { u16 t=ticks; con_film_tiles(0); turn_=0; ahead_=1; while ((u16)(ticks-t)<5) BARRIER; target=ticks; } } /* the second picture of a scene is new everywhere and takes longer: it is drawn while the first one already shows */
void con_tiles(u16 at,const u8* d,u8 n) { for (;n--;at++,d+=64) { u32_* o=(u32_*)((u32_)PAGE_(hidden_)+(u32_)((at&31)*30+(at>>5))*64); const u32_* q=(const u32_*)d; u8 y=16; do *o++=*q++; while (--y); } }
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}

void con_wait(void) { target++; if ((s16)(ticks-target)>8) target=ticks; while ((s16)(ticks-target)<0) BARRIER; } /* a step that took too long is made up by the next */
/* ---- the song */
static const u32_* piece_; static u16 pieces_;
void con_music(void) { piece_=(const u32_*)FILM(SONG); pieces_=0; song_=1; }
static void music(void) { volatile u32_* o; u16 i; if (!pieces_&&!song_) return; if (pieces_>=SONG_TICKS+LEAD+2) { R16(0xE806F0)=2<<8; return; }
	o=(volatile u32_*)(0xE84000ul+(((pieces_+LEAD)&31)<<8)); if (pieces_<SONG_TICKS) { const u32_* q=piece_; i=16; do { *o++=*q++; *o++=*q++; *o++=*q++; *o++=*q++; } while (--i); piece_=q; } else { i=64; do *o++=0x80808080ul; while (--i); }
	if (!pieces_++) R16(0xE806F0)=1<<8; }
/* 60 times a second */
void vblank_c(void) { ticks++; if (flip_&&!hold_) { VID(0x10A)=hidden_?0x4000:0; hidden_^=1; flip_=0; if (colors_) { const u32_* p=colors_; volatile u32_* o=(volatile u32_*)0xF00200; u8 i=16; do { o[0]=p[0]; o[1]=p[1]; o[2]=p[2]; o[3]=p[3]; o[4]=p[4]; o[5]=p[5]; o[6]=p[6]; o[7]=p[7]; o+=8; p+=8; } while (--i); colors_=0; } } music(); }
void con_start(void) { u16 i,x,y; volatile u16* o; VID(8)=0x200; VID(8)=0; R16(0xE9001C)=0x0A; o=(volatile u16*)0xF00200; for (i=0;i<256;i++) *o++=0; o=(volatile u16*)0xF40000; i=0; do *o++=0; while (--i);
	o=(volatile u16*)0xF4F000; for (y=0;y<32;y++) for (x=0;x<32;x++) *o++=y<30?x*30+y:0; for (i=0x100;i<0x110;i+=2) VID(i)=0; VID(0x100)=0x0420; VID(0x108)=0xF000/4; VID(0x1F0)=2; hidden_=1; VID(0x26)=0; VID(0x22)=0;
	o=(volatile u16*)0xE84000; for (i=0;i<4096;i++) *o++=0x8080; R16(0xE806F0)=0; o=(volatile u16*)(0xE80000ul+SND_START); for (i=0;i<sizeof sound_program/2;i++) o[i]=((const u16*)sound_program)[i]; o=(volatile u16*)0xE8FFFA; 
#define TURN(v) ((u16)((v)<<8|(v)>>8&255))
	o[0]=TURN(SND_NMI); o[1]=TURN(SND_START); o[2]=TURN(SND_IRQ); R16(0xE9001C)=0x0B; VID(8)=0x80; R16(0xE90010)=0x8080; __asm__ volatile("move.w #0x2000,%sr"); }
#define FILM_CHECK (sum_)
