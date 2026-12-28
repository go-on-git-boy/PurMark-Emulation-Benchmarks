/* cdunit.h : what the two processors tell each other, and where the music lies on the disc */
#define FART_RATE 16006 /* numbers a second of the sounds of the sound chip */
#define FART_AT 0x20000 /* where they lie in the CD unit's memory */
enum { CD_PLAY=1, CD_STOP, CD_SCENE };
/* CD16(0x10): number of the order * 256 + what. CD16(0x12): which part. CD16(0x14): the step of the running scene
   CD16(0x20): 0x1234 = the CD unit's program runs. CD16(0x22): scene that is finished (1 to 4). CD16(0x24), CD16(0x26): what came out of it */
#define LEAD 19 /* sectors (75 a second) before its part that a scene lets the drive begin: the music between two parts is silent */
#define DRAWINGS 150 /* pictures the unit's picture chip makes in every scene: one for every 4th step. Raise for a harder test */
