/* fb.h : for consoles whose program paints the whole picture by itself: 320 by 240 points of 16 bits. The game counts 256 points across, the picture has five for every four of them.
   The console's own file gives: FB_ (where to paint now), flip_() (show it), tick (60 a second), RATE and calls sound_() for new sound */
#define V 232
#ifndef datafile
extern const u8 datafile[];
#endif
#ifndef tick
extern volatile u16 tick;
#endif
u16 shown_; u8 every,song,bang,first_; static u8 sc;
static const u32 BACK_[3]={BACK0,BACK1,BACK2};
#ifndef BLACK
#define BLACK 0
#endif
#ifndef HOT
#define HOT
#endif
#ifndef COPYLINE
#define COPYLINE(o,p) { u8 n=20; do { u32 a=p[0],b=p[1],c=p[2],d=p[3]; o[0]=a; o[1]=b; o[2]=c; o[3]=d; a=p[4]; b=p[5]; c=p[6]; d=p[7]; o[4]=a; o[5]=b; o[6]=c; o[7]=d; p+=8; o+=8; } while (--n); }
#endif
/* ---- behind */
static u8 ln; static u16 wide_(u16 x) { return (u16)((x&255)*5)>>2; }
static HOT void row_(u8 to,u16 y,u16 x) { const u32* p=(const u32*)(datafile+BACK_[sc]+(u32)y*2560+((x&1)?1280:0)+((x>>1)<<2)); u32* o=(u32*)(FB_+(u32)to*320); COPYLINE(o,p) }
static void fill_(u8 a,u8 b,u16 x) { ln=b; x=wide_(x); for (;a<b;a++) row_(a,a,x); }
static void line_(u16 x,u8 b) { row_(ln,b?ln+LH:ln,wide_(x)); ln++; }
/* ---- in front: the first one of the list is the foremost */
typedef struct { s16 x,y; u32 p; } THING; static THING list_[256]; static u16 nl;
static void obj_begin(void) { nl=0; }
#define obj obj
static void obj(u8 id,s16 x,s16 y,u8 f) { const u32* t=thing_+(u16)id*5; THING* l; s16 w=(s16)t[2]; if (nl>=256) return; l=list_+nl; l->x=(s16)(((x+(s16)t[3])*5)>>2)-(w>>1); l->y=y+(s16)t[4]-w; if (l->x<=-w||l->x>=320||l->y<=-w||l->y>=V) return; 
#ifdef OWN_PAINT
	l->p=(u16)id*2+(f?1:0); nl++; }
#else
	l->p=t[f?1:0]; nl++; }
static HOT void paint(const u16* p,s16 x,s16 y) { s16 w=*p++,h=*p++; u16* d=(u16*)FB_+(s32)y*320+x; if (x>=0&&x+w<=320) { for (;h;h--,d+=320,y++) { u16 k=*p++; u16* o=d; if (y>=V) return; if (y<0) { while (k--) { p++; p+=1+*p; } continue; } while (k--) { u16 n; o+=*p++; n=*p++; do *o++=*p++; while (--n); } } }
	else for (;h;h--,d+=320,y++) { u16 k=*p++; s16 a=x; if (y>=V) return; while (k--) { u16 n; a+=*p++; n=*p++; do { if (y>=0&&(u16)a<320) d[a-x]=*p; a++; p++; } while (--n); } } }
#endif
/* ---- walls: 160 upright strips two points wide */
#define HHSS
#define TEXU
static u8 hh[NC],ss[NC],tu[NC]; static u16 wh[NC];
#define FINE wh[i]=d<40?830:(u16)(33032u/d); /* how high the wall is, in points */
#ifdef TWO_ROWS /* near walls: two lines at once */
static HOT void strip2(u32* o,const u16* p,u32 t,u32 st,u16 n) { u32 a;
#define TWO_ a=p[t>>16&63]; t+=st; a|=a<<16; o[0]=a; o[160]=a; o+=320;
	st<<=1; for (;n>=16;n-=16) { TWO_ TWO_ TWO_ TWO_ TWO_ TWO_ TWO_ TWO_ } for (;n>=2;n-=2) { TWO_ } }
#else
#define strip2 strip
#endif
static HOT void strip(u32* o,const u16* p,u32 t,u32 st,u16 n) { u32 a;
#define ONE_ a=p[t>>16&63]; t+=st; *o=a|a<<16; o+=160;
	for (;n>=8;n-=8) { ONE_ ONE_ ONE_ ONE_ ONE_ ONE_ ONE_ ONE_ } while (n--) { ONE_ } }
#ifndef ROOMLINE
#define ROOMLINE(o,a,b) { u8 k=20; do { o[0]=a; o[1]=b; o[2]=a; o[3]=b; o[4]=a; o[5]=b; o[6]=a; o[7]=b; o+=8; } while (--k); }
#endif
static HOT void room_lines(void) { const u32* p=(const u32*)(datafile+ROOM); u32* o=(u32*)FB_; u8 n=V; do { u32 a=*p++,b=*p++; ROOMLINE(o,a,b) } while (--n); }
#define draw_walls draw_walls
#define WALLS static HOT void draw_walls(void) { u8 i; room_lines(); for (i=0;i<NC;i++) { u32* o=(u32*)FB_+i; u16 h=wh[i],top,n; u8 s=ss[i]>>4,d=zb[i]>>5,k=h>=130?0:h>=60?1:2; const u16* p; u32 t,st; \
	if (h<4) h=4; if (d>3) d=3; if (s&1) d++; p=(const u16*)(datafile+WALLTEX)+((u32)((s>>1)*5+d)*3+k)*4096+((tu[i]>>2)<<6); st=(64ul<<16)/h; t=st>>1; top=h>=V?0:(V-h)>>1; n=h>=V?V:h; if (h>V) t+=st*((h-V)>>1); if (st<0x8000) strip2(o+(u32)top*160,p,t,st,n); else strip(o+(u32)top*160,p,t,st,n); } }
/* ---- letters of five by seven squares, enlarged */
static void rect(s16 x,s16 y,u8 w,u8 h,u16 c) { u16* o=(u16*)FB_+(s32)y*320+x; for (;h;h--,o+=320) { u8 i; for (i=0;i<w;i++) o[i]=c; } }
static void letters_(s16 x,s16 y,const char* t,u8 z,u16 c) { for (;*t;t++,x+=z*6) { const u8* f=LET+(u16)(u8)(*t-32)*7; u8 i,j; for (j=0;j<7;j++) for (i=0;i<5;i++) if (f[j]&(16>>i)) rect(x+i*z,y+j*z,z,z,c); } }
#define SHADE COLOR(1,1,3)
#define OWNTEXT
static void text(u8 x,u8 y,const char* t) { letters_(41+x*12,19+y*18,t,2,SHADE); letters_(40+x*12,18+y*18,t,2,COLOR(31,31,31)); }
static void large_(u8 y,const char* t) { const char* e=t; u8 n; while (*e) e++; n=(u8)(e-t); letters_(162-n*9,y+2,t,3,SHADE); letters_(160-n*9,y,t,3,COLOR(31,24,8)); }
#define BIG_TITLE large_(22,SYSNAME); large_(54,"BENCHMARK");
/* ---- the line at the bottom */
static u8 bar_n; static const char* name_;
static void status(u8 n) { static const char* const T[4]={"FLIGHT","RACE","CROWD","BATTLE"}; name_=T[n]; bar_n=0; }
static void bar(void) { if (bar_n<80) bar_n+=2; }
static void bottom(void) { rect(0,V,160,8,BLACK); rect(160,V,160,8,BLACK); letters_(8,V+1,name_,1,COLOR(31,31,31)); rect(152,V+1,160,1,COLOR(31,31,31)); rect(152,V+6,160,1,COLOR(31,31,31)); if (bar_n) rect(152,V+2,bar_n*2,4,COLOR(31,24,8)); }
static void wait_flip(void) { while ((u16)(tick-shown_)<every); flip_(); shown_=tick; }
#ifndef OWN_PAINT
#define PAINT(l) paint((const u16*)(datafile+THINGS+l->p),l->x,l->y);
#endif
static void present(void) { while (nl) { THING* l=list_+--nl; PAINT(l) } bottom(); wait_flip(); }
static void scene_load(u8 n) { u16 y; sc=n; every=1; for (y=0;y<240;y++) { u32* o=(u32*)FB_+(u32)y*160; u8 i; for (i=0;i<160;i++) o[i]=BLACK*65537u; } wait_flip(); }
static void scene_on(void) {}
static void page(void) { const u32* p=(const u32*)(datafile+PAPER); u32* o=(u32*)FB_; u16 y; for (y=0;y<240;y++) COPYLINE(o,p) every=1; }
static void page_show(void) { wait_flip(); }
#ifndef OWN_SOUND
/* ---- sound: two pulses, a triangle, noise; made here, one side and the other the same */
static u16 fr_[3],ph_[3]; static s16 vo_[3]; static s16 nv_; static u16 nr_=1;
static void tone(u8 c,u8 n,u8 v) { if (v&&n) { fr_[c]=period[n]; vo_[c]=(s16)v*(c==2?420:c?200:240); } else vo_[c]=0; }
static void noise(u8 v) { nv_=(s16)v*230; }
#define OWN_CELLS
#include "cells.h"
static u16 left_;
static HOT void sound_(s16* o,u16 n) { u16 a=ph_[0],b=ph_[1],c=ph_[2]; while (n) { u16 k; s16 v0,v1,v2,nv=nv_; if (!left_) { music(); left_=RATE/60; nv=nv_; } k=left_<n?left_:n; left_-=k; n-=k; v0=vo_[0]; v1=vo_[1]; v2=vo_[2];
	do { s16 s=(a<0x4000?v0:-v0/3)+(b<0x8000?v1:-v1); a+=fr_[0]; b+=fr_[1]; c+=fr_[2]; if (v2) s+=(s16)(((s32)((c&0x8000?~c:c)&0x7FFF)-0x4000)*v2>>14); if (nv) { nr_=nr_&1?nr_>>1^0xB400:nr_>>1; s+=nr_&1?nv:-nv; } PUT_SOUND(o,s) } while (--k); } ph_[0]=a; ph_[1]=b; ph_[2]=c; }
#endif
