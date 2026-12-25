/* PurMark Emulation Benchmarks: Nintendo 64, version 5. YOU ARE BEING MEASURED. The Dreamcast version on this console: four scenes of 600 steps, one picture a step, 60 a second wanted: FLIGHT, RACE, CROWD, BATTLE.
   Every run is the same: nothing in the game looks at the time, except the pace. The program plays by itself and shows its numbers at the end.
   Real time comes from the clock some cartridges have, which emulators take from the device. */
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef short s16; typedef int s32;
#define CONSOLE "NINTENDO 64"
#include "surface.h"
#include "base.h"
#include "dc/numbers.h"
static u32 mixin(u32 h,const void* p,u32 n) { const u8* b=p; while (n--) h=(h^*b++)*16777619u; return h; }
static float power(float x,int up) { float l=0,y; if (up) { int n=(int)x; if (x<n) n--; float f=x-n,s=1,b=1.41421356f; for (int i=0;i<20;i++) { f*=2; if (f>=1) { s*=b; f-=1; } b=fsqrt_(b); } while (n>0) { s*=2; n--; } while (n<0) { s*=.5f; n++; } return s; } while (x>=2) { x*=.5f; l+=1; } while (x<1) { x*=2; l-=1; } y=.5f; for (int i=0;i<20;i++) { x*=x; if (x>=2) { x*=.5f; l+=y; } y*=.5f; } return l; }
#include "gfx.h"
#include "load.h"
#include "scenes.h"
#include "sound.h"

/* fire, a new picture every second step: heat rises, cools and spreads. 32 wide, 64 high */
static u8 heat[66][32]; static u32 firers=5;
static APART void fire(int paint) { if (!paint) { u32 r=firers; for (int x=0;x<32;x++) { r=r*69069+1; int e=x<16?x:31-x; heat[64][x]=heat[65][x]=e<3?0:(r>>24)>90?255:(r>>24); } firers=r;
	for (int y=0;y<64;y++) { const u8* a=heat[y+1],*b=heat[y+2>65?65:y+2]; u8* o=heat[y]; for (int x=1;x<31;x++) { int v=(a[x-1]+a[x]+a[x+1]+b[x])*255>>10; v-=((x&1)+1)*2; o[x]=v<0?0:v; } } return; }
	for (int y=0;y<64;y++) for (int x=0;x<32;x+=2) { int k=y*32+x; tx_fire[k>>1]=(heat[y][x]>>4)<<4|heat[y][x+1]>>4; }
	flush(tx_fire,sizeof tx_fire); }

static void fire_start(void) { for (int k=0;k<16;k++) { int i=k*17,A=i>>3,R=i*3>>4,G=i>70?(i-70)*3>>5:0,B=i>170?(i-170)>>3:0; if (A>15) A=15; if (R>15) R=15; if (G>15) G=15; if (B>15) B=15; pl_fire[k]=(R*A*31/225)<<11|(G*A*31/225)<<6|(B*A*31/225)<<1|1; } flush(pl_fire,sizeof pl_fire); }

/* ---- the results of the last run stay in the cartridge ---- */
typedef struct { u32 magic,version,runs,score,best,check,sum; } Kept; static Kept kept ALIGN16; static u32 lastscore;
static void cartram(int write) { IO(0x4600024)=5; IO(0x4600028)=12; IO(0x460002C)=13; IO(0x4600030)=2; flush(&kept,sizeof kept); while (IO(0x4600010)&3); IO(0x4600000)=PHYS(&kept); IO(0x4600004)=0x08000000; if (write) IO(0x4600008)=sizeof kept-1; else IO(0x460000C)=sizeof kept-1; while (IO(0x4600010)&3); flush(&kept,sizeof kept); }
static void load(void) { cartram(0); if (kept.magic!=0x42454E43||kept.version!=VERSION||kept.sum!=mixin(2166136261u,&kept,sizeof kept-4)) memset(&kept,0,sizeof kept); lastscore=kept.score; }

/* ---- the game ---- */
#define STEPS 600 /* steps of the game a scene, one for every picture */
#define SLOT 630 /* time of a scene at full speed, in pictures of the television */
#define INTRO 240
#define WANTED 60 /* pictures a second */
#ifndef PART
#define PART -1 /* 0 to 3 repeats one scene without an end, for measuring */
#endif
typedef struct { u32 ticks,pics,secs,sticks,low,check; } Result; static Result res[4]; static u32 total;
static void finish(void) { float l=0; u32 h=2166136261u; int ok=1; for (int i=0;i<4;i++) { h=mixin(h,&res[i].check,4); if (res[i].secs) l+=power((float)(int)res[i].pics/(int)res[i].secs/WANTED,0); else ok=0; } kept.magic=0x42454E43; kept.version=VERSION; kept.check=h; kept.runs++; kept.score=ok?(u32)(int)(power(l*.25f,1)*1000+.5f):0; if (kept.score>kept.best) kept.best=kept.score; kept.sum=mixin(2166136261u,&kept,sizeof kept-4); cartram(1); }
static int late; /* the console fell behind: the music waits for the next scene in silence instead of running ahead */
static void start_scene(int part) { step=0; rs=7; memset(&g_,0,sizeof g_); for (int i=0;i<24;i++) g_.s[i]=fsin(i*.37f); if (PART>=0||late) play(4+part*10.5f); late=0; }

#define GREY 0xb8a8b0ffu
#define BONE_ 0xf0e4c8ffu
#define GOLD_ 0xffd040ffu
#define ROSE 0xe0708cffu
static APART void show(int part) { float T=(int)step/60.f; ambient=24; nshadow=0; wall=part==CROWD?11.85f:0; bent=part==RACE?roadtop:0; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); MARK(8); shadows(); MARK(9); glass(part,T); MARK(10);
	rectangle(250,13,308,18,0x140810C0); rectangle(251,14,251+(int)step*56/600,17,GOLD_); }
/* flat shapes with two colours, in points of 640 by 480 */
static void flat_eye(int s) { in_eye(); matrix(8192); surface(s,R_GLASS,F_NONE,0); }
static void flat_put(float x,float y,u32 uv,u32 c) { put(vp++,(x-320)*2/zoom,(240-y)*2/zoom,2-.0001f,uv,c); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; flat_eye(S_LOGO); for (int pass=0;pass<2;pass++) for (int i=0;i<7;i++) { int k=t[i]-32; int u=(k&15)*256,v=(k>>4)*320; float X=x+i*7*s+(pass?0:4),Y=y+s+(pass?0:4); Vtx* q=vp; for (int e=0;e<4;e++) flat_put(X+(e&1)*7*s,Y+(e>>1)*10*s,(u32)(u+(e&1)*224)<<16|(v+(e>>1)*320),e<2?(pass?0xffd850ff:0x000000c0):(pass?0xff6a18ff:0x000000c0)); VERTS(q,4,0); TRI2(0,1,2,1,3,2); }
	flat_eye(S_NONE); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xe0708cff:0xffc848ff; Vtx* q=vp; flat_put(a,Y,0,c); flat_put(a+w*(k?.75f:.25f),Y-h,0,c); flat_put(a+w,Y,0,c); VERTS(q,3,0); C(0x05000000|0<<17|1<<9|2<<1,0); } }
/* the tape around the head */
static Gfx* tape_d; static APART void tape(void) { record(1024); surface(S_CELLS,R_SOLID,F_ONE,0); Vtx* v=vp; for (int k=0;k<2;k++) for (int i=0;i<33;i++) { float w=.5f+i/64.f; put(vp++,fcos(w)*1.2f,.58f+fcos(w)*.05f+(k?-.09f:.09f),fsin(w)*1.12f,cell(GOLD,.5f,k),grey(.5f-fsin(w)*.5f)|255); } field(v,33,2);
	for (int i=0;i<64;i++) { float w=.503f+i/128.f,h=i&7?i&3?.05f:.08f:.13f,d=.0026f; Vtx* q=vp; for (int k=0;k<4;k++) { float a=w+(k>>1)*d; put(vp++,fcos(a)*1.215f,.67f+fcos(w)*.05f-(k&1)*h,fsin(a)*1.135f,cell(MOUTH,.5f,.5f),0xffffffff); } VERTS(q,4,0); TRI2(0,1,2,1,3,2); } tape_d=recorded(); flush(still_g,sizeof still_g); flush(still_v,sizeof still_v); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; fogged=0; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); if (!tape_d) tape(); behind(0x0a0410ff,0x4a1830ff);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,0); still(tape_d,&q,1024);
	logo(320-24.5f*5.4f,14,5.4f); letters(1); middle(39,4,24,BONE_,"EMULATION BENCHMARKS"); middle(217,4,24,ROSE,"YOU ARE BEING MEASURED"); letters(0); middle(201,4,31,BONE_,CONSOLE);
	char s[16]; letters(1); text(12,223,4,24,GREY,VERSION_TEXT); if (kept.runs) { text(248,213,4,24,GREY,"LAST"); num(s,kept.score,5); text(278,213,4,24,GREY,s); text(248,224,4,24,GREY,"BEST"); num(s,kept.best,5); text(278,224,4,24,GREY,s); } }
static void tenth(char* s,u32 v) { num(s,v/10,3); s[3]='.'; s[4]='0'+v%10; s[5]=0; }
/* the numbers, seen from inside the mouth */
static P3 bowl(int i,int j) { float a=(i-12)*.0305f+.25f,b=(j-6)*.034f,r=10.f+hash(i,j)*.3f; return v3(fcos(a)*fcos(b)*r,fsin(b)*r,fsin(a)*fcos(b)*r-1); }
static u32 bowlc(int i,int j) { return grey(.45f+.02f*j-.012f*fabsf_(i-12)); }
static APART void results(u32 t) { float T=(int)t/60.f,shut=T<3?T/3:1; char s[40]; fogged=0; ambient=30; zoom=416; LX=0; LY=.3f; LZ=-.9f; lights(.24f,.08f,.14f,1,.82f,.72f); view(0,.6f,-8,0,.01f,0); behind(0xffe0a0ff,0xffe0a0ff);
	ground_of(25,13,bowl,bowlc,.25f,.25f,S_TONGUE); static const Part* const w[4]={wide0,wide1,wide2,wide3}; for (int k=-1;k<2;k+=2) for (int i=0;i<14;i++) { float a=(i-6.5f)/14*.398f; Pose p=placed(fsin(a)*8.1f,k*(2.35f+1.6f*(1-shut)+.22f*fcos(a*2))+.2f,fcos(a)*8-.5f,a,1); p.m[5]=k; model(w[i&3],&p,7); } { Pose p=placed(0,-7.6f+fsin(T*.2f)*.15f,1,0,1); at(&p); clayhead(); tube(v3(0,0,-8),v3(0,.6f,0),v3(0,-.5f,7),4.8f,5.6f,3,.6f,BALL,9,TONGUE,99,TONGUE,SIDE_X); }
	rectangle(55,33,265,209,ROSE); rectangle(55,34,265,208,0x1a0a12ff); letters(0); middle(39,4,27,GOLD_,"YOU HAVE BEEN MEASURED");
	static const char* const top[5]={"SCENE","REAL","LOWEST","SPEED","GAME"}; static const short tx[5]={63,116,147,192,234}; letters(1); for (int i=0;i<5;i++) text(tx[i],i==1||i==4?54:65,4,24,GREY,top[i]); text(119,65,4,24,GREY,"FPS"); text(237,65,4,24,GREY,"FPS");
	for (int i=0;i<4;i++) { Result* q=&res[i]; int y=79+i*12; text(63,y,4,24,BONE_,name[i]); if (q->secs) { tenth(s,q->pics*10/q->secs); text(110,y,4,24,GOLD_,s); num(s,q->low,3); text(155,y,4,24,BONE_,s); num(s,q->sticks*10000/(q->secs*5994),3); s[3]='%'; s[4]=0; text(195,y,4,24,BONE_,s); } else text(122,y,4,24,BONE_,"--"); tenth(s,q->ticks?STEPS*600/q->ticks:0); text(228,y,4,24,BONE_,s); }
	int n=kept.score; if (n) { num(s,n,4); memcpy(s+4," OF 1000",9); letters(0); middle(129,5,37,GOLD_,n>999?s:s+1); if (n>=1000) memcpy(s,"NOBODY IS LEFT TO FORGIVE YOU.",31); else { memcpy(s,"THE OTHER ",10); int d=1000-n,k=d>99?3:d>9?2:1; num(s+10,d,k); memcpy(s+10+k," FORGIVE YOU.",14); } letters(1); middle(144,4,24,ROSE,s); } else { letters(0); middle(129,4,30,GOLD_,"THAT IS ALL OF YOU."); letters(1); middle(144,4,24,GREY,"NO CLOCK IN THE CARTRIDGE"); }
	text(63,158,4,24,GREY,"LAST TIME"); num(s,lastscore,4); text(120,158,4,24,BONE_,lastscore?s:"  --"); text(155,158,4,24,GREY,"BEST SCORE"); num(s,kept.best,4); text(234,158,4,24,BONE_,kept.best?s:"  --");
	text(63,170,4,24,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[kept.check>>(28-i*4)&15]; s[8]=0; text(155,170,4,24,BONE_,s); text(63,184,4,24,GREY,"PurMark Emulation Benchmarks:"); text(63,196,4,24,GREY,CONSOLE ", " VERSION_TEXT); }

int main(void) {
	for (u32 a=0x80000000;a<=0x80000180;a+=0x80) for (int i=0;i<4;i++) ((vu32*)a)[i]=vec[i];
	ucodes(); flush(gf_data,sizeof gf_data); g=list; vp=dv; clay_start(); meshes(); amps_ready(); fire_start(); flush(mesh_,sizeof mesh_); for (int i=0;i<4;i++) { fogged=0; once(i); }
	IO(0x4400000)=0x3206; IO(0x4400004)=PHYS(fb[0]); IO(0x4400008)=320; IO(0x440000C)=2; IO(0x4400014)=0x3E52239; IO(0x4400018)=525; IO(0x440001C)=0xC15; IO(0x4400020)=0x0C150C15; IO(0x4400024)=0x6C02EC; IO(0x4400028)=0x2501FF; IO(0x440002C)=0xE0204; IO(0x4400030)=0x200; IO(0x4400034)=0x400;
	IO(0x430000C)=0xAAA; irqset(0x34000401|0x20000000); while (vtick<2) await(M_VI); load(); sound_ready(); last_pic=vtick;
	int part=PART<0?0:PART,cur=-1,done=0,sec=-1,e0=0; if (PART<0) play(0); u32 over=0,began=0,zero=vtick,start=0,ep=0,et=0;
	for (;;) { u32 v=vtick; int first=PART<0&&cur<0&&v-zero<INTRO;
		if (!done&&!first&&(cur<0||(step>=STEPS&&(PART>=0||v-start>=SLOT)))) { if (cur>=0&&PART<0&&++part==4) { part=3; done=1; total=v-began; finish(); over=vtick; } if (!done) { if (cur<0) began=v; cur=part; start_scene(part); sec=-2; start=vtick; } }
		if (PART<0&&!first&&!done&&!late&&step<STEPS&&v-start>=SLOT) { late=1; play(48); }
		int move=!first&&!done&&step<STEPS; begin(); if (move) { logic(part); if (part==BATTLE) fire(step&1); }
		if (first) intro(v-zero); else if (done) results(v-over); else show(part);
		end(first||done?-1:part);
		if (move) { step++; Result* q=&res[part]; int c=seconds(); MARK(6); u32 cv=vtick; if (sec==-2) { *q=(Result){0,0,0,0,999,0}; sec=c; e0=0; }
			else if (c>=0&&c!=sec) { int d=(c-sec+60)%60; sec=c; if (e0) { u32 n=step-ep; q->pics+=n; q->secs+=d; q->sticks+=cv-et; if (n/d<q->low) q->low=n/d; } e0=1; ep=step; et=cv; }
			if (step==STEPS) { q->ticks=vtick-start; q->check=mixin(2166136261u,&g_,sizeof g_); if (!(int)q->pics) q->secs=0; if (q->low==999) q->low=0; } } } }
