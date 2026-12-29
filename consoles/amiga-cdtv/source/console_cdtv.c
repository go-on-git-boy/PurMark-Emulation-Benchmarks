/* console_cdtv.c : Commodore CDTV: a 68000 of 7 MHz, 1 MB, 32 of 4096 colours, a disc drive of single speed (150 KB a second). The hardware only; the start ROM (rom_cdtv.c) does no more than load and start us.
   Picture: 320 x 240 points, 5 planes, 60 pictures a second; two pictures, shown by turns. The lines of the planes lie behind each other: 40 bytes of the first, 40 of the second and so on.
   Film and music: on the disc, one long read. It comes in pieces of 8 KB which the drive's own chip writes to memory; a list made with the film (plan) says which piece is sound and which is film. Each has its ring.
   Each picture is changes from the two before it (pack_cdtv.c), unpacked straight into the planes (unpack_cdtv.s, made by codes_cdtv.py). */
#define HW(o) (*(volatile u16*)(0xDFF000+(o)))
#define HL(o) (*(volatile u32*)(0xDFF000+(o)))
#define D8(o) (*(volatile u8*)(0xE90000+(o)))
#define D16(o) (*(volatile u16*)(0xE90000+(o)))
#define D32(o) (*(volatile u32*)(0xE90000+(o)))
#define BARRIER asm volatile("":::"memory")
typedef unsigned long u32; typedef signed long s32;
#define PIECE 8192ul
#define PIC 48000ul
extern u8 turn_; extern void irq_disc(void),irq_picture(void),irq_sound(void),irq_other(void),fault(void); extern void unpack(const u8* film,u8* own,const s32* places); extern void twice(const u8* from,u8* to);
volatile u16 ticks; static u8 pic[2][PIC] __attribute__((aligned(8))),song[SONG_PIECES*PIECE] __attribute__((aligned(4))),ring[RING_PIECES*PIECE] __attribute__((aligned(4))),quiet[64] __attribute__((aligned(4)));

/* ---- picture */
static u16 copper[64] __attribute__((aligned(4))),*cop_planes; static volatile s16 shown_=1,next_=-1; static volatile u8 hold_; static const u16* volatile colors_;
static void put_planes(u16 b) { u16 i; u32 a=(u32)pic[b]; u16* c=cop_planes; for (i=0;i<5;i++,c+=4,a+=40) { c[1]=a>>16; c[3]=a; } }
static void copper_make(void) { u16* c=copper; u16 i;
#define MOVE(r,v) (*c++=(r),*c++=(v))
	*c++=0x1001; *c++=0xFFFE; /* the interrupt has until line 16 to put the other picture in */ MOVE(0x100,0x5200); MOVE(0x102,0); MOVE(0x104,0x24); MOVE(0x8E,0x1581); MOVE(0x90,0x05C1); MOVE(0x92,0x38); MOVE(0x94,0xD0); MOVE(0x108,160); MOVE(0x10A,160);
	cop_planes=c; for (i=0;i<5;++i) { MOVE(0xE0+i*4,0); MOVE(0xE2+i*4,0); } *c++=0xFFFF; *c++=0xFFFE; put_planes(1); HL(0x80)=(u32)copper; }

/* ---- disc */
static volatile u32 got,taken; static volatile u16 song_got,song_at; static u16 piece_n; static volatile u8 busy;
static void disc_next(void) { u32 to; if (busy||piece_n>=PIECES) return;
	if (plan[piece_n>>3]>>(piece_n&7)&1) { if ((u16)(song_got-song_at)>=SONG_PIECES-2) return; to=(u32)song+(u32)(song_got%SONG_PIECES)*PIECE; } else { if (got+PIECE-taken>RING_PIECES*PIECE) return; to=(u32)ring+got%(RING_PIECES*PIECE); }
	busy=1; D32(0x80)=PIECE/2; D32(0x84)=to; D16(0xE0)=0; }
void disc_calls(void) { if (!(D8(0x41)&0x20)) return; D16(0xE4)=0; D16(0xE2)=0; if (!busy) return; busy=0; if (plan[piece_n>>3]>>(piece_n&7)&1) song_got++; else got+=PIECE; piece_n++; disc_next(); }
static void moment(u32 n) { while (n--) (void)*(volatile u8*)0xBFE001; }
static void disc_start(void) { static const u8 read[7]={2,FILM_LBA>>16,FILM_LBA>>8&255,FILM_LBA&255,(PIECES*4)>>8,(PIECES*4)&255,0}; u16 i; busy=1; /* so that the interrupt asks for nothing before the order is complete */ D16(0xE4)=0; D16(0xE2)=0; D8(0x43)=0x90; D8(0xB3)=0xFC; for (i=0;i<7;++i) { D8(0xA1)=read[i]; moment(100); } D8(0xB3)=0xFF; moment(20000); busy=0; disc_next(); }
void picture_begins(void) { ticks++; if (!hold_&&next_>=0) { put_planes(next_); shown_=next_; next_=-1; if (colors_) { u16 i; for (i=0;i<32;i++) HW(0x180+i*2)=colors_[i]; colors_=0; HW(0x96)=0x8100; } } if (!busy) disc_next(); }
/* waits for n more bytes of the film and gives their place */
static const u8* need(u32 n) { while (got-taken<n) BARRIER; return ring+taken%(RING_PIECES*PIECE); }

/* ---- music: two channels, left and right the same, played from where the disc put it. song_at: pieces that have been played */
static u16 queued,left_quiet;
static void piece(void) { u16 c,n=32; u32 p=(u32)quiet; if (queued!=song_got) { p=(u32)song+(u32)(queued%SONG_PIECES)*PIECE; n=PIECE/2; queued++; } for (c=0;c<2;c++) { HL(0xA0+c*16)=p; HW(0xA4+c*16)=n; } if (queued>2) song_at=queued-2; }
void sound_goes_on(void) { piece(); }
void con_music(void) { u16 c; while (song_got<2) BARRIER; piece(); for (c=0;c<2;c++) { HW(0xA6+c*16)=PERIOD; HW(0xA8+c*16)=64; } HW(0x9C)=0x0780; HW(0x96)=0x8203; HW(0x9A)=0xC080; }

/* ---- the film */
static u16 slot_=1,left_; static s16 ready_=-1; static u8 first_; static s32 places_[2][256];
const u8* con_film(unsigned long k) { u16 i; const s16* p=places[k]; for (i=0;i<256;i++,p++) { s32 d=*p>>1; places_[0][i]=d+(*p&1?0:(s32)PIC); places_[1][i]=d-(*p&1?0:(s32)PIC); } /* bit 0: from the picture itself */ left_=pictures_in[k]; first_=2; return (const u8*)k; }
const u8* con_next_bank(void) { return 0; }
#ifdef PROFILE
u32 prof_[620][4]; static u16 pn_; static u32 lines(void) { u16 a; u32 v; do { a=ticks; v=HL(4)>>8&0x1FF; } while (a!=ticks); return (u32)a*263+v; }
#define P(i) prof_[pn_][i]=lines();
#else
#define P(i)
#endif
const u8* con_film_tiles(const u8* p) { const u8* s; u32 n; turn_=1; if (!left_) return p; left_--; P(0)
	n=*(const u32*)need(4); if (!n) { taken=(taken/(RING_PIECES*PIECE)+1)*(RING_PIECES*PIECE); n=*(const u32*)need(4); } s=need(n+4)+4;
	P(1) slot_^=1; while (shown_==(s16)slot_||(next_>=0&&next_!=(s16)slot_)) BARRIER; /* the picture on the screen is let alone */
	P(2) if (first_==1) { first_=0; twice(pic[slot_^1],pic[slot_]); } /* the first picture of a scene is now on the screen: the second is made from a copy of it */ else if (first_) first_=1; unpack(s,pic[slot_],places_[slot_]); taken+=n+4; ready_=slot_; P(3)
#ifdef PROFILE
	pn_++;
#endif
	return p; }
/* right after the start of a picture the copper hasn't come to the planes yet: then the change needs no other picture */
const u8* con_film_map(const u8* p) { if (ready_>=0) { asm volatile("move.w #0x2700,%sr"); if (!hold_&&!colors_&&next_<0&&!(HL(4)&0x1FF00)&&(HL(4)>>8&0xFF)<10) { put_planes(ready_); shown_=ready_; } else next_=ready_; asm volatile("move.w #0x2000,%sr"); ready_=-1; } return p; }

/* ---- the rest of the console's part */
/* "dark" keeps the last picture up, as the Dreamcast does between scenes; the next one and its colours then change at the same moment */
static const u16* later_;
void con_colors(const u8* p) { later_=(const u16*)p; }
void con_screen(u8 on) { if (!on) { while (next_>=0) BARRIER; /* the last picture of a scene comes up before it stays */ hold_=1; return; } colors_=later_; hold_=0; }
/* a letter: 8 bytes, a bit for each point, in the two colours of the page */
void con_tiles(u16 at,const u8* d,u8 n) { u16 b=next_>=0?next_:shown_,y,p; for (;n--;at++,d+=8) { u8* o=pic[b]+(u32)(at/COLS)*1600+at%COLS; for (y=0;y<8;y++) for (p=0;p<5;p++,o+=40) *o=(INK>>p&1?d[y]:0)|(PAPER>>p&1?~d[y]:0); } }
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}
static u16 target;
void con_wait(void) { target++; if ((s16)(ticks-target)>8) target=ticks; while ((s16)(ticks-target)<0) BARRIER; } /* a step that took too long is made up by the next */
void con_start(void) { u16 i; volatile u32* v=(volatile u32*)0;
	for (i=2;i<12;++i) v[i]=(u32)fault; for (i=24;i<32;++i) v[i]=(u32)irq_other; v[26]=(u32)irq_disc; v[27]=(u32)irq_picture; v[28]=(u32)irq_sound;
	busy=1; HW(0x1DC)=0; /* 60 pictures a second */ HW(0x180)=0; copper_make(); HW(0x96)=0x8280; HW(0x9C)=0x7FFF; HW(0x9A)=0xC028; asm volatile("move.w #0x2000,%sr"); disc_start(); }
