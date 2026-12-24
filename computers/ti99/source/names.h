#define NAME1 "TI-99/4A"
#ifndef EXPECT
#define EXPECT 0xF50C861Cul
#endif
#define SPEEDS
#ifndef TI_T
#define TI_T {4,17,3,11}
#define TI_S {150,35,200,54}
#define TI_N {15,4,20,6}
#endif
static const u16 STEPS[4]=TI_S; static const u8 TICKS[4]=TI_T, SECOND[4]=TI_N;
#define FULL "FULL SPEED SHOWS 15 3 20 5"
