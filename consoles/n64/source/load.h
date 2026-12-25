/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark. 100 is what version 5 was released with, and it is almost what the Dreamcast version draws.
   1. Raise HARD, or a line of its own below.  2. Build with -DPART=0 to 3 and look at the result page: GAME has to stay at 60.0 in every scene.  3. Raise VERSION, write the new SAME RUN CHECK into NOTES.md */
#ifndef HARD
#define HARD 100
#endif
#define VERSION 5
#define VERSION_TEXT "VERSION 5"
#define MORE(n) ((n)*HARD/100)
/* FLIGHT */
#define SPEAKER_ROWS MORE(17)     /* rows of 13 loudspeakers */
#define CLOUDS MORE(90)
/* RACE */
#define TEETH MORE(45)            /* pairs along the road */
#define TOWER(car) ((car)<2?4:(car)<4?3:2) /* how many cars drive each other */
/* CROWD */
#define CAT_ROWS MORE(13)         /* 200 seats at most */
#define FLYING_DUST MORE(40)
/* BATTLE */
#define PIT_ROWS MORE(4)
#define LIGHTS MORE(12)
/* the mist in FLIGHT and the ice in BATTLE: 1 is every point of the Dreamcast's, 2 every second */
#ifndef COARSE
#define COARSE 2
#endif
