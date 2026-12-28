/* PurMark for the Arduboy, version 2. It plays by itself the same way every time: the title, FLIGHT, RACE, CROWD,
   BATTLE and the result page. Made from this folder and avr-libc; also builds on a computer (-DHOST) to say what every
   picture must hold. NOFARTS / NOMUSIC leave those out, for measuring loudness. */
#include <stdint.h>
#include <string.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32; typedef int32_t s32;
#ifdef HOST
#include <stdio.h>
#define PROGMEM
#define P8(a) (*(const uint8_t*)(a))
#define P16(a) (*(const uint16_t*)(a))
#define PPTR(a) (*(a))
#define PSTR(s) (s)
#else
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
#include <avr/sleep.h>
#define P8(a) pgm_read_byte(a)
#define P16(a) pgm_read_word(a)
#define PPTR(a) ((const u8*)pgm_read_word(a))
#endif
#include "assets.h"
#ifndef EXPECT
#define EXPECT 0
#endif
#define VERSION 2
#define INTRO 240          /* the show counts in 60ths of a second, as on the Dreamcast; a picture is two of them: */
#define SLOT 630           /* 30 pictures a second, 120 of the title, 315 of each scene */
#define OVER 2760
#define FAST __attribute__((optimize("O3")))

static u8 fb[1024];
enum { BLACK, WHITE, GREY, FAINT, LIGHT };

/* ---- drawing */
static u8 pat(u8 c, u8 x) {
	switch (c) { case BLACK: return 0; case WHITE: return 255; case GREY: return x&1?0xAA:0x55; case FAINT: return x&1?0:(x&2?0x44:0x11); default: return x&1?0xFF:(x&2?0xBB:0xEE); }
}
FAST static void vspan(s16 x, s16 a, s16 b, u8 c) {    /* column x from a to b, both */
	if (x<0||x>127) return; if (a<0) a=0; if (b>63) b=63; if (a>b) return;
	u8 d=pat(c,x), y=a>>3, n=b>>3, m=0xFF<<(a&7), l=0xFF>>(7-(b&7)); u8* p=fb+(u16)y*128+x;
	if (y==n) { m&=l; *p=(*p&~m)|(d&m); return; }
	*p=(*p&~m)|(d&m); for (p+=128; ++y<n; p+=128) *p=d; *p=(*p&~l)|(d&l);
}
static void rect(s16 x0, s16 y0, s16 x1, s16 y1, u8 c) { if (x0<0) x0=0; if (x1>127) x1=127; for (s16 x=x0; x<=x1; x++) vspan(x,y0,y1,c); }
FAST static void dot(s16 x, s16 y, u8 on) { if ((u16)x>127||(u16)y>63) return; u8* p=fb+(((u16)((u8)y&0x38))<<4)+(u8)x; u8 m=1<<((u8)y&7); if (on) *p|=m; else *p&=~m; }
static u8 gap;                                       /* 1: every other point of a line only */
static void line(s16 x0, s16 y0, s16 x1, s16 y1, u8 on) {
	s16 dx=x1>x0?x1-x0:x0-x1, dy=y1>y0?y0-y1:y1-y0; s8 sx=x0<x1?1:-1, sy=y0<y1?1:-1; s16 e=dx+dy;
	for (;;) { if (!gap||((x0+y0)&1)==0) dot(x0,y0,on); if (x0==x1&&y0==y1) break; s16 t=e*2; if (t>=dy) { e+=dy; x0+=sx; } if (t<=dx) { e+=dx; y0+=sy; } }
}
static void ellipse(s16 cx, s16 cy, u8 rx, u8 ry, u8 c) {
	u8 r=0;
	for (s16 i=rx; i>=0; i--) {
		u16 t=(u16)rx*rx+rx-i*i; while ((u16)(r+1)*(r+1)<=t) r++;
		u8 h=rx==ry?r:(u16)ry*r/rx; vspan(cx+i,cy-h,cy+h,c); if (i) vspan(cx-i,cy-h,cy+h,c);
	}
}
/* a picture of the program, its left upper corner at x,y */
FAST static void blit(s16 x, s16 y, const u8* s) {
	u8 w=P8(s), h=P8(s+1); s+=2; if (x>127||y>63||x+w<=0||y+h<=0) return;
	u8 pages=(h+7)>>3, shift=y&7; s8 row=y>>3; u8 mul=1<<shift;
	for (u8 p=0; p<pages; p++, row++, s+=(u16)w*2) {
		u8 first=x<0?-x:0, last=x+w>128?128-x:w; const u8* q=s+first*2;
		for (u8 i=first; i<last; i++) {
			u8 m=P8(q), v=P8(q+1); q+=2; u16 mm=(u16)m*mul, vv=(u16)v*mul;
			u8* d=fb+(s16)row*128+x+i;
			if (row>=0&&row<8) *d=(*d&~(u8)mm)|(u8)vv;
			if (row>=-1&&row<7&&(mm>>8)) d[128]=(d[128]&~(u8)(mm>>8))|(u8)(vv>>8);
		}
	}
}
static void mid(s16 x, s16 y, const u8* s) { blit(x-(P8(s)>>1), y-(P8(s+1)>>1), s); }

static u8 glyph(char c) { u8 i=0; char k; while ((k=P8(ORDER+i))&&k!=c) i++; return i; }
static u8 wide(char c) { return c=='M'||c=='W'?5:3; }
static u8 width(const char* t) { u8 w=0; char c; while ((c=P8(t++))) w+=wide(c)+1; return w-1; }
static s16 letter(s16 x, u8 y, char c, u8 on) { const u8* g=GLYPH+glyph(c)*5; u8 w=wide(c); for (u8 i=0;i<w;i++) { u8 v=P8(g+i); for (u8 j=0;j<5;j++) if (v>>j&1) dot(x+i,y+j,on); } return x+w+1; }
static void text(s16 x, u8 y, const char* t) { char c; while ((c=P8(t++))) x=letter(x,y,c,1); }
static void centre(u8 y, const char* t) { text((128-width(t))>>1,y,t); }
static void number(s16 x, u8 y, u16 v) { do { x-=4; letter(x,y,'0'+v%10,1); v/=10; } while (v); }   /* ends at x */

/* ---- the show's places */
static u8 ka; static u8 kf, kspan;                   /* between key ka and the next, kf of kspan */
static void when(u16 s) { u8 k=0; while (k<NKEYS-2&&P16(KEYS+k+1)<=s) k++; ka=k; u16 a=P16(KEYS+k); kspan=P16(KEYS+k+1)-a; kf=s-a; }
static s16 at(const s8* t, u8 who, u8 cols, u8 c) {
	const s8* p=t+((u16)who*NKEYS+ka)*cols+c; s8 a=(s8)P8(p), b=(s8)P8(p+cols); return a+(s16)((b-a)*(s16)kf)/kspan;
}
static s8 sn(u8 a) { return (s8)P8(SINE+(a&63)); }

/* ---- small shared things */
static void progress(u16 i) { u8 n=(u32)i*19/SLOT; if (n>18) n=18; rect(103,0,126,6,BLACK); rect(104,1,124,5,WHITE); rect(105,2,123,4,BLACK); for (u8 k=105; k<105+n; k++) vspan(k,2,4,WHITE); }
/* a screen with an eye: w and h odd */
static void screen(s16 cx, s16 cy, u8 w, u8 h, s8 look, u8 shut) {
	s16 x0=cx-(w>>1), y0=cy-(h>>1), x1=x0+w-1, y1=y0+h-1;
	rect(x0-1,y0-1,x1+1,y1+1,BLACK); rect(x0,y0,x1,y1,WHITE);
	if (shut) { line(x0+2,cy,x1-2,cy,0); dot(cx-2,cy+1,0); dot(cx+2,cy+1,0); return; }
	u8 half=(w>>1)-1;
	for (s8 i=-half; i<=(s8)half; i++) { u8 d=(u16)((h>>1)-2)*((u16)half*half-i*i)/((u16)half*half)+0; dot(cx+i,cy-d-1,0); dot(cx+i,cy+d+1,0); }
	u8 r=h>=13?2:1; rect(cx+look-r,cy-r,cx+look+r,cy+r,BLACK); dot(cx+look-1,cy-1,1);
}

/* ---- the title page */
static void title(u16 n) {
	memset(fb,0,1024);
	for (u8 k=0;k<18;k++) dot((u8)(k*53+11)&127,(k*23+3)&63,!(((n>>4)+k)&3));
	rect(17,0,111,16,BLACK);
	blit((128-P8(S_LOGO))>>1,0,S_LOGO);
	centre(11,PSTR("EMULATION BENCHMARKS"));
	u8 w=n/18&1;
	for (u8 k=0;k<3;k++) line(46,34+k*3,24+(k==1),29+k*6+(k==0?w:0),1);
	for (u8 k=0;k<3;k++) line(81,34+k*3,103-(k==1),29+k*6+(k==2?-w:0),1);
	line(81,39,106,45-w,1); line(81,40,106,46-w,1);      /* the seventh whisker, the gold one */
	blit(43,18,(n>=120&&n<135)?S_MASCOT_SHUT:S_MASCOT);
	centre(50,PSTR("ARDUBOY"));
	text(1,50,PSTR("VERSION 2"));
	centre(58,PSTR("YOU ARE BEING MEASURED"));
}

/* ---- FLIGHT: a chain of cats over a land of breathing loudspeakers */
static void ringdots(s16 cx, s16 cy, u8 r) {       /* a dotted circle */
	for (u8 a=0;a<64;a+=(r>3?4:8)) dot(cx+(sn(a+16)*r+64)/128,cy+(sn(a)*r+64)/128,1);
}
static void speaker(s16 x, u8 y, u8 w, u8 h, u8 beat) {
	rect(x-1,y-1,x+w,y+h,BLACK); rect(x+1,y,x+w-2,y,WHITE); vspan(x,y+1,y+h-1,FAINT); vspan(x+w-1,y+1,y+h-1,FAINT);
	s16 cx=x+(w>>1); u8 cy=y+(h>>1)+1, r=(w<h?w:h)/2-2;
	ringdots(cx,cy,r+beat);
	rect(cx-(r>2),cy-(r>2),cx,cy,WHITE);
}
static const s8 LAND[] PROGMEM={ 1,44,11,12, 13,46,9,9, 24,43,8,10, 33,47,9,9, 78,46,9,9, 88,43,10,11, 99,47,9,9, 109,42,13,14, 3,57,13,12, 20,55,11,10, 95,57,12,11, 114,56,13,12, 44,45,7,7 };
static const u8 HILL[] PROGMEM={ 6,43,8, 21,44,6, 34,42,7, 50,43,5, 80,43,6, 95,41,9, 110,43,6, 123,42,7 };
static void flight(u16 i, u16 s) {
	memset(fb,0,1024);
	when(s);
	s8 sway=(at(T_FEYE,0,2,0)-89); if (sway>2) sway=2; if (sway<-2) sway=-2;
	for (u8 n=0;n<14;n++) dot((u8)(n*37+9)&127,(n*13+2)&31,1);          /* motes, drifting */
	for (u8 n=0;n<3;n++) { s16 x=((u8)(n*61+90-(i>>3)))&127, y=((u8)(n*19+40-(i>>4)))&31; dot(x,y,1); dot(x-1,y,1); dot(x+1,y,1); dot(x,y-1,1); dot(x,y+1,1); }
	/* strings it all hangs from */
	line(79+sway,0,82+sway,40,1); line(92+sway,0,101+sway,40,1); line(105+sway,0,118+sway,40,1); line(31+sway,0,27+sway,40,1);
	/* the far hills: sleeping heads */
	for (u8 k=0;k<8;k++) { s16 x=P8(HILL+k*3)+sway; u8 y=P8(HILL+k*3+1), r=P8(HILL+k*3+2);
		ellipse(x,y,r,r-1,FAINT); for (u8 a=34;a<64;a+=3) dot(x+(sn(a+16)*r)/128,y+(sn(a)*r)/128,1);
		rect(x-r/2-1,y-r/3-1,x+r/2+1,y-r/3,BLACK); line(x-r/2-1,y-r/3,x-r/2+1,y-r/3,1); line(x+r/2-1,y-r/3,x+r/2+1,y-r/3,1); }
	rect(0,44,127,63,BLACK);
	for (u8 x=0;x<128;x+=3) dot(x,63-(x*7&3),1);
	for (u8 k=0;k<13;k++) speaker((s8)P8(LAND+k*4)+sway,P8(LAND+k*4+1),P8(LAND+k*4+2),P8(LAND+k*4+3),((i>>4)+k)&1);
	/* the mound the chain grows out of */
	ellipse(64+sway,70,31,12,WHITE); ellipse(64+sway,71,30,12,BLACK);
	for (u8 x=38;x<92;x+=4) dot(x+sway,62+(x>>2&1),1);
	/* the eye on its strings */
	s16 ex=at(T_FEYE,0,2,0), ey=at(T_FEYE,0,2,1);
	line(ex-6,0,ex-6,ey-8,1); line(ex+6,0,ex+6,ey-8,1);
	screen(ex,ey,17,13,sn(i*2/11)/80,i%168>=158);
	/* the chain: from the lowest up, each body out of the mouth below */
	s16 px=0, py=0; u8 pw=0;
	for (u8 k=0;k<6;k++) {
		s16 x=at(T_CHAIN,k,3,0), y=at(T_CHAIN,k,3,1); u8 sz=at(T_CHAIN,k,3,2);
		u8 id=P8(CATID+(s>=375?6:0)+k), coat=id&3; if (id==4) coat=0; if (id==5) coat=2;
		u8 want=(u16)sz*29/64, h=0; while (h<5&&P8(HEADW+h+1)<=want+2) h++;
		u8 w=P8(HEADW+h);
		if (k) {
			u8 bw=(w>>2)+1; if (bw<3) bw=3;
			s16 y0=py+(pw*5>>4), y1=y+(w>>2), ox=px-(pw>=15?pw*13>>6:pw>>3);   /* out of the mouth, which is to one side */
			if (y0>y1) {
				s16 dy=y0-y1; s8 bow=k&1?3:-3;
				for (s16 yy=y1; yy<=y0; yy++) {
					if ((u16)yy>63) continue;
					u8 u=(u16)(y0-yy)*32/dy;                                  /* 0 at the mouth .. 32 at the head */
					s16 cx=ox+(x-ox)*u/32+(sn(u)*bow)/128, l=cx-(bw>>1), r=l+bw-1;
					dot(l-1,yy,0); dot(r+1,yy,0); dot(l,yy,1); dot(r,yy,1);
					for (s16 a=l+1;a<r;a++) {
						u8 on=1;
						if (coat==0) on=(yy&3)!=0||a>cx;
						else if (coat==1) on=(a+yy)&1;
						else if (coat==3) on=(a==l+2)&&(yy&1);
						dot(a,yy,on);
					}
				}
			}
		}
		if (y+w<0) break;
		u8 shut=(i/2+k*37)%97>=92&&h>=2;
		const u8* g=shut?PPTR(SHUTS+h-2):PPTR(HEADS+h*4+coat);
		mid(x,y,g);
		px=x; py=y; pw=w;
	}
	progress(i);
}

/* ---- RACE: cars on a tongue between teeth, the finish line walking backwards */
static void car(s16 cx, s16 bottom, u8 w, u8 col) {
	u8 body=col==2?WHITE:col==1?LIGHT:GREY;
	if (w<9) body=WHITE;
	if (w<=3) { rect(cx-2,bottom-4,cx+2,bottom,BLACK); rect(cx-1,bottom-3,cx+1,bottom-1,body); return; }
	u8 hw=w>>1, ch=(w+2)>>2, bh=(w+1)/3; if (bh<2) bh=2; u8 wh=w>>3; if (!wh) wh=1;
	s16 l=cx-hw, r=cx+hw, t=bottom-ch-bh-wh+1, m=(w+2)/5;
	rect(l+m-1,t-1,r-m+1,t+ch,BLACK); rect(l-1,t+ch-1,r+1,bottom+1,BLACK);
	rect(l+m,t,r-m,t+ch-1,body); if (w>=9) rect(l+m+1,t+1,r-m-1,t+ch-1,BLACK);
	rect(l,t+ch,r,t+ch+bh-1,body);
	if (w>=9) { rect(l+1,t+ch+1,l+2,t+ch+1,BLACK); rect(r-2,t+ch+1,r-1,t+ch+1,BLACK); }
	if (w>=13) line(l+4,t+ch+bh-2,r-4,t+ch+bh-2,0);
	u8 ww=(w+2)/5;
	rect(l,t+ch+bh,l+ww,bottom,WHITE); rect(r-ww,t+ch+bh,r,bottom,WHITE);
	if (w>=9) { rect(l+1,t+ch+bh,l+ww-1,bottom-1,BLACK); rect(r-ww+1,t+ch+bh,r-1,bottom-1,BLACK); }
}
static void race(u16 i, u16 s) {
	memset(fb,0,1024);
	when(s);
	s16 fx=at(T_FINISH,0,2,0), fy=at(T_FINISH,0,2,1);
	for (u8 y=19;y<30;y+=2) for (u8 x=(y*3&7);x<128;x+=(y<23?16:y<27?8:4)) dot(x,y,1);
	/* the tongue: from the finish to under the eye of the viewer */
	s16 top=fy-1; u8 ph=i/3%12;
	for (s16 y=top;y<64;y++) {
		s16 d=y-top, a=fx-6-(fx-6+2)*d/(63-top), b=fx+6+(129-fx-6)*d/(63-top);
		s16 pa=d?fx-6-(fx-6+2)*(d-1)/(63-top):a, pb=d?fx+6+(129-fx-6)*(d-1)/(63-top):b;
		line(pa,y-(d>0),a,y,1); line(pb,y-(d>0),b,y,1);
		u16 z=190/(d+4); s16 q=z*3/2+ph/2;
		if (q%4==0) for (s16 x=a+6+(y*5&15); x<b-5; x+=19) { dot(x,y,1); dot(x+1,y,1); }
	}
	/* teeth in dark gums, larger when nearer */
	for (u8 n=0;n<9;n++) {
		u8 u=n*11+ph;                                   /* 0..95 */
		u16 v=(u16)u*u/96;                              /* nearer ones spread out */
		s16 y=top+2+(u16)v*(68-top)/96; u8 hh=2+v*15/96, tw=3+v*17/96;
		s16 d=y>63?63-top:y-top;
		s16 a=fx-6-(fx-6+2)*d/(63-top), b=fx+6+(129-fx-6)*d/(63-top);
		for (u8 side=0;side<2;side++) {
			s16 x0=side?b+2:a-tw-1;
			rect(x0-1,y-hh-1,x0+tw,y+1+(hh>>2),BLACK);
			rect(x0,y-hh+1,x0+tw-1,y,WHITE); if (tw>=4) rect(x0+1,y-hh,x0+tw-2,y-hh,WHITE); else rect(x0,y-hh,x0+tw-1,y-hh,WHITE);
			if (tw>=5) vspan(side?x0+tw-2:x0+1,y-hh+2,y-1,GREY);
			rect(x0-1,y+1,x0+tw,y+1+(hh>>2),FAINT);
		}
	}
	/* the finish: posts and a chequered banner */
	u8 lift=(i>>3)&1;
	vspan(fx-9,fy-6,fy+2-lift,WHITE); vspan(fx+9,fy-6,fy+1+lift,WHITE);
	blit(fx-10,fy-14,S_BANNER);
	screen(at(T_REYE,0,2,0),at(T_REYE,0,2,1),11,11,sn(i*2/11)/80,i%230>=222);
	/* the cars, the farthest first; small cars ride on each other */
	u8 order[6], ys[6];
	for (u8 c=0,n=0;n<NCARS;n++) if (!P8(CARLVL+n)) { u8 y=at(T_CARS,n,3,1); u8 j=c++; while (j&&ys[j-1]>y) { ys[j]=ys[j-1]; order[j]=order[j-1]; j--; } ys[j]=y; order[j]=n; }
	for (u8 c=0;c<6;c++) {
		s16 roof=0;
		for (u8 n=order[c]; n<NCARS&&P8(CARWHO+n)==P8(CARWHO+order[c]); n++) {
			u8 lvl=P8(CARLVL+n), sz=at(T_CARS,n,3,2);
			u8 w=((u16)sz*11>>5)|1; if (w>23) w=23;
			if (lvl&&w<5) break;
			if (w<3) w=3;
			s16 x=at(T_CARS,n,3,0), y=at(T_CARS,n,3,1);
			u8 h=((w+2)>>2)+((w+1)/3)+(w>>3);
			s16 bottom=lvl?roof+2:y+(h>>1);
			if (lvl&&bottom-h<20) break;
			if (bottom>63) bottom=63;
			car(x,bottom,w,P8(CARCOL+n)); roof=bottom-h+1;
		}
	}
	progress(i);
}

/* ---- CROWD: the microphone tells them, the comedian is its stand, the laughter walks in, all look at you */
static void earhead(s16 x, s16 y, u8 look) {     /* a head from behind */
	blit(x-5,y-1,S_HEADBACK);
	if (look) { rect(x-3,y+3,x+3,y+6,BLACK); rect(x-2,y+4,x-1,y+5,WHITE); rect(x+1,y+4,x+2,y+5,WHITE); }
}
static void crowd(u16 i, u16 s) {
	memset(fb,0,1024);
	when(s);
	/* the brick wall in the light of one lamp */
	for (u8 y=4;y<44;y+=4) for (u8 x=36;x<93;x++) {      /* mortar: whole in the light, broken further out */
		s16 dx=x-64, dy=y-24; u16 d=dx*dx+dy*dy+(dy*dy>>1);
		if (d<380 ? (x&1) : d<800 ? !(x&3) : !(x&7)) dot(x,y,1);
		if (((x+(y&4))&7)==0 && d<700) { dot(x,y+2,1); if (d<380) dot(x,y+1,1); }
	}
	line(48,0,58,8,1); line(80,0,70,8,1);
	/* the stage */
	ellipse(64,47,29,5,WHITE); ellipse(64,46,28,4,BLACK);
	for (u8 x=38;x<92;x+=2) dot(x,46+((x>>1)&1),1);
	/* the curtains, their folds moving */
	u8 wave=(i>>4)&15;
	for (u8 side=0;side<2;side++) for (u8 n=0;n<34;n++) {
		u8 x=side?127-n:n, q=(n+((sn(wave*4+n+side*20)+128)>>7))%8;
		u8 c=q==4?LIGHT:q==5?FAINT:BLACK;
		if (n==33) c=WHITE;
		vspan(x,0,49-(q==4),c);
	}
	/* the comedian holds the microphone up */
	s16 bx=at(T_STAGE,0,2,0), by=at(T_STAGE,0,2,1), mx=at(T_STAGE,1,2,0), my=at(T_STAGE,1,2,1);
	u16 t=s/5; u8 m=0; if (t<132) m=P8(MOUTH+t);
	ellipse(bx,by,8,10,BLACK); ellipse(mx,my,9,9,BLACK);
	blit(bx-(P8(S_COMIC)>>1),by-11,S_COMIC);
	for (s8 d=-1;d<=1;d+=2) { line(bx+d*5,by,mx+d*4,my+8,1); line(bx+d*4,by+1,mx+d*3,my+9,1); line(bx+d*6,by-1,mx+d*5,my+7,0); }
	blit(mx-8,my-9,m==0?S_MIC0:m==1?S_MIC1:S_MIC2);
	/* the laughter walks in from the right */
	s16 lx=at(T_LAUGH,0,2,0), ly=at(T_LAUGH,0,2,1);
	if (lx<128) blit(lx-8,ly-13+((i>>3)&1),(i>>3)&1?S_LAUGH1:S_LAUGH0);
	/* the audience, seen from behind; later they all look at you */
	u8 look=s<466?0:s<480?1:s<494?2:3;
	rect(0,52,127,63,BLACK);
	for (u8 row=0;row<2;row++) for (u8 k=0;k<11;k++) {
		s16 x=row?k*13+4:k*13-2; s16 y=(row?56:49)+((k*5+row*3)%3)/2; if (row) y+=1;
		if (!row) y-=((i>>3)+k*3)%11==0&&m==0;                  /* they laugh: heads bob */
		earhead(x,y,(k+row*2)%3<look);
	}
	progress(i);
}

/* ---- BATTLE: the band plays its own funeral, seven kittens on the strings of a giant guitar */
static void wallspk(s16 x, u8 y, u8 beat) {
	ringdots(x+6,y+6,3+beat); dot(x+6,y+6,1);
}
static void frame(s16 cx, u8 cy, s8 look, u8 shut) {
	rect(cx-5,cy-5,cx+5,cy+5,BLACK); line(cx-4,cy-4,cx+4,cy-4,1); line(cx-4,cy+4,cx+4,cy+4,1); vspan(cx-4,cy-3,cy+3,WHITE); vspan(cx+4,cy-3,cy+3,WHITE);
	if (shut) { line(cx-2,cy,cx+2,cy,1); return; }
	line(cx-3,cy,cx-1,cy-2,1); line(cx-1,cy-2,cx+1,cy-2,1); line(cx+1,cy-2,cx+3,cy,1); line(cx-3,cy,cx-1,cy+2,1); line(cx-1,cy+2,cx+1,cy+2,1); line(cx+1,cy+2,cx+3,cy,1);
	rect(cx+look-1,cy-1,cx+look,cy,WHITE);
}
static void battle(u16 i, u16 s) {
	memset(fb,0,1024);
	when(s);
	s8 sway=at(T_BEYE,0,2,0)-P8(EYEX); if (sway>4) sway=4; if (sway<-4) sway=-4;
	u8 beat=(i>>4)&1, fire=(i>>2)%6;
	/* the truss and its lamps */
	line(0,11,127,7,1); gap=1; line(0,16,127,12,1); gap=0;
	for (u8 x=0;x<126;x+=8) { u8 y=11-(x>>5); line(x,y,x+4,y+5,1); line(x+4,y+5,x+8,y,1); if (((x>>3)+(i>>4))%3) rect(x+3,y+6,x+5,y+7,WHITE); }
	/* light beams, turning */
	for (u8 k=0;k<4;k++) { s16 x=22+k*28; line(x,15,x+(sn(i/6+k*17)>>3),26,(1)); }
	/* the walls of loudspeakers */
	for (u8 k=0;k<3;k++) { u8 y=19+k*11; u8 b=(beat+k)&1;
		wallspk(sway-2,y,b); wallspk(sway+11,y,b^1); wallspk(sway+105,y,b^1); wallspk(sway+118,y,b); }
	wallspk(sway+24,30,beat); wallspk(sway+92,30,beat^1); wallspk(sway+24,41,beat^1); wallspk(sway+92,41,beat);
	/* the fire behind the band */
	for (u8 n=0;n<2;n++) { s16 cx=(n?84:44)+sway; for (s8 d=-9;d<=9;d++) { u8 u=10-(d<0?-d:d); s8 t=3+u+(sn((d*19+fire*11+n*13))>>5); if (t<1) continue; vspan(cx+d,49-t,48,FAINT); if (t>5) vspan(cx+d,49-t+5,48,GREY); dot(cx+d,49-t,1); } }
	/* the four screens */
	for (u8 k=0;k<4;k++) frame(P8(EYEX+k)+sway+k-1,27,sn(i/6+k*4)/70,(i/2+k*31)%97>=93);
	blit(64+sway-(P8(S_GUITAR)>>1),3,S_GUITAR);
	/* the stage and its candles */
	rect(0,49,127,61,BLACK); line(0,49,127,49,1); gap=1; line(0,61,127,61,1); gap=0;
	rect(54+sway,49,74+sway,53,BLACK); rect(56+sway,50,72+sway,50,WHITE); rect(58+sway,52,70+sway,52,GREY);
	static const u8 CANDLE[] PROGMEM={4,9,31,36,91,96,118,123};
	for (u8 k=0;k<8;k++) { s16 x=P8(CANDLE+k)+sway; rect(x-1,54,x+1,59,BLACK); vspan(x,54,58,WHITE); dot(x,52-((fire+k)&1),1); dot(x,52,1); }
	/* the band */
	static const s8 OFF[] PROGMEM={-3,2,-2,3};
	for (u8 k=0;k<4;k++) { static const u8* const P[] PROGMEM={S_PLAY00,S_PLAY01,S_PLAY10,S_PLAY11,S_PLAY20,S_PLAY21,S_PLAY30,S_PLAY31};
		mid(at(T_PLAY,k,2,0)+(s8)P8(OFF+k),at(T_PLAY,k,2,1),PPTR(P+k*2+(((i>>3)+k)&1))); }
	/* the strings and the kittens that hang on them */
	for (u8 k=0;k<7;k++) {
		s16 ax=P8(STRX+k)+sway, bx=at(T_BEND,k,2,0), by=at(T_BEND,k,2,1), cx=at(T_KIT,k,2,0), cy=at(T_KIT,k,2,1);
		gap=1; line(ax,37,bx,by,1); line(bx,by,cx,cy-4,1); gap=0;
	}
	for (u8 k=0;k<7;k++) {
		static const u8* const K[] PROGMEM={S_KIT00,S_KIT01,S_KIT10,S_KIT11};
		mid(at(T_KIT,k,2,0),at(T_KIT,k,2,1),PPTR(K+(((i/22)+k)&1)*2));
	}
	/* the first heads of the audience */
	for (u8 k=0;k<13;k++) { s16 x=k*10+3; u8 y=61+(k&1)-(((i>>4)+k)%5==0);
		ellipse(x,y+3,5,4,BLACK);
		line(x-5,y-1,x-4,y+2,1); line(x-5,y-1,x-2,y,1); line(x+5,y-1,x+4,y+2,1); line(x+5,y-1,x+2,y,1); line(x-2,y,x+2,y,1); }
	progress(i);
}

/* ---- the run */
static u16 ca=1, cb;                                  /* the check number: made of every byte of every shown picture */
static void count(void) { u16 a=ca, b=cb; const u8* p=fb; u16 n=1024; do { a+=*p++; b+=a; } while (--n); ca=a; cb=b; }
static u32 checknow(void) { return (u32)cb<<16|ca; }
static void draw(u16 n) {                             /* n: in 60ths of a second */
	if (n<INTRO) { title(n); return; }
	u16 q=n-INTRO; u8 k=0; while (q>=SLOT) { q-=SLOT; k++; }
	u16 s=q<600?q:599;
	if (k==0) flight(q,s); else if (k==1) race(q,s); else if (k==2) crowd(q,s); else battle(q,s);
}
static const char N0[] PROGMEM="FLIGHT", N1[] PROGMEM="RACE", N2[] PROGMEM="CROWD", N3[] PROGMEM="BATTLE";
static const char* const NAME[4] PROGMEM={N0,N1,N2,N3};
static void teeth(void) {
	for (u8 x=0;x<128;x+=8) for (u8 j=0;j<3;j++) { line(x+1+j,j,x+6-j,j,1); line(x+1+j,63-j,x+6-j,63-j,1); }
}
static void result(const u16* fps, const u16* low) {
	memset(fb,0,1024); teeth();
	centre(5,PSTR("YOU HAVE BEEN MEASURED"));
	text(8,13,PSTR("SCENE")); text(64,13,PSTR("FPS")); text(92,13,PSTR("LOWEST")); line(8,19,119,19,1);
	for (u8 k=0;k<4;k++) { u8 y=21+k*6; text(8,y,(const char*)PPTR(NAME+k)); number(76,y,fps[k]); number(116,y,low[k]); }
	u32 c=checknow(), v=c;
	text(8,46,PSTR("CHECK"));
	for (s8 d=7;d>=0;d--) { u8 h=v&15; letter(32+d*4,46,h<10?'0'+h:'A'+h-10,1); v>>=4; }
	text(72,46,c==EXPECT?PSTR("RIGHT"):PSTR("WRONG"));
	centre(53,PSTR("THAT IS ALL OF YOU."));
}

#ifdef HOST
int main(void) {
	u16 f[4]={30,30,30,30};
	for (u16 n=0;n<OVER;n+=2) { draw(n); count(); fwrite(fb,1,1024,stdout); }
	result(f,f); fwrite(fb,1,1024,stdout);
	fprintf(stderr,"%08X\n",(unsigned)checknow());
	return 0;
}
#else
/* ---- the machine: the screen, 15625 sound samples a second, from them 60 ticks */
static volatile u16 ticks;
static volatile u16 inc1, inc2, inc3; static volatile u8 drum;
ISR(TIMER1_COMPA_vect) {
	static u16 p1, p2, p3, acc; static u16 noise=0xACE1; u8 v=0;
	p1+=inc1; p2+=inc2;
	if (inc1&&(p1&0x8000)) v|=_BV(6);
	if (drum) { drum--; noise=(noise>>1)^(-(noise&1)&0xB400u); if (noise&1) v|=_BV(7); }
	else if (inc2&&(p2&0x8000)) v|=_BV(7);
	if (inc3) { u16 o=p3; p3+=inc3; if (p3<o) v^=_BV(7); }      /* a fart: a click one sample long, far under the riff */
	PORTC=v;
	acc+=60; if (acc>=15625) { acc-=15625; ticks++; }
}
static void send(u8 v) { SPDR=v; while (!(SPSR&_BV(SPIF))); }
static void show(void) { const u8* p=fb; u16 n=1024; do send(*p++); while (--n); }
static void machine(void) {
	cli(); PORTB=_BV(4); PORTE=_BV(6); PORTF=0xF0; DDRC=_BV(6)|_BV(7); DDRB|=_BV(0)|_BV(1)|_BV(2); DDRD|=_BV(4)|_BV(6)|_BV(7);
	SPCR=_BV(SPE)|_BV(MSTR); SPSR=_BV(SPI2X); PORTD|=_BV(7); PORTD&=~_BV(7); for (volatile u16 i=0;i<3000;i++); PORTD|=_BV(7); PORTD&=~(_BV(6)|_BV(4));
	static const u8 c[] PROGMEM={0xD5,0xF0,0x8D,0x14,0xA1,0xC8,0x81,0xCF,0xD9,0xF1,0xAF,0x20,0x00}; for (u8 i=0;i<sizeof c;i++) send(P8(c+i)); PORTD|=_BV(4);
	TCCR1A=0; TCCR1B=_BV(WGM12)|_BV(CS10); OCR1A=1023; TIMSK1=_BV(OCIE1A); TIMSK0=0; set_sleep_mode(SLEEP_MODE_IDLE); sei();
}
static u16 now(void) { cli(); u16 t=ticks; sei(); return t; }
static void set(u16 a, u16 b, u16 c) { cli(); inc1=a; inc2=b; inc3=c; sei(); }
/* the note of this picture: the tune goes 12 times a second */
static void sound(u16 n) {
	static u16 was=0xFFFF; u16 k=n/5; if (k==was) return; was=k; if (k>=MUSIC_TICKS) { set(0,0,0); return; }
	u8 a=P8(LEAD+k), b=P8(SECOND+k);
	u16 x=P16(PITCH+(a&127)), y=P16(PITCH+(b&127)), z=0;
#ifndef NOFARTS
	if (a&128) z=290+((k*7)&31)*4;      /* 69 to 98 a second */
#endif
#ifdef NOMUSIC
	x=y=0;
#else
	if (b&128) { cli(); drum=250; sei(); }
#endif
	set(x,y,z);
}
int main(void) {
	machine();
	u16 fps[4], low[4]; u16 last=now(), from=last, second=last; u8 worst=30, seen=0;
	for (u16 n=0;n<OVER;n+=2) {
		draw(n); count(); sound(n);
		while ((u16)(now()-last)<2) sleep_mode();
		last=now(); show();
		if (n>=INTRO) {
			u16 q=(n-INTRO)%SLOT;                        /* even and odd in turn: SLOT is even */
			if (!q) { from=second=last; worst=30; seen=0; }
			else if (++seen==30) { u16 t=last-second; u16 f=(1800+(t>>1))/t; if (f<worst) worst=f; second=last; seen=0; }
			if (q==SLOT-2) { u8 k=(n-INTRO)/SLOT; u16 t=last-from; fps[k]=((u32)(SLOT-2)*30+(t>>1))/t; low[k]=worst; }
		}
	}
	set(0,0,0); drum=0; result(fps,low); TIMSK1=0; PORTC=0; show();
	for (;;) sleep_mode();
}
#endif
