/* plat.c : screens and sound of the Apple III */
#include "plat.h"
#define VIA0(n) (*(volatile u8*)(0xFFD0+(n)))
#define SW(a) (*(volatile u8*)(0xC000+(a)))
/* start.s: these reach the pictures, which are in another bank */
extern u8* vd; 
#pragma zpsym("vd")
extern u8 page,level,row_l[],row_h[],H1[]; void copy_out(void); void __fastcall__ vput(u8 v); void __fastcall__ vline(u8 v); void __fastcall__ vmid(u8 v);
/* colours: 0 black, 1 red, 2 dark blue, 3 violet, 4 dark green, 5 grey, 6 blue, 7 light blue, 8 brown, 9 orange, 10 light grey, 11 pink, 12 green, 13 yellow, 14 blue-green, 15 white. Points*16+paper */
static const u8 BANDS[4][11]={ {68,0xF6,92,0xC4,12,0xD0,0}, {64,0x87,32,0xC0,64,0xC0,12,0xD0,0}, {96,0xF6,48,0xD4,16,0x98,12,0xD0,0}, {30,0x20,90,0xF0,40,0x90,12,0xD0,0} };
static u8 text_;
static void mids(u8 y,u8 n,u8 v) { for (;n;--n,++y) { vd=(u8*)((row_l[y]|(u16)(row_h[y]+0x20)<<8)+4); vmid(v); vd+=0x4000; vmid(v); } }
static void lines(u8 y,u8 n,u8 v) { for (;n;--n,++y) { vd=(u8*)(row_l[y]|(u16)(row_h[y]+0x20)<<8); vline(v); vd+=0x4000; vline(v); } }
void show(void) { if (!text_) { copy_out(); if (page) SW(0x55)=0; else SW(0x54)=0; page^=0x40; } }
void blank(void) { u8 y; for (y=0;y<192;++y) { vd=(u8*)(row_l[y]|(u16)row_h[y]<<8); vline(0); vd+=0x4000; vline(0); } }
void paper(void) { text_=1; blank(); lines(0,24,0xD2); lines(24,168,0xF2); SW(0x54)=0; page=0x40; }
void look(u8 k) { const u8* b; u8 y=10; if (k>3) return; text_=0; blank(); lines(0,192,0); for (b=BANDS[k];*b;b+=2) { mids(y,*b,b[1]); y+=*b; } }
/* letters straight to the screen, 7 points wide */
void type(u8 x,u8 y,const char* t) { const u8* f; u8 i,c; while ((c=*t++)) { if (c>='a') c-=32; f=font8+(u16)(u8)(c-32)*8; for (i=0;i<8;++i) { vd=(u8*)((row_l[y+i]|(u16)row_h[y+i]<<8)+x); vput(H1[*f++]); } ++x; } }
/* one voice: a timer switches the 6-bit output between two levels, start.s. Half a wave at 1022727 steps a second */
static const u16 HALF[52]={5528,5218,4925,4648,4388,4141,3909,3689,3482,3287,3102,2928,2764,2609,2462,2324,2194,2071,1954,1845,1741,1643,1551,1464,1382,1304,1231,1162,1097,1035,977,922,871,822,776,732,691,652,616,581,548,518,489,461,435,411,388,366,345,326,308,290};
void voice(u8 n,u8 note,u8 loud) { u16 p; if (note==255) { VIA0(14)=0x40; level=0; return; } p=HALF[note>51?51:note]-2; VIA0(4)=(u8)p; VIA0(5)=p>>8; level=loud<<2; VIA0(14)=0xC0; }
void drum(u8 a) { }
void setup(void) { blank(); SW(0x51)=0; SW(0x52)=0; SW(0x57)=0; SW(0x54)=0; SW(0xD8)=0; SW(0xDA)=0; page=0x40; }
