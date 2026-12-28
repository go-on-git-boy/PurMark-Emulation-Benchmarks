/* PurMark Emulation Benchmarks: Atari Jaguar, version 3. The Dreamcast version on this console: the same scenes, figures, camera, colors, order, timing and music,
   600 steps of the game a scene. The game's rules run every step; a picture is drawn every PACE steps, always the same ones, so every run does the same work.
   scenes.h is the PlayStation version's (the Dreamcast staging in whole numbers), jag.h is how the Jaguar draws it, gpu.s and dsp.s are the programs of its two other processors.
   -DPART=0 to 3 repeats one scene without an end, for measuring. */
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned long u32; typedef long s32; typedef volatile u32 vu32; typedef volatile u16 vu16;
typedef __SIZE_TYPE__ size_t;
void* memcpy(void*,const void*,size_t); void* memset(void*,int,size_t); int memcmp(const void*,const void*,size_t);
#include "data.h"
#include "gpu.h"
#include "dsp.h"
#include "load.h"
#ifndef PART
#define PART -1
#endif
#define VERSION "3"
#define CONSOLE "JAGUAR"
#define IL(a) (*(vu32*)(a))
#define IW(a) (*(vu16*)(a))
#define BLIT(o) IL(0xF02200+(o))
extern const u16 sky_img[],logo_img[]; extern const u8 music[],music_end[];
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
#include "jag.h"
#define cd_ok 1
 static void hit(int v,int s,int p,int vol) { (void)v; (void)s; (void)p; (void)vol; } /* the farts are in the music track */
static int pitch_(int n) { return n; }
#define OTN 1640
#define T(i)
#include "scenes.h"

/* ---- the game's rules run on the sound processor (dsp.s does the sums of logic(), step for step); here its state is asked for and fetched ---- */
static void rules_reset(void) { for (int i=0;i<48;i++) IL(dsp_code_X_GS+i*4)=0; for (int i=0;i<96*7;i++) IL(dsp_code_X_BITS+i*4)=0; IL(dsp_code_X_SHAKE)=0; }
static void rules_go(int part,int first,int n) { IL(dsp_code_X_PART)=part; IL(dsp_code_X_STEP)=first; IL(dsp_code_X_N)=n; IL(dsp_code_X_RS)=rs; IL(dsp_code_X_CMD)=1; }
static void rules_get(void) { while (IL(dsp_code_X_CMD)); rs=IL(dsp_code_X_RS); shake=IL(dsp_code_X_SHAKE);
	const vu32* g=(const vu32*)dsp_code_X_GS; for (int i=0;i<24;i++) { gs[i]=g[i]; gv[i]=g[24+i]; }
	const vu32* r=(const vu32*)dsp_code_X_BITS; for (int i=0;i<96;i++,r+=7) { Bit* p=&bits[i]; if ((p->life=r[6])>0) { p->x=r[0]; p->y=r[1]; p->z=r[2]; } } } /* the speeds stay on the sound processor: nothing here looks at them */
/* the SAME RUN CHECK also looks at where the dead sparks were */
static void rules_all(void) { const vu32* r=(const vu32*)dsp_code_X_BITS; for (int i=0;i<96;i++,r+=7) { Bit* p=&bits[i]; p->x=r[0]; p->y=r[1]; p->z=r[2]; } }

/* ---- the picture: one object over the whole screen; the interrupt writes its list again every picture ---- */
#define FB0 0x100000
#define FB1 0x14B000
static u32 ol[2][16] __attribute__((aligned(32))),live[16] __attribute__((aligned(32))); static int vtop; static volatile int olshow;
static void build_ol(int n,u32 d) { u32* op=ol[n]; u32 base=(u32)live; u32 stop=base+12*4;
	/* above and below the picture: straight to the end */
	op[0]=stop>>11; op[1]=(stop<<21)|(2u<<14)|((u32)(vtop+479)<<3)|3; op+=2; op[0]=stop>>11; op[1]=(stop<<21)|(1u<<14)|((u32)vtop<<3)|3; op+=2;
	u32 next=base+8*4; op[0]=((d&0xfffff8)<<8)|next>>11; op[1]=(next<<21)|(240ul<<14)|((u32)vtop<<3); op+=2; op[0]=80>>4; op[1]=(u32)80<<28|(u32)160<<18|2ul<<15|4ul<<12; op+=2;
	op[0]=0; op[1]=4; op+=2; op[0]=0; op[1]=4; op+=2; op[0]=0; op[1]=4; op+=2; op[0]=0; op[1]=4; }
/* a new picture comes on the screen in the interrupt, not before its time, and the graphics processor starts the next one at once: the 68000 never waits for the screen */
static volatile int pend; static int p_flip; static u32 p_at; static u32* p_list; static volatile u32 done,shown_at;
static void start(u32* list) { done++; *(vu32*)gpu_code_X_LIST=(u32)list; }
void tick(void) { if (pend&&(s32)(ticks+1-p_at)>=0) { if (p_flip) { olshow^=1; shown_at=ticks+1; } if (p_list) start(p_list); pend=0; } const u32* s=ol[olshow]; for (int i=0;i<16;i++) live[i]=s[i]; ticks++; }

/* ---- the graphics processor and the blitter ---- */
static void gpu_wait(void) { while (IL(gpu_code_X_DONE)!=done); }
static void bwait(void) { while (!(IL(0xF02238)&1)); }
/* pairs for job 5: register, value */
static u32* pp; static void pair(int reg,u32 v) { *pp++=reg; *pp++=v; }
static void rect(int x,int y,int w,int h,u16 c) { pair(0x04,0x00014261); pair(0x0C,(u32)y<<16|x); pair(0x10,1ul<<16|(u16)-w); pair(0x68,(u32)c<<16|c); pair(0x6C,(u32)c<<16|c); pair(0x3C,(u32)h<<16|w); pair(0x38,0x00010220); }
static void wide(int y,int h,u16 c) { pair(0x0C,(u32)y<<16); pair(0x68,(u32)c<<16|c); pair(0x6C,(u32)c<<16|c); pair(0x3C,(u32)h<<16|320); pair(0x38,0x00010220); }
static void head_(void) { pair(0x00,fb); pair(0x04,0x00004261); pair(0x08,0x00F00140); pair(0x0C,0); pair(0x10,1ul<<16|(u16)-320); pair(0x14,0); pair(0x18,0); pair(0x1C,0); pair(0x20,0); pair(0x58,0xFFFEFFFE); pair(0x5C,0xFFFEFFFE); pair(0x70,0); pair(0x74,0); }
static u32* background(u32* ret) { u32* list=alloc_(1100); if (!list) return ret; pp=list; *pp++=5; u32* count=pp++; u32* first=pp; head_();
	wide(0,240,cry(back_.fill));
	if (back_.high) { int n=back_.high>>2; s32 c[3],d[3]; for (int k=0;k<3;k++) { c[k]=(s32)(back_.top>>(k*8)&255)<<8; d[k]=(((s32)(back_.bot>>(k*8)&255)<<8)-c[k])/n; } for (int i=0;i<n;i++) { wide(i*4,4,cry((u32)(c[0]>>8)|(u32)(c[1]>>8)<<8|(u32)(c[2]>>8)<<16)); for (int k=0;k<3;k++) c[k]+=d[k]; } }
	if (back_.sky) { pair(0x04,0x00004261); pair(0x0C,0); pair(0x10,1ul<<16|(u16)-320); pair(0x24,(u32)sky_img+(u32)(back_.sky-1)*256000ul); pair(0x28,0x00004A20); pair(0x30,((back_.at*5)>>2)&~3); pair(0x34,1ul<<16|(u16)-320); pair(0x3C,(u32)back_.low<<16|320); pair(0x38,0x01800601); }
	*count=(pp-first)>>1; *pp++=6; *pp++=(u32)ret; return list; }

/* ---- words and the name, after the graphics processor is done with the picture ---- */
typedef struct { s16 x,y,step; u16 c; char t[40]; } Word;
static void glyph(int x,int y,u16 c,const u8* bits) { bwait(); BLIT(0x00)=fb; BLIT(0x04)=0x00014261; BLIT(0x08)=0x00F00140; BLIT(0x0C)=(u32)y<<16|(x&0xffff); BLIT(0x10)=1ul<<16|(u16)-8; BLIT(0x24)=(u32)bits; BLIT(0x28)=0x00011819&~0x19; BLIT(0x30)=0; BLIT(0x34)=1ul<<16|(u16)-8; BLIT(0x68)=(u32)c<<16|c; BLIT(0x6C)=(u32)c<<16|c; BLIT(0x3C)=12ul<<16|8; BLIT(0x38)=0x04010641; }
static u8 glyphs[64][16] __attribute__((aligned(8)));
static void letters(void) { for (int c=0;c<64;c++) for (int r=0;r<12;r++) glyphs[c][r]=font[c*12+r]; }
static void write_(const Word* w,int n) { for (int i=0;i<n;i++) { const Word* q=w+i; for (int pass=0;pass<2;pass++) { int x=q->x+(pass?0:1),y=q->y+(pass?0:1); for (const char* t=q->t;*t;t++,x+=q->step) { if (*t==' '||x<0||x>312) continue; glyph(x,y,pass?q->c:0x8808,glyphs[(*t-32)&63]); } } } bwait(); }
static void logo_(int X,int Y) { vu16* d=(vu16*)fb; const u16* s=logo_img; for (int y=0;y<LOGO_H;y++,s+=LOGO_W) { u32 row=(u32)(Y+y)*320; for (int x=0;x<LOGO_W;x++) if (s[x]) { u32 i=row+X+x; d[(i&~3ul)*2+(i&3)]=s[x]; } } }

/* ---- one picture: the list is made while the picture before it is drawn ---- */
static Word wsave[2][40]; static int nwsave[2],lsave[2],lysave[2];
static int bar_w,panel_;
static u32* list_begin(void) { ab_^=1; jstart=jp=arena[ab_]; jtop=arena[ab_]+ARENA; dnv=dnf=0; dvr=dv_[ab_]; dfr=df_[ab_]; dvend=dvr+DVS-DN; dfend=dfr+DVS*3-DN*4; fb=ab_?FB1:FB0; njob=ntri=0; memset(&back_,0,sizeof back_); nword=0; logo_x=0; bar_w=-1; panel_=0; popen_=0;
	*jp++=4; *jp++=fb; *jp++=6; *jp++=0; return jp; }
static void list_end(void) { dyn_flush(); prim_end(); u32* ret=jstart+4;
	if ((bar_w>=0||panel_)&&jtop-jp>260) { pp=jp; *pp++=5; u32* count=pp++; u32* first=pp; head_(); if (panel_) { rect(55,33,210,178,cry(0x8C70E0)); rect(55,35,210,174,cry(0x120A1A)); } if (bar_w>=0) { rect(250,13,58,5,cry(0x100814)); if (bar_w) rect(251,14,bar_w,3,cry(GOLD)); } *count=(pp-first)>>1; jp=pp; }
	*jp++=0; jstart[3]=(u32)background(ret);
	memcpy(wsave[ab_],word_,sizeof(Word)*nword); nwsave[ab_]=nword; lsave[ab_]=logo_x?logo_x+1:0; lysave[ab_]=logo_y; }
/* the picture that was drawn last gets its words and is put up for tick at; with next, the list that was made last is drawn after it */
static int drawing; /* 0: none, 1 or 2: which list */
static void settle(void) { while (pend); }
static void flip(u32 at,int next) { settle(); int f=drawing!=0; if (f) { int d=drawing-1; gpu_wait(); u32 keep=fb; fb=d?FB1:FB0; if (lsave[d]) logo_(lsave[d]-1,lysave[d]); if (nwsave[d]) write_(wsave[d],nwsave[d]); bwait(); build_ol(olshow^1,fb); fb=keep; }
	drawing=next?ab_+1:0; if (!f) { if (next) start(arena[ab_]); return; } p_flip=1; p_at=at; p_list=next?arena[ab_]:0; pend=1; }

/* ---- the music ---- */
static void play(int tenths) { IL(dsp_code_X_END)=0; u32 at=(u32)music+((u32)tenths*2187ul&~1ul)*2; IL(dsp_code_X_POS)=at; IL(dsp_code_X_END)=(u32)music_end; }

/* ---- the run ---- */
#define STEPS 600
#define SLOT 630
#define INTRO 240
#ifndef PACE0
#define PACE0 7
#endif
#ifndef PACE1
#define PACE1 6
#endif
#ifndef PACE2
#define PACE2 6
#endif
#ifndef PACE3
#define PACE3 7
#endif
static const u8 PACE[4]={PACE0,PACE1,PACE2,PACE3};
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static int fps[4],low[4]; static u32 ch,ck,total;
static volatile u8 mark_[5+18];
static void scene(int k,u32 from) { int pace=PACE[k],npic=0,n=0,done_=0,drawn=0,worst=999; u32 t0=0,win=0;
	memset(bits,0,sizeof bits); memset(gs,0,sizeof gs); memset(gv,0,sizeof gv); shake=0; rs=k*7919+1; step=now=0; fine_=k>1; cx=cy=cz=0; rules_reset();
	if (k==2) { sun((Sun){{33,18,43},{158,107,102},{0,0,0}}); backs(); } if (k==3) { sun((Sun){{41,20,46},{204,128,107},{0,0,0}}); backs(); }
	rules_go(k,0,1); done_=1; for (int pic=0;pic*pace<STEPS;pic++) { int target=pic*pace; rules_get(); step=now=target; if (target+pace<STEPS) { rules_go(k,done_,target+pace+1-done_); done_=target+pace+1; }
		list_begin(); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); bar_w=(int)(ms(target,56)/STEPS); list_end();
		u32 at=from+(u32)target;
		flip(at-pace,1); if (pic==1) { settle(); t0=shown_at; win=shown_at; if ((s32)(shown_at-from)>2) play(40+k*105+(int)((shown_at-from)/6)); } if (pic>1) { n++; if (shown_at-win>=60) { int f=(int)((u32)(n)*600ul/(shown_at-win)); if (f<worst) worst=f; win=shown_at; n=0; } } npic++; }
	if (done_<STEPS) { rules_go(k,done_,STEPS-done_); rules_get(); done_=STEPS; step=now=STEPS-1; }
	rules_all();
	flip(from+(u32)((npic-1)*pace),0); settle(); u32 took=shown_at-t0+pace; drawn=npic; fps[k]=(int)(((u32)drawn*5994ul+took*5)/(took*10)); low[k]=worst>fps[k]?(fps[k]+5)/10:(worst+5)/10;
	for (int i=0;i<24;i++) { ch=(ch<<1|ch>>31)^gs[i]; ck=(ck<<1|ck>>31)+gv[i]+ch; } for (int i=0;i<96;i++) { ch+=bits[i].x*31+bits[i].y; ck^=(ch<<3)+bits[i].z; } ck+=rs; }
static void title_picture(int t) { step=now=t; list_begin(); fine_=0; title(); list_end(); }
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
static void right(int x,int y,u32 c,const char* t) { int n=0; while (t[n]) n++; words(x-n*7,y,7,c,t,0); }
static u32 v_;
static void result_picture(int t) { char b[16]; step=now=t; list_begin(); fine_=1; mouth(); panel_=1; /* the mouth is in the finer world of the last two scenes */
	words(160,40,8,GOLD,"YOU HAVE BEEN MEASURED",1); words(68,56,7,GREY,"SCENE",0); right(196,56,GREY,"GAME FPS"); right(254,56,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=68+i*11; words(68,y,7,BONE,NAME[i],0); right(196,y,GOLD,num(b+16,fps[i],1)); right(254,y,BONE,num(b+16,low[i],0)); }
	words(160,116,8,GOLD,"THAT IS ALL OF YOU.",1); words(68,136,7,GREY,"FULL SPEED",0); right(182,136,BONE,num(b+16,(int)((total*10+30)/60),1)); words(188,136,7,GREY,"SECONDS",0); words(68,148,7,GREY,"YOUR SPEED",0); right(182,148,GOLD,num(b+16,(int)((total*100+30)/60),0)); words(188,148,7,GOLD,"/ SECONDS",0);
	words(68,166,7,GREY,"SAME RUN CHECK",0); for (int i=0;i<8;i++) { int q=v_>>(28-i*4)&15; b[i]=q<10?'0'+q:'A'+q-10; } b[8]=0; words(186,166,7,BONE,b,0); words(160,184,7,GREY,"PURMARK EMULATION BENCHMARKS",1); words(160,196,7,GREY,CONSOLE ", VERSION " VERSION,1); list_end(); }

int main(void) {
	IL(0xF0210C)=0x00070007; IL(0xF1A10C)=0x00070007; IL(0xF02114)=0; IL(0xF1A114)=0; IW(0xF14000)=0x0100; bwait();
	{ int ntsc=IW(0xF14002)&0x10; int w=ntsc?1409:1381,mid=ntsc?823:843,vm=ntsc?266:322; vtop=vm-240; IW(0xF00038)=mid-w/2+4; IW(0xF0003A)=mid-w/2+4; IW(0xF0003C)=(w/2-1)|0x400; IW(0xF00046)=vtop; IW(0xF00048)=vm+240; IW(0xF0004E)=vm+241; }
	IL(0xF0002A)=0; IW(0xF00058)=0; for (u32 i=0;i<0x25800ul;i++) ((u32*)FB0)[i]=0;
	letters(); build_ol(0,FB0); build_ol(1,FB0); olshow=0; { for (int i=0;i<16;i++) live[i]=ol[0][i]; } { u32 a=(u32)live; IL(0xF00020)=a<<16|a>>16; } IW(0xF00038)=189; IW(0xF0003A)=189; IW(0xF0003C)=0x670; IW(0xF00028)=0x6C1; /* 320 columns in the middle of the TV */
	for (u32 i=0;i<sizeof gpu_code/4;i++) IL(gpu_code_at+i*4)=gpu_code[i]; IL(gpu_code_X_LIST)=0; IL(gpu_code_X_DONE)=0; for (u32 i=0;i<sizeof dsp_code/4;i++) IL(dsp_code_at+i*4)=dsp_code[i]; IL(dsp_code_X_POS)=0; IL(dsp_code_X_END)=0; IL(dsp_code_X_CMD)=0; IL(dsp_code_X_SINT)=(u32)sint; IL(dsp_code_X_PUSH)=(u32)push;
	IL(0xF02110)=gpu_code_at; IL(0xF02114)=1; IL(0xF1A110)=dsp_code_at; IL(0xF1A114)=1; IW(0xF000E0)=0x0101; __asm__ volatile("move.w #0x2000,%sr");
	flame_in(); land_in(); teeth_in(); room_in(); stage_in();
	if (PART>=0) for (;;) { ch=ck=0; scene(PART,ticks+4); }
	u32 zero=ticks+2; title_picture(0); flip(zero,1); title_picture(4); flip(zero,1); settle(); play(0); zero=shown_at;
	for (int t=8;t<INTRO-4;t+=4) { title_picture(t); flip(zero+t-4,1); }
	flip(zero+INTRO-8,0); settle();
	u32 from=zero+INTRO; ch=ck=0; for (int k=0;k<4;k++) { if ((s32)(ticks-from)>2) { from=ticks+1; IL(dsp_code_X_END)=0; play(40+k*105); } scene(k,from); from+=SLOT; }
	total=ticks-zero-INTRO<(u32)4*SLOT?4*SLOT:ticks-zero-INTRO; while ((s32)(ticks-from)<0); total=ticks-zero-INTRO;
	v_=ch^(ck<<7|ck>>25);
	mark_[0]='P'; mark_[1]='M'; mark_[2]='R'; mark_[3]='K'; mark_[4]=1; mark_[5]=9; for (int i=0;i<4;i++) mark_[6+i]=v_>>(24-i*8); for (int i=0;i<4;i++) { mark_[10+i*2]=fps[i]>>8; mark_[11+i*2]=fps[i]; mark_[18+i]=low[i]; }
	u32 over=ticks; int last=-1; for (;;) { int t=(int)(ticks-over); if (t>200) t=200; if (t==last) continue; result_picture(t); flip(ticks,1); last=t; if (t==200) break; }
	flip(ticks,0); for (;;); }
