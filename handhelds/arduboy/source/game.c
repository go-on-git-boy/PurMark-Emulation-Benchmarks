/* Arduboy Benchmark, version 1. A game that plays itself the same way every time and counts its pictures.
   Made from nothing but this folder and avr-libc. PART=0..3 repeats one scene. */
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
#include <avr/eeprom.h>
#include <avr/sleep.h>
#include <string.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32; typedef int32_t s32;
#include "assets.h"
#ifndef PART
#define PART -1
#endif
#define VERSION 1
#define STEPS 300          /* game steps in a scene, 30 a second */
#define SLOT 630           /* 60ths of a second for a scene */
#define INTRO 240
#define P8(a) pgm_read_byte(a)
#define P16(a) pgm_read_word(a)
static u8 fb[1024]; static volatile u16 ticks; static u16 step; static u32 rs;
static u8 rnd(void) { rs=rs*1103515245ul+12345; return rs>>16; }
static s8 sn(u8 a) { return P8(SINE+a); } static s8 cs(u8 a) { return P8(SINE+(u8)(a+64)); }

/* ---- the machine: display, 60 ticks a second, two voices */
static void send(u8 v) { SPDR=v; while (!(SPSR&_BV(SPIF))); }
static void show(void) { const u8* p=fb; u16 n=1024; do { u8 v=*p++; while (!(SPSR&_BV(SPIF))); SPDR=v; } while (--n); while (!(SPSR&_BV(SPIF))); }
static u16 seqt; static u8 acc,ring; static volatile u8 fx;
static void sound(void) { u16 t=seqt++; u8 s=t>>3&31; if (!(t&7)) { u16 n=P16(TUNE+s),b=P16(BASS+(s>>1)); if (n) { OCR3A=n; if (TCNT3>=n) TCNT3=0; TIMSK3=_BV(OCIE3A); ring=6; } OCR1A=b; if (TCNT1>=b) TCNT1=0; TIMSK1=_BV(OCIE1A); } if ((t&7)==5) TIMSK1=0; if (ring&&!--ring) TIMSK3=0; if (fx) { fx--; OCR3A=(u16)(20-fx)*24+60; TIMSK3=fx?_BV(OCIE3A):0; } }
ISR(TIMER0_COMPA_vect) { acc+=6; if (acc>=25) { acc-=25; ticks++; sound(); } }
ISR(TIMER3_COMPA_vect) { PINC=_BV(6); } ISR(TIMER1_COMPA_vect) { PINC=_BV(7); }
static void machine(void) { cli(); PORTB=_BV(4); PORTE=_BV(6); PORTF=0xF0; DDRC=_BV(6)|_BV(7); DDRB|=_BV(0)|_BV(1)|_BV(2); DDRD|=_BV(4)|_BV(6)|_BV(7);
	SPCR=_BV(SPE)|_BV(MSTR); SPSR=_BV(SPI2X); PORTD|=_BV(7); PORTD&=~_BV(7); for (volatile u16 i=0;i<3000;i++); PORTD|=_BV(7); PORTD&=~(_BV(6)|_BV(4));
	static const u8 c[] PROGMEM={0xD5,0xF0,0x8D,0x14,0xA1,0xC8,0x81,0xCF,0xD9,0xF1,0xAF,0x20,0x00}; for (u8 i=0;i<sizeof c;i++) send(P8(c+i)); PORTD|=_BV(4); SPDR=0;
	TCCR0A=_BV(WGM01); TCCR0B=_BV(CS02); OCR0A=249; TIMSK0=_BV(OCIE0A); TCCR3A=0; TCCR3B=_BV(WGM32)|_BV(CS31)|_BV(CS30); TCCR1A=0; TCCR1B=_BV(WGM12)|_BV(CS11)|_BV(CS10); set_sleep_mode(SLEEP_MODE_IDLE); sei(); }
static u16 now(void) { cli(); u16 t=ticks; sei(); return t; } static void nap(void) { sleep_mode(); }

/* ---- drawing. Shades: 0 black to 8 white, made of dots */
static const u8 DOTS[9][4] PROGMEM={{0,0,0,0},{0x11,0,0x44,0},{0x55,0,0x55,0},{0x55,0x22,0x55,0x88},{0x55,0xAA,0x55,0xAA},{0x77,0xAA,0xDD,0xAA},{0xFF,0xAA,0xFF,0xAA},{0xFF,0xEE,0xFF,0xBB},{255,255,255,255}};
static u8 dots[4]; static void shade(u8 s) { for (u8 i=0;i<4;i++) dots[i]=P8(&DOTS[s][i]); }
static void column(u8 x,s16 a,s16 b) { /* from a down to b, without b */ if (a<0) a=0; if (b>64) b=64; if (a>=b) return; u8 y=a,e=b-1,d=dots[x&3]; u8* p=fb+x+((u16)(y>>3)<<7); u8 m=0xFF<<(y&7),n=e>>3,l=0xFF>>(7-(e&7)); y>>=3; if (y==n) { m&=l; *p=(*p&~m)|(d&m); return; } *p=(*p&~m)|(d&m); for (p+=128;++y<n;p+=128) *p=d; *p=(*p&~l)|(d&l); }
static void line_h(u8 y,s16 a,s16 b,u8 s) { if (a<0) a=0; if (b>128) b=128; if (a>=b) return; u8 m=1<<(y&7); u8* p=fb+((u16)(y>>3)<<7)+a; u8 n=b-a; u8 i=a; shade(s); do { if (dots[i++&3]&m) *p|=m; else *p&=~m; p++; } while (--n); }
static void dot(s16 x,s16 y) { if (x<0||x>127||y<0||y>63) return; fb[(u16)(y>>3<<7)+x]|=1<<(y&7); }
static void triangle(s16 x0,s16 y0,s16 x1,s16 y1,s16 x2,s16 y2,u8 s) { s16 t;
#define SW(a,b) { t=a; a=b; b=t; }
	if (x1<x0) { SW(x0,x1) SW(y0,y1) } if (x2<x0) { SW(x0,x2) SW(y0,y2) } if (x2<x1) { SW(x1,x2) SW(y1,y2) } if (x2<=0||x0>127||x2==x0||x2-x0>255) return; shade(s);
	s16 dl=((y2-y0)<<7)/(x2-x0),l=y0<<7,r=l,dr=0; if (x1>x0) dr=((y1-y0)<<7)/(x1-x0); s16 x=x0,e=x2>128?128:x2,m=x1; if (x1<=x0) { r=y1<<7; dr=((y2-y1)<<7)/(x2-x1); m=x2; }
	for (;x<e;x++) { if (x==m) { r=y1<<7; dr=((y2-y1)<<7)/(x2-x1); } if (x>=0) { s16 a=l>>7,b=r>>7; if (a>b) SW(a,b) column(x,a,b+1); } l+=dl; r+=dr; } }
static void text(u8 x,u8 row,const char* t,u8 big) { u8 c; while ((c=P8(t++))) { const u8* f=FONT+(c-32)*5; for (u8 i=0;i<5;i++) { u8 v=P8(f+i); if (!big) fb[(u16)row*128+x+i]=v; else { u16 w=0; for (u8 k=0;k<8;k++) if (v>>k&1) w|=3u<<(k*2); u8* p=fb+(u16)row*128+x+i*2; p[0]=p[1]=w; p[128]=p[129]=w>>8; } } x+=big?12:6; } }
static void letter(u8 x,u8 row,char c) { const u8* f=FONT+(c-32)*5; for (u8 i=0;i<5;i++) fb[(u16)row*128+x+i]=P8(f+i); }
static void number(u8 x,u8 row,u32 v,u8 point) { /* ends at x */ u8 n=0; do { x-=6; letter(x,row,'0'+v%10); v/=10; if (++n==point) { x-=6; letter(x,row,'.'); } } while (v||n<=point); }
static void hex(u8 x,u8 row,u32 v) { for (u8 i=8;i--;) { u8 d=v&15; letter(x+i*6,row,d<10?'0'+d:'A'+d-10); v>>=4; } }
static void sprite(s16 x,s16 y,const u8* p,u8 flip) { /* 16 by 16, light and solid dots */ if (x<=-16||x>127||y<=-16||y>63) return; u8 sh=y&7; s8 row=y>>3; for (u8 i=0;i<16;i++) { s16 at=x+i; if (at<0||at>127) continue; u8 k=flip?15-i:i; u32 a=(u32)(P8(p+k)|(u16)P8(p+16+k)<<8)<<sh,m=(u32)(P8(p+32+k)|(u16)P8(p+48+k)<<8)<<sh; for (s8 r=row;r<row+3;r++) { if (r>=0&&r<8) { u8* d=fb+(u16)r*128+at; *d=(*d&~(u8)m)|(u8)a; } a>>=8; m>>=8; } } }
static u8 depth[128];
static void scaled(s16 cx,s16 bottom,u8 size,const u8* p,u8 far) { /* any size; hidden where depth is less than far */ if (!size) return; u16 st=4096/size; s16 x=cx-(size>>1),top=bottom-size; u16 u=0; for (u8 i=0;i<size;i++,x++,u+=st) { if (x<0||x>127||depth[x]<far) continue; u8 k=u>>8&15; u16 a=P8(p+k)|(u16)P8(p+16+k)<<8,m=P8(p+32+k)|(u16)P8(p+48+k)<<8; if (!m) continue; u16 v=0; s16 y=top; u8 n=size; if (y<0) { v=(u16)-y*st; n+=y; y=0; if (n>200) continue; } if (y+n>64) { if (y>63) continue; n=64-y; } u8* d=fb+(u16)(y>>3<<7)+x; u8 bit=1<<(y&7); do { u16 b=1u<<(v>>8&15); if (m&b) { if (a&b) *d|=bit; else *d&=~bit; } bit<<=1; if (!bit) { bit=1; d+=128; } v+=st; } while (--n); } }

/* ---- the players */
typedef struct { s16 x,y,vx,vy; u8 kind,timer,hit; } Actor; static Actor act[36]; static u8 nact; static s16 px,pz; static u8 pyaw; static u16 bpos;
#define PIC(n) (PICS+(n)*64)

/* FLIGHT: shaded hills and ships */
static u8 land(s16 x,s16 z) { return P8(LANDH+((z>>6&31)<<5)+(x>>6&31)); }
static void flight_reset(void) { px=700; pz=0; pyaw=0; nact=5; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; a->x=(s16)(i*40)-80; a->y=(s16)(rnd()&31); a->vy=190+i*56; a->timer=rnd(); a->hit=0; } }
static void flight(void) { pyaw=sn(step)/6; pz+=cs(pyaw)>>4; px+=sn(pyaw)>>4; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; a->timer+=2; a->vx=sn(a->timer)>>1; for (u8 k=0;k<nact;k++) if (k!=i) { s16 d=act[k].x+act[k].vx-a->x-a->vx; if (d>-30&&d<30) a->x+=d>0?-1:1; } if (a->x>140) a->x=140; if (a->x<-140) a->x=-140; if (!(rnd()&63)) { a->hit=12; fx=14; } if (a->hit) a->hit--; } }
static s16 vx[2][9],vy[2][9]; static u8 vh[2][9];
static void flight_show(void) { u8 hor=20; shade(1); memset(fb,0,1024); for (u8 i=0;i<24;i++) dot((u8)(i*53+7-(pyaw>>1))&127,(i*29)&15); s8 s=sn(pyaw),c=cs(pyaw); s16 fxx=px&63,fz=pz&63,ch=(land(px,pz+90)+land(px+64,pz+90)+land(px,pz+190))/3+60; static s16 eye; eye+=(ch-eye)>>3; if (step<2) eye=ch; u8 now_=0; shade(3); for (u8 x=0;x<128;x++) column(x,34,64);
	for (s8 j=7;j>=0;j--) { now_^=1; for (s8 i=0;i<9;i++) { s16 x=(i-4)*64-fxx,z=j*64-fz+24; s16 rx=((s32)x*c-(s32)z*s)>>7,rz=((s32)x*s+(s32)z*c)>>7; if (rz<20) rz=20; u8 h=land(px+(i-4)*64,pz+j*64); s32 q=(s32)rx*84/rz; vx[now_][i]=64+(q>400?400:q<-400?-400:q); q=(s32)(eye-h)*72/rz; vy[now_][i]=hor+(q>200?200:q<-100?-100:q); vh[now_][i]=h; }
		if (j==7) continue; for (u8 i=0;i<8;i++) { u8 o=now_^1; s16 a=vh[now_][i],b=vh[now_][i+1],d=vh[o][i],e=vh[o][i+1]; s16 l=4+((a-b)>>3)+((d-a)>>4); if (l<1) l=1; if (l>8) l=8; if (j>5&&l>3) l=3; triangle(vx[now_][i],vy[now_][i],vx[now_][i+1],vy[now_][i+1],vx[o][i],vy[o][i],l); l=4+((d-e)>>3)+((e-b)>>4); if (l<1) l=1; if (l>8) l=8; if (j>5&&l>3) l=3; triangle(vx[now_][i+1],vy[now_][i+1],vx[o][i],vy[o][i],vx[o][i+1],vy[o][i+1],l); } }
	for (s8 i=nact-1;i>=0;i--) { Actor* a=&act[i]; static const s8 S[7][3] PROGMEM={{0,0,34},{-9,2,-20},{9,2,-20},{0,-9,-16},{-34,4,-18},{34,4,-18},{0,3,-22}}; static const u8 T[7][4] PROGMEM={{0,1,4,6},{0,5,2,6},{0,1,3,8},{0,3,2,4},{1,6,3,2},{2,3,6,2},{1,2,6,1}}; s16 sx[7],sy[7]; u8 roll=cs(a->timer)>>2; s8 rs_=sn(roll),rc=cs(roll); for (u8 k=0;k<7;k++) { s8 x=P8(&S[k][0]),y=P8(&S[k][1]),z=P8(&S[k][2]); s16 X=((s16)x*rc-(s16)y*rs_)>>7,Y=((s16)x*rs_+(s16)y*rc)>>7,Z=a->vy+z; X+=a->x+a->vx; Y+=a->y-14; sx[k]=64+(s32)X*84/Z; sy[k]=26+(s32)Y*72/Z; } for (u8 k=7;k--;) { u8 p=P8(&T[k][0]),q=P8(&T[k][1]),r=P8(&T[k][2]); triangle(sx[p],sy[p],sx[q],sy[q],sx[r],sy[r],a->hit&1?8:P8(&T[k][3])); } if (a->hit) scaled(sx[0],sy[0]+a->hit,a->hit*2+4,PIC(3),0); } }

/* RACE: a road that bends, cars and trees of every size */
static void race_reset(void) { nact=26; bpos=0; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; if (i<8) { a->kind=0; a->x=(s16)(rnd()%100)-50; a->vy=i*1000; a->vx=30+(rnd()&31); } else { a->kind=1; a->vy=(i-8)*440; a->x=(i&1?-1:1)*(s16)(90+(rnd()&31)); a->vx=0; } a->hit=0; } }
static void race(void) { bpos+=60; for (u8 i=0;i<8;i++) { Actor* a=&act[i]; a->vy+=a->vx; a->vy&=0x1FFF; for (u8 k=0;k<8;k++) if (k!=i) { s16 d=(act[k].vy-a->vy)&0x1FFF; if (d<400) { s16 e=act[k].x-a->x; if (e>-36&&e<36) { a->x+=e>0?-3:3; if (!a->hit) { a->hit=30; fx=10; } } } } if (a->x>60) a->x=60; if (a->x<-60) a->x=-60; if (a->hit) a->hit--; } }
static s16 mid[40];
static void race_show(void) { shade(0); memset(fb,0,1024); memset(depth,255,128); s16 cur=0; s32 pos=0; u8 bend=bpos>>8&63; for (u8 i=0;i<128;i++) { u8 h=(sn((u8)(i+(bend<<2)))>>5)+(sn((u8)(i*3+(bend<<2)))>>6)+19; shade(2); column(i,h,24); } /* lines from near to far */
	for (u8 y=39;y>=1;y--) { u16 z=2600/(y+1); pos+=cur; mid[y]=64+(pos>>9); cur+=(s16)(s8)P8(CURVE+((bpos+z*4)>>8&63))*2>>1; } for (u8 y=1;y<40;y++) { u16 z=2600/(y+1); u8 half=y*2+2,band=(bpos+z*4)>>7&1; s16 m=mid[y]; line_h(24+y,0,128,band?2:3); line_h(24+y,m-half-(y>>3)-1,m+half+(y>>3)+1,band?8:0); line_h(24+y,m-half,m+half,1); if (band&&y>3) line_h(24+y,m-(y>>4),m+(y>>4)+1,8); }
	for (u16 far=4096;far>200;far-=64) for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; u16 d=(a->vy-bpos)&0x1FFF; if (d<far-64||d>=far) continue; u16 y=10400/d; if (y<1||y>39) continue; scaled(mid[y]+(s16)((s32)a->x*(y*2+2)/64),25+y,a->kind?y+4:(y*3>>2)+3,PIC(a->kind),0); } scaled(64+(sn(step*3)>>4),63,30,PIC(0),0); }

/* CROWD: 36 figures that run, jump and bump into each other */
static void crowd_reset(void) { nact=36; bpos=0; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; a->x=(s16)(rnd()&127)<<4; a->y=(s16)(rnd()%40)<<4; a->vx=(s8)rnd()/6; a->vy=0; a->kind=rnd()&3; a->timer=rnd(); a->hit=0; } }
static void crowd(void) { bpos++; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; a->x+=a->vx; if (a->x<-256) a->x=2048; if (a->x>2048) a->x=-256; a->vy+=6; a->y+=a->vy; s16 floor=(36+a->kind*4)<<4; if (a->y>floor) { a->y=floor; a->vy=-(s16)(50+(rnd()&63)); } a->timer++; if (a->hit) { a->hit--; continue; } for (u8 k=i+1;k<nact;k++) { Actor* b=&act[k]; s16 d=b->x-a->x; if (d>180||d<-180) continue; d=b->y-a->y; if (d>180||d<-180||b->hit) continue; d=a->vx; a->vx=b->vx; b->vx=d; a->hit=b->hit=15; if (!(k&7)) fx=6; break; } } }
static void crowd_show(void) { memset(fb,0,1024); for (u8 x=0;x<128;x++) { u8 a=x+(bpos>>1),b=x+bpos,c=x+bpos*2; u8 h1=22+(sn(a*2)>>4)+(sn(a*5)>>5),h2=38+(sn(b*3+40)>>5)+(sn(b)>>5); shade(2); column(x,h1,h2); shade(c&32?3:4); column(x,h2,56); shade(c&8?8:6); column(x,56,58); shade(1); column(x,58,64); } for (u8 k=0;k<4;k++) for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; if (a->kind==k) sprite(a->x>>4,(a->y>>4)-1,CRITTER+(u16)(a->hit>10?3:a->timer>>2&3)*64,a->vx<0); } }

/* BATTLE: through a maze, one ray for every column */
static u8 wall(u8 x,u8 y) { return P8(MAZE+((u16)(y&15)<<4)+(x&15)); }
static void battle_reset(void) { px=0x180; pz=0x180; pyaw=64; nact=30; for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; if (i<8) { do { a->x=rnd()&15; a->y=rnd()&15; } while (wall(a->x,a->y)||a->x+a->y<5); a->x=a->x*256+128; a->y=a->y*256+128; a->vx=a->vy=0; a->kind=2; a->timer=rnd(); } else a->timer=0; a->hit=0; } }
static void go(s16* x,s16* y,u8 yaw,u8 v,u8* t) { s16 dx=(s16)cs(yaw)*v>>7,dy=(s16)sn(yaw)*v>>7; s16 nx=*x+dx+(dx>0?50:-50),ny=*y+dy+(dy>0?50:-50); if (!wall(nx>>8,*y>>8)) *x+=dx; else *t=1; if (!wall(*x>>8,ny>>8)) *y+=dy; else *t=1; }
static void spark(s16 x,s16 y) { for (u8 i=8;i<nact;i++) { Actor* b=&act[i]; if (b->timer) continue; b->x=x; b->y=y; b->vx=(s8)rnd()>>1; b->vy=(s8)rnd()>>1; b->timer=20+(rnd()&15); b->kind=rnd()&63; if (rnd()<40) break; } }
static void battle(void) { static u8 turn; if (!step) turn=0; u8 t=0; if (turn) { turn--; pyaw+=(turn&128)?0:4; } else { go(&px,&pz,pyaw,26,&t); u8 l=pyaw-64; if (t) turn=wall((px+cs(l)*3)>>8,(pz+sn(l)*3)>>8)?16+(rnd()&16):48; else pyaw+=(s8)(((pyaw+32)&0xC0)-pyaw)>>2; }
	for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; if (i>=8) { if (a->timer) { a->timer--; a->x+=a->vx>>3; a->y+=a->vy>>3; } continue; } u8 h=0; go(&a->x,&a->y,a->timer,14,&h); if (h) a->timer=rnd()&0xC0; if (a->hit) a->hit--; else { s16 dx=(a->x-px)>>4,dy=(a->y-pz)>>4; if (dx<48&&dx>-48&&dy<48&&dy>-48) { s16 side=(dx*sn(pyaw)-dy*cs(pyaw))>>7; if (side<4&&side>-4) { a->hit=24; fx=18; spark(a->x,a->y); } } } } }
static void battle_show(void) { shade(0); s8 dx=cs(pyaw),dy=sn(pyaw); memset(fb,0,256); memset(fb+256,0,256); for (u8 y=32;y<64;y+=1) line_h(y,0,128,y<38?0:y<46?1:y<55?2:3); u8 lastk=0;
	for (u8 x=0;x<128;x++) { s8 c=(s8)(x-64); s16 rx=dx*2-((s16)dy*c>>6)*1,ry=dy*2+((s16)dx*c>>6)*1; if (!rx) rx=1; if (!ry) ry=1; u16 ax=rx<0?-rx:rx,ay=ry<0?-ry:ry; u16 ex=65535u/ax,ey=65535u/ay; u8 mx=px>>8,my=pz>>8; u32 sx=(u32)ex*(rx<0?(u8)px:256-(u8)px)>>8,sy=(u32)ey*(ry<0?(u8)pz:256-(u8)pz)>>8; u8 side=0; for (u8 n=0;n<24;n++) { if (sx<sy) { sx+=ex; mx+=rx<0?-1:1; side=0; } else { sy+=ey; my+=ry<0?-1:1; side=1; } if (wall(mx,my)) break; }
		u32 d=side?sy-ey:sx-ex; /* 256 is a distance of one square, times 1 for the middle ray */ u16 dd=d>>0; if (dd<40) dd=40; u16 h=8200/dd; depth[x]=dd>>3>255?255:dd>>3; u8 hit=side?(u8)(px+((s32)rx*(s32)d>>8)):(u8)(pz+((s32)ry*(s32)d>>8)); u8 half=h>64?64:h; u8 s=side?5:8; if (dd>900) s-=2; if (dd>1500) s-=2; shade(s); u8 brick=hit>>5; u8 k=(mx*7+my*3+brick)&255; s16 top=32-(s16)half,bot=32+(s16)half; column(x,top,bot); if (k!=lastk&&h>5) { shade(0); column(x,top,bot); } else if (h>8) { u16 m=half; if (h<=64) { dots[0]=dots[1]=dots[2]=dots[3]=0; column(x,32-(m>>1),32-(m>>1)+1); column(x,32,33); column(x,32+(m>>1),32+(m>>1)+1); } } lastk=k; }
	for (u8 i=0;i<nact;i++) { Actor* a=&act[i]; if (i>=8&&!a->timer) continue; s16 X=a->x-px,Y=a->y-pz; s16 z=((s32)X*dx+(s32)Y*dy)>>7,l=((s32)Y*dx-(s32)X*dy)>>7; if (z<50||z>3000) continue; s32 at=64+(s32)l*128/z; if (at<-60||at>190) continue; u8 f=z>>2>255?255:z>>2; if (i<8) { u16 q=11000/z; if (q>70) q=70; if (a->hit>16&&a->hit&1) continue; scaled(at,32+(u16)(8200/z>40?40:8200/z)-1,q,a->hit>12?PIC(3):PIC(2),f); } else if (at>=1&&at<127&&depth[(u8)at]>f) { s16 y=32+(s32)(32-(s16)a->kind-(s16)a->timer)*60/z; dot(at,y); dot(at+1,y); dot(at,y+1); dot(at+1,y+1); } } }

/* ---- the run */
static const char N0[] PROGMEM="FLIGHT",N1[] PROGMEM="RACE",N2[] PROGMEM="CROWD",N3[] PROGMEM="BATTLE"; static const char* const NAME[4]={N0,N1,N2,N3};
static u32 check; static u16 fps[4]; static u8 low[4];
typedef struct { u8 mark; u8 runs; u32 last; } Save; static Save* const kept=(Save*)512;
static void scene(u8 n) { rs=n*7919ul+1; step=0; switch (n) { case 0: flight_reset(); break; case 1: race_reset(); break; case 2: crowd_reset(); break; case 3: battle_reset(); break; }
	u16 start=now(),from=start,last=start; u8 worst=30,i=0; for (;step<STEPS;step++) { switch (n) { case 0: flight(); flight_show(); break; case 1: race(); race_show(); break; case 2: crowd(); crowd_show(); break; case 3: battle(); battle_show(); break; }
		memset(fb+7*128,0,2); { u8 k; const char* t=NAME[n]; for (k=0;P8(t+k);k++); k*=6; for (u8 x=0;x<k+1;x++) fb[7*128+x]=0; text(1,7,t,0); u8 w=step/12; for (u8 x=0;x<28;x++) fb[7*128+99+x]=x==0||x==27?0x3C:x<=w?0x3C:0x24; fb[7*128+98]=fb[7*128+127]=0; }
		while ((s16)(now()-last)<2) nap(); last=now(); show(); if (++i==30) { u16 t=last-from; u16 f=1800/(t?t:1); if (step>30&&f<worst) worst=f; from=last; i=0; } }
	u16 t=now()-start; fps[n]=(u32)STEPS*600/t; if (fps[n]>300) fps[n]=300; low[n]=worst; for (u8 k=0;k<nact;k++) { Actor* a=&act[k]; check=(check<<5|check>>27)^(u16)a->x; check=check*16777619ul+(u16)a->y; check=(check<<7|check>>25)+(u16)a->vx+a->timer; } check+=(u16)px; check^=(u32)(u16)pz<<8;
	while ((s16)(now()-start)<SLOT) nap(); }
static void title(void) { memset(fb,0,1024); text(4,0,PSTR("ARDUBOY"),1); text(4,2,PSTR("BENCHMARK"),1); text(4,5,PSTR("4 SCENES, NO BUTTON."),0); text(4,6,PSTR("TIME IT WITH A WATCH"),0); text(4,7,PSTR("RUNS"),0); text(73,7,PSTR("VERSION"),0); number(52,7,eeprom_read_byte(&kept->mark)==0xB7?eeprom_read_byte(&kept->runs):0,0); number(127,7,VERSION,0); show(); }
static void result(void) { u8 old=eeprom_read_byte(&kept->mark)==0xB7; u8 runs=old?eeprom_read_byte(&kept->runs):0; u32 last=old?eeprom_read_dword(&kept->last):0; if (runs<255) runs++; eeprom_update_byte(&kept->mark,0xB7); eeprom_update_byte(&kept->runs,runs); eeprom_update_dword(&kept->last,check);
	memset(fb,0,1024); text(1,0,PSTR("SCENE  GAME FPS  LOW"),0); for (u8 i=0;i<4;i++) { text(1,1+i,NAME[i],0); number(91,1+i,fps[i],1); number(121,1+i,low[i],0); } text(1,5,PSTR("SCORE=42000/SECONDS"),0); text(1,6,PSTR("CHECK"),0); hex(37,6,check); text(1,7,PSTR("RUN"),0); number(37,7,runs,0); text(49,7,old?last==check?PSTR("SAME AS LAST"):PSTR("NOT AS LAST!"):PSTR("THE FIRST"),0); TIMSK1=TIMSK3=0; TIMSK0=0; show(); for (;;) nap(); }
int main(void) { machine(); if (PART>=0) for (;;) scene(PART); title(); while (now()<INTRO) nap(); for (u8 i=0;i<4;i++) scene(i); result(); }
