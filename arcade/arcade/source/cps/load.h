/* load.h : how heavy every scene is. This is the only file to touch for a harder benchmark: raise a number, build with -DTIME, look at the last page:
   every scene has to stay at 60. Then raise VERSION and write the new SAME RUN CHECK into RIGHT */
#define VERSION "4"
#define RIGHT 0x58CC7A0EUL
/* the dust: every piece looks at all others, but only so many pieces move in each step. FLIGHT, RACE, CROWD, BATTLE */
#define PUSH0 1
#define PUSH1 1
#define PUSH2 2
#define PUSH3 1
