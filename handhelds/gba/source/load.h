/* load.h : how heavy the benchmark is. The only file to change for a harder one; then set VERSION and EXPECT anew */
#define VERSION 4
#define EXPECT 0x1708454A
#define FIRE 32     /* BATTLE: height of the fire, 256 points wide */
/* the dust: every piece looks at all others, but only one of so many pieces moves in each step (1: all). FLIGHT, RACE, CROWD, BATTLE */
#define PUSH0 1
#define PUSH1 2
#define PUSH2 1
#define PUSH3 6
/* the clouds of FLIGHT, RACE and CROWD fill the time that is left in each step, up to this line of 228 */
#define FULL 214
