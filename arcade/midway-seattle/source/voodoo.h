/* the 3dfx Voodoo chips by their registers, from our PC 3D benchmark */
/* ---- the card */
static volatile u32* R; static float* F;
enum { STATUS=0,AX=0x88/4,START=0xA0/4,TRI=0x100/4,COLORPATH=0x104/4,FOGMODE=0x108/4,ALPHAMODE=0x10C/4,FBZMODE=0x110/4,CLIPX=0x118/4,CLIPY=0x11C/4,NOP=0x120/4,FILL=0x124/4,SWAP=0x128/4,FOGCOLOR=0x12C/4,ZACOLOR=0x130/4,COLOR1=0x148/4,FOGTABLE=0x160/4,INIT4=0x200/4,BACKPORCH=0x208/4,VIDEOSIZE=0x20C/4,INIT0=0x210/4,INIT1=0x214/4,INIT2=0x218/4,INIT3=0x21C/4,HSYNC=0x220/4,VSYNC=0x224/4,CLUT=0x228/4,DAC=0x22C/4,TEXMODE=0x300/4,TLOD=0x304/4,TDETAIL=0x308/4,TEXBASE=0x30C/4 };
/* conf, conf_in: the board's own way to the card's settings */
#ifndef STATE
#define STATE R[STATUS]
#endif
static void idle(void) { int n=0,m=4000000; while (n<4&&m--) n=STATE&0x380?0:n+1; }
static void pause(u32 us) { u32 t=stage_time(); while (stage_time()-t<us); }
#ifndef VOODOO3
static void dac(u32 r,u32 v) { R[DAC]=r<<8|v; idle(); } static u32 dac_in(u32 r) { R[DAC]=0x800|r<<8; idle(); return R[INIT2]&255; }
/* the clock chip of the card: two kinds are in use. 25.175 MHz for the picture, 50 MHz for the card itself */
static void clocks(void) { u32 a,b,c; dac(7,1); a=dac_in(5); dac_in(5); dac(7,7); b=dac_in(5); dac_in(5); dac(7,11); c=dac_in(5); dac_in(5);
	if (a==0x55&&b==0x71&&c==0x79) { dac(7,14); a=dac_in(5); dac_in(5); dac(4,0); dac(5,0x2C-2); dac(5,3<<5|1); /* 14.318 * 44 / (8 * 3) = 26.2 */ dac(4,10); dac(5,0x1A); dac(5,1<<5|2); /* 14.318 * 28 / (2 * 4) = 50.1 */ dac(4,14); dac(5,(a&0xC8)|0x20); pause(400); dac(6,0x50); return; }
	{ u32 k,cr; dac(0,0); for (k=0;k<4;++k) dac_in(2); cr=dac_in(2); dac(0,0); for (k=0;k<4;++k) dac_in(2); dac(2,(cr&0xF0)|11); pause(400);
#define AT(i,v) dac(0,i); dac(2,v)
	AT(0x48,0x2A); AT(0x49,3<<6|1); AT(0x6C,0x1A); AT(0x6D,1<<6|2); AT(6,0xAB); pause(400); AT(1,(cr&0x06)|0x30|2); pause(400); } }
static void card_open(u32 base) {	 u32 i,k3; conf(4,conf_in(4)|2); R=(volatile u32*)base; F=(float*)R; conf(0xE0,0); conf(0x40,1); R[INIT1]|=0x100; idle(); R[INIT0]|=6; idle(); R[INIT2]&=~0x400000u; idle(); k3=R[INIT3]; conf(0x40,5); clocks(); conf(0x40,1);
	R[INIT0]=1; idle(); R[INIT1]=0x108|10<<4|2<<20; idle(); R[INIT2]=0x40|0x20|0x80|0x30u<<23|1<<21|1<<22|150<<11; idle(); R[INIT3]=(k3&~(0x40u|1|0x3FFu<<22))|479u<<22; idle(); R[INIT4]=2; idle();
	R[BACKPORCH]=33<<16|(48-2); R[VIDEOSIZE]=480<<16|639; R[HSYNC]=(800-1)<<16|(96-1); R[VSYNC]=525<<16|2; R[INIT1]=0x8|10<<4|2<<20|0x1E000; idle(); conf(0x40,FIFO); conf(0xC0,0); idle();
	for (i=0;i<33;++i) { u32 v=i*8>255?255:i*8; R[CLUT]=i<<24|v*0x10101; } R[CLIPX]=640; R[CLIPY]=480; R[TDETAIL]=0; R[TLOD]=32<<6;
	idle(); }
#define BASE(id) ((id)*(176128u/8))
void stage_texture(int id,int kind,const u16* p) { u32 l,w,t,s; volatile u32* T=R+0x200000; idle(); R[TEXMODE]=kind?12<<8:10<<8; R[TLOD]=32<<6; R[TEXBASE]=BASE(id); idle(); for (l=0,w=256;w;w>>=1,++l) { for (t=0;t<w;++t) { volatile u32* d=T+(l<<15|t<<7); if (w==1) *d=p[0]; else for (s=0;s<w;s+=2) d[s>>1]=p[s]|(u32)p[s+1]<<16; p+=w; } } idle(); }
#endif
static int now_how; static u32 fog_from;
#define FBZ (1|8|1<<8|1<<9|1<<14)
void stage_state(int id,int how) { u32 z=FBZ; now_how=how; if (!(how&NODEPTH)) { z|=16|3<<5; if (!(how&NOWRITE)) z|=1<<10; } R[NOP]=0; R[FBZMODE]=z; R[FOGMODE]=how&NOFOG?0:1; R[ALPHAMODE]=how&HOLES?1|4<<1|0x7Fu<<24|4<<16:how&GLASS?16|1<<8|5<<12|4<<16:how&GLOW?16|1<<8|4<<12|4<<16:0;
	R[COLORPATH]=1|1<<2|1<<10|1<<13|1<<19|1<<22|1<<26|1<<27; R[TEXMODE]=1|2|4|(id==4||id==7||id==8||id==9?12u:10u)<<8|1<<12|1<<18|1<<21|1<<27; R[TEXBASE]=BASE(id); }
void stage_clear(u32 c) { R[NOP]=0; R[FBZMODE]=1|1<<8|1<<9|1<<10|1<<14; R[COLOR1]=(c&255)<<16|(c&0xFF00)|(c>>16&255); R[ZACOLOR]=0xFFFF; R[FILL]=0; }
void stage_fog(u32 c,float from,float to) { u32 f[65],i; (void)fog_from; for (i=0;i<65;++i) { float w=(float)(1u<<(3+(i>>2)>31?31:3+(i>>2)))/(8-(i&3))*.25f; w=(w-from)/(to-from); f[i]=w<0?0:w>1?255:(u32)(w*255); } R[NOP]=0; for (i=0;i<32;++i) { u32 a=(f[i*2+1]-f[i*2])*4,b=(f[i*2+2]-f[i*2+1])*4; if (a>252) a=252; if (b>252) b=252; R[FOGTABLE+i]=a|f[i*2]<<8|b<<16|f[i*2+1]<<24; } R[FOGCOLOR]=(c&255)<<16|(c&0xFF00)|(c>>16&255); }
/* a point ready for the card */
typedef struct { float x,y,r,g,b,a,s,t,w; } S;
static S pt[8192]; static u8 code[8192];
static void project(S* o,const V* v) { float w=1/v->z; s32 x=(s32)((320+v->x*w*FOCUS)*16+65536.5f)-65536,y=(s32)((240-v->y*w*FOCUS)*16+65536.5f)-65536; o->x=x*.0625f; o->y=y*.0625f; w*=.25f; o->w=w; o->s=v->s*256*w; o->t=v->t*256*w; o->r=(float)(v->c&255); o->g=(float)(v->c>>8&255); o->b=(float)(v->c>>16&255); o->a=(float)(v->c>>24); }
static void triangle(const S* a,const S* b,const S* c) { float ax,ay,bx,by,cr,k,p,q; const S* t; volatile float* f=F; ax=a->x-b->x; ay=a->y-b->y; bx=b->x-c->x; by=b->y-c->y; cr=ax*by-bx*ay; if (cr==0||(cr<0&&!(now_how&BOTHSIDES))) return;
	if (b->y<a->y) { t=a; a=b; b=t; } if (c->y<b->y) { t=b; b=c; c=t; if (b->y<a->y) { t=a; a=b; b=t; } }
	ax=a->x-b->x; ay=a->y-b->y; bx=b->x-c->x; by=b->y-c->y; cr=ax*by-bx*ay; k=1/cr; ax*=k; ay*=k; bx*=k; by*=k;
	f[AX]=a->x; f[AX+1]=a->y; f[AX+2]=b->x; f[AX+3]=b->y; f[AX+4]=c->x; f[AX+5]=c->y;
#define ONE(m,i) p=a->m-b->m; q=b->m-c->m; f[START+(i)]=a->m; f[START+8+(i)]=p*by-q*ay; f[START+16+(i)]=q*ax-p*bx;
	ONE(r,0) ONE(g,1) ONE(b,2) ONE(a,4) ONE(s,5) ONE(t,6) ONE(w,7) f[TRI]=cr; }
/* cut at the near side, and at the sides where a point lies too far out for the card */
#define WIDE 2.2f
static u32 outside(const V* v) { float w=v->z*WIDE; return (v->z<NEAR?1:0)|(v->x>w?2:0)|(v->x<-w?4:0)|(v->y>w?8:0)|(v->y<-w?16:0)|(v->x>v->z*.77f?32:0)|(v->x<-v->z*.77f?64:0)|(v->y>v->z*.58f||v->y<-v->z*.58f?(v->y>0?128:0):0); }
static float far_in(const V* v,int side) { switch (side) { case 0: return v->z-NEAR; case 1: return v->z*WIDE-v->x; case 2: return v->z*WIDE+v->x; case 3: return v->z*WIDE-v->y; default: return v->z*WIDE+v->y; } }
static void cut_triangle(const V* a,const V* b,const V* c,u32 any) { static V buf[2][12]; V* p=buf[0]; V* q=buf[1]; int n=3,side,i,m; S s[12]; p[0]=*a; p[1]=*b; p[2]=*c; for (side=0;side<5;++side) { if (side==0&&!(any&1)) continue; m=0; for (i=0;i<n;++i) { const V* u=&p[i]; const V* v=&p[i+1<n?i+1:0]; float d=far_in(u,side),e=far_in(v,side); if (d>=0) q[m++]=*u; if ((d>=0)!=(e>=0)) { float k=d/(d-e); int j; u32 z=0; V* o=&q[m++]; o->x=u->x+(v->x-u->x)*k; o->y=u->y+(v->y-u->y)*k; o->z=u->z+(v->z-u->z)*k; o->s=u->s+(v->s-u->s)*k; o->t=u->t+(v->t-u->t)*k; for (j=0;j<32;j+=8) { float g=(float)(u->c>>j&255),h=(float)(v->c>>j&255); z|=(u32)(g+(h-g)*k)<<j; } o->c=z; } } n=m; { V* z=p; p=q; q=z; } if (n<3) return; }
	for (i=0;i<n;++i) project(&s[i],&p[i]); for (i=2;i<n;++i) triangle(&s[0],&s[i-1],&s[i]); }
void stage_draw(const V* v,int nv,const u16* i,int ni) { int k; for (k=0;k<nv;++k) { u32 c=outside(&v[k]); code[k]=(u8)c; if (!(c&31)) project(&pt[k],&v[k]); } for (;ni>0;ni-=3,i+=3) { u32 a=code[i[0]],b=code[i[1]],c=code[i[2]]; if (a&b&c) continue; if ((a|b|c)&31) cut_triangle(&v[i[0]],&v[i[1]],&v[i[2]],a|b|c); else triangle(&pt[i[0]],&pt[i[1]],&pt[i[2]]); } }
void stage_finish(void) { R[NOP]=0; idle(); }
#ifndef VOODOO3
static void swap(void) { int m=1000000; R[SWAP]=1; while (m--&&(STATE>>28&7)); }
#endif
