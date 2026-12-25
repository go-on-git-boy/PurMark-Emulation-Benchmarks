/* load.h : how heavy the benchmark is. After a change: a new VERSION in main.c and a new EXPECT here; results of two versions can't be compared */
#define FLYERS 16   /* FLIGHT: cats that left the tower */
#define CARS 9     /* RACE: each drawn with the two that drive it */
#define TEETH 12    /* RACE: beside the road */
#define KITTENS 9  /* BATTLE: on the strings. CARS+TEETH, FLYERS and KITTENS: 48 at most, and at most 128 of one kind */
#define SPARKS 20   /* everywhere */
#define QUOTA 9     /* CROWD: how much of the audience may be drawn anew in one picture */
static const u32 EXPECT=0x9203BAD7ul;
