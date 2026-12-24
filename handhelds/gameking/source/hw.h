/* hw.h : the console's own part. The picture is made with one byte for each point and then packed, four points in a byte, into the one of two pictures that isn't shown */
#define R8(a) (*(volatile u8*)(a))
#define FAR __attribute__((section(".far"),noinline))
#define FAR_ON
#define CW 48
#define CH 32
extern volatile u16 tick; static u16 shown_; u8 every,song,bang,first_; static u8 sc,nl,flip_,all_; static u8 pnt[CH][CW]; static u8 lx_[CH],lb_[CH],sh_[24];
#define HHSS
static u8 hh[NC],ss[NC];
extern u8 vol0,vol1,vol2,noi; extern u16 inc0,inc1,inc2;
extern const u8 squares[]; u16 mul8a(u8 a,u8 b);
#define mul8 mul8a
void pack(u8* to,const u8* from);
static void fill_(u8 a,u8 b,s16 x) { u8 v=(u8)(x>>2)&63; for (a>>=2,b>>=2;a<b;a++) sh_[a>>1]=v; }
static void line_(s16 x,u8 b) { lx_[nl]=(u8)(x>>2); lb_[nl]=b?1:0; nl++; }
static void image(u8 r,u8 at) { static const u8* const P[3]={PIC0,PIC1,PIC2}; const u8* p=P[sc]+((u16)r<<6); u8* q=pnt[r]; u8 i; at&=63; for (i=0;i<CW;i++) { q[i]=p[at]; at=(at+1)&63; } }
static void span(u8* p,u8 n,u8 c) { while (n) p[--n]=c; }
static void land(u8 l,u8* p) { u8 b=lb_[l],c,sp; s8 x=(s8)lx_[l]; 
	if (sc==0) { span(p,CW,b?1:2); c=b?2:1; sp=LSP[l]; x+=CW/2; while (x>=(s8)sp) x-=sp; while (x<0) x+=sp; for (;x<CW;x+=sp) p[x]=c; }
	else { s8 w=RWI[l],a,e; span(p,CW,1); if (b) for (c=(l*5)&7;c<CW;c+=8) p[c]=2; x+=CW/2; a=x-w; e=x+w; if (a<0) a=0; if (e>CW) e=CW; if (e>a) span(p+a,e-a,2); a=x-w-1; c=b?3:0; if (a>=0&&a<CW) p[a]=c; if (e>=0&&e<CW) p[e]=c; if (b&&x>=0&&x<CW) p[x]=0; } }
void obj_begin(void) { nl=0; }
static u8 nt; static u8 t_i[40],t_f[40]; static s8 t_x[40],t_y[40];
/* kept in a list: the last one is drawn first */
static void obj(u8 id,s16 x,s16 y,u8 f) { if (nt>=40||x<-34||x>=W||y<-34||y>=CH*4) return; t_i[nt]=id; t_f[nt]=f; t_x[nt]=(s8)((x+2)>>2); t_y[nt++]=(s8)((y+2)>>2); }
static void thing(u8 k) { const u8* p=objl+(t_f[k]?objm:objo)[t_i[k]]; u8 w=p[0],h=p[1],i,v; s8 x=t_x[k]+(s8)p[2],y=t_y[k]+(s8)p[3]; p+=4; for (;h;h--,y++,p+=w) { if (y<0||y>=CH) continue; { u8* q=pnt[y]; s8 a=x; for (i=0;i<w;i++,a++) { v=p[i]; if (v<4&&(u8)a<CW) q[(u8)a]=v; } } } }
/* walls: two greys in turn, the picture is dark above and light below */
static const u8 WC[6][2]={{1,1},{2,1},{2,2},{3,2},{0,0},{1,0}};
#define draw_walls draw_walls
static void draw_walls(void) { u8 i,r; for (i=0;i<CW;i++) { u8 h=(hh[i]+2)>>2,c0,c1; const u8* c=WC[ss[i]>>4]; u8* p=&pnt[0][i]; if (h>16) h=16; c0=c[i&1]; c1=c[(i&1)^1]; for (r=0;r<16;r++,p+=CW) *p=(u8)(15-r)<h?((r&1)?c1:c0):3; for (;r<CH;r++,p+=CW) *p=(u8)(r-16)<h?((r&1)?c1:c0):((r+i)&3)?0:1; } }
static void tiny(u8 x,u8 y,char c,u8 a,u8 b) { const u8* f=TINY+(u8)(c-32)*5u; u8 r,k; for (r=0;r<5;r++) for (k=0;k<4;k++) pnt[y+r][x+k]=(f[r]<<k&4)?a:b; }
static void words(u8 x,u8 y,const char* t) { for (;*t;x+=4) tiny(x,y,*t++,3,0); }
static const char* const NAMES[4]={"FLIGHT","RACE","CROWD","BATTLE"}; static u8 bar_n;
static void out(void) { u8 v=flip_?0x20:0x22; pack((u8*)((u16)v<<8),&pnt[0][0]); while ((u16)(tick-shown_)<every); R8(0x41)=v; flip_^=1; do shown_=tick; while (shown_!=tick); }
void present(void) { u8 r,i; if (sc<2) { for (r=0;r<LAND/4;r++) image(r,sh_[r>>1]); for (i=0;r<CH;r++,i++) land(i,pnt[r]); } else if (sc==2) { for (r=0;r<BAND3/4;r++) image(r,sh_[r>>1]); for (i=0;r<CH;r++,i++) image(r,lx_[i]); }
	while (nt) thing(--nt); { const char* t=NAMES[sc]; if (bar_n<10) for (i=1;*t;i+=4) tiny(i,1,*t++,3,0); for (r=0;r<CW;r++) { pnt[CH-1][r]=r<bar_n?3:0; } } out(); }
static void status(u8 n) { (void)n; bar_n=0; }
static void bar(void) { if (bar_n<CW) bar_n+=1+(((++all_)&4)?1:0); if (bar_n>CW) bar_n=CW; }
void scene_load(u8 n) { sc=n; nt=0; all_=0; }
void scene_on(void) {}
void page(void) { sc=9; every=1; nt=0; span(&pnt[0][0],255,0); { u16 i; u8* p=&pnt[0][0]; for (i=0;i<CW*CH;i++) p[i]=0; } }
void page_show(void) { out(); }
static void text(u8 x,u8 y,const char* t) { words(x,y,t); }
static void tone(u8 ch,u8 n,u8 v); static void noise(u8 v);
#include "cells.h"
static void tone(u8 ch,u8 n,u8 v) { u16 p=period[n]; v=n?v:0; __asm__ volatile("sei"); if (ch==0) { inc0=p; vol0=v; } else if (ch==1) { inc1=p; vol1=v; } else { inc2=p; vol2=v; } __asm__ volatile("cli"); }
static void noise(u8 v) { noi=v; }
__attribute__((interrupt_norecurse)) void vblank_c(void) { music(); }
void game(void);
int main(void) { every=1; game(); return 0; }
static void num(u8 x,u8 y,u16 v) { do { x-=4; tiny(x,y,'0'+(char)(v%10),3,0); v/=10; } while (v); }
/* two pages of 48 by 32 points */
#define OWNPAGES \
static FAR void title(void) { u8 i,r,k; page(); for (i=0;i<8;i++) for (r=0;r<7;r++) for (k=0;k<5;k++) if (BIGF[i*7+r]<<k&16) pnt[1+r][i*6+k]=3; words(6,10,"BENCHMARK"); words(4,16,"42 SECONDS"); words(4,22,"NO BUTTONS"); words(6,27,"VERSION"); num(42,27,VERSION); page_show(); wait_for(PART<0?HZ*4:4); } \
static void result(void) { u8 i; page(); words(1,1,"FPS"); for (i=0;i<4;i++) { u16 f=fps[i]/10; num(i&1?46:32,i>>1?7:1,f); } words(1,7,"FPS"); words(1,14,"CHECK V"); num(38,14,VERSION); hex(1,20,ck1,ck2); words(1,26,ck1==(u16)(EXPECT>>16)&&ck2==(u16)EXPECT?"RIGHT":"WRONG"); page_show(); for (;;) wait_for(HZ); }
