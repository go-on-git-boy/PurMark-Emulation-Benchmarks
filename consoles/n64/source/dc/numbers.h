static float fsin(float x) { /* period 1 */
	x-=(int)x; if (x<0) x+=1; float s=1; if (x>=.5f) { x-=.5f; s=-1; } if (x>.25f) x=.5f-x; x*=6.2831853f; float y=x*x;
	return s*x*(1-y*(1/6.f-y*(1/120.f-y/5040.f))); }
static float fcos(float x) { return fsin(x+.25f); }
static float fabsf_(float x) { return x<0?-x:x; }
static float fsqrt_(float x) { return __builtin_sqrtf(x); }
static u32 rs=1; static u32 rnd(void) { rs=rs*1103515245u+12345u; return rs>>8; }
static float rn(void) { return (rnd()&0xffff)*(1/65536.f); }
#define TX_SKY(i) (0x400000u+(i)*0x20000u) /* four of 256x256, one for every scene */
#define TX_WALL   0x480000u
#define TX_SKIN(i) (0x600000u+(i)*0x20000u) /* eight cats: fur, eye and 24 other colors */
#define TX_AMP    0x4A0000u
#define TX_TONGUE 0x4C0000u
#define TX_FLOOR  0x4E0000u
#define TX_MAP    0x500000u /* the color picture of the public domain models */
#define TX_GLOW   0x520000u
#define TX_FONT   0x528000u
#define TX_FIRE   0x540000u /* two of 128x128, calculated new for every picture */
#define TX_LIVE(i) (0x560000u+(i)*0x20000u) /* two times two of 256x256, new for every picture */
#define TX_SMOKE  0x5E0000u
#define TX_LID    0x5E8000u /* the big eyes: lids with a hole, and a whole small eye */
#define TX_LITTLE 0x5F8000u
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }
