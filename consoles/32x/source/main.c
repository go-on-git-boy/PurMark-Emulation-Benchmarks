/* PurMark Emulation Benchmarks: 32X, version 2. The Dreamcast version on this console: the same scenes, figures, camera, colors, order, timing and music,
   600 steps of the game a scene. The game's rules run every step; a picture is drawn every PACE steps, always the same ones, so every run does the same work.
   scenes.h is the PlayStation version's (the Dreamcast staging in whole numbers), 32x.h is how the 32X draws it, lists.h sorts the faces and draw.h draws them.
   The first SH2 moves everything, turns the corners and lists what is seen, then both SH2s draw the list, the first the even lines and the second the odd ones.
   -DPART=0 to 3 repeats one scene without an end, for measuring. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32; typedef long long s64; typedef volatile u32 vu32; typedef volatile s32 vs32;
typedef __SIZE_TYPE__ size_t;
void* memset(void* d,int c,size_t n) { u8* p=d; while (n&&((u32)p&3)) { *p++=c; n--; } u32 w=(u8)c*0x01010101u; while (n>=4) { *(u32*)p=w; p+=4; n-=4; } while (n--) *p++=c; return d; }
void* memcpy(void* d,const void* s,size_t n) { u8* p=d; const u8* q=s; if (!(((u32)p|(u32)q)&3)) while (n>=4) { *(u32*)p=*(const u32*)q; p+=4; q+=4; n-=4; } while (n--) *p++=*q++; return d; }
int memcmp(const void* a,const void* b,size_t n) { const u8 *p=a,*q=b; for (;n--;p++,q++) if (*p!=*q) return *p-*q; return 0; }
#include "data.h"
#include "load.h"
#ifndef PART
#define PART -1
#endif
#undef VERSION
#undef CLOSE_HEADS
#define CLOSE_HEADS 1 /* only the head nearest the eye has all its corners */
#define VERSION "2"
#define CONSOLE "32X"
#define R16(a) (*(volatile u16*)(a))
#define R32(a) (*(volatile u32*)(a))
#define SYS 0x20004000
#define VID 0x20004100
#define FAR(v) (*(volatile __typeof__(v)*)((u32)&(v)|0x20000000)) /* past the processor's own memory */
static inline void forget(void) { *(volatile u8*)0xFFFFFE92|=0x10; } /* empty the processor's own memory: the other one has written */
static inline s32 div32(s32 n,s32 d) { R32(0xFFFFFF00)=d; R32(0xFFFFFF04)=n; return (s32)R32(0xFFFFFF14); }
static inline s32 div64(s64 n,s32 d) { R32(0xFFFFFF00)=d; R32(0xFFFFFF10)=(u32)(n>>32); R32(0xFFFFFF14)=(u32)n; return (s32)R32(0xFFFFFF14); }
static volatile u32 ticks; extern u8 bss_[],bss_end[];
/* ---- what belongs to the SAME RUN CHECK, as in the PlayStation version ---- */
static u32 rs; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>16; }
static s32 gs[24],gv[24]; static int shake; static int step,now;
static const u32 FURC[7]={0x4D9BE1,0xB4A1A8,0xF7FFFF,0x6D5C70,0x6BA8FD,0x9CBBCC,0xA08699};
#define GOLD 0x40D0FF
#define BONE 0xC8E4F0
#define ROSE 0x8C70E0
#define GREY 0x605860
#define PINKT 0x463870
#define V80(f) ((int)((f)*80))
#include "32x.h"
#include "draw.h"
#define cd_ok 1
static void hit(int v,int s,int p,int vol) { (void)v; (void)s; (void)p; (void)vol; } /* the farts are in the music */
#define OTN 2048
#define T(i)
#include "scenes.h"

/* ---- the clock and the music: the music lies in the cartridge as pulse widths, the DMA unit gives them to the 32X's sound, one for every sample it asks for ---- */
void __attribute__((interrupt_handler)) picture(void) { R16(SYS+0x16)=0; ticks++; }
static void sound_on(void) { R16(SYS+0x30)=0x185; R16(SYS+0x32)=PWMCYC; for (int i=0;i<3;i++) R16(SYS+0x38)=PWMCYC/2; R32(0xFFFFFFB0)=1; }
static void play(int tenths) { u32 from=(u32)tenths*(RATE/10); (void)R32(0xFFFFFF9C); R32(0xFFFFFF9C)=0; if (from>=SAMPLES-8) return; R32(0xFFFFFF90)=(u32)music+from*2; R32(0xFFFFFF94)=0x20004038; R32(0xFFFFFF98)=SAMPLES-from; R32(0xFFFFFF9C)=0x14E1; }

/* ---- the screen: two pictures, one is shown while the other is drawn ---- */
static int back_; static u32 job_,done_job; static const Cel* job_list; static int border=112;
static int pal_now=-1,pal_want;
static void use_palette(int k) { if (k==pal_now) return; const u16* p=(const u16*)scene_pals+k*256; map8=scene_maps+k*32768;
	for (int i=0;i<256;i++) pal15[i]=p[i];
	for (int i=0;i<256;i++) { u32 c=p[i]; darker8[i]=map8[c>>1&0x3DEF]; quarter8[i]=map8[c-(c>>2&0x1CE7)]; }
	pals_clear(); pal_now=k; }
static void cram(void) { while (!(R16(VID+0xA)&0x2000)); for (int i=0;i<256;i++) { u32 c=pal15[i]; R16(0x20004200+i*2)=(c>>10&31)|(c&0x3E0)|(c&31)<<10; } }
static void screens(void) { R16(VID)=0; for (int b=0;b<2;b++) { while (!(R16(VID+0xA)&0x8000)); R16(VID+0xA)=b; while ((R16(VID+0xA)&1)!=b); volatile u16* f=(volatile u16*)0x24000000; for (int i=0;i<256;i++) f[i]=0x100+(i<224?i:223)*160; for (int i=0;i<320*224/2;i++) f[256+i]=0x0101; } back_=0; }
void slave(void) { *(volatile u8*)0xFFFFFE92=0x11; u32 is=0; for (;;) { u32 j; while ((j=FAR(job_))==is) for (int i=0;i<64;i++) __asm__ volatile("nop"); is=j; forget(); draw_list(job_list,FAR(border),224>>FAR(half),over_); FAR(done_job)=is; } }
static int lines_of[2]={-1,-1};
static void lines(int h) { if (lines_of[back_]==h) return; volatile u16* f=(volatile u16*)0x24000000; for (int i=0;i<256;i++) f[i]=0x100+((i<224?i:223)>>h)*160; lines_of[back_]=h; }
static void draw(const Cel* l) { lines(half); FAR(job_list)=l; u32 j=FAR(job_)+1; FAR(job_)=j; 
 draw_list(l,0,border,over_);
 { int late=0; while (FAR(done_job)!=j) late=1; int most=224>>half,b=border+(late?5:-5); FAR(border)=b<most/6?most/6:b>most-most/6?most-most/6:b; }
 }
/* the picture that was drawn last is put up, not before `at`; then the next one is drawn, if there is one */
static int drawing; static u32 shown_at; static int drawn_pal,shown_pal=-1;
static void flip(u32 at,const Cel* next) { if (drawing) { while ((s32)(ticks-at)<0); R16(VID+0xA)=back_; if (drawn_pal!=shown_pal) { cram(); shown_pal=drawn_pal; } while ((R16(VID+0xA)&1)!=back_); shown_at=ticks; back_^=1; }
	drawing=next!=0; if (next) { drawn_pal=pal_now; draw(next); } }
/* ---- the run ---- */
#define STEPS 600
#define SLOT 630
#define INTRO 240
#ifndef PACE0
#define PACE0 11
#endif
#ifndef PACE1
#define PACE1 10
#endif
#ifndef PACE2
#define PACE2 11
#endif
#ifndef PACE3
#define PACE3 13
#endif
static const u8 PACE[4]={PACE0,PACE1,PACE2,PACE3};
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static int fps[4],low[4]; static u32 ch,ck,total;
#ifndef HALF
#define HALF 1
#endif
static Cel* picture_(int k) { half=HALF; use_palette(k+1); list_begin(); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); dyn_flush(); return list_end(); }
static void scene(int k,u32 from) { use_palette(k+1); int pace=PACE[k],n=0,done_=0,drawn=0,worst=999; u32 t0=0,win=0;
	memset(bits,0,sizeof bits); memset(gs,0,sizeof gs); memset(gv,0,sizeof gv); shake=0; rs=k*7919+1; step=now=0; fine_=k>1; cx=cy=cz=0;
	for (int pic=0;pic*pace<STEPS;pic++) { int target=pic*pace;
		while (done_<=target) { step=now=done_; logic(k); done_++; } step=now=target;
		Cel* l=picture_(k);
		flip(from+(u32)target-pace,l);
		if (pic==1) { t0=shown_at; win=shown_at; if ((s32)(shown_at-from)>2) play(40+k*105+(int)((shown_at-from)/6)); } if (pic>1) { n++; if (shown_at-win>=60) { int f=(int)((u32)n*600u/(shown_at-win)); if (f<worst) worst=f; win=shown_at; n=0; } } drawn++; }
	while (done_<STEPS) { step=now=done_; logic(k); done_++; }
	flip(from+(u32)((drawn-1)*pace),0); u32 took=shown_at-t0+pace; fps[k]=(int)(((u32)drawn*5994u+took*5)/(took*10)); low[k]=worst>fps[k]?(fps[k]+5)/10:(worst+5)/10;
	for (int i=0;i<24;i++) { ch=(ch<<1|ch>>31)^gs[i]; ck=(ck<<1|ck>>31)+gv[i]+ch; } for (int i=0;i<96;i++) { ch+=bits[i].x*31+bits[i].y; ck^=(ch<<3)+bits[i].z; } ck+=rs; }
static Cel* title_picture(int t) { half=0; use_palette(0); step=now=t; list_begin(); fine_=0; title(); dyn_flush(); return list_end(); }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(int x,int y,u32 c,const char* t) { int n=0; while (t[n]) n++; words(x-n*7,y,7,c,t,0); }
static u32 v_;
static Cel* result_picture(int t) { static char b[16]; half=0; use_palette(5); step=now=t; list_begin(); fine_=1; mouth(); dyn_flush(); fg_box(55,33,210,178,0x8C70E0); fg_box(55,35,210,174,0x1A0A12); /* the mouth is in the finer world of the last two scenes */
	words(160,40,8,GOLD,"YOU HAVE BEEN MEASURED",1); words(68,56,7,GREY,"SCENE",0); right(196,56,GREY,"GAME FPS"); right(254,56,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=68+i*11; words(68,y,7,BONE,NAME[i],0); right(196,y,GOLD,num(b+16,fps[i],1)); right(254,y,BONE,num(b+16,low[i],0)); }
	words(160,116,8,GOLD,"THAT IS ALL OF YOU.",1); words(68,136,7,GREY,"FULL SPEED",0); right(182,136,BONE,num(b+16,(int)((total*10+30)/60),1)); words(188,136,7,GREY,"SECONDS",0); words(68,148,7,GREY,"YOUR SPEED",0); right(182,148,GOLD,num(b+16,(int)((total*100+30)/60),0)); words(188,148,7,GOLD,"/ SECONDS",0);
	words(68,166,7,GREY,"SAME RUN CHECK",0); for (int i=0;i<8;i++) { int q=v_>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; words(186,166,7,BONE,b,0); words(160,184,7,GREY,"PURMARK EMULATION BENCHMARKS",1); words(160,196,7,GREY,CONSOLE ", VERSION " VERSION,1);

	return list_end(); }

int main(void) { *(volatile u8*)0xFFFFFE92=0x11; *(volatile u16*)0xFFFFFE80=0xA53F; for (u32* p=(u32*)bss_;p<(u32*)bss_end;) *p++=0; FAR(job_)=0; FAR(done_job)=0;
	__asm__ volatile("ldc %0,sr"::"r"(0xA0)); R16(SYS)=0x8008; for (int i=1;i<1021;i++) over_[i]=i<2?65535:65536/i;
	screens(); sound_on();
	Cel* l=title_picture(0); flip(ticks,l); R16(VID)=0x81; flip(ticks,0); /* the title page is there while the scenes are made ready */
	land_in(); teeth_in(); room_in(); stage_in();
	if (PART>=0) for (;;) { ch=ck=0; scene(PART,ticks+4); }
	while (ticks<120); l=title_picture(0); u32 zero=ticks+2; flip(zero,l); l=title_picture(4); flip(zero,l); play(0); zero=shown_at;
	for (int t=8;t<INTRO;t+=4) { l=title_picture(t); flip(zero+t-4,l); }
	flip(zero+INTRO-4,0);
	u32 from=zero+INTRO; ch=ck=0; for (int k=0;k<4;k++) { if ((s32)(ticks-from)>2) { from=ticks+1; play(40+k*105); } scene(k,from); from+=SLOT; }
	total=ticks-zero-INTRO<(u32)4*SLOT?4*SLOT:ticks-zero-INTRO; while ((s32)(ticks-from)<0); total=ticks-zero-INTRO;
	v_=ch^(ck<<7|ck>>25);
	/* the number and the rates go to the Mega Drive's side, which writes them where a tool can find them */
	{ u16 m[8]; m[0]=v_>>16; m[1]=v_; for (int i=0;i<4;i++) m[2+i]=fps[i]; m[6]=low[0]<<8|low[1]; m[7]=low[2]<<8|low[3]; for (int i=0;i<8;i++) R16(SYS+0x20+i*2)=m[i]; }
	u32 over=ticks; int last=-1; for (;;) { int t=(int)(ticks-over); if (t>200) t=200; if (t==last) continue; l=result_picture(t); flip(ticks,l); last=t; if (t==200) break; }
	flip(ticks,0); for (;;); }
