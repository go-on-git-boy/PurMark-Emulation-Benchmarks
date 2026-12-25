#define TOOL
#include "host.c"
/* pics WHAT W H OVER args : out raw rgba */
static float shift;
static void at_step(int part,float s) { memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f)*(part==BATTLE?.3f:1); if (part!=BATTLE) memset(g.s,0,sizeof g.s); step=(u32)s; if (part==BATTLE) for (int i=0;i<130+(int)s;i++) fire(i&1); }
int main(int c,char** v) { begin_(); PIXELS=1; plain_(); if (getenv("INK")) INK=atof(getenv("INK")); int w=atoi(v[2]),h=atoi(v[3]),o=atoi(v[4]); float a=c>5?atof(v[5]):0,b=c>6?atof(v[6]):0; layers=strtoul(v[7],0,0); noshadow=1; char k=v[1][0]; 
	if (k=='s') { straight=b==9; onlyeyes=c>8?atoi(v[8]):0; noeye=onlyeyes==1||onlyeyes==4; way=c>9?atof(v[9]):-1; open_=c>10?atof(v[10]):-1; lt_=c>11?atof(v[11]):-1; size(w,h,o,(640-w*2.5f)/2,0,w*2.5f,h*2.f); at_step((int)(b==9?1:b),a); scene(b==9?RACE:(int)b); outplain(stdout,o); return 0; }
	size(w,h,o,0,0,640,480); layers=~0u; fogged=2u<<22; ambient=24; nshadow=0; clear(); 
	if (k=='c') { zoom=600; LX=.42f; LY=.76f; LZ=-.5f; lights(.44f,.26f,.36f,1,.9f,.78f); haze(4000,15000,0); view(0,2.4f,-9,0,.03f,0); Pose p=placed(0,0,0,0,2.2f); car((int)a,0,&p,0,0); }
	if (k=='b') { zoom=700; LX=-.25f; LY=.8f; LZ=-.55f; lights(.23f,.17f,.27f,.9f,.72f,.70f); view(0,1.2f,-9,0,.02f,0); Pose p=placed(0,.0f,0,b,1.6f),q; turned(&q,&p,0,0,0,.02f,0,a,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(back0,&q,SKIN_T(0),5,0); }
	if (k=='a') { zoom=700; lights(.42f,.26f,.40f,1,.86f,.72f); view(0,1.5f,-9,0,.02f,0); Pose p=placed(0,0,0,a,2.6f); amp(&p,.3f,1); }
	if (k=='p') { /* where the loudspeakers stand */ for (int k=0;k<19;k++) for (int i=0;i<13;i++) printf("%g %g %g %g\n",(i-6)*8.5f+(hash(i,k)-.5f)*7,k*6.f+hash(i+30,k)*4-10,3+hash(i+60,k)*2.6f,.85f+hash(i+7,k)*.5f); return 0; }
	if (k=='e') { closeup=1; zoom=1000; lights(.42f,.26f,.40f,1,.86f,.72f); view(0,0,-2.4f,0,0,0); screens_back(FLIGHT,a); layer=16; hdr(SEETHROUGH,4,5,6,0,0,4,4,0); screens_front(FLIGHT,a); }
	if (k=='k') { static const Part* const ki[7]={kitten0,kitten1,kitten2,kitten3,kitten4,kitten5,kitten6}; zoom=600; LX=.2f; LY=.78f; LZ=-.6f; lights(.34f,.23f,.36f,1,.86f,.78f); view(0,0,-9,0,0,0); Pose p=placed(0,0,0,b,1.0f),q; turned(&q,&p,0,1,0,0,0,b,1); turned(&q,&q,0,-1,0,0,0,0,1); model(ki[(int)a],&q,SKIN_T((int)a),5,0); }
	if (k=='l') { zoom=500; LX=-.25f; LY=.8f; LZ=-.55f; lights(.26f,.2f,.34f,1,.95f,.82f); view(0,2.3f,-9,0,0,0); float T=a,w=b; Pose p=placed(0,0,0,-.12f,1),l=p; float o=.7f+.4f*fabsf_(fsin(T*2.3f)); p.m[5]*=o; p.m[7]+=2.4f*(1-o); model(laughter,&p,SKIN_T(7),5,0); for (int s=-1;s<2;s+=2) { Pose q; turned(&q,&l,s*.5f,1.7f,0,w?fsin(T*1.6f+(s>0?.5f:0))*.1f:0,0,0,1); model(leg,&q,SKIN_T(7),5,0); } }
	if (k=='i') { zoom=1000; view(0,0,-2.4f,0,0,0); layer=16; hdr(SEETHROUGH,4,5,6,0,T4444(TX_LITTLE),4,4,0); card3(0,0,0,.6f,.6f,0,0,1,1,0xffffffff,0xffffffff); }
	lay(); outplain(stdout,o); return 0; }
