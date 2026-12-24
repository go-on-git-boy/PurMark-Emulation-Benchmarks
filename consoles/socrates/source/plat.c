/* plat.c : screen, clock and sound of the Socrates, and what goes with draw.s */
#include "plat.h"
u8 gc,gx0,gx1,gy,gy1,gstrip; const u8* sp_src; u8 sp_n,sp_gap,sp_h,sp_c;
void spr_(void); void fill(u8 n); void wipe(void); u8* rowptr(void); void pal(u8 n,u8 line,u8 lines,u8 v);
u16 now(void) { u16 a; do a=tick; while (a!=tick); return a; }
void show(void) { u8 t; shown=base>>3; base^=8; t=(u8)tick; while (t==(u8)tick); }
void blank(void) { wipe(); show(); wipe(); show(); }
void clear_to(u8 n) { gy=0; gc=Q(X_,X_); fill(n); }
void spr(u8 id,s16 x,s16 y) { u8 w=spr_w[id],h=spr_h[id],o=(u8)x&1,l; const u8* p; s16 c=x>>1; if (y>=PH||c>=PW/2||y+h<=0) return; p=spr_data+spr_off[id]; if (o) p+=(u16)h*(u8)((u8)(w+1)>>1); w=(u8)(w+1+o)>>1; if (c+w<=0) return;
	if (y<0) { l=-y; p+=(u16)w*l; h-=l; y=0; } if (y+h>PH) h=PH-(u8)y; sp_gap=0; l=w; if (c<0) { sp_gap=-c; p+=sp_gap; l-=sp_gap; c=0; } if (c+l>PW/2) { o=(u8)c+l-PW/2; sp_gap+=o; l-=o; } sp_src=p; sp_n=l; sp_h=h; sp_c=c; gy=y; spr_(); }
static const u8 TWO[4]={0,0xF0,0x0F,0xFF};
static void glyph(u8 c,char t) { const u8* f; u8 i,b; u8* d; if (t>='a') t-=32; f=font8+(u16)(u8)(t-32)*8; for (i=0;i<8;++i) { d=rowptr()+(s8)gx0; b=*f++; *d=TWO[b>>6]&c; d[1]=TWO[b>>4&3]&c; d[2]=TWO[b>>2&3]&c; d[3]=TWO[b&3]&c; ++gy; } }
void letter(u8 x,u8 y,u8 c,char t) { gy=(u8)(y*13+8-TOP); gx0=x*4-24; glyph(c,t); }
void hudtext(const char* t) { gx0=0; while (*t) { gy=PH+2; glyph(C_T1,*t++); gx0+=4; } }
/* the colours: luma * 16 + hue. Ours for all scenes, then number 15 from the top of the picture on: lines, colour */
static const u8 OURS[7]={0x30,0xFF,0xF4,0x00,0x2F,0x06,0xF8};
static const u8 LINES[5][24]={
 {8,0x38, 8,0x78, 8,0xB8, 8,0x73, 8,0xF3, 5,0xC3, 7,0x44, 12,0x24, 36,0x14, 0},
 {12,0x33, 10,0x73, 10,0xF3, 8,0xC3, 0},
 {10,0x3E, 10,0x7E, 10,0xB1, 10,0x71, 10,0xF1, 10,0xC1, 30,0x01, 0},
 {17,0x10, 13,0x20, 12,0x00, 8,0x90, 8,0x86, 12,0x06, 30,0x0C, 0},
 {100,0x30, 0} };
void look(u8 k) { const u8* p=LINES[k]; u8 y=TOP,i; for (i=0;i<7;++i) pal(i+8,0,0,OURS[i]); pal(15,0,0,0x30); while (*p) { pal(15,y,p[0],p[1]); y+=p[0]; p+=2; } }
/* a tone: 13983 / (n + 1) a second. Two voices: the tune, and bass and drum in turn */
static const u8 TONE[40]={212,200,189,178,168,159,150,141,133,126,119,112,106,100,94,89,84,79,75,70,66,63,59,56,53,50,47,44,42,39,37,35,33,31,29,28,26,25,23,22};
void voice(u8 n,u8 note,u8 loud) { if (n==1) return; if (n) n=1; if (note==255) { outp(0x12+n,0); return; } outp(0x10+n,TONE[note>39?39:note]); if (loud>10) loud=10; outp(0x12+n,0x10|(n?10:loud>>1)); }
void drum(u8 a) { if (a) { outp(0x11,255); outp(0x13,0x1B); } }
void setup(void) { u8 i; squares(); base=9; shown=0; outp(0x20,0); outp(0x21,0); for (i=0x10;i<0x15;++i) outp(i,0); outp(0x60,0); }
