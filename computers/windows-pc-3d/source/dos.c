/* the stage in DOS: a 3dfx Voodoo Graphics card by its registers, a Sound Blaster, the clock */
#include "g.h"
extern volatile u32 _notes[6]; void quit(u32 how) __attribute__((noreturn));
static inline void outb(u32 p,u32 v) { __asm__ volatile("outb %b0,%w1"::"a"(v),"Nd"(p)); } static inline u32 inb(u32 p) { u8 v; __asm__ volatile("inb %w1,%0":"=a"(v):"Nd"(p)); return v; }
static inline void outl(u32 p,u32 v) { __asm__ volatile("outl %0,%w1"::"a"(v),"Nd"(p)); } static inline u32 inl(u32 p) { u32 v; __asm__ volatile("inl %w1,%0":"=a"(v):"Nd"(p)); return v; }
/* ---- clock: 100 times a second, and the count within */
#define DIV 11932u
static volatile u32 ticks; static u32 up;
u32 stage_time(void) { u32 t,c,p; __asm__ volatile("cli"); outb(0x43,0); c=inb(0x40); c|=inb(0x40)<<8; outb(0x20,0x0A); p=inb(0x20)&1; t=ticks; __asm__ volatile("sti"); if (p&&c>DIV/2) ++t; return t*10000+(DIV-c)*838/1000; }
void stage_idle(void) { __asm__ volatile("hlt"); }
const char* stage_name(void) { return "3DFX VOODOO CARD IN DOS"; }
/* ---- sound */
static u32 sb,ver; static s16* dma; static u32 wrote; static s16 mixed[512];
static void dsp(u32 v) { int n=100000; while (n--&&(inb(sb+12)&128)); outb(sb+12,v); }
static void sound_open(void) { u32 d8=_notes[4]&3,d16=_notes[5]&7,a=_notes[2],i; int n; sb=_notes[3]; if (!sb) return; dma=(s16*)(a-_notes[1]); memset(dma,0,16384); outb(sb+6,1); { u32 t=stage_time(); while (stage_time()-t<100); } outb(sb+6,0); for (n=100000;n--&&!(inb(sb+14)&128););
	if (inb(sb+10)!=0xAA) { sb=0; return; } dsp(0xE1); while (!(inb(sb+14)&128)); ver=inb(sb+10); while (!(inb(sb+14)&128)); inb(sb+10);
	if (ver>=4&&d16>4) { static const u8 PG[4]={0x8F,0x8B,0x89,0x8A}; outb(0xD4,d16); outb(0xD8,0); outb(0xD6,0x58|(d16&3)); i=a>>1; outb(0xC0+(d16&3)*4,i&255); outb(0xC0+(d16&3)*4,i>>8&255); outb(PG[d16&3],a>>16); outb(0xC2+(d16&3)*4,8191&255); outb(0xC2+(d16&3)*4,8191>>8); outb(0xD4,d16&3); dsp(0x41); dsp(22050>>8); dsp(22050&255); dsp(0xB6); dsp(0x30); dsp(4095&255); dsp(4095>>8); }
	else if (ver>=2) { static const u8 PG[4]={0x87,0x83,0x81,0x82}; ver=2; memset(dma,128,4096); outb(0x0A,4|d8); outb(0x0C,0); outb(0x0B,0x58|d8); outb(d8*2,a&255); outb(d8*2,a>>8&255); outb(PG[d8],a>>16); outb(d8*2+1,4095&255); outb(d8*2+1,4095>>8); outb(0x0A,d8); dsp(0xD1); dsp(0x40); dsp(211); dsp(0x48); dsp(2047&255); dsp(2047>>8); dsp(0x1C); } else sb=0; }
static u32 dma_at(void) { u32 c,p; int n=4; do { if (ver>=4) { u32 d=_notes[5]&3; outb(0xD8,0); c=inb(0xC2+d*4); c|=inb(0xC2+d*4)<<8; p=(8191-c)>>1; } else { u32 d=_notes[4]&3; outb(0x0C,0); c=inb(d*2+1); c|=inb(d*2+1)<<8; p=4095-c; } } while (n--&&p>4095); return p&4095; }
void dos_tick(void) { u32 at,n,i; ++ticks; if (!sb||!up) return; inb(sb+14); if (ver>=4) inb(sb+15); at=dma_at(); n=(at+2048-wrote)&4095; if (n>2560) { wrote=at+200; n=1848; } while (n) { u32 k=n>256?256:n; game_sound(mixed,k); for (i=0;i<k;++i) { u32 w=(wrote+i)&4095; if (ver>=4) { dma[w*2]=mixed[i*2]; dma[w*2+1]=mixed[i*2+1]; } else ((u8*)dma)[w]=(u8)(((mixed[i*2]+mixed[i*2+1])>>9)+128); } wrote=(wrote+k)&4095; n-=k; } }
static void sound_close(void) { if (sb) { outb(sb+6,1); inb(sb+6); inb(sb+6); inb(sb+6); inb(sb+6); outb(sb+6,0); if (ver>=4) outb(0xD4,4|(_notes[5]&3)); else outb(0x0A,4|(_notes[4]&3)); } sb=0; }
static volatile u32 escape; void dos_key(void) { u32 k=inb(0x60),c=inb(0x61); outb(0x61,c|128); outb(0x61,c); if (k==1) escape=1; }

/* ---- the card */
static volatile u32* R; static u32 pci; static float* F;
enum { STATUS=0,AX=0x88/4,START=0xA0/4,TRI=0x100/4,COLORPATH=0x104/4,FOGMODE=0x108/4,ALPHAMODE=0x10C/4,FBZMODE=0x110/4,CLIPX=0x118/4,CLIPY=0x11C/4,NOP=0x120/4,FILL=0x124/4,SWAP=0x128/4,FOGCOLOR=0x12C/4,ZACOLOR=0x130/4,COLOR1=0x148/4,FOGTABLE=0x160/4,INIT4=0x200/4,BACKPORCH=0x208/4,VIDEOSIZE=0x20C/4,INIT0=0x210/4,INIT1=0x214/4,INIT2=0x218/4,INIT3=0x21C/4,HSYNC=0x220/4,VSYNC=0x224/4,CLUT=0x228/4,DAC=0x22C/4,TEXMODE=0x300/4,TLOD=0x304/4,TDETAIL=0x308/4,TEXBASE=0x30C/4 };
static void conf(u32 r,u32 v) { outl(0xCF8,pci|r); outl(0xCFC,v); } static u32 conf_in(u32 r) { outl(0xCF8,pci|r); return inl(0xCFC); }
static void idle(void) { int n=0,m=4000000; while (n<4&&m--) n=R[STATUS]&0x380?0:n+1; }
static void pause(u32 us) { u32 t=stage_time(); while (stage_time()-t<us); }
static void dac(u32 r,u32 v) { R[DAC]=r<<8|v; idle(); } static u32 dac_in(u32 r) { R[DAC]=0x800|r<<8; idle(); return R[INIT2]&255; }
/* the clock chip of the card: two kinds are in use. 25.175 MHz for the picture, 50 MHz for the card itself */
static void clocks(void) { u32 a,b,c; dac(7,1); a=dac_in(5); dac_in(5); dac(7,7); b=dac_in(5); dac_in(5); dac(7,11); c=dac_in(5); dac_in(5);
	if (a==0x55&&b==0x71&&c==0x79) { dac(7,14); a=dac_in(5); dac_in(5); dac(4,0); dac(5,0x2C-2); dac(5,3<<5|1); /* 14.318 * 44 / (8 * 3) = 26.2 */ dac(4,10); dac(5,0x1A); dac(5,1<<5|2); /* 14.318 * 28 / (2 * 4) = 50.1 */ dac(4,14); dac(5,(a&0xC8)|0x20); pause(400); dac(6,0x50); return; }
	{ u32 k,cr; dac(0,0); for (k=0;k<4;++k) dac_in(2); cr=dac_in(2); dac(0,0); for (k=0;k<4;++k) dac_in(2); dac(2,(cr&0xF0)|11); pause(400);
#define AT(i,v) dac(0,i); dac(2,v)
	AT(0x48,0x2A); AT(0x49,3<<6|1); AT(0x6C,0x1A); AT(0x6D,1<<6|2); AT(6,0xAB); pause(400); AT(1,(cr&0x06)|0x30|2); pause(400); } }
static int card_open(void) { u32 b,d,i,x,y,k3; for (b=0;b<8;++b) for (d=0;d<32;++d) { pci=0x80000000u|b<<16|d<<11; if (conf_in(0)==0x0001121Au) goto found; } return 0;
found:	conf(4,conf_in(4)|2); b=conf_in(0x10)&0xFFFFFFF0u; R=(volatile u32*)(b-_notes[1]); F=(float*)R; conf(0xE0,0); conf(0x40,1); R[INIT1]|=0x100; idle(); R[INIT0]|=6; idle(); R[INIT2]&=~0x400000u; idle(); k3=R[INIT3]; conf(0x40,5); clocks(); conf(0x40,1);
	R[INIT0]=1; idle(); R[INIT1]=0x108|10<<4|2<<20; idle(); R[INIT2]=0x40|0x20|0x80|0x30u<<23|1<<21|1<<22|150<<11; idle(); R[INIT3]=(k3&~(0x40u|1|0x3FFu<<22))|479u<<22; idle(); R[INIT4]=2; idle();
	R[BACKPORCH]=33<<16|(48-2); R[VIDEOSIZE]=480<<16|639; R[HSYNC]=(800-1)<<16|(96-1); R[VSYNC]=525<<16|2; R[INIT1]=0x8|10<<4|2<<20|0x1E000; idle(); conf(0x40,2); conf(0xC0,0); idle();
	for (i=0;i<33;++i) { u32 v=i*8>255?255:i*8; R[CLUT]=i<<24|v*0x10101; } R[CLIPX]=640; R[CLIPY]=480; R[TDETAIL]=0; R[TLOD]=32<<6;
	/* does the picture memory answer? */ x=0; y=0; (void)x; (void)y; idle(); return 1; }
#define BASE(id) ((id)*(176128u/8))
void stage_texture(int id,int kind,const u16* p) { u32 l,w,t,s; volatile u32* T=R+0x200000; idle(); R[TEXMODE]=kind?12<<8:10<<8; R[TLOD]=32<<6; R[TEXBASE]=BASE(id); idle(); for (l=0,w=256;w;w>>=1,++l) { for (t=0;t<w;++t) { volatile u32* d=T+(l<<15|t<<7); if (w==1) *d=p[0]; else for (s=0;s<w;s+=2) d[s>>1]=p[s]|(u32)p[s+1]<<16; p+=w; } } idle(); }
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
void stage_show(void) { int m=1000000; R[SWAP]=1; while (m--&&(R[STATUS]>>28&7)); if (escape) { sound_close(); R[NOP]=0; idle(); conf(0x40,1); R[INIT0]&=~1u; conf(0x40,0); quit(0); } }
void dos_main(void) { outb(0x43,0x34); outb(0x40,DIV&255); outb(0x40,DIV>>8); outb(0x21,0xFC); outb(0xA1,0xFF); inb(0x60); __asm__ volatile("sti"); if (!card_open()) quit(1); sound_open(); up=1; game(); for (;;) { stage_idle(); if (escape) stage_show(); } }
