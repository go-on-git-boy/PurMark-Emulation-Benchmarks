/* PurMark Emulation Benchmarks: Dreamcast, version 3. YOU ARE BEING MEASURED. Four scenes of 600 steps, one picture a step, 60 a second wanted: FLIGHT, RACE, CROWD, BATTLE.
   Every run is the same: nothing in the game looks at the time, except the pace. The program plays by itself and shows its numbers at the end.
   -DBOARD="NAOMI" makes the game for the arcade boards with the same chips: no memory card, so no clock, and nothing is kept.
   Real time comes from the clock of the memory card, which emulators take from the device. */
#ifdef BOARD
#define CONSOLE BOARD
#define FOOT 1.0f /* size of the last line: the longest name has to fit */
#else
#define CONSOLE "DREAMCAST"
#define FOOT 1.1f
#endif
#include "base.h"
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
#include "shapes.h"
#include "colormap.h"
#include "art.h"
#include "models.h"
#include "load.h"
#include "scenes.h"
#include "sound.h"
__asm__(".section .rodata\n.align 5\n.globl track\ntrack: .incbin \"music.adp\"\n.align 5\n.globl track_end\ntrack_end:\n.text\n");
#include "card.h"

/* ---- the game ---- */
#define STEPS 600 /* steps of the game a scene, one for every picture */
#define SLOT 630 /* time of a scene at full speed, in display pictures */
#define INTRO 240
#define WANTED 60 /* pictures a second */
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4]; static u32 total; /* length of the run in display pictures */
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)(int)res[i].pics/(int)res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=mixin(2166136261u,&kept,sizeof kept-4); }
static int late; /* the console fell behind: the music waits for the next scene in silence instead of running ahead */
static void begin(int part) { step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f); ask(); if (PART>=0||late) play(4+part*10.5f); late=0; }

#define GREY 0xffb8a8b0
#define BONE_ 0xfff0e4c8
#define GOLD_ 0xffffd040
#define ROSE 0xffe0708c
static void middle(float y,float s,u32 c,const char* t) { int n=0; while (t[n]) n++; text(320-n*3.5f*s+2,y+2,s,0xa0000000,t); text(320-n*3.5f*s,y,s,c,t); }
static void fontlist(void) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_FONT),4,4,0); }
static APART void show(int part) { float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0;
#ifndef ELAN
	sq=(vu32*)0xE0000000;
#endif
	 step_=step; if (!(step&1)) liveside^=1; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); eol(); MARK(8); if (nshadow) { shadows(); eol(); } MARK(9); glass(part,T); MARK(10);
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(500,26,116,10,80,0,0,0,0,0xc0140810,0xc0140810); quad(502,28,(int)step*112/600.f,6,81,0,0,0,0,GOLD_,GOLD_);
#ifdef COUNT
	fontlist(); { char t[8]; num(t,npts,6); text(240,2,1.5f,0xffffffff,t); num(t,npoly,6); text(340,2,1.5f,0xffffffff,t); }
#endif
	eol(); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; for (int pass=0;pass<2;pass++) { for (int i=0;i<7;i++) for (int fat=0;fat<2;fat++) { int g=t[i]-32; if (fat&&(g<16||t[i]=='P'||t[i]=='u'||t[i]=='r')) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f,X=x+i*7*s+fat*s*.8f+(pass?0:4),Y=y+(pass?0:4); quad(X,Y,7*s,12*s,90+pass,u,v,u+7/128.f,v+12/128.f,pass?0xffffd850:0xc0000000,pass?0xffff6a18:0xc0000000); } }
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xffe0708c:0xffffc848; vtx(a,Y,92+in,0,0,c,0); vtx(a+w*(k?.75f:.25f),Y-h,92+in,0,0,c,0); vtx(a+w,Y,92+in,0,0,c,1); } fontlist(); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; fogged=2u<<22; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,SKIN_T(0),5,0); at(&q); usexf(); solid(SKIN_T(7),5,5,0); { RP a[2][33]; for (int i=0;i<33;i++) { float w=.5f+i/64.f,x=fcos(w)*1.2f,z=fsin(w)*1.12f,y=.58f+fcos(w)*.05f; a[0][i]=moved(x,y+.09f,z); a[1][i]=moved(x,y-.09f,z); for (int k=0;k<2;k++) { a[k][i].uv=cell(GOLD,.5f,k); a[k][i].c=grey(.5f-fsin(w)*.5f); } } band(a[0],a[1],33,1); for (int i=0;i<64;i++) { float w=.503f+i/128.f,x=fcos(w)*1.21f,z=fsin(w)*1.13f,y=.67f+fcos(w)*.05f,h=i&7?i&3?.05f:.08f:.13f,d=.0016f; RP r[4]={moved(x,y,z),moved(x,y-h,z),moved(fcos(w+d)*1.21f,y,fsin(w+d)*1.13f),moved(fcos(w+d)*1.21f,y-h,fsin(w+d)*1.13f)}; for (int k=0;k<4;k++) { r[k].uv=cell(MOUTH,.5f,.5f); r[k].c=0xffffffff; give(r+k,k==3); } } }
	eol(); fontlist(); logo(320-24.5f*5.4f,14,5.4f); middle(78,1.6f,BONE_,"EMULATION BENCHMARKS"); middle(404,2.2f,BONE_,CONSOLE); middle(434,1.6f,ROSE,"YOU ARE BEING MEASURED");
	char s[16]; text(24,452,1.2f,GREY,VERSION_TEXT); if (kept.runs) { text(500,440,1.2f,GREY,"LAST"); num(s,kept.score,5); text(560,440,1.2f,GREY,s); text(500,456,1.2f,GREY,"BEST"); num(s,kept.best,5); text(560,456,1.2f,GREY,s); } eol(); }
static void tenth(char* s,u32 v) { num(s,v/10,4); s[4]='.'; s[5]='0'+v%10; s[6]=0; }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { float a=(i-12)*.0305f+.25f,b=(j-6)*.034f,r=10.f+hash(i,j)*.3f; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { return grey(.45f+.02f*j-.012f*fabsf_(i-12)); }
static APART void results(u32 t) { float T=(int)t/60.f,shut=T<3?T/3:1; char s[40]; fogged=2u<<22; ambient=30; zoom=416; LX=0; LY=.3f; LZ=-.9f; lights(.24f,.08f,.14f,1,.82f,.72f); view(0,.6f,-8,0,.01f,0); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xffffe0a0,0xffffe0a0);
	ground_of(25,13,bowl,bowlc,.25f,.25f,T565(TX_TONGUE)); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=0;i<14;i++) { float a=(i-6.5f)/14*.398f; Pose p=placed(fsin(a)*8.2f,k*(2.35f+1.6f*(1-shut)+.22f*fcos(a*2))+.2f,fcos(a)*8-.5f,a,1); p.m[5]=k; model(w[i&3],&p,SKIN_T(7),5,0); } { Pose p=placed(0,-7.6f+fsin(T*.2f)*.15f,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,.6f,0),v3(0,-.5f,7),4.8f,5.6f,3,.6f,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	eol(); hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(110,66,420,346,70,0,0,0,0,ROSE,ROSE); quad(110,69,420,340,71,0,0,0,0,0xff1a0a12,0xff1a0a12); fontlist(); middle(80,1.9f,GOLD_,"YOU HAVE BEEN MEASURED"); text(136,116,1.2f,GREY,"SCENE"); 
#ifdef BOARD
	text(280,116,1.2f,GREY,"GAME FPS   LOWEST"); for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(270,y,1.5f,GOLD_,s); num(s,q->low,4); text(376,y,1.5f,BONE_,s); }
	middle(236,2,GOLD_,"THAT IS ALL OF YOU."); text(136,284,1.3f,GREY,"FULL SPEED"); tenth(s,(total+3)/6); text(300,284,1.3f,BONE_,s); text(360,284,1.3f,GREY,"SECONDS"); text(136,310,1.3f,GREY,"YOUR SPEED"); num(s,(total*100+30)/60,5); text(300,310,1.3f,GOLD_,s); text(360,310,1.3f,GOLD_,"/ SECONDS");
#else
	text(240,116,1.2f,GREY,"REAL FPS LOWEST SPEED GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(238,y,1.5f,GOLD_,s); num(s,q->low,4); text(312,y,1.5f,BONE_,s); num(s,q->sticks*10000/(q->secs*5994),4); s[4]='%'; s[5]=0; text(366,y,1.5f,BONE_,s); } else { text(260,y,1.5f,BONE_,"--"); } tenth(s,q->ticks?STEPS*600/q->ticks:0); text(440,y,1.5f,BONE_,s); }
	int n=kept.score; if (n) { num(s,n,4); memcpy(s+4," OF 1000",9); middle(236,2.6f,GOLD_,n>999?s:s+1); if (n>=1000) memcpy(s,"NOBODY IS LEFT TO FORGIVE YOU.",31); else { memcpy(s,"THE OTHER ",10); int d=1000-n,k=d>99?3:d>9?2:1; num(s+10,d,k); memcpy(s+10+k," FORGIVE YOU.",14); } middle(278,1.6f,ROSE,s); } else { middle(240,2,GOLD_,"THAT IS ALL OF YOU."); middle(278,1.2f,GREY,"NO CLOCK: NO MEMORY CARD"); }
	text(136,312,1.3f,GREY,"LAST TIME"); num(s,lastscore,5); text(260,312,1.3f,BONE_,lastscore?s:"   --"); text(136,334,1.3f,GREY,"BEST SCORE"); num(s,kept.best,5); text(260,334,1.3f,BONE_,kept.best?s:"   --"); 
#endif
	text(136,362,1.3f,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int d=kept.check>>(28-i*4)&15; s[i]=d<10?'0'+d:'A'+d-10; } s[8]=0; text(290,362,1.3f,BONE_,s); text(136,386,FOOT,GREY,"PurMark Emulation Benchmarks: " CONSOLE ", " VERSION_TEXT); eol(); }

extern u32 bss0[],bss1[];
int main(void) { for (vu32* p=bss0;p<bss1;) *p++=0; /* a real console starts with leftovers in its memory */
	const u32 fb[2]={0,0x400000}, prm[2]={0x100000,0x500000}, opb[2]={0xA0000,0x4A0000}, reg[2]={0xF8000,0x4F8000}, bkg=0xFF000;
	P(8)=0xffffffff; P(8)=0;
	P(0xD0)=0x100; P(0xD8)=0x020C0359; P(0xD4)=0x007E0345; P(0xDC)=0x00280208; P(0xE0)=0x03F1933F; P(0xEC)=0xA8; P(0xF0)=0x00280028; P(0xCC)=0x00150208; P(0xC8)=0x03450000; P(0xE8)=0x00160000; P(0xF4)=0x400; P(0x40)=0;
	P(0x5C)=(1<<20)|(479<<10)|319; P(0x44)=0x00800005; P(0x48)=1; P(0x4C)=160; P(0x68)=639<<16; P(0x6C)=479<<16; P(0x80)=7; P(0x78)=0x3f800000; P(0x84)=0; P(0x98)=0; P(0xE4)=0; P(0x30)=0x101; P(0x7C)=0x0027DF77; P(0x74)=0x100|120; /* the light that is left in a shadow */
	for (int k=0;k<4;k++) { int d=k>1?0x4B00:0; u32 o=opb[k&1]; vu32* rg=(vu32*)(0xA5000000+reg[k&1]+(k>>1)*0x2000); for (int y=0;y<15;y++) for (int x=0;x<20;x++) { *rg++=(y<<8)|(x<<2)|((x==19&&y==14)?0x80000000:0); *rg++=o+(y*20+x)*64; *rg++=d?o+d+(y*20+x)*64:0x80000000; *rg++=o+0x4B00+d+(y*20+x)*64; *rg++=0x80000000; *rg++=k>1?o+0x9600+d+(y*20+x)*64:0x80000000; } if (k>1) continue;
		vu32* q=(vu32*)(0xA5000000+prm[k]+bkg); volatile float* qf=(volatile float*)q; q[0]=(7u<<29); q[1]=(1u<<29)|(2<<22); q[2]=0; static const float bx[3][2]={{0,0},{640,0},{0,480}}; for (int i=0;i<3;i++) { qf[3+i*4]=bx[i][0]; qf[4+i*4]=bx[i][1]; qf[5+i*4]=0.0001f; q[6+i*4]=0xff302860; } }
#ifdef ELAN
	R(0xFF000038)=8; R(0xFF00003C)=8; R(0xA8800008)=1; R(0xA8800008)=0;
#else
	R(0xFF000038)=0x10; R(0xFF00003C)=0x10;
#endif
	textures(); clay_start(); sound7();
	R(0xA05F6C14)=1; R(0xA05F6C10)=0; R(0xA05F6C80)=0xC3500000; R(0xA05F6C8C)=0x6155404F; R(0xA05F6900)=0xffffffff; R(0xA05F6930)=0x200008|4; /* lists done, vertical blank, picture done: level 6 */
#ifdef ELAN
	R(0xA05F6930)=0x200008|4|0x280; /* Naomi 2: also wake at the end of the other lists. Without it the wait below ends only at the next vertical blank, and a picture that took a little long lost a whole one */
#endif
	__asm__ volatile("ldc %0,sr"::"r"(0x40000000));
	findcard(); load(); u32 lastp=0;
	int part=PART<0?0:PART,cur=-1,done=0,b=0,rendering=0,sec=-1,e0=0; if (PART<0) play(0); u32 over=0,began=0,zero=ticks,start=0,ep=0,et=0;
	for (;;) { u32 v=ticks; int first=PART<0&&cur<0&&v-zero<INTRO;
		if (first&&card<0) { findcard(); if (card>=0) load(); }
		if (!done&&!first&&(cur<0||(step>=STEPS&&(PART>=0||v-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; total=v-began; finish(); save(); over=ticks; } if (!done) { if (cur<0) began=v; cur=part; begin(part); sec=-2; start=ticks; } }
#ifdef STAT
		*(volatile u8*)0xFFD80004=0; R(0xFFD80008)=0xffffffff; R(0xFFD8000C)=0xffffffff; *(volatile u16*)0xFFD80010=0; *(volatile u8*)0xFFD80004=1;
#endif
		if (PART<0&&!first&&!done&&!late&&step<STEPS&&v-start>=SLOT) { late=1; play(48); }
		int move=!first&&!done&&step<STEPS; if (move) { logic(part); if (part==BATTLE) fire(step&1); }
		/* picture b is made while the last one is being drawn */
		P(0x13C)=(14<<16)|19; P(0x124)=opb[b]; P(0x12C)=opb[b]+0x50000; P(0x128)=prm[b]; P(0x130)=prm[b]+0xFE000; P(0x140)=0x222; P(0x164)=opb[b]+0x12C00; irqs&=~0x280u; P(0x144)=0x80000000; (void)P(0x144); npoly=npts=0; MARK(0);
#ifdef ELAN
		ebegin(b);
#endif
		if (first) intro(v-zero); else if (done) results(v-over); else show(part);
#ifdef ELAN
		ekick();
#endif
#ifdef STAT
		{ static struct { char name[8]; u32 part,n,sum,worst,steps,first; } st={"DCBUSY##"}; u32 c=(0xffffffffu-R(0xFFD8000C))*2/25; /* 50 MHz/4 -> 1/100 of 16 us */ if (move) { if (st.part!=part+1) { st=(__typeof__(st)){"DCBUSY##",part+1,0,0,0,0,ticks}; } else { st.n++; st.sum+=c; if (c>st.worst) st.worst=c; st.steps=ticks-st.first; { static u32 snd7[8]={0x374d5241,0x374d5241}; vu32* o=(vu32*)((u32)snd7|0x20000000); R(0xA070280C)=8<<8; o[0]=o[1]=0x374d5241; o[2]=BOX7[0]; o[3]=BOX7[2]; o[4]=R(0xA0702814); o[5]=R(0xA0702C00); o[6]=*(vu32*)0xA0808100; o[7]=R(0xA0700400); } vu32* o=(vu32*)(((u32)&st)|0x20000000); u32* q=(u32*)&st; for (int i=0;i<8;i++) o[i]=q[i]; { static u32 shown[16] __attribute__((aligned(32))); o=(vu32*)((u32)shown|0x20000000); } q=(u32*)&prof; for (int i=0;i<16;i++) o[i]=q[i]; for (int i=0;i<12;i++) prof.t[i]=0; mark_=0; } } }
#endif
		await(0x200); /* the see-through list has arrived */
		if (rendering) await(4); await(8); if (move) while (ticks-lastp<1) { irqs&=~8u; await(8); } lastp=ticks; irqs&=~12u; /* the last picture is done, and the display starts a new one */
		if (rendering) P(0x50)=fb[b];
		P(0x20)=prm[b]; P(0x2C)=reg[b]+0x2000; P(0x88)=0x38D1B717; P(0x8C)=0x01000000|(bkg<<1); P(0x60)=fb[b]; P(0x64)=fb[b]; P(0x14)=0xffffffff; rendering=1; b^=1;
		if (move) { step++; Result* q=&res[part]; 
#ifdef BOARD
			u32 cv=ticks; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=0; et=start; ep=0; } if (++ep==30) { u32 n=(1800+(cv-et)/2)/(cv-et); if (n<q->low) q->low=n; ep=0; et=cv; }
#else
			int c=(step&3)==1||step==STEPS?told():sec; if (((step&3)==0&&step<STEPS)||step==STEPS-1) ask(); u32 cv=ticks; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+3600)%3600; sec=c; if (e0) { u32 n=step-ep; q->pics+=n; q->secs+=d; q->sticks+=cv-et; if (n/d<q->low) q->low=n/d; } e0=1; ep=step; et=cv; }
#endif
			if (step==STEPS) { q->ticks=ticks-start; q->check=mixin(2166136261u,&g,sizeof g); if (!(int)q->pics) q->secs=0; if (q->low==999) q->low=0; } } } }
