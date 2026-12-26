/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark.
   1. Raise HARD: 100 is what this version was released with. One scene alone: change its own lines below.
   2. Build, run it in an emulator that is exact (melonDS), look at the pictures a second on its result page: under 60 the DS is full.
   3. Write the new SAME RUN CHECK into EXPECT and raise VERSION: numbers of two versions can't be compared. */
#ifndef HARD
#define HARD 100
#endif
#define VERSION_TEXT "VERSION 3"
#define EXPECT 0x1F81E066u               /* what the result page has to show; belongs to HARD 100 */
#define MORE(n) ((n)*HARD/100)

#define BITS MORE(20)             /* sparks and dust that push each other away */
#define TUBE_ROUND 14             /* half a width in points from which a tube is round and not square */
#define TUBE_THIN 2               /* and below which it is flat */
/* FLIGHT */
#define LAND_W 14
#define LAND_H 18
#define SPEAKER_ROWS MORE(14)     /* rows of 13 loudspeakers */
#define AMP_CLOSE 10
#define CLOUDS MORE(24)
/* RACE */
#define ROAD_H 32
#define TEETH MORE(45)            /* pairs along the road */
#define TOWER(car) ((car)<2?4:(car)<4?3:2) /* how many cars drive each other */
/* CROWD */
#define CAT_ROWS MORE(13)         /* 200 seats at most */
#define NEAR_ROWS 1
#define MIDDLE_ROWS 3
#define FLYING_DUST MORE(24)
/* BATTLE */
#define PIT_ROWS MORE(3)
#define LIGHTS MORE(12)
#define FLAMES 2
