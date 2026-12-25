/* draw_c.h : the routines that every computer has in its own machine code, here in C for the check on the PC */
#define B(p) M[(u16)(p)]
#ifdef PAGE8
#define LASTY 7
#define LASTX 22
#else
#define LASTY 14
#define LASTX 1
#endif
static u16 T; static const char* NM; static long last;
#define put put0
static void pt(int x,int y) { if (x<0||x>=W||y<0||y>=H) return; B(A_buf+y*SB+(x>>3))|=128>>(x&7); }
void put_(void) { pt(B(A_rx0),B(A_ry0)); }
void rect_(void) { int x0=(s8)B(A_rx0),x1=(s8)B(A_rx1),y0=(s8)B(A_ry0),y1=(s8)B(A_ry1),p=B(A_rp),x,y; if (y0<0) y0=0; if (y1>H-1) y1=H-1; if (x0<0) x0=0; if (x1>W-1) x1=W-1; for (y=y0;y<=y1;++y) for (x=x0;x<=x1;++x) { int v=(y&1?p>>2:p)>>(x&1)&1,m=128>>(x&7); if (v) B(A_buf+y*SB+(x>>3))|=m; else B(A_buf+y*SB+(x>>3))&=~m; } }
void line_(void) { s8 x0=B(A_rx0),y0=B(A_ry0),x1=B(A_rx1),y1=B(A_ry1); int dx=x1-x0,dy=y1-y0,e; s8 a=1,b=1; if (dx<0) dx=-dx,a=-1; if (dy<0) dy=-dy,b=-1; e=dx-dy; while (1) { pt((u8)x0,(u8)y0); if (x0==x1&&y0==y1) return; { int f=e+e; if (f>-dy) e-=dy,x0+=a; if (f<dx) e+=dx,y0+=b; } } }
void draw_(void) { u8 s=B(A_ps); s8 x=B(A_rx0),y=B(A_ry0); u16 p=rw(A_pp); u8 i,j,b,m; u16 d=2048/s,e,f=0; x-=s>>1; y-=s; for (j=0;j<s;++j) { b=B(p+(f>>8)); f+=d; m=0x80; e=0; for (i=0;i<s;++i) { if (b&m) pt((u8)(x+i),(u8)(y+j)); e+=d; while (e>255) { e-=256; m>>=1; } } } }
void march_(void) { static const u8 Z[8]={0x11,0x40,0x04,0x31,0x00,0x46,0x10,0x02}; u16 x=rw(A_mx),y=rw(A_my),dx=rw(A_ml),dy=rw(A_mz); u8 n=0; do { x+=dx; y+=dy; ++n; } while (n<60&&!(Z[y>>8&7]>>(x>>8&7)&1)); ww(A_mx,x); ww(A_my,y); B(A_mn)=n; }
void clear_(void) { int i; for (i=0;i<SB*H;++i) B(A_buf+i)=0; }
void now(void) { a=++T; } void show(void) { int x,y; static int n; if (getenv("SHOW")&&++n==atoi(getenv("SHOW"))) { for (y=0;y<H;++y) { for (x=0;x<W;++x) putchar(B(A_buf+y*SB+(x>>3))&(128>>(x&7))?'#':'.'); putchar(10); } } if (getenv("OPS")) printf("%ld ",N-last); last=N; } void look(void) {} void gauge(void) {} void song(void) {} void hush(void) {}
void type(void) { u16 p=rw(A_type_2); int x=B(A_type_0),y=B(A_type_1); printf("\n%2d %2d ",x,y); while (B(p)) putchar(B(p)),p++; if (y==LASTY&&x==LASTX) { puts(""); exit(0);} fflush(stdout); }
