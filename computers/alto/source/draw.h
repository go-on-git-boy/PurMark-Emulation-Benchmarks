/* draw.h : the rest of the drawing in C, the main part is in draw.asm */
u8 rx0,rx1,ry0,ry1,rp,ps; const u8* pp; s16 mx,my,ml,mz; u8 mn;
static const u8 BT[8]={128,64,32,16,8,4,2,1}, BIT1[8]={1,2,4,8,16,32,64,128}, MZ[8]={0x11,0x40,0x04,0x31,0x00,0x46,0x10,0x02};
u8 buf[SB*H];
void put_(void) { static u8* q; if (rx0>=W||ry0>=H) return; q=buf+((u16)ry0<<3)+(rx0>>3); *q|=BT[rx0&7]; }
