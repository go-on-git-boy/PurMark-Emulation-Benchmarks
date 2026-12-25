/* load.h : how heavy the game is. Change a number, run build.sh, and put the check number the result page shows into expect.h */
#define DUST {22,16,20,20} /* FLIGHT, RACE, CROWD, BATTLE: grains of dust and sparks, at most 25, all of them push each other away */
#define PAIRS {2,1,1,2} /* with how many others each grain is compared in one step */
#define SPRINGS 8  /* springs worked out in one step, of 24 */
/* The rest of the load is the picture itself: build.py, RATE = squares of 8 by 8 points made new in every picture (16 is what fits into the time between two pictures) */
