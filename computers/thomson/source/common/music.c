/* music.c : a tune for up to three voices and a drum, called at every tick. plat.h has voice(which, note 0..27 or 255 for nothing, loud 0..15) and drum(on) */
#include "plat.h"
static u8 on,beat,note;
void song(u8 a) { on=a; beat=0; note=255; }
void hush(void) { u8 i; on=0; for (i=0;i<VOICES;++i) voice(i,255,0); }
void music(void) { if (!on) return; if (!beat) { ++note; voice(0,tune[note&31]+12,15); 
#if VOICES>2
	voice(1,tune[(note-3)&31]+12,9); if ((note&3)==2) drum(1); else { drum(0); voice(2,bassline[(note>>2)&7],13); }
#endif
	} else if (beat==2) {
#if VOICES>2
	voice(0,tune[note&31]+12,11); voice(1,tune[(note-3)&31]+12,6); drum(0);
#endif
	} else if (beat==4) {
#if VOICES>2
	voice(0,tune[note&31]+12,8);
#else
	voice(0,255,0);
#endif
	} if (++beat>=(HZ>=60?7:6)) beat=0; }
