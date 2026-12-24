/* keys.h : what the maker on the PC (HOST) and the game must see alike. The colours lie in 128 palettes of 256; the maker makes one for each picture and tint (how strong red, green and blue are against the strongest of them, 0 to 7) that the game ever shows. How bright a thing is comes from the light, haze from the drawing chip itself */
#define MODELS 32
#define LANDS 1700
#define WAVES 64 /* the water moves: so many places of its picture */
static int tint(u32 c,int* top) { int r=c&255,g=c>>8&255,b=c>>16&255,m=r>g?r:g; if (b>m) m=b; *top=m; if (m<2) return 0777; return (r*7+m/2)/m<<6|(g*7+m/2)/m<<3|(b*7+m/2)/m; }
static const signed char HOLE[TEXTURES]={0,0,0,0,1,0,0,0,1,1,0}; /* tree, smoke, letters: these are sprites */
#define FIX 1024 /* the chip's units in a pace */
/* where the tables lie in the ROM for data */
#define AT_PALETTES 0 /* 128 times 256 times 3 */
#define AT_MODEL(m,h) (0x18000+((m)*512+(h))*2) /* number of a model */
#define AT_LAND(m) (0x20000+(m)*2)
#define AT_COLOURS 0x21000 /* how many colours of sprites, then picture and colour, palette */
#define AT_SINE 0x22000
#define AT_SINE12 0x23000
#define AT_HEIGHTS 0x24000
#define AT_ROAD 0x2C000
#define AT_COUNT 0x2F000
#define DATASIZE 0x30000
/* sprites: 32 by 32 points each */
#define TILE_SMOKE 64
#define TILE_TREE 96
