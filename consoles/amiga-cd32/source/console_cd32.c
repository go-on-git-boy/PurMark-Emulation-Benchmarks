/* console_cd32.c : Commodore Amiga CD32. The hardware only; the start ROM (rom_cd32.c) does no more than load and start us.
   Picture: 320 x 240 points, 8 planes, 256 of 16 million colours, 60 pictures a second; two pictures, shown by turns.
   Film: on the disc, one long read at double speed. The drive writes sectors to 16 places, the vertical interrupt moves them on to a ring in memory. Each picture is changes from the two before it (pack_cd32.c),
   unpacked as points; the chip Akiko turns the parts that changed into planes.
   Music: the recording, 8 bit, from memory; it comes from the disc right behind the title page, and plays while the rest of it is still being read. */
typedef unsigned int u32; typedef signed int s32;
#include "cdrom_cd32.h"
#define HW(o) (*(volatile u16*)(0xDFF000+(o)))
#define HL(o) (*(volatile u32*)(0xDFF000+(o)))
#define BARRIER asm volatile("":::"memory")
extern void irq_picture(void),irq_sound(void),irq_other(void),fault(void); extern void unpack(const u8* s,u8* own,const u8* last,u8* end); extern void to_planes(const u16* which,const u8* points,u8* planes);
volatile u16 ticks; extern u8 turn_;
static u8 cdbuf[0x10000] __attribute__((section(".cdbuf"),aligned(65536))); /* the 16 places for sectors, on a multiple of 64 KB */
static u8 misc[1024] __attribute__((aligned(1024)));
static u8 points[2][SCREEN_W*SCREEN_H] __attribute__((aligned(8))),planes[2][SCREEN_W*SCREEN_H] __attribute__((aligned(8)));
static u8 song[MUSIC_SECTORS*2048+4] __attribute__((aligned(4))),quiet[64] __attribute__((aligned(4))),ring[RING_SECTORS*2048] __attribute__((aligned(4)));

/* ---- picture */
static u16 copper[80] __attribute__((aligned(8))),*cop_planes; static volatile int shown_=1,next_=-1; static volatile u8 hold_; static const u8* volatile colors_;
static void put_planes(u32 b) { u32 i,a=(u32)planes[b]; u16* c=cop_planes; for (i=0;i<8;i++,c+=4,a+=40) { c[1]=a>>16; c[3]=a; } }
static void copper_make(void) { u16* c=copper; u32 i;
#define MOVE(r,v) (*c++=(r),*c++=(v))
	*c++=0x0C01; *c++=0xFFFE; MOVE(0x1FC,3); MOVE(0x100,0x0210); MOVE(0x102,0); MOVE(0x104,0x24); /* not 106: the colours are being loaded then */ MOVE(0x10C,0x0011); MOVE(0x8E,0x1581); MOVE(0x90,0x05C1); MOVE(0x92,0x38); MOVE(0x94,0xB8); MOVE(0x108,280); MOVE(0x10A,280);
	cop_planes=c; for (i=0;i<8;++i) { MOVE(0xE0+i*4,0); MOVE(0xE2+i*4,0); } *c++=0xFFFF; *c++=0xFFFE; put_planes(1); HL(0x80)=(u32)copper; }
static void load_colors(const u8* p) { u32 i; for (i=0;i<256;++i,p+=3) { HW(0x106)=(i>>5)<<13; HW(0x180+(i&31)*2)=(p[0]>>4)<<8|(p[1]&0xF0)|p[2]>>4; HW(0x106)=(i>>5)<<13|0x200; HW(0x180+(i&31)*2)=(p[0]&15)<<8|(p[1]&15)<<4|(p[2]&15); } HW(0x106)=0; }

/* ---- disc: sectors come in order. 0 up to TITLE_SECTORS the title page, then the song, then the film goes on */
#define FILM_LBA 700
static volatile u32 come,got,taken; static u32 armed; /* sectors that came; of these the film's; bytes of the film used up */
static void drain(void) { u32 full=armed&~AK16(0x20)&0xFFFF,again=0; s32 k; if (!full) return;
	for (k=15;k>=0;k--) if (full>>k&1) { const u8* s=cdbuf+k*4096; const u32* a; u32 *d,i,n; 
#define DEC(v) (((v)>>4)*10+((v)&15))
		n=((DEC(s[12])*60+DEC(s[13]))*75+DEC(s[14]))-150-FILM_LBA; if (n!=come) { /* one of the others is before this one */ continue; }
		if (n>=TITLE_SECTORS&&n<TITLE_SECTORS+MUSIC_SECTORS) d=(u32*)(song+(n-TITLE_SECTORS)*2048); else { if ((s32)(got*2048-taken)>(RING_SECTORS-1)*2048) break; d=(u32*)(ring+got%RING_SECTORS*2048); }
		a=(const u32*)(s+16); for (i=0;i<64;++i) { *d++=*a++; *d++=*a++; *d++=*a++; *d++=*a++; *d++=*a++; *d++=*a++; *d++=*a++; *d++=*a++; }
		if (n<TITLE_SECTORS||n>=TITLE_SECTORS+MUSIC_SECTORS) got++; come++; again|=1u<<k; armed&=~(1u<<k); full&=~(1u<<k); k=16; }
	if (again) { armed|=again; AK16(0x20)=again; } }
void picture_begins(void) { ticks++; if (!hold_&&next_>=0) { put_planes(next_); shown_=next_; next_=-1; if (colors_) { load_colors(colors_); colors_=0; HW(0x96)=0x8100; } } drain(); }
/* waits for n more bytes of the film and gives their place */
static const u8* need(u32 n) { while ((s32)(got*2048-taken)<(s32)n) BARRIER; return ring+taken%(RING_SECTORS*2048); }

/* ---- music: two channels, left and right the same, in pieces of 32 KB */
static u32 piece_; static volatile u32 to_show; /* pictures of the film still to come */
static void piece(void) { u32 at,left; const u8* p; u32 c; if (piece_*32768>=MUSIC_SECTORS*2048&&to_show>30) piece_=0; /* a machine too slow for the show hears the song again rather than nothing */ at=piece_*32768; left=MUSIC_SECTORS*2048-at; p=song+at; if (at>=MUSIC_SECTORS*2048) { p=quiet; left=64; } else { piece_++; if (left>32768) left=32768; } for (c=0;c<2;c++) { HL(0xA0+c*16)=(u32)p; HW(0xA4+c*16)=left/2; } }
void sound_goes_on(void) { piece(); }
void con_music(void) { u32 c; piece_=0; for (to_show=c=0;c<4;c++) to_show+=pictures_in[c]; piece(); for (c=0;c<2;c++) { HW(0xA6+c*16)=161; HW(0xA8+c*16)=64; } HW(0x9C)=0x0780; HW(0x96)=0x8203; HW(0x9A)=0xC080; }

/* ---- the film */
static u32 slot_=1,left_; static int ready_=-1;
static u8 first_;
const u8* con_film(unsigned long k) { left_=pictures_in[k]; first_=1; return (const u8*)k; }
const u8* con_next_bank(void) { return 0; }
#ifdef PROFILE
u32 prof_[850][4]; static u32 pn_; static u32 lines(void) { u32 v=HL(4)>>8&0x1FF; return ticks*263+v; }
#define P(i) prof_[pn_][i]=lines();
#else
#define P(i)
#endif
u32 late_;
const u8* con_film_tiles(const u8* p) { const u8* s; u32 n; turn_=1; if (!left_) return p; left_--; to_show--; P(0)
	n=*(const u32*)need(4); if (!n) { taken=(taken/(RING_SECTORS*2048)+1)*(RING_SECTORS*2048); n=*(const u32*)need(4); } s=need(n+4)+4;
	P(1) slot_^=1; while (shown_==(int)slot_||(next_>=0&&next_!=(int)slot_)) BARRIER; /* the picture on the screen is let alone */
	P(2) unpack(s+480,points[slot_],points[slot_^1],points[slot_]+SCREEN_W*SCREEN_H);
#ifdef PROFILE
	late_=lines(); prof_[pn_][1]|=late_<<16;
#endif
	to_planes((const u16*)s,points[slot_],planes[slot_]); taken+=n+4; ready_=slot_;
	if (first_) { u32 i; u32 *a=(u32*)points[slot_],*b=(u32*)points[slot_^1]; first_=0; for (i=SCREEN_W*SCREEN_H/4;i--;) *b++=*a++; } /* the first picture of a scene goes to both places, so that the next one is only what changed */
	P(3)
#ifdef PROFILE
	pn_++;
#endif
	return p; }
/* right after the start of a picture the copper hasn't come to the planes yet: then the change needs no other picture */
const u8* con_film_map(const u8* p) { if (ready_>=0) { asm volatile("move.w #0x2700,%sr"); if (!hold_&&!colors_&&next_<0&&!(HL(4)&0x1FF00)&&(HL(4)>>8&0xFF)<10) { put_planes(ready_); shown_=ready_; } else next_=ready_; asm volatile("move.w #0x2000,%sr"); ready_=-1; } return p; }

/* ---- the rest of the console's part */
/* "dark" keeps the last picture up, as the Dreamcast does between scenes; the next one and its colours then change at the same moment */
static const u8* later_;
void con_colors(const u8* p) { later_=p; }
void con_screen(u8 on) { if (!on) { while (next_>=0) BARRIER; /* the last picture of a scene comes up before it stays */ hold_=1; return; } colors_=later_; hold_=0; }
void con_tiles(u16 at,const u8* d,u8 n) { u16 all[SCREEN_H]; u32 b=next_>=0?next_:shown_,y,x; for (;n--;at++,d+=64) { u8* o=points[b]+(at/COLS*8)*SCREEN_W+at%COLS*8; for (y=0;y<240;y++) all[y]=y/8==at/COLS?0x8000>>(at%COLS/4):0; for (y=0;y<8;y++) for (x=0;x<8;x++) o[y*SCREEN_W+x]=d[y*8+x]; to_planes(all,points[b],planes[b]); } }
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}
static u16 target;
void con_wait(void) { target++; if ((s16)(ticks-target)>8) target=ticks; while ((s16)(ticks-target)<0) BARRIER; } /* a step that took too long is made up by the next */
void con_start(void) { u32 i; volatile u32* v=(volatile u32*)0;
	HW(0x1DC)=0; /* 60 pictures a second */ HW(0x106)=0; HW(0x180)=0; for (i=2;i<16;++i) v[i]=(u32)fault; for (;i<256;++i) v[i]=(u32)irq_other; v[27]=(u32)irq_picture; v[28]=(u32)irq_sound;
	copper_make(); HW(0x96)=0x8280; HW(0x9C)=0x7FFF;
	cd_open(cdbuf,misc); cd_start(); cd_go(FILM_LBA,FILM_LBA+DISC_SECTORS+75,1); AK32(0x24)=0x3C000000; armed=0xFFFF; AK16(0x20)=0xFFFF;
	HW(0x9A)=0xC020; asm volatile("move.w #0x2000,%sr"); }
