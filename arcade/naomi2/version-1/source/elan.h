/* elan.h : the geometry chip of the Naomi 2 board. The park lies ready in the chip's own memory as models, one for each square and kind. For every picture the
   processor only writes a list: where the eye is, eight lights, which squares are in sight. The chip turns, lights, cuts and projects every point.
   Formats learned from reading the emulator Flycast, no code of it is used. */
#define ERAM 0xAA000000u /* 32 MB */
#define MODELS 0x800000u /* the lists of two pictures lie below */
static u32 elist,egone; static u32 emodel[CELLS*CELLS][3][2]; static u32 epoints[CELLS*CELLS][3];
static u32 fb_(float f) { W w; w.f[0]=f; return w.u[0]; }
static void put8(u32 a,u32 b,u32 c,u32 d,u32 e,u32 f,u32 g_,u32 h) { u32 w[8]={a,b,c,d,e,f,g_,h}; send(w); }
static void ebegin(int b) { elist=b*0x400000; sq=(vu32*)(0xE2000000+elist); }
/* the list is complete: one command makes the chip run it */
static void ekick(void) { u32 n=((u32)sq-0xE2000000)-elist; vu32* c=(vu32*)0xA9000000; c[0]=0x08000F00; c[1]=elist; c[2]=0x09000000; c[3]=n; c[4]=c[5]=c[6]=0; c[7]=0; }
/* models: made once from the park */
static void ebuild(void) { static const int list[3]={OPAQUE,CUTOUT,SEETHROUGH}; static const u32 how[3]={1u<<29|2<<22|1<<13|1<<6|4<<3|4,4u<<29|5<<26|2<<22|1<<20|1<<13|3<<6|4<<3|4,4u<<29|5<<26|2<<22|1<<20|1<<13|3<<6|4<<3|4}; u32 at=MODELS;
	for (int i=0;i<CELLS*CELLS;i++) { const Cell* q=&cell[i]; const Piece* p=pc+q->piece; for (int k=0;k<3;k++) { emodel[i][k][0]=at; epoints[i][k]=0; for (int n=q->n[k];n>0;n--,p++) { const PV* v=pv+q->vert+p->first; int c=p->n; vu32* o=(vu32*)(ERAM+at);
		u32 t=p->tcw,isp=6u<<29|(k>1?1<<26:0),tsp=how[k],tcw=(k?2u<<27:1u<<27)|TX_PARK(t)>>3; if (k>1&&t==PIECES+3) tsp=4u<<29|1<<26|(how[2]&0x3ffffff);
		o[0]=0x88000702|list[k]<<24|8; o[1]=isp; o[2]=tsp; o[3]=tcw; o[4]=tsp; o[5]=tcw; o[6]=0x4A; o[7]=c; o+=8;
		float ax=v[1].x-v[0].x,ay=v[1].y-v[0].y,az=v[1].z-v[0].z,bx=v[2].x-v[0].x,by=v[2].y-v[0].y,bz=v[2].z-v[0].z,nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx,l=nx*nx+ny*ny+nz*nz; l=l>0?126/fsqrt_(l):0;
		u32 no=((int)(nx*l)&255)|((int)(ny*l)&255)<<8|((int)(nz*l)&255)<<16;
		for (int e=0;e<c;e++,v++) { o[0]=no|(e==c-1?0x80000000u:0)|(e>1?0x20000000u:0)|(e==2?0x40000000u:0); o[1]=fb_(v->x); o[2]=fb_(v->y); o[3]=fb_(v->z); o[4]=fb_(v->u); o[5]=fb_(v->v); o[6]=o[7]=v->c; o+=8; }
		at+=32+c*32; epoints[i][k]+=c-2; } emodel[i][k][1]=at-emodel[i][k][0]; } } egone=at; }
static u32 edir(float x,float y,float z,u32* w0) { int a=(int)(x*2047)&0xfff,b=(int)(y*2047)&0xfff,c=(int)(z*2047)&0xfff; *w0=(a&15)<<16|(b&15)<<4|(c&15); return (a>>4)<<16|(b>>4)<<8|c>>4; }
static float etime; static int epart;
typedef struct { float x,z; int first,n; } Block; static Block block[9]; static u16 eshown[4096]; static int nblock;
/* the park repeats in all directions: nine copies of it, each with its squares in sight */
static void elook(float wz,float far) { int at=0; nblock=0; for (int k=0;k<9;k++) { float x=((k+1)%3-1)*128,z=wz+((k/3+1)%3-1)*128; look(x,z,far); if (!nshown||at+nshown>4096) continue; Block* b=&block[nblock++]; b->x=x; b->z=z; b->first=at; b->n=nshown; for (int i=0;i<nshown;i++) eshown[at++]=shown_[i]; } }
static void ematrix(float X,float Z) { put8(0x08000400,0xF,0x7F,0,0,0,0,0);
	put8(0x08000200,0,fb_(M[0]),fb_(M[1]),fb_(M[2]),fb_(M[4]),fb_(M[5]),fb_(M[6])); put8(fb_(-M[8]),fb_(-M[9]),fb_(-M[10]),0,0,0,0,0);
	put8(0x08000100,fb_(.3f),fb_(-M[0]),fb_(M[4]),fb_(M[8]),fb_(-M[1]),fb_(M[5]),fb_(M[9]));
	put8(fb_(-M[2]),fb_(M[6]),fb_(M[10]),fb_(-(M[3]+M[0]*X+M[2]*Z)),fb_(M[7]+M[4]*X+M[6]*Z),fb_(M[11]+M[8]*X+M[10]*Z),fb_(300),fb_(1/.3f)); }
/* the eye and the lights: a sun, and seven coloured lamps that wander through the park */
static void eworld(void) { put8(0x08000300,0,fb_(-560),fb_(320),fb_(-560),fb_(240),0,0); put8(0x08000400,0x10|0x20,0x00FF,0xff585c70,0,0,0,0);
	u32 w0,d=edir(-(M[0]*.4f+M[1]*.8f-M[2]*.45f),-(M[4]*.4f+M[5]*.8f-M[6]*.45f),M[8]*.4f+M[9]*.8f-M[10]*.45f,&w0); put8(0x08100400|w0,0x44505800,d|1u<<28,0,0,0,0,0);
	static const u32 lamp[7]={0xFF6020,0x30A0FF,0x40FF50,0xFF30C0,0xFFD040,0x8050FF,0x30FFE0};
	for (int i=0;i<7;i++) { float a=etime*(.02f+.004f*i)+i/7.f,r=5+i*3.2f,x=fcos(a)*r,z=(epart?12:0)+fsin(a)*r,y=2.2f+fsin(a*3)*1.2f; put8(0x08000400,lamp[i]<<8|1<<5|(i+1),1u<<30,fb_(M[0]*x+M[1]*y+M[2]*z+M[3]),fb_(M[4]*x+M[5]*y+M[6]*z+M[7]),fb_(-(M[8]*x+M[9]*y+M[10]*z+M[11])),(fb_(9)&0xffff0000)|(fb_(-.7f)>>16),fb_(1)>>16); } }
static void epieces(int kind) { static const int list[3]={OPAQUE,CUTOUT,SEETHROUGH}; hdr(list[kind],kind?4:1,kind?5:0,6,1,T565(TX_ROCK),4,4,0); /* opens the list */ eworld();
	for (int j=0;j<nblock;j++) { Block* b=&block[j]; ematrix(b->x,b->z); for (int k=0;k<b->n;k++) { int c=eshown[b->first+k]&0x7fff; u32* m=emodel[c][kind]; if (!m[1]) continue; put8(0x08000800,1<<27,0,0,m[0],1,m[1],0); npoly+=epoints[c][kind]; nsent[kind]++; } } }
