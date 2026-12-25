/* keys.h : what the maker on the PC (HOST) and the game must see alike. The 3D chip has no pictures, each polygon has one of 1024 colours; the list of colours of a model is given with each order to draw it.
   So there is a list for each model, tint (how strong red, green and blue are against the strongest of them, 0 to 7) and one of six steps of haze that the game ever shows */
#define MODELS 64
#define LANDS 2048
#define HAZES 6
#define CARDS 63 /* takes the place of a model: the plain colours of smoke and fire */
static const float HAZE[HAZES]={0,.15f,.31f,.47f,.63f,.8f};
static int tint(u32 c,int* top) { int r=c&255,g=c>>8&255,b=c>>16&255,m=r>g?r:g; if (b>m) m=b; *top=m; if (m<2) return 0777; return (r*7+m/2)/m<<6|(g*7+m/2)/m<<3|(b*7+m/2)/m; }
/* where the tables lie in the ROM for data */
#define AT_KEY(t,h,f) (((t)<<12|(h)<<3|(f))<<1) /* which list of colours, 0: none */
#define AT_MODEL(m) (0x80000+(m)*4) /* place in the polygon ROM */
#define AT_LAND(m) (0x81000+(m)*16) /* the same, then its list of colours and the way to the next haze */
#define AT_COLOURS 0x8A000 /* 1024 colours */
#define AT_LETTERS 0x8B000 /* 64 letters of 12 by 18 points, 2 bits each */
#define AT_LISTS 0x8FFF0 /* how many colours lie in the banked ROM */
#define DATASIZE 0x90000
