/* dots.h : letters and pages for systems whose picture has 16 bits a point; W is also the length of a line */
#define SW W
#define SH H
static u16 ink(u32 c) { return RGB16(c&255,c>>8&255,c>>16&255); }
static void dot(int x,int y,u16 c) { if (x>=0&&x<W&&y>=0&&y<H) picture[y*W+x]=c; }
static void text(int x,int y,int size,const char* s,u32 c) { u16 k=ink(c); for (;*s;s++,x+=LW*size) for (int j=0;j<12*size;j++) for (int i=0;i<8*size;i++) if (font[*s-32][j/size]>>(i/size)&1) dot(x+i,y+j,k); }
static void shadowed(int x,int y,int size,const char* s,u32 c) { text(x+size,y+size,size,s,0xff201010u); text(x,y,size,s,c); }
static void pagebegin(void) { u16 k=ink(0xff241812u); for (int i=0;i<W*H;i++) picture[i]=k; }
static void rest(u32 t) { (void)t; }
static void hook_scene(int sc);
static void pageend(void);
static void shown(int sc);
static void hook_time(int x,int y);
