/* lib_ngpc.c : the one 32 bit thing show.c asks of a library: a division */
unsigned long _divulong(unsigned long x,unsigned long y) { unsigned long r=0; unsigned char i; for (i=32;i;i--) { r<<=1; if (x&0x80000000ul) r|=1; x<<=1; if (r>=y) { r-=y; x|=1; } } return x; }
