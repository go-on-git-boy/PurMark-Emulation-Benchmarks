/* draw6502.c : what goes with m6502.s */
#include "plat.h"
#if PW>=100&&!defined(TEXT)
static u8* place_(u8 y,u8 x) { return (u8*)(rowl[y]|(u16)rowh[y]<<8)+x; }
static void eight(u8* d,char t) { const u8* f; u8 i; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { *d=*f++; d+=STRIDE; } }
void letter(u8 x,u8 y,u8 c,char t) { eight(place_(y*(PH/16)+(PH/16-8)/2,x),t); }
void hudtext(const char* t) { u8 x=0; while (*t) eight(place_(PH+(HUDH-8)/2,x++),*t++); }
#endif
#ifdef MEN
/* the walking figures, moved by 0, 2, 4 and 6 points beforehand; MEN: their height */
void man_(void);
#pragma bss-name(push,"MENS")
u8 men[32*MEN*6];
#pragma bss-name(pop)
 extern const u8 spr_data[]; extern const u16 spr_off[];
void men_init(void) { u8 f,s,l,k,w=(MAN_W+7)/8,b,c,*d=men; u16 m; const u8* p; for (f=0;f<8;++f) for (s=0;s<4;++s) for (k=0;k<2;++k) { p=spr_data+spr_off[S_MAN+f]+k; for (l=0;l<MEN;++l) { d[0]=d[1]=d[2]=0; for (b=0;b<w;++b) { c=*p; if (!k) c=~c; p+=2; m=(u16)c<<(8-s-s); d[b]|=m>>8; d[b+1]|=(u8)m; } if (!k) { d[0]=~d[0]; d[1]=~d[1]; d[2]=~d[2]; } d+=3; } } }
void __fastcall__ man(u8 f,s16 x,s16 y) { if (x<0||x>PW-24||y<0||y>PH-MEN) { spr(S_MAN+f,x,y); return; } gx0=f; gx1=(u8)x>>3; gstrip=((u8)x&7)>>1; gy=y; gy1=MEN; man_(); }
#endif
