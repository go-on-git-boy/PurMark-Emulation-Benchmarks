/* data.h : made by make.py from ws.toml and the Dreamcast show, don't change it */
#define SCREEN_W 224
#define SCREEN_H 144
#define COLS 28
#define STRIDE 32 /* map places from one row to the next */
#define TILE_BYTES 16
#define MAP_BYTES 2
#define TILES 511
#define TILES_A_TICK 150
#define SPARKS 1
#define EXPECT 0x22DCF01Ful
#define BANK 65536
#define PAL_BYTES 64
#define FILM_BYTES 2755164ul
#define MUSIC_BYTES 552000ul
#define TEXT_X 3
#define TEXT_Y 1
#define TEXT_W 26
#define CONSOLE "WONDERSWAN"
static const unsigned long film_at[6]={0,720896,1310720,1966080,2686976,2752512};
static const unsigned char film_every[4]={4,4,4,4};
static const unsigned char palettes[6][64]={{0,5,1,4,0,2,1,3,0,4,1,3,0,4,5,3,0,1,3,2,0,5,7,3,0,4,6,2,0,4,2,5,0,3,4,1,0,2,1,3,0,1,2,3,0,3,2,4,0,2,5,1,0,6,1,5,0,2,5,1,0,6,2,7},{1,7,0,3,1,4,2,0,1,2,0,3,1,7,2,0,1,0,2,3,1,5,0,2,1,6,0,2,1,5,4,0,1,5,7,0,1,5,6,4,1,0,2,3,1,0,2,3,1,4,3,5,1,4,0,2,1,4,5,0,1,6,0,5},{0,3,2,4,0,4,2,5,0,2,1,3,0,4,2,5,0,4,5,3,0,3,1,4,0,5,3,6,0,2,1,3,0,1,2,3,0,4,2,6,0,4,7,2,0,2,1,3,0,4,5,3,0,5,6,4,0,5,1,3,0,4,7,3},{0,2,1,3,0,6,1,5,0,5,3,7,0,4,2,5,0,2,5,1,0,3,1,4,0,1,3,5,0,5,2,6,0,4,2,6,0,2,5,1,0,1,2,3,0,4,1,5,0,4,7,2,0,3,2,4,0,2,1,3,0,2,1,5},{2,7,1,0,2,5,6,1,2,5,4,1,2,0,3,1,2,5,0,1,2,5,0,4,2,0,1,3,2,6,1,0,2,6,1,0,2,5,4,6,2,1,0,3,2,6,1,0,2,5,1,3,2,4,0,1,2,0,1,3,2,1,0,3},{1,4,0,3,1,0,3,4,1,0,3,4,1,0,3,4,1,6,7,0,1,0,3,4,1,0,3,4,1,5,4,6,1,0,3,4,1,0,3,4,1,6,3,7,1,0,3,4,1,0,3,4,1,0,3,4,1,0,3,4,1,0,3,4}};
#define LETTER0 2495 /* map entry of the space; the next letter is one more */
#define MAP_BIG_ENDIAN 0
