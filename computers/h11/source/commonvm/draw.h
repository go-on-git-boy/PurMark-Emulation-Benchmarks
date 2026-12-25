/* draw.h : the drawing of small.c in C, for computers that c16.py works for. The names are those of draw80.h, which passes the numbers over fixed places */
u8 rx0,rx1,ry0,ry1,rp,ps; const u8* pp; s16 mx,my,ml,mz; u8 mn;
static const u8 BT[8]={128,64,32,16,8,4,2,1}, FL[4]={0,0xAA,0x55,0xFF}, MZ[8]={0x11,0x40,0x04,0x31,0x00,0x46,0x10,0x02};
u8 buf[SB*H];
void put_(void) { static u8* q; if (rx0>=W||ry0>=H) return; q=buf+((u16)ry0<<3)+(rx0>>3); *q|=BT[rx0&7]; }
void rect_(void) { static s8 a,b,c,d; static u8 i,j,n,l,r,m; static u8 *q,*p; a=rx0; b=rx1; c=ry0; d=ry1; if (c<0) c=0; if (d>H-1) d=H-1; if (a<0) a=0; if (b>W-1) b=W-1; if (a>b||c>d) return;
	i=(u8)a>>3; j=(u8)b>>3; l=0xFF>>(a&7); r=0xFF<<(7-(b&7)); n=j-i; if (!n) l&=r; p=buf+((u16)(u8)c<<3)+i;
	for (;c<=d;++c) { m=FL[((c&1)?rp>>2:rp)&3]; q=p; *q=*q&~l|m&l; if (n) { ++q; for (j=n-1;j;--j) *q++=m; *q=*q&~r|m&r; } p+=SB; } }
void line_(void) { static s8 x,y,ex,ey,a,b; static s16 dx,dy,e,f; x=rx0; y=ry0; ex=rx1; ey=ry1; a=b=1; dx=ex-x; dy=ey-y; if (dx<0) { dx=-dx; a=-1; } if (dy<0) { dy=-dy; b=-1; } e=dx-dy; dy=-dy;
	while (1) { if ((u8)x<W&&(u8)y<H) buf[((u16)(u8)y<<3)+((u8)x>>3)]|=BT[x&7]; if (x==ex&&y==ey) return; f=e+e; if (f>dy) { e+=dy; x+=a; } if (f<dx) { e+=dx; y+=b; } } }
void draw_(void) { static u8 i,j,b,m,x; static u16 d,e,f; static u8* q; d=2048/ps; f=0; rx0-=ps>>1; ry0-=ps;
	for (j=ps;j;--j) { b=pp[f>>8]; f+=d; if (ry0<H&&b) { q=buf+((u16)ry0<<3); m=128; e=0; x=rx0; for (i=ps;i;--i) { if ((b&m)&&x<W) q[x>>3]|=BT[x&7]; ++x; e+=d; while (e>255) { e-=256; m>>=1; } } } ++ry0; } }
void march_(void) { mn=0; do { mx+=ml; my+=mz; ++mn; } while (mn<60&&!(MZ[(my>>8)&7]>>((mx>>8)&7)&1)); }
