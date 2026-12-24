/* keys.h : what the maker on the PC (HOST) and the game must see alike. Pictures have 16 steps of brightness; the colours come from the polygon: one of 1024 colours, each made of three of 32 curves (from brightness to red, green, blue).
   So there is a colour for each picture, tint (how strong red, green and blue are against the strongest of them, 0 to 7) and one of six steps of haze that the game ever shows */
#define MODELS 64
#define LANDS 2048
#define HAZES 6
#define WAVES 256 /* the water moves: so many places of its picture */
static const float HAZE[HAZES]={0,.15f,.31f,.47f,.63f,.8f};
static int tint(u32 c,int* top) { int r=c&255,g=c>>8&255,b=c>>16&255,m=r>g?r:g; if (b>m) m=b; *top=m; if (m<2) return 0777; return (r*7+m/2)/m<<6|(g*7+m/2)/m<<3|(b*7+m/2)/m; }
static const signed char HOLE[TEXTURES]={0,0,0,0,1,0,0,0,1,1,0}; /* tree, smoke, letters */
/* where the tables lie in the ROM for data */
#define AT_KEY(t,h,f) (((t)<<12|(h)<<3|(f))<<1) /* which head of a picture, 0: none. Each stands there twice, solid and half see-through */
#define AT_MODEL(m) (0x20000+(m)*16) /* place in the polygon ROM, points in the picture ROM, how many records */
#define AT_LAND(m) (0x22000+(m)*32) /* the same, then the heads for each haze */
#define AT_COLOURS 0x34000 /* 1024 colours, 0xC000 bytes of curves, 32 distances */
#define AT_CURVES 0x35000
#define AT_FAR 0x42000
#define AT_PICTURES 0x100000 /* both sheets */
#define DATASIZE 0x300000
/* places in the picture ROM, in halves of words */
#define HEADS 0x1000 /* 8 for each number; below lie the 256 ways to lay a whole picture on four corners */
#define COEF 420.f
