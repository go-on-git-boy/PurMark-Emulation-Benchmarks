/* console_loopy.c : Casio Loopy. SH-1 of 16 MHz, 512 KB of memory, two pictures of 256 x 224 points in 255 of 32768 colors, a 4 MB cartridge.
   The film: every picture in codes of 1 to 16 bits (pack_loopy.cpp), drawn into the hidden picture while the last one shows. The drawing part runs from the 1 KB inside the processor.
   Music: notes for the console's own sound chip, sent over its serial line. */
typedef unsigned int u32; typedef signed int s32;
#define R16(a) (*(volatile u16*)(a))
#define R8(a) (*(volatile u8*)(a))
#define BARRIER __asm__ volatile("":::"memory")
#define PAGE_(n) ((u8*)(0x04000000+(n)*0x10000))
#define FAST __attribute__((section(".fast")))
volatile u16 ticks; static volatile u8 song_; extern u8 turn_; extern const u8 film[] __attribute__((aligned(4)));
/* ---- the pictures */
static volatile u8 shown_,flip_; static const u8* volatile colors_; static const u8* later_; static volatile u8 hold_; static u8 draw_;
typedef struct { u16 v; u8 kind,len; } CODE; /* kind: 0 to 3 below, 4: the code goes on in table v */
static u32 book_n; static CODE ta[256*80],tb[256*160]; static u32 book[4096*4] __attribute__((aligned(4)));
static u32 sum_; static u32 count_,left_; static const u32* sizes_; static const u8* data_;
typedef struct { const u16* s; u32 win; u32 b; u32 sum; } BITS;
static const u16 P_[16] __attribute__((section(".fast.data")))={1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768};
#define MULU(a,c) ({ u32 r_; __asm__("mulu.w %1,%2\n sts macl,%0":"=r"(r_):"r"(a),"r"(c):"macl"); r_; })
#define PEEK (MULU(win>>16,p[b])+(MULU(win,p[b])>>16))
#define USE(n) { b+=(n); if (b>=16) { b-=16; win=win<<16|*s++; } }
#define CODE_(t,e) { u32 k_=PEEK; e=t[(u8)(k_>>8)]; if (e.kind==4) e=((const CODE*)((const u8*)t+1024+((u32)e.v<<2)))[(u8)k_]; USE(e.len) }
/* 8 x 8 or 4 x 4 points from the picture that shows, any place. One way for each of the four ways a line can lie on the memory's words */
#define ROWS(code) { const u8* e_=o+(wide?2048:1024); u32 r_,q_,t_; __asm__ volatile("1:\n" code "	add %6,%1\n	add %7,%0\n	cmp/eq %5,%0\n	bf 1b":"+r"(o),"+r"(a),"=&z"(r_),"=&r"(q_),"=&r"(t_):"r"(e_),"r"(back),"r"(256):"t","memory"); }
static __attribute__((always_inline)) inline void move_(u8* o,const u8* a,const u32 wide) { u32 k=(u32)a&3; s32 back;
	if (k==0) { if (wide) { back=248; ROWS("	mov.l @%1+,%2\n	mov.l @%1+,%3\n	mov.l %2,@%0\n	mov.l %3,@(4,%0)\n") } else { back=252; ROWS("	mov.l @%1+,%2\n	mov.l %2,@%0\n") } }
	else if (k==2) { if (wide) { back=248; ROWS("	mov.w @%1+,%2\n	mov.w %2,@%0\n	mov.w @%1+,%2\n	mov.w %2,@(2,%0)\n	mov.w @%1+,%2\n	mov.w %2,@(4,%0)\n	mov.w @%1+,%2\n	mov.w %2,@(6,%0)\n") } else { back=252; ROWS("	mov.w @%1+,%2\n	mov.w %2,@%0\n	mov.w @%1+,%2\n	mov.w %2,@(2,%0)\n") } }
	else if (k==1) { a--; if (wide) { back=247; ROWS("	mov.l @%1+,%2\n	mov.l @%1+,%3\n	shll8 %2\n	mov %3,%4\n	shlr16 %4\n	shlr8 %4\n	or %4,%2\n	mov.l %2,@%0\n	mov.b @%1+,%2\n	shll8 %3\n	extu.b %2,%2\n	or %2,%3\n	mov.l %3,@(4,%0)\n") } else { back=251; ROWS("	mov.l @%1+,%3\n	mov.b @%1+,%2\n	shll8 %3\n	extu.b %2,%2\n	or %2,%3\n	mov.l %3,@%0\n") } }
	else { if (wide) { back=247; ROWS("	mov.b @%1+,%2\n	mov.l @%1+,%3\n	shll16 %2\n	mov %3,%4\n	shll8 %2\n	shlr8 %4\n	or %4,%2\n	mov.l %2,@%0\n	mov.l @%1+,%2\n	shll16 %3\n	shll8 %3\n	shlr8 %2\n	or %2,%3\n	mov.l %3,@(4,%0)\n") } else { back=251; ROWS("	mov.b @%1+,%2\n	mov.l @%1+,%3\n	shll16 %2\n	shll8 %2\n	shlr8 %3\n	or %3,%2\n	mov.l %2,@%0\n") } } }
static u32 four_[16];
static __attribute__((noinline)) void points_(BITS* B,u8* z) { const u16* s=B->s; u32 win=B->win,b=B->b,y=4; const u16* p=P_; do { u32 k=PEEK; win=win<<16|*s++; ((u16*)z)[0]=k; k=PEEK; win=win<<16|*s++; ((u16*)z)[1]=k; z+=256; } while (--y); B->s=s; B->win=win; }
FAST void picture(BITS* B,u8* o0,const u8* from) { const u16* s=B->s; u32 win=B->win,b=B->b,sum=B->sum; const u16* p=P_; u32 t=0; s32 d=from-o0;
	do { CODE e; u8* o; CODE_(ta,e) sum=sum*2+e.v+(sum>>31); if (e.kind==1) { t+=e.v; continue; } o=o0+((t>>5)<<11)+((t&31)<<3); t++;
		if (e.kind==2) { move_(o,o+d+(s16)e.v,1); continue; }
		{ u32 q=4; do { u8* z=o; if (!(q&1)) ; CODE_(tb,e) sum+=e.v; if (e.kind==0) { const u32* a=(const u32*)((const u8*)book+e.v); u32 y=*a++; *(u32*)z=y; y=*a++; z+=256; *(u32*)z=y; y=*a++; z+=256; *(u32*)z=y; y=*a; z+=256; *(u32*)z=y; }
			else if (e.kind==2) move_(z,z+d+(s16)e.v,0);
			else if (e.kind==1) { u32 k=PEEK,m,c,y=4; win=win<<16|*s++; c=(u8)(k>>8); m=PEEK; win=win<<16|*s++; k=(u8)k^c; c|=c<<8; k|=k<<8; c|=c<<16; k|=k<<16; do { *(u32*)z=c^(k&*(const u32*)((const u8*)four_+((m>>10)&60))); m<<=4; z+=256; } while (--y); }
			else { B->s=s; B->win=win; B->b=b; points_(B,z); s=B->s; win=B->win; }
			o+=q==3?1020:4; } while (--q); }
	} while (t<896); B->sum=sum; }
/* the codes of a scene out of their lengths: the shortest first, among the same length in order */
static u16 order_[5200];
static void table(CODE* t,const u8* len,u32 n,u32 which) { u32 l,i,j,code=0,subs=0,last=~0u; CODE e; u16 at[18]; for (l=0;l<18;l++) at[l]=0; for (i=0;i<n;i++) at[len[i]+1]++; for (at[1]=0,l=2;l<18;l++) at[l]+=at[l-1]; for (i=0;i<n;i++) if (len[i]) order_[at[len[i]]++]=i;
	for (j=0,l=1;l<=16;l++) { const u16 more=l<=8?P_[8-l]:P_[16-l]; for (;j<at[l];j++) { u32 k; i=order_[j]; e.len=l;
			if (!which) { if (!i) e.kind=0,e.v=0; else if (i<=KEEPS) e.kind=1,e.v=keeps[i-1]; else e.kind=2,e.v=(s16)moves[i-1-KEEPS]; }
			else { if (i<book_n) e.kind=0,e.v=i<<4; else if (i==book_n) e.kind=1,e.v=7; else if (i==book_n+1) e.kind=3,e.v=9; else e.kind=2,e.v=(s16)moves[i-book_n-2]; }
			if (l<=8) { CODE* q=t+code*more; for (k=0;k<more;k++) q[k]=e; } else { u32 hi=l==16?code>>8:code>>(l-8); CODE* q; if (hi!=last) { last=hi; subs+=256; t[hi].v=subs-256; t[hi].kind=4; } q=t+subs+(code-hi*P_[l-8>15?15:l-8])*more; for (k=0;k<more;k++) q[k]=e; }
			code++; } code<<=1; } }
static u32 w32(const u8* p) { return *(const u32*)p; }
#ifdef PROFILE
static u32 now_(void) { u32 v=R16(0x04058004)&0x1FF; if (v&0x100) v-=0x200; return ticks*263+v+39; }
#define NOW_ now_()
u32 made_[6][2]; static u8 mn_;
#define FILMED made_[mn_-1][1]=NOW_;
#else
#define FILMED
#endif
const u8* con_film(unsigned long at) {
#ifdef PROFILE
	made_[mn_++][0]=NOW_;
#endif
	 const u8* p=film+at; u32 i,sa,sb,k; const u32* a; count_=left_=w32(p); book_n=k=w32(p+4); sa=w32(p+8); sb=w32(p+12); p+=16; if (sa) { table(ta,p,sa,0); table(tb,p+sa,sb,1); p+=(sa+sb+3)&~3; } a=(const u32*)p; for (i=0;i<k*4;i++) book[i]=a[i]; p+=k*16; sizes_=(const u32*)p; data_=p+count_*4; if (at==film_at[5]) song_=0; FILMED return p; }
const u8* con_next_bank(void) { return 0; }
u32 late_[1300][2]; static u16 pn_;
const u8* con_film_tiles(const u8* p) { BITS B; turn_=1; if (!left_) return p; while (flip_) BARRIER; draw_=shown_^1; B.s=(const u16*)data_; B.win=*B.s++; B.win=B.win<<16|*B.s++; B.b=0; B.sum=sum_;
#ifdef PROFILE
	late_[pn_][0]=NOW_;
#endif
	R16(0x0405E000)=3; /* quicker ways to the picture memory while we draw */ picture(&B,PAGE_(draw_),PAGE_(shown_)); R16(0x0405E000)=0; sum_=B.sum; data_+=*sizes_++; left_--;
#ifdef PROFILE
	late_[pn_++][1]=NOW_;
#endif
	return p; }
const u8* con_film_map(const u8* p) { flip_=1; return p; }
/* "dark" keeps the last picture up, as the Dreamcast does between scenes; the next one and its colors then change at the same moment */
void con_colors(const u8* p) { later_=p; }
void con_screen(u8 on) { if (!on) { while (flip_) BARRIER; hold_=1; return; } colors_=later_; hold_=0; while (flip_) BARRIER; }
void con_tiles(u16 at,const u8* d,u8 n) { for (;n--;at++,d+=64) { u16* o=(u16*)(PAGE_(draw_)+(at/COLS*8)*256+at%COLS*8); const u16* q=(const u16*)d; u8 y=8; do { o[0]=q[0]; o[1]=q[1]; o[2]=q[2]; o[3]=q[3]; o+=128; q+=4; } while (--y); } }
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}
static u16 target;
void con_wait(void) { target++; if ((s16)(ticks-target)>8) target=ticks; while ((s16)(ticks-target)<0) BARRIER; } /* a step that took too long is made up by the next */
/* ---- music */
#define SCR1 R8(0x05FFFECA)
static u8 ring_[256]; static volatile u8 in_,out_; static const u8* song_at; static u8 rest_;
static void midi(u8 v) { ring_[in_]=v; in_++; }
/* what waits goes out through the processor's own channel 1 for moving data, as in the console's own games */
#define SAR1 (*(volatile u32*)0x05FFFF50)
#define DAR1 (*(volatile u32*)0x05FFFF54)
#define TCR1 R16(0x05FFFF5A)
#define CHCR1 R16(0x05FFFF5E)
#define DMAOR R16(0x05FFFF48)
static u8 busy_;
static void send(void) { u8 n; if (busy_&&!(CHCR1&2)) return; busy_=0; if (in_==out_) return; n=in_>out_?in_-out_:(u8)-out_; (void)CHCR1; CHCR1=0; SAR1=(u32)ring_+out_; DAR1=0x05FFFECB; TCR1=n; (void)DMAOR; DMAOR=1; CHCR1=0x1701; out_+=n; busy_=1; }
/* the song: bytes: how many sixtieths to wait, how many bytes, the bytes; 255: again from the start */
static void music(void) { if (!song_) { if (song_at) { u8 i; song_at=0; for (i=0;i<sizeof used_notes;i++) midi(used_notes[i]); } return; }
	if (!song_at) { song_at=song; rest_=song[0]; } while (rest_==0) { u8 n=song_at[1]; const u8* q=song_at+2; while (n--) midi(*q++); song_at=q; if (*song_at==255) song_at=song; rest_=song_at[0]; if (!rest_&&song_at==song) rest_=1; } rest_--; }
void con_music(void) { song_=1; }
/* 60 times a second */
void __attribute__((interrupt_handler)) picture_ends(void) { ticks++; if (flip_&&!hold_) { shown_=draw_; R16(0x04059008)=draw_?0x100:0; flip_=0; if (colors_) { const u16* p=(const u16*)colors_; volatile u32* o=(volatile u32*)0x04051000; u8 i=64; do { o[0]=((const u32*)p)[0]; o[1]=((const u32*)p)[1]; o+=2; p+=4; } while (--i); R16(0x0405B006)=*(const u16*)colors_; colors_=0; } } music(); send(); }
static void frames(u8 n) { u16 a=ticks; while ((u8)(ticks-a)<n) BARRIER; }
static void panel(u16 v) { R16(0x04080000)=v; frames(4); R16(0x04080000)=v&0xFE0; frames(4); }
void con_start(void) { u32 i; extern u8 fast_from[],_fast[],_efast[]; { u32* o=(u32*)_fast; const u32* a=(const u32*)fast_from; while (o<(u32*)_efast) *o++=*a++; }
	for (i=0;i<16;i++) four_[i]=(i&8?0xFF000000u:0)|(i&4?0xFF0000:0)|(i&2?0xFF00:0)|(i&1?0xFF:0);
	R16(0x04058000)=0; R16(0x0405C000)=0; for (i=0x05FFFF84;i<=0x05FFFF8C;i+=2) R16(i)=0; R16(0x0405B002)=0; R16(0x04059030)=0; R16(0x04059000)=0; R16(0x04059008)=0; R16(0x04059010)=0; R16(0x04059018)=0; R16(0x04059020)=0xFF; R16(0x04059028)=0xFF; R16(0x0405A000)=6; R16(0x0405B000)=0; R16(0x0405B004)=0x47; R16(0x0405B006)=0; R16(0x0405B008)=0;
	for (i=0;i<256;i++) R16(0x04051000+i*2)=0; for (i=0;i<0x8000;i++) ((u32*)0x04000000)[i]=0; R16(0x0405B002)=0x2204; shown_=0; draw_=1;
	R16(0x05FFFFCC)=(R16(0x05FFFFCC)&~0xC0)|0x80; SCR1=0; R8(0x05FFFEC8)=0; R8(0x05FFFEC9)=15; for (i=0;i<200;i++) BARRIER; SCR1=0xA0; /* and no interrupt comes from it: its level is 0 */ { u32 sr; __asm__ volatile("stc sr,%0":"=r"(sr)); sr&=~0xF0; __asm__ volatile("ldc %0,sr"::"r"(sr)); }
	R16(0x0405C000)=4; R16(0x04080000)=0; frames(4); panel(0x10); panel(0x20); panel(0x24); panel(0x320); /* on, notes from us, four voices, the fourth one soft */ for (i=0;i<4;i++) { midi(0xC0|i); midi(programs[i]); } }
#define FILM_CHECK (sum_)
