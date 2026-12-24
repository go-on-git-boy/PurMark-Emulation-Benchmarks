/* Sega Model 3 (step 2.1): PowerPC 603e at 166 MHz, two Real3D Pro-1000 chips, own work */
#include "g.h"
/* pictures by number: 4 tree, 7 water, 8 smoke, 9 letters */
static inline void out32(u32 a,u32 v) { __asm__ volatile("stwbrx %0,0,%1"::"r"(v),"r"(a):"memory"); }
static inline u32 count(void) { u32 v; __asm__ volatile("mftb %0":"=r"(v)); return v; }
static inline u32 bits(float f) { union { float f; u32 u; } x; x.f=f; return x.u; }
#define B(a) (*(volatile u8*)(a))
float sqrtf(float x) { double y,h=x*.5; if (x<=0) return 0; __asm__("frsqrte %0,%1":"=d"(y):"d"((double)x)); y*=1.5-h*y*y; y*=1.5-h*y*y; y*=1.5-h*y*y; y*=1.5-h*y*y; return (float)(x*y); }
/* ---- time: the interrupt counts the pictures of the screen, the processor's clock measures between them. 57.524 pictures a second */
#define PICTURE 17384u
static volatile u32 beats,beatat; static float percount;
void beat(void) { B(0xF0100018)=2; __asm__ volatile("eieio"); beatat=count(); ++beats; }
u32 stage_time(void) { u32 b,at,c; do { b=beats; at=beatat; c=count()-at; } while (b!=beats); c=(u32)(c*percount); return b*PICTURE+(c<PICTURE?c:PICTURE-1); }
void stage_idle(void) { }
const char* stage_name(void) { return "REAL3D"; }
/* ---- memory of the 3D chips. Counted in words: "low" 0 to FFFFF, "high" from 800000, polygons 0 to FFFFF
   low: 0 room for late writes to high, 4000 room for late writes of polygons, 80000 and C0000 the two pictures (matrices, then nodes)
   polygons: 0 and 1000 the colours of the models in each picture (a pointer to a model has no room for more), 2000 models, 60000 and B0000 what is new in each picture */
#define LOW 0x8C000000u
#define HIGH 0x8E000000u
#define POLY 0x98000000u
static int bank; static u32 models=0x2000,colours,poly,polyend,mats,nodes; enum { BACK,WORLD,FRONT,LAYERS }; static u32 list[LAYERS][4600]; static int nlist[LAYERS];
static u32 base(void) { return bank?0xC0000:0x80000; }
static int state,tex; static struct { u32 c; float from,to; } fog; static float light[4]={0,1,0,.42f};
void stage_light(float x,float y,float z,float soft) { light[0]=x; light[1]=y; light[2]=z; light[3]=soft; }
void stage_fog(u32 c,float from,float to) { fog.c=c; fog.from=from; fog.to=to; }
void stage_state(int id,int how) { tex=id; state=how; }
/* the head of a polygon, words 2 to 6 without normal and colour */
static u32 h1_,h3_,h4_,h5_,h6_; static void head(int smooth,u32 solid) { h1_=(smooth?8:0x20)|2; h3_=0xC0|3<<3|3; h4_=(tex&3)*256/32>>1; h5_=((tex&3)*256/32&1)<<7|(tex>>2)*8;
	h6_=((state&NOFOG)?0:16<<11)|0x400|(solid>=255?0x800000:(solid*32/255)<<18); if (tex==4) h6_|=0x80000000u; else if (tex==7||tex==8||tex==9) h6_|=7<<7|1; if (state&GLOW) h6_|=0x10000; }
static float front; /* letters and signs: each a little nearer than the one before */ static int pageback; static int layer(void) { return pageback?BACK:!(state&NODEPTH)?WORLD:tex==9?FRONT:BACK; }
/* a node of the drawing list */
static void node(int l,u32 matrix,u32 model,float scale,u32 colours) { u32 a=LOW+nodes*4; if (nlist[l]>=4600) return; out32(a,2|0x40|(colours?4:0)); out32(a+4,(bits(scale)&~3u)|3); out32(a+8,0); out32(a+12,(colours&0x1FFF)<<19|matrix); out32(a+16,0); out32(a+20,0); out32(a+24,0); out32(a+28,(colours>>13&15)<<28|1<<24|model); out32(a+32,(colours>>17&7)<<25|1<<24); out32(a+36,0x3E003E00); list[l][nlist[l]++]=nodes; nodes+=10; }
static u32 matrix(const float* m) { static const u8 O[12]={9,10,11,0,3,6,1,4,7,2,5,8}; u32 a=LOW+(base()+mats*12)*4; int i; for (i=0;i<12;++i) out32(a+i*4,bits(m[O[i]])); return mats++; }
static s32 fixed(float v) { return (s32)(v*2048+(v<0?-.5f:.5f)); }
/* ---- models that stay */
static struct { u32 at; } made[64]; static int nmade=1;
static inline u32 tc(float s,float t) { return (u32)(s32)(s*2048.f)<<16|((u32)(s32)(t*2048.f)&0xFFFF); }
int stage_model(const P3* P,const u16* I,int ni,u32 solid) { int i,k,n; u32 a=models; head(1,solid); h1_&=~2u; made[nmade].at=a;
	for (i=0;i<ni;i+=n==4?6:3) { const P3* v[4]; float ux,uy,uz,wx,wy,wz,nx,ny,nz,l,s,t,A,K; const u16* q=I+i; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; v[0]=P+q[0]; v[1]=P+q[1]; v[2]=P+q[2]; v[3]=P+q[n==4?5:2];
		ux=v[1]->x-v[0]->x; uy=v[1]->y-v[0]->y; uz=v[1]->z-v[0]->z; wx=v[2]->x-v[0]->x; wy=v[2]->y-v[0]->y; wz=v[2]->z-v[0]->z; nx=uy*wz-uz*wy; ny=uz*wx-ux*wz; nz=ux*wy-uy*wx; l=sqrtf(nx*nx+ny*ny+nz*nz); if (l<1e-6f) continue;
		A=(v[1]->s-v[0]->s)*(v[2]->t-v[0]->t)-(v[2]->s-v[0]->s)*(v[1]->t-v[0]->t); if (A<0) A=-A; K=256*sqrtf(A/l)+1; l=1/l; s=t=1e9f; for (k=0;k<n;++k) { if (v[k]->s<s) s=v[k]->s; if (v[k]->t<t) t=v[k]->t; } s=(float)((s32)(s+64)-64); t=(float)((s32)(t+64)-64);
		{ u32 w=POLY+a*4,np=(u32)(325/K*16384); if (np>0xFFFFFF) np=0xFFFFFF; out32(w,n==4?0x40:0); out32(w+4,(u32)(s32)(nx*l*4194303.f)<<8|h1_|(i+(n==4?6:3)>=ni?4:0)); out32(w+8,(u32)(s32)(ny*l*4194303.f)<<8); out32(w+12,(u32)(s32)(nz*l*4194303.f)<<8|h3_); out32(w+16,h4_); out32(w+20,np<<8|h5_); out32(w+24,h6_); w+=28; a+=7;
			for (k=0;k<n;++k,w+=16,a+=4) { const P3* p=v[k]; out32(w,(u32)fixed(p->x)<<8|((s32)(p->nx*127)&255)); out32(w+4,(u32)fixed(p->y)<<8|((s32)(p->ny*127)&255)); out32(w+8,(u32)fixed(p->z)<<8|((s32)(p->nz*127)&255)); out32(w+12,tc(p->s-s,p->t-t)); } } }
	models=a; return nmade++; }
void stage_mesh(int id,const float* m,u32 c) { u32 a; float s; if (mats>=4000||(colours&0xFFF)>=0xFFF) return; a=colours++; out32(POLY+a*4,(c&255)<<16|(c&0xFF00)|(c>>16&255)); s=sqrtf(m[0]*m[0]+m[1]*m[1]+m[2]*m[2]); node(layer(),matrix(m),made[id].at,s,a); }
/* ---- what is new in every picture: points as the eye sees them already */
void stage_draw(const V* v,int nv,const u16* I,int ni) { int i,k,n; u32 start=poly,last=0,lw=0; float K=0,mid[2]; u32 other=0; head(0,255); if (state&(GLASS|GLOW)) h6_&=~0x800000u;
	for (i=0;i<ni;i+=n==4?6:3) { const u16* q=I+i; const V* p[4]; float ux,uy,uz,wx,wy,wz,nx,ny,nz,l,d,s,t; u32 L[4],top,c,w,np,al; n=i+6<=ni&&q[0]==q[3]&&q[2]==q[4]?4:3; p[0]=v+q[0]; p[1]=v+q[1]; p[2]=v+q[2]; p[3]=v+q[n==4?5:2];
		for (k=0;k<n;++k) if (p[k]->z>NEAR*.5f) break; if (k==n) continue;
		for (k=0;k<n;++k) if (p[k]->x<p[k]->z*.8f+.1f) break; if (k==n) continue; for (k=0;k<n;++k) if (p[k]->x>-p[k]->z*.8f-.1f) break; if (k==n) continue;
		ux=p[1]->x-p[0]->x; uy=p[1]->y-p[0]->y; uz=p[1]->z-p[0]->z; wx=p[2]->x-p[0]->x; wy=p[2]->y-p[0]->y; wz=p[2]->z-p[0]->z; nx=uy*wz-uz*wy; ny=uz*wx-ux*wz; nz=ux*wy-uy*wx; if (n==4) { ux=p[3]->x-p[0]->x; uy=p[3]->y-p[0]->y; uz=p[3]->z-p[0]->z; nx+=wy*uz-wz*uy; ny+=wz*ux-wx*uz; nz+=wx*uy-wy*ux; }
		d=nx*p[0]->x+ny*p[0]->y+nz*p[0]->z; if (d>0) { if (!(state&BOTHSIDES)) continue; nx=-nx; ny=-ny; nz=-nz; } l=nx*nx+ny*ny+nz*nz; if (l<1e-12f) continue; { double y; __asm__("frsqrte %0,%1":"=d"(y):"d"((double)l)); y*=1.5-.5*l*y*y; y*=1.5-.5*l*y*y; l=(float)y; }
		if (K==0) { float A=(p[1]->s-p[0]->s)*(p[2]->t-p[0]->t)-(p[2]->s-p[0]->s)*(p[1]->t-p[0]->t); if (A<0) A=-A; if (n==4) A*=2; K=256*sqrtf(A*l)+.5f; }
		s=t=1e9f; top=1; for (k=0;k<n;++k) { u32 o=p[k]->c,r=o&255,g=o>>8&255,b=o>>16&255,m=r>g?r:g; if (b>m) m=b; L[k]=m; if (m>=top) { top=m; } if (p[k]->s<s) s=p[k]->s; if (p[k]->t<t) t=p[k]->t; } s=(float)((s32)(s+4096)-4096); t=(float)((s32)(t+4096)-4096);
		c=p[0]->c; { u32 o=p[2]->c; al=(c>>24)+(o>>24)>>1; if (n==4&&!(state&GLOW)) { u32 e=p[1]->c,f=p[3]->c; c=(c>>2&0x3F3F3F)+(o>>2&0x3F3F3F)+(e>>2&0x3F3F3F)+(f>>2&0x3F3F3F); } } { u32 r=c&255,g=c>>8&255,b=c>>16&255,m=r>g?r:g; if (b>m) m=b; if (!m) m=1; if (m!=top) { r=r*top/m; g=g*top/m; b=b*top/m; } c=(r>255?255:r)<<24|(g>255?255:g)<<16|(b>255?255:b)<<8; }
		if (tex==9) { mid[0]=(p[0]->s+p[2]->s)*.5f; mid[1]=(p[0]->t+p[2]->t)*.5f; }
		if (poly+64>polyend) return; np=(u32)(325/K*16384); if (np>0xFFFFFF) np=0xFFFFFF; w=POLY+poly*4; lw=w+4; last=(u32)(s32)(nx*l*4194303.f)<<8|h1_; out32(w,n==4?0x40:0); out32(w+4,last); out32(w+8,(u32)(s32)(ny*l*4194303.f)<<8); out32(w+12,(u32)(s32)(nz*l*4194303.f)<<8|h3_); out32(w+16,c|h4_); out32(w+20,np<<8|h5_); out32(w+24,h6_|(other?0x20000:0)|((h6_&0x800000)?0:(al>=255?0x800000:(al*32/255)<<18))); w+=28;
		{ float inv=127/(top*(1-light[3])),off=light[3]*127/(1-light[3]); for (k=0;k<n;++k,w+=16) { s32 e=(s32)(L[k]*inv-off); if (e<0) e=0; if (e>127) e=127; out32(w,(u32)fixed(p[k]->x)<<8|(u32)e); out32(w+4,(u32)fixed(p[k]->y)<<8); out32(w+8,(u32)fixed(p[k]->z)<<8); { float S=p[k]->s-s,U=p[k]->t-t; if (tex==9&&!pageback) { out32(w,(u32)fixed(p[k]->x*front)<<8|(u32)e); out32(w+4,(u32)fixed(p[k]->y*front)<<8); out32(w+8,(u32)fixed(p[k]->z*front)<<8); } if (tex==9) { S+=S<mid[0]-s?.003f:-.003f; U+=U<mid[1]-t?.003f:-.003f; } out32(w+12,tc(S,U)); } } } poly+=7+n*4; front*=.9998f; other^=tex==9; /* where the chip's two layers of glass meet they turn solid, so only the letters use both */ }
	if (lw) { out32(lw,last|4); node(layer(),1,start,1,0); } }
static u32 background; void stage_clear(u32 c) { background=c; }
/* ---- pictures: 256 by 256 with all halves, in squares of 8 by 8 (4 by 4, 2 by 2) points */
static void vblank(void) { u32 b=beats; while (b==beats); }
void stage_texture(int id,int kind,const u16* p) { int w=256; u32 hold=0; int half=0; static const u32 F=0x94000000u; vblank(); out32(F,(2+87380/2)*8-4); out32(F,0u<<24|1u<<23|3<<17|3<<14|(id>>2)*8<<7|(id&3)*8);
	for (;w>=2;w>>=1) { int t=w<8?w:8,x,y,i; for (y=0;y<w;y+=t) for (x=0;x<w;x+=t) for (i=0;i<t*t;++i) { int xx,yy; u32 c; if (t==2) { xx=(i&1)^1; yy=i>>1; } else { int cell=i>>2; /* four points each: the two halves of a cell of 2 by 2 */ int per=t>>1; xx=(cell%per)*2+((i&1)^1); yy=(cell/per)*2+(i>>1&1); } c=p[(y+yy)*w+x+xx];
				if (!kind) c=(c>>11)<<10|(c>>6&31)<<5|(c&31); else if (id==4) c=((c>>12)<8?0x8000:0)|(c>>8&15)<<11|(c>>4&15)<<6|(c&15)<<1; else { if (id==8) { u32 e=c>>12; if (e>11) e=11; c=(c&0xFFF)|e<<12; } /* full strength would draw it as something solid */ c=c<<4|c>>12; } c&=0xFFFF;
				if (!half) hold=c; else out32(F,hold|c<<16); half^=1; } p+=w*w; }
	out32(0x88000000u,0); }
/* ---- the end of a picture */
void stage_finish(void) { }
static u32 viewport(int pri,int l,u32 next) { u32 a=nodes,n,k,r; float f=1/(fog.to-fog.from+.001f); nodes+=0x28; 
	n=nodes; if (nlist[l]) for (k=0;k<(u32)nlist[l];++k) out32(LOW+(nodes++)*4,list[l][k]|(k+1==(u32)nlist[l]?0x2000000:0)); else out32(LOW+(nodes++)*4,0x1000000);
	r=nodes; nodes+=10; { u32 w=LOW+r*4; out32(w,2|0x40); out32(w+4,bits(1)&~3u|3); out32(w+8,0); out32(w+12,0); out32(w+16,0); out32(w+20,0); out32(w+24,0); out32(w+28,4<<24|n); out32(w+32,1<<24); out32(w+36,0x3E003E00); }
	{ u32 w=LOW+a*4; float X=.7619f,Y=.5714f; u32 v[0x28]; for (k=0;k<0x28;++k) v[k]=0; v[0]=0x40|pri<<3; v[1]=next?next:0x1000000; v[2]=r; v[3]=bits(1); v[4]=bits(light[2]); v[5]=bits(light[0]); v[6]=bits(-light[1]); v[7]=bits(1-light[3]); v[8]=bits(1/(2*X)); v[9]=bits(1/(2*Y)); v[10]=v[11]=bits(.5f);
		v[12]=bits(.606f); v[13]=bits(.795f); v[14]=bits(.496f); v[15]=bits(.868f); v[16]=bits(.606f); v[17]=bits(-.795f); v[18]=bits(.496f); v[19]=bits(-.868f); v[0x14]=(384*4)<<16|496*4; v[0x16]=base(); v[0x17]=base()-0x400; v[0x21]=bits(1);
		v[0x22]=(fog.c&255)<<16|(fog.c&0xFF00)|(fog.c>>16&255); v[0x23]=bits(l==WORLD?f:0); v[0x24]=(u32)(light[3]*255)<<8; v[0x25]=255<<16|((u32)(s32)(l==WORLD?-fog.from*f*255:0)&0xFFFF); for (k=0;k<0x28;++k) out32(w+k*4,v[k]); } return a; }
static void open_picture(void) { static const float one[12]={1,0,0,0,1,0,0,0,1,0,0,0}; int i; mats=0; colours=bank?0x1010:0x10; front=1; nodes=base()+4096*12; poly=bank?0xB0000:0x60000; polyend=poly+0x4F000; for (i=0;i<LAYERS;++i) nlist[i]=0;
	{ u32 a=LOW+base()*4; static const s8 C[12]={0,0,0, 0,0,1, 1,0,0, 0,-1,0}; for (i=0;i<12;++i) out32(a+i*4,bits(C[i])); mats=1; } matrix(one); }
void stage_show(void) { static u32 shown; u32 a,b,c; { /* the ground colour, far behind all else */ V v[4]; static const u16 q[6]={0,1,2,0,2,3}; int s=state,t=tex,i; float z=3000; for (i=0;i<4;++i) { v[i].x=(i==0||i==1)?-z:z; v[i].y=(i==1||i==2)?z:-z; v[i].z=z; v[i].s=.12f; v[i].t=.86f; v[i].c=background|0xFF000000u; } tex=9; pageback=1; state=NODEPTH|NOFOG|GLOW|BOTHSIDES; { stage_draw(v,4,q,6); } state=s; tex=t; pageback=0; }
	c=viewport(3,FRONT,0); b=viewport(1,WORLD,c); a=viewport(0,BACK,b); while (beats-shown<1); out32(HIGH+4,a); out32(0x88000000u,0); vblank(); shown=beats; bank^=1; open_picture(); }
/* ---- sound: the sound board has its own processor and tune, it only gets signs */
static void say(u32 c) { B(0xF0080000)=c; }
void stage_tune(const s16* t,int n,const s16* b,int m) { say(0x81); } void stage_noise(int loud) { say(loud>150?0x91:0x90); } void stage_quiet(void) { say(0x80); }
void board_main(void) { u32 b,t,i; for (i=0;i<0x100000;i+=4) out32(HIGH+i,0); B(0xF0100014)=2; out32(0xF1180008,238);
	out32(0x9C000000,0x4000); out32(0x9C000004,0); out32(0x9C000008,0x80000);
	for (i=0;i<2;++i) { u32 a=LOW+((i?0xC0000:0x80000)-0x400)*4,k; for (k=0;k<4;++k) { out32(a+k*8,0); out32(a+k*8+4,bits(1)); } }
	out32(HIGH,0x20|0x40); out32(HIGH+4,0x1000000); out32(HIGH+8,0); vblank(); b=beats; t=count(); while (beats-b<16); percount=PICTURE*16.f/(count()-t); open_picture(); game(); for (;;); }
