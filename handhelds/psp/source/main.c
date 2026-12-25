/* PurMark Emulation Benchmarks: PSP, version 4. YOU ARE BEING MEASURED. The Dreamcast version's four scenes of 600 steps, one picture a step, 60 a second wanted: FLIGHT, RACE, CROWD, BATTLE.
   Every run is the same: nothing in the game looks at the time, except the pace. The program plays by itself and shows its numbers at the end.
   scenes.h is the Dreamcast version's own file, gx.h draws it with the PSP's graphics unit, load.h says how heavy it is. No library from anybody else is used. */
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8; typedef signed char s8; typedef short s16; typedef int s32;
#include "font.h"
#include "psp.h"
#include "load.h"
#include "gx.h"
#include "models_psp.h"
#include "scenes.h"

/* ---- the music: "RIFFAGE", guitar and drums by go-on-git-boy, one piece for every scene, left and right on two voices of the system's sound library ---- */
static u8 sascore[4096] A64; static s16 out[2][256*2] A64; static volatile int wanted=-1,asked;
static void play(int piece) { wanted=piece; asked++; }
static int sound(u32 a,void* b) { static const u32 at[5][4]={{MUSIC0L,MUSIC0R,MUSIC0L_LEN},{MUSIC1L,MUSIC1R,MUSIC1L_LEN},{MUSIC2L,MUSIC2R,MUSIC2L_LEN},{MUSIC3L,MUSIC3R,MUSIC3L_LEN},{MUSIC4L,MUSIC4R,MUSIC4L_LEN}}; int ch=sceAudioChReserve(-1,256,0),had=0,pair=0; sasInit(sascore,256,32,0,44100);
	for (u32 t=0;;t++) { if (asked!=had) { had=asked; int p=wanted; for (int k=0;k<2;k++) { sasVolume(sascore,pair+k,0,0,0,0); sasOff(sascore,pair+k); } pair^=2; if (p>=0) for (int k=0;k<2;k++) { int v=pair+k; sasVoice(sascore,v,(void*)(data+at[p][k]),at[p][2],0); sasPitch(sascore,v,2972); sasEnv(sascore,v,0x000F,0x1FC0); sasVolume(sascore,v,k?0:LOUD,k?LOUD:0,0,0); sasOn(sascore,v); } }
		sasCore(sascore,out[t&1]); sceAudioOutputBlocking(ch,0x8000,out[t&1]); } return 0; }

/* ---- the real time, seen from inside: a small file is written and its date read. An emulator writes it to the card of the machine it runs on, so the date goes on at its own pace when the emulator is slow. Dates go in steps of 2 seconds ---- */
#define PLACE "ms0:/PSP/SAVEDATA/BNCH00001"
static volatile int now_=-1; static volatile u32 nowv;
static int clock_(u32 a,void* b) { static u8 st[128] A64; for (u32 n=0;;n++) { int f=sceIoOpen(PLACE "/CLOCK.BIN",0x602,0777); if (f>=0) { sceIoWrite(f,&n,4); sceIoClose(f); if (sceIoGetstat(PLACE "/CLOCK.BIN",st)>=0&&*(u16*)(st+48)>1980) { int s=*(u16*)(st+56)*60+*(u16*)(st+58); nowv=sceDisplayGetVcount(); now_=s; } } sceKernelDelayThread(90000); } return 0; }

/* What a scene took. The score: 1000 times the geometric mean, over the scenes, of real pictures a second divided by the 60 the scenes are made for. 1000 is full speed. Keep this formula. */
#define STEPS 600 /* steps of the game a scene, one for every picture */
#define SLOT 630 /* time of a scene at full speed, in display pictures */
#define INTRO 240
#define WANTED 60
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4];
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept A64; static u32 lastscore;
/* for measuring from outside: scene, step, last times, then (since step 60) display pictures, steps, sums and worst of the processor time and of the time with the graphics unit, draws, sizes */
volatile struct { char mark[8]; u32 v[15]; } stat A64={"HARDSTAT"};
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static u32 keptsum(void) { return mixin(2166136261u,&kept,sizeof kept-4); }
static void load(void) { int f=sceIoOpen(PLACE "/RESULTS.BIN",1,0); if (f>=0) { sceIoRead(f,&kept,sizeof kept); sceIoClose(f); } if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=keptsum()) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)res[i].pics/res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=keptsum(); int f=sceIoOpen(PLACE "/RESULTS.BIN",0x602,0777); if (f>=0) { sceIoWrite(f,&kept,sizeof kept); sceIoClose(f); } }

/* ---- pages ---- */
#define GREY 0xffb0a8b8
#define BONE_ 0xffc8e4f0
#define GOLD_ 0xff40d0ff
#define ROSE 0xff8c70e0
static void letters(void) { mode(5,0); C(0x21,1); C(0xDF,0x32); bind(TX_FONT); }
static void sharp(int on) { C(0xC6,on?0:0x101); }
static void middle(float y,float s,u32 c,const char* t) { int n=0; while (t[n]) n++; text(240-n*3.5f*s+1,y+1,s,0xa0000000,t); text(240-n*3.5f*s,y,s,c,t); }
static void sheet_(float x,float y,float w,float h,u32 c) { mode(5,0); C(0x21,1); C(0xDF,0x32); bind(0); plate(x,y,w,h,0,0,0,0,c,c); }
/* every picture: a clean start for the graphics unit */
static void setup(u32 fb) { how=0; bound=0; space=0; scaled=1; lightset=0; qend=0; fogged=2u<<22; nshadow=0; npoly=0; C(0x9E,0x110000); C(0x9F,512); C(0xD6,0); C(0xD7,65535); C(0x9C,fb); C(0x9D,512); C(0xD2,3); C(0xD4,0); C(0xD5,271<<10|479); C(0x15,0); C(0x16,271<<10|479); F(0x42,240.f); F(0x43,-136.f); F(0x44,32767.f); F(0x45,2048.f); F(0x46,2048.f); F(0x47,32767.f); C(0x4C,(2048-240)<<4); C(0x4D,(2048-136)<<4);
	C(0x1C,1); C(0x1D,0); C(0x50,1); C(0x22,0); C(0xE8,0); C(0xE9,0); C(0xE0,0); C(0xE1,0xffffff); C(0xDD,2<<16); C(0x18,1); C(0x19,0); C(0x1A,0); C(0x1B,0); C(0x5E,0); C(0x5F,0); C(0x5D,0); C(0x53,0); C(0x54,0); C(0x55,0xffffff); C(0x56,0xffffff); C(0x57,0); C(0x58,255); C(0xC8,0); C(0xC9,0x100); C(0xC0,0); F(0x48,32); F(0x49,32); F(0x4A,0); F(0x4B,0); C(0x1E,0); C(0x36,0); C(0x28,0);
	C(0xD3,0x701); VF* v=take(2*sizeof(VF)); v[0]=(VF){0,0,0,0,0,65535}; v[1]=(VF){0,0,0,480,272,65535}; draw(SPR,TF|COL|PF|THR,2,0,v); C(0xD3,0); }
static APART void show(int part) { float T=(int)step/60.f; ambient=24; step_=step; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); if (nshadow) shadows(); glass(part,T); sheet_(396,14,68,6,0xc0100814); sheet_(397,15,(int)step*66/600.f,4,GOLD_); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; for (int pass=0;pass<2;pass++) for (int i=0;i<7;i++) for (int fat=0;fat<2;fat++) { int g=t[i]-32; if (fat&&(g<16||t[i]=='P'||t[i]=='u'||t[i]=='r')) continue; int u=(g&7)*8+(g>>6)*64,v=(g>>3&7)*16; plate(x+i*7*s+fat*s*.8f+(pass?0:2),y+(pass?0:2),7*s,12*s,u,v,u+7,v+12,pass?0xff50d8ff:0xc0000000,pass?0xff186aff:0xc0000000); }
	mode(5,0); C(0x21,0); bind(0); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xff8c70e0:0xff48c8ff; VF* o=take(3*sizeof(VF)); o[0]=(VF){0,0,c,a,Y,0}; o[1]=(VF){0,0,c,a+w*(k?.75f:.25f),Y-h,0}; o[2]=(VF){0,0,c,a+w,Y,0}; draw(TRI,TF|COL|PF|THR,3,0,o); } }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,0,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,TX_SKIN(0),5,0); at(&q); solid(TX_SKIN(7),5,5,0);
	{ RP* o=take(66*sizeof(RP)); for (int i=0;i<33;i++) { float w=.5f+i/64.f,x=fcos(w)*1.2f,z=fsin(w)*1.12f,y=.58f+fcos(w)*.05f; for (int k=0;k<2;k++) o[k*33+i]=(RP){cell(GOLD,.5f,k),grey(.5f-fsin(w)*.5f),x,y+(k?-.09f:.09f),z}; } mesh(33,2,o); o=squares(CLAY,sizeof(RP),64); for (int i=0;i<64;i++) { float w=.503f+i/128.f,y=.67f+fcos(w)*.05f,h=i&7?i&3?.05f:.08f:.13f; for (int k=0;k<4;k++) { float e=w+(k>>1)*.0016f; *o++=(RP){cell(MOUTH,.5f,.5f),-1,fcos(e)*1.21f,y-(k&1)*h,fsin(e)*1.13f}; } } }
	letters(); logo(240-24.5f*3.2f,6,3.2f); letters(); middle(45,1,BONE_,"EMULATION BENCHMARKS"); middle(230,1.5f,BONE_,"PSP"); middle(250,1,ROSE,"YOU ARE BEING MEASURED"); sharp(1);
	char s[16]; text(12,254,1,GREY,VERSION_TEXT); if (kept.runs) { text(400,240,1,GREY,"LAST"); num(s,kept.score,5); text(434,240,1,GREY,s); text(400,254,1,GREY,"BEST"); num(s,kept.best,5); text(434,254,1,GREY,s); } }
static void tenth(char* s,u32 v) { num(s,v/10,4); s[4]='.'; s[5]='0'+v%10; s[6]=0; }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { float a=(i-20)*.0305f+.25f,b=(j-6)*.034f,r=10.f+hash(i,j)*.3f; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { return grey(.45f+.02f*j-.012f*fabsf_(i-20)); }
static APART void results(u32 t) { float T=(int)t/60.f,shut=T<3?T/3:1; char s[40]; ambient=30; zoom=416; LX=0; LY=.3f; LZ=-.9f; lights(.24f,.08f,.14f,1,.82f,.72f); view(0,.6f,-8,0,.01f,0); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,0,0,0,0,0,0xffffe0a0,0xffffe0a0);
	ground_of(40,13,bowl,bowlc,.25f,.25f,TX_TONGUE); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=-2;i<16;i++) { float a=(i-6.5f)/14*.398f; Pose p=placed(fsin(a)*8.2f,k*(2.35f+1.6f*(1-shut)+.22f*fcos(a*2))+.2f,fcos(a)*8-.5f,a,1); p.m[5]=k; model(w[i&3],&p,TX_SKIN(7),5,0); } { Pose p=placed(0,-7.6f+fsin(T*.2f)*.15f,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,.6f,0),v3(0,-.5f,7),4.8f,5.6f,3,.6f,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	sheet_(76,24,328,224,ROSE); sheet_(76,26,328,220,0xff120a1a); letters(); middle(32,1.4f,GOLD_,"YOU HAVE BEEN MEASURED"); sharp(1); text(94,56,1,GREY,"SCENE"); text(158,56,1,GREY,"REAL FPS LOWEST SPEED GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; float y=70+i*14; text(94,y,1,BONE_,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(166,y,1,GOLD_,s); num(s,q->low,4); text(228,y,1,BONE_,s); num(s,(q->sticks*1000/q->secs+300)/600,4); s[4]='%'; s[5]=0; text(270,y,1,BONE_,s); } else text(180,y,1,BONE_,"--"); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(322,y,1,BONE_,s); }
	int n=kept.score; if (n) { num(s,n,4); memcpy(s+4," OF 1000",9); middle(130,2,GOLD_,n>999?s:s+1); if (n>=1000) memcpy(s,"NOBODY IS LEFT TO FORGIVE YOU.",31); else { memcpy(s,"THE OTHER ",10); int d=1000-n,k=d>99?3:d>9?2:1; num(s+10,d,k); memcpy(s+10+k," FORGIVE YOU.",14); } middle(157,1,ROSE,s); } else { middle(134,1.5f,GOLD_,"THAT IS ALL OF YOU."); middle(157,1,GREY,"NO CLOCK"); }
	text(94,178,1,GREY,"LAST TIME"); num(s,lastscore,5); text(200,178,1,BONE_,lastscore?s:"   --"); text(94,192,1,GREY,"BEST SCORE"); num(s,kept.best,5); text(200,192,1,BONE_,kept.best?s:"   --");
	text(94,210,1,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[kept.check>>(28-i*4)&15]; s[8]=0; text(214,210,1,BONE_,s); text(94,228,1,GREY,"PurMark Emulation Benchmarks: PSP, " VERSION_TEXT); }

/* ---- the game ---- */
static int late; /* the console fell behind: the music waits for the next scene in silence */
static void begin(int part) { step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f); play(part+1); late=0; }
static void tally(void) { static u32 last; u32 v=sceDisplayGetVcount(); if (step>60&&step<590) { stat.v[4]+=v-last; stat.v[5]++; stat.v[6]+=stat.v[2]; stat.v[7]+=stat.v[3]; if (stat.v[2]>stat.v[8]) stat.v[8]=stat.v[2]; if (stat.v[3]>stat.v[9]) stat.v[9]=stat.v[3]; } last=v; u32 l=gl-list[page_],p=pp-pool[page_]; if (l>stat.v[11]) stat.v[11]=l; if (p>stat.v[12]) stat.v[12]=p; if (calls>stat.v[10]) stat.v[10]=calls; if (npoly>stat.v[13]) stat.v[13]=npoly; }
static int run(u32 a,void* b) { u8* vram=sceGeEdramGetAddr(); pictures(); clay_start(); { static const Part* const s[]={head_open,head_open2,back0,back1,back2,kitten0,kitten1,kitten2,kitten3,kitten4,kitten5,kitten6}; for (int i=0;i<12;i++) soften(s[i]); static const Part* const c[]={car0,car1,car2,far0,far1,far2}; for (int i=0;i<6;i++) for (int k=0;k<6;k++) soften(c[i]+k); } sceIoMkdir("ms0:/PSP",0777); sceIoMkdir("ms0:/PSP/SAVEDATA",0777); sceIoMkdir(PLACE,0777); load();
	sceDisplaySetMode(0,480,272); int th=sceKernelCreateThread("sound",sound,0x12,0x4000,0x80000000,0); sceKernelStartThread(th,0,0); th=sceKernelCreateThread("clock",clock_,0x18,0x4000,0x80000000,0); sceKernelStartThread(th,0,0); if (PART<0) play(0);
	int part=PART<0?0:PART,cur=-1,done=0,sec=-1,e0=0; u32 zero=sceDisplayGetVcount(),start=0,ep=0,et=0,over=0;
	for (;;) { u32 v=sceDisplayGetVcount(),t0=sceKernelGetSystemTimeLow(); int first=PART<0&&cur<0&&v-zero<INTRO;
		if (!done&&!first&&(cur<0||(step>=STEPS&&(PART>=0||v-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; play(-1); finish(); over=v; } if (!done) { cur=part; begin(part); sec=-2; start=sceDisplayGetVcount(); } }
		if (PART<0&&!first&&!done&&!late&&step<STEPS&&v-start>=SLOT) { late=1; play(-1); }
		int move=!first&&!done&&step<STEPS; if (move) { logic(part); if (part==BATTLE) fire(step&1); } gl=list[page_]; pp=pool[page_]; calls=0; setup(page_?PAGE:0);
		if (first) intro(v-zero); else if (done) results(v-over); else show(part); C(0x0F,0); C(0x0C,0);
		sceKernelDcacheWritebackAll(); /* the graphics unit still draws the picture before this one, as in most games */ stat.v[2]=sceKernelGetSystemTimeLow()-t0; sceGeDrawSync(0); stat.v[3]=sceKernelGetSystemTimeLow()-t0; tally(); sceDisplayWaitVblankStart(); sceDisplaySetFrameBuf(vram+(page_?0:PAGE),512,3,0); sceGeListEnQueue(list[page_],0,-1,0); page_^=1; stat.v[0]=part; stat.v[1]=step;
		if (move) { step++; Result* q=&res[part]; int c=now_; u32 cv=nowv; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+3600)%3600; sec=c; if (e0) { u32 n=step-ep; q->pics+=n; q->secs+=d; q->sticks+=cv-et; if (n/d<q->low) q->low=n/d; } e0=1; ep=step; et=cv; }
			if (step==STEPS) { q->ticks=sceDisplayGetVcount()-start; q->check=mixin(2166136261u,&g,sizeof g); if (!q->pics) q->secs=0; if (q->low==999) q->low=0; } } }
	return 0; }
int _start(u32 a,void* b) { scePowerSetClockFrequency(333,333,166); int th=sceKernelCreateThread("main",run,0x20,0x40000,0x80004000,0); sceKernelStartThread(th,0,0); sceKernelSleepThread(); return 0; }
