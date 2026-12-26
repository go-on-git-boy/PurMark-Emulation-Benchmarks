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
#define T565(a) ((1u<<27)|((a)>>3))
#define T4444(a) ((2u<<27)|((a)>>3))
static u16 tw[256]; static u32 twid(int x,int y) { return tw[y]|(tw[x]<<1); }
static float hash(int x,int y) { u32 h=x*374761393u+y*668265263u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffff)*(1/65536.f); }
static float noise(float x,float y,int m) { int i=(int)x,j=(int)y; float a=x-i,b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b);
	#define H(p,q) hash((p)&(m-1),(q)&(m-1))
	return (H(i,j)*(1-a)+H(i+1,j)*a)*(1-b)+(H(i,j+1)*(1-a)+H(i+1,j+1)*a)*b; }
static u32 c565(float r,float g,float b) { int R=r*31,G=g*63,B=b*31; if (R>31)R=31; if (G>63)G=63; if (B>31)B=31; if(R<0)R=0; if(G<0)G=0; if(B<0)B=0; return (R<<11)|(G<<5)|B; }
static void put16(u32 t,int x,int y,u32 c) { *(volatile u16*)(VR+t+twid(x,y)*2)=c; }
static const u8 clay[COLORS][3]={{240,184,172},{224,112,140},{234,223,190},{58,20,32},{34,6,15},{176,74,92},{216,90,120},{255,208,64},{236,236,244},{224,168,144},{140,18,42},{58,32,22},{208,208,216},{34,30,40},{176,58,84},{240,228,200},{150,96,54},{170,20,50},{30,14,40},{200,208,72},{100,60,130},{255,255,255},{220,40,50},{184,120,136},{232,232,240},{255,208,64}};
static const u8 furs[8][3][3]={{{185,128,63},{110,68,32},{232,184,120}},{{138,132,148},{74,70,86},{196,192,204}},{{230,220,203},{176,164,140},{255,255,255}},{{92,76,90},{40,26,38},{140,120,140}},{{208,138,88},{138,74,36},{240,180,136}},{{168,154,128},{110,98,76},{212,200,176}},{{126,110,132},{70,54,76},{170,154,176}},{{185,128,63},{110,68,32},{232,184,120}}};
