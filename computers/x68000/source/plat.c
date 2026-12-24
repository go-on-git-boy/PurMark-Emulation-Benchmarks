/* plat.c : screen, clock and sound of the Sharp X68000, without calls to its system */
#include "plat.h"
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
#define TOP 16
volatile u16 tick; void vbl(void); static u8 cur;
static const u8 RGB[16][3]={{0,0,0},{255,255,255},{210,40,40},{250,220,60},{60,90,220},{240,150,40},{20,120,40},{80,190,70},{110,110,120},{180,180,190},{130,80,40},{150,200,250},{100,150,235},{60,90,190},{170,70,190},{60,200,220}};
static void palette(u8 on) { s16 i,k; for (i=0;i<256;++i) { u16 c[3]; for (k=0;k<3;++k) c[k]=on?(RGB[i>>4][k]+RGB[i&15][k])>>4:0; R16(0xE82000+i*2)=c[1]<<11|c[0]<<6|c[2]<<1; } }
/* sprites: 128 of 16 by 16 points. Shown together with the picture they belong to */
static u16 list[128][2],at[128]; static s16 used; static u8 men_on;
void man(u8 n,s16 x,s16 y,u8 c) { s16 k; for (k=0;k<2;++k,y+=16) if (used<128&&x>-16&&x<PW) { list[used][0]=x+16; list[used][1]=y+16+TOP; at[used++]=(u16)(c+1)<<8|(u8)((n-S_MAN)*2+k+1); } }
static void men(void) { volatile u16* p=(volatile u16*)0xEB0000; s16 i; if (!used&&!men_on) return; for (i=0;i<used;++i,p+=4) { p[0]=list[i][0]; p[1]=list[i][1]; p[2]=at[i]; p[3]=3; } for (;i<128;++i,p+=4) p[3]=0; men_on=used!=0; used=0; }
/* their patterns, and nine sets of colours in which red is another one */
static void patterns(void) { static const u8 RED[9]={2,4,3,5,14,15,9,1,1}; volatile u16* p=(volatile u16*)0xEB8000; s16 n,q,x,y,i; for (i=0;i<64;++i) p[i]=0; p+=64; for (n=0;n<8;++n) { const u8* s=spr_data+spr_off[S_MAN+n]; s16 w=spr_w[S_MAN+n],h=spr_h[S_MAN+n],t; for (t=0;t<2;++t) for (q=0;q<2;++q) for (y=0;y<16;++y) for (i=0;i<2;++i) { u16 v=0; for (x=0;x<4;++x) { s16 a=q*8+i*4+x,b=t*16+y; u8 c=a<w&&b<h?s[b*w+a]:0xF0; v=v<<4|(c==0xF0?0:c==0?6:c&15); } *p++=v; } }
	for (n=0;n<9;++n) for (i=0;i<16;++i) { const u8* c=RGB[i==2?RED[n]:i==6?0:i]; R16(0xE82200+(n+1)*32+i*2)=(u16)(c[1]>>3)<<11|(u16)(c[0]>>3)<<6|(u16)(c[2]>>3)<<1; }
	for (i=0;i<512;++i) ((volatile u16*)0xEB0000)[i]=0; R16(0xEB080A)=0xFF; R16(0xEB080C)=9; R16(0xEB080E)=0x28; R16(0xEB0810)=0x10; R16(0xEB0808)=0x200; }
void show(void) { s16 k; u16 t=tick; while (t==tick); men(); for (k=0;k<4;++k) { R16(0xE80018+k*4)=0; R16(0xE8001A+k*4)=cur?256:0; } cur^=1; scr=(u16*)0xC00000+(cur?256*512:0)+TOP*512; }
void blank(void) { u32* p=(u32*)0xC00000; u16 i; palette(0); used=0; men(); for (i=0;i<32768;++i) { *p++=0; *p++=0; } for (i=0;i<32768;++i) { *p++=0; *p++=0; } }
void look(u8 k) { (void)k; palette(1); }
static void opm(u8 r,u8 v) { while (R8(0xE90003)&128); R8(0xE90001)=r; __asm__ volatile("nop; nop; nop"); while (R8(0xE90003)&128); R8(0xE90003)=v; __asm__ volatile("nop; nop; nop"); }
static const u8 KC[12]={0,1,2,4,5,6,8,9,10,12,13,14};
void voice(u8 n,u8 note,u8 loud) { static u8 was[3]={255,255,255}; if (note==255) { opm(8,n); was[n]=255; return; } opm(0x78+n,(15-loud)*2+(n?10:6)); if (was[n]==note) return; was[n]=note; opm(8,n); opm(0x28+n,(note/12+(n==2?1:2))<<4|KC[note%12]); opm(8,0x78|n); }
void drum(u8 a) { opm(8,7); if (a) opm(8,0x78|7); }
/* four operators in the order M1 M2 C1 C2; way 4: two pairs */
static void sound(void) { u16 i; s16 v,o; opm(1,2); opm(1,0); for (i=8;i<0x100;++i) opm(i,i>=0x60&&i<0x80?127:0); for (i=0;i<8;++i) opm(8,i); for (v=0;v<8;++v) { opm(0x20+v,0xC0|(v==7?7:(3<<3)|0)); for (o=0;o<4;++o) { u8 a=v+o*8; opm(0x40+a,o==0?2:1); opm(0x60+a,o==0?30:o==1?40:o==2?36:127); opm(0x80+a,0x1F); opm(0xA0+a,v==7?18:o==3?7:10); opm(0xC0+a,0); opm(0xE0+a,v==7?0x0F:0x28); } } opm(0x0F,0x80|28); opm(0x7F,8); opm(0x2F,0x50); }
void tick_(void) { ++tick; music(); }
void pc_main(void) { static const u16 C[9]={0x2D,0x04,0x06,0x26,0x237,0x05,0x28,0x228,0x1B}; s16 i; R8(0xE8E007)=0; R16(0xE80028)=0x110; for (i=0;i<9;++i) R16(0xE80000+i*2)=C[i]; for (i=9;i<20;++i) R16(0xE80000+i*2)=0; R16(0xE80028)=0x110; R16(0xE82400)=1; R16(0xE82500)=0x12E4; R16(0xE82600)=0x004F;
	R8(0xE88007)=0; R8(0xE88009)=0; R8(0xE88013)=0; R8(0xE88015)=0; R8(0xE88017)=0x40; R8(0xE88003)&=~0x10; *(volatile u32*)0x118=(u32)vbl; R8(0xE8E001)=15; sound(); patterns(); draw_init(); cur=0; scr=(u16*)0xC00000+TOP*512; blank(); R8(0xE88009)=0x40; R8(0xE88015)=0x40; __asm__ volatile("move.w #0x2000,%sr"); main_(); }
