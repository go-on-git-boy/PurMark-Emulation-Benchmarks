/* small.c : the benchmark for computers with very little memory. Four scenes that always play the same, on a picture of W by H blocks.
   plat.h of the computer gives: W, H, SB (bytes a line), HZ, MACHINE, the ticks of each scene, now(), show(), look(), type(), gauge(), and big[] or small sizes */
#include "plat.h"
#ifndef ASK		/* a computer without an interrupt looks at its clock here */
#define ASK
#endif
#ifndef PART
#define PART -1
#endif
#ifndef EXPECT
#define EXPECT 0
#endif
#define SLOT (HZ*10+HZ/2)
#define SETUP (HZ/2)
#ifdef OWNDRAW
extern u8 buf[SB*H];
#else
u8 buf[SB*H];
#endif
u16 ch,ck; static u16 rs,step,steps; static u8 k_; static u16 fps[4]; static u16 low[4];
#ifdef TIMES
u16 most[4];
#endif
static const u8 TICKS[4]={T_FLIGHT,T_RACE,T_CROWD,T_BATTLE};
static const s8 WAVE[64]={0,6,12,19,24,30,36,41,45,49,53,56,59,61,63,64,64,64,63,61,59,56,53,49,45,41,36,30,24,19,12,6,0,-6,-12,-19,-24,-30,-36,-41,-45,-49,-53,-56,-59,-61,-63,-64,-64,-64,-63,-61,-59,-56,-53,-49,-45,-41,-36,-30,-24,-19,-12,-6};
/* own small pictures, 8 by 8 */
static const u8 MAN[2][8]={{0x18,0x3C,0x18,0x7E,0x99,0x18,0x24,0x66},{0x18,0x3C,0x18,0x7F,0x98,0x18,0x18,0x18}}, CAR[8]={0x00,0x3C,0x42,0xFF,0xFF,0xDB,0xE7,0xC3}, ROBOT[8]={0x3C,0x24,0x3C,0xFF,0xBD,0xBD,0x24,0x66}, CLOUD[8]={0,0x18,0x3C,0x7E,0xFF,0xFF,0,0};
static const u8 MAZE[8]={0x11,0x40,0x04,0x31,0x00,0x46,0x10,0x02};
#define sn(a) WAVE[(u8)(a)&63]
static u8 rnd(void) { rs=rs*5+0x3DB5; return rs>>8; }
static const u8 BIT[8]={128,64,32,16,8,4,2,1};
#ifdef OWNDRAW
#include "draw80.h"
#else
static void put(u8 x,u8 y) { u8* p; if (x>=W||y>=H) return; p=buf+(u16)y*SB; p+=x>>3; *p|=BIT[x&7]; }
/* pat: four bits for a square of two by two */
static void rect(s8 x0,s8 x1,s8 y0,s8 y1,u8 pat) { u8 a,b,l,r,m,c; u8* p; if (y0<0) y0=0; if (y1>H-1) y1=H-1; if (x0<0) x0=0; if (x1>W-1) x1=W-1; if (x0>x1||y0>y1) return; ASK; a=(u8)x0>>3; b=(u8)x1>>3; l=0xFF>>(x0&7); r=0xFF<<(7-(x1&7)); if (a==b) l&=r; p=buf+(u16)(u8)y0*SB; b-=a;
	for (;y0<=y1;++y0) { m=(y0&1)?pat>>2:pat; c=0; if (m&1) c=0xAA; if (m&2) c|=0x55; { u8* q=p+a; u8 n=b; *q=*q&~l|c&l; if (n) { ++q; while (--n) *q++=c; *q=*q&~r|c&r; } } p+=SB; } }
static void line(s8 x0,s8 y0,s8 x1,s8 y1) { s16 dx=x1-x0,dy=y1-y0,e; s8 a=1,b=1; if (dx<0) { dx=-dx; a=-1; } if (dy<0) { dy=-dy; b=-1; } ASK; e=dx-dy; while (1) { put(x0,y0); if (x0==x1&&y0==y1) return; { s16 f=e+e; if (f>-dy) { e-=dy; x0+=a; } if (f<dx) { e+=dx; y0+=b; } } } }
/* a picture made as large as s blocks, its middle at x and its feet at y */
static void draw(const u8* p,s8 x,s8 y,u8 s) { u8 i,j,b,m; u16 d=2048/s,e,f=0; x-=s>>1; y-=s; for (j=0;j<s;++j) { b=p[f>>8]; f+=d; m=0x80; e=0; ASK; for (i=0;i<s;++i) { if (b&m) put(x+i,y+j); e+=d; while (e>255) { e-=256; m>>=1; } } } }
#endif
static s8 near(s16 v) { return v<-120?-120:v>127?127:v; }

static s16 ax[12],ay[12]; static s8 vx[12],vy[12]; static u8 land[8][5],way; static s16 bend; static u8 yaw,turn;
#define MX ax[0]
#define MY ay[0]
static void enter(void) { u8 i,j; way=0; bend=0; yaw=0; turn=0; for (i=0;i<8;++i) for (j=0;j<5;++j) land[i][j]=rnd()&7; for (i=0;i<12;++i) { ax[i]=k_==3?(s16)(rnd()&7)<<8|128:rnd()&63; ay[i]=k_==3?(s16)(rnd()&7)<<8|128:k_==1?i*24+16:0; vx[i]=rnd()&1?1:-1; vy[i]=k_==1?2+(i&1):0; } if (k_==3) MX=MY=0x280; }
static void hills(u8 off,s8 base) { u8 x; s8 h; for (x=0;x<W;++x) { h=base-8-(sn(x*2+off)>>4)-(sn(x*5+off)>>5); put(x,h); rect(x,x,h+1,base-1,1); } }

static void flight(void) { u8 r,i,z; s16 px,x; s8 lx[5],ly[5],ox,oy,sx,sy; if ((++way&7)==0) for (i=0;i<5;++i) land[(u8)(way>>3)+5&7][i]=rnd()&7; px=sn(step)>>2;
	for (i=0;i<3;++i) draw(CLOUD,(s8)((u8)(i*24-(step>>2))&63),12+(i&1)*3,14);
	for (r=5;r;) { --r; z=r*8+10-(way&7); for (i=0;i<5;++i) { x=(s16)i*28-56-px; ASK; sx=near(W/2+x*14/(s16)z); sy=near(H/3+(s16)(14-land[(u8)(way>>3)+r&7][i])*(H/4)/(s16)z); ASK; if (i) line(ox,oy,sx,sy); if (r<4) line(lx[i],ly[i],sx,sy); ox=lx[i]=sx; oy=ly[i]=sy; } }
	for (i=0;i<3;++i) { ax[i]+=vx[i]; if (ax[i]<6||ax[i]>W-7) vx[i]=-vx[i]; r=step*2+i*20; sx=ax[i]; sy=H/3+(sn(step+i*16)>>4); ASK; { s8 a=sx+(sn(r)>>3),b=sy-(sn(r+16)>>4),c=sx+(sn(r+24)>>3),d=sy-(sn(r+40)>>4),e=sx+(sn(r+40)>>3),f=sy-(sn(r+56)>>4); line(a,b,c,d); line(c,d,e,f); line(e,f,a,b); } } }

#define BOW(w) (bend*(s16)(w)*(s16)(w)>>(H>64?9:8))
static void race(void) { u8 y,i,d,w; s16 c,z; if (!(step&15)) vx[11]=(s8)(rnd()&15)-8; if (bend<vx[11]) ++bend; else if (bend>vx[11]) --bend; way+=3; hills((u8)(step+bend),H/3);
	for (y=H/3;y<H;++y) { d=y-H/3+2; w=H-1-y; c=W/2+BOW(w); z=(u8)(300/d+way); w=(u16)d*W/72; rect(0,W-1,y,y,z&8?6:7); rect(near(c-w-1),near(c+w+1),y,y,z&4?15:0); rect(near(c-w),near(c+w),y,y,0); if (z&4) put(near(c),y); }
	for (i=0;i<4;++i) { ay[i]-=vy[i]; if (ay[i]<10) ay[i]+=90; d=(H*2)/(u8)ay[i]*2+2; y=H/3+d; w=H-1-y; if (y<H) draw(CAR,W/2+(s8)BOW(w)+((s16)vx[i]*(s16)d>>2),y,(d>>1)+3); } draw(CAR,W/2+bend,H-1,W/5); }

static void crowd(void) { u8 i,j; ++way; hills(way,H*5/8); for (i=0;i<3;++i) { j=(u8)(i*32-way)&127; if (j<W) rect(j,j+15,H/3+i*4,H/3+1+i*4,15); } rect(0,W-1,H-6,H-6,15); for (i=0;i<W;++i) rect(i,i,H-5,H-1,(u8)(i+way)&8?6:9);
	for (i=0;i<12;++i) { ax[i]=(ax[i]+vx[i])&63; if (vy[i]||!(rnd()&15)) { if (!vy[i]) vy[i]=1; ay[i]+=vy[i]-5; if (++vy[i]>9) vy[i]=0; } for (j=0;j<i;++j) if (!((j^i)&1)&&ax[i]==ax[j]) vx[i]=-vx[i]; draw(MAN[(ax[i]>>1)&1],(u16)ax[i]*W/64,(i&1?H-6:H*5/8)+ay[i],W/8); } }

static u8 wall(s16 x,s16 y) { return MAZE[(u8)(y>>8)&7]>>((u8)(x>>8)&7)&1; }
static void battle(void) { static u8 deep[W/2]; u8 i,n,h; s16 c,e,x,y,z,l; s8 t; 
	if (turn) { --turn; yaw+=2; } c=sn(yaw+16); e=sn(yaw); if (!turn) { x=MX+c*3; y=MY+e*3; if (wall(x,y)) turn=8; else { MX+=c; MY+=e; } }
	for (i=0;i<W/2;++i) { t=((s16)i*64/(W/2))-32; ASK; l=(c*2-(e*t>>5))>>2; z=(e*2+(c*t>>5))>>2;
#ifdef OWNDRAW
		MARCH_;
#else
		x=MX; y=MY; n=0; do { x+=l; y+=z; ++n; } while (n<60&&!wall(x,y));
#endif
		 deep[i]=n; h=H*4/(n+4); if (h>H/2) h=H/2; rect(i*2,i*2+1,H/2-h,H/2+h,(u8)(x>>8^y>>8)&1?7:6); }
	for (i=1;i<6;++i) { ASK; if (step&1) { x=ax[i]+(s16)vx[i]*32; if (wall(x,ay[i])) vx[i]=-vx[i]; else ax[i]=x&0x7FF; } x=((ax[i]-MX+0x400)&0x7FF)-0x400; y=((ay[i]-MY+0x400)&0x7FF)-0x400; x>>=3; y>>=3; ASK; z=(x*c+y*e)>>6; ASK; l=(y*c-x*e)>>6; if (z<10) continue; x=W/2+l*(W/2)/z; if (x<0||x>=W) continue; ASK; n=z/4+1; if (deep[(u8)x>>1]<n) continue; h=H*4/(n+4); draw(ROBOT,x,H/2+h,h+(h>>1)); } }

/* ---- pages */
static void number(u8 x,u8 y,u16 v,u8 point) { char b[8]; u8 i=7,n=0; b[7]=0; do { b[--i]='0'+(u8)(v%10); v/=10; if (++n==point) b[--i]='.'; } while (v||n<=point); x+=i; x-=6; type(x,y,b+i); }
static void hex(u8 x,u8 y,u16 v) { char b[5]; u8 i=4,n; b[4]=0; while (i) { n=(u8)v&15; b[--i]=n<10?'0'+n:'A'-10+n; v>>=4; } type(x,y,b); }
#ifdef PAGE8		/* eight lines of forty letters */
#define TITLE_ type(1,0,MACHINE " BENCHMARK"); type(1,2,"FOUR SCENES, 10 SECONDS EACH."); type(1,3,"IT PLAYS BY ITSELF."); type(1,4,"TAKE THE TIME WITH A WATCH"); type(1,5,"FROM FLIGHT TO THE RESULTS."); type(1,7,"VERSION 1")
#define ROW1 1
#define NOTES_ type(22,1,"SCORE = 42000 /"); type(22,2,"SECONDS BY A WATCH"); type(22,3,"FROM FLIGHT TO"); type(22,4,"HERE. 42 SECONDS"); type(22,5,"ARE FULL SPEED."); type(1,6,"CHECK"); hex(7,6,ch); hex(11,6,ck); type(1,7,OK_); type(22,7,"VERSION 1")
#else
#define TITLE_ type(1,1,MACHINE " BENCHMARK"); type(1,4,"FOUR SCENES, 10 SECONDS EACH."); type(1,6,"IT PLAYS BY ITSELF."); type(1,8,"TAKE THE TIME WITH A WATCH"); type(1,9,"FROM FLIGHT TO THE RESULTS."); type(1,12,"VERSION 1")
#define ROW1 2
#define NOTES_ type(1,8,"SCORE = 42000 / SECONDS BY A"); type(1,9,"WATCH, FLIGHT TO THIS PAGE."); type(1,10,"42 SECONDS ARE FULL SPEED."); type(1,12,"CHECK"); hex(7,12,ch); hex(11,12,ck); type(1,13,OK_); type(1,14,"VERSION 1")
#endif
#define OK_ (ch==(u16)(EXPECT>>16)&&ck==(u16)(EXPECT)?"AS IT SHOULD BE":"NOT AS IT SHOULD BE")
static const char NAME[4][7]={"FLIGHT","RACE","CROWD","BATTLE"};
void main_(void) { u8 i,k; u16 start,first,last,t,f,worst; ch=ck=0; 
	look(4); TITLE_; t=now(); while (now()-t<HZ*4);
	for (k=0;k<4;++k) { 
#if PART+1>0
		k=PART;
#endif
		start=now(); hush(); k_=k; rs=k*7919+1; look(k); type(0,PAGES-1,NAME[k]); song(1); enter(); steps=HZ*10/TICKS[k]; worst=1; while (now()-start<SETUP); last=first=now();
		for (step=0;step<steps;++step) { memset(buf,0,sizeof buf); if (k==0) flight(); else if (k==1) race(); else if (k==2) crowd(); else battle(); show(); gauge((u8)(step*16/steps));
#ifdef TIMES
			t=now()-last; if (t>most[k]) most[k]=t;
#endif
			while ((f=now()-last)<TICKS[k]); last+=f; if (f>worst) worst=f; }
		t=last-first; f=(u16)HZ*steps; fps[k]=f/t*10+f%t*10/t; low[k]=(u16)HZ*10/worst; for (i=0;i<12;++i) { ch=(ch<<1|ch>>15)^ax[i]; ck=(ck<<1|ck>>15)+ay[i]+ch; ch+=(u8)vx[i]; } ck+=rs; for (t=0;t<sizeof buf;++t) { ASK; ch=(ch<<1|ch>>15)+buf[t]; } while (now()-start<SLOT); }
	hush(); look(4); type(1,0,MACHINE " BENCHMARK"); type(1,ROW1,"SCENE     FPS LOWEST"); for (i=0;i<4;++i) { type(1,ROW1+1+i,NAME[i]); number(13,ROW1+1+i,fps[i],1); number(20,ROW1+1+i,low[i],1); 
#ifdef TIMES
		number(27,ROW1+1+i,most[i],0);
#endif
	} NOTES_;
#ifdef OWNPICTURE		/* the ZX80 has a picture only while it does nothing else */
	while (1) now();
#endif
	while (1); }
