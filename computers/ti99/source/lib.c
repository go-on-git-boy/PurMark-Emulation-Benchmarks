/* lib.c : picture chip, sound chip and the parts that other computers have in machine code, TI-99/4A. No interrupts: the picture counter reads the picture chip's status */
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define ZP __attribute__((section(".pad")))
#define VDATA (*(volatile u8*)0x8C00)
#define VCTL (*(volatile u8*)0x8C02)
#define VSTAT (*(volatile u8*)0x8802)
#define SOUND (*(volatile u8*)0x8400)
ZP volatile u16 tick; ZP u16 va; ZP u8 vn; ZP const u8* vp; ZP u8 b8[8]; ZP u16 dx,dy,rx,ry; ZP u8 rdep,rtyp,cl[4],cr[4],cm[4],cg[4],ck8[4],wrow; u8 rb[128];
extern u8 rh[],rt[]; extern const u8 maze[]; void sound(void);
void poll(void) { if (VSTAT&0x80) { ++tick; sound(); } }
void vaddr(void) { poll(); VCTL=(u8)va; VCTL=(u8)(va>>8); }
void vput(void) { VCTL=(u8)va; VCTL=(u8)(va>>8); VDATA=b8[0]; }
void vcopy(void) { u8 n=vn; const u8* p=vp; do VDATA=*p++; while (--n); }
void vfill(void) { u8 n=vn,v=b8[0]; do VDATA=v; while (--n); }
void note(u8 v) { SOUND=v; }
void land(void) { u8 n=32; u8 a=b8[0],b=b8[1],c=b8[2],d=b8[3],e=b8[4],f=b8[5]; do { VDATA=a; VDATA=b; VDATA=c; VDATA=d; VDATA=e; VDATA=f; VDATA=b8[6]; VDATA=b8[7]; } while (--n); }
/* 32 signs of one line of land: the colour changes every time dx, counted up for every point, runs over */
void landline(void) { u8 x=15,y=16,i,l=0,r=0,now=0; u16 t=(u8)dx>>1; do { for (i=8;i;--i) { t=(t&255)+(dx&255); now+=(u8)(dx>>8)+(u8)(t>>8); l=l>>1|(now&1?128:0); r=r<<1|(now&1); } rb[x]=~l; rb[y]=r; ++y; } while (x--); }
/* one row of the road: colours of 4 pairs of lines in 32 columns */
void roadrow(void) { u8 i,n; u8 *p,v; for (i=0;i<4;++i) { p=rb+i; v=cg[i]; for (n=cl[i];n;--n) { *p=v; p+=4; } *p=ck8[i]; p+=4; for (n=cr[i]-cl[i]-1;n;--n) { *p=0xFE; p+=4; } *p=ck8[i]; p+=4; for (n=31-cr[i];n;--n) { *p=v; p+=4; } }
	p=rb; for (n=32;n;--n) { v=p[0]; VDATA=v; VDATA=v; v=p[1]; VDATA=v; VDATA=v; v=p[2]; VDATA=v; VDATA=v; v=p[3]; VDATA=v; VDATA=v; p+=4; } poll(); }
/* a ray: steps of an eighth of a field until a wall. rx: 256 is a field; ry: 16 times that */
void ray(void) { register u16 x=rx,y=ry,a=dx,b=dy; register const u8* m=maze; u8 n=0,w,t; for (;;) { ++n; x+=a; if ((w=m[(y>>8&0xF0)|(x>>8)])) { t=0x80; break; } y+=b; if ((w=m[(y>>8&0xF0)|(x>>8)])) { t=0x90; break; } } rdep=n; rtyp=w==1?t:t|0x20; }
/* one row of the maze: from the height of the wall in every column */
void wallrow(void) { u8 i,h,w=wrow,o=rdep<<3,e=rdep+192; for (i=0;i<32;++i) { h=rh[i]; if (h<=w) VDATA=e; else { h-=w; if (h>8) h=8; VDATA=h+o+rt[i]-1; } } }
