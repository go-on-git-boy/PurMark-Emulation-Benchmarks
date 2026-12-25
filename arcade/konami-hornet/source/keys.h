/* keys.h : what the maker on the PC (HOST) and the game must see alike: where things lie in the ROM for data */
#define MODELS 32
#define LANDS 1400
#define DATA 0x7E000000u
#define AT_SINE 0
#define AT_SINE12 0x1000
#define AT_HEIGHTS 0x2000
#define AT_ROAD 0xA000
#define AT_MODEL 0xC000 /* where each model begins, in the ROM of the signal processor */
#define AT_LAND 0xC100
#define AT_DSP 0xE000 /* the signal processor's program */
#define DATASIZE 0x14000
#define PICWORDS 43691 /* a picture and all its halves, two points in each number */
