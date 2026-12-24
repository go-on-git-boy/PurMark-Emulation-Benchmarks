/* spu.c : the program of the small processors. Five of them make moving pictures point by point (water, clouds, light walls, fire, smoke) and put them
   straight into the picture chip's memory; a sixth one mixes the sound. They sleep until the main processor gives a signal */
#include <spu_intrinsics.h>
typedef unsigned U32; typedef int i32; typedef unsigned long long U64; typedef unsigned char U8; typedef vec_float4 F4; typedef vec_uint4 U4; typedef vec_int4 I4;
#include "job.h"
static void* memset(void* d,int c,unsigned long n) { vec_uchar16* q=d; for (n=(n+15)/16;n--;) *q++=spu_splats((U8)c); return d; }
/* moving memory: the numbers are the ones of the memory flow controller */
static void dma(void* ls,U32 ea,U32 size,int cmd) { spu_writech(16,(U32)ls); spu_writech(17,0); spu_writech(18,ea); spu_writech(19,size); spu_writech(20,1); spu_writech(21,cmd); }
static void done(void) { spu_writech(22,2); spu_writech(23,2); spu_readch(24); }
#define PUT 0x20
#define PUTB 0x21
#define GET 0x40
static Job job __attribute__((aligned(128))); static U32 flag[4] __attribute__((aligned(16)));

/* ---- four points at a time ---- */
#define FS(x) spu_splats((float)(x))
#define US(x) spu_splats((U32)(x))
static inline U4 mulu(U4 a,U4 b) { vec_ushort8 x=(vec_ushort8)a,y=(vec_ushort8)b; return spu_add(spu_add((U4)spu_mulh((vec_short8)x,(vec_short8)y),(U4)spu_mulh((vec_short8)y,(vec_short8)x)),spu_mulo(x,y)); }
static inline U4 hash(U4 x,U4 yk) { U4 h=spu_add(mulu(x,US(374761393u)),yk); h=mulu(spu_xor(h,spu_rlmask(h,-13)),US(1274126177u)); return spu_and(spu_xor(h,spu_rlmask(h,-16)),US(0xFFFF)); }
static inline F4 smooth(F4 u) { return spu_mul(spu_mul(u,u),spu_nmsub(FS(2),u,FS(3))); }
static inline U4 wrap(U4 a,U4 p) { a=spu_sel(spu_sub(a,p),a,spu_cmpgt(p,a)); return spu_sel(spu_sub(a,p),a,spu_cmpgt(p,a)); }
/* smooth chance between 0 and 1, the same again after p cells; x and y lie between 0 and 2p */
static inline F4 noise(F4 x,F4 y,U32 p,U32 s) { U4 a=spu_convtu(x,0),b=spu_convtu(y,0),P=US(p); F4 u=smooth(spu_sub(x,spu_convtf(a,0))),v=smooth(spu_sub(y,spu_convtf(b,0))); U4 c=wrap(spu_add(a,1),P),d=wrap(spu_add(b,1),P); a=wrap(a,P); b=wrap(b,P); U4 S=US(s*2147483647u),K=US(668265263u),k0=spu_add(mulu(b,K),S),k1=spu_add(mulu(d,K),S);
	F4 h00=spu_convtf(hash(a,k0),0),h10=spu_convtf(hash(c,k0),0),h01=spu_convtf(hash(a,k1),0),h11=spu_convtf(hash(c,k1),0); F4 e=spu_madd(spu_sub(h10,h00),u,h00),f=spu_madd(spu_sub(h11,h01),u,h01); return spu_mul(spu_madd(spu_sub(f,e),v,e),FS(1/65535.f)); }
/* several of them, each finer; mx, my: how far each has moved */
static F4 fbm(F4 x,F4 y,int p,int s,int o,const float* mx,const float* my) { F4 r=FS(0); float a=.5f,t=0; for (int i=0;i<o;i++) { r=spu_madd(FS(a),noise(spu_add(x,FS(mx[i])),spu_add(y,FS(my[i])),p,s),r); t+=a; a*=.55f; x=spu_add(x,x); y=spu_add(y,y); p*=2; s+=7; } return spu_mul(r,FS(1/t)); }
static inline F4 sine(F4 x) { /* x in turns */ I4 n=spu_convts(spu_add(x,spu_sel(FS(.5),FS(-.5),spu_cmpgt(FS(0),x))),0); x=spu_sub(x,spu_convtf(n,0)); F4 a=(F4)spu_andc((U4)x,US(0x80000000u)),y=spu_mul(x,spu_nmsub(FS(16),a,FS(8))); F4 b=(F4)spu_andc((U4)y,US(0x80000000u)); return spu_madd(FS(.225),spu_msub(y,b,y),y); }
static inline F4 clamp(F4 x,float a,float b) { x=spu_sel(x,FS(a),spu_cmpgt(FS(a),x)); return spu_sel(x,FS(b),spu_cmpgt(x,FS(b))); }

/* ---- pictures: 64 by 64 points at a time, in the order the picture chip wants, and the smaller versions of that piece ---- */
static U32 out[2][5472] __attribute__((aligned(128))),pal[256] __attribute__((aligned(128))); static U32 lin[2][64*64] __attribute__((aligned(16))); static unsigned short zig[64];
static float mx[8],my[8];
static void moves(float vx,float vy,int p) { for (int i=0;i<8;i++) { float a=vx*(i+1)*job.t,b=vy*(i+1)*job.t; int P=p<<i; a-=(int)(a/P)*P; b-=(int)(b/P)*P; if (a<0) a+=P; if (b<0) b+=P; mx[i]=a; my[i]=b; } }
static F4 wave_[12][4]; static float wsp[12][4]; static const signed char wk[12][3]={{1,2,3},{-2,1,4},{3,1,-5},{1,-4,6},{5,2,7},{-3,5,8},{7,-4,-9},{4,8,10},{-9,3,11},{6,-11,13},{13,5,14},{-8,13,16}};
static void piece(int bx,int by) { const F4 step=(F4){0,1,2,3}; const float S=1/512.f; int two=job.at2!=0;
	for (int y=0;y<64;y++) { F4 Y=FS(by*64+y),v=spu_mul(Y,FS(S)); U32* o=lin[0]+y*64; U32* q=lin[1]+y*64;
		for (int x=0;x<64;x+=4) { F4 X=spu_add(FS(bx*64+x),step),u=spu_mul(X,FS(S)),i; U4 n=US(0);
			if (job.kind==K_WATER) { F4 h=FS(0),dx=FS(0),dy=FS(0); for (int k=0;k<12;k++) { F4 a=spu_madd(u,FS(wk[k][0]),spu_madd(v,FS(wk[k][1]),FS(wsp[k][0]))); float w=1.f/(1.3f+k*.42f); h=spu_madd(sine(a),FS(w),h); F4 c=spu_mul(sine(spu_add(a,FS(.25))),FS(w)); dx=spu_madd(c,FS(wk[k][0]),dx); dy=spu_madd(c,FS(wk[k][1]),dy); }
				F4 r=spu_sub(fbm(spu_mul(u,FS(32)),spu_mul(v,FS(32)),32,5,2,mx,my),FS(.5)); i=clamp(spu_madd(h,FS(30),spu_madd(r,FS(70),FS(118))),0,255); dx=spu_madd(r,FS(4),spu_mul(dx,FS(.07))); dy=spu_madd(r,FS(-3),spu_mul(dy,FS(.07))); F4 l=spu_rsqrte(spu_madd(dx,dx,spu_madd(dy,dy,FS(1)))); l=spu_mul(l,FS(127)); U4 nx=(U4)spu_convts(spu_nmsub(dx,l,FS(128)),0),ny=(U4)spu_convts(spu_nmsub(dy,l,FS(128)),0),nz=(U4)spu_convts(spu_add(l,FS(127)),0); n=spu_or(spu_or(US(0xFF000000u),spu_rl(nx,16)),spu_or(spu_rl(ny,8),nz)); }
			else if (job.kind==K_SKY) { F4 c=fbm(spu_mul(u,FS(6)),spu_mul(v,FS(6)),6,77,6,mx,my); c=clamp(spu_mul(spu_sub(c,FS(.48)),FS(4)),0,1); c=spu_mul(c,spu_mul(clamp(spu_msub(v,FS(5),FS(.4)),0,1),clamp(spu_mul(spu_sub(FS(1),v),FS(6)),0,1))); i=spu_sel(spu_mul(v,FS(127)),spu_madd(c,FS(127),FS(128)),spu_cmpgt(c,FS(.02))); }
			else if (job.kind==K_SCREEN) { int cx=(bx*64+x)>>5,b=(by*64+y)>>2; F4 A=FS(cx),h=sine(spu_madd(A,FS(.2706),FS(job.t*.0131f))),g=sine(spu_madd(A,FS(.0955),FS(.318f+job.t*.0077f))); h=spu_madd(spu_mul(h,g),FS(.5),FS(.5)); U4 bar=spu_cmpgt(h,FS((127-b)/128.f)); U4 xi=spu_and(spu_convtu(X,0),US(31)); bar=spu_and(bar,spu_cmpgt(US(24),xi)); if ((by*64+y&31)>=24) bar=US(0);
				F4 f=fbm(spu_mul(u,FS(4)),spu_mul(v,FS(4)),4,9,4,mx,my); f=spu_madd(sine(spu_madd(f,FS(3),FS(job.t*.01f))),FS(26),FS(30)); i=spu_sel(f,FS(90+127-b),bar); }
			else { F4 cx=spu_msub(u,FS(2),FS(1)),cy=spu_msub(v,FS(2),FS(1)); F4 d=spu_madd(cx,cx,spu_madd(cy,cy,FS(1e-9))); d=spu_mul(d,spu_rsqrte(d)); int fire=job.kind==K_FIRE; F4 f=fbm(spu_mul(u,FS(fire?6:5)),spu_mul(v,FS(fire?6:5)),fire?6:5,fire?8:5,5,mx,my); f=spu_sub(FS(1),f); F4 e=spu_sub(FS(1),d); i=fire?spu_nmsub(f,FS(1.1),spu_mul(e,FS(2))):spu_nmsub(f,FS(.8),spu_mul(e,FS(1.6))); i=spu_mul(clamp(i,0,1),FS(255)); }
			U4 k=spu_convtu(i,0); for (int j=0;j<4;j++) o[x+j]=pal[spu_extract(k,j)&255]; *(U4*)(q+x)=n; } }
	for (int w=0;w<=two;w++) { U32* t=out[w]; for (int y=0;y<64;y++) { U32 r=zig[y]<<1; for (int x=0;x<64;x+=2) { U32 c=r|zig[x]; t[c]=lin[w][y*64+x]; t[c+1]=lin[w][y*64+x+1]; } }
		int from=0,to=4096; for (int m=1024;m;m/=4) { for (int j=0;j<m;j++) { vec_uchar16 a=*(vec_uchar16*)(t+from+j*4); const vec_uchar16 lo={128,0,128,4,128,8,128,12,128,2,128,6,128,10,128,14},hi={128,1,128,5,128,9,128,13,128,3,128,7,128,11,128,15}; vec_ushort8 e=(vec_ushort8)spu_shuffle(a,a,lo),o2=(vec_ushort8)spu_shuffle(a,a,hi); /* four neighbours become one */
				U4 E=spu_add(spu_and((U4)e,US(0xFFFF)),spu_rlmask((U4)e,-16)),O=spu_add(spu_and((U4)o2,US(0xFFFF)),spu_rlmask((U4)o2,-16)); U32 A=spu_extract(E,0)+spu_extract(E,1),R=spu_extract(O,0)+spu_extract(O,1),G=spu_extract(E,2)+spu_extract(E,3),B=spu_extract(O,2)+spu_extract(O,3); t[to+j]=(A>>2)<<24|(R>>2)<<16|(G>>2)<<8|B>>2; } from=to; to+=m; } }
	static U32 one[2][4] __attribute__((aligned(16))); U32 z=zigof(bx,by); for (int w=0;w<=two;w++) { U32 ea=w?job.at2:job.at,*t=out[w]; U32 full=512*512*4; for (int m=4096;m>1;m/=4) { dma(t,ea+z*m*4,m*4,PUT); ea+=full; full/=4; t+=m; } one[w][z&3]=*t; dma(&one[w][z&3],ea+z*4,4,PUT); } done(); }
static void pictures(int me) { dma(pal,job.pal,1024,GET); done(); for (int i=0;i<256;i++) { U32 c=pal[i]; pal[i]=(c&0xFF00FF00)|(c>>16&255)|(c&255)<<16; }
	if (job.kind==K_WATER) { moves(.012f,.017f,32); for (int k=0;k<12;k++) { float a=job.t*.0011f*wk[k][2]; wsp[k][0]=a-(int)a; } } else if (job.kind==K_SKY) moves(.0009f,.0002f,6); else if (job.kind==K_SCREEN) moves(.004f,.003f,4); else moves(.002f,.03f,job.kind==K_FIRE?6:5);
	for (int b=me;b<64;b+=5) piece(b&7,b>>3); }

/* ---- sound: the same mixing as in mixer.h ---- */
static Voice vo[48] __attribute__((aligned(16))); static float a[1600] __attribute__((aligned(16))),w_[4096] __attribute__((aligned(16)));
static void sound(void) { dma(vo,job.pal,(sizeof vo+15)&~15,GET); done(); memset(a,0,sizeof a);
	for (int n=0;n<48;n++) { Voice* q=&vo[n]; if (!q->on) continue; for (int b=0;b<800&&q->on;b+=32) { float e=q->e;
			if (q->on==1) { e+=q->up*32*(q->upx&&e>.75f?.25f:1); if (e>=1) { e=1; q->on=2; } } else if (q->on==2) { e-=q->down*32*e; if (e<=q->level) { e=q->level; q->on=3; } } else if (q->on==3) { if (q->holddn) e-=q->hold*32*(q->holdx?e:1); else e+=q->hold*32; } else e-=q->rel*32*(q->relx?e:1);
			if (q->down*32>1&&q->on==2) { e=q->level; q->on=3; } if (e>1) e=1; if (e<0) e=0; float d=(e-q->e)/32,v=q->e; q->e=e; U32 p=q->pos,st=q->step; float* o=a+b*2;
			U32 first=p>>16,from=q->w+first*4,sh=(from&127)/4; dma(w_,from&~127u,((32*(st>>4)/4096+6+sh)*4+127)&~127u,GET); done(); const float* w=w_+sh; U32 base=first; /* only the part of the wave that is needed */
			for (int i=0;i<32;i++) { int k=(p>>16)-base; float s=(w[k]+(w[k+1]-w[k])*((p&0xFFFF)*(1/65536.f)))*v; v+=d; o[i*2]+=s*q->l; o[i*2+1]+=s*q->r; p+=st; if (p>=q->end) { if (q->loop) { p-=q->end; base=p>>16; from=q->w+base*4; sh=(from&127)/4; dma(w_,from&~127u,((32*(st>>4)/4096+6+sh)*4+127)&~127u,GET); done(); w=w_+sh; } else { q->on=0; break; } } } q->pos=p; if (q->on>=3&&e<.0001f) q->on=0; } }
	F4* f=(F4*)a; for (int i=0;i<400;i++) f[i]=spu_mul(clamp(f[i],-32700,32700),FS(1/32768.f)); dma(a,job.at,sizeof a,PUT); dma(vo,job.pal,(sizeof vo+15)&~15,PUT); done(); }
void start(U64 where,U64 me) { for (int i=0;i<64;i++) { U32 k=0; for (int b=0;b<6;b++) k|=(i>>b&1)<<(b*2); zig[i]=k; }
	for (;;) { U32 n=spu_readch(3); dma(&job,where,128,GET); done(); if (job.kind==K_SOUND) sound(); else pictures(me); flag[0]=flag[1]=flag[2]=flag[3]=n; dma(flag,(U32)where+128+(U32)me*16,16,PUTB); done(); } }
