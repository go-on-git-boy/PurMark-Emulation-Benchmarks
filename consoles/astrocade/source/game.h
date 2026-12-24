/* game.h: what all the parts share */
typedef unsigned char u8; typedef unsigned int u16;
#define NRAY 40
extern const u8 maze[256];
__sfr __at 0x00 C0R; __sfr __at 0x04 C0L; __sfr __at 0x08 MODE; __sfr __at 0x09 SPLIT; __sfr __at 0x0A VBL; __sfr __at 0x0C MAGIC; __sfr __at 0x0D INFB; __sfr __at 0x0E INMOD; __sfr __at 0x0F INLIN;
__sfr __at 0x10 S0; __sfr __at 0x11 SA; __sfr __at 0x12 SB; __sfr __at 0x13 SC; __sfr __at 0x14 SVIB; __sfr __at 0x15 SVC; __sfr __at 0x16 SVAB; __sfr __at 0x17 SNOI; __sfr __at 0x19 XPAND;
__sfr __at 0x05 C1L; __sfr __at 0x06 C2L; __sfr __at 0x07 C3L;
#define SCR ((u8*)0x4000)
#define N 21
extern u8 x[N],y[N],h[N],vx[N],vy[N],ox[N],oy[N],op[N];
#define ph x
#define qh y
#define pl vx
#define ql vy
#define way ox
extern u8 hh[NRAY],pt[NRAY];
#define cen hh
extern u8 list[66];
extern u8 *lp,*lq;

extern volatile u8 tick;
extern volatile u8 bang;
extern u16 tk;
extern u8 due,step,scene;
extern u8 mus,mt,mv;
extern u8 zx,zy,zp;
extern u8 fi[4],fd[4];
extern u16 sdx,sdy;
extern u8 rd,rt;
extern u8 *z1;
extern const u8 *z2;
extern u8 zw,zh,zn;
#define neg(v) ((v)&128)
extern u8 a,b,ra,rb,rc,rx,c0,c1,c2,c3,i,pos,nj,j,bend,want,yaw,turn,g,d,k,ex,ey,c,s,dp,sd,right,q;
extern const u8 *const *pics;
u8 seed(u8); u8 rnd(void); u8 sum(u8);
void at(u8 p,u8 a,u8 b); void put(u8 i,u8 p,u8 a,u8 b); void text(u8 a,u8 b,const u8 *t,u8 col); void mid(u8 b,const u8 *t,u8 col); void num(u8 a,u8 b,u8 v,u8 col);
void bar(u8 a,u8 n,u8 v); void cols(u8 b,u8 c); void show(const u8 *l); void one(u8 a,u8 b,u8 l); void land(const u8 *c); u8 mul(u8 u,u8 v);
void ray(void); void fill(void); void seg(u8 c,u8 a,u8 b); void rcol(void);
#define K(h,l) ((h)<<3|(l))
