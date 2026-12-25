/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark.
   1. Raise HARD: 100 is what this version was released with, 150 is half as much again in every scene.
      One scene alone: change its own line below.
   2. Build, run it in an emulator that is exact, look at PS1 FPS on its result page.
   3. Write the new SAME RUN CHECK into EXPECT and raise VERSION: numbers of two versions can't be compared. */
#ifndef HARD
#define HARD 100
#endif
#define VERSION "5"
#define EXPECT 0xC256355Fu        /* what the result page has to show; belongs to HARD 100 */
#define MORE(n) ((n)*HARD/100)

/* FLIGHT */
#define FLYERS MORE(5)            /* cats that already left */
#define SPEAKERS MORE(2)          /* of 16 squares of the land, so many carry a loudspeaker */
#define LAND 18                   /* squares of the land each way: 24 to 40 */
#define CLOUDS MORE(10)
#define FLIGHT_SPARKS MORE(150)
/* RACE */
#define CARS MORE(8)
#define DRIVERS 3                 /* how many cars stand on each other: 1 to 5 */
#define VIEW 32                   /* pieces of the road: 24 to 56 */
#define RACE_SPARKS MORE(120)
/* CROWD */
#define SEATS 12
#define ROWS MORE(6)
#define CROWD_SPARKS MORE(100)
/* BATTLE */
#define DANCERS MORE(7)
#define BATTLE_SPARKS MORE(60)
