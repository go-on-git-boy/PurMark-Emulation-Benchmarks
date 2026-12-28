/* PurMark Emulation Benchmarks: Nintendo Switch. The Dreamcast version on this console: the same scenes, figures, camera, colors, order, timing and music, 600 steps a scene, one picture a step, 60 a second wanted.
   scenes.h, load.h, models.h, colormap.h, jokes.h, font.h and the music are the Dreamcast's own files; build.sh takes them from there. switch.h is this console's way to do what the Dreamcast's chips do. */
#define CONSOLE "NINTENDO SWITCH"
#define FOOT .95f
#include "switch.h"
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
#include "shapes.h"
#include "colormap.h"
#include "art.h"
#include "models.h"
#include "load.h"
#undef VERSION
#undef VERSION_TEXT
#define VERSION 2
#define VERSION_TEXT "VERSION 2"
#include "scenes.h"
#include "switchsound.h"
/* the results are kept in a small file on the memory card, as the Dreamcast keeps them on its own; the clock is the console's */
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept; static u32 lastscore; static int card=0;
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; for (u32 i=0;i<n;i++) h=(h^b[i])*16777619u; return h; }
#define SAVE "sdmc:/switch/purmark-switch.sav"
static void load(void) { if (!p_read(SAVE,&kept,sizeof kept)||kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=mixin(2166136261u,&kept,sizeof kept-4)) memset(&kept,0,sizeof kept); lastscore=kept.score; }
static void save(void) { p_write(SAVE,&kept,sizeof kept); }
static void ask(void) { }
static int told(void) { return (int)(p_seconds()%3600); }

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
static APART void show(int part) { float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; step_=step; if (!(step&1)) liveside^=1; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); MARK(8); if (nshadow) shadows(); MARK(9); glass(part,T); MARK(10);
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(500,26,116,10,80,0,0,0,0,0xc0140810,0xc0140810); quad(502,28,(int)step*112/600.f,6,81,0,0,0,0,GOLD_,GOLD_);
#ifdef COUNT
	fontlist(); { char t[8]; num(t,npts,6); text(240,2,1.5f,0xffffffff,t); num(t,npoly,6); text(340,2,1.5f,0xffffffff,t); }
#endif
	qflush(); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; for (int pass=0;pass<2;pass++) { for (int i=0;i<7;i++) for (int fat=0;fat<2;fat++) { int g=t[i]-32; if (fat&&(g<16||t[i]=='P'||t[i]=='u'||t[i]=='r')) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f,X=x+i*7*s+fat*s*.8f+(pass?0:4),Y=y+(pass?0:4); quad(X,Y,7*s,12*s,90+pass,u,v,u+7/128.f,v+12/128.f,pass?0xffffd850:0xc0000000,pass?0xffff6a18:0xc0000000); } }
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xffe0708c:0xffffc848; vtx(a,Y,92+in,0,0,c,0); vtx(a+w*(k?.75f:.25f),Y-h,92+in,0,0,c,0); vtx(a+w,Y,92+in,0,0,c,1); } fontlist(); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; fogged=2u<<22; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,SKIN_T(0),5,0); at(&q); usexf(); solid(SKIN_T(7),5,5,0); { RP a[2][33]; for (int i=0;i<33;i++) { float w=.5f+i/64.f,x=fcos(w)*1.2f,z=fsin(w)*1.12f,y=.58f+fcos(w)*.05f; a[0][i]=moved(x,y+.09f,z); a[1][i]=moved(x,y-.09f,z); for (int k=0;k<2;k++) { a[k][i].uv=cell(GOLD,.5f,k); a[k][i].c=grey(.5f-fsin(w)*.5f); } } band(a[0],a[1],33,1); for (int i=0;i<64;i++) { float w=.503f+i/128.f,x=fcos(w)*1.21f,z=fsin(w)*1.13f,y=.67f+fcos(w)*.05f,h=i&7?i&3?.05f:.08f:.13f,d=.0016f; RP r[4]={moved(x,y,z),moved(x,y-h,z),moved(fcos(w+d)*1.21f,y,fsin(w+d)*1.13f),moved(fcos(w+d)*1.21f,y-h,fsin(w+d)*1.13f)}; for (int k=0;k<4;k++) { r[k].uv=cell(MOUTH,.5f,.5f); r[k].c=0xffffffff; give(r+k,k==3); } } }
	qflush(); fontlist(); logo(320-24.5f*5.4f,14,5.4f); middle(78,1.6f,BONE_,"EMULATION BENCHMARKS"); middle(404,2.2f,BONE_,CONSOLE); middle(434,1.6f,ROSE,"YOU ARE BEING MEASURED");
	char s[16]; text(24,452,1.2f,GREY,VERSION_TEXT); if (kept.runs) { text(500,440,1.2f,GREY,"LAST"); num(s,kept.score,5); text(560,440,1.2f,GREY,s); text(500,456,1.2f,GREY,"BEST"); num(s,kept.best,5); text(560,456,1.2f,GREY,s); } qflush(); }
static void tenth(char* s,u32 v) { num(s,v/10,4); s[4]='.'; s[5]='0'+v%10; s[6]=0; }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { float a=(i-12)*.0305f+.25f,b=(j-6)*.034f,r=10.f+hash(i,j)*.3f; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { return grey(.45f+.02f*j-.012f*fabsf_(i-12)); }
static APART void results(u32 t) { float T=(int)t/60.f,shut=T<3?T/3:1; char s[40]; fogged=2u<<22; ambient=30; zoom=416; LX=0; LY=.3f; LZ=-.9f; lights(.24f,.08f,.14f,1,.82f,.72f); view(0,.6f,-8,0,.01f,0); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xffffe0a0,0xffffe0a0);
	ground_of(25,13,bowl,bowlc,.25f,.25f,T565(TX_TONGUE)); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=0;i<14;i++) { float a=(i-6.5f)/14*.398f; Pose p=placed(fsin(a)*8.2f,k*(2.35f+1.6f*(1-shut)+.22f*fcos(a*2))+.2f,fcos(a)*8-.5f,a,1); p.m[5]=k; model(w[i&3],&p,SKIN_T(7),5,0); } { Pose p=placed(0,-7.6f+fsin(T*.2f)*.15f,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,.6f,0),v3(0,-.5f,7),4.8f,5.6f,3,.6f,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	qflush(); hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(110,66,420,346,70,0,0,0,0,ROSE,ROSE); quad(110,69,420,340,71,0,0,0,0,0xff1a0a12,0xff1a0a12); fontlist(); middle(80,1.9f,GOLD_,"YOU HAVE BEEN MEASURED"); text(136,116,1.2f,GREY,"SCENE"); 
#ifdef BOARD
	text(280,116,1.2f,GREY,"GAME FPS   LOWEST"); for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(270,y,1.5f,GOLD_,s); num(s,q->low,4); text(376,y,1.5f,BONE_,s); }
	middle(236,2,GOLD_,"THAT IS ALL OF YOU."); text(136,284,1.3f,GREY,"FULL SPEED"); tenth(s,(total+3)/6); text(300,284,1.3f,BONE_,s); text(360,284,1.3f,GREY,"SECONDS"); text(136,310,1.3f,GREY,"YOUR SPEED"); num(s,(total*100+30)/60,5); text(300,310,1.3f,GOLD_,s); text(360,310,1.3f,GOLD_,"/ SECONDS");
#else
	text(240,116,1.2f,GREY,"REAL FPS LOWEST SPEED GAME FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; float y=136+i*22; text(136,y,1.5f,BONE_,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(238,y,1.5f,GOLD_,s); num(s,q->low,4); text(312,y,1.5f,BONE_,s); num(s,q->sticks*10000/(q->secs*5994),4); s[4]='%'; s[5]=0; text(366,y,1.5f,BONE_,s); } else { text(260,y,1.5f,BONE_,"--"); } tenth(s,q->ticks?STEPS*600/q->ticks:0); text(440,y,1.5f,BONE_,s); }
	int n=kept.score; if (n) { num(s,n,4); memcpy(s+4," OF 1000",9); middle(236,2.6f,GOLD_,n>999?s:s+1); if (n>=1000) memcpy(s,"NOBODY IS LEFT TO FORGIVE YOU.",31); else { memcpy(s,"THE OTHER ",10); int d=1000-n,k=d>99?3:d>9?2:1; num(s+10,d,k); memcpy(s+10+k," FORGIVE YOU.",14); } middle(278,1.6f,ROSE,s); } else { middle(240,2,GOLD_,"THAT IS ALL OF YOU."); middle(278,1.2f,GREY,"NO CLOCK: NO MEMORY CARD"); }
	text(136,312,1.3f,GREY,"LAST TIME"); num(s,lastscore,5); text(260,312,1.3f,BONE_,lastscore?s:"   --"); text(136,334,1.3f,GREY,"BEST SCORE"); num(s,kept.best,5); text(260,334,1.3f,BONE_,kept.best?s:"   --"); 
#endif
	text(136,362,1.3f,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) { int d=kept.check>>(28-i*4)&15; s[i]=d<10?'0'+d:'A'+d-10; } s[8]=0; text(290,362,1.3f,BONE_,s); text(136,386,FOOT,GREY,"PurMark Emulation Benchmarks: " CONSOLE ", " VERSION_TEXT); qflush(); }

int main(void) {
	start(); textures(); clay_start(); load(); sound_start();
	int part=PART<0?0:PART,cur=-1,done=0,sec=-1,e0=0; if (PART<0) play(0); u32 over=0,began=0,ticks=p_vblanks(),pace=0,zero=0,begun=0,begun_t=0,ep=0,et=0,ended=0;
#ifndef DUMP
	zero=p_vblanks();
#endif
	for (;;) { ticks=p_vblanks();
#ifdef DUMP
		u32 v=pace; /* for the video the game counts pictures, as at full speed; the times on the result page stay real */
#else
		u32 v=ticks;
#endif
		int first=PART<0&&cur<0&&v-zero<INTRO;
		if (!done&&!first&&(cur<0||(step>=STEPS&&(PART>=0||v-begun>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; total=ticks-began; finish(); save(); over=v;
				{ char t[160]; snprintf(t,sizeof t,"PMRK check %08X parts %08X %08X %08X %08X ticks %u %u %u %u pictures %u %u %u %u",kept.check,res[0].check,res[1].check,res[2].check,res[3].check,res[0].ticks,res[1].ticks,res[2].ticks,res[3].ticks,res[0].pics,res[1].pics,res[2].pics,res[3].pics); p_text(t);
#ifdef DUMP
				p_write("sdmc:/pm/result.txt",t,strlen(t));
#endif
				} } if (!done) { if (cur<0) began=ticks; cur=part; begin(part); sec=-2; begun=v; begun_t=ticks; } }
		if (PART<0&&!first&&!done&&!late&&step<STEPS&&v-begun>=SLOT) { late=1; play(48); }
		int move=!first&&!done&&step<STEPS; if (move) { logic(part); if (part==BATTLE) fire(step&1); }
		new_picture(); npoly=npts=0;
		if (first) intro(v-zero); else if (done) results(v-over); else show(part);
		draw_picture(zoom); p_show(); pace++;
#ifdef DUMP
		grab(); { static s16 s[800*2]; fill(s,800); p_dump_sound(s,800); } if (done&&++ended>=300) p_end();
		if (!(pace%60)) { char t[64]; snprintf(t,sizeof t,"PMRK picture %u",pace); p_text(t); }
#endif
		ticks=p_vblanks();
		if (move) { step++; Result* q=&res[part];
			int c=(step&3)==1||step==STEPS?told():sec; u32 cv=ticks; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+3600)%3600; sec=c; if (e0) { u32 n=step-ep; q->pics+=n; q->secs+=d; q->sticks+=cv-et; if (n/d<q->low) q->low=n/d; } e0=1; ep=step; et=cv; }
			if (step==STEPS) { q->ticks=ticks-begun_t; q->check=mixin(2166136261u,&g,sizeof g); if (!(int)q->pics) q->secs=0; if (q->low==999) q->low=0; } } } }
