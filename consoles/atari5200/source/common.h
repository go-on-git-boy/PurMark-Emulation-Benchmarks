typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16;
#define CONST const
#define MORE __attribute__((section(".more")))
#define SPARE __attribute__((section(".spare")))
#define ZP __attribute__((section(".zp.bss")))
#define COLD __attribute__((noinline,minsize))
#include "names_5200.h"
#define P(a) (*(volatile u8*)(a))
#define FW 160
#define FT 2
#define FH 46
#define FSPEED 2
#define FAR 256
#define RSPEED 4
#define RMUL 1
#define CW 148
#define BTURN 8
#define BWALK 60
#define NFLY 24
#define NCAR 12
#define NTREE 12
#define FLOORS 6
#define NFIG 48
#define NROB 16
#define MAXN 48
#define ZPSMALL
extern ZP volatile u8 ticks[2];
#define POLL
static inline u16 readt(void) { u8 a,b; do { b=ticks[1]; a=ticks[0]; } while (b!=ticks[1]); return (u16)b<<8|a; }
#define tick readt()
#ifdef SIM
const u16 STEPS[4]={200,200,100,75}; const u8 TICKS[4]={3,3,6,8}, SECOND[4]={20,20,10,8};
#else
extern const u16 STEPS[4]; extern const u8 TICKS[4], SECOND[4];
#endif
void scene_in(u8 k); void scene_out(u8 k); void title(void); void result(void);
