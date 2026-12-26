/* dcr.c : draws the Dreamcast benchmark's scenes on this computer, whole or single layers with a clear background */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <sys/mman.h>
#include <unistd.h>
#include <pthread.h>
#undef memset
static int mark_,own_,OWNMAP;
#define CONSOLE "TURBOGRAFX-16"
#define FOOT 1.0f
static void hook(int,float,float,float);
#include "game.h"
static float hk[100][3]; static void hook(int id,float x,float y,float z) { float X,Y,i; if (spot(x,y,z,&X,&Y,&i)) { hk[id][0]=X; hk[id][1]=Y; hk[id][2]=i; } else hk[id][2]=0; }
static void hook2(int id,float x,float y,float z,float l) { float X,Y,i; hk2[id][2]=0; if (spot(x,y,z,&X,&Y,&i)) { hk2[id][0]=X; hk2[id][1]=Y; hk2[id][2]=i; hk2[id][3]=l; } }
static float VW=640,XO=0,VH=480,YO=0;
static int W0=1024,H0=960,OW=256,OH=240; static u32 mask=~0u,hold=0; static int shadow_on=1;
typedef struct { float x,y,iz,u,v; float c[4]; } V;
typedef struct { V v[3]; u32 isp,tsp,tcw,pcw; int hold,seq,own,lay; float key; } Tri;
static float RX[300],RY[300]; static Tri* T_; static int nT,cT; typedef struct { float p[3][3]; int vol; } ST; static ST st[8000]; static int nS,vol; static u32 cur[4]; static int curtype=-1; static V strip[3]; static int nstrip; static u32 half_[8]; static int halfn;
static float sf(u32 h) { union { u32 u; float f; } q; q.u=h<<16; return q.f; }
static void packet(const void* q) { if ((u32)q>=0xE1000000u) return; const u32* d=q; const float* f=q;
	if (halfn) { ST* t=st+nS++; const float* a=(float*)half_; t->p[0][0]=a[1]; t->p[0][1]=a[2]; t->p[0][2]=a[3]; t->p[1][0]=a[4]; t->p[1][1]=a[5]; t->p[1][2]=a[6]; t->p[2][0]=a[7]; t->p[2][1]=f[0]; t->p[2][2]=f[1]; t->vol=vol; halfn=0; return; }
	int type=d[0]>>29; if (type==0) { curtype=-1; return; }
	if (type==4) { int list=d[0]>>24&7; curtype=list; if (list==1) { if (d[1]) vol++; return; } cur[0]=d[0]; cur[1]=d[1]; cur[2]=d[2]; cur[3]=d[3]; nstrip=0; return; }
	if (type==7&&curtype==1) { memcpy(half_,d,32); halfn=1; return; }
	if (type==7) { V v; v.x=f[1]; v.y=f[2]; v.iz=f[3]; if (cur[0]&1) { v.u=sf(d[4]>>16); v.v=sf(d[4]&0xffff); } else { v.u=f[4]; v.v=f[5]; } for (int i=0;i<4;i++) v.c[i]=(d[6]>>(i==3?24:16-8*i)&255)/255.f;
		if (nstrip>=2) { strip[2]=v; if (((mask|hold)>>mark_)&1) { if (nT==cT) T_=realloc(T_,(cT=cT?cT*2:4096)*sizeof(Tri)); Tri* t=T_+nT; memcpy(t->v,strip,sizeof strip); t->isp=cur[1]; t->tsp=cur[2]; t->tcw=cur[3]; t->pcw=cur[0]; t->hold=!(mask>>mark_&1); t->seq=nT; t->own=own_; t->lay=mark_; t->key=(t->v[0].iz+t->v[1].iz+t->v[2].iz)/3; nT++; } strip[0]=strip[1]; strip[1]=strip[2]; } else strip[nstrip]=v; nstrip++; if (d[0]&0x10000000) nstrip=0; } }
static void tex(u32 tcw,int x,int y,int w,int h,float* o) { x&=w-1; y&=h-1; int a=(tcw&0x1fffff)*8; int s=(tcw>>26&1)?y*w+x:0; if (!(tcw>>26&1)) { int m=w<h?w:h; int l=0; while ((1<<l)<m) l++; s=(tw[y&(m-1)]|tw[x&(m-1)]<<1)+((h>w?y>>l:x>>l)<<(2*l)); } u16 v=((u16*)(VR+a))[s]; int f=tcw>>27&7; if (f==1) { o[0]=(v>>11)/31.f; o[1]=(v>>5&63)/63.f; o[2]=(v&31)/31.f; o[3]=1; } else { o[0]=(v>>8&15)/15.f; o[1]=(v>>4&15)/15.f; o[2]=(v&15)/15.f; o[3]=(v>>12)/15.f; } }
static int PIXELS; static float INK=1.12f; static u32* G_; static u8* TN; static int thin_; static u8* O; static float *Z,*C,*Sh; static float fog0,fog1,fogc[3];
static void fogset(void) { u32 c=P(0xB0); fogc[0]=(c>>16&255)/255.f; fogc[1]=(c>>8&255)/255.f; fogc[2]=(c&255)/255.f; }
static float fogat(float iz) { u32 b=P(0xB8); float scale=(b>>8)/128.f*(float)(1<<(b&255)); float w=iz*scale; if (w<1) w=1; if (w>255.99f) w=255.99f; int e=0; float m=w; while (m>=2) { m*=.5f; e++; } float fi=(m-1)*16; int i=(int)fi; u32 t=P(0x200+(e*16+i)*4); float fr=fi-i; return ((t>>8&255)*(1-fr)+(t&255)*fr)/255.f; }
static void raster(Tri* t,int trans,int y0,int y1) { float sx=W0/VW,sy=H0/VH; float X[3],Y[3]; for (int i=0;i<3;i++) { X[i]=(t->v[i].x+XO)*sx; Y[i]=(t->v[i].y+YO)*sy; if (!(fabsf(X[i])<1e6&&fabsf(Y[i])<1e6)) return; }
	float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if (fabsf(ar)<1e-6) return; float ia=1/ar; int xa=floorf(fminf(X[0],fminf(X[1],X[2]))),xb=ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))),ya=floorf(fminf(Y[0],fminf(Y[1],Y[2]))),yb=ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))); if (xa<0) xa=0; if (ya<y0) ya=y0; if (xb>W0) xb=W0; if (yb>y1) yb=y1;
	int textured=t->pcw>>3&1,us=8<<(t->tsp>>3&7),vs=8<<(t->tsp&7),src=t->tsp>>29,dst=t->tsp>>26&7,fog=(t->tsp>>22&3)==0,shd=t->pcw>>7&1; int usea=t->tsp>>20&1;
	for (int y=ya;y<yb;y++) { float py=y+.5f; for (int x=xa;x<xb;x++) { float px=x+.5f; float b=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))*ia,c=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))*ia,a=1-b-c; if (a<0||b<0||c<0) continue; float iz=a*t->v[0].iz+b*t->v[1].iz+c*t->v[2].iz; int k=y*W0+x; if (iz<Z[k]) continue; 
		if (t->hold) { if (!trans) { Z[k]=iz; C[k*4]=C[k*4+1]=C[k*4+2]=C[k*4+3]=0; Sh[k]=0; } continue; }
		float w=1/iz,wa=a*t->v[0].iz*w,wb=b*t->v[1].iz*w,wc=c*t->v[2].iz*w,o[4]; for (int i=0;i<4;i++) o[i]=wa*t->v[0].c[i]+wb*t->v[1].c[i]+wc*t->v[2].c[i];
		if (textured) { float tx_[4]; u32 tx=(t->tcw&0x1fffff)<<3; float u=(wa*t->v[0].u+wb*t->v[1].u+wc*t->v[2].u)*us-.5f,v=(wa*t->v[0].v+wb*t->v[1].v+wc*t->v[2].v)*vs-.5f; int iu=floorf(u),iv=floorf(v); float fu=u-iu,fv=v-iv,q[4][4]; int cu=t->tsp>>16&1,cv=t->tsp>>15&1; 
			if (t->tcw==0) {} 
			#define CL(z,m,e) ((e)?((z)<0?0:(z)>=(m)?(m)-1:(z)):(z)) /* stopped at its edge, where the game asks for it */
			for (int i=0;i<4;i++) tex(t->tcw,CL(iu+(i&1),us,cu),CL(iv+(i>>1),vs,cv),us,vs,q[i]); for (int i=0;i<4;i++) { float m=(q[0][i]*(1-fu)+q[1][i]*fu)*(1-fv)+(q[2][i]*(1-fu)+q[3][i]*fu)*fv; tx_[i]=m; } if (PIXELS) { if (tx==TX_SMOKE) continue; if (tx==TX_GLOW) tx_[3]=tx_[3]>.22f?.55f:0; if (tx==TX_LID||tx==TX_LITTLE||tx==TX_FONT) tx_[3]=tx_[3]>.5f; if (tx>=TX_FIRE&&tx<TX_LIVE(0)) for (int i=0;i<4;i++) tx_[i]=floorf(tx_[i]*3+.5f)/3; float m=fmaxf(o[0],fmaxf(o[1],o[2])),q_=m<.42f?.36f:m<.7f?.62f:m<.93f?.86f:1; if (m>.001f&&!trans) for (int i=0;i<3;i++) o[i]*=q_/m; } for (int i=0;i<4;i++) if (i<3) o[i]*=tx_[i]; else o[3]=trans?(usea?o[3]:1)*tx_[3]:1; }
		if (fog) { float g=fogat(iz); if (PIXELS) g=floorf(g*3+.5f)/3; for (int i=0;i<3;i++) o[i]+=(fogc[i]-o[i])*g; }
		if (!trans) { Z[k]=iz; C[k*4]=o[0]; C[k*4+1]=o[1]; C[k*4+2]=o[2]; C[k*4+3]=1; Sh[k]=shd; O[k]=t->own; G_[k]=t->tcw*31+t->lay+1; TN[k]=thin_&&t->lay==4; }
		else { float A=o[3]; if (t->own&&A>.3f) O[k]=t->own; for (int i=0;i<3;i++) C[k*4+i]=dst==1?C[k*4+i]+o[i]*(src==4?A:1):C[k*4+i]*(1-A)+o[i]*A; if (dst!=1) C[k*4+3]=C[k*4+3]*(1-A)+A; } } } }
static int cmp(const void* a,const void* b) { const Tri* x=*(Tri*const*)a,*y=*(Tri*const*)b; return x->key<y->key?-1:x->key>y->key?1:x->seq-y->seq; }
static Tri** ord_; static int nord;
static void* band_(void* q) { int n=(int)q,y0=H0*n/4,y1=H0*(n+1)/4; for (int i=0;i<nT;i++) if ((T_[i].pcw>>24&7)==0) raster(T_+i,0,y0,y1);
	if (shadow_on&&nS) { float sx=W0/VW,sy=H0/VH; u8* par=calloc(W0*(y1-y0),1); for (int a=0;a<nS;) { int b=a; int xl_=W0,xh=0,yl=y1,yh=y0; for (;b<nS&&st[b].vol==st[a].vol;b++) { float X[3],Y[3]; for (int i=0;i<3;i++) { X[i]=(st[b].p[i][0]+XO)*sx; Y[i]=(st[b].p[i][1]+YO)*sy; } float ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]); if (fabsf(ar)<1e-6||!(fabsf(ar)<1e12)) continue; float ia=1/ar; int xa=floorf(fminf(X[0],fminf(X[1],X[2]))),xb=ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))),ya=floorf(fminf(Y[0],fminf(Y[1],Y[2]))),yb=ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2]))); if (xa<0) xa=0; if (ya<y0) ya=y0; if (xb>W0) xb=W0; if (yb>y1) yb=y1; if (xa<xl_) xl_=xa; if (xb>xh) xh=xb; if (ya<yl) yl=ya; if (yb>yh) yh=yb;
			for (int y=ya;y<yb;y++) for (int x=xa;x<xb;x++) { float px=x+.5f,py=y+.5f,B=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))*ia,c=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))*ia,A=1-B-c; if (A<0||B<0||c<0) continue; if (A*st[b].p[0][2]+B*st[b].p[1][2]+c*st[b].p[2][2]>Z[y*W0+x]) par[(y-y0)*W0+x]^=1; } }
			for (int y=yl;y<yh;y++) for (int x=xl_;x<xh;x++) if (par[(y-y0)*W0+x]) { par[(y-y0)*W0+x]=0; if (Sh[y*W0+x]==1) Sh[y*W0+x]=2; } a=b; }
		free(par); for (int k=y0*W0;k<y1*W0;k++) if (Sh[k]==2) for (int i=0;i<3;i++) C[k*4+i]*=120/256.f; }
	for (int i=0;i<nord;i++) raster(ord_[i],1,y0,y1); return 0; }
static void clearlist(void) { nT=nS=0; vol=0; halfn=0; curtype=-1; nstrip=0; }
/* every material gets one colour */
static void avg(u16* t,int x0,int y0,int w,int h,int st,int tw_) { long r=0,g_=0,b=0; for (int p=0;p<2;p++) { u16 c=r/(w*h)<<11|g_/(w*h)<<5|b/(w*h); for (int y=y0;y<y0+h;y++) for (int x=x0;x<x0+w;x++) { u16* q=t+(tw_?(tw[y]|tw[x]<<1):y*st+x); if (p) *q=c; else { r+=*q>>11; g_+=*q>>5&63; b+=*q&31; } } if (!p&&0) break; if (!p) continue; } }
static u16 sc_(u16 c,float k) { int r=(c>>11)*k,g_=(c>>5&63)*k,b=(c&31)*k; return (r>31?31:r)<<11|(g_>63?63:g_)<<5|(b>31?31:b); }
static void plain_(void) { u16* M=(u16*)0xA4000000ul; for (int s=0;s<8;s++) { u16* t=M+TX_SKIN(s)/2; avg(t,0,0,128,128,256,1); for (int c=0;c<24;c++) if (c!=EYE) avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); else avg(t,(c&7)*32,128+(c>>3)*32,32,32,256,1); }
	avg(M+TX_TONGUE/2,0,0,256,256,256,1); avg(whole[5],0,0,256,512,256,0);
	u16 p=c565(.52f,.33f,.26f),q=c565(.26f,.17f,.14f); for (int y=0;y<256;y++) for (int x=0;x<256;x++) M[TX_FLOOR/2+(tw[y]|tw[x]<<1)]=(y&31)<3?q:p;
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { int row=y>>4,off=(row&1)*16,j=(y&15)<3||((x+off)&31)<3; u16 c=j?c565(.17f,.12f,.12f):((x+off>>5)*5+row*3)%7==0?c565(.44f,.21f,.18f):c565(.58f,.27f,.24f); whole[4][y*256+x]=whole[4][65536+y*256+x]=M[TX_WALL/2+(tw[y]|tw[x]<<1)]=c; }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static const int cy[2]={64,176},rr[2]={38,66}; u16 c=c565(.17f,.12f,.18f); for (int k=0;k<2;k++) { float dx=x-128,dy=y-cy[k],d=fsqrt_(dx*dx+dy*dy)/rr[k]; if (d<1) c=d>.8f?c565(.62f,.55f,.62f):d>.36f?c565(.27f,.22f,.28f):c565(.5f,.44f,.5f); } if (x<9||y<9||x>246||y>246) c=c565(.42f,.32f,.38f); M[TX_AMP/2+(tw[y]|tw[x]<<1)]=c; }
	for (int s=0;s<4;s++) for (int y=0;y<256;y++) for (int x=0;x<256;x++) { static u16 row[4][256]; if (!x) { int b=y/32*32+16; long r=0,g_=0,bl=0; for (int i=0;i<256;i++) { u16 c=M[TX_SKY(s)/2+(tw[b]|tw[i]<<1)]; if (y%32) c=row[s][0]; r+=c>>11; g_+=c>>5&63; bl+=c&31; } row[s][0]=r/256<<11|g_/256<<5|bl/256; } whole[s][y*256+x]=whole[s][65536+y*256+x]=M[TX_SKY(s)/2+(tw[y]|tw[x]<<1)]=row[s][0]; } }
static int ground_(u32 o) { u32 t[3]={T565(TX_TONGUE),T565(TX_FLOOR),T565(TX_WALL)}; for (int l=0;l<25;l++) for (int k=0;k<3;k++) if (o==t[k]*31+l+1) return 1; return 0; }
/* pixel art: every point takes the colour most of it shows; a dark line around what stands in front */
static void outplain(FILE* f) { int fx=W0/OW,fy=H0/OH,n=fx*fy; u8* o=malloc(OW*OH*4),*e=calloc(OW*OH,1),*gr=malloc(OW*OH),*ow=malloc(OW*OH); float* z=malloc(OW*OH*4);
	for (int y=0;y<OH;y++) { int ox=lroundf(RX[y]*fx),oy=lroundf(RY[y]*fy); for (int x=0;x<OW;x++) { int at[64],best=-1,bi=0; for (int j=0;j<fy;j++) for (int i=0;i<fx;i++) { int yy=y*fy+j+oy,xx=x*fx+i+ox; yy=yy<0?0:yy>=H0?H0-1:yy; xx=xx<0?0:xx>=W0?W0-1:xx; at[j*fx+i]=yy*W0+xx; } for (int i=0;i<n;i++) { int m=0; for (int j=0;j<n;j++) { float d=0; for (int k=0;k<3;k++) d+=fabsf(C[at[i]*4+k]-C[at[j]*4+k]); m+=d<.06f; } if (TN[at[i]]) m=m*5; else if (O[at[i]]) m=m*3/2; else if (G_[at[i]]&&!ground_(G_[at[i]])) m=m*5/4; if (m>best) { best=m; bi=at[i]; } } int p=y*OW+x; for (int k=0;k<3;k++) { float v=C[bi*4+k]; o[p*4+k]=v>1?255:(int)(v*255+.5f); } o[p*4+3]=255; z[p]=Z[bi]; gr[p]=TN[bi]||ground_(G_[bi]); /* no line around the strings, they are lines themselves */ ow[p]=O[bi]; } }
	u8* ow2=malloc(OW*OH); memcpy(ow2,ow,OW*OH); for (int y=0;y<OH;y++) for (int x=0;x<OW;x++) { int p=y*OW+x; float bz=0; for (int k=0;k<4;k++) { int X=x+(k==0)-(k==1),Y_=y+(k==2)-(k==3),r=Y_*OW+X; if (X<0||Y_<0||X>=OW||Y_>=OH) continue; if (!gr[r]&&z[r]>.0003f&&z[r]>z[p]*INK&&z[r]>bz) { e[p]=1; bz=z[r]; ow2[p]=ow[r]; } } }
	for (int i=0;i<OW*OH;i++) { if (e[i]&&INK<50) { o[i*4]=10; o[i*4+1]=4; o[i*4+2]=14; } if (OWNMAP) o[i*4+3]=ow2[i]; } fwrite(o,OW*4,OH,f); free(o); free(e); free(gr); free(ow); free(ow2); free(z); }
static void finishpic(FILE* o) { if (!Z) { Z=malloc(W0*H0*4); O=malloc(W0*H0); G_=malloc(W0*H0*4); TN=malloc(W0*H0); C=malloc(W0*H0*16); Sh=malloc(W0*H0*4); } for (int i=0;i<W0*H0;i++) { Z[i]=0; Sh[i]=0; O[i]=0; G_[i]=0; TN[i]=0; } bzero(C,W0*H0*16); fogset(); ord_=realloc(ord_,(nT+1)*sizeof*ord_); nord=0; for (int i=0;i<nT;i++) if ((T_[i].pcw>>24&7)==2) ord_[nord++]=T_+i; qsort(ord_,nord,sizeof*ord_,cmp); pthread_t p[4]; for (int i=0;i<4;i++) pthread_create(p+i,0,band_,(void*)i); for (int i=0;i<4;i++) pthread_join(p[i],0);
	if (PIXELS) { outplain(o); return; }
	int fx=W0/OW,fy=H0/OH; u8* out=malloc(OW*OH*4); for (int y=0;y<OH;y++) { int ox=lroundf(RX[y]*fx),oy=lroundf(RY[y]*fy); for (int x=0;x<OW;x++) { float s[4]={0}; for (int j=0;j<fy;j++) for (int i=0;i<fx;i++) { int yy=y*fy+j+oy,xx=x*fx+i+ox; yy=yy<0?0:yy>=H0?H0-1:yy; xx=xx<0?0:xx>=W0?W0-1:xx; float* c=C+(yy*W0+xx)*4; for (int k=0;k<4;k++) s[k]+=c[k]>1?1:c[k]; } for (int k=0;k<4;k++) out[(y*OW+x)*4+k]=(int)(s[k]/(fx*fy)*255+.5f); if (OWNMAP) { int b=0,bn=0; for (int j=0;j<fy;j++) for (int i=0;i<fx;i++) { int o=O[(y*fy+j)*W0+x*fx+i],n=0; if (!o) continue; for (int v=0;v<fy;v++) for (int u=0;u<fx;u++) n+=O[(y*fy+v)*W0+x*fx+u]==o; if (n>bn) bn=n,b=o; } if (bn*4<fx*fy) b=0; out[(y*OW+x)*4+3]=b; } } } fwrite(out,OW*4,OH,o); free(out); }
static void setup_(void) { int fd=memfd_create("vram",0); ftruncate(fd,0x1000000); if (mmap((void*)0xA4000000,0x1000000,3,MAP_SHARED|MAP_FIXED,fd,0)==MAP_FAILED||mmap((void*)0xE1000000,0x1000000,3,MAP_SHARED|MAP_FIXED,fd,0)==MAP_FAILED||mmap((void*)0xE0000000,0x1000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0)==MAP_FAILED||mmap((void*)0xA05F0000,0x20000,3,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED,-1,0)==MAP_FAILED) { perror("mmap"); exit(1); } textures(); clay_start(); }
static float wp[300][3],D_[300]; static int nref,TL;
static void unproject(int n) { nref=n; for (int y=0;y<n;y++) { if (D_[y]<=0) continue; float X=320,Y=(y+.5f)*480.f/n,d=D_[y],b[3]={X*d-VP[3],Y*d-VP[7],d-VP[11]},m[3][3]; for (int i=0;i<3;i++) for (int j=0;j<3;j++) m[i][j]=VP[i*4+j]; float de=m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1])-m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])+m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]); for (int k=0;k<3;k++) { float q[3][3]; memcpy(q,m,sizeof q); for (int i=0;i<3;i++) q[i][k]=b[i]; wp[y][k]=(q[0][0]*(q[1][1]*q[2][2]-q[1][2]*q[2][1])-q[0][1]*(q[1][0]*q[2][2]-q[1][2]*q[2][0])+q[0][2]*(q[1][0]*q[2][1]-q[1][1]*q[2][0]))/de; } } }
/* D below 0: as much as line -D-1 moves, times the part that is given in E */
static float E_[300]; static void follow(float* x,float* y) { for (int i=0;i<nref;i++) if (D_[i]>0) { float X=320,Y=0,z; spot(wp[i][0],wp[i][1],wp[i][2],&X,&Y,&z); x[i]=(X-320)*.4f; y[i]=(Y-(i+.5f)*480.f/nref)*nref/480.f; } for (int i=0;i<nref;i++) if (D_[i]<=0) { int k=(int)-D_[i]-1; x[i]=x[k]*E_[i]; y[i]=y[k]*E_[i]; } }
#ifndef DRIVER
/* dcr PART FIRST LAST EVERY W H SS [mask[:hold[:shadow]]]... : for each of these steps a picture for every list of layers, raw RGBA (colour already times alpha).
   PART 4: title, 5: results. Environment: LOOP=n FIXT=t ONLY=i WIDE=points more on both sides HOOK=file with the places of things (float32: 100x3, 300x4 a step, every step) */
#define ENV(n,d) (getenv(n)?atof(getenv(n)):d)
int main(int c,char** v) { setup_(); PIXELS=getenv("PLAIN")?atoi(getenv("PLAIN")):0; if (getenv("INK")) INK=atof(getenv("INK")); if (PIXELS) plain_(); int part=atoi(v[1]); thin_=part==0||part==3; int a=atoi(v[2]),b=atoi(v[3]),e=atoi(v[4]); OW=atoi(v[5]); OH=atoi(v[6]); int ss=atoi(v[7]); W0=OW*ss; H0=OH*ss; LOOP=ENV("LOOP",0)>0; LOOPN=ENV("LOOP",2); LOOPB=ENV("LOOPB",0); FIXT=ENV("FIXT",-1); ONLY=ENV("ONLY",-1); { float w=ENV("WIDE",0); XO=w*2.5f; VW=640+5*w; WIDER=w*.12f; w=ENV("TALL",0); TL=w; YO=0; VH=480+4*w; } FILE* hf=getenv("HOOK")?fopen(getenv("HOOK"),"wb"):0; float spd=ENV("TRAVEL",0);
	NOSHAKE=ENV("NOSHAKE",0); OWNMAP=ENV("OWNMAP",0); NOTEXT=ENV("NOTEXT",0); FILE* lf=0; if (getenv("DEPTH")) { FILE* q=fopen(getenv("DEPTH"),"rb"); fread(D_,4,240,q); fread(E_,4,240,q); fclose(q); float ft=FIXT; FIXT=ENV("REF",5); mask=0; step=0; show(part); unproject(240); FIXT=ft; if (getenv("LINES")) lf=fopen(getenv("LINES"),"wb"); }
	step=0; rs=7; bzero(&g,sizeof g); for (int i=0;i<24;i++) g.s[i]=fsin(i*.37f);
	for (int s=0;s<=b;s++) { if (part<4) { logic(part); if (part==BATTLE) { fire(step&1); } } int want=s>=a&&(s-a)%e==0; int n=c>8?c-8:1; for (int q=0;q<n;q++) { mask=~0u; hold=0; shadow_on=1; if (c>8) { char* t=v[8+q]; mask=strtoul(t,&t,0); if (*t==':') hold=strtoul(t+1,&t,0); if (*t==':') shadow_on=atoi(t+1); }
		if (!want&&!hf&&!lf&&!(part<4&&s>=a-2)) { if (part<4&&!q) liveside^=!(step&1); continue; }
		clearlist(); mark_=0; if (part==4) intro(s); else if (part==5) results(s); else { if (q) liveside^=!(step&1); show(part); } if (nref) { float x[300],y[300]; follow(x,y); if (lf&&!q) { fwrite(x,4,240,lf); fwrite(y,4,240,lf); } if (!lf) { for (int i=0;i<OH;i++) { int k=i; k=k<0?0:k>239?239:k; RX[i]=x[k]; RY[i]=y[k]; } } } if (want) finishpic(stdout); if (hf&&q==0) { fwrite(hk,1,sizeof hk,hf); fwrite(hk2,1,sizeof hk2,hf); } } if (part<4) step++; } if (hf) fclose(hf); if (lf) fclose(lf); return 0; }
#endif
