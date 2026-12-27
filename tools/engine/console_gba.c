/* console_gba.c : Game Boy Advance. Tiles of 256 colours at 0x06000000 (0 to 989), map at 0x0600F800. With -DBITMAP (limits: bitmap=true): mode 4, every cell goes straight into the picture */
#define IO16(a) (*(volatile u16*)(0x04000000+(a)))
#define IO32(a) (*(volatile unsigned*)(0x04000000+(a)))
extern const u8 film[],music[]; void irq(void); volatile u16 ticks;
static void copy(volatile u16* o,const u8* d,int n) { IO32(0xD4)=(unsigned)d; IO32(0xD8)=(unsigned)o; IO32(0xDC)=0x80000000|n>>1; } /* the console's own copier, 16 bits at a time */
void con_start(void) { IO16(0)=0x80; *(volatile unsigned*)0x03007FFC=(unsigned)irq; IO16(8)=0x80|31<<8; for (int i=0;i<0xC000;i++) ((volatile u16*)0x06000000)[i]=0; IO16(4)=8; IO16(0x200)=1; IO16(0x208)=1; }
void con_screen(u8 on) { IO16(0)=on?(MAP_BYTES?0x100:0x404):0x80; }
void con_colors(const u8* p) { copy((volatile u16*)0x05000000,p,PAL_BYTES); }
void con_wait(void) { u16 t=ticks; while (ticks==t) ; }
void con_music(void) { IO16(0x84)=0x80; IO16(0x82)=0x0B04; IO32(0xBC)=(unsigned)music; IO32(0xC0)=0x040000A0; IO32(0xC4)=0xB6400000; IO16(0x100)=65536-(16777216+6689)/13379; IO16(0x102)=0x80; }
const u8* con_film(unsigned long at) { return film+at; }
const u8* con_next_bank(void) { return 0; }
void con_tiles(u16 slot,const u8* d,u8 n) {
	if (MAP_BYTES) copy((volatile u16*)(0x06000000+slot*64),d,n*64);
	else for (;n--;slot++,d+=64) { volatile u16* o=(volatile u16*)(0x06000000+slot/COLS*8*240+slot%COLS*8); for (int y=0;y<8;y++) copy(o+y*120,d+y*8,8); } }
void con_map(u16 at,const u8* d,u8 n) { copy((volatile u16*)(0x0600F800+at*2),d,n*2); }
void con_sparks(void) {}
