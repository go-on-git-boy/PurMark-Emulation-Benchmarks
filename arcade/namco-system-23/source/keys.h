/* keys.h : what the maker on the PC (HOST) and the game must see alike. A palette belongs to a picture, a tint (how strong red, green and blue are against the strongest of them, 0 to 7) and
   one of six steps of haze; a model exists once for each tint and haze it is ever seen with */
#define FIX 8192.f
#define MODELS 64
#define LANDS 2048
#define HAZES 6
static const float HAZE[HAZES]={0,.15f,.31f,.47f,.63f,.8f};
static int tint(u32 c,int* top) { int r=c&255,g=c>>8&255,b=c>>16&255,m=r>g?r:g; if (b>m) m=b; *top=m; if (m<2) return 0777; return (r*7+m/2)/m<<6|(g*7+m/2)/m<<3|(b*7+m/2)/m; }
/* the 256 tiles of a picture stand at tile number picture*256. In the tile map each picture fills a square of 4096 by 4096 points; the pictures with holes stand side by side in the last one, for the plane that says where the holes are */
static const signed char HOLE[TEXTURES]={-1,-1,-1,-1,0,-1,-1,-1,1,2,-1}; /* tree, smoke, letters */
#define LAST 15
/* where the tables lie in the ROM for data: at 0 the palettes: how many, then 768 bytes each */
#define AT_PALETTE(t,h,f) (0x20000+(((t)<<12|(h)<<3|(f))<<1))
#define AT_HOLES 0x40000
#define AT_MODEL(m,h,f) (0x100000+(((m)<<12|(h)<<3|(f))<<1))
#define AT_LAND(m,f) (0x180000+(((m)<<3|(f))<<1))
#define DATASIZE 0x190000
