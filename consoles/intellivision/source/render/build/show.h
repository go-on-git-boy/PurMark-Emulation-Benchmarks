#define GREY 0xffb8a8b0
#define BONE_ 0xfff0e4c8
#define GOLD_ 0xffffd040
#define ROSE 0xffe0708c
static void middle(float y,float s,u32 c,const char* t) { int n=0; while (t[n]) n++; text(320-n*3.5f*s+2,y+2,s,0xa0000000,t); text(320-n*3.5f*s,y,s,c,t); }
static void fontlist(void) { hdr(SEETHROUGH,4,5,6,0,T4444(TX_FONT),4,4,0); }
static APART void show(int part) { float T=(int)step/60.f; fogged=2u<<22; ambient=24; nshadow=0; sq=(vu32*)0xE0000000; step_=step; if (!(step&1)) liveside^=1; if (part==FLIGHT) flight(T); else if (part==RACE) race(T); else if (part==CROWD) crowd(T); else battle(T); eol(); MARK(8); if (nshadow) { shadows(); eol(); } MARK(9); glass(part,T); MARK(10);
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); quad(500,26,116,10,80,0,0,0,0,0xc0140810,0xc0140810); quad(502,28,(int)step*112/600.f,6,81,0,0,0,0,GOLD_,GOLD_);
#ifdef COUNT
	fontlist(); { char t[8]; num(t,npts,6); text(240,2,1.5f,0xffffffff,t); num(t,npoly,6); text(340,2,1.5f,0xffffffff,t); }
#endif
	eol(); }
/* the name in big letters, gold on top and orange below. The M has ears */
static APART void logo(float x,float y,float s) { static const char t[]="PurMark"; for (int pass=0;pass<2;pass++) { for (int i=0;i<7;i++) for (int fat=0;fat<2;fat++) { int g=t[i]-32; if (fat&&(g<16||t[i]=='P'||t[i]=='u'||t[i]=='r')) continue; float u=(g&7)/16.f+(g>>6)*.5f,v=(g>>3&7)/8.f,X=x+i*7*s+fat*s*.8f+(pass?0:4),Y=y+(pass?0:4); quad(X,Y,7*s,12*s,90+pass,u,v,u+7/128.f,v+12/128.f,pass?0xffffd850:0xc0000000,pass?0xffff6a18:0xc0000000); } }
	hdr(SEETHROUGH,4,5,6,0,0,0,0,0); for (int k=0;k<2;k++) for (int in=0;in<2;in++) { float a=x+(21+(k?3.6f:-.2f))*s+in*s*.55f,w=(in?1.7f:2.8f)*s,Y=y+2.5f*s,h=(in?1.7f:2.9f)*s; u32 c=in?0xffe0708c:0xffffc848; vtx(a,Y,92+in,0,0,c,0); vtx(a+w*(k?.75f:.25f),Y-h,92+in,0,0,c,0); vtx(a+w,Y,92+in,0,0,c,1); } fontlist(); }
/* the title: a cat is being measured */
static APART void intro(u32 t) { float T=(int)t/60.f; fogged=2u<<22; ambient=22; zoom=697; LX=.34f; LY=.45f; LZ=-.82f; view(0,.28f,-7.7f,0,0,0); lights(.30f,.14f,.30f,1,.86f,.68f); hdr(OPAQUE,1,0,6,1,0,0,0,0); quad(0,0,640,480,.0002f,0,0,0,0,0xff0a0410,0xff4a1830);
	Pose p=placed(0,-.35f,0,fsin(T*.07f)*.02f,1.25f),q; turned(&q,&p,0,0,0,fsin(T*.11f)*.008f,0,fsin(T*.09f)*.006f,1); model(head_title,&q,SKIN_T(0),5,0); at(&q); usexf(); solid(SKIN_T(7),5,5,0); { RP a[2][33]; for (int i=0;i<33;i++) { float w=.5f+i/64.f,x=fcos(w)*1.2f,z=fsin(w)*1.12f,y=.58f+fcos(w)*.05f; a[0][i]=moved(x,y+.09f,z); a[1][i]=moved(x,y-.09f,z); for (int k=0;k<2;k++) { a[k][i].uv=cell(GOLD,.5f,k); a[k][i].c=grey(.5f-fsin(w)*.5f); } } band(a[0],a[1],33,1); for (int i=0;i<64;i++) { float w=.503f+i/128.f,x=fcos(w)*1.21f,z=fsin(w)*1.13f,y=.67f+fcos(w)*.05f,h=i&7?i&3?.05f:.08f:.13f,d=PIXELS?.013f:.0016f; RP r[4]={moved(x,y,z),moved(x,y-h,z),moved(fcos(w+d)*1.21f,y,fsin(w+d)*1.13f),moved(fcos(w+d)*1.21f,y-h,fsin(w+d)*1.13f)}; for (int k=0;k<4;k++) { r[k].uv=cell(MOUTH,.5f,.5f); r[k].c=0xffffffff; give(r+k,k==3); } } }
	eol(); fontlist(); logo(320-24.5f*5.4f,14,5.4f); middle(78,1.6f,BONE_,"EMULATION BENCHMARKS"); middle(404,2.2f,BONE_,CONSOLE); middle(434,1.6f,ROSE,"YOU ARE BEING MEASURED");
	char s[16]; text(24,452,1.2f,GREY,VERSION_TEXT); if (0) { text(500,440,1.2f,GREY,"LAST"); num(s,0,5); text(560,440,1.2f,GREY,s); text(500,456,1.2f,GREY,"BEST"); num(s,0,5); text(560,456,1.2f,GREY,s); } eol(); }
