/* colour.h : the drawing of the small game in colours, by the processor alone, into `pix` (W*S by H*S points). The system brings: flip_(), tone_(note), halt_(), quiet_(), tick (32 a second), begun(scene).
   g.c (logic, tables, pictures) comes from colour.py */
static volatile u8 tick; static u8 o_;
#define mulh(a,b) ((u8)(((u32)(u8)(a)*(u8)(b))>>8))
#define neg(v) ((u8)(v)&128)
#define add2(h,l,dh,dl) do{u32 z_=((u32)(h)<<8|(l))+((u32)(dh)<<8|(dl)); (h)=(u8)(z_>>8); (l)=(u8)z_;}while(0)
static void spr_(u8 x,u8 y,u8 p); static void tone_(u8 v); static void flip_(void); static void halt_(void); static void quiet_(void); static void begun(int scene);
#define clear_() ((void)0)
#define ready_() ((void)0)
#define start_() (tick=0,sc_=0,begun(part_))
#define ticks_() (tick)
#define tick0_() (tick=0)
static void marks_(void); static void ray_(void); static void maze__(void); static void fill_(u8 y,u8 n,u8 v); static void land_(void); static void floor__(void); static void road__(void); static void name_(void); static void text_(u8 x,u8 y,u8 n,u8 p); static void hexa_(u8 x,u8 y,u8 v);
#define page_() fill_(0,H,0)
#include G_FILE
#define PW (W*S)
#define PH (H*S)
#ifdef DIRECT
static PX* pix; /* the system's own picture */
#else
static PX pix[PW*PH] __attribute__((aligned(4)));
#endif
/* n points of one colour. SPAN: the system has a command that fills, and memcpy is one as well */
#ifdef SPAN
static void span(PX* p,int n,PX c) { if (n>0) SPAN(p,n,c); }
#else
HOT static void span(PX* p,int n,PX c) { u32 v=sizeof(PX)==2?(u32)c*0x10001u:(u32)c*0x1010101u; while (n>0&&((size_t)p&3)) { *p++=c; n--; } u32* q=(u32*)p; int k=n/(int)(4/sizeof(PX)); n-=k*(int)(4/sizeof(PX)); for (;k>=8;k-=8,q+=8) { q[0]=v; q[1]=v; q[2]=v; q[3]=v; q[4]=v; q[5]=v; q[6]=v; q[7]=v; } while (k-->0) *q++=v; p=(PX*)q; while (n-->0) *p++=c; }
#endif
HOT static void box(int k,int x,int y,int w,int h) { if (x<0) { w+=x; x=0; } if (y<0) { h+=y; y=0; } if (x+w>PW) w=PW-x; if (y+h>PH) h=PH-y; if (w<=0) return; PX c=PIX(k);
#ifdef SPAN
	if (w==PW) { span(pix+y*PW,h*PW,c); return; }
#endif
	for (PX* p=pix+y*PW+x;h>0;h--,p+=PW) span(p,w,c); }
HOT static void spr_(u8 x8,u8 y8,u8 p) { int n=(p<NSMALL?16:32)*S,x=(x8-(p<NSMALL?40:48))*S,y=(y8-(p<NSMALL?47:63))*S; const PX* s=THINGS+THING[p]; if (x<=-n||x>=PW) return;
	for (int j=0;j<n;j++,y++) { int k=*s++,at=x; if (y>=PH) return; if (y<0) { while (k--) s+=2+s[1]; continue; } PX* d=pix+y*PW; while (k--) { at+=s[0]; int m=s[1]; s+=2; int a=at<0?-at:0,e=at+m>PW?PW-at:m; 
#ifdef SPAN
		if (e>a) memcpy(d+at+a,s+a,(u32)(e-a));
#else
		for (int i=a;i<e;i++) d[at+i]=s[i];
#endif
		s+=m; at+=m; } } }
static void letter(int x,int y,int k) { for (int j=0;j<5;j++) for (int i=0;i<3;i++) if (FONT3[k*5+j]>>(2-i)&1) box(K_WHITE,(x+i)*S,(y+j)*S,S,S); }
static void word(int x,int y,int n,int p) { for (int i=0;i<n;i++) { char c=LETTERS_[p+i]; if (c!=' ') letter(x+i*4,y,c=='.'?37:c=='-'?38:c<'A'?c-'0':c-'A'+10); } }
static void text_(u8 x,u8 y,u8 n,u8 p) { word(x*8,y,n,p); }
static void hexa_(u8 x,u8 y,u8 v) { letter(x*8,y,v>>4); letter(x*8+4,y,v&15); }
static void fill_(u8 y,u8 n,u8 v) { (void)v; box(K_DARK_,0,y*S,PW,n*S); }
static void name_(void) { box(K_DARK_,0,(H-8)*S,PW,8*S); word(2,H-6,6,PARTP[part_]); box(K_BARE,(W-52)*S,(H-5)*S,48*S,3*S); if (gone_) box(K_BARF,(W-52)*S,(H-5)*S,8*gone_*S,3*S); }
static void sky(void) { for (int i=0;i<8;i++) { int a=(HZ-HILL)*i/8,b=(HZ-HILL)*(i+1)/8; box(K_SKY+i,0,a*S,PW,(b-a)*S); }
#ifdef SPAN
	static PX wide[HILL][(256+W)*S]; static u8 made; if (!made) { made=1; for (int y=0;y<HILL;y++) for (int x=0;x<256+W;x++) for (int i=0;i<S;i++) wide[y][x*S+i]=HILLP[y*256+(x&255)]; }
	for (int y=0;y<HILL;y++) { PX* d=pix+(HZ-HILL+y)*S*PW; const PX* s=wide[y]+(hx_&31)*8*S; for (int i=0;i<S;i++) memcpy(d+i*PW,s,PW); } }
#else
	int from=(hx_&31)*8; for (int y=0;y<HILL;y++) { const PX* h=HILLP+y*256; PX* d=pix+(HZ-HILL+y)*S*PW; int k=from; for (int x=0;x<W;x++,k=(k+1)&255) { PX c=h[k]; for (int i=0;i<S;i++) *d++=c; } for (int i=1;i<S;i++) memcpy(d+(i-1)*PW,d-PW,PW*sizeof(PX)); } }
#endif
/* fields in perspective: every line takes its two colours in turns */
HOT static void land_(void) { int ph=cam_>>1&7; sky(); for (int d=0;d<GROUND;d++) { int g=d*8/GROUND,a=K_FA+g,b=K_FB+g,per=(d+3)*PW/70; if ((u8)(FAR[d]+pos_)&8) { int t=a; a=b; b=t; } PX* p=pix+(HZ+d)*S*PW; if (per<8) { span(p,PW,PIX(a)); } else { int half=per>>1,x=PW/2-ph*per/8; while (x>0) x-=per; PX c=PIX(a),e=PIX(b); span(p,PW,c); for (;x<PW;x+=per) { int l=x<0?0:x,r=x+half>PW?PW:x+half; if (r>l) span(p+l,r-l,e); } } for (int i=1;i<S;i++) memcpy(p+i*PW,p,PW*sizeof(PX)); } }
HOT static void road__(void) { sky(); for (int d=0;d<GROUND;d++) { int f=(u8)(FAR[d]+pos_)&8,m=(mid_[d]-32)*S,w=WIDE[d]*S,s=1+w/12,y=(HZ+d)*S; box(f?K_GB:K_GA,0,y,PW,S); box(f?K_EB:K_EA,m-w-s,y,2*(w+s),S); box(f?K_RB:K_RA,m-w,y,2*w,S); if (f) box(K_EA,m-s/2,y,s,S); } }
static void floor__(void) { int up=pos_&31; for (int r=0;r<H+32;r+=32) { int odd=((r>>5)+(pos_>>5))&1; for (int c=-16*odd,i=odd;c<W;c+=32,i++) { int x=c*S,y=(r-up)*S; box(i&1?K_SLA:K_SLB,x,y,32*S,32*S); box(K_SLL,x,y+S,32*S,S); box(K_SLD,x,y,32*S,S); box(K_SLD,x,y,S,32*S); } } }
static void maze__(void) { for (int i=0;i<5;i++) { int a=MID*i/5,b=MID*(i+1)/5; box(K_CEIL+i,0,a*S,PW,(b-a)*S); box(K_GRND+i,0,(MID+a)*S,PW,(b-a)*S); }
	for (int c=0;c<NR;) { int h=hh_[c],w=how_[c],e=c+1; while (e<NR&&hh_[e]==h&&how_[e]==w) e++; int g=h*15/MID,k=(w?K_WB:K_WA)+g,j=(w?K_WBD:K_WAD)+g,x=c*4*S,n=(e-c)*4*S; box(k,x,(MID-h)*S,n,2*h*S); box(K_DARK_,x,(MID-h)*S,n,S); box(K_DARK_,x,(MID+h-1)*S,n,S); if (h>16) { box(j,x,(MID-h/2)*S,n,S); box(j,x,MID*S,n,S); box(j,x,(MID+h/2)*S,n,S); } c=e; } }
/* BATTLE: a copy of the maze that also knows where the robots stand */
static u8 cells[256],was[NB];
static void marks_(void) { int k; if (!step_) for (k=0;k<256;k++) cells[k]=MAZE[k]; else for (k=0;k<NB;k++) cells[was[k]]=MAZE[was[k]]; for (k=0;k<NB;k++) { was[k]=rob_[k]; cells[was[k]]=2; } }
HOT static void ray_(void) { u32 g=(u32)gh_<<8|gl_,i=(u32)ih_<<8|il_,dg=(u32)dh_<<8|dl_,di=(u32)eh_<<8|el_,m; u8 n=0; for (;;) { g=(g+dg)&65535; i=(i+di)&65535; m=((i>>8)&0xf0)|g>>12; if (cells[m]) { if (cells[m]==1) break; for (int k=0;k<NB;k++) if (rob_[k]==m&&seen_[k]==255) { seen_[k]=n; at_c_[k]=c_; } } if (++n>=DEEP) break; } n_=n; gh_=(u8)(g>>8); o_=(u8)((g-dg)>>8)&0xf0; }
