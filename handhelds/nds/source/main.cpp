/* main.cpp : PurMark Emulation Benchmarks: Nintendo DS, version 3, after the Dreamcast version. Four scenes of 600 steps, one picture a step, 60 a second wanted: FLIGHT, RACE, CROWD, BATTLE.
   Every run is the same: nothing in the game looks at the time, except the pace. The lower screen shows the same picture as the upper one: the console has two. */
#include "regs.h"
typedef unsigned long long u64; typedef volatile unsigned vu32;
extern "C" { void halt(void); void dcflush(void); int main(void);
void* memset(void* d,int c,u32 n) { u8* p=(u8*)d; while (n&&((u32)p&3)) { *p++=(u8)c; n--; } u32 w=(u32)(c&255)*0x1010101u; u32* q=(u32*)p; for (;n>=4;n-=4) *q++=w; p=(u8*)q; while (n--) *p++=(u8)c; return d; }
void* memcpy(void* d,const void* s,u32 n) { u8* p=(u8*)d; const u8* q=(const u8*)s; if (!(((u32)p|(u32)q)&3)) { u32* a=(u32*)p; const u32* b=(const u32*)q; for (;n>=4;n-=4) *a++=*b++; p=(u8*)a; q=(const u8*)b; } while (n--) *p++=*q++; return d; }
volatile u32 vbl; extern const u8 pics_bin[],pals_bin[]; extern const u32 music_bin[]; }
#include "fx.h"
#include "load.h"
#include "font.h"
#include "pics.h"
#include "rate.h"
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
#define TIMER_START do { R16(0x4000102)=0; R16(0x4000106)=0; R16(0x4000100)=0; R16(0x4000104)=0; R16(0x4000106)=0x84; R16(0x4000102)=0x80; } while (0)
#define TIMER_READ ((u32)R16(0x4000100)|(u32)R16(0x4000104)<<16)
#include "gx.h"
static Fx power(Fx x,int up) { Fx l=0,y; if (up) { int n=(int)x; if (x<n) n--; Fx f=x-n,s=1,b=1.41421356_x; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=0.5_x; n++; } return s; } while (x>=2) { x*=0.5_x; l+=1; } while (x<1) { x*=2; l-=1; } y=0.5_x; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=0.5_x; l+=y; } y*=0.5_x; } return l; }

#include "scenes.h"
static void dma(const void* s,void* d,u32 n) { while (DMA_CR(3)&DMA_BUSY); DMA_SRC(3)=(u32)s; DMA_DEST(3)=(u32)d; DMA_CR(3)=0x84000000u|(n/4); while (DMA_CR(3)&DMA_BUSY); }
static void nextpicture(void) { u32 v=vbl; while (vbl==v) halt(); }
/* ---- pictures ---- */
static u32 vtop,skyat,liveat,fireat; static u32 place_(u32 t,int from,u32 len,int kind_,int lw,int lh,int pal,int open_hole) { u32 a=vtop; if (from>=0) { dma(pics_bin+from,(u8*)VRAM_A+a,len); } vtop+=(len+7)&~7u; texfmt[t]=a>>3|(u32)(lw-3)<<20|(u32)(lh-3)<<23|(u32)kind_<<26|(t==TX_LID||t==TX_GLOW||t==TX_LOGO||t==TX_FIRE?0:3u<<16)|(open_hole?1u<<29:0); texpal[t]=(u32)pal>>4; texu[t]=(u8)(lw-4); texv[t]=(u8)(lh-4); return a; }
static void art(void) { VRAM_CR(0)=0x80; VRAM_CR(1)=0x80; VRAM_CR(4)=0x80; dma(pals_bin,VRAM_E,(PALS+3)&~3); vtop=8; texfmt[0]=0; skyat=place_(TX_SKY,PIC_SKY1,32768,4,8,7,PAL_SKY1,0); liveat=place_(TX_LIVE,-1,32768,7,7,7,0,0); place_(TX_SKIN0,PIC_SKINS,LEN_SKINS,4,7,7,PAL_SKIN0,0); for (int i=1;i<8;i++) { texfmt[TX_SKIN0+i]=texfmt[TX_SKIN0]; texpal[TX_SKIN0+i]=(PAL_SKIN0+i*512)>>4; texu[TX_SKIN0+i]=texv[TX_SKIN0+i]=3; }
	place_(TX_TONGUE,PIC_TONGUE,LEN_TONGUE,4,7,7,PAL_TONGUE,0); place_(TX_FLOOR,PIC_FLOOR,LEN_FLOOR,4,7,7,PAL_FLOOR,0); place_(TX_AMP,PIC_AMP,LEN_AMP,4,7,7,PAL_AMP,0); place_(TX_MAP,PIC_MAP,LEN_MAP,4,6,6,PAL_MAP,0); place_(TX_GLOW,PIC_GLOW,LEN_GLOW,6,6,6,PAL_WHITES,0); place_(TX_SMOKE,PIC_SMOKE,LEN_SMOKE,6,6,6,PAL_WHITES,0); place_(TX_LID,PIC_LID,LEN_LID,3,6,6,PAL_LID,1); place_(TX_LITTLE,PIC_LITTLE,LEN_LITTLE,3,5,5,PAL_LITTLE,1); place_(TX_LOGO,PIC_LOGO,LEN_LOGO,3,7,5,PAL_LOGO,1); fireat=place_(TX_FIRE,-1,2048,6,5,6,PAL_FIRES,0); VRAM_CR(0)=0x83; VRAM_CR(1)=0x8B; VRAM_CR(4)=0x83; }
/* nothing stands still: a picture of 128x128 is bent and laid over itself, an eighth in every step */
static u16 liveb[16*128] __attribute__((aligned(32))); static int livehalf=-1;
HOT static void living(int,int from,Fx T,Fx drift,Fx bend) { static s32 by[128]; const u16* s=(const u16*)(pics_bin+(from==0?PIC_RAW_SKY0:from==5?PIC_RAW_TONGUE:PIC_RAW_WALL)); for (int i=0;i<128;i++) by[i]=(int)((fsin(Fx(i)/64+T*0.09_x)+fsin(Fx(i)*5/128+T*0.05_x)*0.5_x)*bend*64)&~0x7f; int d1=(int)(T*drift*0.5_x),d2=-(int)(T*drift*0.3_x); int half=(int)(step&7)*16; livehalf=half; u32* q=(u32*)liveb;
	for (int y=half;y<half+16;y++) { int sx=(int)((fsin(Fx(y)/32+T*0.11_x)+fsin(Fx(y)*3/64-T*0.07_x)*0.6_x)*bend*0.5_x); u32 u=(u32)(sx+d1),w=(u32)(d2-sx); s32 sy=y*128; for (int x=0;x<128;x+=2) { s32 m=by[x]; const u16* a=s+((sy+m)&0x3f80),*b=s+((sy-m)&0x3f80); u32 A=a[(u+(u32)x)&127]|(u32)a[(u+(u32)x+1)&127]<<16,B=b[(w+(u32)x)&127]|(u32)b[(w+(u32)x+1)&127]<<16; *q++=((A&0x7BDE7BDEu)>>1)+((B&0x7BDE7BDEu)>>1)|0x80008000u; } } }
/* fire: heat rises, cools and spreads. 32 wide, 64 high */
static u8 heat[66][32] __attribute__((aligned(32))),fireb[2048] __attribute__((aligned(32))); static int firenew; static u32 firers=5;
HOT static void fire(int low) { /* the upper half in one step, the lower and the picture in the next */
	for (int y=low?32:0,e=y+32;y<e;y++) { const u8* a=heat[y+1],*b=heat[y+2]; u8* o=heat[y]; int p=a[0],q=a[1]; for (int x=1;x<31;x++) { int r=a[x+1],v=((p+q+r+b[x])*255>>10)-(x&1)*2-2; o[x]=(u8)(v<0?0:v); p=q; q=r; } }
	if (!low) return; u32 r=firers; for (int x=0;x<32;x++) { r=r*69069+1; int e=x<16?x:31-x; heat[64][x]=heat[65][x]=e<3?0:(r>>24)>90?255:(u8)(r>>24); } firers=r;
	const u32* h=(const u32*)heat; u32* o=(u32*)fireb; for (int i=0;i<512;i++) { u32 w=h[i]; o[i]=(w&0xf8f8f8f8u)|(w>>5&0x07070707u); } firenew=1; }
/* ---- letters: a layer of points over the picture, only for the title and the result page ---- */
#define GREY 0xffb8a8b0
#define BONE_ 0xfff0e4c8
#define GOLD_ 0xffffd040
#define ROSE 0xffe0708c
static const u32 INKS[5]={GREY,BONE_,GOLD_,ROSE,0xff0c060c}; static u32 ink[24*32*8] __attribute__((aligned(32))); static int inkdirty,inkused;
static void dot(int x,int y,u32 c) { if ((u32)x>255||(u32)y>191) return; u32* t=&ink[((y>>3)*32+(x>>3))*8+(y&7)]; int s=(x&7)*4; *t=(*t&~(15u<<s))|c<<s; }
static void text(int x,int y,u32 c,const char* t) { u32 n=2; for (u32 i=0;i<5;i++) if (INKS[i]==c) n=i+1; for (;*t;t++,x+=7) { int g=*t-32; if (g<=0||g>95) continue; for (int p=1;p>=0;p--) for (int b=0;b<12;b++) for (int a=0;a<8;a++) if (font[g][b]>>a&1) dot(x+a+p,y+b+p,p?5:n); } inkdirty=inkused=1; }
static void middle(int y,u32 c,const char* t) { int n=0; while (t[n]) n++; text(128-n*7/2,y,c,t); }
static void clean(void) { if (inkused) { memset(ink,0,sizeof ink); inkdirty=1; inkused=0; } }
static char* num(char* p,int v,int w) { p+=w; char* e=p; *p=0; do { *--p=(char)('0'+v%10); v/=10; w--; } while (v&&w>0); while (w-->0) *--p=' '; return e; }
static void tenth(char* s,u32 v) { num(s,(int)v/10,4); s[4]='.'; s[5]=(char)('0'+v%10); s[6]=0; }
/* ---- a picture ---- */
static u32 shown; static int skywant=-1; static const int SKYPIC[4]={PIC_SKY1,PIC_SKY1,PIC_SKY1,PIC_SKY3},SKYPAL[4]={PAL_SKY1,PAL_SKY1,PAL_SKY1,PAL_SKY3};
static u32 busy_; struct { char name[8]; u32 n,sum,worst,p,v,g; } st={"DSBUSY#",0,0,0,0,0,0};
static void begin(void) {
#ifdef TIME
	mark_=markp=0; prof.n++;
#endif
	 front=900; pid=0; way=NOWHERE; lasttex=lastpoly=~0u; isopen=0; livehalf=-1; firenew=0; TIMER_START; MATRIX_CONTROL=1; }
static void end(void) { dcflush(); busy_=TIMER_READ;
#ifdef TIME
	{ static u32 nn; if (++nn>8) { st.n++; st.sum+=busy_; if (busy_>st.worst) st.worst=busy_; } while (GFX_STATUS>>27&1); u32 p=GFX_POLYGON_RAM_USAGE&4095,v=GFX_VERTEX_RAM_USAGE&8191,g=TIMER_READ; if (nn>8) { if (p>st.p) st.p=p; if (v>st.v) st.v=v; if (g>st.g) st.g=g; } }
#endif
	GFX_FLUSH=3; /* see-through things in our order, deepness by distance */ nextpicture(); u32 v=vbl; while ((GFX_STATUS>>27&1)&&vbl==v); /* the 3D unit wasn't ready: the picture comes one later */
	/* the catcher takes this picture into one part of the memory while the lower screen shows the last one from the other */
	int f=(int)(++shown&1); REG_DISPCAPCNT=0; if (f) { VRAM_CR(3)=0x80; VRAM_CR(2)=0x84; REG_DISPCNT_SUB=0x10805; } else { VRAM_CR(2)=0x80; VRAM_CR(3)=0x84; REG_DISPCNT_SUB=0x11025; } REG_DISPCAPCNT=1u<<31|3u<<20|(f?3u:2u)<<16|16;
	if (livehalf>=0||firenew||skywant>=0) { VRAM_CR(0)=0x80; VRAM_CR(1)=0x80; if (livehalf>=0) dma(liveb,(u8*)VRAM_A+liveat+livehalf*256,sizeof liveb); if (firenew) dma(fireb,(u8*)VRAM_A+fireat,sizeof fireb); if (skywant>=0) { dma(pics_bin+SKYPIC[skywant],(u8*)VRAM_A+skyat,32768); texpal[TX_SKY]=(u32)SKYPAL[skywant]>>4; skywant=-1; } VRAM_CR(0)=0x83; VRAM_CR(1)=0x8B; }
	if (inkdirty) { dma(ink,(void*)0x06000000,sizeof ink); inkdirty=0; } }
/* ---- sound ---- */
static u32 orders; static void piece(int n) { orders++; SHARED->order=(u32)ORDERS<<8|(orders&31)<<3|(u32)n; }
static void soundready(void) { Shared* s=SHARED; s->rate=RATE; for (int n=0;n<5;n++) for (int v=0;v<2;v++) { s->at[n][v]=(u32)music_bin+80+music_bin[n*4+v*2]; s->words[n][v]=music_bin[n*4+v*2+1]; } }
/* ---- the game ---- */
#define CONSOLE "NINTENDO DS"
#define STEPS 600 /* steps of the game a scene, one for every picture */
#define SLOT 630 /* time of a scene at full speed, in display pictures */
#define INTRO 240
typedef struct { u32 ticks,low,check; } Result; static Result res[4]; static u32 total,check;
static u32 mixin(u32 h,const void* d,int n) { const u8* p=(const u8*)d; while (n--) { h^=*p++; h*=16777619u; } return h; }
static APART void show(int part) { Fx T=Fx((int)step)/60; fogged=2u<<22; ambient=24; nshadow=0; MARK(0); if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); flatend(); MARK(8); if (nshadow) shadows(); MARK(9); glass(part,T); MARK(10);
	hdr(SEETHROUGH,4,5,6,0,TX_NONE,0,0,0); quad(500,26,116,10,80,0,0,0,0,0xc0140810,0xc0140810); quad(502,28,Fx((int)step*112/600),6,81,0,0,0,0,GOLD_,GOLD_); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { Fx T=(int)t/60.0_x; fogged=2u<<22; ambient=22; zoom=697; LX=0.34_x; LY=0.45_x; LZ=-0.82_x; view(0,0.28_x,-7.7_x,0,0,0); lights(0.30_x,0.14_x,0.30_x,1,0.86_x,0.68_x); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,0.0002_x,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-0.35_x,0,fsin(T*0.07_x)*0.02_x,1.25_x),q; turned(&q,&p,0,0,0,fsin(T*0.11_x)*0.008_x,0,fsin(T*0.09_x)*0.006_x,1); model(head_title,&q,SKIN_T(0),5,0); at(&q); usexf(); solid(SKIN_T(7),5,5,0); { RP a[2][33]; for (int i=0;i<33;i++) { Fx w=0.5_x+i/64.0_x,x=fcos(w)*1.2_x,z=fsin(w)*1.12_x,y=0.58_x+fcos(w)*0.05_x; a[0][i]=moved(x,y+0.09_x,z); a[1][i]=moved(x,y-0.09_x,z); for (int k=0;k<2;k++) { a[k][i].uv=cell(GOLD,0.5_x,k); a[k][i].c=grey(0.5_x-fsin(w)*0.5_x); } } band(a[0],a[1],33,1); for (int i=0;i<64;i++) { Fx w=0.503_x+i/128.0_x,x=fcos(w)*1.21_x,z=fsin(w)*1.13_x,y=0.67_x+fcos(w)*0.05_x,h=i&7?i&3?0.05_x:0.08_x:0.13_x,d=0.0016_x; RP r[4]={moved(x,y,z),moved(x,y-h,z),moved(fcos(w+d)*1.21_x,y,fsin(w+d)*1.13_x),moved(fcos(w+d)*1.21_x,y-h,fsin(w+d)*1.13_x)}; for (int k=0;k<4;k++) { r[k].uv=cell(MOUTH,0.5_x,0.5_x); r[k].c=0xffffffff; give(r+k,k==3); } } }
	hdr(SEETHROUGH,4,5,6,0,TX_LOGO,0,0,0); quad(176,8,288,72,90,0,0,1,1,0xffffffff,0xffffffff); if (t==0) { clean(); middle(31,BONE_,"EMULATION BENCHMARKS"); middle(153,BONE_,CONSOLE); middle(165,ROSE,"YOU ARE BEING MEASURED"); text(6,179,GREY,VERSION_TEXT); } }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { i*=2; j*=2; Fx a=(i-12)*0.0305_x+0.25_x,b=(j-6)*0.034_x,r=10.0_x+hash(i,j)*0.3_x; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { i*=2; j*=2; return grey(0.45_x+0.02_x*j-0.012_x*fabsf_(i-12)); }
static APART void results(u32 t) { Fx T=(int)t/60.0_x,shut=T<3?T/3:1; char s[24]; fogged=2u<<22; ambient=30; zoom=416; LX=0; LY=0.3_x; LZ=-0.9_x; lights(0.24_x,0.08_x,0.14_x,1,0.82_x,0.72_x); view(0,0.6_x,-8,0,0.01_x,0); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,0.0002_x,0,0,0,0,0xffffe0a0,0xffffe0a0);
	ground_of(13,7,bowl,bowlc,0.5_x,0.5_x,TX_TONGUE); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=0;i<14;i++) { Fx a=(i-6.5_x)/14*0.398_x; Pose p=placed(fsin(a)*8.2_x,k*(2.35_x+1.6_x*(1-shut)+0.22_x*fcos(a*2))+0.2_x,fcos(a)*8-0.5_x,a,1); p.m[5]=k; model(w[i&3],&p,SKIN_T(7),5,0); } { Pose p=placed(0,-7.6_x+fsin(T*0.2_x)*0.15_x,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,0.6_x,0),v3(0,-0.5_x,7),4.8_x,5.6_x,3,0.6_x,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	flatend(); hdr(SEETHROUGH,4,5,6,0,TX_NONE,0,0,0); quad(58,14,524,452,70,0,0,0,0,ROSE,ROSE); quad(58,18,524,444,71,0,0,0,0,0xff1a0a12,0xff1a0a12); if (t) return; clean(); middle(12,GOLD_,"YOU HAVE BEEN MEASURED"); text(32,30,GREY,"SCENE"); text(122,30,GREY,"GAME FPS"); text(182,30,GREY,"LOWEST");
	for (int i=0;i<4;i++) { Result* q=&res[i]; int y=43+i*12; text(32,y,BONE_,name[i]); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(136,y,GOLD_,s); num(s,(int)q->low,4); text(196,y,BONE_,s); }
	middle(96,GOLD_,"THAT IS ALL OF YOU."); text(32,113,GREY,"FULL SPEED"); tenth(s,4*SLOT/6); text(109,113,BONE_,s); text(158,113,GREY,"SECONDS"); text(32,125,GREY,"YOUR SPEED"); tenth(s,(total+3)/6); text(109,125,GOLD_,s); text(158,125,GREY,"SECONDS");
	text(32,141,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int d=(int)(check>>(28-i*4)&15); s[i]=(char)(d<10?'0'+d:'A'+d-10); } s[8]=0; text(144,141,BONE_,s); middle(157,GREY,"PurMark Emulation Benchmarks"); middle(168,GREY,CONSOLE ", " VERSION_TEXT); }
static void black(int n) { while (n-->0) { begin(); clean(); hdr(OPAQUE,1,0,6,1,TX_NONE,0,0,0); quad(0,0,640,480,0,0,0,0,0,0xff000000,0xff000000); flatend(); end(); } }
static void scene(int part) { step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*Fx(0.37_x)); skywant=part; u32 first=vbl; piece(part+1); black(2); u32 start=vbl,et=start; Result* q=&res[part]; q->low=999;
	while (step<STEPS) { begin(); logic(part); if (part==BATTLE) fire((int)step&1); show(part); end(); step++; if (step%30==0) { u32 cv=vbl,n=(1800+(cv-et)/2)/(cv-et); if (n<q->low) q->low=n; et=cv; } }
	q->ticks=vbl-start; q->check=mixin(2166136261u,&g,sizeof g); if (vbl-first>=SLOT) piece(5); while (vbl-first<SLOT) black(1); total+=vbl-first; }
int main(void) {
	REG_POWCNT=0x820F; REG_IF=~0u; REG_DISPSTAT=8; REG_IE=1; REG_IME=1; __asm__ volatile("mrs r0,cpsr\nbic r0,r0,#0x80\nmsr cpsr_c,r0":::"r0"); for (int i=0;i<9;i++) VRAM_CR(i)=0; REG_DISPCNT=0; REG_DISPCNT_SUB=0; REG_BRIGHT=0; REG_BRIGHT_SUB=0; REG_DISPCAPCNT=0; for (u32 a=0x4000010;a<0x4000058;a+=2) { R16(a)=0; R16(a+0x1000)=0; }
	memset((void*)0xB000000,0,0x2400); for (int i=0;i<1025;i++) sines[i]=sines_[i]; SHARED->order=0; soundready(); art(); clay_start(); VRAM_CR(5)=0x81; VRAM_CR(6)=0x89; for (int i=0;i<768;i++) ((volatile u16*)0x06006000)[i]=(u16)i; for (u32 i=0;i<sizeof ink/4;i++) ((volatile u32*)0x06000000)[i]=0; REG_BG1CNT=12<<8|0<<2; REG_BG0CNT=1; for (int i=0;i<5;i++) BG_PALETTE[i+1]=(u16)c15(INKS[i]);
	/* the lower screen: a picture of points, or the same as twelve large sprites */ REG_BG3CNT_SUB=1<<14|1<<7|1<<2; REG_BG3PA_SUB=256; REG_BG3PB_SUB=0; REG_BG3PC_SUB=0; REG_BG3PD_SUB=256; REG_BG3X_SUB=0; REG_BG3Y_SUB=0; for (int i=0;i<128;i++) { OAM_SUB[i*4]=0x200; if (i<12) { OAM_SUB[i*4]=(u16)(i/4*64|3<<10); OAM_SUB[i*4+1]=(u16)(i%4*64|3<<14); OAM_SUB[i*4+2]=(u16)(i%4*8|(i/4*8)<<5|15<<12); } }
	GFX_STATUS=1u<<15; GFX_CONTROL=1|1<<3|1<<7|0<<8|1<<4; GFX_CLEAR_COLOR=31u<<16|63u<<24; GFX_CLEAR_DEPTH=0x7fff; GFX_VIEWPORT=0|0<<8|255u<<16|191u<<24; GFX_ALPHA_TEST=0; for (int i=0;i<8;i++) R16(0x4000330+i*2)=0; MATRIX_CONTROL=2; MATRIX_IDENTITY=0; MATRIX_CONTROL=3; MATRIX_IDENTITY=0; MATRIX_CONTROL=1; GFX_FLUSH=3; nextpicture(); nextpicture(); REG_DISPCNT=0x10308;
	for (;PART>=0;) scene(PART);
	piece(0); for (u32 t=0;t<INTRO;t++) { begin(); intro(t); end(); } total=0; for (int i=0;i<4;i++) scene(i); check=2166136261u; for (int i=0;i<4;i++) check=mixin(check,&res[i].check,4); piece(5); clean(); for (u32 t=0;;t++) { begin(); results(t); end(); if (t>16000) t=300; } }
