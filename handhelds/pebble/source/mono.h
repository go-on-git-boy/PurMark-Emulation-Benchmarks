/* mono.h : the four shades as patterns of black and white points, for screens that have no grays */
HOT static u8 mono(u8 a,u8 b,int y) { static const u8 dark[4]={0xbb,0xff,0xee,0xff},light[4]={0x55,0x00,0xaa,0x00}; return (u8)((a&b)|(a&dark[y&3])|(b&light[y&3])); }
