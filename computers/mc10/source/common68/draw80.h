/* draw80.h : small.c draws with draw80.asm (8080) or draw68.s (6800). The numbers go over fixed places in the memory */
extern u8 rx0,rx1,ry0,ry1,rp,ps; extern const u8* pp; extern s16 mx,my,ml,mz; extern u8 mn;
void put_(void); void rect_(void); void line_(void); void draw_(void); void march_(void); void clear_(void);
#define put(a,b) { rx0=(a); ry0=(b); put_(); }
#define rect(a,b,c,d,e) { rx0=(a); rx1=(b); ry0=(c); ry1=(d); rp=(e); rect_(); }
#define line(a,b,c,d) { rx0=(a); ry0=(b); rx1=(c); ry1=(d); line_(); }
#define draw(a,b,c,d) { pp=(a); rx0=(b); ry0=(c); ps=(d); draw_(); }
#define MARCH_ { mx=MX; my=MY; ml=l; mz=z; march_(); x=mx; y=my; n=mn; }
#undef memset
#define memset(a,b,c) clear_()
