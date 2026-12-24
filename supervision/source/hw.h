/* hw.h : the console's own part. The picture is put together in memory, 160 by 136 points, and copied to the display's memory when it is ready. start.S has the loops */
#define R8(a) (*(volatile u8*)(a))
#define R16(a) (*(volatile u16*)(a))
#define V 136
#define BUF ((u8*)0x200)
#define VRAM 0x4000
#define ROW(y) (VRAM+(8+(y))*48)
extern volatile u16 tick,shown_; extern volatile u8 ready; u8 every,song,bang,first_; extern u8 sc_; static u8 sc,ln,far_,near_; static u16 lat; extern u8 bank_;
extern const u8 squares[]; /* a quarter of the square of 0 to 511, low bytes and high bytes */
u16 mul8a(u8 a,u8 b);
#define mul8 mul8a
/* start.S: 40 bytes to one line; to two lines through a table; a thing; a column from line y down */
void copy_line(u8* to,const u8* from); void copy_two(u8* to,const u8* from,u8 other); void put_thing(void); void column(u8 x,u8 y,u8 v);
extern u8 t_first,t_last,t_rows,t_step,t_shift; extern u8 *t_to; extern const u8* t_from; extern u8 *l_to;
#define bank(n) (R8(0x2026)=bank_=(n)<<5|9)
#define FAR __attribute__((section(".far"),noinline))	/* in the block of BATTLE's things and the letters */
#define FAR_ON bank(6)
/* ---- behind */
static const u16 SKY_[3]={SKY0,SKY1,SKY2},LAND_[3]={LAND0,LAND1,LAND2};
static void fill_(u8 a,u8 b,u8 x) { const u8* p; bank(far_); p=(const u8*)(SKY_[sc]+a*144u)+((x&127)>>2)+(x&2?72:0); for (;a<b;a++) { copy_line(l_to,p); l_to+=40; p+=144; } lat=LAND_[sc]; bank(near_); }
static const u16 shift_at[4]={0,104,208,312};
static void line_(u8 x,u8 b) { copy_two(l_to,(const u8*)(lat+shift_at[x&3]+(x>>2)),b); l_to+=80; lat+=416; }
/* ---- in front: kept in a list, the last one is drawn first */
static u8 nf,fid[MAX+8],ffl[MAX+8]; static s16 fx[MAX+8]; static s8 fy[MAX+8]; extern const u8 row_l[],row_h[];
void obj_begin(void) { nf=0; l_to=BUF; ln=0; }
static void obj(u8 id,s16 x,s16 y,u8 f) { if (nf>=MAX+8||y<=-32||y>=V||x<=-32||x>=W) return; fid[nf]=id; ffl[nf]=f; fx[nf]=x; fy[nf++]=y>127?y-256:y; }
static u8 things_b; static const u16 THINGS_[4]={THINGS0,THINGS1,THINGS2,THINGS3};
static __attribute__((noinline)) void draw_things(void) { u8 i,id,h,w,r; s16 y; s8 bx; u16 from; bank(things_b); for (i=nf;i;) { i--; id=fid[i]; from=ffl[i]?om_l[id]|om_h[id]<<8:ob_l[id]|ob_h[id]<<8; w=ob_w[id]; h=ob_y[id]; y=(u8)fy[i]; if (y>=V) y-=256;
		from+=THINGS_[sc]; r=0; t_step=w+2; if (y<0) { r=(u8)-y; if (r>=h) continue; h-=r; while (r) { from+=t_step; r--; } } if (y+h>V) h=V-(u8)y;
		t_shift=(u8)fx[i]&3; bx=fx[i]>>2; t_first=bx<0?-bx:0; t_last=w+(t_shift?1:0); if (bx+t_last>40) t_last=40-bx; if ((s8)t_last<=(s8)t_first) continue; r=y<0?0:y; t_to=(u8*)(row_l[r]|row_h[r]<<8)+bx-1; t_from=(const u8*)from; t_rows=h; put_thing(); } }
/* ---- the line at the bottom, written into the display's memory at once */
static u8 bar_n; static const u8 twice[16]={0x00,0x03,0x0C,0x0F,0x30,0x33,0x3C,0x3F,0xC0,0xC3,0xCC,0xCF,0xF0,0xF3,0xFC,0xFF};
static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"};
/* a letter: x in steps of 8 points, y in points; light on black or black on light */
static FAR void letter(u8 x,u8 y,char c,u8 inv) { u8 i,b; u8* o=(u8*)(VRAM+y*48u+x*2); const u8* f; f=(const u8*)FONT+(c-32)*8; for (i=0;i<8;i++) { b=f[i]; o[0]=twice[b&15]^inv; o[1]=twice[b>>4]^inv; o+=48; } }
static FAR void status_(u8 n) { const char* t=NAMES[n]; u8 i,x=1; u8* o; for (i=0;i<8;i++) { o=(u8*)ROW(V+i); for (x=0;x<40;x++) o[x]=0xFF; } x=1; while (*t) letter(x++,8+V,*t++,0xFF); for (i=1;i<7;i++) { o=(u8*)ROW(V+i); for (x=18;x<38;x++) o[x]=i==1||i==6?0:0xFF; } bar_n=0; }
static void status(u8 n) { bank(6); status_(n); }
static void bar(void) { u8 i,m; u8* o; if (bar_n>=80) return; m=bar_n&2?0:0xF0; o=(u8*)ROW(V+2)+18+(bar_n>>2); bar_n+=2; for (i=0;i<4;i++) { *o=m; o+=48; } }
static void clear(u8 v) { u8* o=(u8*)VRAM; do *o++=v; while (o!=(u8*)(VRAM+0x1FE0)); }
static void off(void) { while (ready); every=1; }
void scene_load(u8 n) { off(); sc=sc_=n; clear(0xFF); far_=n*2; near_=n==0?1:n==1?2:5; if (n==0) { far_=1; near_=0; things_b=1; } else if (n==1) { far_=3; near_=2; things_b=3; } else if (n==2) { far_=4; near_=5; things_b=5; } else things_b=6; bank(things_b); }
void scene_on(void) { while (ready); }
/* ---- walls: 40 upright strips; stones have dark joints */
#define HHSS
#define TEXU
static u8 hh[NC],ss[NC],tu[NC];
#define draw_walls draw_walls
#define WALLS static FAR void draw_walls(void) { u8 i,h,k,s,v,j,last=9,ls=99; for (i=0;i<NC;i++) { h=tall[zb[i]]; s=ss[i]>>4; k=h>HORIZ?0:HORIZ-h; v=(s&1)?0x66:s==0?0x00:s==2?0x55:0x11; column(i,0,0xAA); j=tu[i]>>6; if (s==ls&&j!=last) v|=3; last=j; ls=s; column(i,k,v); h>>=1; if (h<HORIZ) { column(i,HORIZ+h*2,0x99); } \
	{ u8* o=BUF+i; u8 y=h; static const u8 dark=0xFF; *(u8*)((row_l[HORIZ]|row_h[HORIZ]<<8)+i)=dark; if (y<HORIZ) { *(u8*)((row_l[HORIZ-y]|row_h[HORIZ-y]<<8)+i)=dark; *(u8*)((row_l[HORIZ+y]|row_h[HORIZ+y]<<8)+i)=dark; } if (h*2<HORIZ) { *(u8*)((row_l[k]|row_h[k]<<8)+i)=dark; *(u8*)((row_l[HORIZ+h*2]|row_h[HORIZ+h*2]<<8)+i)=dark; } } } }
/* ---- pages with letters */
void page(void) { off(); sc=9; clear(0); }
void page_show(void) {}
static FAR void text(u8 x,u8 y,const char* t) { while (*t) letter(x++,y*12+14,*t++,0); }
static FAR void large(u8 y,const char* t) { u8 n=0,i,k,b,x; u8* o; const u8* f; while (t[n]) n++; x=W/2-n*7; for (;*t;t++,x+=14) { f=(const u8*)FONT+(*t-32)*8; for (i=0;i<16;i++) { b=f[i>>1]; o=(u8*)(VRAM+(y+2+i)*48u); for (k=0;k<16;k++) if (b>>(k>>1)&1) o[(u8)(x+k)>>2]|=(i>8?2:3)<<(((x+k)&3)<<1); } } }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
void present(void) { draw_things(); ready=1; while (ready); }
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n],a; if (ch==1) return; a=ch?0x2014:0x2010; if (!n) v=0; if (!v) { R8(a+2)=0; R8(a+3)=0; return; } R8(a)=(u8)p; R8(a+1)=p>>8; R8(a+2)=0x60|v; R8(a+3)=0xFF; }
static void noise(u8 v) { R8(0x2028)=0x40|(v>15?15:v); R8(0x2029)=0xFF; R8(0x202A)=v?0x1F:0; }
__attribute__((interrupt_norecurse)) void vblank_c(void) { music(); }
void game(void);
int main(void) { every=1; R8(0x2000)=160; R8(0x2001)=160; R8(0x2002)=0; R8(0x2003)=0; game(); return 0; }
