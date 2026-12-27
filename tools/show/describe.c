/* describe.c : plays the Dreamcast show on this computer and writes down what happens. Part of show/build.sh.
   describe check : only the check number (has to be D4CAB48B, the Dreamcast's own). describe : for every step the camera and where every figure stands, as text for describe.py */
#define TOOL
#include "host.c"
#include "build/mixin.h"
#include <xmmintrin.h>
static void say(char c,int i,int k,float x,float y,float z,float s) { Pose w=placed(0,0,0,0,1); at(&w); usexf(); RP r=moved(x,y,z); fprintf(stderr,"%c %d %d %d 0 %.2f %.2f %.4f\n",c,(int)step,i,k,r.x,r.y,r.iz>0?s*r.iz*zoom:-1); }
int main(int c,char** v) { begin_(); _mm_setcsr(_mm_getcsr()|0x8040|0x6000); /* like the console: tiny numbers are zero, always round to zero */
	int only=c>1; u32 h=2166136261u; layers=0; noshadow=1; size(8,8,1,0,0,640,480); if (!only) SAY=1;
	for (int p=0;p<4;p++) { step=0; rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f);
		for (step=0;step<600;) { if (!only) { u32 keep=rs; float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; step_=step; layer=0; part_=0;
				if (p==FLIGHT) flight(T); else if (p==RACE) race(T); else if (p==CROWD) crowd(T); else battle(T);
				if (p==CROWD&&step==0) for (int i=0;i<seats;i++) say('a',i,0,seat[i][0],seat[i][1],seat[i][2],1);
				if (p==BATTLE) { static const float q[4][2]={{-7.4f,7.6f},{-4.4f,5.4f},{4.4f,5.4f},{7.4f,7.6f}}; for (int i=0;i<4;i++) say('p',i,0,q[i][0],0,q[i][1],1.15f); }
				fprintf(stderr,"C %d %d",p,(int)step); for (int i=0;i<12;i++) fprintf(stderr," %.5g",VP[i]); fprintf(stderr," %.2f %.4f\n",zoom,g.shake);
				if (!step) { fprintf(stderr,"L %d",p); for (int i=0;i<64;i+=21) fprintf(stderr," %06x",lit[i]&0xffffff); fprintf(stderr," %06x %.0f %.0f %d\n",fogc,fog0,fog1,fogged==0); }
				nshadow=0; rs=keep; }
			logic(p); step++; }
		u32 q=mixin(2166136261u,&g,sizeof g); h=mixin(h,&q,4); } printf("%08X\n",h); return 0; }
