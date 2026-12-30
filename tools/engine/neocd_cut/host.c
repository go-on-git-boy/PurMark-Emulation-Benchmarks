/* host.c (Neo Geo CD: the screen is the middle 320 of 512 columns, of which emulators show 304; the Dreamcast picture fills those 304) : draws the Dreamcast benchmark's own scenes and figures on this computer, whole or one part alone, with a clear background.
   cutter PART OUTDIR LIST       PART 0 to 3: a scene, 4: title, 5: result page. LIST: lines "name mask holdout every first last trav row"
   Writes name.rgba (320 by 180 points, the middle 240 are the screen, one picture after the other) and path.s16: for each of 600 steps 48 places of x, y (1/16 point) and size (1/256 point for one step to the side), and cam.f32: the camera as 3 rows of 4 for each step (x and y times depth in points, depth).
   Sections (bits of the mask) are what scenes.h calls MARK and what marks.py added. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <sys/mman.h>
float trav=-1; int rowpick=-1; int sect; float hz0,hz1; unsigned hzc;
#ifndef SX   /* how the Dreamcast's 640 x 480 become the console's: points a point across and down, points left of the screen, lines */
#define SX .475f
#define OFF 8
#define SH 224
#endif
#ifndef PW
#define PW 512
#endif
#include "src/base.h"
static float power(float x,int up) { return up?powf(2,x):log2f(x); }
#include "src/shapes.h"
#include "src/colormap.h"
#include "src/art.h"
#include "src/models.h"
#include "src/load.h"
#include "src/scenes.h"
#define CONSOLE ""
#define VERSION_TEXT ""
#include "src/pages.h"
static int W0,H0; static float *fb,*zb; static unsigned mask=~0u,hold; static int nofog,nofloor;
typedef struct { float x,y,z,u,v,c[4]; } V; typedef struct { V v[3]; int hold,tex,fmt,lin,us,vs,src,dst,fog; float d; } Tri; static Tri* glassl; static int nglass,capg;
static void texel(const Tri* t,int x,int y,float* o) { int w=8<<t->us,h=8<<t->vs; x&=w-1; y&=h-1; u16 p; if (t->lin) p=*(u16*)(size_t)(0xE1000000u+t->tex+(y*w+x)*2); else p=*(u16*)(size_t)(VR+t->tex+twid(x,y)*2); if (t->fmt==1) { o[0]=(p>>11)/31.f; o[1]=(p>>5&63)/63.f; o[2]=(p&31)/31.f; o[3]=1; } else { o[3]=(p>>12)/15.f; o[0]=(p>>8&15)/15.f; o[1]=(p>>4&15)/15.f; o[2]=(p&15)/15.f; } }
static void tri(const Tri* t,int glass_) { const V*a=t->v,*b=a+1,*c=a+2; float ar=(b->x-a->x)*(c->y-a->y)-(c->x-a->x)*(b->y-a->y); if (fabsf(ar)<1e-6f) return; float x0=fminf(a->x,fminf(b->x,c->x)),x1=fmaxf(a->x,fmaxf(b->x,c->x)),y0=fminf(a->y,fminf(b->y,c->y)),y1=fmaxf(a->y,fmaxf(b->y,c->y)); int X=x0<0?0:x0,Y=y0<0?0:y0,XX=x1>W0-1?W0-1:x1,YY=y1>H0-1?H0-1:y1;
	for (int y=Y;y<=YY;y++) for (int x=X;x<=XX;x++) { float px=x+.5f,py=y+.5f,w1=((px-a->x)*(c->y-a->y)-(c->x-a->x)*(py-a->y))/ar,w2=((b->x-a->x)*(py-a->y)-(px-a->x)*(b->y-a->y))/ar,w0=1-w1-w2; if (w0<-1e-5f||w1<-1e-5f||w2<-1e-5f) continue; float z=w0*a->z+w1*b->z+w2*c->z; int k=y*W0+x; if (z<zb[k]) continue; float i=1/z,q[4],r[4]; for (int e=0;e<4;e++) r[e]=w0*a->c[e]+w1*b->c[e]+w2*c->c[e];
		if (t->tex) { float u=(w0*a->u*a->z+w1*b->u*b->z+w2*c->u*c->z)*i*(8<<t->us)-.5f,v=(w0*a->v*a->z+w1*b->v*b->z+w2*c->v*c->z)*i*(8<<t->vs)-.5f; int iu=floorf(u),iv=floorf(v); float fu=u-iu,fv=v-iv,p[4][4]; for (int e=0;e<4;e++) texel(t,iu+(e&1),iv+(e>>1),p[e]); for (int e=0;e<4;e++) { q[e]=(p[0][e]*(1-fu)+p[1][e]*fu)*(1-fv)+(p[2][e]*(1-fu)+p[3][e]*fu)*fv; r[e]*=q[e]; } }
		if (t->fog&&!nofog) { float f=(i-hz0)/(hz1-hz0); f=f<0?0:f>1?1:f; r[0]+=((hzc>>16&255)/255.f-r[0])*f; r[1]+=((hzc>>8&255)/255.f-r[1])*f; r[2]+=((hzc&255)/255.f-r[2])*f; }
		float* o=fb+k*4; if (t->hold) { o[0]=o[1]=o[2]=o[3]=0; zb[k]=z; } else if (!glass_) { o[0]=r[0]; o[1]=r[1]; o[2]=r[2]; o[3]=1; zb[k]=z; } else { float A=r[3],sa=t->src==1?1:A,da=t->dst==1?1:1-A; for (int e=0;e<3;e++) { o[e]=r[e]*sa+o[e]*da; if (o[e]>1) o[e]=1; } o[3]=fmaxf(o[3],0)+(1-o[3])*A; } } }
void ta(u32* q) { static u32 h[4]; static V s[2]; static int n; if ((size_t)q>=0xE1000000u) return; u32 k=q[0]>>29; float* f=(float*)q; if (k==4) { memcpy(h,q,16); n=0; return; } if (k!=7) return; int list=h[0]>>24&7; if (list==1) return;
	V v; v.x=f[1]*(SX*3)+(96+OFF)*3; v.y=f[2]*(SH/480.f*3); v.z=f[3]; if (h[0]&1) { W a; a.u[0]=q[4]&0xffff0000; v.u=a.f[0]; a.u[0]=q[4]<<16; v.v=a.f[0]; } else v.u=f[4],v.v=f[5]; u32 c=q[6]; v.c[0]=(c>>16&255)/255.f; v.c[1]=(c>>8&255)/255.f; v.c[2]=(c&255)/255.f; v.c[3]=(c>>24)/255.f;
	if (n>=2&&((mask|hold)>>sect&1)) { Tri t={{s[0],s[1],v}}; t.hold=!(mask>>sect&1); if (t.hold&&list) goto skip; t.tex=(h[0]&8)?(h[3]&0x1FFFFF)<<3:0; t.fmt=h[3]>>27&7; t.lin=h[3]>>26&1; t.us=h[2]>>3&7; t.vs=h[2]&7; t.src=h[2]>>29; t.dst=h[2]>>26&7; t.fog=(h[2]>>22&3)==0; if (list==0) tri(&t,0); else { if (nglass==capg) glassl=realloc(glassl,(capg=capg*2+1000)*sizeof*glassl); t.d=(s[0].z+s[1].z+v.z)/3; glassl[nglass++]=t; } }
	skip: s[0]=s[1]; s[1]=v; n++; if (q[0]>>28&1) n=0; }
static int far_first(const void* a,const void* b) { float x=((Tri*)a)->d,y=((Tri*)b)->d; return x<y?-1:x>y?1:a<b?-1:1; }
/* bit 31 of the holdout: light falls on the figure, but is not a part of it */
static void done(void) { static float* sa; if (hold>>31) { if (!sa) sa=malloc(W0*H0*4); for (int i=0;i<W0*H0;i++) sa[i]=fb[i*4+3]; } qsort(glassl,nglass,sizeof*glassl,far_first); for (int i=0;i<nglass;i++) tri(glassl+i,1); if (hold>>31) for (int i=0;i<W0*H0;i++) if ((fb[i*4+3]=sa[i])==0) fb[i*4]=fb[i*4+1]=fb[i*4+2]=0; }
static void map(size_t a,size_t n) { if (mmap((void*)a,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0)==MAP_FAILED) exit(9); }
static void map(size_t,size_t);
static short path[48*3]; static void anchor(int k,float x,float y,float z,float size) { float X,Y,i; if (!spot(x,y,z,&X,&Y,&i)) { path[k*3+2]=0; return; } path[k*3]=(X*SX+OFF)*16; path[k*3+1]=Y*(SH/480.f)*16; float s=zoom*i*SX*size*256; path[k*3+2]=s>32767?32767:s; }
static void one(int part,float T) { sq=(vu32*)0xE0000000u; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); }
#define D 3
static void out(FILE* f) { int w=W0/D,h=H0/D; for (int y=0;y<h;y++) for (int x=0;x<w;x++) { float o[4]={0}; for (int j=0;j<D;j++) for (int i=0;i<D;i++) { float* p=fb+((y*D+j)*W0+x*D+i)*4; for (int e=0;e<3;e++) o[e]+=p[e]*p[3]; o[3]+=p[3]; } unsigned char q[4]; for (int e=0;e<3;e++) q[e]=o[3]>0?fminf(255,o[e]/o[3]*255+.5f):0; q[3]=fminf(255,o[3]/(D*D)*255+.5f); fwrite(q,1,4,f); } }
static void clear(void) { memset(fb,0,W0*H0*16); memset(zb,0,W0*H0*4); nglass=0; }
int main(int c,char** v) { map(0xE0000000u,0x2000000); map(0xA4000000u,0x800000); map(0xA05F0000u,0x20000); W0=PW*3; H0=SH*3; fb=calloc(W0*H0,16); zb=calloc(W0*H0,4); textures(); clay_start(); ambient=24; fogged=2u<<22; int part=atoi(v[1]); char n[300];
	if (part>3) { snprintf(n,300,"%s/page%d.rgba",v[2],part); FILE* f=fopen(n,"wb"); mask=~0u; nowords=1; skin=SKIN_T(7); if (part==4) intro(0); else results(400); done(); out(f); fclose(f); return 0; }
	if (part==-1) { /* seats, and figures that the game places itself: 5 loudspeakers, 4 cats from behind, a tooth */
		snprintf(n,300,"%s/things.rgba",v[2]); FILE* f=fopen(n,"wb"); mask=~0u; ambient=24; for (int k=0;k<11;k++) { clear(); sq=(vu32*)0xE0000000u; if (k<5) { nofog=1; LX=.42f; LY=.72f; LZ=-.55f; lights(.42f,.26f,.40f,1,.86f,.72f); zoom=1600; view(0,2.2f,-12,0,.02f,0); Pose p=placed(0,0,0,(k-2)*.042f,2.4f); p.m[4]=((k*2)%5-2)*.055f*2.4f; amp(&p,.42f,1); } else { zoom=1600; LX=.2f; LY=.78f; LZ=-.6f; int pit=k<9; if (pit) lights(.16f,.08f,.18f,.8f,.5f,.42f); else lights(.13f,.07f,.17f,.62f,.42f,.40f); view(0,1.5f,-6,0,.03f,0); Pose p=placed(0,-.2f,0,.5f+(k&1?.04f:-.04f),.72f),q; turned(&q,&p,0,0,0,.04f,0,0,1); q.m[0]=-q.m[0]; q.m[4]=-q.m[4]; q.m[8]=-q.m[8]; model(back1,&q,SKIN_T(k<7?0:k-6),5,0); } out(f); } fclose(f);
		snprintf(n,300,"%s/seats.s16",v[2]); f=fopen(n,"wb"); mask=0; one(CROWD,0); for (int i=0;i<seats;i++) { float X,Y,z; if (!spot(seat[i][0],seat[i][1]+.05f,seat[i][2],&X,&Y,&z)) continue; short q[4]={(X*SX+OFF)*16,Y*(SH/480.f)*16,1/z*256,0}; fwrite(q,2,4,f); } fclose(f);
		snprintf(n,300,"%s/tongue.rgb",v[2]); f=fopen(n,"wb"); for (int y=0;y<256;y++) for (int x=0;x<256;x++) { u16 p=*(u16*)(size_t)(VR+TX_TONGUE+twid(x,y)*2); unsigned char q[3]={(p>>11)*255/31,(p>>5&63)*255/63,(p&31)*255/31}; fwrite(q,1,3,f); } fclose(f); return 0; }
	struct { char n[40]; unsigned m,h; int every,first,last,row; float trav; FILE* f; } L[64]; int nl=0; FILE* l=fopen(v[3],"r"); while (nl<64&&fscanf(l,"%39s %x %x %d %d %d %f %d",L[nl].n,&L[nl].m,&L[nl].h,&L[nl].every,&L[nl].first,&L[nl].last,&L[nl].trav,&L[nl].row)==8) { snprintf(n,300,"%s/%s.rgba",v[2],L[nl].n); L[nl].f=fopen(n,"wb"); nl++; }
	snprintf(n,300,"%s/path.s16",v[2]); FILE* pf=fopen(n,"wb"); snprintf(n,300,"%s/cam.f32",v[2]); FILE* cf=fopen(n,"wb"); rs=7; memset(&g,0,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f);
	for (step=0;step<600;step++) { float T=(int)step/60.f; int any=0; step_=step; if (!(step&1)) liveside^=1; mask=0; memset(path,0,sizeof path); one(part,T); fwrite(path,1,sizeof path,pf); { float q[12]; for (int i=0;i<12;i++) q[i]=i<4?VP[i]*SX+OFF*VP[8+i]:i<8?VP[i]*(SH/480.f):VP[i]; fwrite(q,4,12,cf); }
		for (int k=0;k<nl;k++) if ((int)step>=L[k].first&&(int)step<=L[k].last&&(step-L[k].first)%L[k].every==0) { clear(); mask=L[k].m; hold=L[k].h; rowpick=L[k].row; trav=L[k].trav; one(part,T); sect=10; glass(part,T); done(); out(L[k].f); trav=-1; rowpick=-1; hold=0; mask=0; }
		logic(part); if (part==BATTLE) fire(step&1); }
	return 0; }
