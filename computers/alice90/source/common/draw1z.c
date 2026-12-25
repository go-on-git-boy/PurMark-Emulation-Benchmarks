/* draw1z.c : what goes with z80.s */
#include "plat.h"
u8 gc,gx0,gx1,gy,gy1,gstrip; u16 rowtab[PH+HUDH]; u8 *sp_src; u8 sp_w,sp_h,sp_c,sp_s;
const u8 pats[]={0,0, 255,255, 0x88,0x22, 0xAA,0x55, 0x77,0xDD, 255,0, 0xF0,0x0F, 0x80,0x08};
void spr_(void);
void spr(u8 id,s16 x,s16 y) { u8 w,h; h=spr_h[id]; w=(u8)(spr_w[id]+7)>>3; if (x>=PW||y>=PH||y+h<=0||x+w*8<=0) return; sp_src=(u8*)spr_data+spr_off[id]; sp_w=w; if (y<0) { u8 i=-y; sp_src+=(u16)(i*w)*2; h-=i; y=0; } if (y+h>PH) h=PH-(u8)y; sp_h=h; gy=y; sp_s=x&7; sp_c=x>>3; spr_(); }
#ifdef ASK
#ifndef CLEARED
#define CLEARED 24	/* so many lines between two looks at the clock */
#endif
void clear_to(u8 n) { u8* p=buf; while (n>CLEARED) { memset(p,0,CLEARED*STRIDE); p+=CLEARED*STRIDE; n-=CLEARED; ASK; } memset(p,0,(u16)n*STRIDE); }
#else
void clear_to(u8 n) { u16 l=(u16)n*STRIDE; memset(buf,0,l); }
#endif
void draw_init(void) { squares(); u8 i; u16 a=(u16)buf; for (i=0;i<PH+HUDH;++i) { rowtab[i]=a; a+=STRIDE; } memset(buf,0,STRIDE*(PH+HUDH)); }
#if PW>=100 && PH>=100
void letter(u8 x,u8 y,u8 c,char t) { const u8* f; u8 i; u8* d; c; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; d=(u8*)(rowtab[y*(PH/16)+(PH/16-8)/2]+x); for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void hudtext(const char* t) { u8 i,x=0; const u8* f; u8* d; while (*t) { f=font8+(u16)(u8)(*t++-32)*8; d=(u8*)(rowtab[PH+(HUDH-8)/2]+x++); for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } } }
#endif
#ifdef OFTEN
u16 pixels(void) { u16 h=0; u8 y,x; u8* p=buf; for (y=PH;y;--y) { for (x=STRIDE;x;--x) h=(h<<1|h>>15)+*p++; if (y&1) ASK; } return h; }
#else
u16 pixels(void) { u16 h=0,n; u8* p=buf; for (n=0;n<PH*STRIDE;++n) h=(h<<1|h>>15)+*p++; return h; }
#endif
