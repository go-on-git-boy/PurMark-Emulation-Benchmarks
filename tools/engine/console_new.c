/* console_new.c : fill in these functions for a new console, then name the file console_NAME.c, add build_NAME.sh (see build_sms.sh, 20 lines) and write engine = "NAME" in its limits file.
   Look at console_sms.c (banks, picture chip behind ports), console_gb.c (picture memory that is closed at times) or console_gba.c (everything in one memory; also a plain bitmap). What each function has to do is said at the top of show.c */
volatile u16 ticks; /* the interrupt of each new picture adds 1, and plays the next piece of music.bin */
void con_start(void) {}
void con_screen(u8 on) {}
void con_colors(const u8* p) {}
void con_wait(void) { u16 t=ticks; while (ticks==t) ; }
void con_music(void) {}
const u8* con_film(unsigned long at) { return 0; }
const u8* con_next_bank(void) { return 0; }
void con_tiles(u16 slot,const u8* d,u8 n) {}
void con_map(u16 cell,const u8* d,u8 n) {}
void con_sparks(void) {}
