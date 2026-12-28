/* PurMark Emulation Benchmarks: 3DO, version 2. The Dreamcast version on this console: the same scenes, figures, camera, colors, order, timing and music,
   600 steps of the game a scene. The game's rules run every step; a picture is drawn every PACE steps, always the same ones, so every run does the same work.
   scenes.h is the PlayStation version's (the Dreamcast staging in whole numbers), 3do.h is how the 3DO draws it, fast.s holds its two inner loops.
   -DPART=0 to 3 repeats one scene without an end, for measuring. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned int u32; typedef int s32; typedef volatile u32 vu32; typedef volatile s32 vs32;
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
#define CONSOLE "3DO"
#define R32(a) (*(vu32*)(a))
#define CLIO 0x03400000
static volatile u32 ticks;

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
#include "3do.h"
#define cd_ok 1
static void hit(int v,int s,int p,int vol) { (void)v; (void)s; (void)p; (void)vol; } /* the farts are in the music */
#define OTN 2048
#define T(i)
#include "scenes.h"

/* ---- the clock: 60 times a second ---- */
void tick(void) { R32(CLIO+0x44)=2; ticks++; }
void listen(void);

/* ---- the music: the disc's loader has put it at the top of the memory, 4 bits a sample; it is unpacked into 8 bits, which the sound chip fetches by itself ---- */
#define PCM 0x100000
#define ADPCM ((const u8*)((0x200000-ADPCM_BYTES)&~0xFFF))
void unpack(const u8* from,u8* to,int n,const u32* tables,s32* state);
static int unpacked; static s32 state_[2];
static void unpack_to(int n) { if (n>(SAMPLES&~3)) n=SAMPLES&~3; if (n>unpacked) { unpack(ADPCM+(unpacked>>1),(u8*)PCM+unpacked,n-unpacked,unpack_tab,state_); unpacked=n; } }
static void sound_on(void) { R32(CLIO+0x17FC)=0; R32(CLIO+0x17E8)=0; for (int i=0;i<(int)(sizeof DSP/2);i++) R32(CLIO+0x2000+i*4)=DSP[i]; for (int i=0;i<64;i++) R32(CLIO+0x3400+i*4)=0; R32(CLIO+0x17FC)=1; }
static void play(int tenths) { u32 from=((u32)tenths*2205)&~3u; R32(CLIO+0x300)=1; if (from>=SAMPLES-8) return; R32(MADAM+0x400)=PCM+from; R32(MADAM+0x404)=((SAMPLES-from)&~3u)-4; R32(MADAM+0x408)=0; R32(MADAM+0x40C)=0; /* the addresses of the sound chip's feed are the other chip's */ R32(CLIO+0x304)=1; }

/* ---- the screens: three pictures in the video memory, so that nothing waits for the screen ---- */
#define FRAME(n) (0x200000+(n)*0x25800)
static vu32* vdl[3];
static void screens(void) { vu32* v=(vu32*)0x2F0000; for (int n=0;n<3;n++) vdl[n]=v+n*64; v=vdl[0]; v[0]=0x00004410; v[3]=(u32)vdl[1]; v+=4; for (u32 i=0;i<32;i++) { u32 c=i<<3|i>>2; *v++=i<<24|c<<16|c<<8|c; } *v++=0xE0010101; *v=0xC001002C; v=vdl[1]; v[0]=0x002182F0; v[3]=(u32)vdl[2]; v[4]=0xE0010101; v=vdl[2]; v[0]=0x00000200; v[3]=(u32)vdl[0]; v[4]=0xE0010101; }
static void show(int n) { u32 f=FRAME(n); for (int i=0;i<3;i++) vdl[i][1]=vdl[i][2]=f; }
static void cel_wait(void) { while (R32(MADAM+0x28)&0x10); }
static void cel_start(int n,const Cel* c) { u32 f=FRAME(n); R32(MADAM+0x110)=0x20000000; R32(MADAM+0x130)=0x5050; R32(MADAM+0x134)=239<<16|319; R32(MADAM+0x138)=f; R32(MADAM+0x13C)=f; R32(MADAM+0x5A4)=(u32)c; R32(MADAM+0x100)=0; }
/* the picture that was drawn last is put up, not before `at`; then the cel engine starts on the next one, if there is one */
static int buf,drawing; static u32 shown_at;
static void flip(u32 at,const Cel* next) { if (drawing) { /* the music stays well ahead of the sound chip, and goes further while there is time */ int heard=R32(CLIO+0x304)&1?(int)(R32(MADAM+0x400)-PCM):0; if (heard>0&&heard<SAMPLES) unpack_to((heard+44100)&~3); while (unpacked<(SAMPLES&~3)&&((s32)(ticks-at)<0||(R32(MADAM+0x28)&0x10))) unpack_to(unpacked+512); cel_wait(); while ((s32)(ticks-at)<0); show(buf); shown_at=ticks+1; } drawing=next!=0; if (next) { buf=buf==2?0:buf+1; cel_start(buf,next); } }

/* ---- the run ---- */
#define STEPS 600
#define SLOT 630
#define INTRO 240
#ifndef PACE0
#define PACE0 6
#endif
#ifndef PACE1
#define PACE1 6
#endif
#ifndef PACE2
#define PACE2 4
#endif
#ifndef PACE3
#define PACE3 7
#endif
static const u8 PACE[4]={PACE0,PACE1,PACE2,PACE3};
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static int fps[4],low[4]; static u32 ch,ck,total;
static volatile u32 mark_[6]; /* the block check.py looks for. The memory as a tool sees it has every word's bytes the other way round, so they are put in backwards */
static Cel* picture_(int k) { list_begin(); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); dyn_flush(); return list_end(); }
static void scene(int k,u32 from) { int pace=PACE[k],n=0,done_=0,drawn=0,worst=999; u32 t0=0,win=0;
	memset(bits,0,sizeof bits); memset(gs,0,sizeof gs); memset(gv,0,sizeof gv); shake=0; rs=k*7919+1; step=now=0; fine_=k>1; cx=cy=cz=0;
	for (int pic=0;pic*pace<STEPS;pic++) { int target=pic*pace;
		while (done_<=target) { step=now=done_; logic(k); done_++; } step=now=target;
		Cel* l=picture_(k);
		flip(from+(u32)target-pace,l);
		if (pic==1) { t0=shown_at; win=shown_at; if ((s32)(shown_at-from)>2) play(40+k*105+(int)((shown_at-from)/6)); } if (pic>1) { n++; if (shown_at-win>=60) { int f=(int)((u32)n*600u/(shown_at-win)); if (f<worst) worst=f; win=shown_at; n=0; } } drawn++; }
	while (done_<STEPS) { step=now=done_; logic(k); done_++; }
	flip(from+(u32)((drawn-1)*pace),0); u32 took=shown_at-t0+pace; fps[k]=(int)(((u32)drawn*5994u+took*5)/(took*10)); low[k]=worst>fps[k]?(fps[k]+5)/10:(worst+5)/10;
	for (int i=0;i<24;i++) { ch=(ch<<1|ch>>31)^gs[i]; ck=(ck<<1|ck>>31)+gv[i]+ch; } for (int i=0;i<96;i++) { ch+=bits[i].x*31+bits[i].y; ck^=(ch<<3)+bits[i].z; } ck+=rs; }
static Cel* title_picture(int t) { step=now=t; list_begin(); fine_=0; title(); dyn_flush(); return list_end(); }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(int x,int y,u32 c,const char* t) { int n=0; while (t[n]) n++; words(x-n*7,y,7,c,t,0); }
static u32 v_;
static Cel* result_picture(int t) { static char b[16]; step=now=t; list_begin(); fine_=1; mouth(); dyn_flush(); fg_box(55,33,210,178,0x8C70E0); fg_box(55,35,210,174,0x1A0A12); /* the mouth is in the finer world of the last two scenes */
	words(160,40,8,GOLD,"YOU HAVE BEEN MEASURED",1); words(68,56,7,GREY,"SCENE",0); right(196,56,GREY,"GAME FPS"); right(254,56,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=68+i*11; words(68,y,7,BONE,NAME[i],0); right(196,y,GOLD,num(b+16,fps[i],1)); right(254,y,BONE,num(b+16,low[i],0)); }
	words(160,116,8,GOLD,"THAT IS ALL OF YOU.",1); words(68,136,7,GREY,"FULL SPEED",0); right(182,136,BONE,num(b+16,(int)((total*10+30)/60),1)); words(188,136,7,GREY,"SECONDS",0); words(68,148,7,GREY,"YOUR SPEED",0); right(182,148,GOLD,num(b+16,(int)((total*100+30)/60),0)); words(188,148,7,GOLD,"/ SECONDS",0);
	words(68,166,7,GREY,"SAME RUN CHECK",0); for (int i=0;i<8;i++) { int q=v_>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; words(186,166,7,BONE,b,0); words(160,184,7,GREY,"PURMARK EMULATION BENCHMARKS",1); words(160,196,7,GREY,CONSOLE ", VERSION " VERSION,1);
	return list_end(); }

int main(void) {
	R32(CLIO+0x4C)=0x7FFFFFFF; R32(CLIO+0x6C)=0xFFFFFFFF; R32(CLIO+0x44)=0x7FFFFFFF; R32(CLIO+0x64)=0xFFFFFFFF; R32(CLIO+0x308)=0xFFFFF;
	screens(); memset((void*)FRAME(0),0,3*0x25800); show(0); R32(MADAM+0x580)=(u32)vdl[0]; R32(MADAM+8)=0x6000;
	R32(CLIO+0x0C)=30; R32(CLIO+0x48)=2; listen();
	Cel* l=title_picture(0); flip(ticks,l); flip(ticks,0); /* the title page is there while the music is unpacked and the scenes are made ready */
	unpack_to(22050*6); sound_on();
	land_in(); teeth_in(); room_in(); stage_in();
	if (PART>=0) for (;;) { ch=ck=0; scene(PART,ticks+4); }
	l=title_picture(0); u32 zero=ticks+2; flip(zero,l); l=title_picture(4); flip(zero,l); play(0); zero=shown_at;
	for (int t=8;t<INTRO;t+=4) { l=title_picture(t); flip(zero+t-4,l); }
	flip(zero+INTRO-4,0);
	u32 from=zero+INTRO; ch=ck=0; for (int k=0;k<4;k++) { if ((s32)(ticks-from)>2) { from=ticks+1; play(40+k*105); } scene(k,from); from+=SLOT; }
	total=ticks-zero-INTRO<(u32)4*SLOT?4*SLOT:ticks-zero-INTRO; while ((s32)(ticks-from)<0); total=ticks-zero-INTRO;
	v_=ch^(ck<<7|ck>>25);
	{ u8 m[24]={'P','M','R','K',1,9}; for (int i=0;i<4;i++) m[6+i]=v_>>(24-i*8); for (int i=0;i<4;i++) { m[10+i*2]=fps[i]>>8; m[11+i*2]=fps[i]; m[18+i]=low[i]; } for (int i=1;i<6;i++) mark_[i]=m[i*4]|m[i*4+1]<<8|m[i*4+2]<<16|(u32)m[i*4+3]<<24; mark_[0]=m[0]|m[1]<<8|m[2]<<16|(u32)m[3]<<24; }
	u32 over=ticks; int last=-1; for (;;) { int t=(int)(ticks-over); if (t>200) t=200; if (t==last) continue; l=result_picture(t); flip(ticks,l); last=t; if (t==200) break; }
	flip(ticks,0); for (;;); }
