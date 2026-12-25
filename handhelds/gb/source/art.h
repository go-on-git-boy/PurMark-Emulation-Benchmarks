/* ---- pictures ---- */
static u16 whole[6][2*256*256] __attribute__((aligned(32))); /* the skies, the wall and the leather once more in normal memory, and again moved by one point, so that living() can read two points at once */
static void put32(u32 t,int x,int y,const float* c) { u16 v=c565(c[0],c[1],c[2]); put16(t,x,y,v); int k=t==TX_WALL?4:t==TX_TONGUE?5:t<TX_WALL?(int)(t-TX_SKY(0))>>17:-1; if (k>=0) whole[k][y*256+x]=whole[k][65536+y*256+(x-1&255)]=v; }
static void mix3(float* o,const float* a,const float* b,float t) { for (int i=0;i<3;i++) o[i]=a[i]+(b[i]-a[i])*t; }
static APART void textures(void) {
	for (int i=0;i<256;i++) { u32 r=0; for (int b=0;b<8;b++) if (i>>b&1) r|=1<<(2*b); tw[i]=r; }
	static const float sky[4][3][3]={{{.165f,.047f,.18f},{.63f,.235f,.314f},{.91f,.63f,.41f}},{{.08f,.03f,.094f},{.353f,.11f,.267f},{.94f,.44f,.376f}},{{.03f,.016f,.04f},{.05f,.02f,.06f},{.09f,.03f,.08f}},{{.02f,.01f,.03f},{.125f,.04f,.14f},{.314f,.07f,.165f}}};
	static const float band_[4][5][3]={{{.20f,.05f,.24f},{.38f,.09f,.32f},{.60f,.15f,.36f},{.84f,.27f,.36f},{.98f,.50f,.34f}},{{.12f,.03f,.17f},{.20f,.05f,.26f},{.30f,.07f,.34f},{.46f,.10f,.38f},{.70f,.18f,.36f}},{{.03f,.016f,.04f},{.03f,.016f,.04f},{.05f,.02f,.06f},{.05f,.02f,.06f},{.09f,.03f,.08f}},{{.03f,.01f,.05f},{.03f,.01f,.05f},{.08f,.02f,.11f},{.16f,.04f,.18f},{.28f,.06f,.18f}}};
	for (int s=0;s<4;s++) for (int y=0;y<256;y++) for (int x=0;x<256;x++) { float v=y/255.f; int b=v<.2f?0:v<.36f?1:v<.5f?2:v<.64f?3:4; if (s<2) for (int k=0;k<9;k++) { int cx=(k*97+s*31)&255,cy=40+(k*53)%100,w=22+(k*37)%26,dx=((x-cx+128)&255)-128,dy=y-cy; float h=1-(float)dx*dx/(w*w); if (h>0&&dy<=0&&dy>-5*fsqrt_(h)-1&&b<4) { b++; break; } } put32(TX_SKY(s),x,y,band_[s][b]); }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) { float n=noise(x/16.f,y/16.f,16)*.5f+noise(x/4.f,y/4.f,64)*.5f,c[3];
		{ c[0]=.94f; c[1]=.42f; c[2]=.52f; put32(TX_TONGUE,x,y,c); }
		{ int j=(y&31)<4; c[0]=j?.36f:.72f; c[1]=j?.16f:.40f; c[2]=j?.14f:.22f; put32(TX_FLOOR,x,y,c); }
		{ int row=y>>6,off=(row&1)*64,j=(y&63)<9||((x+off)&127)<11; c[0]=j?.30f:.72f; c[1]=j?.08f:.24f; c[2]=j?.10f:.16f; put32(TX_WALL,x,y,c); }
		{ int cy[2]={64,176},rr[2]={40,68}; c[0]=.22f; c[1]=.15f; c[2]=.26f; for (int q=0;q<2;q++) { float dx=x-128,dy=y-cy[q],d=fsqrt_(dx*dx+dy*dy)/rr[q]; if (d<1) { int w=d>.78f||d<.34f; c[0]=w?.66f:.09f; c[1]=w?.60f:.05f; c[2]=w?.72f:.11f; } } if (x<12||y<12||x>243||y>243) { c[0]=.40f; c[1]=.30f; c[2]=.46f; } put32(TX_AMP,x,y,c); } }
	/* the cats */
	for (int s=0;s<8;s++) { static u16 pic[256*256]; rs=77; for (int i=0;i<256*256;i++) pic[i]=0; u32 f[3]; for (int k=0;k<3;k++) f[k]=c565(furs[s][k][0]/255.f,furs[s][k][1]/255.f,furs[s][k][2]/255.f);
		for (int y=0;y<128;y++) for (int x=0;x<128;x++) pic[y*256+x]=f[0];
		static const float iris[4][3]={{.10f,.70f,.32f},{.42f,.5f,.66f},{.68f,.46f,.2f},{.78f,.8f,.28f}}; const float* ic=iris[s==1?1:s&3]; for (int y=0;y<64;y++) for (int x=0;x<64;x++) { float a=(x-31.5f)/32,b=(y-31.5f)/32,d=fsqrt_(a*a+b*b),k=1,c[3]; for (int i=0;i<3;i++) c[i]=d<.56f?.02f:ic[i]*k*1.1f;  if ((x-41)*(x-41)+(y-25)*(y-25)<22) c[0]=c[1]=c[2]=1; pic[y*256+128+x]=c565(c[0],c[1],c[2]); float g=(x&15)<4||(y&15)<4?.3f:.75f; pic[y*256+192+x]=c565(g*.95f,g,g*1.1f); }
		for (int c=0;c<COLORS;c++) for (int y=0;y<32;y++) for (int x=0;x<32;x++) { float k=1; if (c==EYE) { float r=fabsf_(noise(x/3.f+9,y/6.f,64)-noise(x/3.f,y/6.f+5,64)); if (0) { pic[(128+y)*256+x]=c565(.80f,.27f,.25f); continue; } }  pic[(128+(c>>3)*32+y)*256+(c&7)*32+x]=c565(clay[c][0]/255.f*k,clay[c][1]/255.f*k,clay[c][2]/255.f*k); }
		for (int y=0;y<256;y++) for (int x=0;x<256;x++) put16(TX_SKIN(s),x,y,pic[y*256+x]); }
	for (int y=0;y<256;y++) for (int x=0;x<256;x++) put16(TX_MAP,x,y,colormap[y*256+x]);
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float a=(x-63.5f)/64,b=(y-63.5f)/64,d=1-fsqrt_(a*a+b*b); if (d<0) d=0; d*=d; int i=d*15.9f; put16(TX_GLOW,x,y,(i<<12)|0xfff); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float u=(x-63.5f)/64,v=(y-63.5f)/64,n=0,e=fabsf_(v)-.62f*(1-u*u*1.1f),k=e<.12f?.3f:1; put16(TX_LID,x,y,e<0?0x0855:0xf000|(int)(k*13)<<8|(int)(k*7.5f)<<4|(int)(k*8.2f));
		u32 c;float o=u*u+v*v*1.5f,q=fsqrt_(u*u+(v-.12f)*(v-.12f)),w=0; c=o>.86f?0x0423:v<-.12f?0xf000|0xe<<8|0x68:q<.2f?0xf000:q<.4f?0xf4a7:w>.62f&&q>.5f?0xfd44:0xfeba; if ((x-74)*(x-74)+(y-64)*(y-64)<14) c=0xffff; put16(TX_LITTLE,x,y,c); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { float n=noise(x/16.f,y/16.f,8)*.55f+noise(x/8.f,y/8.f+3,16)*.3f+noise(x/4.f+5,y/4.f,32)*.15f; int i=(n-.3f)*26; put16(TX_SMOKE,x,y,((i<0?0:i>15?15:i)<<12)|0xfff); }
	for (int y=0;y<128;y++) for (int x=0;x<128;x++) { int g=(y>>4)*8; if (x>63) g+=64; int on=0,gy=y&15; if (g<96&&gy<12) on=font[g+(x>>3&7)][gy]>>(x&7)&1; put16(TX_FONT,x,y,on?0xffff:0x0fff); } }
/* fire, calculated in one step and painted in the next: heat rises, cools and spreads. 64 wide, 128 high */
static u8 heat[130][64]; static int fireside; static u32 firers=5;
static APART void fire(int show_) { static u16 color[256]; if (!show_) { u32 r=firers; for (int x=0;x<64;x++) { r=r*69069+1; int e=x<32?x:63-x; heat[128][x]=heat[129][x]=e<6?0:(r>>24)>90?255:(r>>24); } firers=r;
	for (int y=0;y<128;y++) { const u8* a=heat[y+1],*b=heat[y+2>129?129:y+2]; u8* o=heat[y]; for (int x=1;x<63;x++) { int v=(a[x-1]+a[x]+a[x+1]+b[x])*255>>10; v-=(x&1)+1; o[x]=v<0?0:v; } } return; }
	if (!color[255]) for (int i=0;i<256;i++) { int A=i>>3,R=i*3>>4,G=i>70?(i-70)*3>>5:0,B=i>170?(i-170)>>3:0; if (A>15) A=15; if (R>15) R=15; if (G>15) G=15; if (B>15) B=15; color[i]=A<<12|R<<8|G<<4|B; }
	fireside^=1; u16* t=(u16*)(vram+TX_FIRE+fireside*0x8000); for (int y=0;y<128;y++) for (int x=0;x<64;x+=1) t[tw[y&63]|(tw[x]<<1)|((y>>6)<<12)]=color[heat[y][x]]; }

/* nothing stands still: a picture of 256x256 is bent and laid over itself, the upper half in one step, the lower half in the next. Two pictures at most in a scene */
static int liveside; static u32 step_;
static APART void living(int slot,int from,float T,float drift,float bend) { static int by[128]; const u16* s=whole[from]; for (int i=0;i<128;i++) by[i]=(int)((fsin(i/64.f+T*.09f)+fsin(i/128.f*5+T*.05f)*.5f)*bend*256);
	int d1=(int)(T*drift),d2=-(int)(T*drift*.6f); int half=(int)(step_&1)*128; u32* q=(u32*)(vram+(TX_LIVE(slot*2+(liveside^1))+half*512)); for (int y=half;y<half+128;y++) { int sx=(int)((fsin(y/64.f+T*.11f)+fsin(y/128.f*3-T*.07f)*.6f)*bend),u=sx+d1&255,w=d2-sx&255; const char* a=(const char*)(s+((u&1)<<16)),*b=(const char*)(s+((w&1)<<16)); u=(u&254)*2; w=(w&254)*2; int sy=y*256; const int* p=by;
		for (int x=0;x<128;x+=8,q+=8) { for (int k=0;k<8;k++) { int m=*p++,v=(sy+m&0xff00)*2,v2=(sy-m&0xff00)*2; q[k]=((*(const u32*)(a+(v|u))&0xF7DEF7DE)>>1)+((*(const u32*)(b+(v2|w))&0xF7DEF7DE)>>1); u=u+4&508; w=w+4&508; } } } }
static u32 live(int slot) { return (1u<<27)|(1u<<26)|(TX_LIVE(slot*2+liveside)>>3); }
