/* console_pcfx.c : NEC PC-FX. The hardware only; the start ROM (build_pcfx.py) does no more than start us.
   Picture: the KING chip's 256 x 240 points of 256 colours, three pictures in its memory, shown by turns at the pause between two pictures.
   Film: on the disc, one long read. The drive hands it over by DMA to the KING chip's memory, the vertical interrupt moves it on to a 1 MB ring in main memory, each picture is LZ4 changes from the one before.
   Music: ADPCM, one voice that goes round 256 KB of picture memory; what doesn't fit is written behind it when CROWD begins.
   The SCSI steps follow liberis (Alex Marshall, MIT license, github.com/jbrandwood/liberis) */
typedef unsigned int u32;
#define OUT(port,v) asm volatile("out.h %0,%1[r0]"::"r"((u32)(v)),"i"(port))
#define OUTW(port,v) asm volatile("out.w %0,%1[r0]"::"r"((u32)(v)),"i"(port))
#define IN(port) ({ u32 v_; asm volatile("in.h %1[r0],%0":"=r"(v_):"i"(port)); v_; })
#define BARRIER asm volatile("":::"memory")
void irq_setup(void); void irq_off(void); void irq_on(void); u8* lz4(const u8* s,const u8* end,u8* d,const u8* first); void to_kram(const void* s,u32 n32); void from_kram(void* d,u32 n32);
extern u8 turn_;

/* ---- KING: AR is also used by the interrupts, so it is always kept here */
volatile u32 king_ar;
static void king_sel(u32 r) { king_ar=r; BARRIER; OUT(0x600,r); }
static void king(u32 r,u32 v) { king_sel(r); OUT(0x604,v); }
static void kingw(u32 r,u32 v) { king_sel(r); OUTW(0x604,v); }
static void kram_to(u32 page,u32 a) { kingw(0x0D,page<<31|1<<18|a); king_sel(0x0E); }
static void kram_back(u32 page,u32 a) { kingw(0x0D,page<<31|0x3FFu<<18|a); king_sel(0x0E); }
static void kram_from(u32 page,u32 a) { kingw(0x0C,page<<31|1<<18|a); king_sel(0x0E); }
static void vce(u32 r,u32 v) { OUT(0x300,r); OUT(0x304,v); }
static void vdc(u32 c,u32 r,u32 v) { if (c) { OUT(0x500,r); OUT(0x504,v); } else { OUT(0x400,r); OUT(0x404,v); } }

/* ---- pictures */
volatile u16 ticks;
static volatile int shown_=2,next_=-1; static volatile u8 hold_; static const u16* volatile colors_; static void load_colors(const u16* c); /* which of the three is on the screen, and which comes next */
#define BUF(k) ((u32)(k)<<15)

/* ---- the disc. KRAM page 1: the voice's ring at 0, eight pieces of 32 KB from the drive at 0x20000 */
#define CHUNK 32768u
#define SLOTS 48u
#define RING (SLOTS*CHUNK)
#define CHUNKS (MUSIC_CHUNKS+FILM_CHUNKS)
static u8 ring[RING+CHUNK] __attribute__((aligned(4))); /* one piece more: the first piece again, so that no picture is cut in two */
static volatile u32 dma_n,dma_busy,got,taken; static u32 in_piece; /* pieces handed over by the drive; bytes now in the ring; bytes used up */
static void dma_start(void) { u32 at=0x20000+((dma_n&7)<<14);
	king(0x03,1); kingw(0x09,at); kingw(0x0A,CHUNK); king(0x02,2); king(0x0B,3); king(0x07,1); dma_busy=1; }
static void dma_stop(void) { king(0x02,0); king(0x0B,0); dma_busy=0; }
static void dma_more(void) { if (!dma_busy&&dma_n<CHUNKS&&dma_n-got/CHUNK<8) dma_start(); }
void king_irq_c(void) { u32 was=king_ar; (void)IN(0x600); OUT(0x600,7); (void)IN(0x604); /* reading the status and register 7 takes back every other reason for this interrupt */
	if (dma_busy) { u32 left; OUT(0x600,0x0A); left=IN(0x604)|IN(0x606)<<16; if (!left) { king_ar=was; dma_stop(); dma_n++; dma_more(); } }
	king_ar=was; OUT(0x600,was); }
static void drain(void) { u32 n=got/CHUNK; if (n>=dma_n||got-taken>RING-4096) return;
	{ u32 at=got%RING; kram_from(1,0x20000+((n&7)<<14)+(in_piece>>1)); from_kram(ring+at,4096/32); if (at<CHUNK) { u32* a=(u32*)(ring+at); u32* b=(u32*)(ring+RING+at); int i; for (i=0;i<1024;i++) b[i]=a[i]; } }
	in_piece+=4096; got+=4096; if (in_piece==CHUNK) in_piece=0; }
void vdc_irq_c(void) { u32 was=king_ar; if (!(IN(0x400)&0x20)) return; ticks++;
	if (!hold_&&next_>=0) { u32 a=BUF(next_)>>10; OUT(0x600,0x21); OUT(0x604,a); OUT(0x600,0x23); OUT(0x604,a); shown_=next_; next_=-1; if (colors_) { load_colors(colors_); colors_=0; OUT(0x300,0); OUT(0x304,0x401); } }
	drain(); drain(); dma_more(); king_ar=was; OUT(0x600,was); }

static void delay(u32 n) { while (n--) asm volatile("nop"); }
static u32 phase(void) { u32 s=IN(0x602); if (!(s&0x40)) return 0; if (s&2) return 1; switch (s&0x1C) { case 0: return 2; case 4: return 3; case 8: return 4; case 0xC: return 5; default: return 7; } }
static void reg(u32 r,u32 v) { OUT(0x600,r); OUT(0x604,v); }
/* one READ(10) for the whole film and music: the drive waits whenever nobody takes its bytes */
static void cd_read(u32 lba,u32 n) { u8 c[10]={0x28,0,lba>>24,lba>>16,lba>>8,lba,0,n>>8,n,0}; u32 i;
	reg(3,0); reg(0,0x84); delay(0x10000); reg(1,1); delay(0x10000); reg(1,5); delay(0x10000); while (!phase()) ; delay(0x10000); reg(1,0); delay(0x10000); while (phase()!=4) ;
	reg(3,2); while (!(IN(0x602)&0x20)) ;
	for (i=0;phase()==4;i++) { while (!(IN(0x602)&0x20)) ; reg(0,i<10?c[i]:0); reg(1,1); reg(1,0x11); while (IN(0x602)&0x20) ; reg(1,1); while (!(IN(0x602)&0x20)&&phase()==4) ; }
	reg(1,0); reg(3,0); king_ar=3; }

/* waits for n more bytes and gives their place */
static const u8* need(u32 n) { while (got-taken<n) BARRIER; return ring+taken%RING; }
static void use(u32 n) { taken+=n; }

/* ---- music: rate 15734 (31469/2) */
#define TAIL ((MUSIC_CHUNKS-8)*CHUNK)
static u8 tail[TAIL] __attribute__((aligned(4)));
static void music_in(void) { u32 c,i; for (c=0;c<MUSIC_CHUNKS;c++) for (i=0;i<CHUNK;i+=4096) { const u8* p=need(4096);
	if (c<8) { kram_to(1,(c<<14)+(i>>1)); to_kram(p,4096/32); } else { const u32* a=(const u32*)p; u32* b=(u32*)(tail+(c-8)*CHUNK+i); u32 k; for (k=0;k<1024;k++) b[k]=a[k]; }
	use(4096); } }
static void voice_off(void) { king(0x50,1<<2); OUT(0x120,0x30); }
void con_music(void) { u32 r; king(0x50,0); king(0x51,1); king(0x58,0); kingw(0x59,0x1FFFF); king(0x5A,0);
	for (r=0x122;r<=0x128;r+=2) asm volatile("out.h %0,0[%1]"::"r"(r<0x126?0x3F:0),"r"(r)); OUT(0x120,0x30); OUT(0x120,0x0C); king(0x50,1<<2|1); }

/* ---- the film */
static u8 frame[2][SCREEN_W*SCREEN_H] __attribute__((aligned(4))); static u32 slot_,left_,count_; static int ready_=-1;
/* only the pieces of 32 points that differ from what that buffer holds */
static void upload(const u8* d,const u32* bits,u32 base) { u32 i=0,j; while (i<SCREEN_W*SCREEN_H/32) { u32 w=bits[i>>5]>>(i&31); if (!(w&1)) { if (!w) i=(i|31)+1; else i++; continue; }
	for (j=i+1;(j&7)&&(bits[j>>5]>>(j&31)&1);j++) ; /* a run stays inside its line: lines are kept mirrored and written from their end */
	kram_back(0,base+(i>>3)*(SCREEN_W/2)+(SCREEN_W/2-1)-(i&7)*16); to_kram(d+i*32,j-i); i=j; } }
const u8* con_film(unsigned long k) {
	if (k==2) { kram_to(1,0); to_kram(tail,TAIL/32); } /* CROWD begins: the voice is far from the start of its ring */
	if (k==5) voice_off();
	left_=pictures_in[k]; return (const u8*)k; }
const u8* con_next_bank(void) { return 0; }
const u8* con_film_tiles(const u8* p) { const u8* s; u32 n,i; u8* d; u32 w; turn_=1; if (!left_) return p; left_--;
	slot_^=1;
	n=*(const u32*)need(4); use(4); s=need(240+((n+3)&~3u)); d=frame[slot_]; lz4(s+240,s+240+n,d,frame[0]);
	w=count_++%3; while (shown_==(int)w||next_==(int)w) BARRIER; /* by turns, so that the maker knows what the buffer holds */
	upload(d,(const u32*)s,BUF(w)); use(240+((n+3)&~3u)); ready_=w; return p; }
const u8* con_film_map(const u8* p) { if (ready_>=0) { next_=ready_; ready_=-1; } return p; }

/* ---- the rest of the console's part */
static void load_colors(const u16* c) { u32 i; vce(1,0); OUT(0x300,2); for (i=0;i<PAL_BYTES/2;i++) OUT(0x304,c[i]); }
/* "dark" keeps the last picture up, as the Dreamcast does between scenes; the next one and its colours then change at the same moment */
static const u8* later_;
void con_colors(const u8* p) { later_=p; }
void con_screen(u8 on) { if (!on) { hold_=1; return; } colors_=(const u16*)later_; hold_=0; }
void con_tiles(u16 at,const u8* d,u8 n) { for (;n--;at++,d+=64) { int b=next_>=0?next_:shown_; u32 y,x,a=BUF(b)+(at/COLS*8)*(SCREEN_W/2)+at%COLS*4;
	for (y=0;y<8;y++) { kram_to(0,a+y*(SCREEN_W/2)); for (x=0;x<8;x+=2) OUT(0x604,d[y*8+x]<<8|d[y*8+x+1]); } } }
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}
static u16 target;
void con_wait(void) { target++; if ((s16)(ticks-target)>8) target=ticks; while ((s16)(ticks-target)<0) BARRIER; } /* a step that took too long is made up by the next */

void con_start(void) { u32 c,i; static const u16 micro[16]={0,1,2,3,0x100,0x100,0x100,0x100,0x100,0x100,0x100,0x100,0x100,0x100,0x100,0x100};
	vce(0,1); vce(1,0); vce(2,0x0088);
	OUT(0x600,1); OUT(0x604,0x80); OUT(0x604,0); /* drive: reset */
	for (c=0;c<2;++c) { vdc(c,5,0); vdc(c,9,0x10); vdc(c,10,0x0202); vdc(c,11,0x031F); vdc(c,12,0x1102); vdc(c,13,239); vdc(c,14,3); vdc(c,15,0x10); vdc(c,0x13,0x3F00); vdc(c,6,0); vdc(c,7,0); vdc(c,8,0); }
	king(0x0F,0x0101); king(0x61,0); king(0x40,0); OUT(0x204,0); king(0x12,0); king(0x16,0); for (i=0x30;i<0x38;++i) king(i,0); king(0x44,0x1FF);
	kram_to(0,0); for (i=0;i<0x20000;i++) OUT(0x604,0); kram_to(1,0); for (i=0;i<0x20000;i++) OUT(0x604,0x8080);
	king(0x15,0); king(0x13,0); king_sel(0x14); for (i=0;i<16;++i) OUT(0x604,micro[i]); king(0x15,1);
	king(0x10,3); king(0x20,0); king(0x21,0); king(0x22,0); king(0x23,0); king(0x2C,0x8888); king(0x12,1);
	for (i=4;i<8;i++) vce(i,0); vce(8,3<<4|4); vce(9,0); vce(14,0);
	vdc(0,5,8); delay(0x40000); cd_read(MUSIC_LBA,CHUNKS*(CHUNK/2048)); delay(0x400);
	dma_start(); irq_setup(); music_in(); }
