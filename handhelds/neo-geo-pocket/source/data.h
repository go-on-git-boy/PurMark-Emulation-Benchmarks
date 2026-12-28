/* data.h : made by make_ngp.py from ngp.toml and the Dreamcast show, don't change it */
#define SCREEN_W 160
#define SCREEN_H 152
#define COLS 20
#define STRIDE 32
#define TILE_BYTES 16
#define MAP_BYTES 2
#define TILES 512
#define TILES_A_TICK 90
#define SPARKS 1
#define EXPECT 0x22DCF01Ful
#define BANK 65536
#define PAL_BYTES 20
#define FILM_BYTES 3438708ul
#define MUSIC_BYTES 552000ul
#define TEXT_X 0
#define TEXT_Y 0
#define TEXT_W 20
#define CONSOLE "NEO GEO POCKET"
#define LETTER0 0
#define MAP_BIG_ENDIAN 0
#define GLYPH_AT 448
#define GLYPHS " 0123456789.ABCDEFGHIJKLMNOPQRSTUVWXYZ"
#define R_FPS_X 64
#define R_LOW_X 116
#define R_ROWS 40,51,62,73
#define RATE 12000
#define MUSIC_TICKS 2757
#define MUSIC_AT 0x210000ul
#define FILM_BANK 10
static const unsigned long film_at[6]={0,843056,1464262,2343334,3426216,3432982};
static const unsigned char film_every[4]={3,3,3,3};
static const unsigned char palettes[6][20]={{6,4,2,4,2,0,6,3,1,5,3,1,7,1,1,1,0,7,7,0},{6,4,1,6,1,0,5,4,3,5,3,2,7,1,1,1,0,7,7,0},{6,4,2,4,2,0,6,5,3,5,3,1,7,1,1,1,0,7,7,0},{6,5,4,6,4,1,5,3,2,3,2,0,7,1,1,1,0,7,7,0},{6,5,4,6,4,1,5,3,2,3,2,0,7,1,1,1,0,7,7,0},{7,6,5,5,3,0,7,6,5,4,2,1,7,1,1,1,0,7,7,0}};
