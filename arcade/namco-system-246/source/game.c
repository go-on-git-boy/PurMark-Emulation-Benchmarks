/* PlayStation 2 Benchmark: four scenes that always play the same. Vector unit 1 turns and lights every point, the picture chip draws several layers.
   Every scene is 600 steps, 60 a second; FLIGHT and RACE make a picture for each step, CROWD and BATTLE for every second one. */
#ifndef MACHINE
#define MACHINE "PLAYSTATION 2 BENCHMARK"
#endif
#include "engine.h"
#ifndef PART
#define PART -1
#endif
static const U32 EXPECT=0xF1A33506u;
#define STEPS 600
#define SETUP 28
#define TICKS 630
#define TITLE 240
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static U32 check=0x811C9DC5u; static void mix(U32 v) { check=(check^v)*16777619u; check^=check>>15; }
#define F(v) ((v)*(1/256.f)) /* positions of the game are whole numbers, 256 to a metre */
#define ANG(a) ((a)*(6.2831853f/1024))
#define K(a) (((U32)(a)<<24)|0x808080)
static void lamps(V3 a,U32 ca,V3 b,U32 cb,V3 c,U32 cc,U32 am) { lampdir[0]=vnorm(a); lampdir[1]=vnorm(b); lampdir[2]=vnorm(c); U32 q[3]={ca,cb,cc}; for (int i=0;i<3;i++) for (int k=0;k<3;k++) lampcol[i][k]=q[i]>>(k*8)&255; for (int k=0;k<3;k++) amb[k]=am>>(k*8)&255; }

/* ---- things ---- */
static Mesh land[64],land2[64],sea,sky,ship[3],wing,ball,limb,head,chest,car,wheel,glass,road[32],verge[32],rail[32],tower[4],tree,stagefloor,cone,plate,arm,foot,cannon,street,hair;
static float ground(int i,int j) { float x=(i&127)/128.f,y=(j&127)/128.f; float a=fbm(x*5,y*5,5,21,5),b=fbm(x*3,y*3,3,43,3); a=1-fabsf(a*2-1); a=a*a; float h=(a*1.25f-.42f)*(b*1.7f-.15f); return h*620-28; }
static float hts[128*128];
static float hat(float x,float z) { x/=32; z/=32; int i=floorf(x),j=floorf(z); float u=x-i,v=z-j; 
	#define H_(a,b) hts[((j+b)&127)*128+((i+a)&127)]
	return (H_(0,0)*(1-u)+H_(1,0)*u)*(1-v)+(H_(0,1)*(1-u)+H_(1,1)*u)*v; }
static void landmeshes(void) { for (int j=0;j<128;j++) for (int i=0;i<128;i++) hts[j*128+i]=ground(i,j);
	for (int lay=0;lay<2;lay++) for (int c=0;c<64;c++) { int I=(c&7)*16,J=(c>>3)*16; mopen(lay?&land2[c]:&land[c],620,lay); int any=0; for (int j=0;j<16;j++) for (int i=0;i<17;i++) for (int k=0;k<2;k++) { int a=I+i,b=J+j+k; float h=hts[(b&127)*128+(a&127)]; 
		V3 n=vnorm(v3(hts[(b&127)*128+((a-1)&127)]-hts[(b&127)*128+((a+1)&127)],64,hts[((b-1)&127)*128+(a&127)]-hts[((b+1)&127)*128+(a&127)])); float br=.72f+.28f*fbm(a/16.f,b/16.f,8,3,2); if (h<0) br*=clampf(1+h/40,.35f,1);
		if (lay) { br=clampf((.80f-n.y)*5,0,1); float s=clampf((h-150+fbm(a/8.f,b/8.f,16,8,2)*60)/50,0,1)*clampf((n.y-.55f)*4,0,1); (void)s; if (br>0) any=1; } pt(v3((i-8)*32,h,(j+k-8)*32),n,br,(i-8)*.5f,(j+k-8)*.5f,i==0); } mclose(); if (lay&&!any) land2[c].q=0; } }
static void meshes(void) { gfill(1); landmeshes();
	mopen(&sea,512,1); for (int j=0;j<9;j++) for (int i=0;i<9;i++) gp[j*9+i]=v3((i-4)*128,0,(j-4)*128); grid(9,9,0,8,8,0); mclose();
	mopen(&sky,100,0); for (int j=0;j<13;j++) for (int i=0;i<25;i++) { float a=i*6.28318f/24,b=(j-2)*1.5708f/10.f; gp[j*25+i]=v3(100*cosf(a)*cosf(b),100*sinf(b),100*sinf(a)*cosf(b)); } { V3 up=v3(0,1,0); for (int j=0;j<12;j++) for (int i=0;i<25;i++) for (int k=0;k<2;k++) { int q=(j+k)*25+i; float v=1-(j+k-2)/10.f; pt(gp[q],up,1,i*4/24.f,clampf(v,.01f,.98f),i==0); } } mclose();
	/* ships */
	for (int s=0;s<3;s++) { mopen(&ship[s],9,0); float wd=1.1f+s*.35f; for (int j=0;j<18;j++) { float t=j/17.f,k=powf(sinf(clampf(t*1.02f,0,1)*3.1f),.6f)*(1-.35f*t)+.02f; for (int i=0;i<17;i++) { float a=i*6.28318f/16,c=cosf(a),d=sinf(a); gp[j*17+i]=v3(wd*k*c*(1+.25f*(fabsf(c)>.8f)),(.8f*k*d+(d>0?.55f*expf(-(t-.42f)*(t-.42f)*40)*d:0)),7-14*t); } } grid(17,18,1,3,5,1);
		for (int m=-1;m<2;m+=2) for (int w=0;w<2;w++) { if (s==0&&w) continue; for (int j=0;j<8;j++) { float t=j/7.f,le=1.5f-t*(4+s)-w*4,ch=(3.8f-2.6f*t)*(w?.6f:1); for (int i=0;i<13;i++) { float a=i*6.28318f/12; gp[j*13+i]=v3(m*(.7f+t*(w?3:6+s*.6f)),(w?.9f+t*1.8f:-.1f-t*.5f)+.16f*(1.1f-t)*sinf(a),le+ch*.5f*(cosf(a)-1)); } } grid(13,8,1,1,2,m>0); }
		for (int m=-1;m<2;m+=2) body(v3(m*1.6f,-.1f,0),.01f,0,.01f,.01f,1,1,5,3,1,1); mclose(); }
	mopen(&ball,1,0); body(v3(0,0,0),1,-1,1,1,1,1,17,11,2,1); mclose();
	mopen(&limb,1.2f,0); body(v3(0,0,0),.105f,.06f,-1.06f,.105f,1.15f,.75f,9,7,1,1); mclose();
	mopen(&head,1.2f,0); body(v3(0,0,0),.15f,.0f,.42f,.18f,.75f,1.1f,11,8,1,1); body(v3(0,-.1f,0),.07f,0,.2f,.07f,1,1,9,4,1,1); mclose(); mopen(&hair,1.2f,0); body(v3(0,.17f,-.035f),.165f,0,.29f,.18f,1,1,11,6,1,1); body(v3(0,.0f,-.1f),.14f,0,.3f,.1f,1,1,11,5,1,1); mclose();
	mopen(&chest,1.2f,0); body(v3(0,0,0),.27f,-.05f,.75f,.17f,.75f,1.25f,13,9,1,1); mclose();
	/* the car: cross sections from front to back */
	mopen(&car,2.6f,1); { static const float z[12]={2.25f,2.2f,1.9f,1.3f,.75f,.15f,-.4f,-.95f,-1.5f,-1.95f,-2.15f,-2.2f},top[12]={.42f,.55f,.68f,.76f,.84f,1.18f,1.27f,1.22f,1.0f,.9f,.82f,.5f},wd[12]={.55f,.8f,.9f,.93f,.94f,.93f,.92f,.93f,.95f,.92f,.85f,.6f}; for (int j=0;j<12;j++) for (int i=0;i<17;i++) { float a=i*6.28318f/16,c=cosf(a),d=sinf(a); float y=d>0?.6f+(top[j]-.6f)*powf(d,.55f):.6f+.38f*d; float w=wd[j]*(c<0?-1:1)*powf(fabsf(c),.35f); if (d>.1f&&top[j]>.9f) w*=1-.22f*clampf((y-.8f)*3,0,1); gp[j*17+i]=v3(w,y,z[j]); } grid(17,12,1,1,1,0); } mclose();
	mopen(&glass,2.6f,0); { static const float z[6]={.72f,.2f,-.4f,-.95f,-1.4f,-1.5f},top[6]={.86f,1.2f,1.3f,1.25f,1.04f,1.0f}; for (int j=0;j<6;j++) for (int i=0;i<9;i++) { float a=i*3.14159f/8,c=cosf(a),d=sinf(a); gp[j*9+i]=v3(.76f*c,.82f+(top[j]-.82f)*powf(d,.5f)*1.01f,z[j]); } grid(9,6,0,1,1,0); } mclose();
	mopen(&wheel,1,0); for (int j=0;j<5;j++) for (int i=0;i<13;i++) { static const float wr[5]={.02f,.24f,.36f,.36f,.24f},wx[5]={-.13f,-.14f,-.12f,.12f,.14f}; float a=i*6.28318f/12; gp[j*13+i]=v3(wx[j],wr[j]*cosf(a),wr[j]*sinf(a)); } grid(13,5,1,4,1,0); mclose();
	for (int k=0;k<4;k++) { mopen(&tower[k],130,0); float h=40+k*28,w=11+(k&1)*4; int fl=h/12; for (int f=0;f<fl;f++) { float q=f>fl*2/3?.75f:1; pbox(0,f*h/fl,0,w*q,h/fl,w*q,1,.5f); } if (k>1) pbox(0,h,0,1,18,1,.1f,1); mclose(); }
	mopen(&tree,8,0); for (int k=0;k<3;k++) { float a=k*1.0472f,c=cosf(a)*2.6f,s=sinf(a)*2.6f; V3 n=v3(0,1,0); pt(v3(-c,-.2f,-s),n,.75f,.02f,.98f,1); pt(v3(c,-.2f,s),n,.75f,.98f,.98f,1); pt(v3(-c,7.2f,-s),n,1,.02f,.02f,0); pt(v3(c,7.2f,s),n,1,.98f,.02f,0); } mclose();
	mopen(&stagefloor,40,1); for (int j=0;j<25;j++) for (int i=0;i<25;i++) gp[j*25+i]=v3((i-12)*2,0,(j-12)*2); grid(25,25,0,12,12,0); mclose();
	mopen(&street,64,0); for (int j=0;j<13;j++) for (int i=0;i<13;i++) gp[j*13+i]=v3((i-6)*4,0,(j-6)*4); grid(13,13,0,4,4,0); mclose();
	mopen(&cone,1,1); for (int j=0;j<2;j++) for (int i=0;i<13;i++) { float a=i*6.28318f/12,q=j?.17f:.01f; gp[j*13+i]=v3(q*cosf(a),-j,q*sinf(a)); } { V3 up=v3(0,1,0); for (int i=0;i<13;i++) for (int k=0;k<2;k++) pt(gp[k*13+i],up,1,i*2/12.f,k*.97f+.01f,i==0); } mclose();
	/* parts of the walking machines */
	mopen(&plate,6,0); pbox(0,0,0,2.2f,2.6f,1.5f,1,.5f); pbox(0,2.6f,.2f,1.5f,1.2f,1.7f,1,.4f); for (int m=-1;m<2;m+=2) { pbox(m*2.7f,1.3f,0,.8f,1.6f,1.1f,.5f,.5f); pbox(m*1.1f,3.0f,-1.7f,.45f,2.4f,.45f,.3f,.8f); } body(v3(0,2.9f,1.6f),.7f,0,.8f,.5f,1,1,13,7,1,1); mclose();
	mopen(&arm,6,0); body(v3(0,0,0),.75f,.3f,-3.3f,.8f,1,.8f,13,8,1,2); pbox(0,-3.4f,0,.8f,1.3f,.9f,.5f,.4f); pbox(.65f,-2.6f,.2f,.2f,2,.5f,.2f,.8f); mclose();
	mopen(&foot,6,0); pbox(0,-.1f,.4f,1.0f,.9f,1.9f,.5f,.3f); body(v3(0,.6f,0),.6f,-.2f,.9f,.6f,1,1,11,6,1,1); mclose();
	mopen(&cannon,6,0); body(v3(0,0,0),.45f,.2f,-4.2f,.45f,1,1,13,8,1,3); body(v3(0,-3.6f,0),.62f,0,-.9f,.62f,1,1,13,5,1,1); mclose(); }

/* ---- the scenes: sim() moves everything by whole numbers, draw() shows it ---- */
static int part,step;
typedef struct { i32 x,y,z,a,b,c,k,v; } Thing; static Thing th[64]; static int nth;
/* FLIGHT */
static void f_init(void) { rs=1001; nth=18; for (int i=0;i<nth;i++) th[i]=(Thing){((int)(rnd()%240)-120)*256,((int)(rnd()%60)+190)*256,((int)(rnd()%300)+20)*256,rnd()&1023,rnd()&1023,0,i%3,rnd()&255}; }
static i32 fz(int s) { return s*230; } /* how far the flight has come: about 54 m a second times ten, a big land */
static void f_sim(int s) { for (int i=0;i<nth;i++) { Thing* t=&th[i]; if ((s+i*7)%50==0) t->v=(rnd()&255)-128; t->c+=(t->v*2-t->c)/24; t->x+=t->c*3; if (t->x>150*256&&t->v>0) t->v=-t->v; if (t->x<-150*256&&t->v<0) t->v=-t->v; t->a=(t->a+3+(i&3))&1023; t->y+=isin(t->a)>>6; mix(t->x); mix(t->y); } }
static V3 fpath(float z) { return v3(180*sinf(z*.0011f)+60*sinf(z*.0031f),0,z); }
static void landscape(float dist) { int ci=floorf(eye.x/512),cj=floorf(eye.z/512),n=dist/512+1; for (int lay=0;lay<2;lay++) { if (lay) state(T_ROCK,T_ROCK,BLEND,TESTS(0,0,2),0); else state(T_GRASS,T_GRASS,SOLID); for (int j=-n;j<=n;j++) for (int i=-n;i<=n;i++) { int I=ci+i,J=cj+j; float X=I*512+256,Z=J*512+256; float dx=X-eye.x,dz=Z-eye.z; if (dx*dx+dz*dz>(dist+300)*(dist+300)||(lay&&dx*dx+dz*dz>1500*1500)) continue; Mtx m=ONE; m.t=v3(X,0,Z); const Mesh* q=(lay?land2:land)+((J&7)*8+(I&7)); if (q->q) obj(q,&m,lay?2:0,128); } } }
static void dome(int t) { float a=fog0,b=fog1; fog0=1e6f; fog1=2e6f; state(t,t,BLEND,TESTS(0,0,1),0); Mtx m=ONE; m.t=eye; float s=zfar/120; for (int i=0;i<3;i++) m.m[i][i]=s; float c[3]; memcpy(c,amb,12); float lc[9]; memcpy(lc,lampcol,36); memset(lampcol,0,36); amb[0]=amb[1]=amb[2]=130; obj(&sky,&m,0,128); memcpy(amb,c,12); memcpy(lampcol,lc,36); fog0=a; fog1=b; }
static void f_draw(int s) { float z=F(fz(s))*5.2f; V3 c=fpath(z),d=fpath(z+140); c.y=250+30*sinf(s*.011f); float g=hat(c.x,c.z)+90; if (c.y<g) c.y=g; d.y=c.y-34+10*sinf(s*.017f); fog0=900; fog1=3300; look(c,d,.22f*sinf(s*.013f),1.25f,2,3700);
	lamps(v3(.5f,.55f,.4f),0x88A4B8,v3(-.6f,.3f,-.2f),0x483024,v3(0,-1,0),0x102018,0x484038); fogcol(0xF0D8C0); water(s); 
	ropen(); r(rBLT,(U64)TBP(T_WATER)<<32|2ull<<48|0x13ull<<56); r(rTPOS,0); r(rTREG,128|128ull<<32); r(rTDIR,0); rclose(); topen(0,0x50000001); L[0]=1024|0x8000; L[1]=0x08000000; L[2]=L[3]=0; L+=4; tclose(0); L[0]=1024|0x30000000; L[1]=(U32)px[T_WATER]&0x1FFFFFFF; L[2]=0; L[3]=0x50000400; L+=4; ropen(); r(rTFLUSH,0); rclose();
	dome(T_SKY); landscape(3300); state(T_WATER,T_WATER,BLEND,TESTS(0,0,2),0); { float a=128; int ci=floorf(eye.x/1024),cj=floorf(eye.z/1024); for (int j=-4;j<=4;j++) for (int i=-4;i<=4;i++) { Mtx m=ONE; m.t=v3(ci*1024+i*1024+512,0,cj*1024+j*1024+512); obj(&sea,&m,0,a); } }
	for (int i=0;i<nth;i++) { Thing* t=&th[i]; V3 p=fpath(z+F(t->z)+40),q=fpath(z+F(t->z)+60); p.x+=F(t->x); p.y=c.y-60+F(t->y)-200+30*(i&1); float h=hat(p.x,p.z)+25; if (p.y<h) p.y=h; Mtx m=at(p,atan2f(q.x-p.x+F(t->x),20)+t->c*.0012f,0,-t->c*.0045f); float sc=1.7f; for (int j=0;j<3;j++) for (int l=0;l<3;l++) m.m[j][l]*=sc; if (i%3) state(T_HULL,i%6<3?T_HULL:TEXN+i%12,SOLID); else state(T_CHROME,T_CHROME,SOLID); obj(&ship[t->k],&m,i%3?0:1,128); th[i].b=0; }
	sopen(T_DOT,T_DOT,ADD); for (int i=0;i<nth;i++) { Thing* t=&th[i]; for (int k=0;k<14;k++) { V3 p=fpath(z+F(t->z)+40-12-k*5); p.x+=F(t->x)-t->c*k*.02f; float y=c.y-60+F(t->y)-200+30*(i&1),h=hat(p.x+0,p.z)+25; p.y=y<h&&k<3?h:y; sprite(p,(2.6f-k*.12f)*(1+.2f*((s+k)&1)),k<2?0x80FFE0C0:((60-k*4)<<24)|(i&1?0xFF8040:0x40A0FF)); } } sclose();
	sopen(T_PUFF,T_PUFF,BLEND); for (int i=60;i>=0;i--) { float zz=floorf(z/90)*90+i*60,a=(hash2((int)(zz/30),3,7)&1023)/1023.f,b=(hash2((int)(zz/30),5,7)&1023)/1023.f; V3 p=v3(fpath(zz).x+(a-.5f)*2600,430+b*160,zz); for (int k=0;k<5;k++) sprite(v3(p.x+(k-2)*46,p.y+(k&1)*22,p.z+k*9),70+20*(k&1),0x60808080); } sclose(); }
/* RACE */
#define RN 512
static i32 tx[RN+1],ty[RN+1],tz[RN+1]; static V3 tp[RN+1],tr[RN+1];
static void track(void) { for (int i=0;i<=RN;i++) { int a=i*2; tx[i]=(icos(a)*(520+(isin(a*3+100)*90>>12)+(isin(a*5)*40>>12))>>12)*256; tz[i]=(isin(a)*(380+(icos(a*2+50)*110>>12)+(isin(a*7)*18>>12))>>12)*256; ty[i]=((isin(a*3)*9+isin(a*4+200)*7)>>4); } 
	for (int i=0;i<=RN;i++) { int a=i%RN; V3 s=v3(0,0,0); for (int k=-3;k<=3;k++) { int q=(a+k+RN)%RN; s.x+=F(tx[q])/7; s.y+=F(ty[q])/7; s.z+=F(tz[q])/7; } tp[i]=s; } for (int i=0;i<=RN;i++) { V3 d=vsub(tp[(i+1)%RN],tp[(i+RN-1)%RN]); if (i==RN) d=vsub(tp[1],tp[RN-1]); if (i==RN-1) d=vsub(tp[0],tp[RN-2]); d.y=0; d=vnorm(d); tr[i]=v3(d.z,0,-d.x); } }
static V3 onroad(float u,float side,V3* ahead) { u=fmodf(u,RN); if (u<0) u+=RN; int i=u; float t=u-i; int j=(i+1)%RN; V3 a=tp[i],b=tp[j],c=tr[i],d=tr[j]; if (ahead) { *ahead=vnorm(v3(-(c.z*(1-t)+d.z*t),(b.y-a.y)/6,c.x*(1-t)+d.x*t)); } return v3(a.x*(1-t)+b.x*t+(c.x*(1-t)+d.x*t)*side,a.y*(1-t)+b.y*t,a.z*(1-t)+b.z*t+(c.z*(1-t)+d.z*t)*side); }
static void trackmeshes(void) { track(); for (int c=0;c<32;c++) { V3 o=tp[c*16+8]; for (int w=0;w<3;w++) { mopen(w==0?&road[c]:w==1?&verge[c]:&rail[c],260,0); static const float ro[7]={-8,-5,-2.5f,0,2.5f,5,8},ve[12]={-150,-90,-50,-26,-13,-8.0f,8.0f,13,26,50,90,150};
		if (w==0) { for (int j=0;j<48;j++) for (int i=0;i<7;i++) for (int k=0;k<2;k++) { float l=(j+k)/3.f; V3 p=vsub(onroad(c*16+l-(c==31&&j+k==48?.001f:0),ro[i],0),o); pt(p,v3(0,1,0),1,i/6.f,(l-8)*.5f,i==0); } }
		if (w==1) for (int side=0;side<2;side++) for (int j=0;j<48;j++) for (int i=0;i<6;i++) for (int k=0;k<2;k++) { int n=side*6+i; float l=(j+k)/3.f,u=c*16+l-(c==31&&j+k==48?.001f:0); V3 p=vsub(onroad(u,ve[n],0),o); float d=fabsf(ve[n]); p.y+=d>30?(fbm((c*16+l)/16.f,n,32,9,3)*.9f-.25f)*(d-26)*.34f:d<9?-.03f:-.15f; pt(p,vnorm(v3((side?-1:1)*(d>30?.35f:0),1,.1f)),.7f+.3f*noise((c*16+l)/4.f,n,128,4),ve[n]*.05f,(l-8)*.75f,i==0); }
		if (w==2) for (int side=-1;side<2;side+=2) for (int f=0;f<2;f++) for (int j=0;j<17;j++) for (int k=0;k<2;k++) { V3 p=vsub(onroad(c*16+j-(c==31&&j==16?.001f:0),side*(9.5f+f*.25f),0),o); p.y+=k?1.0f:.1f; pt(p,v3(0,.7f,.7f),f?.6f:1,(j-8)*.5f,1-k,j==0); } mclose(); } } }
#define CARS 12
static void r_init(void) { rs=2002; nth=CARS; for (int i=0;i<CARS;i++) th[i]=(Thing){(4+i*2)*256,((i%3)-1)*900,0,((i%3)-1)*900,0,0,i,112+(rnd()&7)}; th[0]=(Thing){2*256,0,0,0,0,0,0,120}; }
static void r_sim(int s) { for (int i=0;i<CARS;i++) { Thing* t=&th[i]; if ((s+i*13)%60==0) { t->a=((int)(rnd()%9)-4)*330; t->b=i?100+(rnd()&31):124; } if (t->b) t->v+=(t->b*2-t->v*2)/16; t->x+=t->v/2; int d=(t->a-t->y)/20; t->c=d; t->y+=d; for (int j=0;j<CARS;j++) if (j!=i) { int g=th[j].x-t->x; if (g>0&&g<420&&abs(th[j].y-t->y)<560) { t->v-=2; t->a+=t->a>th[j].y?60:-60; if (t->a>1400) t->a=1400; if (t->a<-1400) t->a=-1400; } } mix(t->x); mix(t->y); } }
static void scenery(int full,int base) { state(T_GRASS,T_GRASS,SOLID); int c0=base/16; for (int k=-2;k<(full?13:6);k++) { int c=(c0+k+64)&31; Mtx m=ONE; m.t=tp[c*16+8]; obj(&verge[c],&m,8,128); } state(T_ROAD,T_ROAD,SOLID); for (int k=-2;k<(full?13:6);k++) { int c=(c0+k+64)&31; Mtx m=ONE; m.t=tp[c*16+8]; obj(&road[c],&m,8,128); } if (full) { state(T_RAIL,T_RAIL,SOLID); for (int k=-1;k<9;k++) { int c=(c0+k+64)&31; Mtx m=ONE; m.t=tp[c*16+8]; obj(&rail[c],&m,8,128); } }
	state(T_TREE,T_TREE,BLEND,TESTS(1,64,2),1); for (int k=-8;k<(full?120:50);k++) for (int s=0;s<4;s++) { int u=(base+k+RN)%RN; U32 h=hash2(u,s,3); if (h&3) continue; float d=(s&1?1:-1)*(16+(h>>4&63)*.9f); V3 p=onroad(u,d,0); p.y+=d*d>900?(fabsf(d)-26)*.05f-.4f:-.3f; Mtx m=at(p,(h>>10&63)*.1f,0,0); float q=.8f+(h>>16&63)/70.f; for (int i=0;i<9;i++) (&m.m[0][0])[i]*=q; obj(&tree,&m,0,128); }
	for (int w=0;w<2;w++) { state(w?T_WALL2:T_WALL,w?T_WALL2:T_WALL,SOLID); for (int k=-8;k<(full?190:60);k++) { int u=(base+k+RN)%RN; U32 h=hash2(u/6,9,3); if (u%6||(int)(h&1)!=w) continue; float d=(h&2?1:-1)*(64+(h>>4&31)); V3 p=onroad(u,d,0); p.y-=3; Mtx m=at(p,(h>>10&63)*.1f,0,0); for (int i=0;i<9;i++) (&m.m[0][0])[i]*=.55f; obj(&tower[h>>8&3],&m,0,128); } } }
static void cars(int s,int skip) { for (int i=0;i<CARS;i++) { if (i==skip) continue; Thing* t=&th[i]; V3 d,p=onroad(F(t->x)*1.f,t->y/256.f,&d); float yaw=atan2f(d.x,d.z)+t->c*.006f; Mtx m=at(p,yaw,-asinf(clampf(d.y,-1,1)),-t->c*.0016f); state(T_SKIN,TEXN+i%12,SOLID); obj(&car,&m,0,128); state(T_CHROME,T_CHROME,ADDK(44),TESTS(0,0,2),0); 
		obj(&car,&m,1,128); state(T_CHROME,T_CHROME,SOLID); obj(&glass,&m,1,128); state(T_METAL,T_METAL,SOLID); for (int w=0;w<4;w++) { Mtx a=at(v3(w&1?.86f:-.86f,.36f,w&2?1.42f:-1.4f),w&2?t->c*.02f:0,s*.35f+i,0); a=mmul(&m,&a); obj(&wheel,&a,0,128); } } }
static void r_draw(int s) { Thing* t=&th[0]; V3 d,e,p=onroad(F(t->x)-1.35f,F(t->y)*.8f,&d); V3 q=onroad(F(t->x)+2.6f,F(t->y)*.6f,&e); fog0=150; fog1=900; p.y+=2.5f; q.y+=1.1f; look(p,q,t->c*.0009f,1.15f,.4f,1100); lamps(v3(-.5f,.5f,.5f),0x70909C,v3(.6f,.3f,-.4f),0x302418,v3(0,-1,0),0x182018,0x4C4444); fogcol(0xE0C8B0); dome(T_SKY); int base=F(t->x); scenery(1,base); cars(s,-1);
	sopen(T_DOT,T_DOT,ADD); for (int i=0;i<CARS;i++) for (int k=0;k<4;k++) { V3 h,o=onroad(F(th[i].x),F(th[i].y),&h); V3 rt=v3(h.z,0,-h.x); float z=k&2?2.25f:-2.25f,x=k&1?.6f:-.6f; sprite(v3(o.x+rt.x*x+h.x*z,o.y+.68f,o.z+rt.z*x+h.z*z),k&2?.35f:.3f,k&2?0x70C0F0FF:0x802020FF); } sclose();
	sopen(T_PUFF,T_PUFF,BLEND); for (int i=1;i<CARS;i++) for (int k=0;k<7;k++) { V3 o=onroad(F(th[i].x)-.4f-k*.22f,F(th[i].y)+((k&1)?.6f:-.6f),0); sprite(v3(o.x,o.y+.25f+k*.11f,o.z),.35f+k*.16f,((44-k*6)<<24)|0x708090); } sclose();
	/* the mirror: the same world again, seen backwards */
	{ ropen(); r(rSCI,136|(U64)375<<16|(U64)18<<32|(U64)97<<48); r(rTEST,TESTS(0,0,1)); r(rZBUF,ZB|1ull<<24); rect(136,18,240,80,W,H,0,0x80E0C8B0); rclose(); viewport(136,18,240,80); V3 a=onroad(F(t->x)+.1f,F(t->y),&d); a.y+=1.6f; V3 b=v3(a.x-d.x*20,a.y-1.5f-d.y*20,a.z-d.z*20); fog0=60; fog1=330; mirrored=1; look(a,b,0,1.0f,.5f,360); fy=fx*3; dome(T_SKY); scenery(0,base-60); cars(s,0); mirrored=0; ropen(); r(rSCI,(U64)(W-1)<<16|(U64)(H-1)<<48); r(rTEST,TESTS(0,0,1)); r(rZBUF,ZB|1ull<<24|ZMASK); rect(133,15,246,3,W,H,0,0x80181818); rect(133,98,246,3,W,H,0,0x80181818); rect(133,15,3,86,W,H,0,0x80181818); rect(376,15,3,86,W,H,0,0x80181818); rclose(); viewport(0,0,W,H); } }
/* CROWD */
#define DANCERS 36
static void c_init(void) { rs=3003; nth=DANCERS; for (int i=0;i<nth;i++) th[i]=(Thing){((i%9)*2-8)*600+((i/9)&1)*300,0,((i/9)*2-3)*760,(int)(rnd()&127)-64,rnd()&3,0,rnd()%12,rnd()&63}; }
static void c_sim(int s) { for (int i=0;i<nth;i++) { Thing* t=&th[i]; if (s%64==0) t->b=(rnd()>>3)&3; t->c+=16+(t->b==3?4:0); t->x+=isin(t->c+t->v)>>9; t->z+=icos((t->c>>1)+t->v)>>10; t->a+=isin(t->c>>1)>>9; mix(t->x+t->z*3); mix(t->a); } }
static void dancer(int i,const Mtx* root,float flip) { Thing* t=&th[i]; float p=ANG(t->c),b=ANG(t->c*2); int k=t->b; float up=.06f*fabsf(sinf(p)); Mtx m=at(v3(F(t->x),1.0f+up,F(t->z)),ANG(t->a)+(k==2?p*.5f:0),0,.08f*sinf(p)); m=mmul(root,&m); int cl=TEXN+t->k,cl2=TEXN+(t->k*5+3)%12; (void)flip;
	Mtx c=at(v3(0,0,0),.25f*sinf(p),.08f*sinf(b),.1f*sinf(p)); c=mmul(&m,&c); state(T_CLOTH,cl,SOLID); obj(&chest,&c,0,128); Mtx a[8]; static const float AL[4][2]={{2.6f,.5f},{1.4f,1.5f},{.5f,1.9f},{2.9f,.1f}};
	for (int s=0;s<2;s++) { float g=s?1:-1,q=s?p:p+3.1f; Mtx u=at(v3(g*.33f,.62f,0),0,-AL[k][0]*(.7f+.3f*sinf(q)),g*(.35f+.3f*fabsf(sinf(b)))); u=mmul(&c,&u); Mtx S=u; for (int j=0;j<3;j++) S.m[1][j]*=.36f; a[s]=S; Mtx e=at(v3(0,-.36f,0),0,-AL[k][1]*(.6f+.4f*sinf(b+s)),0); e=mmul(&u,&e); for (int j=0;j<3;j++) e.m[1][j]*=.4f; a[2+s]=e;
		Mtx h=at(v3(g*.15f,.02f,0),0,-.55f*(sinf(q)>0?sinf(q):0)*(k==1?1.8f:1),g*.1f); h=mmul(&m,&h); S=h; for (int j=0;j<3;j++) S.m[1][j]*=.5f,S.m[0][j]*=1.3f,S.m[2][j]*=1.3f; a[4+s]=S; Mtx n=at(v3(0,-.5f,0),0,.9f*(sinf(q)>0?sinf(q):0)*(k==1?1.8f:1),0); n=mmul(&h,&n); for (int j=0;j<3;j++) n.m[1][j]*=.5f,n.m[0][j]*=1.05f,n.m[2][j]*=1.05f; a[6+s]=n; }
	for (int s=0;s<2;s++) obj(&limb,&a[s],0,128); state(T_CLOTH,cl2,SOLID); for (int s=4;s<8;s++) obj(&limb,&a[s],0,128); state(T_SKIN,T_SKIN,SOLID); obj(&limb,&a[2],0,128); obj(&limb,&a[3],0,128); Mtx h=at(v3(0,.74f,0),.3f*sinf(p*.5f),.12f*sinf(b),.1f*sinf(p)); h=mmul(&c,&h); obj(&head,&h,0,128); { static const int hc[4]={9,8,0,3}; state(T_CLOTH,TEXN+hc[i&3],SOLID); obj(&hair,&h,0,128); } }
static void c_draw(int s) { float a=.5f*sinf(s*.0105f)+s*.0016f,d=15-4*sinf(s*.008f); fog0=26; fog1=70; look(v3(d*sinf(a),3.6f+1.6f*sinf(s*.012f),-d*cosf(a)),v3(0,1.5f,0),.05f*sinf(s*.02f),1.35f,.4f,110); fogcol(0x301018);
	U32 beat=s%32<6?0x20:0; lamps(v3(.5f,.8f,-.5f),0x583480+beat,v3(-.6f,.6f,-.3f),0x804828,v3(0,.3f,1),0x285848,0x302428);
	state(T_SCREEN,T_SCREEN,BLEND,TESTS(0,0,2),1); { Mtx back_=ONE; for (int i=0;i<16;i++) { float q=i*6.28318f/16; back_=at(v3(26*sinf(q),0,26*cosf(q)),q,0,0); for (int j=0;j<3;j++) { back_.m[0][j]*=.45f; back_.m[1][j]*=.13f+.05f*((i*5+s/16)%4); back_.m[2][j]*=.05f; } float am=amb[0]; amb[0]=amb[1]=amb[2]=80; obj(&tower[0],&back_,0,128); amb[0]=am; amb[1]=0x30; amb[2]=0x40; } }
	/* the shining floor: everybody upside down first, then the floor see-through on top */
	Mtx down=ONE; down.m[1][1]=-1; for (int i=0;i<nth;i++) dancer(i,&down,-1); state(T_FLOOR,T_FLOOR,BLEND,TESTS(0,0,1),0); { Mtx m=ONE; obj(&stagefloor,&m,8,96); }
	sopen(T_DOT,T_DOT,SUB&~(3ull<<4)&~(0xffull<<32)); for (int i=0;i<nth;i++) for (int k=0;k<3;k++) sprite(v3(F(th[i].x)+(k-1)*.12f,.03f,F(th[i].z)),.6f,0x60606060); sclose();
	for (int i=0;i<nth;i++) dancer(i,&ONE,1);
	state(T_BEAM,T_BEAM,ADD,TESTS(0,0,2),0); { float c[3],l[9]; memcpy(c,amb,12); memcpy(l,lampcol,36); memset(lampcol,0,36); for (int i=0;i<14;i++) { static const U32 co[4]={0x4040F0,0xF06030,0x40F060,0xF040F0}; U32 q=co[(i+s/64)&3]; for (int k=0;k<3;k++) amb[k]=(q>>(k*8)&255)*.3f; float w=i*6.28318f/14; Mtx m=at(v3(9*sinf(w),12,9*cosf(w)),0,.5f*sinf(s*.03f+i*1.7f),.5f*cosf(s*.024f+i*2.1f)); for (int j=0;j<3;j++) for (int k=0;k<3;k++) m.m[j][k]*=13; obj(&cone,&m,8,128); } memcpy(amb,c,12); memcpy(lampcol,l,36); }
	sopen(T_DOT,T_DOT,ADD); for (int i=0;i<220;i++) { U32 h=hash2(i,1,5); float y=9-fmodf((h>>20)*.01f+s*(.02f+(h&15)*.002f),9); sprite(v3(((h&255)-128)*.09f+sinf(s*.02f+i),y,((h>>8&255)-128)*.09f),.09f+.05f*sinf(s*.2f+i),0x80000000|(h&0x7F7F7F)|0x404040); } sclose(); }
/* BATTLE */
#define SPARKS 900
typedef struct { i32 x,y,z,vx,vy,vz,life,kind; } Spark; static Spark sp[SPARKS]; static int spk; static int flash;
static void burst(i32 x,i32 y,i32 z,int n,int kind) { while (n--) { Spark* q=&sp[spk]; spk=(spk+1)%SPARKS; int a=rnd()&1023,v=40+(rnd()&127),u=(rnd()&255)-60; *q=(Spark){x,y,z,(isin(a)*v)>>13,u/2+30,(icos(a)*v)>>13,40+(rnd()&31),kind}; if (kind==1) { q->vx/=3; q->vz/=3; q->vy=(q->vy>>2)+20; q->life+=30; } } }
static void b_init(void) { rs=4004; nth=6; memset(sp,0,sizeof sp); spk=0; flash=0; for (int i=0;i<nth;i++) th[i]=(Thing){((i&1)*2-1)*(9+(i/2)*7)*256,0,((i/2)*17-12)*256,i&1?768:256,i*150,0,i,0}; }
static void b_sim(int s) { for (int i=0;i<nth;i++) { Thing* t=&th[i]; t->b+=14; int foe=(i^1); int dx=th[foe].x-t->x; t->x+=(isin(t->b>>2)*(i&1?1:-1))>>9; t->z+=icos((t->b>>2)+i*100)>>9; t->a+=(((dx>0?256:768)+(isin(t->b>>3)>>5))-t->a)/16; if (t->c) t->c--; if (s%80==i*13) { t->c=24; t->v=s; } if (t->c==12) { Thing* f=&th[foe]; burst(f->x,(5+(rnd()&3))*256,f->z,70,0); burst(f->x,5*256,f->z,34,1); flash=8; f->b+=40; } mix(t->x); mix(t->z); mix(t->a); } if (flash) flash--; if (s%50==25) { i32 x=((int)(rnd()%60)-30)*256,z=((int)(rnd()%60)-30)*256; burst(x,256,z,90,0); burst(x,256,z,50,1); flash=6; }
	U32 h=0; for (int i=0;i<SPARKS;i++) { Spark* q=&sp[i]; if (!q->life) continue; q->life--; q->x+=q->vx; q->y+=q->vy; q->z+=q->vz; if (!q->kind) { q->vy-=5; if (q->y<20&&q->vy<0) { q->y=20; q->vy=-q->vy*5>>3; } } h=h*31+q->x+q->y*7+q->z*13; } mix(h); }
static void robot(int i,int s) { Thing* t=&th[i]; float p=ANG(t->b); Mtx m=at(v3(F(t->x),5.9f+.25f*fabsf(sinf(p)),F(t->z)),ANG(t->a),.04f*sinf(p*2),.05f*sinf(p)); int c=i&1?TEXN+1:TEXN; state(T_HULL,i&1?TEXN+7:T_HULL,SOLID); obj(&plate,&m,0,128); 
	for (int k=0;k<2;k++) { float g=k?1:-1,q=k?p:p+3.14159f,l=.55f*sinf(q); Mtx h=at(v3(g*1.3f,.1f,0),0,-l-.25f,0); h=mmul(&m,&h); for (int j=0;j<3;j++) h.m[1][j]*=.86f; state(T_PAINT,c,SOLID); obj(&arm,&h,0,128); Mtx n=at(v3(0,-3.5f,0),0,.55f+.5f*(cosf(q)>0?cosf(q):0),0); n=mmul(&h,&n); for (int j=0;j<3;j++) n.m[1][j]*=.72f; state(T_HULL,T_HULL,SOLID); obj(&arm,&n,0,128); Mtx f=at(v3(0,-3.9f,0),0,-.3f+l*.5f,0); f=mmul(&n,&f); state(T_METAL,T_METAL,SOLID); obj(&foot,&f,0,128);
		float aim=t->c?1.45f:.5f+.2f*sinf(q); Mtx u=at(v3(g*3.1f,2.4f,0),0,-aim,g*.1f); u=mmul(&m,&u); state(T_PAINT,c,SOLID); for (int j=0;j<3;j++) u.m[1][j]*=.7f; obj(&arm,&u,0,128); Mtx w=at(v3(0,-3.2f,0),0,-.15f,0); w=mmul(&u,&w); state(T_CHROME,T_CHROME,SOLID); obj(&cannon,&w,1,128); } }
static void b_draw(int s) { float a=s*.0072f+.4f,d=38+9*sinf(s*.011f),sh=flash*.03f; look(v3(d*sinf(a)+sh*sinf(s*2.f),9+5*sinf(s*.009f)+sh*cosf(s*2.7f),d*cosf(a)),v3(0,6.5f,0),.02f*sinf(s*.03f),1.3f,.6f,420); fog0=60; fog1=330; fogcol(0x503038); int f=flash*9; lamps(v3(.4f,.6f,.5f),0x485070+f*0x010101,v3(-.5f,.2f,-.6f),0x583424,v3(0,-1,0),(f+16)|(f/2+8)<<8,0x382C30);
	dome(T_SKY2); state(T_FLOOR,T_ROAD,SOLID); for (int j=-6;j<=6;j++) for (int i=-6;i<=6;i++) { Mtx m=ONE; m.t=v3(i*48,0,j*48); obj(&street,&m,0,128); } for (int w=0;w<2;w++) { state(w?T_WALL2:T_WALL,w?T_WALL2:T_WALL,SOLID); for (int j=-6;j<=6;j++) for (int i=-6;i<=6;i++) { U32 h=hash2(i,j,77); if ((i*i+j*j)<5||(int)(h&1)!=w) continue; Mtx m=at(v3(i*32+(int)(h>>4&7)-4,0,j*32+(int)(h>>8&7)-4),(h>>12&3)*.12f,0,0); obj(&tower[h>>2&3],&m,0,128); } }
	for (int i=0;i<nth;i++) robot(i,s);
	sopen(T_PUFF,T_PUFF,BLEND); for (int i=0;i<SPARKS;i++) { Spark* q=&sp[i]; if (q->life&&q->kind) sprite(v3(F(q->x),F(q->y),F(q->z)),1.2f+(70-q->life)*.05f,((q->life>50?50:q->life)<<24)|(q->life>44?0x405070:0x383434)); } for (int i=0;i<60;i++) { U32 h=hash2(i,2,8); float x=((h&255)-128)*.6f+sinf(s*.01f+i)*6; sprite(v3(x,1.5f,((h>>8&255)-128)*.6f),7,0x14706068); } sclose();
	sopen(T_FIRE,T_FIRE,ADD); for (int i=0;i<SPARKS;i++) { Spark* q=&sp[i]; if (q->life&&!q->kind) { int l=q->life; sprite(v3(F(q->x),F(q->y),F(q->z)),l>30?.9f+(60-l)*.03f:.25f+l*.02f,((l>40?120:l*3)<<24)|0x80A0C0); } } sclose();
	sopen(T_DOT,T_DOT,ADD); for (int i=0;i<nth;i++) { Thing* t=&th[i]; if (t->c>4&&t->c<20) { Thing* g=&th[i^1]; for (int k=0;k<44;k++) { float q=k/43.f; sprite(v3(F(t->x)+F(g->x-t->x)*q,8+(6-8)*q,F(t->z)+F(g->z-t->z)*q),.55f+.2f*sinf(k+s),i&1?0x80FF9040:0x804080FF); } } } for (int i=0;i<SPARKS;i+=2) { Spark* q=&sp[i]; if (q->life>20&&!q->kind) sprite(v3(F(q->x),F(q->y),F(q->z)),.5f,0x8080C0FF); } sclose(); }

typedef struct { void (*init)(void); void (*sim)(int); void (*draw)(int); int every,limit,glow; } Scene;
static const Scene SC[4]={{f_init,f_sim,f_draw,1,190,16},{r_init,r_sim,r_draw,1,185,18},{c_init,c_sim,c_draw,2,110,26},{b_init,b_sim,b_draw,2,120,26}};
static char* num(char* e,int v,int point) { *--e=0; int k=0; do { *--e='0'+v%10; v/=10; if (++k==point) *--e='.'; } while (v||k<=point); return e; }
typedef struct { int pics,ticks,low; } Result; static Result res[4];
static U32 t0;
#define GREY 0x80605850
#define WHITE 0x80808080
#define GOLD 0x80206880
static void backdrop(void) { ropen(); r(rTEST,TESTS(0,0,1)); r(rZBUF,ZB|1ull<<24|ZMASK); for (int i=0;i<32;i++) rect(0,i*14,W,14,W,H,0,0x80000000|(24+i/2)<<16|(12+i/3)<<8|(10+i/4)); rclose(); topentext(); text(28,28,20,26,WHITE,MACHINE); text(28,60,12,17,GREY,"VERSION 1"); }
static void put(void) { rclose(); end(); flip(); kick(); }
static void page(int which) { static char s[16]; ticksper=1; while (which||vb-t0<TITLE-2) { begin(); backdrop(); if (!which) { text(28,130,12,17,WHITE,"FOUR SCENES, ABOUT 46 SECONDS."); text(28,160,12,17,WHITE,"IT PLAYS BY ITSELF AND SHOWS ITS"); text(28,184,12,17,WHITE,"NUMBERS AT THE END. PRESS NOTHING."); for (int i=0;i<4;i++) text(28,240+i*26,12,17,GOLD,NAME[i]); text(140,240,12,17,GREY,"LAND, SEA AND SHIPS"); text(140,266,12,17,GREY,"CARS, ROAD AND A MIRROR"); text(140,292,12,17,GREY,"DANCERS ON A SHINING FLOOR"); text(140,318,12,17,GREY,"MACHINES, FIRE AND SMOKE"); }
	else { text(28,104,12,17,GREY,"SCENE"); text(150,104,12,17,GREY,"GAME FPS"); text(290,104,12,17,GREY,"LOWEST"); for (int i=0;i<4;i++) { int y=132+i*26; text(28,y,12,17,WHITE,NAME[i]); text(170,y,12,17,GOLD,num(s+15,res[i].ticks?(res[i].pics*600+res[i].ticks/2)/res[i].ticks:0,1)); text(310,y,12,17,WHITE,num(s+15,res[i].low,-1)); }
		text(28,254,12,17,GREY,"FULL SPEED SHOWS 60 60 30 30"); text(28,286,12,17,GREY,"SAME RUN CHECK"); for (int i=0;i<8;i++) s[i]="0123456789ABCDEF"[check>>(28-i*4)&15]; s[8]=0; text(200,286,12,17,WHITE,s); text(310,286,12,17,check==EXPECT?GOLD:WHITE,check==EXPECT?"RIGHT":"DIFFERENT");
		text(28,326,12,17,GREY,"THE GAME CAN'T SEE REAL TIME: TAKE"); text(28,350,12,17,GREY,"THE TIME OF A RUN WITH A WATCH."); text(28,374,12,17,GREY,"THE FOUR SCENES LAST 42 SECONDS."); text(28,406,12,17,WHITE,"FINISHED. THIS PAGE STAYS."); } put(); } }
static void hud(int s) { topentext(); char q[8]; for (int k=0;k<2;k++) { U32 c=k?WHITE:0x60000000; int d=k?0:2; text(18+d,H-38+d,16,22,c,NAME[part]); text(W-54+d,H-38+d,16,22,c,num(q+8,(STEPS-s)/60,-1)); } 
#ifdef TIME
	{ char z[16]; text(18,20,10,14,WHITE,num(z+16,tris,-1)); text(100,20,10,14,WHITE,num(z+16,peakq,-1)); text(180,20,10,14,GOLD,num(z+16,pics,-1)); }
#endif
	rclose(); }
static void scene(int p,U32 start) { const Scene* c=&SC[p]; part=p; step=0; c->init(); viewport(0,0,W,H); mirrored=0; ticksper=c->every; while ((i32)(vb-start)<SETUP) ; start+=SETUP; lastflip=vb; int first=1,want=0,sec=0,secp=0; Result* q=&res[p]; q->pics=0; q->low=999; pics=0; U32 last=start,firstflip=start;
	while (step<STEPS) { while (step<=want&&step<STEPS) c->sim(step++);
#ifdef NODRAW
		want+=10; continue;
#endif
		begin(); c->draw(step); if (c->glow) glow(c->limit,c->glow); hud(step>STEPS-1?STEPS:step); end(); flip(); kick(); if (!first) { q->pics++; secp++; } else firstflip=lastflip; first=0; int now=vb-start; if (now/60!=sec) { if (secp<q->low&&sec>0) q->low=secp; secp=0; sec=now/60; } want=now+c->every-1; last=lastflip; }
	q->ticks=last-firstflip; if (q->ticks<1) q->ticks=1; }
extern unsigned char sound_irx[]; extern unsigned int size_sound_irx;
int main(void) { sceSifInitRpc(0); sbv_patch_enable_lmb(); 
	DIntr(); *(vu32*)0x10003C00=1; EIntr(); /* vector unit 1 and its feeder from the start */ REG(0x10003C10)=1; 
	graph_set_mode(GRAPH_MODE_INTERLACED,GRAPH_MODE_NTSC,GRAPH_MODE_FIELD,GRAPH_DISABLE); graph_set_screen(0,0,W,H); graph_set_bgcolor(0,0,0); graph_set_output(1,1,1,0,1,255); graph_enable_output();
	REG(0x1000E000)=1; AddIntcHandler(INTC_VBLANK_S,onvb,0); EnableIntc(INTC_VBLANK_S);
	textures(); meshes(); trackmeshes(); viewport(0,0,W,H); FlushCache(0);
	/* the program for vector unit 1 and all pictures */
	L=lists[0]; { U32 n=(vu_end-vu_start)/2; static U32 prog[1024] __attribute__((aligned(16))); prog[0]=prog[1]=0; prog[2]=0x10000000; prog[3]=0x4A000000|n<<16; memcpy(prog+4,vu_start,n*8); FlushCache(0); L[0]=(n*8+16+15)/16|0x30000000; L[1]=(U32)prog&0x1FFFFFFF; L[2]=L[3]=0; L+=4; }
	ropen(); r(rCONT,1); rclose(); for (int t=0;t<TEXN;t++) upload(TBP(t),2,0x13,128,128,px[t],16384); for (int t=0;t<PALN;t++) upload(CBP(t),1,0,16,16,pal[t],1024); FlushCache(0); end(); kick(); 
	SifExecModuleBuffer(sound_irx,size_sound_irx,0,0,0); t0=vb; 
#if PART>=0
	for (int i=0;;i++) scene(PART,vb);
#endif
	page(0); for (int p=0;p<4;p++) scene(p,t0+TITLE+p*TICKS); page(1); return 0; }
