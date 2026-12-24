/* quad.h : what goes with quad.s. colours(list): number of lines, colour of the points, colour of the paper, and again; 0 at the end */
extern u8 qt[]; void copy_out(void);
static void colours(const u8* b) { u8 n,i,k=0,v; u8 *t=qt,*l=qt+128; while (*b) { for (n=0;n<16;++n) { v=0; for (i=8;i;i>>=1) { v<<=2; v|=n&i?b[1]:b[2]; } *t++=v; } for (i=*b;i;--i) *l++=k; k+=16; b+=3; } }
static u8 wide(u8 n,u8 c) { u8 v=0,i; for (i=8;i;i>>=1) { v<<=2; if (n&i) v|=c; } return v; }
