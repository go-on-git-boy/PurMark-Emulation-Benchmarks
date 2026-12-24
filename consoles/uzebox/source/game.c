/* Uzebox Benchmark: four scenes that always play the same. The picture is built row by row, 96 by 52 points of 16 colours, in the time that the
   signals for the screen leave over */
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
typedef uint8_t u8; typedef int8_t s8; typedef uint16_t u16; typedef int16_t s16; typedef uint32_t u32;
#define CONST const __flash
#define FL extern const __flash
#ifndef EXPECT
#define EXPECT 0xF5B428C4ul
#endif
#define FW 96
#define FT 0
#define FH 25
#define FSPEED 2
#define FAR 256
#define RSPEED 4
#define RMUL 1
#define CW 96
#define BTURN 8
#define BWALK 50
#define NFLY 10
#define NCAR 7
#define NTREE 8
#define FLOORS 4
#define NFIG 28
#define NROB 6
#define MAXN 28
extern volatile u8 tick8[2] asm("tick"), mode, pal; extern volatile struct { u16 f[2]; u8 v[2]; u16 p[2]; } snd; extern u8 hud[36], fb[48*52]; extern const u8 pals[] PROGMEM;
static u16 readt(void) { u8 a,b; do { b=tick8[1]; a=tick8[0]; } while (b!=tick8[1]); return (u16)b<<8|a; }
#define tick readt()
static void music(void); static u8 playing;
#define POLL music()
static const u16 STEPS[4]={200,120,150,150}; static const u8 TICKS[4]={3,5,4,4}, SECOND[4]={20,12,15,15};
static void scene_in(u8 k); static void scene_out(u8 k); static void title(void); static void result(void);
#include "names.h"
#include "sim.h"
static void music(void) { static u8 last,note=255; u8 t=tick8[0],i; if (t==last||!playing) return; last=t; if (t>>3!=note) { note=t>>3; i=t>>3&31; snd.f[0]=pgm_read_byte(tuneh+i)<<8|pgm_read_byte(tunel+i); snd.v[0]=28; if (!(i&1)) { i>>=2; snd.f[1]=pgm_read_byte(bassh+i)<<8|pgm_read_byte(bassl+i); snd.v[1]=32; } } else { if (snd.v[0]) snd.v[0]-=2; if (snd.v[1]) snd.v[1]-=2; } }
/* ---- pictures to be drawn in this step, later ones over earlier ones */
#define MAXP 40
static u8 pn, py[MAXP], pp[MAXP], pcol[MAXP]; static s8 pxx[MAXP];
static u8 lb[32+96+32];
static void put(u8 p,s16 x,s8 y,u8 c) { if (x<-30||x>=96||pn==MAXP) return; pxx[pn]=(s8)x; py[pn]=(u8)y; pp[pn]=p; pcol[pn]=c; ++pn; }
static void pictures(u8 y) { u8 i,p,d,w,c; for (i=0;i<pn;++i) { p=pp[i]; d=y-py[i]; if (d>=pgm_read_byte(pich+p)) continue; w=pgm_read_byte(picw+p); { const u8* s=pic+(pgm_read_byte(pichi+p)<<8|pgm_read_byte(piclo+p))+(u16)d*w; u8* q=lb+32+pxx[i]; u8 k=pcol[i]; do { c=pgm_read_byte(s++); if (c) *q=c==255?k:c; ++q; } while (--w); } } }
static void pack(u8 y) { u8* s=lb+32; u8* q=fb+(u16)y*48; u8 n=48; do { u8 a=*s++; asm("swap %0":"+r"(a)); a|=*s++; *q++=a; } while (--n); }
static void fill(u8 c) { u8 n=96; u8* q=lb+32; do *q++=c; while (--n); }
static const char* const NAME[4]={"FLIGHT","RACE","CROWD","BATTLE"};
static void wait1(void) { u8 a=tick8[0]; while (tick8[0]==a) POLL; }
static void letters(u8* q,const char* s) { while (*s) *q++=*s++-32; }
static void scene_in(u8 k) { u16 i; u8 j; wait1(); for (i=0;i<sizeof fb;++i) fb[i]=0; for (j=0;j<36;++j) hud[j]=j<11?0:64; letters(hud+1,NAME[k]); hud[35]=0; pal=(u8)(((u16)pals>>8)+k*2); mode=0; }
static void flight_out(void) { u8 i,y,x; s16 e=sn((u8)step)/8+26; put(I_CLOUD,(s16)(96-(u8)(step>>1)),4,0); put(I_CLOUD,(s16)(40-(u8)(step>>1)),14,0); for (i=0;i<NFLY;++i) put(hit[i]?I_UFO+1:I_UFO,ax[i],(s8)ay[i],0); for (i=0;i<3;++i) put(I_SHIP+i,e+i*18,36+((i&1)<<1),0);
	for (y=0;y<52;++y) { if (y<26) fill(1); else { u16 a=0,s=pgm_read_byte(landh+y-26)<<8|pgm_read_byte(landl+y-26); u8 *r=lb+32+48,*l=r,v=(u8)(pgm_read_byte(landz+y-26)+pos)>>4&1; for (x=0;x<48;++x) { u8 b=((u8)(a>>8)^v)&1; *r++=2+b; *--l=3-b; a+=s; } } pictures(y); pack(y); } }
static u8 ord[MAXP];
static void race_out(void) { static u8 mid[32]; u8 i,j,r,w,s,y; s16 x; { s16 d=0,m=48*256,b=bend/3; for (i=32;i;) { --i; mid[i]=(u8)(m>>8); d+=b; m+=d; } }
	for (i=0;i<nact;++i) { r=i; for (j=i;j&&ay[ord[j-1]]>ay[r];--j) ord[j]=ord[j-1]; ord[j]=r; }
	for (r=nact;r;) { --r; i=ord[r]; w=ay[i]>255?255:(u8)ay[i]; for (s=31;s&&pgm_read_byte(roadz+s)<w;--s); if (s<2) continue; w=s>24?0:s>16?1:s>10?2:s>5?3:4; x=ax[i]*(s16)pgm_read_byte(roadw+s)/64+(s8)mid[s]-(pgm_read_byte(cw+w)>>1); w+=i<NCAR?I_CAR+(i%3)*CSIZES:I_TREE; put(w,x,(s8)(21+s-pgm_read_byte(pich+w)),0); }
	for (y=0;y<52;++y) { fill(1); if (y<20) { if (y>11) { u8 h=20-y; s=(u8)(step>>3)+(u8)(bend>>2); for (i=0;i<96;++i) if (pgm_read_byte(hill+((u8)(i+s)&127))>=h) lb[32+i]=14; } }
		else { u8 z,a,b,e,g; j=y-20; z=pgm_read_byte(roadz+j)+(u8)pos; g=z&16?2:3; fill(g); w=pgm_read_byte(roadw+j); e=1+(j>>4); x=(s8)mid[j]-(s16)w-e; b=0; for (i=0;i<e;++i,++x) if (x>=0&&x<96) lb[32+x]=z&8?4:7; a=z&16?5:6; for (i=w<<1;i;--i,++x) if (x>=0&&x<96) lb[32+x]=a; for (i=0;i<e;++i,++x) if (x>=0&&x<96) lb[32+x]=z&8?4:7; if (z&16) { x=(s8)mid[j]-(e>>1); for (i=0;i<e;++i,++x) if (x>=0&&x<96) lb[32+x]=4; } (void)b; }
		pictures(y); pack(y); } }
static void crowd_out(void) { u8 i,y,f,r,x; for (i=0;i<NFIG;++i) { f=I_MAN+(timer[i]>>2&3)+(vx[i]<0?4:0); r=(u8)ay[i]*13+3-(vy[i]>>2); put(f,ax[i],(s8)r,5+(i&3)); if (ax[i]>88) put(f,ax[i]-96,(s8)r,5+(i&3)); }
	for (y=0;y<52;++y) { r=y%13; if (r<11) { fill(1); if (r>1&&r<5) for (x=4+(y/13&1)*8;x<96;x+=16) { lb[32+x]=10; lb[33+x]=10; lb[34+x]=10; } } else if (r==11) fill(2); else for (x=0;x<96;++x) lb[32+x]=(u8)(x*7+y)%11>2?3:4; pictures(y); pack(y); } }
static void battle_out(void) { static u8 rh[48],c0[48],c1[48],ra[48],rs1[48]; u8 i,r,w,h,y; s16 c,s,x,yy,z,l; c=cs(yaw); s=sn(yaw); 
	{ s16 qx=(c<<4)+s*16,qy=(s<<4)-c*16; for (i=0;i<48;++i) { s16 dx=qx>>6,dy=qy>>6,x0=px,y0=pz; u8 d=0,m,side=0; for (;;) { ++d; x0+=dx; m=wall(x0,y0); if (m) break; y0+=dy; m=wall(x0,y0); if (m) { side=1; break; } } qx-=(s*2)/3; qy+=(c*2)/3; rh[i]=pgm_read_byte(ph+d); m=5+(m>1?2:0)+side; h=side?(u8)x0:(u8)y0; c0[i]=h&0x80?m+4:m; c1[i]=(h+64)&0x80?m+4:m; ra[i]=0; rs1[i]=pgm_read_byte(brick+rh[i]); ck+=d; } }
	POLL; for (r=0;r<NROB;++r) { x=(ax[r]-(s16)px)>>4; yy=(ay[r]-(s16)pz)>>4; if (x>120||x<-120||yy>120||yy<-120) continue; z=(x*c+yy*s)>>7; if (z<6) continue; l=(yy*c-x*s)>>7; x=48+l*48/z; if (x<3||x>92) continue; w=(u8)(z>>1); h=pgm_read_byte(ph+w); if (h<rh[(u8)x>>1]) continue; w=h>22?0:h>14?1:h>10?2:h>6?3:4; put(I_ROB+w,x-(pgm_read_byte(rw+w)>>1),(s8)(26+h-pgm_read_byte(rw+w)),0); if (hit[r]) pcol[pn-1]=1; }
	for (y=0;y<52;++y) { u8 a=y<26?26-y:y-25, bg=y<26?(y<14?2:1):(y<38?3:4); u8* q=lb+32; for (i=0;i<48;++i) { u8 v=bg; if (rh[i]>=a) { v=ra[i]&32?c1[i]:c0[i]; ra[i]+=rs1[i]; } *q++=v; *q++=v; } pictures(y); pack(y); } }
static void scene_out(u8 k) { u8 i; pn=0; POLL; if (k==0) flight_out(); else if (k==1) race_out(); else if (k==2) crowd_out(); else battle_out(); i=(u8)(step*24/STEPS[k]); hud[11+i]=65; }
/* ---- pages: 18 rows of 36 signs */
static u8* line(u8 y) { return fb+(u16)y*36; }
static void text(u8 y,u8 x,const char* s) { letters(line(y)+x,s); }
static void page(void) { u16 i; wait1(); for (i=0;i<18*36;++i) fb[i]=0; mode=1; }
static void digits(u8 y,u8 x,u16 v,u8 point) { u8 n=0; u8* q=line(y)+x; do { *--q=(u8)(v%10)+16; v/=10; if (point&&!n) { *--q=14; ++n; } ++n; } while (v||(point&&n<3)); }
static void hex(u8 y,u8 x,u16 v) { u8 i,k; u8* q=line(y)+x; for (i=0;i<4;++i) { k=(u8)(v>>12); v<<=4; *q++=k<10?16+k:23+k; } }
static void title(void) { page(); text(1,2,"UZEBOX BENCHMARK"); text(3,2,"FOUR SCENES OF 10 SECONDS."); text(4,2,"IT PLAYS BY ITSELF,"); text(5,2,"NOTHING TO PRESS."); text(8,2,"TAKE THE TIME WITH A WATCH"); text(9,2,"FROM FLIGHT TO THE RESULTS."); text(14,2,"VERSION 1"); playing=1; }
static void result(void) { u8 i; playing=0; snd.v[0]=snd.v[1]=0; page(); text(1,2,"UZEBOX BENCHMARK 1"); text(3,2,"SCENE     GAME FPS   LOWEST"); for (i=0;i<4;++i) { text(4+i,2,NAME[i]); digits(4+i,20,fps[i],1); digits(4+i,29,low[i],0); }
#ifdef TIME
	for (i=0;i<4;++i) digits(9,8+i*7,busy[i]*10/(STEPS[i]/10),0);
#else
	text(9,2,"FULL SPEED SHOWS 20 12 15 15");
#endif
	text(11,2,"SPEED IN PER CENT = 4200 /"); text(12,2,"SECONDS FROM FLIGHT TO HERE"); text(14,2,"SAME RUN CHECK"); hex(14,18,ch); hex(14,22,ck); text(15,2,ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT&0xFFFF)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE"); }
int main(void) { DDRC=0xFF; PORTC=0; DDRB=0x11; PORTB=0x11; DDRD=0x80; TCCR2A=(1<<COM2A1)|(1<<WGM21)|(1<<WGM20); TCCR2B=1; OCR2A=128; OCR1A=1819; TCCR1B=(1<<WGM12)|(1<<CS10); TIMSK1=1<<OCIE1A; sei(); run(); return 0; }
