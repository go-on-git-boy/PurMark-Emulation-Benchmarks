/* hw.h : the console's own part. The picture behind is the layer that can be turned and stretched; here only the place of each line changes,
   out of tables in the picture memory, so the processor has nothing to do between the lines. Every thing in front is one sprite of up to 4 by 4 squares */
#define R16(a) (*(volatile u16*)(a))
#define VID(r) R16(0xF00000+(r))
#define VR(a) (0xF40000+(unsigned long)(a))
#define AT(a) ((volatile u16*)at__(a)) /* gcc -mshort calculates 16 bits of a place unless told not to */
static unsigned long at__(unsigned long a) { return 0xF40000+a; }
#define BK (bk?0xC00:0)
#define MAPS 0x18000	/* two maps of 64 by 64 squares */
#define TAB 0x1C000	/* two sets of tables: how wide, from where across, from which line */
#define LIST_ 0x1E000	/* two lists of 256 things */
#define NAMES_ 0x1F000	/* which squares a thing has */
#define MAXS 254
extern const u8 datafile[]; volatile u16 tick;
volatile u16 shown_; volatile u8 ready; u8 every,song,bang,first_; static u8 sc,bk,nt; static u8 ns; static volatile u16* lp; static volatile u16* ly; static u16 ln;
static void copy(const u16* p,unsigned long to,u16 n) { volatile u16* o=(volatile u16*)to; n>>=1; while (n--) *o++=*p++; }
#define load(...) load_(__VA_ARGS__)
static void load_(u16 z,unsigned long at,u16 n,unsigned long to) { unsigned long p=(unsigned long)datafile; (void)z; copy((const u16*)(p+at),to,n); }
#define pal(d,to) load_(d,0xF00200+(to)*2)
static void zero(unsigned long to,u16 n) { volatile u16* o=(volatile u16*)to; while (n--) *o++=0; }
static void put_ent(u8 x,u8 y,u16 e) { volatile u16* m=AT(MAPS+((u16)y*64+x)*2); m[0]=e; m[32]=e; m[4096]=e; m[4096+32]=e; }
static void put(u8 x,u8 y,u8 t) { put_ent(x,y,t); }
static void line_(s16 x,u8 b) { u16 v=(u16)x&255; *lp++=v>>8; *lp++=v<<8; ++ln; v=ln-1+(b?256:0); *ly++=v>>8; *ly++=v<<8; }
static void fill_(u8 a,u8 b,s16 x) { u8 n=b-a; ln=a; lp=AT(TAB+0x400+BK+(u16)(a+8)*4); ly=AT(TAB+0x800+BK+(u16)(a+8)*4); while (n--) line_(x,0); }
static void obj_begin(void) { ns=0; }
/* a thing: its squares stand in a table in the picture memory, made once for each scene */
static u16 at_[200],wide_[200]; static s16 oy_[200];
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { volatile u16* o; if (ns>=MAXS||x<=-32||x>=W||y<=-32||y>=H-8) return; o=AT(LIST_+(bk?0x800:0)+(u16)(MAXS-ns)*8); o[0]=0x4000|(wide_[id]&0xFF00)|((y+oy_[id]+8)&511); o[1]=0x4000|(f?0x800:0)|(wide_[id]&255); o[2]=(x&511)|5<<11; o[3]=at_[id]; ns++; }
static void names(u8 a,u8 b) { u16 to=NAMES_/2; for (;a<b;a++) { const u8* p=objl+objo[a]; u8 n=p[0],i,k,wide,high=0,lg=0; s16 top=99; const u8* q; volatile u16* o; wide=(p[2]+8)>>3; while ((1<<lg)<wide) lg++; for (q=p+3,i=0;i<n;i++,q+=3) { if ((s8)q[1]<top) top=(s8)q[1]; } for (q=p+3,i=0;i<n;i++,q+=3) { k=((s8)q[1]-top)>>3; if (k+1>high) high=k+1; }
	o=AT((unsigned long)to*2); for (i=0;i<high<<lg;i++) o[i]=1023; for (q=p+3,i=0;i<n;i++,q+=3) o[((((s8)q[1]-top)>>3)<<lg)+(q[0]>>3)]=q[2]|(u16)(8+p[1])<<12; at_[a]=high==1&&!lg?q[-1]|(u16)(8+p[1])<<12:to>>1; wide_[a]=(u16)(high-1)<<9|lg; oy_[a]=top; to+=(high<<lg)+1&~1; } }
static void show(void) { ready=1; while (ready); }
static void layers(u8 on) { VID(8)=on?0x20C:0x200; }
static void lines0(void) { u8 k=bk; fill_(0,H,0); bk^=1; fill_(0,H,0); bk=k; }
static void off(void) { every=1; obj_begin(); show(); layers(0); nt=0; }
static void clear(void) { zero(VR(0),0xC000); zero(VR(MAPS),0x1800); }
#define NOBJ (sizeof(objo)/2)
#define mapped(...) mapped_(__VA_ARGS__)
static void mapped_(u16 z,unsigned long at,u16 n,u8 row) { unsigned long to=VR(MAPS)+(u16)row*128; (void)z; for (;n;n-=64,at+=64,to+=128) { load_(0,at,64,to); load_(0,at,64,to+64); } }
static void scene_load(u8 n) { static const u16 first[5]={0,CAR,CRIT,ROBOT,NOBJ}; off(); sc=n; clear(); lines0();
#define SCENE(n) load(BG##n,VR(0)); load(FG##n,VR(0x10000)); pal(PALB##n,0); pal(PALF##n,128);
	if (n==0) { SCENE(0) mapped(MAPA0,0); mapped(MAPB0,32+LAND/8); } else if (n==1) { SCENE(1) mapped(MAPA1,0); mapped(MAPB1,32+LAND/8); } else if (n==2) { SCENE(2) mapped(MAPA2,0); } else { SCENE(3) }
	names(first[n],first[n+1]); }
/* where nothing is drawn the console shows colour 128: the sky's */
static void scene_on(void) { R16(0xF00300)=R16(0xF00200); layers(1); }
static void page(void) { off(); sc=9; clear(); lines0(); load(PAGE,VR(0)); pal(PALP,0); }
static void page_show(void) { scene_on(); }
static void wall_row(u8 r,const u8* t) { volatile u16* m=AT(MAPS+(nt?0:0x2000)+(u16)r*128); u8 i; for (i=0;i<NC;i++) *m++=t[i]+WALLBASE; }
#define mul8(a,b) ((u16)((u16)(u8)(a)*(u8)(b)))
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
static void present(void) { if (sc==3) nt^=1; else if (sc<2) { u16 k=ln; for (;k<H;k++) line_(0,0); } else fill_(H-8,H,0); show(); }
/* sound: every voice plays a piece of the sound processor's memory; that processor itself is not needed */
#define SND(r,v) (*(volatile u8*)0xE80420=(r),*(volatile u8*)0xE80422=(v))
static u16 vol_[4];
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; if (n&&v) { SND(0x20+ch,(u8)p); SND(0x30+ch,p>>8); SND(0xE0+ch,v*0x11); if (!vol_[ch]) { vol_[ch]=1; SND(0x17,0x10|ch); } } else { vol_[ch]=0; SND(0x17,ch); } }
static void noise(u8 v) { if (v) { SND(0xE3,(v>15?15:v)*0x11); if (!vol_[3]) { vol_[3]=1; SND(0x17,0x13); } } else { vol_[3]=0; SND(0x17,3); } }
/* 60 times a second, at the end of the picture */
void vblank_c(void) { tick++; if (ready&&(u16)(tick-shown_)>=every) { VID(0x20)=(LIST_+(bk?0x800:0)+(MAXS+1-ns)*8)>>2; VID(0x22)=ns?ns-1:0; if (!ns) VID(0x20)=(LIST_+255*8)>>2;
	VID(0x194)=(MAPS+(nt?0x2000:0))>>2; VID(0x198)=(TAB+BK)>>2; VID(0x19A)=(TAB+0x400+BK)>>2; VID(0x19E)=(TAB+0x800+BK)>>2; bk^=1;
	if (ba) { put_ent(ba,H/8-1,STAT[sc][bt]); ba=0; } shown_=tick; ready=0; } music(); }
static void setup(void) { u16 i,k; u8* s=(u8*)0xE80000; layers(0); R16(0xE9001C)=0x0A; zero(VR(0),0); zero(VR(LIST_),0x400); for (k=0;k<2;k++) for (i=0;i<256;i++) *AT(TAB+(k?0xC00:0)+i*2)=0x100;
	VID(0x180)=0x2C22; VID(0x184)=VID(0x186)=VID(0x188)=VID(0x18A)=0; VID(0x18C)=VID(0x18E)=VID(0x190)=VID(0x192)=0; VID(0x182)=0xC140; VID(0x196)=0; VID(0x26)=0;
#define RAM8(a,v) R16(0xE80000+(a))=(v)
	for (i=0;i<64;i+=2) { RAM8(0x1000+i,i<32?0xC0C0:0x4040); RAM8(0x1040+i,i<16?0xC8C8:0x5C5C); RAM8(0x1080+i,((i<32?64+i*4:320-i*4))*0x0101); } k=0x1234; for (i=0;i<8192;i+=2) { k^=k<<7; k^=k>>9; k^=k<<8; RAM8(0x2000+i,k); }
	for (i=0;i<16;i++) SND(0x17,i); for (i=0;i<4;i++) { SND(0x50+i,i==3?14:0); SND(0x60+i,i==3?0:0); SND(0x70+i,i==3?0x80:0x40+i); SND(0x90+i,0); } SND(0x23,0); SND(0x33,2); VID(0x1F0)=1; R16(0xE90010)=0x8080; }
void game(void);
void cmain(void) { setup(); __asm__ volatile("move.w #0x2000,%sr"); game(); }
