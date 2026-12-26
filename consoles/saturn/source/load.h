/* load.h : how much every scene has to do. This is the only file to touch for a harder benchmark.
   1. Raise HARD: 100 is what this version was released with, 150 is half as much again in every scene.
      One scene alone: change its own line below.
   2. Build, run it in an emulator that is exact, look at GAME FPS on its result page.
   3. Write the new SAME RUN CHECK into EXPECT and raise VERSION: numbers of two versions can't be compared. */
#ifndef HARD
#define HARD 100
#endif
#define VERSION "2"
#define EXPECT 0xDF0A76C1u        /* what the result page has to show; belongs to HARD 100 */
#define MORE(n) ((n)*HARD/100)

/* FLIGHT */
#define SPEAKER_ROWS MORE(14)     /* rows of 13 loudspeakers, 16 at most; the Dreamcast version has 17 */
#define CLOSE_HEADS 2             /* heads of the chain with all their teeth: 1 to 5 */
#define CLOUDS MORE(8)
/* RACE */
#define TEETH MORE(45)            /* pairs along the road, as in the Dreamcast version */
#define TOWER(car) ((car)<2?4:(car)<4?3:2) /* how many cars drive each other, as there */
#define CLOSE_TOWERS 2            /* towers whose lower cars have all their parts: 0 to 6 */
#define PUFFS MORE(2)
/* CROWD */
#define CAT_ROWS 13               /* rows of cats, 13 at most */
#define FINE_ROWS MORE(4)         /* so many of them have fur */
#define SMOKE MORE(4)
#define FLYING_DUST MORE(24)
/* BATTLE */
#define PIT_ROWS MORE(3)
#define LIGHTS MORE(12)
#define FLAMES MORE(2)
