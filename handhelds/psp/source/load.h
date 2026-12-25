/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark.
   1. Raise HARD: 100 is what version 4 was released with. One scene alone: change its own lines below.
   2. Build with -DPART=0 to 3 and look at HARDSTAT in the console's memory: more than 16.7 ms a picture no longer makes 60 pictures a second.
   3. Raise VERSION, write the new SAME RUN CHECK into NOTES.md: numbers of two versions can't be compared. */
#ifndef HARD
#define HARD 100
#endif
#define VERSION 4
#define VERSION_TEXT "VERSION 4"
#define MORE(n) ((n)*HARD/100)

#define BITS MORE(480)            /* sparks, drops and dust: each one is pushed by all the others */
/* FLIGHT */
#define SPEAKER_ROWS MORE(19)     /* rows of 17 loudspeakers */
#define CLOSE_AMPS 60             /* nearer than this they are made of more pieces */
#define CLOUDS MORE(90)
#define FINE_AMPS 24              /* and these of still more */
/* RACE */
#define ROAD_ROWS 200
#define NEAR_CARS 1               /* 1: also the small cars far away are drawn in full */
#define TEETH MORE(45)            /* pairs along the road */
#define TOWER(car) ((car)<2?4:(car)<4?3:2) /* how many cars drive each other */
/* CROWD */
#define CAT_ROWS MORE(13)         /* 200 seats at most */
#define CLOSE_CATS 1              /* rows with the finest cats; three times as many rows behind them have the middle ones */
#define FLYING_DUST MORE(40)
/* BATTLE */
#define PIT_ROWS MORE(4)
#define CLOSE_PIT 4
#define LIGHTS MORE(12)
