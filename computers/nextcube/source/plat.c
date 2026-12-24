/* plat.c : screen, clock and sound of the NeXT computers */
#include "plat.h"
#define IO32(a) (*(volatile u32*)(a))
#define IO8(a) (*(volatile u8*)(a))
extern const u8 rgb[256][3];	/* colours.py */
volatile u16 tick; static u32 mem[PW*(PH+HUDH)/4]; static u32 grey[256],pair[65536]; static u32* vram; static u16 stride; static u8 colour;
/* machine: 0 to 2 grey, 3 colour, 4 and 8 grey Turbo, 5 and 9 colour Turbo; a line has 1152 points in memory, 1120 on the Turbo ones */
static void find(void) { u8 m=IO32(0x0200C000)>>12&15; colour=m==3||m==5||m==9; vram=(u32*)(m==3?0x2C000000:m>3?0x0C000000:0x0B000000); stride=m>3?1120:1152; stride=colour?stride>>1:stride>>4; }
/* a colour becomes four dots, two of the upper line in bits 16 to 19, two of the lower one in bits 0 to 3; 0 is white, 3 is black. Colour screens: four bits each of red, green and blue */
static void table(void) { s16 i,k; for (i=0;i<256;++i) { const u8* c=rgb[i]; if (colour) grey[i]=(c[0]>>4)<<12|(c[1]>>4)<<8|(c[2]&0xF0); else { static const u8 O[4]={0,2,3,1}; u16 l=(c[0]*3+c[1]*6+c[2]+127)*12/2550,q=l>>2,r=l&3; u8 d[4]; for (k=0;k<4;++k) d[k]=3-(q+(O[k]<r)); grey[i]=(u32)(d[0]<<2|d[1])<<16|d[2]<<2|d[3]; } }
	{ u32* p=pair; for (i=0;i<256;++i) { u32 a=colour?grey[i]<<16:grey[i]<<4; for (k=0;k<256;++k) *p++=a|grey[k]; } } }
/* always two points at once out of a table of all pairs */
void show(void) { const u16* s=(const u16*)scr; const u32* g=pair; s16 y,k;
	if (colour) { u32* d=vram+(s32)216*stride+152; for (y=0;y<PH+HUDH;++y) { for (k=PW/8;k>0;--k) { *d++=g[*s++]; *d++=g[*s++]; *d++=g[*s++]; *d++=g[*s++]; } d+=stride-PW/2; } return; }
	{ u32 *d=vram+(s32)32*stride+3,*e=d+stride; for (y=0;y<PH+HUDH;++y) { for (k=PW/8;k>0;--k) { u32 a,b; a=g[*s++]<<8; a|=g[*s++]; b=g[*s++]<<8; b|=g[*s++]; *e++=a<<16|(u16)b; b>>=16; *d++=(a&0xFFFF0000)|b; } d+=2*stride-PW/8; e+=2*stride-PW/8; } } }
void blank(void) { s32 i; for (i=0;i<PW*(PH+HUDH)/4;++i) mem[i]=0; show(); }
void look(u8 k) { (void)k; }

/* ---- sound: 22050 times a second, each value played twice by the computer (44100). Two buffers take turns */
#define DMA IO32(0x02000040)
#define LEN 512
static s16 buf[2][LEN*2+8] __attribute__((aligned(16))); static u16 phase[3],add[3]; static s16 loud_[3],noise; static u16 nr=1; static u8 which,playing;
static const u16 ADD[52]={
#include "period.h"
};
void voice(u8 n,u8 note,u8 loud) { if (note==255) { loud_[n]=0; return; } add[n]=ADD[note>51?51:note]; loud_[n]=loud*260; }
void drum(u8 a) { noise=a?3600:0; if (a) loud_[2]=0; }
static void make(s16* p) { s16 i,a=loud_[0],b=loud_[1],c=loud_[2],d=noise; u16 x=phase[0],y=phase[1],z=phase[2],r=nr; for (i=LEN;i>0;--i) { s16 v; x+=add[0]; y+=add[1]; z+=add[2]; v=(s16)x<0?-a:a; v+=(s16)y<0?-b:b; v+=(s16)z<0?-c:c; r=r&1?(r>>1)^0xB400:r>>1; if (d) v+=r&1?d:-d; *p++=v; *p++=v; } phase[0]=x; phase[1]=y; phase[2]=z; nr=r; }
static void play(volatile u32* r,s16* p) { r[0]=(u32)p; r[1]=(u32)(p+LEN*2); }
/* called at every tick: buffers of 23 ms are longer than a tick, so never more than one has ended */
static void sound(void) { static u8 rest; u32 s; if (rest) { --rest; return; } s=DMA;
	if (playing&&(s&0x01000000)) { if (!(s&0x08000000)) return; make(buf[which]); play((volatile u32*)0x02004048,buf[which]); which^=1; DMA=0x000B0000; return; }	/* the next one: ended mark off, one more, go on */
	DMA=0x00300000; make(buf[0]); make(buf[1]); play((volatile u32*)0x02004040,buf[0]); play((volatile u32*)0x02004048,buf[1]); which=0; DMA=0x00030000; playing=1; rest=1; IO8(0x0200E000)=0xA0; IO8(0x0200E003)=0x1F; IO32(0x0200E004)=0; }
void clock(void) { (void)IO32(0x02016004); ++tick; music(); sound(); }
void pc_main(void) { s32 i; scr=(u8*)mem; IO32(0x02007800)=0; find(); table(); for (i=0;i<(s32)832*stride;++i) vram[i]=colour?0:0xFFFFFFFFUL; blank();
	IO8(0x0200E002)=2; IO8(0x0200E003)=0xC2; IO32(0x0200E004)=0xC0000000UL;	/* loudness: both sides full */
	IO32(0x02016004)=0; IO32(0x02016000)=(u32)16667<<16; IO32(0x02016004)=0xC0000000UL; IO32(0x02007800)=0x20000000UL; __asm__ volatile("move.w #0x2000,%%sr":::"cc"); main_(); }
