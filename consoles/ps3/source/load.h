/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark.
   1. Raise HARD: 100 is what version 3 was released with. One scene alone: change its own lines below.
   2. Build with -DPART=0 to 3 -DSTAT and look how long a picture takes: more than 16.7 ms no longer makes 60 pictures a second.
      Version 3 is at 15.9 to 16.4 ms, so a harder version first needs faster drawing or fewer pictures a second.
   3. Raise VERSION, write the new SAME RUN CHECK into NOTES.md: numbers of two versions can't be compared. */
#ifndef HARD
#define HARD 100
#endif
#define VERSION 3
#define VERSION_TEXT "VERSION 3"
#define MORE(n) ((n)*HARD/100)

/* FLIGHT */
#ifdef BOARD
#define SPEAKER_ROWS MORE(15)     /* the arcade boards send a number more for every corner, see SECOND in shapes.h */
#else
#define SPEAKER_ROWS MORE(17)     /* rows of 13 loudspeakers */
#endif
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
