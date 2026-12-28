/* data.h : made by make.py from vb.toml and the Dreamcast show, don't change it */
#define SCREEN_W 384
#define SCREEN_H 224
#define COLS 48
#define STRIDE 64 /* map places from one row to the next */
#define TILE_BYTES 16
#define MAP_BYTES 2
#define TILES 2047
#define TILES_A_TICK 1500
#define SPARKS 1
#define EXPECT 0x22DCF01Ful
#define BANK 0
#define PAL_BYTES 4
#define FILM_BYTES 13735544ul
#define MUSIC_BYTES 575000ul
#define TEXT_X 12
#define TEXT_Y 5
#define TEXT_W 40
#define CONSOLE "VIRTUAL BOY"
static const unsigned long film_at[6]={0,3050300,4823184,8887044,13722416,13730200};
static const unsigned char film_every[4]={2,2,2,2};
static const unsigned char palettes[6][4]={{0,1,2,3},{0,1,2,3},{0,1,2,3},{0,1,2,3},{0,1,2,3},{0,1,2,3}};
#define LETTER0 1983 /* map entry of the space; the next letter is one more */
#define MAP_BIG_ENDIAN 0
