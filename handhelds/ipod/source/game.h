/* game.h : the drawing of the small game for a screen of up to 160 points a line in four shades: two planes of bits, `ink` and `tone`; ink and tone together are black, ink alone is a
   dark gray, tone alone a light one. The things are black with white insides, land and walls are gray. The system brings: flip_(), tone_(note), halt_(), tick and start.
   g.c (logic and tables) comes from gen.py */
#define PLANE (W_*H_/8)
static u8 planes[2*PLANE] __attribute__((aligned(4)));
#define ink planes
#define tone (planes+PLANE)
static u8 *to; static const u8* from; static volatile u8 tick; static u8 o_;
#define at(y,x) (to=ink+(y)*(W_/8)+(x))
#define put(v) (to[PLANE]=(v),*to++=(v))
#define both(i,t) (to[PLANE]=(t),*to++=(i))
#define get() (*from++)
#define skip(n) (to+=(n))
#define src(t,h,l) (from=(t)+((u32)(h)<<8|(u8)(l)))
#define mulh(a,b) ((u8)(((u32)(u8)(a)*(u8)(b))>>8))
#define neg(v) ((u8)(v)&128)
#define add2(h,l,dh,dl) do{u32 z_=((u32)(h)<<8|(l))+((u32)(dh)<<8|(dl)); (h)=(u8)(z_>>8); (l)=(u8)z_;}while(0)
static u8 spr_(u8 x,u8 y,u8 p); static void tone_(u8 v); static void flip_(void); static void halt_(void);
#define quiet_() tone_(0)
#define clear_() ((void)0)
#define ready_() ((void)0)
#define start_() (tick=0,sc_=0)
#define ticks_() (tick)
#define tick0_() (tick=0)
static void sky(void); static void marks_(void); static void ray_(void); static void maze__(void); static void fill_(u8 y,u8 n,u8 v); static void land_(void); static void floor__(void);
#include G_FILE

/* 32 points of a thing: cover is what it hides, black is what is drawn; b: the byte where they begin, sh: how many points further */
HOT static void line(int o,int b,u32 cover,u32 black,int sh) { u32 c=cover>>sh,i=black>>sh; u8 c4=sh?(u8)(cover<<(8-sh)):0,i4=sh?(u8)(black<<(8-sh)):0; u8 *p=ink+o+b,*q=tone+o+b;
	for (int k=0;k<4;k++,b++,p++,q++,c<<=8,i<<=8) if (b>=0&&b<BW) { *p=(u8)((*p&~(c>>24))|(i>>24)); *q=(u8)((*q&~(c>>24))|(i>>24)); } if (b>=0&&b<BW) { *p=(u8)((*p&~c4)|i4); *q=(u8)((*q&~c4)|i4); } }
#define L4(s) ((u32)(s)[0]<<24|(u32)(s)[1]<<16|(u32)(s)[2]<<8|(s)[3])
HOT static u8 spr_(u8 x8,u8 y8,u8 p) { int x=x8-32,y=y8-32,n,o; const u8* s;
	if (p>=NSMALL) { s=BIG+(p-NSMALL)*256; x-=16; y-=31; if (x<=-32||x>=W) return 0; n=32; if (y<0) { n+=y; s-=8*y; y=0; } if (y+n>H) n=H-y; for (o=y*BW;n>0;n--,s+=8,o+=BW) { u32 c=L4(s); if (c) line(o,x>>3,c,L4(s+4),x&7); } }
	else { s=PICS+p*64; x-=8; y-=15; if (x<=-16||x>=W) return 0; n=16; if (y<0) { n+=y; s-=4*y; y=0; } if (y+n>H) n=H-y; for (o=y*BW;n>0;n--,s+=4,o+=BW) if (s[0]|s[2]) line(o,x>>3,(u32)s[0]<<24|(u32)s[2]<<16,(u32)s[1]<<24|(u32)s[3]<<16,x&7); }
	return 0; }
/* BATTLE: a copy of the maze that also knows where the robots stand */
static u8 cells[256],was[NB];
static void marks_(void) { int k; if (!step_) for (k=0;k<256;k++) cells[k]=MAZE[k]; else for (k=0;k<NB;k++) cells[was[k]]=MAZE[was[k]]; for (k=0;k<NB;k++) { was[k]=rob_[k]; cells[was[k]]=2; } }
HOT static void ray_(void) { u32 g=(u32)gh_<<8|gl_,i=(u32)ih_<<8|il_,dg=(u32)dh_<<8|dl_,di=(u32)eh_<<8|el_,m; u8 n=0; for (;;) { g=(g+dg)&65535; i=(i+di)&65535; m=((i>>8)&0xf0)|g>>12; if (cells[m]) { if (cells[m]==1) break; for (int k=0;k<NB;k++) if (rob_[k]==m&&seen_[k]==255) { seen_[k]=n; at_c_[k]=c_; } } if (++n>=DEEP) break; } n_=n; gh_=(u8)(g>>8); o_=(u8)((g-dg)>>8)&0xf0; }
/* one column of 8 points: two walls of 4 beside each other, one face light, the other dark with joints; the floor in dots */
HOT static void column(int c,int half,int h,int dark) { u8 m=half?0x0f:0xf0; int o=c; for (int y=0;y<H;y++,o+=BW) { int d=y<MID?MID-1-y:y-MID; u8 a=0,b=0; if (d<h) { a=dark?m:0; b=dark?((y&7)==(half?3:7)?m:0):((y&7)==(half?3:7)?0:m); if (d==h-1) a=b=m; } else if (y>=MID) b=(y&1)?0:(u8)(0x88>>(y&2)); else if (y<MID/3) b=(y&3)?0:0x11; b&=m; ink[o]=(u8)(half?ink[o]|a:a); tone[o]=(u8)(half?tone[o]|b:b); } }
static void maze__(void) { for (int c=0;c<BW;c++) { column(c,0,hh_[c*2],how_[c*2]); column(c,1,hh_[c*2+1],how_[c*2+1]); } }
static void fill_(u8 y,u8 n,u8 v) { memset(ink+y*BW,v,n*BW); memset(tone+y*BW,v,n*BW); }
/* sky, hills, land in perspective: every line takes its pattern from its distance; light and dark fields */
HOT static void sky(void) { for (int y=0;y<HZ-HILL;y++) { memset(ink+y*BW,0,BW); memset(tone+y*BW,y<HZ/4?((y&1)?0:0x55):y<HZ/2?((y&1)?0:(y&2)?0x11:0x44):0,BW); }
	u8 *a=ink+(HZ-HILL)*BW,*b=tone+(HZ-HILL)*BW; for (int r=0;r<HILL;r++) { const u8* h=HILLS+(r<<LOGW); for (int k=0;k<BW;k++) { *a++=h[(k+hx_)&(WAVE-1)]; *b++=0; } } }
HOT static void land_(void) { u8 ph=(cam_>>1)&7,*a=ink+HZ*BW,*b=tone+HZ*BW; sky();
	const u8* s=LAND+ph*32; for (int d=0;d<GROUND;d++,s+=256) { u8 flip=((u8)(FAR[d]+pos_)&8)?0:255,m=(d&1)?0x22:0x88; for (int k=0;k<BW;k++) { u8 v=s[k]^flip; *a++=0; *b++=(u8)(v|m); } } }
/* CROWD: a floor of slabs */
static void floor__(void) { for (int y=0;y<H;y++) { int r=(y+k_)&31; memset(ink+y*BW,0,BW); u8* b=tone+y*BW; if (r==0) memset(b,255,BW); else for (int k=0;k<BW;k++) b[k]=(u8)((((k+((y+k_)>>5))&3)==0?0x80:0)|((r&3)==2?0x08:0)); } }
