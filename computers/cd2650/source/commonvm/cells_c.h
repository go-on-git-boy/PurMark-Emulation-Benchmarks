/* cells_c.h : three blocks on top of each other as one letter, only what has changed. AT(x,y) = the place of a letter, STEP to the next one on the right */
static const u8 SHAPE[8]={0x20,0x1F,0x2D,0x3D,0x27,0x3A,0x22,0x23};
static u8 cg,cr,c0,c1,c2,cm,ci; static u8 *cb,*co,*cs;
void cells(void) { cb=buf; co=old_; for (cr=0;cr<H/3;++cr) { for (cg=0;cg<8;++cg) { c0=cb[0]; c1=cb[8]; c2=cb[16]; cm=co[0]^c0|co[8]^c1|co[16]^c2; if (cm) { co[0]=c0; co[8]=c1; co[16]=c2; cs=AT(cg*8,cr); for (ci=0;ci<8;++ci) { if (cm&128) *cs=SHAPE[(c0&128?4:0)|(c1&128?2:0)|(c2&128?1:0)]; cm<<=1; c0<<=1; c1<<=1; c2<<=1; cs+=STEP; } } ++cb; ++co; } cb+=16; co+=16; } }
